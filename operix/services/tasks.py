# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Tasks: the business rules of job / task tracking. Desktop and web call the same functions (no Qt here).

Status flow
    PROPOSED ──approve_plan──▶ PLANNED ──start──▶ IN_PROGRESS ──complete──▶ WAITING_APPROVAL ──approve──▶ DONE
   (staff's own task)            │  ▲               │  ▲    ▲                    │
                                 │  └── resume ── ON_HOLD (hold: an obstacle)    └── return ──▶ IN_PROGRESS
                                 └──── suspend ──▶ SUSPENDED (a manager's decision) ── resume ──▶ back
    Any open status ── cancel (with a reason) ──▶ CANCELLED;   DONE / CANCELLED ── reopen ──▶ IN_PROGRESS
  Completing goes straight to DONE when the task does not need approval (`needs_approval`, the manager's choice) or
  the person completing may approve it. A task a staff member opens is PROPOSED: its plan and its closing are approved.

Deadlines (the standard's §1, §5)
  - first_due (T0) is fixed when the task is assigned (DB guard: never changes); plan_end (T1) is the current deadline,
    changed only with a reason (history). On-time rates use T0: a revision never makes a late task on time.
  - Every count of days is in work days (workdays.py): the same day is 0; a deadline holds until the end of its day.
  - Overdue is computed, never stored. An overdue task without a delay record for the missed deadline shows
    "reason missing"; finishing after T0 needs a delay reason.

Who may do what (row level, on top of the role permissions in config.PERMISSIONS)
  - sees:    administrators and unit managers: every task (one maintenance department); staff: the tasks they own,
             proposed or support.
  - manages: (edit the plan, approve, return, suspend, cancel, reopen, decide requests) administrators; a unit
             manager: the tasks of their unit, every task when they have no unit (top management and the unit
             manager are one role), and what they created.
  - works:   (start, update, hold, report a delay, complete, comment, attach) the owner, and anyone who manages it.
             Someone who works on a task but does not manage it asks for a new deadline or a transfer (TaskRequest).

Every change is written to TaskLog (append-only, sealed) in the same transaction; `version` grows with every change
and a save made on an older version is refused (two people editing the same task)."""
import contextvars
from collections import Counter
import shutil
import uuid
from contextlib import contextmanager, nullcontext
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import event, func, or_, select
from sqlalchemy.orm import Session

from .. import authz, clock, db, fmt, workdays
from .. import log as applog
from ..config import FILES_DIR, can
from ..errors import DomainError
from ..models import (Department, Notification, Task, TaskComment, TaskDelay, TaskFile, TaskHold, TaskLog,
                      TaskRequest, TaskSupport, User)
from . import delay_reasons, picklists


class TaskError(DomainError):
    pass


PROPOSED, PLANNED, IN_PROGRESS, ON_HOLD, SUSPENDED = "PROPOSED", "PLANNED", "IN_PROGRESS", "ON_HOLD", "SUSPENDED"
WAITING, DONE, CANCELLED = "WAITING_APPROVAL", "DONE", "CANCELLED"
ACTIVE = (PLANNED, IN_PROGRESS, ON_HOLD, SUSPENDED)      # work not finished: the deadline runs, it can be overdue
OPEN = (*ACTIVE, WAITING)                                # open = assigned and not closed (a proposal is not open)
CLOSED = (DONE, CANCELLED)
STATUS_LABELS = {PROPOSED: "Plan onayı bekliyor", PLANNED: "Planlandı", IN_PROGRESS: "Devam ediyor",
                 ON_HOLD: "Beklemede", SUSPENDED: "Askıda", WAITING: "Onay bekliyor", DONE: "Tamamlandı",
                 CANCELLED: "İptal edildi"}
OVERDUE_LABEL = "Gecikti"
PRIORITY_LABELS = {"CRITICAL": "Kritik", "HIGH": "Yüksek", "NORMAL": "Normal", "LOW": "Düşük"}
PRIORITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "NORMAL": 2, "LOW": 3}
SOLUTION_LABELS = {"PERMANENT": "Kalıcı çözüm", "TEMPORARY": "Geçici çözüm"}
DELAY_REASONS = {"G01": "Yedek parça eksikliği", "G02": "Satın alma süreci", "G03": "Tedarikçi teslimatı",
                 "G04": "Teknik servis", "G05": "Yönetim / bütçe onayı", "G06": "Personel yetersizliği",
                 "G07": "İş yoğunluğu", "G08": "Üretim duruşu beklenmesi", "G09": "Teknik çözüm bulunamaması",
                 "G10": "Yetersiz termin planlaması", "G11": "Öncelik değişikliği",
                 "G12": "Başka işe / birime bağımlılık", "G13": "Teknik bilgi / doküman eksikliği",
                 "G14": "Takip eksikliği", "G15": "Kapsam değişikliği", "G16": "Diğer"}
SOURCE_KINDS = {"IN": "İç (ekip içi)", "OUT": "Dış (tedarikçi, başka birim…)"}
# what a delay record explains: every slip needs its reason
DELAY_STAGES = {"START": "Geç başlama", "TARGET": "Takip hedefi kaçtı", "DUE": "Termin aşıldı", "FINISH": "Geç bitiş"}
DEADLINE_STAGES = ("DUE", "FINISH")
REQUEST_LABELS = {"DUE": "Termin değişikliği", "TRANSFER": "İş devri", "SUPPORT": "Destek personeli",
                  "PRIORITY": "Öncelik değişikliği", "PART": "Yedek parça", "SERVICE": "Teknik servis",
                  "STOP": "Duruş", "CANCEL": "İptal"}
# what the approval of a request does: DUE / TRANSFER / SUPPORT / PRIORITY / CANCEL change the task; PART, SERVICE and
# STOP are asks for the manager to arrange: their approval opens an action for the manager (by the given date)
EVIDENCE_RULES = {"none": "Kanıt zorunlu değil", "critical": "Kritik ve İSG işlerinde zorunlu",
                  "all": "Bütün işlerde zorunlu"}
FIELD_LABELS = {
    "correction": "Kayıt düzeltmesi",
    "new": "İş oluşturuldu", "title": "Başlık", "description": "Açıklama", "category": "Kategori", "place": "Hat / bölge",
    "department": "Birim", "owner": "Sorumlu", "priority": "Öncelik", "status": "Durum", "progress": "İlerleme",
    "plan_start": "Plan başlangıç", "plan_end": "Termin", "actual_start": "Gerçek başlangıç",
    "actual_end": "Gerçek bitiş", "comment": "Not eklendi", "file": "Dosya eklendi", "file_removed": "Dosya kaldırıldı",
    "approved": "Onaylandı", "returned": "Geri gönderildi", "cancelled": "İptal edildi", "reopened": "Yeniden açıldı",
    "imported": "Excel'den aktarıldı", "machine": "Makine / ekipman", "requester": "Talep eden",
    "next_action": "Sonraki aksiyon", "follow_up": "Takip tarihi", "needs_approval": "Kapanış onayı",
    "plan_ok": "Plan onaylandı", "hold": "Bekletildi", "suspend": "Askıya alındı", "resume": "Devam ettirildi",
    "delay": "Gecikme kaydı", "request": "Talep", "decision": "Karar", "result": "Sonuç",
    "risk": "Risk", "action": "Aksiyon", "decision_ask": "Karar talebi", "link": "Bağımlılık eklendi",
    "unlink": "Bağımlılık kaldırıldı", "support": "Destek personeli",
}
NOTIFY_LABELS = {"ASSIGNED": "Size iş atandı", "DUE_SOON": "Termin yaklaşıyor", "OVERDUE": "İş gecikti",
                 "APPROVAL": "Onay bekleyen iş", "APPROVED": "İşiniz onaylandı", "RETURNED": "İşiniz geri gönderildi",
                 "CANCELLED": "İş iptal edildi", "PLAN": "Plan onayı bekleyen iş", "PLAN_OK": "Planınız onaylandı",
                 "HOLD": "İş beklemeye alındı", "SUSPENDED": "İş askıya alındı", "REQUEST": "Karar bekleyen talep",
                 "DECIDED": "Talebiniz karara bağlandı", "ESCALATE": "Gecikme uyarısı (yönetici)",
                 "NO_REASON": "Gecikme nedeni eksik", "FOLLOW_UP": "Takip tarihi geçti", "RISK": "Kritik risk",
                 "ACTION": "Size aksiyon atandı", "ACTION_LATE": "Aksiyon gecikti", "DECISION": "Karar bekleniyor",
                 "SUPPORT": "Destek vermeniz istendi", "REOPENED": "İş yeniden açıldı",
                 "RESUMED": "İş devam ediyor", "DUE_CHANGED": "Termin değişti",
                 "UNASSIGNED": "İş başkasına devredildi"}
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
    return _manages_fields(u, t.department_id, t.created_by)


def _manages_fields(u: User, department_id: int | None, created_by: str) -> bool:
    if u.role == "ADMIN":
        return True
    if not can(u.role, "task_create"):
        return False
    # a manager without a unit manages every unit (top management and the unit manager are one role)
    return u.department_id is None or department_id == u.department_id or created_by == u.username


def works(u: User, t: Task) -> bool:
    """May start it, report progress, complete it, comment and attach files."""
    return t.owner_id == u.id or manages(u, t)


_IMPORTING = contextvars.ContextVar("operix_task_import", default=False)


@contextmanager
def importing():
    """Excel import: the manager records what owners already did (started, finished) — the only time someone other
    than the owner starts or completes a task."""
    tok = _IMPORTING.set(True)
    try:
        yield
    finally:
        _IMPORTING.reset(tok)


def does(u: User, t: Task) -> bool:
    """Does the work: starts it, reports progress, holds and resumes it, reports a delay, asks for a change and
    completes it. Only the owner — the person doing the work fills in the work's fields, a manager plans, decides
    and approves."""
    return t.owner_id == u.id or (_IMPORTING.get() and manages(u, t))


def _supports(u: User, t: Task) -> bool:
    """A support person of the task: sees it, writes notes and attaches files."""
    from sqlalchemy.orm import object_session
    s = object_session(t)
    return bool(s and s.scalar(select(TaskSupport.id).where(TaskSupport.task_id == t.id, TaskSupport.user_id == u.id)))


def sees(u: User, t: Task) -> bool:
    return _sees_all(u) or works(u, t) or t.created_by == u.username or (
        u.department_id is not None and t.department_id == u.department_id and can(u.role, "task_create")) or (
        _supports(u, t))


def _visible(q, u: User):
    """Limits a task query to what the user may see."""
    if _sees_all(u):
        return q
    conds = [Task.owner_id == u.id, Task.created_by == u.username,
             Task.id.in_(select(TaskSupport.task_id).where(TaskSupport.user_id == u.id))]
    if can(u.role, "task_create"):
        if u.department_id is not None:
            conds.append(Task.department_id == u.department_id)
    return q.where(or_(*conds))


def _get(s: Session, u: User, task_id: int, version: int | None = None) -> Task:
    t = s.get(Task, task_id)
    if t is None or not sees(u, t):
        raise TaskError("İş bulunamadı veya görme yetkiniz yok")
    if version not in (None, "") and int(version) != (t.version or 1):
        raise TaskError("Bu iş siz açtıktan sonra başka biri tarafından değiştirildi. Kartı yenileyip son hâline "
                        "göre tekrar deneyin.")
    return t


@event.listens_for(Session, "before_flush")
def _bump_versions(session, _flush_context, _instances):
    """Every saved change of a task raises its version: a save prepared on an older version is refused (_get)."""
    for obj in list(session.dirty):
        if isinstance(obj, Task) and session.is_modified(obj, include_collections=False):
            obj.version = (obj.version or 1) + 1


# ---------------------------------------------------------------- facts
def today() -> date:
    return clock.today()


def rate(part: int, whole: int) -> float | None:
    """part / whole as a percentage; None when there is nothing to divide by (shown as "—", never an error)."""
    return round(100.0 * part / whole, 1) if whole else None


class View:
    """What computing a task's facts needs, read once per request: today, the 'due soon' threshold, the work-day
    calendar, the names, and which missed deadlines already have a delay record."""
    def __init__(self, s: Session, on: date | None = None):
        self.on = on or today()
        self.soon = due_soon_days(s)
        self.cal = workdays.from_settings(s)
        self.users, self.depts = _names(s)
        self.logins = {n: (f or n) for n, f in s.execute(select(User.username, User.full_name))}   # login → name
        rec = list(s.execute(select(TaskDelay.task_id, TaskDelay.due_at_record, TaskDelay.stage)))
        # missed deadlines with a reason; missed follow-up targets with a reason
        self.recorded: set[tuple[int, date | None]] = {(a, b) for a, b, st in rec if st in DEADLINE_STAGES}
        self.targets: set[tuple[int, date | None]] = {(a, b) for a, b, st in rec if st == "TARGET"}
        self.delayed: set[int] = {tid for tid, _d in self.recorded}

    @classmethod
    def plain(cls, on: date | None = None, soon: int | None = None, cal=None):
        """Without a database (tests, one-off checks)."""
        v = cls.__new__(cls)
        v.on, v.soon, v.cal = on or today(), DUE_SOON_DAYS if soon is None else soon, cal or workdays.DEFAULT
        v.users, v.depts, v.recorded, v.delayed, v.logins = {}, {}, set(), set(), {}
        return v


def facts(t: Task, v: "View | date | None" = None) -> dict:
    """Everything computed, never stored (work days): overdue, days left / late against the current (T1) and the first
    deadline (T0), durations, variance, age, whether a delay reason is missing, the display status."""
    if not isinstance(v, View):
        v = View.plain(v)
    on, cal = v.on, v.cal
    first = t.first_due or t.plan_end
    active = t.status in ACTIVE
    overdue = bool(active and t.plan_end and t.plan_end < on)
    days_left = cal.between(on, t.plan_end) if t.plan_end and active and not overdue else None
    if overdue:
        late = cal.between(t.plan_end, on)
    elif t.actual_end and t.plan_end:
        late = max(0, cal.between(t.plan_end, t.actual_end))
    else:
        late = 0
    if active and first and first < on:
        late_first = cal.between(first, on)
    elif t.actual_end and first:
        late_first = max(0, cal.between(first, t.actual_end))
    else:
        late_first = 0
    # an imported task entered the system later than it was given: its 'given' time and age are not known
    created = t.created_at.date() if t.created_at and not t.import_ref else None
    plan_days = cal.between(t.plan_start, first)
    end_for_actual = t.actual_end or (on if t.status in OPEN and t.actual_start else None)
    actual_days = cal.between(t.actual_start, end_for_actual)
    finished = t.status in (WAITING, DONE) and t.actual_end is not None
    late_first_by_date = bool(finished and first and t.actual_end > first)
    hold = t.status in (ON_HOLD, SUSPENDED)
    return {
        "overdue": overdue,
        "overdue_first": bool(active and first and first < on),
        "due_soon": bool(days_left is not None and 0 <= days_left <= v.soon),
        "days_left": days_left,
        "due_today": active and t.plan_end == on,
        "late_days": late,
        "late_first": late_first,
        "first_var": cal.between(first, t.actual_end) if t.actual_end and first else None,
        "extension": cal.between(first, t.plan_end) if first and t.plan_end else 0,
        "plan_days": plan_days,
        "actual_days": actual_days,
        "variance_days": (actual_days - plan_days) if (actual_days is not None and plan_days is not None
                                                       and t.actual_end) else None,
        "given_days": cal.between(created, first) if created and first else None,
        "age_days": cal.between(created, t.actual_end or on) if created else None,
        "on_time": (not late_first_by_date) if finished and first else None,
        "delay_missing": bool(overdue and (t.id, t.plan_end) not in v.recorded),
        "follow_up_late": bool(t.follow_up and t.follow_up < on and t.status in ACTIVE),
        "target_missing": bool(t.follow_up and t.follow_up < on and t.status in ACTIVE
                               and (t.id, t.follow_up) not in getattr(v, "targets", set())),
        "status_name": STATUS_LABELS.get(t.status, t.status),
        "status_label": OVERDUE_LABEL if overdue else STATUS_LABELS.get(t.status, t.status),
        "tone": ("danger" if overdue else "success" if t.status == DONE else "muted" if t.status == CANCELLED
                 else "warning" if t.status in (WAITING, PROPOSED) or hold
                 else "primary" if t.status == IN_PROGRESS else "neutral"),
    }


def _names(s: Session) -> tuple[dict, dict]:
    users = {u.id: (u.full_name or u.username) for u in s.scalars(select(User))}
    depts = dict(s.execute(select(Department.id, Department.name)).all())
    return users, depts


def to_dict(t: Task, v: View) -> dict:
    d = {"id": t.id, "no": f"#{t.id}", "title": t.title, "description": t.description or "", "category": t.category,
         "place": t.place or "", "machine": t.machine or "", "import_ref": t.import_ref or "",
         "department_id": t.department_id, "department": v.depts.get(t.department_id, ""),
         "owner_id": t.owner_id, "owner": v.users.get(t.owner_id, ""), "priority": t.priority,
         "requester_id": t.requester_id, "requester": v.users.get(t.requester_id, ""),
         "priority_label": PRIORITY_LABELS.get(t.priority, t.priority), "status": t.status, "progress": t.progress,
         "plan_start": t.plan_start, "plan_end": t.plan_end, "first_due": t.first_due or t.plan_end,
         "actual_start": t.actual_start, "actual_end": t.actual_end, "approved_by": t.approved_by,
         "approved_at": t.approved_at, "cancel_reason": t.cancel_reason, "created_by": t.created_by,
         "created_at": t.created_at, "updated_at": t.updated_at, "next_action": t.next_action or "",
         "follow_up": t.follow_up, "needs_approval": bool(t.needs_approval), "result": t.result or "",
         "solution": t.solution or "", "solution_label": SOLUTION_LABELS.get(t.solution or "", ""),
         "quality_note": t.quality_note or "", "version": t.version or 1}
    d.update(facts(t, v))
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
        n.read_at = clock.now()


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
    return clock.now().strftime("%Y%m%d%H%M%S%f")


# ---------------------------------------------------------------- reading
LIST_LIMIT = 2000
COUNTED_VIEWS = ("open", "mine", "overdue", "due_soon", "hold", "waiting")


def _view_filter(view, user, on, soon, calendar):
    if view == "open":
        return Task.status.in_(OPEN)
    if view == "mine":
        return or_(Task.status.in_(OPEN) & (Task.owner_id == user.id),
                   (Task.status == PROPOSED) & or_(Task.owner_id == user.id, Task.created_by == user.username))
    if view == "overdue":
        return Task.status.in_(ACTIVE) & (Task.plan_end < on)
    if view == "due_soon":
        # Include non-working days after the final eligible workday, within the existing list horizon.
        last = min(calendar.add(on, soon + 1) - timedelta(days=1), on + timedelta(days=soon * 2 + 14))
        return Task.status.in_(ACTIVE) & Task.plan_end.between(on, last)
    if view == "waiting":
        return Task.status.in_((WAITING, PROPOSED))
    if view == "hold":
        return Task.status.in_((ON_HOLD, SUSPENDED))
    if view == "done":
        return Task.status == DONE
    if view == "cancelled":
        return Task.status == CANCELLED
    return None


def view_counts(s: Session, who: dict) -> dict[str, int]:
    user = actor(s, who)
    on, soon, calendar = today(), due_soon_days(s), workdays.from_settings(s)
    counts = [func.count().filter(_view_filter(view, user, on, soon, calendar)) for view in COUNTED_VIEWS]
    row = s.execute(_visible(select(*counts).select_from(Task), user)).one()
    return {view: min(count, LIST_LIMIT) for view, count in zip(COUNTED_VIEWS, row)}


def list_tasks(s: Session, who: dict, *, view: str = "open", department_id: int | None = None,
               owner_id: int | None = None, priority: str = "", text: str = "", category: str = "", place: str = "",
               since: date | None = None, until: date | None = None, limit: int = LIST_LIMIT, machine: str = "") -> list[dict]:
    """Tasks the user may see. view: open | overdue | due_soon | waiting (closing or plan approval) | hold | mine |
    done | cancelled | all."""
    u = actor(s, who)
    q = _visible(select(Task), u)
    v = View(s)
    condition = _view_filter(view, u, v.on, v.soon, v.cal)
    if condition is not None:
        q = q.where(condition)
    if machine:
        q = q.where(Task.machine == machine)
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
    out = []
    t_low = picklists.key(text) if text else ""
    q = q.order_by(Task.id.desc())
    if t_low:
        q = q.execution_options(yield_per=256)
    else:
        q = q.limit(max(1, limit))
    for t in s.scalars(q):
        if t_low:
            owner = v.users.get(t.owner_id, "")
            department = v.depts.get(t.department_id, "")
            if t_low not in picklists.key(f"{t.id} {t.title} {t.description} {t.category} {t.place} "
                                          f"{t.machine} {owner} {department}"):
                continue
        out.append(to_dict(t, v))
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
    v = View(s)
    d = to_dict(t, v)
    d["history"] = [{"ts": r.ts, "username": r.username, "field": r.field,
                     "label": FIELD_LABELS.get(r.field, r.field), "old": r.old, "new": r.new}
                    for r in s.scalars(select(TaskLog).where(TaskLog.task_id == t.id).order_by(TaskLog.id.desc()))]
    d["comments"] = [{"id": c.id, "ts": c.ts, "username": c.username, "text": c.text}
                     for c in s.scalars(select(TaskComment).where(TaskComment.task_id == t.id)
                                        .order_by(TaskComment.id.desc()))]
    d["files"] = [{"id": f.id, "ts": f.ts, "username": f.username, "name": f.name, "size": f.size,
                   "removed": f.removed, "path": str(FILES_DIR / f.stored)}
                  for f in s.scalars(select(TaskFile).where(TaskFile.task_id == t.id).order_by(TaskFile.id.desc()))]
    reason_catalog = delay_reasons.catalog(s)
    d["delay_reasons"] = {code: row["label"] for code, row in reason_catalog.items() if row["active"]}
    d["delays"] = [{"id": x.id, "ts": x.ts, "username": x.username, "reason": x.reason, "stage": x.stage,
                    "stage_label": DELAY_STAGES.get(x.stage, x.stage),
                    "reason_label": reason_catalog.get(x.reason, {}).get("label", x.reason), "note": x.note,
                    "source_kind": x.source_kind, "source_kind_label": SOURCE_KINDS.get(x.source_kind, ""),
                    "source": x.source, "impact": x.impact, "action": x.action,
                    "action_owner": v.users.get(x.action_owner_id, ""), "revised_due": x.revised_due,
                    "follow_up": x.follow_up, "due_at_record": x.due_at_record, "resolved_at": x.resolved_at}
                   for x in s.scalars(select(TaskDelay).where(TaskDelay.task_id == t.id).order_by(TaskDelay.id.desc()))]
    d["holds"] = [{"id": h.id, "kind": h.kind, "label": "Askıya alındı" if h.kind == "SUSPEND" else "Beklemede",
                   "started_at": h.started_at, "ended_at": h.ended_at, "username": h.username, "reason": h.reason,
                   "party": h.party, "end_note": h.end_note,
                   "days": v.cal.between(h.started_at.date(), (h.ended_at or clock.now()).date())}
                  for h in s.scalars(select(TaskHold).where(TaskHold.task_id == t.id).order_by(TaskHold.id.desc()))]
    d["requests"] = [_request_dict(r, v) for r in s.scalars(select(TaskRequest).where(TaskRequest.task_id == t.id)
                                                            .order_by(TaskRequest.id.desc()))]
    d["revisions"] = sum(1 for h in d["history"] if h["field"] == "plan_end")
    d["supporters"] = [{"id": x.user_id, "name": v.users.get(x.user_id, "")}
                       for x in s.scalars(select(TaskSupport).where(TaskSupport.task_id == t.id).order_by(TaskSupport.id))]
    d["can"] = actions(u, t)
    return d


def _request_dict(r: TaskRequest, v: View) -> dict:
    shown = r.value
    if r.kind == "DUE":
        try:
            shown = date.fromisoformat(r.value).strftime("%d.%m.%Y")
        except ValueError:
            pass
    elif r.kind in ("TRANSFER", "SUPPORT") and r.value.isdigit():
        shown = v.users.get(int(r.value), r.value)
    elif r.kind == "STOP":
        try:
            shown = date.fromisoformat(r.value).strftime("%d.%m.%Y")
        except ValueError:
            pass
    elif r.kind == "PRIORITY":
        shown = PRIORITY_LABELS.get(r.value, r.value)
    elif r.kind == "CANCEL":
        shown = "—"
    return {"id": r.id, "task_id": r.task_id, "kind": r.kind, "label": REQUEST_LABELS.get(r.kind, r.kind),
            "ts": r.ts, "username": r.username, "value": r.value, "shown": shown, "reason": r.reason,
            "status": r.status, "decided_by": r.decided_by, "decided_at": r.decided_at,
            "decision_note": r.decision_note, "requester": v.logins.get(r.username, r.username),
            "decider": v.logins.get(r.decided_by, r.decided_by) if r.decided_by else ""}


def actions(u: User, t: Task) -> dict:
    """What the user may do with the task now (the UI shows only these buttons; the services check again)."""
    m, w, d = manages(u, t), works(u, t), does(u, t)
    st = t.status
    approver = m and can(u.role, "task_approve")
    proposer = st == PROPOSED and t.created_by == u.username
    return {"edit": u.role == "ADMIN" or (m and st in (PROPOSED, *OPEN)) or proposer,
            "approve_plan": approver and st == PROPOSED,
            "start": d and st == PLANNED,
            "progress": d and st in (PLANNED, IN_PROGRESS),
            "hold": d and st in (PLANNED, IN_PROGRESS),
            "resume": (d and st == ON_HOLD) or (m and st == SUSPENDED),
            "suspend": m and st in (PLANNED, IN_PROGRESS, ON_HOLD),
            "delay": d and st in ACTIVE,
            "request": d and not m and st in ACTIVE,
            "complete": d and st in (PLANNED, IN_PROGRESS),
            "approve": approver and st == WAITING,
            "return": approver and st == WAITING,
            "cancel": (m and st in (PROPOSED, *OPEN)) or proposer,
            "reopen": m and st in CLOSED,
            "comment": w or (sees(u, t) and st in (PROPOSED, *OPEN)), "attach": w or proposer or (
                st in OPEN and _supports(u, t)), "support": m and st in (PROPOSED, *OPEN)}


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
        raise TaskError("Birim bulunamadı veya kullanımda değil")
    if u.role != "ADMIN" and u.department_id is not None and d.id != u.department_id:   # no unit: every unit
        raise TaskError("Yalnız kendi biriminize iş açabilirsiniz")
    return d.id


def _check_plan(start: date | None, end: date | None):
    if start and end and end < start:
        raise TaskError("Termin, plan başlangıcından önce olamaz")


def _check_priority(p: str) -> str:
    if p not in PRIORITY_LABELS:
        raise TaskError("Geçersiz öncelik")
    return p


def _check_user(s: Session, user_id, what: str) -> int | None:
    if user_id in (None, ""):
        return None
    x = s.get(User, int(user_id))
    if x is None:
        raise TaskError(f"{what} bulunamadı")
    return x.id


def _text(v, n: int) -> str:
    return " ".join(str(v or "").split())[:n]


def create_task(s: Session, who: dict, *, title: str, description: str = "", category: str = "",
                department_id: int | None = None, owner_id: int | None = None, priority: str = "NORMAL",
                plan_start: date | None = None, plan_end: date | None = None, place: str = "",
                import_ref: str = "", notify_owner: bool = True, machine: str = "", requester_id: int | None = None,
                needs_approval: bool = True, next_action: str = "", follow_up: date | None = None,
                proposed: bool = False, engineer_form: bool = False) -> int:
    """A manager opens and assigns a task (PLANNED, first deadline fixed). A staff member proposes their own task
    (PROPOSED): it waits for the manager's plan approval and always needs closing approval."""
    u = actor(s, who)
    manager = can(u.role, "task_create")
    if not manager and not can(u.role, "task_propose"):
        raise TaskError("İş oluşturma yetkiniz yok")
    _check_plan(plan_start, plan_end)
    if plan_end is None:
        raise TaskError("Termin girilmeli (gecikme buna göre hesaplanır)")
    if not manager:                                       # a proposal: for oneself, in one's own unit
        owner_id, department_id, needs_approval = u.id, u.department_id, True
    from . import engineer_areas
    engineer_form = engineer_form or authz.actor() is not None
    if engineer_form or (owner_id and engineer_areas.available(s, owner_id)):
        department_id = engineer_areas.check(s, owner_id, place, machine)
        if u.role == "DEPT_MANAGER" and u.department_id is not None and department_id != u.department_id:
            raise TaskError("Yalnız kendi biriminize iş açabilirsiniz")
    dept = _check_dept(s, u, department_id) if manager else department_id
    proposed = proposed or not manager
    t = Task(title=_clean_title(title), description=(description or "").strip()[:TEXT_MAX],
             category=picklists.canonical(s, picklists.CATEGORY, category) if category else "",
             place=picklists.canonical(s, picklists.PLACE, place, dept) if place else "",
             machine=picklists.canonical(s, picklists.MACHINE, machine) if machine else "",
             import_ref=import_ref[:160], department_id=dept, owner_id=_check_owner(s, owner_id),
             requester_id=_check_user(s, requester_id, "Talep eden") or u.id,
             priority=_check_priority(priority), status=PROPOSED if proposed else PLANNED,
             plan_start=plan_start, plan_end=plan_end, first_due=None if proposed else plan_end,
             needs_approval=bool(needs_approval), next_action=_text(next_action, 200), follow_up=follow_up,
             created_by=u.username, created_at=clock.now(), updated_at=clock.now())
    s.add(t)
    s.flush()
    _log_change(s, t, u, "new", "", t.title)
    if proposed:
        for m in _managers_of(s, t):
            if m != u.id:
                notify(s, m, t, "PLAN", f"#{t.id} {t.title} · {u.full_name or u.username} önerdi · termin "
                                        f"{_txt(t.plan_end)}", f"plan|{t.id}|{_stamp()}")
    elif notify_owner and t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "ASSIGNED", _assigned_text(t, u), f"assigned|{t.id}|{_stamp()}")
    _log.info("TASK CREATE | #%s | %s | %s | by %s", t.id, t.status, t.title, u.username)
    return t.id


def approve_plan(s: Session, who: dict, task_id: int, note: str = "", version: int | None = None):
    """A staff member's proposed task becomes a planned task: its first deadline is fixed now."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not (manages(u, t) and can(u.role, "task_approve")):
        raise TaskError("Bu işin planını onaylama yetkiniz yok")
    if t.status != PROPOSED:
        raise TaskError("Yalnız plan onayı bekleyen bir iş onaylanabilir")
    if t.plan_end is None:
        raise TaskError("Termin girilmeden plan onaylanamaz")
    t.status, t.first_due, t.updated_at = PLANNED, t.plan_end, clock.now()
    _log_change(s, t, u, "plan_ok", STATUS_LABELS[PROPOSED], STATUS_LABELS[PLANNED])
    if note.strip():
        add_comment(s, who, task_id, note)
    _seen(s, 0, t.id, "PLAN")
    if t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "PLAN_OK", f"#{t.id} {t.title} · termin {_txt(t.plan_end)}",
               f"planok|{t.id}|{_stamp()}")


# the plan; the next step, the follow-up date, progress and the work's dates are the owner's (does())
EDITABLE = ("title", "description", "category", "place", "department_id", "owner_id", "priority", "plan_start",
            "plan_end", "machine", "requester_id", "needs_approval")


def update_task(s: Session, who: dict, task_id: int, *, reason: str = "", version: int | None = None,
                engineer_form: bool = False, **fields) -> list[str]:
    """Changes the plan of an open task; every changed field goes to the history. Returns the changed field labels.
    The deadline of an assigned task changes only with a reason (the first deadline stays as it was)."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    proposer = t.status == PROPOSED and t.created_by == u.username
    if not (manages(u, t) or proposer):
        raise TaskError("Bu işin planını değiştirme yetkiniz yok")
    correction = t.status in CLOSED and u.role == "ADMIN"
    if t.status in CLOSED and not correction:
        raise TaskError("Kapanmış iş değiştirilemez; önce yeniden açılmalı")
    if correction and len(reason.strip()) < 3:
        raise TaskError("Kayıt düzeltmesinin nedenini yazın")
    if not manages(u, t):                              # a proposer edits the plan, not who does it or where
        fields = {k: v for k, v in fields.items() if k not in ("owner_id", "department_id", "needs_approval")}
    unknown = set(fields) - set(EDITABLE)
    if unknown:
        raise TaskError("Değiştirilemeyen alan: " + ", ".join(sorted(unknown)))
    owner = fields.get("owner_id", t.owner_id)
    place, machine = fields.get("place", t.place), fields.get("machine", t.machine)
    engineer_form = engineer_form or authz.actor() is not None
    if (owner, place, machine) != (t.owner_id, t.place, t.machine):
        from . import engineer_areas
        if engineer_form or (owner and engineer_areas.available(s, owner)):
            fields["department_id"] = engineer_areas.check(s, owner, place, machine)
            if u.role == "DEPT_MANAGER" and u.department_id is not None and fields["department_id"] != u.department_id:
                raise TaskError("Yalnız kendi biriminize iş açabilirsiniz")
    elif engineer_form:
        fields.pop("department_id", None)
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
    if "machine" in fields:
        c = fields["machine"]
        new["machine"] = picklists.canonical(s, picklists.MACHINE, c) if c else ""
    if "requester_id" in fields:
        new["requester_id"] = _check_user(s, fields["requester_id"], "Talep eden")
    if "next_action" in fields:
        new["next_action"] = _text(fields["next_action"], 200)
    if "needs_approval" in fields:
        new["needs_approval"] = bool(fields["needs_approval"])
    for k in ("plan_start", "plan_end", "follow_up"):
        if k in fields:
            new[k] = fields[k]
    _check_plan(new.get("plan_start", t.plan_start), new.get("plan_end", t.plan_end))
    if "plan_end" in new and new["plan_end"] is None:
        raise TaskError("Termin boş bırakılamaz")
    if "plan_end" in new and new["plan_end"] != t.plan_end and t.first_due is not None and len(reason.strip()) < 3:
        raise TaskError("Termin değişikliğinin nedenini yazın (ilk termin geçmişte kalır)")
    users, depts = _names(s)
    changed = []
    with db.admin_correction(t.id) if correction else nullcontext():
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
                shown_old, shown_new = old or "", v or ""
            elif k == "requester_id":
                field, shown_old, shown_new = "requester", users.get(old, ""), users.get(v, "")
            elif k == "needs_approval":
                shown_old, shown_new = ("gerekli" if old else "gerekmez"), ("gerekli" if v else "gerekmez")
            setattr(t, k, v)
            _log_change(s, t, u, field, shown_old, shown_new)
            changed.append(FIELD_LABELS.get(field, field))
            if k == "plan_end" and t.first_due is not None and not correction:
                add_comment(s, who, task_id, f"Termin değişti: {_txt(old)} → {_txt(v)}. Neden: {reason.strip()}")
            if k == "owner_id" and v and v != u.id:
                notify(s, v, t, "ASSIGNED", _assigned_text(t, u), f"assigned|{t.id}|{_stamp()}")
            if k == "owner_id" and old and old != u.id:
                notify(s, old, t, "UNASSIGNED", f"#{t.id} {t.title} · yeni sorumlu: {shown_new or '—'}",
                       f"unassigned|{t.id}|{_stamp()}")
            if k == "owner_id" and v:                        # the new owner does the work: no longer a support person
                x = s.scalar(select(TaskSupport).where(TaskSupport.task_id == t.id, TaskSupport.user_id == v))
                if x is not None:
                    s.delete(x)
            if k == "plan_end" and t.first_due is not None and t.owner_id and t.owner_id != u.id:
                notify(s, t.owner_id, t, "DUE_CHANGED", f"#{t.id} {t.title} · {_txt(old)} → {_txt(v)}",
                       f"duechg|{t.id}|{_stamp()}")
        if changed:
            if correction:
                _log_change(s, t, u, "correction", "", reason.strip())
            t.updated_at = clock.now()
        if correction:
            s.flush()
    return changed


def _past_or_today(d: date | None, what: str) -> date:
    d = d or today()
    if d > today():
        raise TaskError(f"{what} ileri bir tarih olamaz")
    return d


def start_task(s: Session, who: dict, task_id: int, on: date | None = None, version: int | None = None,
               unknown_start: bool = False, late: dict | None = None):
    """unknown_start: imported work that is going on, its real start is not known (left empty, never guessed).
    Starting after the planned start (in work days) needs the reason: late = {reason (G..), note}."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("İşi yalnız sorumlusu başlatır")
    if t.status != PLANNED:
        raise TaskError("Yalnız planlanmış bir iş başlatılabilir")
    start = None if unknown_start else _past_or_today(on, "Başlangıç tarihi")
    behind = workdays.from_settings(s).between(t.plan_start, start) if start and t.plan_start else 0
    if behind > 0 and not _IMPORTING.get() and not late:
        raise TaskError(f"İş plan başlangıcından ({_txt(t.plan_start)}) {behind} iş günü sonra başlıyor: geç "
                        f"başlamanın nedenini girin")
    t.actual_start = start
    t.status = IN_PROGRESS
    t.updated_at = clock.now()
    _log_change(s, t, u, "status", STATUS_LABELS[PLANNED], STATUS_LABELS[IN_PROGRESS])
    _log_change(s, t, u, "actual_start", "", t.actual_start or "bilinmiyor")
    if behind > 0 and late:
        add_delay(s, who, task_id, late.get("reason", ""), late.get("note", ""), stage="START")


def _missed(s: Session, t: Task) -> tuple[bool, bool]:
    """(the follow-up target passed without a reason, the deadline passed without a reason) — an update of the task
    must explain them first."""
    on = today()
    if t.status not in ACTIVE:
        return False, False
    target = bool(t.follow_up and t.follow_up < on and not s.scalar(select(TaskDelay.id).where(
        TaskDelay.task_id == t.id, TaskDelay.stage == "TARGET", TaskDelay.due_at_record == t.follow_up)))
    due = bool(t.plan_end and t.plan_end < on and not s.scalar(select(TaskDelay.id).where(
        TaskDelay.task_id == t.id, TaskDelay.stage.in_(DEADLINE_STAGES), TaskDelay.due_at_record == t.plan_end)))
    return target, due


def _explain(s: Session, who: dict, t: Task, late: dict | None, action: str | None, follow_up):
    """Records the reasons an update needs (a missed follow-up target, a missed deadline) or refuses the update."""
    target, due = _missed(s, t)
    if not (target or due):
        return
    if not late or not late.get("reason"):
        if target and due:
            raise TaskError(f"Takip tarihi ({_txt(t.follow_up)}) ve termin ({_txt(t.plan_end)}) geçti: önce nedenini "
                            f"girin")
        if target:
            raise TaskError(f"Takip tarihi ({_txt(t.follow_up)}) geçti: önce nedenini girin")
        raise TaskError(f"Termin ({_txt(t.plan_end)}) geçti: önce nedenini girin")
    if target:
        add_delay(s, who, t.id, late["reason"], late.get("note", ""), stage="TARGET")
    if due:
        if not action or len(_text(action, 200)) < 3 or not follow_up:
            raise TaskError("Termin geçti: gecikmeyi gidermek için sıradaki adımı ve takip tarihini de girin")
        add_delay(s, who, t.id, late["reason"], late.get("note", ""), action=action, follow_up=follow_up)


def set_progress(s: Session, who: dict, task_id: int, progress: int, note: str = "", next_action: str | None = None,
                 follow_up: date | None | str = "", version: int | None = None, late: dict | None = None):
    """The 'update' event: progress, a note, and (optionally) the next action and its follow-up date. A missed
    follow-up target or deadline needs its reason first (late = {reason, note}); a late start too."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("İlerlemeyi yalnız işin sorumlusu girer")
    if t.status not in (PLANNED, IN_PROGRESS):
        raise TaskError("Bu durumdaki işin ilerlemesi değiştirilemez")
    progress = int(progress)
    if not 0 <= progress <= 100:
        raise TaskError("İlerleme yüzdesi 0 ile 100 arasında olmalı")
    _explain(s, who, t, late, next_action, follow_up if follow_up != "" else t.follow_up)
    if t.status == PLANNED and progress > 0:
        start_task(s, who, task_id, late=late)
    if progress != t.progress:
        _log_change(s, t, u, "progress", f"%{t.progress}", f"%{progress}")
        t.progress = progress
        t.updated_at = clock.now()
    if note.strip():
        add_comment(s, who, task_id, note)
    _set_follow_up(s, t, u, next_action, follow_up)


def _set_follow_up(s: Session, t: Task, u: User, next_action: str | None, follow_up):
    """next_action None / follow_up "" = unchanged."""
    if next_action is not None and _text(next_action, 200) != (t.next_action or ""):
        _log_change(s, t, u, "next_action", t.next_action, _text(next_action, 200))
        t.next_action = _text(next_action, 200)
    if follow_up != "" and follow_up != t.follow_up:
        _log_change(s, t, u, "follow_up", t.follow_up, follow_up)
        t.follow_up = follow_up
    t.updated_at = clock.now()


def update_follow_up(s: Session, who: dict, task_id: int, next_action: str, follow_up: date | None, note: str = "",
                     version: int | None = None, late: dict | None = None):
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("Sıradaki adımı ve takip tarihini yalnız işin sorumlusu girer")
    if t.status not in ACTIVE:
        raise TaskError("Bu durumdaki işin takibi güncellenemez")
    if follow_up and follow_up < today():
        raise TaskError("Takip tarihi geçmiş bir gün olamaz")
    _explain(s, who, t, late, next_action, follow_up)
    _set_follow_up(s, t, u, next_action, follow_up)
    if note.strip():
        add_comment(s, who, task_id, note)


def complete_task(s: Session, who: dict, task_id: int, on: date | None = None, note: str = "", *, result: str = "",
                  solution: str = "", delay: dict | None = None, version: int | None = None,
                  unknown_start: bool = False, notify_owner: bool = True, request_approval: bool = False) -> str:
    """Reports the task done on `on` (default today) with its result (required). Finishing after the first deadline
    needs a delay reason: an existing delay record, or `delay` given here. Returns the new status: DONE when the task
    needs no approval or the person may approve it, WAITING_APPROVAL otherwise (the unit manager is notified)."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("İşi yalnız sorumlusu tamamlar")
    if t.status in (ON_HOLD, SUSPENDED):
        raise TaskError("Beklemedeki / askıdaki iş tamamlanamaz; önce devam ettirin")
    if t.status not in (PLANNED, IN_PROGRESS):
        raise TaskError("Bu iş tamamlanmaya uygun durumda değil")
    result = (result or note or "").strip()
    if len(result) < 3:
        raise TaskError("Yapılan işi / sonucu yazın")
    if solution not in ("", *SOLUTION_LABELS):
        raise TaskError("Geçersiz çözüm türü")
    end = _past_or_today(on, "Bitiş tarihi")
    if t.actual_start and end < t.actual_start:
        raise TaskError("Bitiş tarihi işin başladığı tarihten önce olamaz")
    if _needs_evidence(s, t) and not s.scalar(select(TaskFile.id).where(TaskFile.task_id == t.id,
                                                                        TaskFile.removed.is_(False))):
        raise TaskError("Bu işin kapanışı için kanıt gerekli: önce fotoğraf veya belge ekleyin")
    first = t.first_due or t.plan_end
    if first and end > first and not s.scalar(select(TaskDelay.id).where(TaskDelay.task_id == t.id,
                                                                         TaskDelay.stage.in_(DEADLINE_STAGES))):
        if not delay:
            raise TaskError(f"İş ilk terminden ({_txt(first)}) sonra bitiyor: gecikme nedenini girin")
        add_delay(s, who, task_id, closing=True, **delay)
    old = t.status
    if not t.actual_start and not unknown_start:   # never started on record: it ran on its planned start (at the
        t.actual_start = min(end, t.plan_start or end)       # latest the end day)
        _log_change(s, t, u, "actual_start", "", t.actual_start)
    t.actual_end = end
    t.progress = 100
    t.result, t.solution = result[:TEXT_MAX], solution
    self_approve = manages(u, t) and can(u.role, "task_approve")
    if not request_approval and (self_approve or not t.needs_approval):
        t.status, t.approved_by, t.approved_at = DONE, u.username, clock.now()
    else:
        t.status = WAITING
    t.updated_at = clock.now()
    _log_change(s, t, u, "actual_end", "", end)
    _log_change(s, t, u, "result", "", result[:200])
    _log_change(s, t, u, "status", STATUS_LABELS[old], STATUS_LABELS[t.status])
    _resolve_delays(s, t)
    _end_requests(s, t, u, "İş tamamlandı; talep geçersiz")
    if t.status == WAITING:
        for m in _managers_of(s, t):
            if m != u.id:
                notify(s, m, t, "APPROVAL", f"#{t.id} {t.title} · {u.full_name or u.username} tamamladı",
                       f"approval|{t.id}|{_stamp()}")
    elif notify_owner and t.owner_id and t.owner_id != u.id:   # closed by a manager: the owner learns it
        notify(s, t.owner_id, t, "APPROVED", f"#{t.id} {t.title}", f"approved|{t.id}|{_stamp()}")
    _log.info("TASK COMPLETE | #%s | %s | by %s", t.id, t.status, u.username)
    return t.status


def _evidence_rule(s: Session) -> str:
    from ..db import get_setting
    v = get_setting(s, "evidence_rule", "none")
    return v if v in EVIDENCE_RULES else "none"


def _needs_evidence(s: Session, t: Task) -> bool:
    """Closing needs a photo / document (the standard's D2): the setting says for which tasks — critical and OHS
    (category 'İş güvenliği' / İSG) tasks, every task, or none."""
    rule = _evidence_rule(s)
    if rule == "all":
        return True
    if rule == "critical":
        k = picklists.key(t.category or "")
        return t.priority == "CRITICAL" or "guvenlig" in k or k.startswith("isg")
    return False


def add_supporter(s: Session, who: dict, task_id: int, user_id: int):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not manages(u, t):
        raise TaskError("Destek personelini yalnız işin yöneticisi ekler")
    o = _check_owner(s, int(user_id) if str(user_id).isdigit() else None)
    if o is None or o == t.owner_id:
        raise TaskError("Destek verecek kişiyi seçin (işin sorumlusu dışında)")
    if s.scalar(select(TaskSupport.id).where(TaskSupport.task_id == t.id, TaskSupport.user_id == o)):
        raise TaskError("Bu kişi zaten destek veriyor")
    s.add(TaskSupport(task_id=t.id, user_id=o, username=u.username))
    s.flush()
    _log_change(s, t, u, "support", "", _names(s)[0].get(o, ""))
    if o != u.id:
        notify(s, o, t, "SUPPORT", f"#{t.id} {t.title} · destek vermeniz istendi", f"support|{t.id}|{o}|{_stamp()}")


def remove_supporter(s: Session, who: dict, task_id: int, user_id: int):
    u = actor(s, who)
    t = _get(s, u, task_id)
    if not manages(u, t):
        raise TaskError("Destek personelini yalnız işin yöneticisi çıkarır")
    x = s.scalar(select(TaskSupport).where(TaskSupport.task_id == t.id, TaskSupport.user_id == int(user_id)))
    if x is None:
        raise TaskError("Bu kişi destek vermiyor")
    _log_change(s, t, u, "support", _names(s)[0].get(x.user_id, ""), "çıkarıldı")
    s.delete(x)


def _end_requests(s: Session, t: Task, u: User, note: str):
    """Requests still waiting when the work ends (completed / cancelled) are closed: nothing is left to decide."""
    for r in s.scalars(select(TaskRequest).where(TaskRequest.task_id == t.id, TaskRequest.status == "OPEN")):
        r.status, r.decided_by, r.decided_at, r.decision_note = "REJECTED", u.username, clock.now(), note
    _seen(s, 0, t.id, "REQUEST")


def _resolve_delays(s: Session, t: Task):
    for x in s.scalars(select(TaskDelay).where(TaskDelay.task_id == t.id, TaskDelay.resolved_at.is_(None))):
        x.resolved_at = clock.now()


def approve_task(s: Session, who: dict, task_id: int, note: str = "", version: int | None = None):
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not (manages(u, t) and can(u.role, "task_approve")):
        raise TaskError("Bu işi onaylama yetkiniz yok")
    if t.status != WAITING:
        raise TaskError("Yalnız onay bekleyen bir iş onaylanabilir")
    t.status, t.approved_by, t.approved_at, t.updated_at = DONE, u.username, clock.now(), clock.now()
    _log_change(s, t, u, "approved", STATUS_LABELS[WAITING], STATUS_LABELS[DONE])
    _seen(s, 0, t.id, "APPROVAL")               # decided: no other approver is asked any more
    if note.strip():
        add_comment(s, who, task_id, note)
    if t.owner_id != u.id:
        notify(s, t.owner_id, t, "APPROVED", f"#{t.id} {t.title}", f"approved|{t.id}|{_stamp()}")


def return_task(s: Session, who: dict, task_id: int, note: str, version: int | None = None):
    """Sends a completed task back to its owner (not accepted): IN_PROGRESS again, the end date is cleared."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not (manages(u, t) and can(u.role, "task_approve")):
        raise TaskError("Bu işi geri gönderme yetkiniz yok")
    if t.status != WAITING:
        raise TaskError("Yalnız onay bekleyen bir iş geri gönderilebilir")
    if len((note or "").strip()) < 3:
        raise TaskError("Geri gönderme nedenini yazın")
    old_end = t.actual_end
    t.status, t.actual_end, t.progress, t.updated_at = IN_PROGRESS, None, min(t.progress, 90), clock.now()
    _log_change(s, t, u, "returned", _txt(old_end), note.strip())
    _seen(s, 0, t.id, "APPROVAL")
    add_comment(s, who, task_id, "Geri gönderildi: " + note.strip())
    if t.owner_id != u.id:
        notify(s, t.owner_id, t, "RETURNED", f"#{t.id} {t.title}: {note.strip()}", f"returned|{t.id}|{_stamp()}")


def cancel_task(s: Session, who: dict, task_id: int, reason: str, notify_owner: bool = True,
                version: int | None = None):
    """Cancels an open task, or rejects / withdraws a proposal (with a reason)."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not (manages(u, t) or (t.status == PROPOSED and t.created_by == u.username)):
        raise TaskError("Bu işi iptal etme yetkiniz yok")
    if t.status not in (PROPOSED, *OPEN):
        raise TaskError("Yalnız açık bir iş iptal edilebilir")
    reason = " ".join((reason or "").split())
    if len(reason) < 3:
        raise TaskError("İptal nedenini yazın")
    old = t.status
    t.status, t.cancel_reason, t.updated_at = CANCELLED, reason[:200], clock.now()
    _log_change(s, t, u, "cancelled", STATUS_LABELS[old], reason)
    _close_hold(s, t, u, "İptal edildi")
    _resolve_delays(s, t)
    _end_requests(s, t, u, "İş iptal edildi")
    from ..models import TaskAction
    for a in s.scalars(select(TaskAction).where(TaskAction.task_id == t.id, TaskAction.status == "OPEN")):
        a.status, a.done_note = "CANCELLED", "İş iptal edildi"
    _seen(s, 0, t.id, "PLAN")
    if notify_owner and t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "CANCELLED", f"#{t.id} {t.title}: {reason}", f"cancelled|{t.id}|{_stamp()}")


def reopen_task(s: Session, who: dict, task_id: int, note: str, version: int | None = None,
                plan_end: date | None = None):
    """A closed (done / cancelled) task goes back to IN_PROGRESS (PLANNED if the work never started); its end date
    and approval are cleared (history keeps them). The rework needs a deadline of its own when the current one has
    passed (plan_end, the reopening reason is its reason); the first deadline stays as it was."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not manages(u, t):
        raise TaskError("Bu işi yeniden açma yetkiniz yok")
    if t.status not in CLOSED:
        raise TaskError("Yalnız kapanmış bir iş yeniden açılabilir")
    note = (note or "").strip()
    if len(note) < 3:
        raise TaskError("Yeniden açma nedenini yazın")
    if plan_end is not None and plan_end < today():
        raise TaskError("Yeni termin geçmiş bir gün olamaz")
    if plan_end is None and t.plan_end and t.plan_end < today():
        raise TaskError(f"Termin ({_txt(t.plan_end)}) geçmiş: yeniden açılan iş için yeni termin girin")
    old = t.status
    started = bool(t.actual_start) or old == DONE
    t.status = IN_PROGRESS if started else PLANNED
    t.actual_end, t.approved_by, t.approved_at, t.cancel_reason = None, "", None, ""
    if t.first_due is None:                       # a rejected proposal reopened: it is assigned now
        t.first_due = plan_end or t.plan_end
    if started and not t.actual_start:
        t.actual_start = today()
    t.progress = min(t.progress, 90) if started else 0
    t.updated_at = clock.now()
    _log_change(s, t, u, "reopened", STATUS_LABELS[old], note)
    add_comment(s, who, task_id, "Yeniden açıldı: " + note)
    if plan_end is not None and plan_end != t.plan_end:
        _check_plan(t.plan_start, plan_end)
        _log_change(s, t, u, "plan_end", t.plan_end, plan_end)
        add_comment(s, who, task_id, f"Termin değişti: {_txt(t.plan_end)} → {_txt(plan_end)}. Neden: {note}")
        t.plan_end = plan_end
    if t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "REOPENED", f"#{t.id} {t.title}: {note} · termin {_txt(t.plan_end)}",
               f"reopened|{t.id}|{_stamp()}")


# ---------------------------------------------------------------- hold, suspend, resume
def _open_hold(s: Session, t: Task) -> TaskHold | None:
    return s.scalar(select(TaskHold).where(TaskHold.task_id == t.id, TaskHold.ended_at.is_(None))
                    .order_by(TaskHold.id.desc()))


def _close_hold(s: Session, t: Task, u: User, note: str):
    h = _open_hold(s, t)
    if h is not None:
        h.ended_at, h.end_username, h.end_note = clock.now(), u.username, note[:200]


def hold_task(s: Session, who: dict, task_id: int, reason: str, party: str = "", follow_up: date | None = None,
              version: int | None = None):
    """The work cannot go on (waiting for a part, a service, another unit…): ON_HOLD. The deadline does not stop."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("İşi yalnız sorumlusu bekletir")
    if t.status not in (PLANNED, IN_PROGRESS):
        raise TaskError("Yalnız planlanmış veya devam eden iş bekletilebilir")
    reason = _text(reason, 200)
    if len(reason) < 3:
        raise TaskError("Bekleme nedenini yazın")
    if follow_up and follow_up < today():
        raise TaskError("Takip tarihi geçmiş bir gün olamaz")
    old = t.status
    s.add(TaskHold(task_id=t.id, kind="HOLD", username=u.username, reason=reason, party=_text(party, 120)))
    t.status, t.updated_at = ON_HOLD, clock.now()
    if follow_up:
        t.follow_up = follow_up
    t.next_action = _text(f"Bekleniyor: {party or reason}", 200)
    _log_change(s, t, u, "hold", STATUS_LABELS[old], reason)
    for m in _managers_of(s, t):
        if m != u.id:
            notify(s, m, t, "HOLD", f"#{t.id} {t.title}: {reason}", f"hold|{t.id}|{_stamp()}")


def suspend_task(s: Session, who: dict, task_id: int, reason: str, version: int | None = None):
    """A manager stops a task for now (a decision, not an obstacle): SUSPENDED. The first deadline stays."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not manages(u, t):
        raise TaskError("İşi yalnız yöneticisi askıya alabilir")
    if t.status not in (PLANNED, IN_PROGRESS, ON_HOLD):
        raise TaskError("Bu iş askıya alınamaz")
    reason = _text(reason, 200)
    if len(reason) < 3:
        raise TaskError("Askıya alma nedenini yazın")
    old = t.status
    _close_hold(s, t, u, "Askıya alındı")
    s.add(TaskHold(task_id=t.id, kind="SUSPEND", username=u.username, reason=reason))
    t.status, t.updated_at = SUSPENDED, clock.now()
    _log_change(s, t, u, "suspend", STATUS_LABELS[old], reason)
    if t.owner_id and t.owner_id != u.id:
        notify(s, t.owner_id, t, "SUSPENDED", f"#{t.id} {t.title}: {reason}", f"suspend|{t.id}|{_stamp()}")


def resume_task(s: Session, who: dict, task_id: int, note: str, version: int | None = None):
    """The obstacle is gone / the decision is lifted: back to IN_PROGRESS (or PLANNED if it never started)."""
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if t.status == ON_HOLD and not does(u, t) or t.status == SUSPENDED and not manages(u, t):
        raise TaskError("Bu işi devam ettirme yetkiniz yok")
    if t.status not in (ON_HOLD, SUSPENDED):
        raise TaskError("Yalnız bekleyen veya askıdaki iş devam ettirilir")
    note = _text(note, 200)
    if len(note) < 3:
        raise TaskError("Engelin nasıl çözüldüğünü yazın")
    old = t.status
    _close_hold(s, t, u, note)
    t.status, t.updated_at = (IN_PROGRESS if t.actual_start else PLANNED), clock.now()
    if (t.next_action or "").startswith("Bekleniyor:"):
        t.next_action = ""
    _log_change(s, t, u, "resume", STATUS_LABELS[old], note)
    tell = _managers_of(s, t) if old == ON_HOLD else [t.owner_id]   # hold: the managers; suspension: the owner
    for m in tell:
        if m and m != u.id:
            notify(s, m, t, "RESUMED", f"#{t.id} {t.title}: {note}", f"resumed|{t.id}|{m}|{_stamp()}")


# ---------------------------------------------------------------- delays
def add_delay(s: Session, who: dict, task_id: int, reason: str, note: str, action: str = "",
              follow_up: date | None = None, source_kind: str = "", source: str = "", impact: str = "",
              action_owner_id: int | None = None, revised_due: date | None = None, closing: bool = False,
              version: int | None = None, stage: str = "DUE") -> int:
    """A delay record (the standard's §7): reason code, explanation, source, impact, action, who acts, follow-up and
    optionally a revised deadline — applied at once by a manager, asked for (request) by the person doing it. A new
    record resolves the previous one (a new period; nothing is deleted). `closing`: given while completing a late
    task (no action / follow-up needed then). `stage`: what was missed (DELAY_STAGES); a late start or a missed
    follow-up target needs only the reason and its explanation."""
    u = actor(s, who)
    stage = "FINISH" if closing else stage
    if stage not in DELAY_STAGES:
        raise TaskError("Geçersiz gecikme türü")
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("Gecikme kaydını yalnız işin sorumlusu girer")
    if t.status not in ACTIVE:
        raise TaskError("Bu durumdaki iş için gecikme kaydı girilemez")
    reason_label = delay_reasons.labels(s, active_only=True).get(reason)
    if reason_label is None:
        raise TaskError("Gecikme nedenini listeden seçin")
    note = (note or "").strip()
    if len(note) < 3:
        raise TaskError("Gecikmenin açıklamasını yazın")
    if source_kind not in ("", *SOURCE_KINDS):
        raise TaskError("Geçersiz gecikme kaynağı")
    action = _text(action, 200)
    if stage == "DUE":
        if len(action) < 3:
            raise TaskError("Gecikmeyi gidermek için yapılacak aksiyonu yazın")
        if follow_up is None:
            raise TaskError("Takip tarihini girin")
        if follow_up < today():
            raise TaskError("Takip tarihi geçmiş bir gün olamaz")
    if stage in DEADLINE_STAGES:
        _resolve_delays(s, t)                          # a new period of the deadline's delay
    missed = {"START": t.plan_start, "TARGET": t.follow_up}.get(stage, t.plan_end)
    x = TaskDelay(task_id=t.id, username=u.username, reason=reason, note=note[:TEXT_MAX], source_kind=source_kind,
                  source=_text(source, 120), impact=_text(impact, 200), action=action, stage=stage,
                  action_owner_id=_check_user(s, action_owner_id, "Aksiyon sorumlusu") or t.owner_id,
                  revised_due=revised_due, follow_up=follow_up, due_at_record=missed,
                  resolved_at=clock.now() if stage in ("START", "TARGET") else None)
    s.add(x)
    s.flush()
    _log_change(s, t, u, "delay", "", f"{DELAY_STAGES[stage]} · {reason} {reason_label}")
    if stage == "DUE":
        _set_follow_up(s, t, u, action, follow_up)
    _seen(s, u.id, t.id, "NO_REASON")
    if revised_due and revised_due != t.plan_end:
        why = f"{reason} {reason_label}: {note}"
        if manages(u, t):
            update_task(s, who, task_id, reason=why, plan_end=revised_due)
        else:
            request_change(s, who, task_id, "DUE", revised_due.isoformat(), why)
    return x.id


# ---------------------------------------------------------------- requests (asked by the worker, decided by a manager)
def request_change(s: Session, who: dict, task_id: int, kind: str, value: str, reason: str,
                   version: int | None = None) -> int:
    u = actor(s, who)
    t = _get(s, u, task_id, version)
    if not does(u, t):
        raise TaskError("Talebi yalnız işin sorumlusu yapar")
    if t.status not in ACTIVE:
        raise TaskError("Bu durumdaki iş için talep açılamaz")
    if kind not in REQUEST_LABELS:
        raise TaskError("Geçersiz talep türü")
    reason = (reason or "").strip()
    if len(reason) < 3:
        raise TaskError("Talebin gerekçesini yazın")
    if kind in ("DUE", "STOP"):
        try:
            due = date.fromisoformat(str(value))
        except ValueError:
            raise TaskError("Tarih geçersiz") from None
        if due < today():
            raise TaskError("Tarih geçmiş bir gün olamaz")
        if kind == "DUE":
            _check_plan(t.plan_start, due)
        value = due.isoformat()
    elif kind in ("TRANSFER", "SUPPORT"):
        o = _check_owner(s, int(value) if str(value).isdigit() else None)
        if o is None or o == t.owner_id:
            raise TaskError("İşin devredileceği kişiyi seçin" if kind == "TRANSFER" else "Destek verecek kişiyi seçin")
        value = str(o)
    elif kind == "PRIORITY":
        if value not in PRIORITY_LABELS or value == t.priority:
            raise TaskError("Yeni önceliği seçin")
    elif kind == "CANCEL":
        value = ""
    else:                                          # PART / SERVICE: what is needed, in a few words
        value = _text(value, 40)
        if len(value) < 2:
            raise TaskError("Ne gerektiğini kısaca yazın")
    if s.scalar(select(TaskRequest.id).where(TaskRequest.task_id == t.id, TaskRequest.kind == kind,
                                             TaskRequest.status == "OPEN")):
        raise TaskError("Bu iş için karar bekleyen aynı türde bir talep zaten var")
    r = TaskRequest(task_id=t.id, kind=kind, username=u.username, value=value, reason=reason[:TEXT_MAX])
    s.add(r)
    s.flush()
    _log_change(s, t, u, "request", "", f"{REQUEST_LABELS[kind]}: {_request_dict(r, View(s))['shown']}")
    for m in _managers_of(s, t):
        if m != u.id:
            notify(s, m, t, "REQUEST", f"#{t.id} {t.title} · {REQUEST_LABELS[kind]} talebi", f"req|{r.id}")
    return r.id


def decide_request(s: Session, who: dict, request_id: int, approve: bool, note: str = ""):
    """Approve: the new deadline / owner is applied (with the request's reason in the history). Reject: with a note."""
    u = actor(s, who)
    r = s.get(TaskRequest, request_id)
    if r is None:
        raise TaskError("Talep bulunamadı")
    t = _get(s, u, r.task_id)
    if not manages(u, t):
        raise TaskError("Bu talebi karara bağlama yetkiniz yok")
    if r.status != "OPEN":
        raise TaskError("Bu talep zaten karara bağlanmış")
    note = (note or "").strip()
    if not approve and len(note) < 3:
        raise TaskError("Reddetme gerekçesini yazın")
    if approve:
        if t.status not in ACTIVE:
            raise TaskError("İş artık açık değil; talep onaylanamaz")
        if r.kind == "DUE":
            update_task(s, who, t.id, reason=f"Talep ({r.username}): {r.reason}", plan_end=date.fromisoformat(r.value))
        elif r.kind == "TRANSFER":
            update_task(s, who, t.id, owner_id=int(r.value), engineer_form=True)
        elif r.kind == "SUPPORT":
            add_supporter(s, who, t.id, int(r.value))
        elif r.kind == "PRIORITY":
            update_task(s, who, t.id, priority=r.value)
        elif r.kind == "CANCEL":
            r.status = "APPROVED"                  # decided before the task closes (a closed task's requests end)
            r.decided_by, r.decided_at, r.decision_note = u.username, clock.now(), note[:200]
            cancel_task(s, who, t.id, f"Talep ({r.username}): {r.reason}"[:200])
        else:                                      # part / service / stop: the manager arranges it — an action
            from . import risks
            due = date.fromisoformat(r.value) if r.kind == "STOP" else today() + timedelta(days=3)
            risks.add_action(s, who, t.id, f"{REQUEST_LABELS[r.kind]}: {r.value or r.reason}"[:200], u.id, due)
    if r.status == "OPEN":
        r.status = "APPROVED" if approve else "REJECTED"
        r.decided_by, r.decided_at, r.decision_note = u.username, clock.now(), note[:200]
    _log_change(s, t, u, "decision", REQUEST_LABELS.get(r.kind, r.kind), "onaylandı" if approve else f"reddedildi: {note}")
    _seen(s, 0, t.id, "REQUEST")
    asker = s.scalar(select(User.id).where(User.username == r.username))
    if asker and asker != u.id:
        notify(s, asker, t, "DECIDED", f"#{t.id} {REQUEST_LABELS.get(r.kind)}: " +
               ("onaylandı" if approve else f"reddedildi — {note}"), f"decided|{r.id}")


def to_decide(s: Session, who: dict) -> list[dict]:
    """Plans and closings waiting for this user's approval: what they see and manage (a manager sees every unit but
    decides for their own)."""
    u = actor(s, who)
    if not can(u.role, "task_approve"):
        return []
    return [r for r in list_tasks(s, who, view="waiting") if _manages_fields(u, r["department_id"], r["created_by"])]


def open_requests(s: Session, who: dict) -> list[dict]:
    """Requests waiting for this user's decision."""
    u = actor(s, who)
    v = View(s)
    out = []
    for r in s.scalars(select(TaskRequest).where(TaskRequest.status == "OPEN").order_by(TaskRequest.id)):
        t = s.get(Task, r.task_id)
        if t is not None and manages(u, t):
            d = _request_dict(r, v)
            d["title"], d["owner"] = t.title, v.users.get(t.owner_id, "")
            out.append(d)
    return out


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
    if not (works(u, t) or (t.status in OPEN and _supports(u, t)) or (t.status == PROPOSED
                                                                       and t.created_by == u.username)):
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
def summary(s: Session, who: dict, department_id: int | None = None, owner_id: int | None = None,
            rows: list[dict] | None = None) -> dict:
    """Dashboard numbers over the tasks the user may see. The buckets do not overlap:
    total = done + ongoing + overdue + cancelled + proposed. `priority` counts open high / critical tasks.
    Completion = done / (done + open) (cancelled and proposals apart); on time = finished by the FIRST deadline /
    finished with a first deadline (the standard's §5)."""
    if rows is None:
        rows = list_tasks(s, who, view="all", department_id=department_id, owner_id=owner_id, limit=10 ** 9)
    done = sum(1 for r in rows if r["status"] == DONE)
    cancelled = sum(1 for r in rows if r["status"] == CANCELLED)
    proposed = sum(1 for r in rows if r["status"] == PROPOSED)
    overdue = sum(1 for r in rows if r["overdue"])
    ongoing = sum(1 for r in rows if r["status"] in OPEN and not r["overdue"])
    judged = [r for r in rows if r["on_time"] is not None]
    return {"total": len(rows), "done": done, "ongoing": ongoing, "overdue": overdue, "cancelled": cancelled,
            "proposed": proposed, "open": ongoing + overdue,
            "waiting": sum(1 for r in rows if r["status"] in (WAITING, PROPOSED)),
            "hold": sum(1 for r in rows if r["status"] in (ON_HOLD, SUSPENDED)),
            "due_soon": sum(1 for r in rows if r["due_soon"]),
            "priority": sum(1 for r in rows if r["status"] in OPEN and r["priority"] in ("HIGH", "CRITICAL")),
            "delay_missing": sum(1 for r in rows if r["delay_missing"]),
            "completion_rate": rate(done, done + ongoing + overdue),
            "on_time_rate": rate(sum(1 for r in judged if r["on_time"]), len(judged))}


def _avg(values: list) -> float | None:
    vals = [x for x in values if x is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def group_counts(s: Session, who: dict, by: str = "department", rows: list[dict] | None = None) -> list[dict]:
    """Per unit / line / owner / category / machine: total, done, open by state (not started, going on, on hold,
    overdue), high / critical open, cancelled; completion and first-deadline rates; average given time (T0 − created)
    and time to finish (end − created) in work days; delay days. Counts of tasks, never a score of people."""
    key = {"department": "department", "owner": "owner", "category": "category", "place": "place",
           "machine": "machine"}[by]
    groups: dict[str, dict] = {}
    if rows is None:
        rows = list_tasks(s, who, view="all", limit=10 ** 9)
    for r in rows:
        if r["status"] == PROPOSED:
            continue
        name = r[key] or "—"
        g = groups.setdefault(name, {"name": name, "total": 0, "done": 0, "ongoing": 0, "overdue": 0,
                                     "cancelled": 0, "not_started": 0, "in_progress": 0, "hold": 0, "waiting": 0,
                                     "high_open": 0, "judged": 0, "on_time": 0, "late_days": 0,
                                     "_given": [], "_finish": []})
        g["total"] += 1
        st = r["status"]
        if st == DONE:
            g["done"] += 1
        elif st == CANCELLED:
            g["cancelled"] += 1
        elif r["overdue"]:
            g["overdue"] += 1
        else:
            g["ongoing"] += 1
        if st in OPEN:
            g["not_started"] += st == PLANNED
            g["in_progress"] += st == IN_PROGRESS
            g["hold"] += st in (ON_HOLD, SUSPENDED)
            g["waiting"] += st == WAITING
            g["high_open"] += r["priority"] in ("HIGH", "CRITICAL")
        if r["on_time"] is not None:
            g["judged"] += 1
            g["on_time"] += 1 if r["on_time"] else 0
        if st != CANCELLED:
            g["late_days"] += r["late_first"] or 0
            g["_given"].append(r["given_days"])
            if r["actual_end"]:
                g["_finish"].append(r["age_days"])
    out = []
    for g in groups.values():
        open_ = g["ongoing"] + g["overdue"]
        g["open"] = open_
        g["finished"] = g["judged"]
        g["completion_rate"] = rate(g["done"], g["done"] + open_)
        g["on_time_rate"] = rate(g["on_time"], g["judged"])
        g["given_avg"] = _avg(g.pop("_given"))
        g["finish_avg"] = _avg(g.pop("_finish"))
        out.append(g)
    return sorted(out, key=lambda g: (-g["total"], g["name"]))


def trend(s: Session, who: dict, weeks: int = 12, rows: list[dict] | None = None) -> dict:
    """Per week (Monday) for the last `weeks` weeks: tasks opened, tasks finished (actual end), of those finished after
    the first deadline, and the open tasks at the end of each week. {labels, created, finished, late, open}"""
    start = today() - timedelta(days=today().weekday() + 7 * (weeks - 1))
    labels = [start + timedelta(days=7 * i) for i in range(weeks)]
    created, finished, late = [0] * weeks, [0] * weeks, [0] * weeks
    if rows is None:
        rows = list_tasks(s, who, view="all", limit=10 ** 9)
    week_ends = [lb + timedelta(days=6) for lb in labels]
    open_at = [0] * weeks
    for r in rows:
        if r["status"] == PROPOSED:
            continue
        c = r["created_at"].date() if r["created_at"] else None
        if c and c >= start:
            created[min(weeks - 1, (c - start).days // 7)] += 1
        e = r["actual_end"]
        if e and e >= start and r["status"] in (DONE, WAITING):
            i = min(weeks - 1, (e - start).days // 7)
            finished[i] += 1
            late[i] += 1 if r["on_time"] is False else 0
        closed_on = e or (r["updated_at"].date() if r["status"] == CANCELLED and r["updated_at"] else None)
        for i, week_end in enumerate(week_ends):
            if c and c <= week_end and (closed_on is None or closed_on > week_end):
                open_at[i] += 1
    return {"labels": labels, "created": created, "finished": finished, "late": late, "open": open_at}


TIMELINE_GROUPS = {"department": ("department", "Birimi yok"), "owner": ("owner", "Sorumlusu yok"),
                   "place": ("place", "Hat / bölge yok")}


def bar_style(r: dict) -> dict:
    """How a task's bar looks on the time line (desktop and web alike): tone, hatched (held / suspended), dashed (a
    proposal not planned yet)."""
    tone = ("danger" if r["overdue"] else {DONE: "success", CANCELLED: "muted", WAITING: "warning", ON_HOLD: "warning",
                                            SUSPENDED: "muted", PROPOSED: "muted"}.get(r["status"], "primary"))
    return {"tone": tone, "hatch": r["status"] in (ON_HOLD, SUSPENDED), "dashed": r["status"] == PROPOSED}


def timeline(s: Session, who: dict, start: date, end: date, group: str = "", **filters) -> list[dict]:
    """Tasks that touch [start, end] (calendar / Gantt): the planned span and, if any, the actual span; each with its
    bar style. group (department / owner / place): sorted by the group's name ("group"), the ones without one last."""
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
        r["bar"] = bar_style(r)
        out.append(r)
    key, none = TIMELINE_GROUPS.get(group, (None, ""))
    for r in out:
        r["group"] = (r[key] or none) if key else ""
    return sorted(out, key=lambda r: (bool(key) and not r[key], r["group"].casefold(), r["plan_start"] or r["plan_end"],
                                      r["id"]))


# ---------------------------------------------------------------- notifications
def reminders(s: Session, on: date | None = None) -> int:
    """Daily job (background, also the web server). Each reminder once per task and deadline / date (a new deadline
    reminds again); the thresholds are settings:
      - 'due soon' (work days before the deadline) → the owner;
      - overdue → the owner and the unit manager; 'delay reason missing' → the owner;
      - overdue for `escalate_days` work days (7) → the unit manager again; for `escalate_top_days` (15) → every manager and administrator;
      - a critical task overdue → the unit manager at once (with the overdue message);
      - follow-up date passed → the owner and whoever owns the delay action.
    Returns how many were written."""
    v = View(s, on)
    on = v.on
    esc, esc_top = _int_setting(s, "escalate_days", 7), _int_setting(s, "escalate_top_days", 15)
    top = list(s.scalars(select(User.id).where(User.role.in_(("DEPT_MANAGER", "ADMIN")), User.active.is_(True))))
    n = 0
    for t in s.scalars(select(Task).where(Task.status.in_(ACTIVE), Task.plan_end.is_not(None))):
        f = facts(t, v)
        if f["overdue"]:
            text = f"#{t.id} {t.title} · " + (f"{f['late_days']} iş günü gecikti" if f["late_days"] else "gecikti")
            for uid in {t.owner_id, *_managers_of(s, t)}:
                n += notify(s, uid, t, "OVERDUE", text, f"overdue|{t.id}|{t.plan_end}")
            if f["delay_missing"]:
                n += notify(s, t.owner_id, t, "NO_REASON", f"#{t.id} {t.title} · gecikme nedenini ve aksiyonu girin",
                            f"noreason|{t.id}|{t.plan_end}")
            if esc and f["late_days"] >= esc:
                for uid in _managers_of(s, t):
                    n += notify(s, uid, t, "ESCALATE", f"#{t.id} {t.title} · {f['late_days']} iş günü gecikmede",
                                f"esc|{t.id}|{t.plan_end}")
            if esc_top and f["late_days"] >= esc_top:
                for uid in top:
                    n += notify(s, uid, t, "ESCALATE", f"#{t.id} {t.title} · {f['late_days']} iş günü gecikmede — "
                                                       f"yönetim aksiyonu", f"esctop|{t.id}|{t.plan_end}")
        elif f["due_soon"]:
            text = f"#{t.id} {t.title} · " + fmt.due_text(t.plan_end, f["days_left"], f["due_today"])
            n += notify(s, t.owner_id, t, "DUE_SOON", text, f"due|{t.id}|{t.plan_end}")
        if f["follow_up_late"]:
            d = s.scalar(select(TaskDelay).where(TaskDelay.task_id == t.id, TaskDelay.resolved_at.is_(None)))
            for uid in {t.owner_id, d.action_owner_id if d else None}:
                n += notify(s, uid, t, "FOLLOW_UP", f"#{t.id} {t.title} · takip tarihi {_txt(t.follow_up)} geçti",
                            f"follow|{t.id}|{t.follow_up}")
    from . import risks                           # actions and decisions past their dates
    return n + risks.reminders(s, on)


def _int_setting(s: Session, key: str, default: int) -> int:
    from ..db import get_setting
    try:
        return max(0, min(365, int(get_setting(s, key, str(default)))))
    except ValueError:
        return default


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
    """What to do first (the standard's P01): a missing delay reason, follow-up due, overdue (the latest the most),
    due today, new; then by deadline and priority; waiting for approval last (out of the owner's hands)."""
    return (r["status"] in (WAITING, PROPOSED), not r["delay_missing"], not r["follow_up_late"], not r["overdue"],
            -r["late_days"] if r["overdue"] else 0, r["days_left"] != 0, r["plan_end"] or date.max,
            PRIORITY_ORDER.get(r["priority"], 9))


def my_panel(s: Session, who: dict) -> dict:
    """The user's own home page, computed for the user who asks:
    - notices: unread notifications (a newly assigned task appears here at once);
    - mine: the user's open tasks and proposals, what to do first on top; 'new' = assigned and not opened yet;
    - approve: what waits for the user's decision (closing approval, plan approval) and requests;
    - assigned: open tasks the user opened for someone else, with whether the owner has seen them
      (seen = the owner opened or worked on the task; None = no notification was sent);
    - week: this week's deadlines per day; status: the user's tasks by state; counts for the tiles."""
    u = actor(s, who)
    v = View(s)
    on = v.on
    week_start = on - timedelta(days=on.weekday())
    week_end = week_start + timedelta(days=6)
    unread = list(s.scalars(select(Notification).where(Notification.user_id == u.id, Notification.read_at.is_(None))
                            .order_by(Notification.id.desc()).limit(30)))
    fresh = {n.task_id for n in s.scalars(select(Notification).where(
        Notification.user_id == u.id, Notification.read_at.is_(None), Notification.kind == "ASSIGNED"))}
    mine = []
    for t in s.scalars(select(Task).where(or_((Task.owner_id == u.id) & Task.status.in_(OPEN),
                                              (Task.created_by == u.username) & (Task.status == PROPOSED)))):
        d = to_dict(t, v)
        d["new"] = t.id in fresh
        mine.append(d)
    mine.sort(key=_my_order)
    approve = []
    if can(u.role, "task_approve"):
        approve = to_decide(s, who)
        approve.sort(key=lambda r: (r["status"] != PROPOSED, r["actual_end"] or r["created_at"].date()))
    requests = open_requests(s, who) if can(u.role, "task_create") else []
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
            d = to_dict(t, v)
            key = (t.id, t.owner_id)
            d["seen"] = None if key not in seen else seen[key] is not None
            d["seen_at"] = seen.get(key)
            assigned.append(d)
        assigned.sort(key=lambda r: (r["seen"] is not False, _my_order(r)))   # not seen yet first
    all_mine = list(s.scalars(select(Task).where(Task.owner_id == u.id)))
    status = {"done": sum(t.status == DONE for t in all_mine)}
    open_rows = [r for r in mine if r["status"] in OPEN]
    status.update({"overdue": sum(r["overdue"] for r in open_rows),
                   "hold": sum(r["status"] in (ON_HOLD, SUSPENDED) and not r["overdue"] for r in open_rows),
                   "ongoing": sum(r["status"] not in (ON_HOLD, SUSPENDED) and not r["overdue"] for r in open_rows)})
    week = [0] * 7
    for r in open_rows:
        if r["plan_end"] and week_start <= r["plan_end"] <= week_end:
            week[(r["plan_end"] - week_start).days] += 1
    counts = {"overdue": status["overdue"],
              "today": sum(1 for r in open_rows if r["plan_end"] == on),
              "week": sum(1 for r in open_rows if not r["overdue"] and r["status"] != WAITING and r["plan_end"]
                          and r["plan_end"] <= week_end),
              "ongoing": sum(r["status"] == IN_PROGRESS for r in open_rows),
              "hold": sum(r["status"] in (ON_HOLD, SUSPENDED) for r in open_rows),
              "done": status["done"], "new": sum(r["new"] for r in mine), "open": len(open_rows),
              "delay_missing": sum(r["delay_missing"] for r in open_rows),
              "follow_up_late": sum(r["follow_up_late"] for r in open_rows),
              "approve": len(approve) + len(requests), "assigned": len(assigned),
              "unseen": sum(r["seen"] is False for r in assigned),
              "assigned_late": sum(r["overdue"] for r in assigned),
              "unread": unread_count(s, who) if len(unread) == 30 else len(unread)}
    return {"notices": [{"id": n.id, "task_id": n.task_id, "ts": n.ts, "kind": n.kind,
                         "title": NOTIFY_LABELS.get(n.kind, n.kind), "text": n.text, "read": False} for n in unread],
            "mine": mine, "approve": approve, "requests": requests, "assigned": assigned, "counts": counts,
            "week_start": week_start, "week_end": week_end, "week": week, "status": status}


def mark_read(s: Session, who: dict, ids: list[int] | None = None) -> int:
    """Marks the user's notifications read (all when ids is None). Returns how many changed."""
    u = actor(s, who)
    q = select(Notification).where(Notification.user_id == u.id, Notification.read_at.is_(None))
    if ids is not None:
        q = q.where(Notification.id.in_(ids))
    n = 0
    for x in s.scalars(q):
        x.read_at = clock.now()
        n += 1
    return n


# ---------------------------------------------------------------- lists for forms
def assignable_users(s: Session, who: dict, department_id: int | None = None) -> list[dict]:
    """Active users a task can be assigned to (the given department first)."""
    actor(s, who)
    users = list(s.scalars(select(User).where(User.active.is_(True)).order_by(User.full_name, User.username)))
    users.sort(key=lambda x: (department_id is not None and x.department_id != department_id,
                              (x.full_name or x.username).lower()))
    counts = Counter((u.full_name or u.username).casefold() for u in users)
    choices = []
    for user in users:
        name = user.full_name or user.username
        if counts[name.casefold()] > 1:
            name = f"{name} ({user.username})"
        choices.append({"id": user.id, "name": name, "department_id": user.department_id, "role": user.role})
    return choices


def integrity(s: Session) -> list[str]:
    """Consistency of the stored tasks (the DB guards make these impossible; this finds data written around them).
    Empty list = all good."""
    problems = []
    for t in s.scalars(select(Task)):
        if t.status not in (PROPOSED, CANCELLED) and t.first_due is None:
            problems.append(f"#{t.id}: ilk termin yok")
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
