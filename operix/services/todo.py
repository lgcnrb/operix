# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""'Yapmanız gerekenler': what the signed-in user has to do now, in the order to do it, each with one plain sentence
of what to do and the page that does it. The same list on the desktop and the web (Panelim).

- the person doing the work: a missing delay reason, a passed follow-up date, a returned task, a planned start passed,
  due today, new tasks, actions to do;
- a unit manager: plans and closings to approve, requests to decide, overdue tasks without a reason in the team,
  tasks without an owner, actions to verify, decisions to record;
- the system administrator also: the setup (units, unit managers, users, holidays, email, backup).
Only items with something to do are returned; an empty list means nothing waits for the user."""
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import can
from ..models import Department, Notification, Task, TaskAction, TaskDecision, User
from . import tasks

# tone: danger = late / blocked, warning = waiting for you, primary = to look at, muted = optional setup
TODO_TEXT = {
    "reason": ("Gecikme nedeni eksik", "Termini geçen işinize nedenini, sıradaki adımı ve takip tarihini girin."),
    "follow": ("Takip tarihi geçti", "İşi açıp 'Güncelle' ile sıradaki adımı ve yeni takip tarihini girin."),
    "returned": ("Geri gönderilen iş", "Yöneticinin notuna göre eksiği tamamlayıp işi yeniden 'Tamamlandı' yapın."),
    "start": ("Başlaması gereken iş", "Plan başlangıcı geldi: işe başladıysanız 'Başlat' deyin."),
    "today": ("Termini bugün", "Bugün bitirin ya da durumunu güncelleyin."),
    "new": ("Yeni atanan iş", "Size verilen işi açıp inceleyin; açtığınızda yöneticiniz gördüğünüzü bilir."),
    "actions": ("Size atanan aksiyon", "Aksiyonu yapıp 'Yapıldı' deyin (Risk ve aksiyon sayfası)."),
    "plan": ("Plan onayı bekleyen öneri", "Personelin önerdiği işi inceleyip planını onaylayın ya da reddedin."),
    "closing": ("Kapanış onayı bekleyen iş", ("Tamamlanan işi kontrol edip onaylayın ya da nedenini yazarak geri "
                                              "gönderin.")),
    "requests": ("Karar bekleyen talep", "Termin, devir, destek, parça… taleplerine onay ya da ret verin."),
    "team_reason": ("Ekipte nedeni eksik gecikme", "Termini geçmiş ve nedeni girilmemiş işleri sorumlusundan isteyin."),
    "owner": ("Sorumlusu olmayan iş", "Açık işlere sorumlu atayın; sorumlusuz iş takip edilemez."),
    "verify": ("Doğrulanacak aksiyon", "'Yapıldı' denen aksiyonları kontrol edip doğrulayın."),
    "decisions": ("Gecikmiş yönetim kararı", "Hedef tarihi geçen kararları kaydedin (Risk ve aksiyon sayfası)."),
    "units": ("Birim tanımlı değil", "Önce birimleri açın (Mekanik, Elektrik…); işler birimlere bağlanır."),
    "unit_manager": ("Yöneticisi olmayan birim", "Her birime bir birim yöneticisi seçin: iş açar, atar ve onaylar."),
    "users": ("Kullanıcı yok", "Birim yöneticilerini ve personeli ekleyin; her kullanıcıya birimini seçin."),
    "no_unit": ("Birimi seçilmemiş kullanıcı", ("Personel ve birim yöneticilerine birimini seçin; görecekleri işler "
                                                "buna göre belirlenir.")),
    "holidays": ("Tatiller girilmemiş", "Bu yılın resmî tatillerini girin; gecikme ve süreler iş günüyle sayılır."),
    "backup": ("Yedek eski", "Veritabanının yedeğini alın ve yedeğin başka bir diske de kopyalandığını kontrol edin."),
    "mail": ("E-posta ayarlanmamış", ("İsterseniz e-posta sunucusunu girin: atama, gecikme ve onay bildirimleri "
                                      "e-postayla da gider.")),
}
# key → tone, desktop page, page parameters, web address
TODO_GO = {
    "reason": ("danger", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "follow": ("warning", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "returned": ("warning", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "start": ("warning", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "today": ("warning", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "new": ("primary", "tasks", {"view": "mine"}, "#/tasks/mine"),
    "actions": ("warning", "risks", {}, "#/risks"),
    "plan": ("warning", "tasks", {"view": "waiting"}, "#/tasks/waiting"),
    "closing": ("warning", "tasks", {"view": "waiting"}, "#/tasks/waiting"),
    "requests": ("warning", "tasks", {"view": "waiting"}, "#/tasks/waiting"),
    "team_reason": ("danger", "tasks", {"view": "overdue"}, "#/tasks/overdue"),
    "owner": ("warning", "tasks", {"view": "open"}, "#/tasks/open"),
    "verify": ("primary", "risks", {}, "#/risks"),
    "decisions": ("danger", "risks", {}, "#/risks"),
    "units": ("danger", "departments", {}, "#/departments"),
    "unit_manager": ("warning", "departments", {}, "#/departments"),
    "users": ("danger", "users", {}, "#/users"),
    "no_unit": ("warning", "users", {}, "#/users"),
    "holidays": ("primary", "settings", {"section": "rules"}, "#/settings/rules"),
    "backup": ("warning", "settings", {"section": "data"}, "#/settings/data"),
    "mail": ("muted", "settings", {"section": "notify"}, "#/settings/notify"),
}
BACKUP_DAYS = 3                                   # a backup older than this is reminded


def _item(key: str, n: int, late: int = 0) -> dict:
    title, hint = TODO_TEXT[key]
    tone, page, params, web = TODO_GO[key]
    return {"key": key, "count": n, "late": late, "title": title, "hint": hint,
            "tone": "danger" if late else tone, "page": page, "params": dict(params), "web": web}


def todo(s: Session, who: dict, panel: dict | None = None) -> list[dict]:
    """The list for Panelim (panel: tasks.my_panel's result when it is already computed)."""
    u = tasks.actor(s, who)
    p = panel or tasks.my_panel(s, who)
    on = tasks.today()
    out: list[dict] = []
    mine = [r for r in p["mine"] if r["status"] in tasks.OPEN]
    work = [r for r in mine if r["status"] not in (tasks.WAITING,)]
    returned = {n.task_id for n in s.scalars(select(Notification).where(
        Notification.user_id == u.id, Notification.read_at.is_(None), Notification.kind == "RETURNED"))}
    counts = {
        "reason": sum(r["delay_missing"] for r in work),
        "follow": sum(r["follow_up_late"] and not r["delay_missing"] for r in work),
        "returned": sum(r["id"] in returned and r["status"] == tasks.IN_PROGRESS for r in work),
        "start": sum(r["status"] == tasks.PLANNED and r["plan_start"] is not None and r["plan_start"] <= on
                     and not r["overdue"] for r in work),
        "today": sum(r["plan_end"] == on and not r["overdue"] for r in work),
        "new": sum(r["new"] for r in mine)}
    for key, n in counts.items():
        if n:
            out.append(_item(key, n))
    acts = list(s.scalars(select(TaskAction).where(TaskAction.owner_id == u.id, TaskAction.status == "OPEN")))
    acts = [a for a in acts if (t := s.get(Task, a.task_id)) is not None and t.status not in tasks.CLOSED]
    if acts:
        out.append(_item("actions", len(acts), sum(1 for a in acts if a.due and a.due < on)))
    if can(u.role, "task_approve"):
        plans = sum(r["status"] == tasks.PROPOSED for r in p["approve"])
        closing = sum(r["status"] == tasks.WAITING for r in p["approve"])
        for key, n in (("plan", plans), ("closing", closing), ("requests", len(p["requests"]))):
            if n:
                out.append(_item(key, n))
    if can(u.role, "task_create"):
        team = [r for r in tasks.list_tasks(s, who, view="open", limit=10 ** 9) if r["owner_id"] != u.id]
        managed = {t.id for t in s.scalars(select(Task).where(Task.id.in_([r["id"] for r in team])))
                   if tasks.manages(u, t)} if team else set()
        n = sum(r["delay_missing"] for r in team if r["id"] in managed)     # their own unit (no unit: all)
        if n:
            out.append(_item("team_reason", n))
        n = sum(1 for r in team if not r["owner_id"] and r["id"] in managed)
        if n:
            out.append(_item("owner", n))
        if managed:
            n = s.scalar(select(func.count()).select_from(TaskAction).where(
                TaskAction.task_id.in_(managed), TaskAction.status == "DONE")) or 0
            if n:
                out.append(_item("verify", n))
            n = s.scalar(select(func.count()).select_from(TaskDecision).where(
                TaskDecision.task_id.in_(managed), TaskDecision.status == "OPEN", TaskDecision.target < on)) or 0
            if n:
                out.append(_item("decisions", n))
    if u.role == "ADMIN":
        out += setup(s)
    return out


def setup(s: Session) -> list[dict]:
    """What the system administrator still has to set up (the order to do it in)."""
    from ..db import get_setting
    out = []
    units = list(s.scalars(select(Department).where(Department.active.is_(True))))
    if not units:
        out.append(_item("units", 1))
    n = sum(1 for d in units if not d.manager_id)
    if n:
        out.append(_item("unit_manager", n))
    people = list(s.scalars(select(User).where(User.active.is_(True), User.role != "ADMIN")))
    if not people:
        out.append(_item("users", 1))
    n = sum(1 for x in people if x.role == "STAFF" and not x.department_id)
    if n:
        out.append(_item("no_unit", n))
    year = str(tasks.today().year)
    if year not in (get_setting(s, "holidays", "") or ""):
        out.append(_item("holidays", 1))
    last = last_backup()
    if last is None or last < datetime.now() - timedelta(days=BACKUP_DAYS):
        out.append(_item("backup", 1))
    from . import mailer
    if not mailer.load_config(s)["mail_host"]:
        out.append(_item("mail", 1))
    return out


def last_backup() -> datetime | None:
    """The time of the newest backup file in the data folder (None = never)."""
    from ..paths import BACKUPS, backup_files, data_home
    try:
        files = backup_files(data_home() / BACKUPS, recursive=True)
    except OSError:
        return None
    return max((datetime.fromtimestamp(f.stat().st_mtime) for f in files), default=None)

