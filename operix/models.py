# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Database models.

The heart of the app is the Task (iş): who does what, by when, in which department, with which priority. A task is
never deleted (it is cancelled instead) and every change of it is written to TaskLog, an append-only, sealed history.
"Overdue" is never stored: it is computed from the planned end date and today (services/tasks.py)."""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from . import clock


class Base(DeclarativeBase):
    pass


class Department(Base):
    """A unit of the company (Bakım, Üretim, İdari İşler…). Never deleted while tasks refer to it: taken out of use."""
    __tablename__ = "department"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    manager_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)


class PickValue(Base):
    """Shared pick-list value (task category, place…): picked from the list, so one thing is never spelled two ways."""
    __tablename__ = "pick_value"
    __table_args__ = (UniqueConstraint("kind", "value"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(80), index=True)       # "category" | "place"
    value: Mapped[str] = mapped_column(String(120))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[str] = mapped_column(String(60), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)


class PlaceDepartment(Base):
    """Which departments work in a unit / line (a pick_value of kind 'place'). A unit / line without any row here is
    shared: offered to every department."""
    __tablename__ = "place_department"
    place_id: Mapped[int] = mapped_column(ForeignKey("pick_value.id"), primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("department.id"), primary_key=True, index=True)


class EngineerArea(Base):
    __tablename__ = "engineer_area"
    __table_args__ = (UniqueConstraint("user_id", "place_id", "machine_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    place_id: Mapped[int] = mapped_column(ForeignKey("pick_value.id"))
    machine_id: Mapped[int | None] = mapped_column(ForeignKey("pick_value.id"), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class User(Base):
    __tablename__ = "app_user"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    full_name: Mapped[str] = mapped_column(String(80), default="")
    role: Mapped[str] = mapped_column(String(12), default="STAFF")
    department_id: Mapped[int | None] = mapped_column(ForeignKey("department.id", use_alter=True), nullable=True)
    email: Mapped[str] = mapped_column(String(120), default="", server_default="")   # task notifications
    password_hash: Mapped[str] = mapped_column(String(200))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    must_change: Mapped[bool] = mapped_column(Boolean, default=False)
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    pages_json: Mapped[str | None] = mapped_column(Text, nullable=True)   # pages chosen by the admin (None = role default)
    web_access: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")   # may sign in to the web UI


class Task(Base):
    """A job / task / project step. Status flow (services/tasks.py):
        PROPOSED → PLANNED → IN_PROGRESS ⇄ ON_HOLD → WAITING_APPROVAL → DONE   (SUSPENDED by a manager; any open
        status → CANCELLED). DONE and WAITING_APPROVAL need the actual end date (DB guard).
    Deadlines: `first_due` is the first deadline (T0), set once and never changed (DB guard); `plan_end` is the current
    deadline (T1), changed only with a reason. `version` grows with every change (two people editing the same task:
    the second save is refused instead of silently overwriting)."""
    __tablename__ = "task"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text, default="", server_default="")
    category: Mapped[str] = mapped_column(String(120), default="", server_default="")      # list: task categories
    place: Mapped[str] = mapped_column(String(120), default="", server_default="")         # list: unit / line / plant
    department_id: Mapped[int | None] = mapped_column(ForeignKey("department.id"), nullable=True, index=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True, index=True)  # responsible
    priority: Mapped[str] = mapped_column(String(12), default="NORMAL", server_default="NORMAL")
    status: Mapped[str] = mapped_column(String(20), default="PLANNED", server_default="PLANNED", index=True)
    progress: Mapped[int] = mapped_column(Integer, default=0, server_default="0")          # 0…100 %
    plan_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    plan_end: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    actual_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    approved_by: Mapped[str] = mapped_column(String(40), default="", server_default="")
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cancel_reason: Mapped[str] = mapped_column(String(200), default="", server_default="")
    created_by: Mapped[str] = mapped_column(String(40), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    # where the task came from when it was imported ("<file>#<row>"): importing the same file again adds nothing twice
    import_ref: Mapped[str] = mapped_column(String(160), default="", server_default="", index=True)
    first_due: Mapped[date | None] = mapped_column(Date, nullable=True)                    # T0: never changes
    requester_id: Mapped[int | None] = mapped_column(Integer, nullable=True)               # who asked for the task
    machine: Mapped[str] = mapped_column(String(120), default="", server_default="")       # list: machine / equipment
    next_action: Mapped[str] = mapped_column(String(200), default="", server_default="")   # what happens next
    follow_up: Mapped[date | None] = mapped_column(Date, nullable=True)                    # when it is checked next
    needs_approval: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")  # closing needs approval
    result: Mapped[str] = mapped_column(Text, default="", server_default="")               # what was done (closing)
    solution: Mapped[str] = mapped_column(String(12), default="", server_default="")       # '' | PERMANENT | TEMPORARY
    quality_note: Mapped[str] = mapped_column(String(200), default="", server_default="")  # e.g. import findings
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")


class TaskDelay(Base):
    """A delay record of a task (the standard's §7): reason code, explanation, source, action, who acts, follow-up.
    Kept forever; a new reason opens a new record (the old one is resolved, never changed otherwise — DB guard)."""
    __tablename__ = "task_delay"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    reason: Mapped[str] = mapped_column(String(4))                    # G01…G16
    # what was missed: START (began after the planned start), TARGET (the follow-up date / next step), DUE (the
    # deadline passed while open), FINISH (finished after the first deadline)
    stage: Mapped[str] = mapped_column(String(8), default="DUE")
    note: Mapped[str] = mapped_column(Text, default="")
    source_kind: Mapped[str] = mapped_column(String(8), default="")   # IN (inside the team) | OUT (supplier, other unit…)
    source: Mapped[str] = mapped_column(String(120), default="")      # which unit / supplier
    impact: Mapped[str] = mapped_column(String(200), default="")
    action: Mapped[str] = mapped_column(String(200), default="")
    action_owner_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    revised_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    follow_up: Mapped[date | None] = mapped_column(Date, nullable=True)
    due_at_record: Mapped[date | None] = mapped_column(Date, nullable=True)   # the deadline that was missed
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class TaskHold(Base):
    """A period a task did not move: ON_HOLD (an obstacle, by whoever works on it) or SUSPENDED (a manager's decision).
    The deadline does not stop. Only the end of an open period can be written later (DB guard)."""
    __tablename__ = "task_hold"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))                     # HOLD | SUSPEND
    started_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    reason: Mapped[str] = mapped_column(String(200), default="")
    party: Mapped[str] = mapped_column(String(120), default="")       # who / what it waits for
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_username: Mapped[str] = mapped_column(String(40), default="")
    end_note: Mapped[str] = mapped_column(String(200), default="")


class TaskRequest(Base):
    """Something only a manager may decide, asked for by the person doing the task: a new deadline (DUE) or giving the
    task to someone else (TRANSFER). Until the decision nothing changes; the request and the decision are kept."""
    __tablename__ = "task_request"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))                     # DUE | TRANSFER
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    value: Mapped[str] = mapped_column(String(40), default="")        # ISO date | user id
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(10), default="OPEN")   # OPEN | APPROVED | REJECTED
    decided_by: Mapped[str] = mapped_column(String(40), default="")
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    decision_note: Mapped[str] = mapped_column(String(200), default="")


class TaskRisk(Base):
    """A risk of a task (the standard's §9): something that has not happened yet. Probability and impact are 1…5;
    the level comes from the qualitative matrix (computed, never stored). Never deleted: closed or marked occurred."""
    __tablename__ = "task_risk"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(20), default="")
    probability: Mapped[int] = mapped_column(Integer, default=3)
    impact: Mapped[int] = mapped_column(Integer, default=3)
    rationale: Mapped[str] = mapped_column(Text, default="")
    owner_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prevention: Mapped[str] = mapped_column(String(200), default="")
    fallback: Mapped[str] = mapped_column(String(200), default="")
    due: Mapped[date | None] = mapped_column(Date, nullable=True)
    follow_up: Mapped[date | None] = mapped_column(Date, nullable=True)
    residual_probability: Mapped[int | None] = mapped_column(Integer, nullable=True)
    residual_impact: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(12), default="OPEN")     # OPEN | CONTROLLED | OCCURRED | CLOSED
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)


class TaskAction(Base):
    """A corrective / preventive action (CAPA) of a task, a risk or a delay: who does what by when; done, then
    verified by a manager. Never deleted (cancelled with a reason)."""
    __tablename__ = "task_action"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    risk_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    text: Mapped[str] = mapped_column(String(200))
    owner_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    due: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="OPEN")     # OPEN | DONE | VERIFIED | CANCELLED
    done_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    done_note: Mapped[str] = mapped_column(String(200), default="")
    verified_by: Mapped[str] = mapped_column(String(40), default="")
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class TaskDecision(Base):
    """A management decision a task waits for (the standard's §11): the question, who decides, by when; the
    decision and when it was made. Never deleted."""
    __tablename__ = "task_decision"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    question: Mapped[str] = mapped_column(String(200))
    authority: Mapped[str] = mapped_column(String(120), default="")
    target: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="OPEN")     # OPEN | DECIDED
    decision: Mapped[str] = mapped_column(Text, default="")
    decided_by: Mapped[str] = mapped_column(String(40), default="")
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class TaskSupport(Base):
    """A person who helps on a task (the standard's 'destek personeli'): sees it, writes notes and attaches files; the
    task stays the owner's (support never adds to anyone's task counts)."""
    __tablename__ = "task_support"
    __table_args__ = (UniqueConstraint("task_id", "user_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")


class ReportSnapshot(Base):
    """A report saved as a version (the standard's §21.2): what it showed, for whom, with which formula version and
    data version. Never changed or deleted: a later computation is a new version."""
    __tablename__ = "report_snapshot"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now, index=True)
    username: Mapped[str] = mapped_column(String(40), default="")
    key: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(80), default="")
    formula_version: Mapped[str] = mapped_column(String(12), default="")
    data_version: Mapped[str] = mapped_column(String(20), default="")
    rows: Mapped[int] = mapped_column(Integer, default=0)
    content: Mapped[str] = mapped_column(Text, default="")              # the report as JSON


class TaskLink(Base):
    """A dependency between two tasks (the standard's §10): FS finish-to-start (default), SS, FF, SF, with a lag in
    work days. No task depends on itself and no cycle is allowed (services/risks.py)."""
    __tablename__ = "task_link"
    __table_args__ = (UniqueConstraint("before_id", "after_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    before_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    after_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    kind: Mapped[str] = mapped_column(String(2), default="FS")
    lag: Mapped[int] = mapped_column(Integer, default=0)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")


class TaskLog(Base):
    """History of a task: who changed what, from what to what. Append-only (DB guard) and sealed (seal.py)."""
    __tablename__ = "task_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now, index=True)
    username: Mapped[str] = mapped_column(String(40), default="")
    field: Mapped[str] = mapped_column(String(20))                    # new | status | owner | plan_end | comment | file …
    old: Mapped[str] = mapped_column(String(200), default="")
    new: Mapped[str] = mapped_column(String(200), default="")
    seal: Mapped[str] = mapped_column(String(64), default="")


class TaskComment(Base):
    """A note written on a task (progress, a problem, the reason of a delay). Cannot be changed or deleted."""
    __tablename__ = "task_comment"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    text: Mapped[str] = mapped_column(Text)


class TaskFile(Base):
    """A photo or document attached to a task (proof of work). The file lives in <data folder>/files; a removed
    attachment stays in the list as removed (the history must not lose it)."""
    __tablename__ = "task_file"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    name: Mapped[str] = mapped_column(String(160))                    # original file name (shown)
    stored: Mapped[str] = mapped_column(String(80), unique=True)      # file name on disk (unique, never reused)
    size: Mapped[int] = mapped_column(Integer, default=0)
    removed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")


class Notification(Base):
    """A message for one user: task assigned, due soon, overdue, waiting for approval, approved, returned.
    `dedup` keeps the same reminder from being written twice (e.g. "due-soon|<task>|<plan_end>")."""
    __tablename__ = "notification"
    __table_args__ = (UniqueConstraint("user_id", "dedup"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id"), index=True)
    task_id: Mapped[int | None] = mapped_column(ForeignKey("task.id"), nullable=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now, index=True)
    kind: Mapped[str] = mapped_column(String(20))                     # ASSIGNED | DUE_SOON | OVERDUE | APPROVAL | …
    text: Mapped[str] = mapped_column(String(200), default="")
    dedup: Mapped[str] = mapped_column(String(80))
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    emailed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now, index=True)
    username: Mapped[str] = mapped_column(String(40), default="")
    action: Mapped[str] = mapped_column(String(40))
    detail: Mapped[str] = mapped_column(String(300), default="")
    # immutability seal (same method as the task history, separate chain) — see seal.py
    seal: Mapped[str] = mapped_column(String(64), default="")


class UserSession(Base):
    """A signed-in session (desktop window or web browser): non-administrators may have one alive at a time."""
    __tablename__ = "user_session"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(60), index=True)
    platform: Mapped[str] = mapped_column(String(10))                    # desktop | web
    device: Mapped[str] = mapped_column(String(120), default="")
    ip: Mapped[str] = mapped_column(String(60), default="")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=clock.now)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_reason: Mapped[str] = mapped_column(String(80), default="")


class WebAccessLog(Base):
    """Web UI access log: sign-ins (also failed ones), operations, errors — who, from which IP / device, result.
    Page files (js / css / icons) are not logged. Kept for web_log.RETENTION_DAYS days."""
    __tablename__ = "web_access_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=clock.now, index=True)
    username: Mapped[str] = mapped_column(String(40), default="", index=True)
    ip: Mapped[str] = mapped_column(String(45), default="")
    device: Mapped[str] = mapped_column(String(60), default="")       # e.g. "Android · Chrome"
    method: Mapped[str] = mapped_column(String(8), default="")
    path: Mapped[str] = mapped_column(String(80), default="")
    action: Mapped[str] = mapped_column(String(40), default="")       # e.g. LOGIN, LOGIN_FAILED, TASK_STATUS
    status: Mapped[int] = mapped_column(Integer, default=0)
    ms: Mapped[int] = mapped_column(Integer, default=0)
    detail: Mapped[str] = mapped_column(String(200), default="")


class Setting(Base):
    __tablename__ = "setting"
    key: Mapped[str] = mapped_column(String(60), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")


from .seal import install as _seal_install  # noqa: E402

_seal_install(TaskLog)
_seal_install(AuditLog)
