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


class Base(DeclarativeBase):
    pass


class Department(Base):
    """A unit of the company (Bakım, Üretim, İdari İşler…). Never deleted while tasks refer to it: taken out of use."""
    __tablename__ = "department"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    manager_id: Mapped[int | None] = mapped_column(ForeignKey("app_user.id"), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class PickValue(Base):
    """Shared pick-list value (task category, place…): picked from the list, so one thing is never spelled two ways."""
    __tablename__ = "pick_value"
    __table_args__ = (UniqueConstraint("kind", "value"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(80), index=True)       # "category" | "place"
    value: Mapped[str] = mapped_column(String(120))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[str] = mapped_column(String(60), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class PlaceDepartment(Base):
    """Which departments work in a unit / line (a pick_value of kind 'place'). A unit / line without any row here is
    shared: offered to every department."""
    __tablename__ = "place_department"
    place_id: Mapped[int] = mapped_column(ForeignKey("pick_value.id"), primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("department.id"), primary_key=True, index=True)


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
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    pages_json: Mapped[str | None] = mapped_column(Text, nullable=True)   # pages chosen by the admin (None = role default)
    web_access: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")   # may sign in to the web UI


class Task(Base):
    """A job / task / project step. Status flow (services/tasks.py):
        PLANNED → IN_PROGRESS → WAITING_APPROVAL → DONE        (any open status → CANCELLED)
    A manager closing a task skips WAITING_APPROVAL. DONE and WAITING_APPROVAL need the actual end date (DB guard)."""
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
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    # where the task came from when it was imported ("<file>#<row>"): importing the same file again adds nothing twice
    import_ref: Mapped[str] = mapped_column(String(160), default="", server_default="", index=True)


class TaskLog(Base):
    """History of a task: who changed what, from what to what. Append-only (DB guard) and sealed (seal.py)."""
    __tablename__ = "task_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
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
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    username: Mapped[str] = mapped_column(String(40), default="")
    text: Mapped[str] = mapped_column(Text)


class TaskFile(Base):
    """A photo or document attached to a task (proof of work). The file lives in <data folder>/files; a removed
    attachment stays in the list as removed (the history must not lose it)."""
    __tablename__ = "task_file"
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("task.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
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
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    kind: Mapped[str] = mapped_column(String(20))                     # ASSIGNED | DUE_SOON | OVERDUE | APPROVAL | …
    text: Mapped[str] = mapped_column(String(200), default="")
    dedup: Mapped[str] = mapped_column(String(80))
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    emailed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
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
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_reason: Mapped[str] = mapped_column(String(80), default="")


class WebAccessLog(Base):
    """Web UI access log: sign-ins (also failed ones), operations, errors — who, from which IP / device, result.
    Page files (js / css / icons) are not logged. Kept for web_log.RETENTION_DAYS days."""
    __tablename__ = "web_access_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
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
