# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Tasks: the business rules of job / task tracking. Desktop and web call the same functions (no Qt here).

Status flow
    PLANNED ──start──▶ IN_PROGRESS ──complete──▶ WAITING_APPROVAL ──approve──▶ DONE
       │                    ▲                         │
       │                    └──────── return ─────────┘
       └──────── cancel (any open status, with a reason) ──▶ CANCELLED        DONE / CANCELLED ──reopen──▶ IN_PROGRESS
  Someone who may approve the task (its department manager, an administrator) completes it straight to DONE.

Rules that fix the old spreadsheet
  - "Completed" needs the actual end date (also a DB guard): a task never counts as done without it.
  - "Overdue" is never typed or stored: an open task whose planned end is before today is overdue (`facts`).
  - Planned and actual durations are separate fields and are computed separately; the difference is the variance.
  - Rates never divide by zero (`rate` returns None → shown as "—").

Who may do what (row level, on top of the role permissions in config.PERMISSIONS)
  - sees:    administrators / management: every task; a department manager: their department + tasks they own or
             created; staff: the tasks they own.
  - manages: (edit the plan, approve, return, cancel, reopen) administrators; the manager of the task's department;
             whoever created it while they keep the create permission.
  - works:   (start, progress, complete, comment, attach) the owner, and anyone who manages the task.

Every change is written to TaskLog (append-only, sealed) in the same transaction; notifications go to the people
concerned (Notification)."""
import shutil
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .. import log as applog
from ..config import FILES_DIR, can
from ..errors import DomainError
from ..models import Department, Notification, Task, TaskComment, TaskFile, TaskLog, User
from . import picklists


class TaskError(DomainError):
    pass


PLANNED, IN_PROGRESS, WAITING, DONE, CANCELLED = "PLANNED", "IN_PROGRESS", "WAITING_APPROVAL", "DONE", "CANCELLED"
OPEN = (PLANNED, IN_PROGRESS, WAITING)
CLOSED = (DONE, CANCELLED)
STATUS_LABELS = {PLANNED: "Planlandı", IN_PROGRESS: "Devam ediyor", WAITING: "Onay bekliyor", DONE: "Tamamlandı",
                 CANCELLED: "İptal edildi"}
OVERDUE_LABEL = "Gecikti"
PRIORITY_LABELS = {"NORMAL": "Normal", "HIGH": "Öncelikli", "CRITICAL": "Kritik"}
PRIORITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "NORMAL": 2}
FIELD_LABELS = {
    "new": "İş oluşturuldu", "title": "Başlık", "description": "Açıklama", "category": "Kategori", "place": "Birim / hat",
    "department": "Departman", "owner": "Sorumlu", "priority": "Öncelik", "status": "Durum", "progress": "İlerleme",
    "plan_start": "Plan başlangıç", "plan_end": "Plan bitiş", "actual_start": "Gerçek başlangıç",
    "actual_end": "Gerçek bitiş", "comment": "Not eklendi", "file": "Dosya eklendi", "file_removed": "Dosya kaldırıldı",
    "approved": "Onaylandı", "returned": "Geri gönderildi", "cancelled": "İptal edildi", "reopened": "Yeniden açıldı",
    "imported": "Excel'den aktarıldı",
}
NOTIFY_LABELS = {"ASSIGNED": "Size iş atandı", "DUE_SOON": "Bitiş tarihi yaklaşıyor", "OVERDUE": "İş gecikti",
                 "APPROVAL": "Onay bekleyen iş", "APPROVED": "İşiniz onaylandı", "RETURNED": "İşiniz geri gönderildi",
                 "CANCELLED": "İş iptal edildi"}
DUE_SOON_DAYS = 3                              # default of the "due_soon_days" setting
TITLE_MAX, TEXT_MAX = 160, 4000
FILE_MAX_MB = 25
FILE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".pdf", ".doc", ".docx", ".xls", ".xlsx",
              ".xlsm", ".ppt", ".pptx", ".txt", ".csv", ".zip", ".dwg", ".dxf"}
_log = applog.get("is")


# ---------------------------------------------------------------- who
def actor(s: Session, who: dict | int) -> User:
    """The acting user, read from the database (never trusted from the caller): must exist and be active."""
    uid = who if isinstance(who, int) else who.get("id")
    u = s.get(User, uid) if uid else None
    if u is None or not u.active:
        raise TaskError("Oturum geçersiz: kullanıcı bulunamadı veya pasif")
    return u


def _sees_all(u: User) -> bool:
    return can(u.role, "task_all")


def manages(u: User, t: Task) -> bool:
    """May edit the plan of the task, approve / return / cancel / reopen it."""
    if u.role == "ADMIN":
        return True
    if not can(u.role, "task_create"):
        return False
    return (u.department_id is not None and t.department_id == u.department_id) or t.created_by == u.username


def works(u: User, t: Task) -> bool:
    """May start it, report progress, complete it, comment and attach files."""
    return t.owner_id == u.id or manages(u, t)


def sees(u: User, t: Task) -> bool:
    return _sees_all(u) or works(u, t) or (u.department_id is not None and t.department_id == u.department_id
                                            and can(u.role, "task_create"))


def _visible(q, u: User):
    """Limits a task query to what the user may see."""
    if _sees_all(u):
        return q
    conds = [Task.owner_id == u.id]
    if can(u.role, "task_create"):
        conds.append(Task.created_by == u.username)
        if u.department_id is not None:
            conds.append(Task.department_id == u.department_id)
    return q.where(or_(*conds))


def _get(s: Session, u: User, task_id: int) -> Task:
    t = s.get(Task, task_id)
    if t is None or not sees(u, t):
        raise TaskError("İş bulunamadı veya görme yetkiniz yok")
    return t


# ---------------------------------------------------------------- facts
def today() -> date:
    return date.today()


def _days(a: date | None, b: date | None) -> int | None:
    """Inclusive day count from a to b (a task started and finished on the same day took 1 day)."""
    return (b - a).days + 1 if a and b else None


def rate(part: int, whole: int) -> float | None:
    """part / whole as a percentage; None when there is nothing to divide by (shown as "—", never an error)."""
    return round(100.0 * part / whole, 1) if whole else None


def facts(t: Task, on: date | None = None, due_soon: int = DUE_SOON_DAYS) -> dict:
    """Everything that is computed, never stored: overdue, days late, durations, variance, display status."""
    on = on or today()
    is_open = t.status in (PLANNED, IN_PROGRESS)
    overdue = bool(is_open and t.plan_end and t.plan_end < on)
    days_left = (t.plan_end - on).days if t.plan_end and t.status in OPEN else None
    if overdue:
        late = (on - t.plan_end).days
    elif t.actual_end and t.plan_end:
        late = max(0, (t.actual_end - t.plan_end).days)
    else:
        late = 0
    plan_days = _days(t.plan_start, t.plan_end)
    end_for_actual = t.actual_end or (on if t.status in OPEN and t.actual_start else None)
    actual_days = _days(t.actual_start, end_for_actual)
    return {
        "overdue": overdue,
        "due_soon": bool(is_open and days_left is not None and 0 <= days_left <= due_soon),
        "days_left": days_left,
        "late_days": late,
        "plan_days": plan_days,
        "actual_days": actual_days,
        "variance_days": (actual_days - plan_days) if (actual_days is not None and plan_days is not None
                                                       and t.actual_end) else None,
        "status_label": OVERDUE_LABEL if overdue else STATUS_LABELS.get(t.status, t.status),
        "tone": ("danger" if overdue else "success" if t.status == DONE else "muted" if t.status == CANCELLED
                 else "warning" if t.status == WAITING else "primary" if t.status == IN_PROGRESS else "neutral"),
    }


def _names(s: Session) -> tuple[dict, dict]:
    users = {u.id: (u.full_name or u.username) for u in s.scalars(select(User))}
    depts = dict(s.execute(select(Department.id, Department.name)).all())
    return users, depts


def to_dict(t: Task, users: dict, depts: dict, on: date | None = None, due_soon: int = DUE_SOON_DAYS) -> dict:
    d = {"id": t.id, "no": f"#{t.id}", "title": t.title, "description": t.description or "", "category": t.category,
         "place": t.place or "", "import_ref": t.import_ref or "",
         "department_id": t.department_id, "department": depts.get(t.department_id, ""),
         "owner_id": t.owner_id, "owner": users.get(t.owner_id, ""), "priority": t.priority,
         "priority_label": PRIORITY_LABELS.get(t.priority, t.priority), "status": t.status, "progress": t.progress,
         "plan_start": t.plan_start, "plan_end": t.plan_end, "actual_start": t.actual_start,
         "actual_end": t.actual_end, "approved_by": t.approved_by, "approved_at": t.approved_at,
         "cancel_reason": t.cancel_reason, "created_by": t.created_by, "created_at": t.created_at,
         "updated_at": t.updated_at}
    d.update(facts(t, on, due_soon))
    return d


def due_soon_days(s: Session) -> int:
    from ..db import get_setting
    try:
        return max(0, min(30, int(get_setting(s, "due_soon_days", str(DUE_SOON_DAYS)))))
    except ValueError:
        return DUE_SOON_DAYS


# ---------------------------------------------------------------- history / notifications
def _log_change(s: Session, t: Task, u: User | None, field: str, old="", new=""):
    s.add(TaskLog(task_id=t.id, username=u.username if u else "sistem", field=field,
                  old=_txt(old)[:200], new=_txt(new)[:200]))
    if u is not None:
        _seen(s, u.id, t.id)                    # whoever works on a task has seen its notifications


def _seen(s: Session, user_id: int, task_id: int, kind: str | None = None):
    """Marks the user's unread notifications of the task read (all users' when user_id is 0)."""
    q = select(Notification).where(Notification.task_id == task_id, Notification.read_at.is_(None))
    if user_id:
        q = q.where(Notification.user_id == user_id)
    if kind:
        q = q.where(Notification.kind == kind)
    for n in s.scalars(q):
        n.read_at = datetime.now()


def _txt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, date):
        return v.strftime("%d.%m.%Y")
    return str(v)


def notify(s: Session, user_id: int | None, t: Task | None, kind: str, text: str, dedup: str) -> bool:
    """Writes a notification once per (user, dedup). False if it already exists / nobody to notify."""
    if not user_id:
        return False
    if s.scalar(select(Notification.id).where(Notification.user_id == user_id, Notification.dedup == dedup)):
        return False
    s.add(Notification(user_id=user_id, task_id=t.id if t else None, kind=kind, text=text[:200], dedup=dedup[:80]))
    return True


def _assigned_text(t: Task, by: User) -> str:
    """'#12 Pres 2 bakımı · Ali Koç atadı · bitiş 12.12.2026': who gave the task, so the owner knows whom to ask."""
    return f"#{t.id} {t.title} · {by.full_name or by.username} atadı · bitiş {_txt(t.plan_end)}"


def _managers_of(s: Session, t: Task) -> list[int]:
    """Who approves the task: its department's manager; administrators if the department has none."""
    d = s.get(Department, t.department_id) if t.department_id else None
    if d and d.manager_id:
        return [d.manager_id]
    return list(s.scalars(select(User.id).where(User.role == "ADMIN", User.active.is_(True))))


def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S%f")


# ---------------------------------------------------------------- reading
def list_tasks(s: Session, who: dict, *, view: str = "open", department_id: int | None = None,
               owner_id: int | None = None, priority: str = "", text: str = "", category: str = "", place: str = "",
               since: date | None = None, until: date | None = None, limit: int = 2000) -> list[dict]:
    """Tasks the user may see. view: open | overdue | due_soon | waiting | mine | done | cancelled | all."""
    u = actor(s, who)
    q = _visible(select(Task), u)
    on, soon = today(), due_soon_days(s)
    if view in ("open", "overdue", "due_soon"):
        q = q.where(Task.status.in_(OPEN))
    elif view == "waiting":
        q = q.where(Task.status == WAITING)
    elif view == "mine":
        q = q.where(Task.owner_id == u.id, Task.status.in_(OPEN))
    elif view == "done":
        q = q.where(Task.status == DONE)
    elif view == "cancelled":
        q = q.where(Task.status == CANCELLED)
    if view == "overdue":
        q = q.where(Task.status.in_((PLANNED, IN_PROGRESS)), Task.plan_end < on)
    if view == "due_soon":
        q = q.where(Task.status.in_((PLANNED, IN_PROGRESS)), Task.plan_end >= on,
                    Task.plan_end <= on + timedelta(days=soon))
    if department_id:
        q = q.where(Task.department_id == department_id)
    if owner_id:
        q = q.where(Task.owner_id == owner_id)
    if priority:
        q = q.where(Task.priority == priority)
    if category:
        q = q.where(Task.category == category)
    if place:
        q = q.where(Task.place == place)
    if since:
        q = q.where(or_(Task.plan_end >= since, Task.actual_end >= since))
    if until:
        q = q.where(or_(Task.plan_start <= until, Task.plan_start.is_(None)))
    users, depts = _names(s)
    out = []
    t_low = picklists.key(text) if text else ""
    for t in s.scalars(q.order_by(Task.id.desc())):
        d = to_dict(t, users, depts, on, soon)
        if t_low and t_low not in picklists.key(f"{t.id} {t.title} {t.description} {t.category} {t.place} {d['owner']} "
                                                f"{d['department']}"):
            continue
        out.append(d)
        if len(out) >= limit:
            break
    out.sort(key=lambda d: (not d["overdue"], d["status"] in CLOSED, PRIORITY_ORDER.get(d["priority"], 9),
                            d["plan_end"] or date.max, -d["id"]))
    if view in ("done", "cancelled", "all"):
        out.sort(key=lambda d: d["updated_at"] or datetime.min, reverse=True)
    return out


def get_task(s: Session, who: dict, task_id: int) -> dict:
    """One task with its history, comments, attachments and what the user may do with it."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    users, depts = _names(s)
    d = to_dict(t, users, depts, today(), due_soon_days(s))
    d["history"] = [{"ts": r.ts, "username": r.username, "field": r.field,
                     "label": FIELD_LABELS.get(r.field, r.field), "old": r.old, "new": r.new}
                    for r in s.scalars(select(TaskLog).where(TaskLog.task_id == t.id).order_by(TaskLog.id.desc()))]
    d["comments"] = [{"id": c.id, "ts": c.ts, "username": c.username, "text": c.text}
                     for c in s.scalars(select(TaskComment).where(TaskComment.task_id == t.id)
                                        .order_by(TaskComment.id.desc()))]
    d["files"] = [{"id": f.id, "ts": f.ts, "username": f.username, "name": f.name, "size": f.size,
                   "removed": f.removed, "path": str(FILES_DIR / f.stored)}
                  for f in s.scalars(select(TaskFile).where(TaskFile.task_id == t.id).order_by(TaskFile.id.desc()))]
    d["can"] = actions(u, t)
    return d


def actions(u: User, t: Task) -> dict:
    """What the user may do with the task now (the UI shows only these buttons; the services check again)."""
    m, w = manages(u, t), works(u, t)
    st = t.status
    return {"edit": m and st in OPEN, "start": w and st == PLANNED, "progress": w and st == IN_PROGRESS,
            "complete": w and st in (PLANNED, IN_PROGRESS), "approve": m and can(u.role, "task_approve") and st == WAITING,
            "return": m and can(u.role, "task_approve") and st == WAITING, "cancel": m and st in OPEN,
            "reopen": m and st in CLOSED, "comment": w or (sees(u, t) and st in OPEN), "attach": w}


# ---------------------------------------------------------------- writing
def _clean_title(title: str) -> str:
    title = " ".join((title or "").split())
    if len(title) < 3:
        raise TaskError("İş tanımı en az 3 karakter olmalı")
    return title[:TITLE_MAX]


def _check_owner(s: Session, owner_id: int | None) -> int | None:
    if owner_id is None:
        return None
    o = s.get(User, owner_id)
    if o is None or not o.active:
        raise TaskError("Sorumlu kişi bulunamadı veya pasif")
    return o.id


def _check_dept(s: Session, u: User, department_id: int | None) -> int | None:
    if department_id is None:
        if u.role != "ADMIN" and u.department_id is not None:
            return u.department_id
        return None
    d = s.get(Department, department_id)
    if d is None or not d.active:
        raise TaskError("Departman bulunamadı veya kullanımda değil")
    if u.role != "ADMIN" and d.id != u.department_id:
        raise TaskError("Yalnız kendi departmanınıza iş açabilirsiniz")
    return d.id


def _check_plan(start: date | None, end: date | None):
    if start and end and end < start:
        raise TaskError("Plan bitiş tarihi başlangıç tarihinden önce olamaz")


def _check_priority(p: str) -> str:
    if p not in PRIORITY_LABELS:
        raise TaskError("Geçersiz öncelik")
    return p


def create_task(s: Session, who: dict, *, title: str, description: str = "", category: str = "",
                department_id: int | None = None, owner_id: int | None = None, priority: str = "NORMAL",
                plan_start: date | None = None, plan_end: date | None = None, place: str = "",
                import_ref: str = "", notify_owner: bool = True) -> int:
    u = actor(s, who)
    if not can(u.role, "task_create"):
        raise TaskError("İş oluşturma yetkiniz yok")
    _check_plan(plan_start, plan_end)
    if plan_end is None:
        raise TaskError("Planlanan bitiş tarihi girilmeli (gecikme buna göre hesaplanır)")
    t = Task(title=_clean_title(title), description=(description or "").strip()[:TEXT_MAX],
             category=picklists.canonical(s, picklists.CATEGORY, category) if category else "",
             place=picklists.canonical(s, picklists.PLACE, place, department_id) if place else "",
             import_ref=import_ref[:160],
             department_id=_check_dept(s, u, department_id), owner_id=_check_owner(s, owner_id),
             priority=_check_priority(priority), status=PLANNED, plan_start=plan_start, plan_end=plan_end,
             created_by=u.username, created_at=datetime.now(), updated_at=datetime.now())
    s.add(t)
    s.flush()
    _log_change(s, t, u, "new", "", t.title)
    if notify_owner and t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "ASSIGNED", _assigned_text(t, u), f"assigned|{t.id}|{_stamp()}")
    _log.info("TASK CREATE | #%s | %s | by %s", t.id, t.title, u.username)
    return t.id


EDITABLE = ("title", "description", "category", "place", "department_id", "owner_id", "priority", "plan_start",
            "plan_end")


def update_task(s: Session, who: dict, task_id: int, **fields) -> list[str]:
    """Changes the plan of an open task; every changed field goes to the history. Returns the changed field labels."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not manages(u, t):
        raise TaskError("Bu işin planını değiştirme yetkiniz yok")
    if t.status not in OPEN:
        raise TaskError("Kapanmış iş değiştirilemez; önce yeniden açılmalı")
    unknown = set(fields) - set(EDITABLE)
    if unknown:
        raise TaskError("Değiştirilemeyen alan: " + ", ".join(sorted(unknown)))
    new = {}
    if "title" in fields:
        new["title"] = _clean_title(fields["title"])
    if "description" in fields:
        new["description"] = (fields["description"] or "").strip()[:TEXT_MAX]
    if "category" in fields:
        c = fields["category"]
        new["category"] = picklists.canonical(s, picklists.CATEGORY, c) if c else ""
    if "place" in fields:
        c = fields["place"]
        new["place"] = (picklists.canonical(s, picklists.PLACE, c, fields.get("department_id", t.department_id))
                        if c else "")
    if "department_id" in fields:
        new["department_id"] = (_check_dept(s, u, fields["department_id"]) if fields["department_id"] is not None
                                else None)
    if "owner_id" in fields:
        new["owner_id"] = _check_owner(s, fields["owner_id"])
    if "priority" in fields:
        new["priority"] = _check_priority(fields["priority"])
    for k in ("plan_start", "plan_end"):
        if k in fields:
            new[k] = fields[k]
    _check_plan(new.get("plan_start", t.plan_start), new.get("plan_end", t.plan_end))
    if "plan_end" in new and new["plan_end"] is None:
        raise TaskError("Planlanan bitiş tarihi boş bırakılamaz")
    users, depts = _names(s)
    changed = []
    for k, v in new.items():
        old = getattr(t, k)
        if old == v:
            continue
        field = {"department_id": "department", "owner_id": "owner"}.get(k, k)
        shown_old, shown_new = old, v
        if k == "owner_id":
            shown_old, shown_new = users.get(old, ""), users.get(v, "")
        elif k == "department_id":
            shown_old, shown_new = depts.get(old, ""), depts.get(v, "")
        elif k == "priority":
            shown_old, shown_new = PRIORITY_LABELS.get(old, old), PRIORITY_LABELS.get(v, v)
        elif k == "description":
            shown_old, shown_new = "", "güncellendi"
        setattr(t, k, v)
        _log_change(s, t, u, field, shown_old, shown_new)
        changed.append(FIELD_LABELS.get(field, field))
        if k == "owner_id" and v and v != u.id:
            notify(s, v, t, "ASSIGNED", _assigned_text(t, u), f"assigned|{t.id}|{_stamp()}")
    if changed:
        t.updated_at = datetime.now()
    return changed


def _past_or_today(d: date | None, what: str) -> date:
    d = d or today()
    if d > today():
        raise TaskError(f"{what} ileri bir tarih olamaz")
    return d


def start_task(s: Session, who: dict, task_id: int, on: date | None = None):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not works(u, t):
        raise TaskError("Bu işi yalnız sorumlusu veya yöneticisi başlatabilir")
    if t.status != PLANNED:
        raise TaskError("Yalnız planlanmış bir iş başlatılabilir")
    t.actual_start = _past_or_today(on, "Başlangıç tarihi")
    t.status = IN_PROGRESS
    t.updated_at = datetime.now()
    _log_change(s, t, u, "status", STATUS_LABELS[PLANNED], STATUS_LABELS[IN_PROGRESS])
    _log_change(s, t, u, "actual_start", "", t.actual_start)


def set_progress(s: Session, who: dict, task_id: int, progress: int, note: str = ""):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not works(u, t):
        raise TaskError("İlerlemeyi yalnız sorumlusu veya yöneticisi girebilir")
    if t.status not in (PLANNED, IN_PROGRESS):
        raise TaskError("Bu durumdaki işin ilerlemesi değiştirilemez")
    progress = int(progress)
    if not 0 <= progress <= 100:
        raise TaskError("İlerleme yüzdesi 0 ile 100 arasında olmalı")
    if t.status == PLANNED and progress > 0:
        start_task(s, who, task_id)
    if progress != t.progress:
        _log_change(s, t, u, "progress", f"%{t.progress}", f"%{progress}")
        t.progress = progress
        t.updated_at = datetime.now()
    if note.strip():
        add_comment(s, who, task_id, note)


def complete_task(s: Session, who: dict, task_id: int, on: date | None = None, note: str = "") -> str:
    """Reports the task done on `on` (default today). Returns the new status: DONE when the actor may approve it,
    WAITING_APPROVAL otherwise (the department manager is notified)."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not works(u, t):
        raise TaskError("Bu işi yalnız sorumlusu veya yöneticisi tamamlayabilir")
    if t.status not in (PLANNED, IN_PROGRESS):
        raise TaskError("Bu iş tamamlanmaya uygun durumda değil")
    end = _past_or_today(on, "Bitiş tarihi")
    if t.actual_start and end < t.actual_start:
        raise TaskError("Bitiş tarihi işin başladığı tarihten önce olamaz")
    old = t.status
    if not t.actual_start:                      # never started on record: it ran on its planned start (at the latest
        t.actual_start = min(end, t.plan_start or end)          # the end day)
        _log_change(s, t, u, "actual_start", "", t.actual_start)
    t.actual_end = end
    t.progress = 100
    self_approve = manages(u, t) and can(u.role, "task_approve")
    if self_approve:
        t.status, t.approved_by, t.approved_at = DONE, u.username, datetime.now()
    else:
        t.status = WAITING
    t.updated_at = datetime.now()
    _log_change(s, t, u, "actual_end", "", end)
    _log_change(s, t, u, "status", STATUS_LABELS[old], STATUS_LABELS[t.status])
    if note.strip():
        add_comment(s, who, task_id, note)
    if t.status == WAITING:
        for m in _managers_of(s, t):
            if m != u.id:
                notify(s, m, t, "APPROVAL", f"#{t.id} {t.title} · {u.full_name or u.username} tamamladı",
                       f"approval|{t.id}|{_stamp()}")
    _log.info("TASK COMPLETE | #%s | %s | by %s", t.id, t.status, u.username)
    return t.status


def approve_task(s: Session, who: dict, task_id: int, note: str = ""):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not (manages(u, t) and can(u.role, "task_approve")):
        raise TaskError("Bu işi onaylama yetkiniz yok")
    if t.status != WAITING:
        raise TaskError("Yalnız onay bekleyen bir iş onaylanabilir")
    t.status, t.approved_by, t.approved_at, t.updated_at = DONE, u.username, datetime.now(), datetime.now()
    _log_change(s, t, u, "approved", STATUS_LABELS[WAITING], STATUS_LABELS[DONE])
    _seen(s, 0, t.id, "APPROVAL")               # decided: no other approver is asked any more
    if note.strip():
        add_comment(s, who, task_id, note)
    if t.owner_id != u.id:
        notify(s, t.owner_id, t, "APPROVED", f"#{t.id} {t.title}", f"approved|{t.id}|{_stamp()}")


def return_task(s: Session, who: dict, task_id: int, note: str):
    """Sends a completed task back to its owner (not accepted): IN_PROGRESS again, the end date is cleared."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not (manages(u, t) and can(u.role, "task_approve")):
        raise TaskError("Bu işi geri gönderme yetkiniz yok")
    if t.status != WAITING:
        raise TaskError("Yalnız onay bekleyen bir iş geri gönderilebilir")
    if len((note or "").strip()) < 3:
        raise TaskError("Geri gönderme nedenini yazın")
    old_end = t.actual_end
    t.status, t.actual_end, t.progress, t.updated_at = IN_PROGRESS, None, min(t.progress, 90), datetime.now()
    _log_change(s, t, u, "returned", _txt(old_end), note.strip())
    _seen(s, 0, t.id, "APPROVAL")
    add_comment(s, who, task_id, "Geri gönderildi: " + note.strip())
    if t.owner_id != u.id:
        notify(s, t.owner_id, t, "RETURNED", f"#{t.id} {t.title}: {note.strip()}", f"returned|{t.id}|{_stamp()}")


def cancel_task(s: Session, who: dict, task_id: int, reason: str, notify_owner: bool = True):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not manages(u, t):
        raise TaskError("Bu işi iptal etme yetkiniz yok")
    if t.status not in OPEN:
        raise TaskError("Yalnız açık bir iş iptal edilebilir")
    reason = " ".join((reason or "").split())
    if len(reason) < 3:
        raise TaskError("İptal nedenini yazın")
    old = t.status
    t.status, t.cancel_reason, t.updated_at = CANCELLED, reason[:200], datetime.now()
    _log_change(s, t, u, "cancelled", STATUS_LABELS[old], reason)
    if notify_owner and t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "CANCELLED", f"#{t.id} {t.title}: {reason}", f"cancelled|{t.id}|{_stamp()}")


def reopen_task(s: Session, who: dict, task_id: int, note: str):
    """A closed (done / cancelled) task goes back to IN_PROGRESS; its end date and approval are cleared (history keeps
    them)."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not manages(u, t):
        raise TaskError("Bu işi yeniden açma yetkiniz yok")
    if t.status not in CLOSED:
        raise TaskError("Yalnız kapanmış bir iş yeniden açılabilir")
    if len((note or "").strip()) < 3:
        raise TaskError("Yeniden açma nedenini yazın")
    old = t.status
    t.status, t.actual_end, t.approved_by, t.approved_at, t.cancel_reason = IN_PROGRESS, None, "", None, ""
    if not t.actual_start:
        t.actual_start = today()
    t.progress = min(t.progress, 90)
    t.updated_at = datetime.now()
    _log_change(s, t, u, "reopened", STATUS_LABELS[old], note.strip())
    add_comment(s, who, task_id, "Yeniden açıldı: " + note.strip())


def add_comment(s: Session, who: dict, task_id: int, text: str) -> int:
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not actions(u, t)["comment"]:
        raise TaskError("Bu işe not ekleme yetkiniz yok")
    text = (text or "").strip()
    if not text:
        raise TaskError("Not boş olamaz")
    c = TaskComment(task_id=t.id, username=u.username, text=text[:TEXT_MAX])
    s.add(c)
    s.flush()
    _log_change(s, t, u, "comment", "", text[:120])
    return c.id


def add_file(s: Session, who: dict, task_id: int, name: str, data: bytes | None = None,
             src: str | Path | None = None) -> int:
    """Attaches a file (photo / document). From a path (desktop) or bytes (web). The file name on disk is unique and
    never reused, the original name is kept for display."""
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not works(u, t):
        raise TaskError("Bu işe dosya ekleme yetkiniz yok")
    name = Path(name or (src and Path(src).name) or "dosya").name[:160]
    ext = Path(name).suffix.lower()
    if ext not in FILE_TYPES:
        raise TaskError(f"Bu dosya türü eklenemez ({ext or 'uzantısız'}). İzin verilenler: fotoğraf, PDF, Office, "
                        "metin, zip, çizim")
    size = len(data) if data is not None else Path(src).stat().st_size
    if size <= 0:
        raise TaskError("Dosya boş")
    if size > FILE_MAX_MB * 1024 * 1024:
        raise TaskError(f"Dosya {FILE_MAX_MB} MB'tan büyük olamaz")
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    stored = f"{t.id}_{uuid.uuid4().hex}{ext}"
    dest = FILES_DIR / stored
    part = dest.with_name(dest.name + ".part")
    try:
        if data is not None:
            part.write_bytes(data)
        else:
            shutil.copyfile(src, part)
        part.replace(dest)
    finally:
        part.unlink(missing_ok=True)
    f = TaskFile(task_id=t.id, username=u.username, name=name, stored=stored, size=size)
    s.add(f)
    s.flush()
    _log_change(s, t, u, "file", "", name)
    return f.id


def file_path(s: Session, who: dict, file_id: int) -> tuple[Path, str]:
    """(path on disk, original name) of an attachment the user may see."""
    u = actor(s, who)
    f = s.get(TaskFile, file_id)
    if f is None or f.removed:
        raise TaskError("Dosya bulunamadı")
    _get(s, u, f.task_id)
    p = FILES_DIR / f.stored
    if not p.is_file():
        raise TaskError("Dosya diskte bulunamadı (yedekten geri yüklenebilir)")
    return p, f.name


def remove_file(s: Session, who: dict, file_id: int):
    """Marks an attachment removed (the record and the file stay: the history must not lose evidence)."""
    u = actor(s, who)
    f = s.get(TaskFile, file_id)
    if f is None or f.removed:
        raise TaskError("Dosya bulunamadı")
    t = _get(s, u, f.task_id)
    if not (manages(u, t) or f.username == u.username):
        raise TaskError("Dosyayı yalnız ekleyen veya işin yöneticisi kaldırabilir")
    f.removed = True
    _log_change(s, t, u, "file_removed", f.name, "")


# ---------------------------------------------------------------- summaries
def summary(s: Session, who: dict, department_id: int | None = None, owner_id: int | None = None) -> dict:
    """Dashboard numbers over the tasks the user may see. The four buckets do not overlap:
    total = done + ongoing + overdue + cancelled. `priority` counts open high / critical tasks."""
    rows = list_tasks(s, who, view="all", department_id=department_id, owner_id=owner_id, limit=10 ** 9)
    done = sum(1 for r in rows if r["status"] == DONE)
    cancelled = sum(1 for r in rows if r["status"] == CANCELLED)
    overdue = sum(1 for r in rows if r["overdue"])
    ongoing = sum(1 for r in rows if r["status"] in OPEN and not r["overdue"])
    finished = [r for r in rows if r["status"] in (DONE, WAITING)]
    on_time = sum(1 for r in finished if not r["late_days"])
    return {"total": len(rows), "done": done, "ongoing": ongoing, "overdue": overdue, "cancelled": cancelled,
            "waiting": sum(1 for r in rows if r["status"] == WAITING),
            "due_soon": sum(1 for r in rows if r["due_soon"]),
            "priority": sum(1 for r in rows if r["status"] in OPEN and r["priority"] in ("HIGH", "CRITICAL")),
            "completion_rate": rate(done, len(rows) - cancelled),
            "on_time_rate": rate(on_time, len(finished))}


def group_counts(s: Session, who: dict, by: str = "department") -> list[dict]:
    """Per department / owner: total, done, ongoing, overdue, cancelled, completion and on-time rates."""
    key = {"department": "department", "owner": "owner", "category": "category", "place": "place"}[by]
    groups: dict[str, dict] = {}
    for r in list_tasks(s, who, view="all", limit=10 ** 9):
        name = r[key] or "—"
        g = groups.setdefault(name, {"name": name, "total": 0, "done": 0, "ongoing": 0, "overdue": 0,
                                     "cancelled": 0, "finished": 0, "on_time": 0, "late_days": 0})
        g["total"] += 1
        if r["status"] == DONE:
            g["done"] += 1
        elif r["status"] == CANCELLED:
            g["cancelled"] += 1
        elif r["overdue"]:
            g["overdue"] += 1
        else:
            g["ongoing"] += 1
        if r["status"] in (DONE, WAITING):
            g["finished"] += 1
            g["on_time"] += 0 if r["late_days"] else 1
        g["late_days"] += r["late_days"] if r["status"] != CANCELLED else 0
    out = []
    for g in groups.values():
        g["completion_rate"] = rate(g["done"], g["total"] - g["cancelled"])
        g["on_time_rate"] = rate(g["on_time"], g["finished"])
        out.append(g)
    return sorted(out, key=lambda g: (-g["total"], g["name"]))


def trend(s: Session, who: dict, weeks: int = 12) -> dict:
    """Per week (Monday) for the last `weeks` weeks: tasks opened, tasks finished (actual end) and of those finished
    late. {labels: [date], created: [n], finished: [n], late: [n]}"""
    start = today() - timedelta(days=today().weekday() + 7 * (weeks - 1))
    labels = [start + timedelta(days=7 * i) for i in range(weeks)]
    created, finished, late = [0] * weeks, [0] * weeks, [0] * weeks
    for r in list_tasks(s, who, view="all", limit=10 ** 9):
        c = r["created_at"].date() if r["created_at"] else None
        if c and c >= start:
            created[min(weeks - 1, (c - start).days // 7)] += 1
        e = r["actual_end"]
        if e and e >= start and r["status"] in (DONE, WAITING):
            i = min(weeks - 1, (e - start).days // 7)
            finished[i] += 1
            late[i] += 1 if r["late_days"] else 0
    return {"labels": labels, "created": created, "finished": finished, "late": late}


def timeline(s: Session, who: dict, start: date, end: date, **filters) -> list[dict]:
    """Tasks that touch [start, end] (calendar / Gantt): the planned span and, if any, the actual span."""
    out = []
    for r in list_tasks(s, who, view=filters.pop("view", "all"), limit=10 ** 9, **filters):
        a = r["plan_start"] or r["plan_end"]
        b = r["plan_end"] or a
        if a is None:
            continue
        ae = r["actual_end"] or (today() if r["actual_start"] and r["status"] in OPEN else None)
        lo = min(x for x in (a, r["actual_start"]) if x)
        hi = max(x for x in (b, ae, today() if r["overdue"] else None) if x)   # late: it runs on until done
        if hi < start or lo > end:
            continue
        out.append(r)
    return sorted(out, key=lambda r: (r["plan_start"] or r["plan_end"], r["id"]))


# ---------------------------------------------------------------- notifications
def reminders(s: Session, on: date | None = None) -> int:
    """Daily job (background, also the web server): 'due soon' to the owner, 'overdue' to the owner and the department
    manager. Each reminder once per task and planned end date (a new plan date reminds again). Returns how many were
    written."""
    on = on or today()
    soon = due_soon_days(s)
    n = 0
    q = select(Task).where(Task.status.in_((PLANNED, IN_PROGRESS)), Task.plan_end.is_not(None),
                           Task.plan_end <= on + timedelta(days=soon))
    for t in s.scalars(q):
        f = facts(t, on, soon)
        if f["overdue"]:
            text = f"#{t.id} {t.title} · {f['late_days']} gün gecikti"
            for uid in {t.owner_id, *_managers_of(s, t)}:
                n += notify(s, uid, t, "OVERDUE", text, f"overdue|{t.id}|{t.plan_end}")
        elif f["due_soon"]:
            left = f["days_left"]
            text = f"#{t.id} {t.title} · " + ("bugün bitmeli" if left == 0 else f"{left} gün kaldı")
            n += notify(s, t.owner_id, t, "DUE_SOON", text, f"due|{t.id}|{t.plan_end}")
    return n


def notifications(s: Session, who: dict, unread_only: bool = False, limit: int = 100) -> list[dict]:
    u = actor(s, who)
    q = select(Notification).where(Notification.user_id == u.id)
    if unread_only:
        q = q.where(Notification.read_at.is_(None))
    return [{"id": n.id, "task_id": n.task_id, "ts": n.ts, "kind": n.kind,
             "title": NOTIFY_LABELS.get(n.kind, n.kind), "text": n.text, "read": n.read_at is not None}
            for n in s.scalars(q.order_by(Notification.id.desc()).limit(limit))]


def unread_count(s: Session, who: dict) -> int:
    u = actor(s, who)
    return s.scalar(select(func.count()).select_from(Notification)
                    .where(Notification.user_id == u.id, Notification.read_at.is_(None))) or 0


def _my_order(r: dict):
    """Overdue first (the latest the most), then by planned end; waiting for approval last (out of the owner's hands)."""
    return (r["status"] == WAITING, not r["overdue"], -r["late_days"] if r["overdue"] else 0,
            r["plan_end"] or date.max, PRIORITY_ORDER.get(r["priority"], 9))


def my_panel(s: Session, who: dict) -> dict:
    """The user's own home page, computed for the user who asks:
    - notices: unread notifications (a newly assigned task appears here at once);
    - mine: the user's open tasks, overdue first; 'new' = assigned and not opened yet;
    - approve: tasks waiting for the user's approval (approvers);
    - assigned: open tasks the user opened for someone else, with whether the owner has seen them
      (seen = the owner opened the task or read its 'assigned' notification; None = no notification was sent);
    - counts for the tiles."""
    u = actor(s, who)
    on, soon = today(), due_soon_days(s)
    week_end = on + timedelta(days=6 - on.weekday())
    users, depts = _names(s)
    unread = list(s.scalars(select(Notification).where(Notification.user_id == u.id, Notification.read_at.is_(None))
                            .order_by(Notification.id.desc()).limit(30)))
    fresh = {n.task_id for n in s.scalars(select(Notification).where(
        Notification.user_id == u.id, Notification.read_at.is_(None), Notification.kind == "ASSIGNED"))}
    mine = []
    for t in s.scalars(select(Task).where(Task.owner_id == u.id, Task.status.in_(OPEN))):
        d = to_dict(t, users, depts, on, soon)
        d["new"] = t.id in fresh
        mine.append(d)
    mine.sort(key=_my_order)
    approve = []
    if can(u.role, "task_approve"):
        approve = list_tasks(s, who, view="waiting")
        approve.sort(key=lambda r: r["actual_end"] or date.max)
    assigned = []
    if can(u.role, "task_create"):
        q = select(Task).where(Task.created_by == u.username, Task.status.in_(OPEN), Task.owner_id.is_not(None),
                               Task.owner_id != u.id)
        rows = list(s.scalars(q))
        seen = {}
        if rows:
            for n in s.scalars(select(Notification).where(Notification.kind == "ASSIGNED",
                                                          Notification.task_id.in_([t.id for t in rows]))
                               .order_by(Notification.id)):
                seen[(n.task_id, n.user_id)] = n.read_at       # the latest notification of the current owner wins
        for t in rows:
            d = to_dict(t, users, depts, on, soon)
            key = (t.id, t.owner_id)
            d["seen"] = None if key not in seen else seen[key] is not None
            d["seen_at"] = seen.get(key)
            assigned.append(d)
        assigned.sort(key=lambda r: (r["seen"] is not False, _my_order(r)))   # not seen yet first
    counts = {"overdue": sum(r["overdue"] for r in mine),
              "week": sum(1 for r in mine if not r["overdue"] and r["status"] != WAITING and r["plan_end"]
                          and r["plan_end"] <= week_end),
              "ongoing": sum(r["status"] == IN_PROGRESS for r in mine),
              "new": sum(r["new"] for r in mine), "open": len(mine), "approve": len(approve),
              "assigned": len(assigned), "unseen": sum(r["seen"] is False for r in assigned),
              "assigned_late": sum(r["overdue"] for r in assigned)}
    return {"notices": [{"id": n.id, "task_id": n.task_id, "ts": n.ts, "kind": n.kind,
                         "title": NOTIFY_LABELS.get(n.kind, n.kind), "text": n.text, "read": False} for n in unread],
            "mine": mine, "approve": approve, "assigned": assigned, "counts": counts, "week_end": week_end}


def mark_read(s: Session, who: dict, ids: list[int] | None = None) -> int:
    """Marks the user's notifications read (all when ids is None). Returns how many changed."""
    u = actor(s, who)
    q = select(Notification).where(Notification.user_id == u.id, Notification.read_at.is_(None))
    if ids is not None:
        q = q.where(Notification.id.in_(ids))
    n = 0
    for x in s.scalars(q):
        x.read_at = datetime.now()
        n += 1
    return n


# ---------------------------------------------------------------- lists for forms
def assignable_users(s: Session, who: dict, department_id: int | None = None) -> list[dict]:
    """Active users a task can be assigned to (the given department first)."""
    actor(s, who)
    users = list(s.scalars(select(User).where(User.active.is_(True)).order_by(User.full_name, User.username)))
    users.sort(key=lambda x: (department_id is not None and x.department_id != department_id,
                              (x.full_name or x.username).lower()))
    return [{"id": x.id, "name": x.full_name or x.username, "department_id": x.department_id} for x in users]


def integrity(s: Session) -> list[str]:
    """Consistency of the stored tasks (the DB guards make these impossible; this finds data written around them).
    Empty list = all good."""
    problems = []
    for t in s.scalars(select(Task)):
        if t.status in (WAITING, DONE) and not t.actual_end:
            problems.append(f"#{t.id}: tamamlandı ama gerçek bitiş tarihi yok")
        if t.status == DONE and not t.approved_by:
            problems.append(f"#{t.id}: kapalı ama onaylayan yok")
        if t.plan_start and t.plan_end and t.plan_end < t.plan_start:
            problems.append(f"#{t.id}: plan bitişi başlangıçtan önce")
        if t.actual_start and t.actual_end and t.actual_end < t.actual_start:
            problems.append(f"#{t.id}: gerçek bitiş başlangıçtan önce")
        if not s.scalar(select(TaskLog.id).where(TaskLog.task_id == t.id, TaskLog.field == "new")):
            problems.append(f"#{t.id}: oluşturma kaydı geçmişte yok")
    return problems
