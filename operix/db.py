# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Database: engine, guards (triggers), schema migrations, sessions, settings and backups."""
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import threading
from contextvars import ContextVar
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from .config import DATA_DIR, DEFAULT_DB_URL, FILES_DIR
from .models import Base, Setting
from .paths import PRE_MIGRATION, PRE_RESTORE


def is_network_path(path: str) -> bool:
    """A database on another computer: UNC path (\\\\server\\share\\…) or a mapped network drive (Z:)."""
    if not path or path == ":memory:":
        return False
    p = path.replace("/", "\\")
    if p.startswith("\\\\"):
        return True
    if sys.platform == "win32" and len(p) >= 2 and p[1] == ":":
        import ctypes
        return ctypes.windll.kernel32.GetDriveTypeW(p[:2] + "\\") == 4      # DRIVE_REMOTE
    return False


_corrected_task = ContextVar("corrected_task", default=None)


@contextmanager
def admin_correction(task_id):
    token = _corrected_task.set(task_id)
    try:
        yield
    finally:
        _corrected_task.reset(token)


def make_engine(url: str | None = None):
    url = url or DEFAULT_DB_URL
    if url.startswith("sqlite:///") and ":memory:" not in url:
        db_path = Path(url.replace("sqlite:///", "", 1))
        db_path.parent.mkdir(parents=True, exist_ok=True)
        from . import paths
        if db_path.parent == DATA_DIR / paths.DB_SUBDIR:
            paths.harden_data_dir(DATA_DIR)
    is_sqlite = url.startswith("sqlite")
    engine = create_engine(url, connect_args={"timeout": 15} if is_sqlite else {})
    if is_sqlite:
        # WAL needs shared memory on one machine: on a network folder (several computers, one database) it can lose
        # writes or corrupt the file. There the classic rollback journal (DELETE) is used, which works with file locks.
        journal = "DELETE" if is_network_path(url.replace("sqlite:///", "", 1)) else "WAL"

        @event.listens_for(engine, "connect")
        def _pragmas(conn, _):  # noqa: ANN001
            conn.isolation_level = None      # BEGIN is written by the event below, not by the sqlite3 driver
            conn.create_function("operix_correction_for", 1, lambda tid: tid == _corrected_task.get())
            cur = conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA busy_timeout=15000")
            cur.execute(f"PRAGMA journal_mode={journal}")
            # WAL + NORMAL is crash-safe and significantly faster; network/DELETE keeps FULL durability.
            cur.execute("PRAGMA synchronous=NORMAL" if journal == "WAL" else "PRAGMA synchronous=FULL")
            cur.execute("PRAGMA temp_store=MEMORY")
            cur.execute("PRAGMA cache_size=-32000")
            if journal == "WAL":
                cur.execute("PRAGMA wal_autocheckpoint=1000")
            cur.close()

        open_tx = threading.local()

        @event.listens_for(engine, "begin")
        def _begin(conn):  # noqa: ANN001
            # Nested-transaction check: while a write transaction is open on the same thread, a second one cannot get
            # BEGIN IMMEDIATE; it would wait 15 s and fail with "database is locked". That is a code bug; report it.
            live = [c for c in getattr(open_tx, "conns", []) if c is not conn and not c.closed and c.in_transaction()]
            if live:
                raise NestedTransactionError("İç içe veritabanı işlemi: açık bir işlem sürerken aynı yerde ikincisi "
                                             "açıldı (kilitlenirdi). Dış işlem bitince çalıştırılmalı.")
            open_tx.conns = [conn]
            # The write lock is taken at the start of the transaction: two computers using the same database cannot
            # change the same task between a check and the write.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
    return engine


class NestedTransactionError(RuntimeError):
    """Nested write transaction on the same thread (a code bug; leads to a deadlock)."""


# SCHEMA CHANGE RULE (think of it as a single place):
#   - New TABLE   → add to models.py; create_all builds it. Add a step to MIGRATIONS for old databases.
#   - New COLUMN  → add to models.py + a row in _NEW_COLUMNS below + a MIGRATIONS step calling `_add_missing_columns`
#                   (create_all does not add columns to an existing table).
#   - If forgotten: `missing_columns()` finds the difference; the health check reports it and a test fails.
_NEW_COLUMNS: list[tuple[str, str, str]] = [
    ("task", "place", "VARCHAR(120) NOT NULL DEFAULT ''"),
    ("task", "import_ref", "VARCHAR(160) NOT NULL DEFAULT ''"),
    ("task", "first_due", "DATE"),
    ("task", "requester_id", "INTEGER"),
    ("task", "machine", "VARCHAR(120) NOT NULL DEFAULT ''"),
    ("task", "next_action", "VARCHAR(200) NOT NULL DEFAULT ''"),
    ("task", "follow_up", "DATE"),
    ("task", "needs_approval", "BOOLEAN NOT NULL DEFAULT 1"),
    ("task", "result", "TEXT NOT NULL DEFAULT ''"),
    ("task", "solution", "VARCHAR(12) NOT NULL DEFAULT ''"),
    ("task", "quality_note", "VARCHAR(200) NOT NULL DEFAULT ''"),
    ("task", "version", "INTEGER NOT NULL DEFAULT 1"),
    ("task_delay", "stage", "VARCHAR(8) NOT NULL DEFAULT 'DUE'"),
]


def missing_columns(engine) -> list[str]:
    """Tables / columns in the model but not in the database ("table.column"). Empty list = schema matches the model."""
    if engine.url.get_backend_name() != "sqlite":
        return []
    out = []
    with engine.connect() as c:
        for name, table in Base.metadata.tables.items():
            have = {r[1] for r in c.exec_driver_sql(f"PRAGMA table_info({name})")}
            if not have:
                out.append(f"{name} (tablo)")
                continue
            out += [f"{name}.{col.name}" for col in table.columns if col.name not in have]
    return out


def _add_missing_columns(engine, *, backup: bool = True):
    """Adds missing columns. If something must be added, takes an automatic backup into the data folder first."""
    if engine.url.get_backend_name() != "sqlite":
        return
    with engine.connect() as c:
        missing = [(t, col, ddl) for t, col, ddl in _NEW_COLUMNS
                   if col not in {r[1] for r in c.exec_driver_sql(f"PRAGMA table_info({t})")}]
    if missing and backup and engine.url.database and engine.url.database != ":memory:":
        _kept_backup(engine, PRE_MIGRATION)
    with engine.begin() as c:
        for table, col, ddl in missing:
            c.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_dept_status ON task(department_id, status)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_owner_status ON task(owner_id, status)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_status_plan_end ON task(status, plan_end)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_updated_at ON task(updated_at)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_log_task_ts ON task_log(task_id, ts)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_comment_task_ts ON task_comment(task_id, ts)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_delay_task ON task_delay(task_id, resolved_at)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_hold_task ON task_hold(task_id, ended_at)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_request_task_status ON task_request(task_id, status)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_file_task ON task_file(task_id, removed)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_risk_task ON task_risk(task_id, status)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_action_task ON task_action(task_id, status)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_audit_log_ts ON audit_log(ts)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_notification_user_read ON notification(user_id, read_at)")
        c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_notification_task ON notification(task_id, read_at)")
        if any(r[1] == "import_ref" for r in c.exec_driver_sql("PRAGMA table_info(task)")):
            c.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_task_import_ref ON task(import_ref)")
        c.exec_driver_sql("PRAGMA optimize")


# ---------------- database-level guards ----------------
# Even with a bug in the application code, or an attempt to change the database from outside (DB Browser etc.), the
# basic rules of task tracking hold: a task is never deleted, a completed task always has its actual end date, the
# history / comments / audit log are append-only. Messages start with "OPERIX:" (shown via errors.guard_message).
STATUSES = ("PROPOSED", "PLANNED", "IN_PROGRESS", "ON_HOLD", "SUSPENDED", "WAITING_APPROVAL", "DONE", "CANCELLED")
PRIORITIES = ("LOW", "NORMAL", "HIGH", "CRITICAL")
_STATUS_SQL = ", ".join(f"'{x}'" for x in STATUSES)
_PRIORITY_SQL = ", ".join(f"'{x}'" for x in PRIORITIES)


def _task_rules(event_: str) -> dict:
    """The same rules for INSERT and UPDATE of a task."""
    on = f"BEFORE {event_} ON task"
    k = event_.lower()
    return {
        f"trg_task_{k}_status": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_status {on}
            WHEN NEW.status NOT IN ({_STATUS_SQL}) OR NEW.priority NOT IN ({_PRIORITY_SQL})
            BEGIN SELECT RAISE(ABORT, 'OPERIX: Geçersiz iş durumu veya önceliği'); END""",
        f"trg_task_{k}_done_date": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_done_date {on}
            WHEN NEW.status IN ('WAITING_APPROVAL', 'DONE') AND NEW.actual_end IS NULL
            BEGIN SELECT RAISE(ABORT, 'OPERIX: Gerçekleşen bitiş tarihi girilmeden iş tamamlandı sayılamaz'); END""",
        f"trg_task_{k}_approved": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_approved {on}
            WHEN NEW.status = 'DONE' AND COALESCE(NEW.approved_by, '') = ''
            BEGIN SELECT RAISE(ABORT, 'OPERIX: Onaylayan kişi kaydedilmeden iş kapatılamaz'); END""",
        f"trg_task_{k}_cancel_reason": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_cancel_reason {on}
            WHEN NEW.status = 'CANCELLED' AND COALESCE(NEW.cancel_reason, '') = ''
            BEGIN SELECT RAISE(ABORT, 'OPERIX: İptal nedeni yazılmadan iş iptal edilemez'); END""",
        f"trg_task_{k}_dates": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_dates {on}
            WHEN (NEW.plan_start IS NOT NULL AND NEW.plan_end IS NOT NULL AND NEW.plan_end < NEW.plan_start)
              OR (NEW.actual_start IS NOT NULL AND NEW.actual_end IS NOT NULL AND NEW.actual_end < NEW.actual_start)
            BEGIN SELECT RAISE(ABORT, 'OPERIX: Bitiş tarihi başlangıç tarihinden önce olamaz'); END""",
        f"trg_task_{k}_progress": f"""
            CREATE TRIGGER IF NOT EXISTS trg_task_{k}_progress {on}
            WHEN NEW.progress < 0 OR NEW.progress > 100
            BEGIN SELECT RAISE(ABORT, 'OPERIX: İlerleme yüzdesi 0 ile 100 arasında olmalı'); END""",
    }


def _append_only(table: str, what: str) -> dict:
    return {
        f"trg_{table}_no_update": f"""
            CREATE TRIGGER IF NOT EXISTS trg_{table}_no_update BEFORE UPDATE ON {table}
            BEGIN SELECT RAISE(ABORT, 'OPERIX: {what} değiştirilemez'); END""",
        f"trg_{table}_no_delete": f"""
            CREATE TRIGGER IF NOT EXISTS trg_{table}_no_delete BEFORE DELETE ON {table}
            BEGIN SELECT RAISE(ABORT, 'OPERIX: {what} silinemez'); END""",
    }


GUARDS = {
    **_task_rules("INSERT"),
    **_task_rules("UPDATE"),
    "trg_user_no_delete": """CREATE TRIGGER IF NOT EXISTS trg_user_no_delete BEFORE DELETE ON app_user
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Kullanıcı silinemez'); END""",
    "trg_task_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_no_delete BEFORE DELETE ON task
        BEGIN SELECT RAISE(ABORT, 'OPERIX: İş silinemez; gerekirse iptal edilir'); END""",
    "trg_task_first_due": """
        CREATE TRIGGER IF NOT EXISTS trg_task_first_due BEFORE UPDATE ON task
        WHEN OLD.first_due IS NOT NULL AND NEW.first_due IS NOT OLD.first_due
        BEGIN SELECT RAISE(ABORT, 'OPERIX: İlk termin değiştirilemez'); END""",
    "trg_task_delay_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_delay_no_delete BEFORE DELETE ON task_delay
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Gecikme kaydı silinemez'); END""",
    "trg_task_delay_fixed": """
        CREATE TRIGGER IF NOT EXISTS trg_task_delay_fixed BEFORE UPDATE ON task_delay
        WHEN NEW.reason IS NOT OLD.reason OR NEW.note IS NOT OLD.note OR NEW.task_id IS NOT OLD.task_id
          OR NEW.ts IS NOT OLD.ts OR NEW.username IS NOT OLD.username OR NEW.action IS NOT OLD.action
          OR NEW.due_at_record IS NOT OLD.due_at_record OR NEW.stage IS NOT OLD.stage
          OR (OLD.resolved_at IS NOT NULL AND NEW.resolved_at IS NOT OLD.resolved_at)
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Gecikme kaydı değiştirilemez; yeni kayıt açılır'); END""",
    "trg_task_hold_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_hold_no_delete BEFORE DELETE ON task_hold
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Bekleme kaydı silinemez'); END""",
    "trg_task_hold_fixed": """
        CREATE TRIGGER IF NOT EXISTS trg_task_hold_fixed BEFORE UPDATE ON task_hold
        WHEN NEW.task_id IS NOT OLD.task_id OR NEW.kind IS NOT OLD.kind OR NEW.started_at IS NOT OLD.started_at
          OR NEW.reason IS NOT OLD.reason OR NEW.username IS NOT OLD.username
          OR (OLD.ended_at IS NOT NULL AND NEW.ended_at IS NOT OLD.ended_at)
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Bekleme kaydı değiştirilemez'); END""",
    "trg_task_request_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_request_no_delete BEFORE DELETE ON task_request
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Talep kaydı silinemez'); END""",
    "trg_task_request_fixed": """
        CREATE TRIGGER IF NOT EXISTS trg_task_request_fixed BEFORE UPDATE ON task_request
        WHEN NEW.task_id IS NOT OLD.task_id OR NEW.kind IS NOT OLD.kind OR NEW.value IS NOT OLD.value
          OR NEW.reason IS NOT OLD.reason OR NEW.username IS NOT OLD.username OR NEW.ts IS NOT OLD.ts
          OR (OLD.status <> 'OPEN' AND NEW.status IS NOT OLD.status)
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Karara bağlanmış talep değiştirilemez'); END""",
    "trg_task_risk_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_risk_no_delete BEFORE DELETE ON task_risk
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Risk kaydı silinemez; kapatılır'); END""",
    "trg_task_action_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_action_no_delete BEFORE DELETE ON task_action
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Aksiyon kaydı silinemez; iptal edilir'); END""",
    "trg_task_decision_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_decision_no_delete BEFORE DELETE ON task_decision
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Karar kaydı silinemez'); END""",
    "trg_task_link_self": """
        CREATE TRIGGER IF NOT EXISTS trg_task_link_self BEFORE INSERT ON task_link
        WHEN NEW.before_id = NEW.after_id
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Bir iş kendisine bağlanamaz'); END""",
    **_append_only("report_snapshot", "Kayıtlı rapor sürümü"),
    "trg_task_closed": """
        CREATE TRIGGER IF NOT EXISTS trg_task_closed BEFORE UPDATE ON task
        WHEN OLD.status IN ('DONE', 'CANCELLED') AND NEW.status = OLD.status AND NOT operix_correction_for(OLD.id)
         AND (NEW.title IS NOT OLD.title OR NEW.owner_id IS NOT OLD.owner_id OR NEW.plan_end IS NOT OLD.plan_end
              OR NEW.actual_end IS NOT OLD.actual_end OR NEW.department_id IS NOT OLD.department_id)
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Kapanmış iş değiştirilemez; önce yeniden açılmalı'); END""",
    **_append_only("task_log", "İş geçmişi"),
    **_append_only("task_comment", "İş notu"),
    **_append_only("audit_log", "Denetim kaydı"),
    "trg_task_file_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_task_file_no_delete BEFORE DELETE ON task_file
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Eklenen dosya kaydı silinemez; kaldırıldı olarak işaretlenir'); END""",
    "trg_task_file_fixed": """
        CREATE TRIGGER IF NOT EXISTS trg_task_file_fixed BEFORE UPDATE ON task_file
        WHEN NEW.stored IS NOT OLD.stored OR NEW.name IS NOT OLD.name OR NEW.task_id IS NOT OLD.task_id
          OR NEW.ts IS NOT OLD.ts OR NEW.username IS NOT OLD.username
        BEGIN SELECT RAISE(ABORT, 'OPERIX: Eklenen dosya kaydı değiştirilemez'); END""",
    "trg_department_no_delete": """
        CREATE TRIGGER IF NOT EXISTS trg_department_no_delete BEFORE DELETE ON department
        WHEN EXISTS (SELECT 1 FROM task WHERE department_id = OLD.id)
        BEGIN SELECT RAISE(ABORT, 'OPERIX: İşi olan birim silinemez; kullanımdan kaldırılır'); END""",
}


def install_guards(engine):
    if engine.url.get_backend_name() != "sqlite":
        return
    with engine.begin() as c:
        for ddl in GUARDS.values():
            c.exec_driver_sql(ddl)


# ---------------- versioned schema migrations ----------------
# Every step runs once; the version is kept in PRAGMA user_version. A new change = a new step in the list:
#   MIGRATIONS.append((N, "English description", fn))
# Steps are written to be re-runnable (for databases coming from old versions).
MIGRATIONS = [
    (1, "OPERIX first schema: departments, tasks, history, comments, files, notifications", lambda e: None),
]
MIGRATIONS.append((2, "Unit / line of a task and the reference of an imported task", lambda e: _add_missing_columns(e)))
MIGRATIONS.append((3, "Units / lines linked to the departments that work in them (none = shared by all)",
                   lambda e: Base.metadata.create_all(e, tables=[Base.metadata.tables["place_department"]])))


def _migrate_4(engine):
    """First / current deadline, delays, holds, requests, four priorities, new statuses. The first deadline of an old
    task is the planned end before its first change in the history (the history keeps the old value), else today's
    planned end. The status / priority guards are rebuilt for the new values."""
    _add_missing_columns(engine)
    Base.metadata.create_all(engine, tables=[Base.metadata.tables[n] for n in ("task_delay", "task_hold",
                                                                               "task_request")])
    if engine.url.get_backend_name() != "sqlite":
        return
    from datetime import datetime as _dt
    with engine.begin() as c:
        for k in ("insert", "update"):
            c.exec_driver_sql(f"DROP TRIGGER IF EXISTS trg_task_{k}_status")
        first = {}
        for tid, old in c.exec_driver_sql("SELECT task_id, old FROM task_log WHERE field = 'plan_end' ORDER BY id"):
            if tid not in first and old:
                try:
                    first[tid] = _dt.strptime(old, "%d.%m.%Y").date().isoformat()
                except ValueError:
                    pass
        for tid, end in list(c.exec_driver_sql("SELECT id, plan_end FROM task WHERE first_due IS NULL")):
            due = first.get(tid) or end
            if due:
                c.exec_driver_sql("UPDATE task SET first_due = ? WHERE id = ?", (due, tid))


MIGRATIONS.append((4, "First and current deadline, delay / hold / request records, four priorities, new statuses",
                   _migrate_4))
MIGRATIONS.append((5, "Risks, corrective / preventive actions, management decisions and task dependencies",
                   lambda e: Base.metadata.create_all(e, tables=[Base.metadata.tables[n] for n in (
                       "task_risk", "task_action", "task_decision", "task_link")])))
MIGRATIONS.append((6, "Support staff of a task and saved report versions",
                   lambda e: Base.metadata.create_all(e, tables=[Base.metadata.tables[n] for n in (
                       "task_support", "report_snapshot")])))


def _migrate_7(engine):
    """What a delay record was about (start / target / deadline / finish). Old records were about the deadline; the
    guard that keeps a delay record fixed is rebuilt to hold the new column too."""
    _add_missing_columns(engine)
    if engine.url.get_backend_name() == "sqlite":
        with engine.begin() as c:
            c.exec_driver_sql("DROP TRIGGER IF EXISTS trg_task_delay_fixed")
            c.exec_driver_sql(GUARDS["trg_task_delay_fixed"])


MIGRATIONS.append((7, "Delay records tell what was missed: the start, a target, the deadline or the finish",
                   _migrate_7))


def _migrate_8(engine):
    """Top management and the unit manager are one role: the top management users become unit managers (without a
    unit they see and manage every unit)."""
    _add_missing_columns(engine)
    with engine.begin() as c:
        c.exec_driver_sql("UPDATE app_user SET role = 'DEPT_MANAGER' WHERE role = 'MANAGEMENT'")


MIGRATIONS.append((8, "Top management and the unit manager become one role", _migrate_8))
def _migrate_9(engine):
    Base.metadata.create_all(engine, tables=[Base.metadata.tables["engineer_area"]])
    if engine.url.get_backend_name() == "sqlite":
        with engine.begin() as conn:
            conn.exec_driver_sql("DROP TRIGGER IF EXISTS trg_task_closed")
            conn.exec_driver_sql(GUARDS["trg_task_closed"])


MIGRATIONS.append((9, "Engineer responsibility for lines and machines", _migrate_9))
def _migrate_10(engine):
    from .workdays import DEFAULT_WEEK
    with Session(engine) as s, s.begin():
        setting = s.get(Setting, "work_week")
        if setting is not None and setting.value == "1234567":
            setting.value = DEFAULT_WEEK


MIGRATIONS.append((10, "Sunday excluded from the staff calendar for continuous production", _migrate_10))
SCHEMA_VERSION = MIGRATIONS[-1][0]


def schema_version(engine) -> int:
    if engine.url.get_backend_name() != "sqlite":
        return SCHEMA_VERSION
    with engine.connect() as c:
        return int(c.exec_driver_sql("PRAGMA user_version").scalar() or 0)


def _set_schema_version(engine, v: int):
    if engine.url.get_backend_name() == "sqlite":
        with engine.begin() as c:
            c.exec_driver_sql(f"PRAGMA user_version = {int(v)}")


def _has_data(engine) -> bool:
    if not engine.url.database or engine.url.database == ":memory:":
        return False
    from sqlalchemy import inspect
    if not inspect(engine).has_table("task"):
        return False
    with engine.connect() as c:
        return bool(c.exec_driver_sql("SELECT EXISTS(SELECT 1 FROM task)").scalar())


def migrate(engine, *, backup: bool = True) -> list[str]:
    """Applies pending migrations in order; returns the names of those that ran. Stops if the database of a newer app
    version is opened (an old version must not break a new schema — important for a shared network database)."""
    from .errors import SchemaVersionError
    cur = schema_version(engine)
    if cur > SCHEMA_VERSION:
        raise SchemaVersionError(f"Bu veritabanı daha yeni bir uygulama sürümüyle güncellenmiş (şema {cur}, bu "
                                 f"sürüm {SCHEMA_VERSION}). Uygulamayı güncelleyin.")
    pending = [m for m in MIGRATIONS if m[0] > cur]
    if not pending:
        return []
    from . import log as applog
    log = applog.get("db")
    if backup and _has_data(engine):                              # schema changes while there is data: backup first
        b = _kept_backup(engine, PRE_MIGRATION)
        log.info("PRE-MIGRATION BACKUP | %s", b)
    done = []
    for v, name, step in pending:
        step(engine)
        _set_schema_version(engine, v)
        log.info("SCHEMA MIGRATION | %s → %s", v, name)
        done.append(name)
    return done


def health_check(engine) -> list[str]:
    """Start-up check: file integrity, foreign keys, guards. Empty list if there is no problem."""
    if engine.url.get_backend_name() != "sqlite":
        return []
    problems = []
    with engine.connect() as c:
        res = [r[0] for r in c.exec_driver_sql("PRAGMA quick_check")]
        if res != ["ok"]:
            problems.append("Veritabanı dosyasında bozulma: " + "; ".join(res[:3]))
        fk = list(c.exec_driver_sql("PRAGMA foreign_key_check"))
        if fk:
            problems.append(f"{len(fk)} kayıtta kopuk bağlantı (yabancı anahtar)")
        have = {r[0] for r in c.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='trigger'")}
        missing = set(GUARDS) - have
        if missing:
            problems.append("Veritabanı korumaları eksik: " + ", ".join(sorted(missing)))
    cols = missing_columns(engine)
    if cols:
        problems.append("Şema modelle uyumsuz, eksik: " + ", ".join(cols[:6]))
    return problems


# ---- data revision: a counter that only business writes raise (screens refresh on it, not on every write)
DATA_REV = "data_rev"
# written all the time without changing what the screens show: heartbeats, the web access log, sign-in times
NOISE_TABLES = frozenset({"user_session", "web_access_log", "app_user"})


def _bump_revision(session, _flush_context, _instances):
    """Before a flush: if it writes business data, raise the data revision once in this transaction."""
    if session.info.get("rev_bumped"):
        return
    for obj in (*session.new, *session.deleted, *session.dirty):
        table = getattr(obj, "__tablename__", None)
        if table is None or table in NOISE_TABLES:
            continue
        if obj in session.dirty and not session.is_modified(obj):
            continue
        from sqlalchemy import text
        session.execute(text("UPDATE setting SET value = CAST(CAST(value AS INTEGER) + 1 AS TEXT) WHERE key = :k"),
                        {"k": DATA_REV})
        session.info["rev_bumped"] = True
        return


def _forget_revision(session, *_a):
    session.info.pop("rev_bumped", None)


event.listen(Session, "before_flush", _bump_revision)
event.listen(Session, "after_commit", _forget_revision)
event.listen(Session, "after_rollback", _forget_revision)


def data_revision(conn) -> str | None:
    """The current data revision (a DB-API or SQLAlchemy connection); None if the row is missing."""
    row = conn.execute("SELECT value FROM setting WHERE key = ?", (DATA_REV,)).fetchone()
    return row[0] if row else None


def init_db(engine, *, restore_trial: bool = False):
    """Creates the tables and applies schema migrations and guards (re-runnable)."""
    version = schema_version(engine)
    if version > SCHEMA_VERSION:
        migrate(engine)  # raises before any schema changes
    if version and version < SCHEMA_VERSION and not restore_trial and _has_data(engine):
        _kept_backup(engine, PRE_MIGRATION)
    Base.metadata.create_all(engine)
    _add_missing_columns(engine, backup=False)
    migrate(engine, backup=False)
    install_guards(engine)                 # rebuilt if deleted
    with session_scope(engine) as s:
        if s.get(Setting, DATA_REV) is None:
            s.add(Setting(key=DATA_REV, value="0"))


@contextmanager
def session_scope(engine):
    from sqlalchemy.exc import IntegrityError
    from .errors import DataGuardError, guard_message
    with Session(engine) as s:
        try:
            yield s
            s.commit()
        except IntegrityError as e:
            s.rollback()
            msg = guard_message(e)
            if msg:                      # database guard: handle it like a business-rule error
                from . import log as applog
                applog.get("db").error("DATA GUARD | %s", msg)
                raise DataGuardError(msg) from e
            raise
        except Exception:
            s.rollback()
            raise


def get_setting(s: Session, key: str, default: str = "") -> str:
    row = s.get(Setting, key)
    return row.value if row else default


def set_setting(s: Session, key: str, value: str):
    row = s.get(Setting, key)
    if row:
        row.value = value
    else:
        s.add(Setting(key=key, value=value))


# ---------------- backups ----------------
def backup_database(engine, dest_dir: str | Path) -> Path:
    """Takes a consistent backup of the SQLite database."""
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    src = engine.url.database
    if not src or src == ":memory:":
        raise RuntimeError("Yedekleme yalnızca dosya tabanlı SQLite için destekleniyor")
    from . import paths
    with tempfile.NamedTemporaryFile(dir=dest_dir, suffix=".partial", delete=False) as f:
        staged = Path(f.name)
    dest = dest_dir / f"{paths.BACKUP_PREFIX}{datetime.now():%Y%m%d_%H%M%S_%f}_{staged.stem}.db"
    try:
        with closing(sqlite3.connect(src)) as a, closing(sqlite3.connect(staged)) as b:
            a.backup(b)
        with closing(sqlite3.connect(staged)) as b:
            if b.execute("PRAGMA quick_check").fetchone() != ("ok",):
                raise ValueError("Yedek bütünlük kontrolünden geçemedi")
            if b.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise ValueError("Yedek ilişki bütünlüğü kontrolünden geçemedi")
        staged.replace(dest)
    finally:
        staged.unlink(missing_ok=True)
    return dest


def inspect_backup(path: str | Path) -> dict:
    """Verifies a backup file before opening it: is it SQLite, intact, this app's database, a compatible schema.
    Returns a summary; ValueError if unsuitable."""
    path = Path(path)
    if not path.is_file():
        raise ValueError("Dosya bulunamadı")
    with open(path, "rb") as f:
        if f.read(16) != b"SQLite format 3\x00":
            raise ValueError("Bu bir SQLite veritabanı dosyası değil")
    try:
        resolved = path.resolve()
        uri = resolved.as_uri()
        if resolved.as_posix().startswith("//"):
            # SQLite treats file://server as a URI authority; keep the UNC server inside the path.
            uri = uri.replace("file://", "file:////", 1)
        with closing(sqlite3.connect(f"{uri}?mode=ro", uri=True)) as c:
            if c.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("Yedek dosyası bozuk (bütünlük kontrolü geçmedi)")
            tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"task", "task_log", "app_user"} <= tables:
                raise ValueError("Bu dosya OPERIX veritabanı değil")
            ver = c.execute("PRAGMA user_version").fetchone()[0]
            if ver > SCHEMA_VERSION:
                raise ValueError(f"Yedek daha yeni bir uygulama sürümüne ait (şema {ver}); önce uygulamayı güncelleyin")
            return dict(version=ver,
                        tasks=c.execute("SELECT COUNT(*) FROM task").fetchone()[0],
                        history=c.execute("SELECT COUNT(*) FROM task_log").fetchone()[0],
                        users=c.execute("SELECT COUNT(*) FROM app_user").fetchone()[0],
                        last=c.execute("SELECT MAX(ts) FROM task_log").fetchone()[0] or "")
    except sqlite3.DatabaseError as e:
        raise ValueError(f"Dosya okunamadı: {e}") from e


REPLACE_TIMEOUT = 10.0


def replace_content(engine, src: str | Path):
    """Replaces the live database's content with `src` as ONE transaction: if it fails, the live content is unchanged.
    sqlite3's backup() waits for a lock without any limit (its own timeout does not apply), so it is limited here."""
    import time
    end = time.monotonic() + REPLACE_TIMEOUT

    def step(status, _remaining, _total):
        if status in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED) and time.monotonic() > end:
            raise RuntimeError("Veritabanı başka bir program tarafından kullanılıyor; hiçbir şey değişmedi")
    engine.dispose()                                   # release open connections
    with closing(sqlite3.connect(str(src))) as a, closing(sqlite3.connect(engine.url.database, timeout=1)) as b:
        a.backup(b, progress=step)                     # consistent copy including WAL
    engine.dispose()


@contextmanager
def verified_backup(src: str | Path):
    """Yield a checked, migrated copy. The source is opened only for backup."""
    inspect_backup(src)
    from . import seal
    with tempfile.TemporaryDirectory(prefix="operix_restore_") as folder:
        staged = Path(folder) / "restore.db"
        trial = make_engine(f"sqlite:///{staged.as_posix()}")
        try:
            replace_content(trial, src)
            init_db(trial, restore_trial=True)
            problems = health_check(trial)
            with Session(trial) as s:
                for chain in seal.CHAINS.values():
                    result = seal.verify(s, chain)
                    if not result["ok"]:
                        problems.append(f"{chain.table}: kayıt mührü geçersiz (#{result['first_bad']})")
            if problems:
                raise ValueError("Yedek geri yüklenemiyor: " + " · ".join(problems))
            yield staged
        finally:
            trial.dispose()


def _attachment_plan(database: Path, backup_folder: Path):
    from .paths import FILES
    source_folder = backup_folder / FILES
    if source_folder.resolve().parent != backup_folder.resolve():
        raise ValueError("Ek dosyası klasör dışında")
    available, copies, missing = 0, [], []
    with closing(sqlite3.connect(str(database))) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='task_file'").fetchone():
            return available, copies, missing
        for name, size in conn.execute("SELECT stored, size FROM task_file WHERE removed=0"):
            if not re.fullmatch(r"[0-9]+_[a-fA-F0-9]{32}\.[a-zA-Z0-9]+", name or ""):
                raise ValueError("Yedekte geçersiz ek dosya adı var")
            dest = FILES_DIR / name
            source = source_folder / name
            if dest.resolve().parent != FILES_DIR.resolve() or source.resolve().parent != source_folder.resolve():
                raise ValueError("Ek dosyası klasör dışında")
            if dest.is_file() and dest.stat().st_size == size:
                available += 1
            elif not dest.exists() and source.is_file() and source.stat().st_size == size:
                copies.append((source, dest, size))
            else:
                missing.append(name)
    return available, copies, missing


def restore_attachments_preview(src: str | Path):
    path = Path(src)
    if not path.is_file():
        raise ValueError("Dosya bulunamadı")
    try:
        available, copies, missing = _attachment_plan(path, path.parent)
    except sqlite3.Error as e:
        raise ValueError(f"Dosya okunamadı: {e}") from e
    return available, len(copies), frozenset(missing)


def restore_database(engine, src: str | Path, *, allowed_missing=frozenset()) -> Path:
    """Puts the backup in place of the live database. First takes a safety backup of the current state (to go back),
    then schema migrations and guards are applied. Returns the path of the safety backup."""
    dst = engine.url.database
    if not dst or dst == ":memory:":
        raise RuntimeError("Geri yükleme yalnızca dosya tabanlı SQLite için destekleniyor")
    if Path(src).resolve() == Path(dst).resolve():
        raise ValueError("Seçilen dosya zaten kullanılan veritabanı")
    with verified_backup(src) as staged:
        _, copies, missing = _attachment_plan(staged, Path(src).parent)
        if set(missing) - allowed_missing:
            raise ValueError("Bazı iş ekleri eksik. Yedeğin yanındaki files klasörünü kontrol edin.")
        safety = _kept_backup(engine, PRE_RESTORE)
        created = []
        try:
            for source, dest, size in copies:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
                    part = Path(temp) / "attachment"
                    shutil.copyfile(source, part)
                    if part.stat().st_size != size:
                        raise ValueError("Ek dosyasının boyutu beklenenden farklı")
                    if os.name == "nt":
                        part.rename(dest)  # Windows rename refuses to replace an existing file
                    else:
                        os.link(part, dest)
                    created.append(dest)
            replace_content(engine, staged)
        except BaseException:
            for dest in created:
                dest.unlink(missing_ok=True)
            raise
    from . import log as applog
    applog.get("db").warning("RESTORE | %s → %s (previous state: %s)", src, dst, safety)
    return safety


MIRROR_KEEP, MIRROR_MONTHS = 30, 12


def mirror_backup(engine, target: str | Path, keep: int = MIRROR_KEEP) -> Path:
    """Copies the backup to a second place (network folder, USB…): a backup on the same disk is lost with the disk.
    An 'OPERIX_backups' folder is created at the target. The newest `keep` backups stay, and the last one of each of
    the latest months. The history only grows: a backup with more records than the newest one means that data was
    lost, so the fullest one stays too and empty backups cannot push out every good one. Attachments are copied as
    well. Raises OSError on failure."""
    target = Path(target)
    if not target.exists():
        raise OSError(f"Yedek kopyası klasörüne ulaşılamıyor: {target}")
    from . import paths
    folder = target / paths.MIRROR_FOLDER
    dest = backup_database(engine, folder)
    files = paths.backup_files(folder)
    monthly = {paths._stamp(f)[:6]: f for f in files}              # oldest first: the last one of each month stays here
    stay = {*files[-keep:], *(monthly[m] for m in sorted(monthly)[-MIRROR_MONTHS:])}
    extra = [f for f in files if f not in stay]
    if extra:
        fullest = max(extra, key=lambda f: (_backup_content(f), paths._stamp(f)))
        if _backup_content(fullest) > _backup_content(dest):
            stay.add(fullest)
    for old in extra:
        if old not in stay:
            old.unlink(missing_ok=True)
    _mirror_files(folder / paths.FILES)
    return dest


def _backup_content(path: Path) -> tuple[int, int]:
    """(history records, tasks) of a backup; (-1, -1) if it cannot be read."""
    try:
        info = inspect_backup(path)
    except (OSError, ValueError, sqlite3.Error):
        return -1, -1
    return info["history"], info["tasks"]


def _mirror_files(folder: Path) -> int:
    """Copies the attachments that are not in the second place yet. A copied file is never replaced or deleted there
    (names are unique), so a damaged or lost file here cannot destroy the good copy. Returns the number copied."""
    import os
    import shutil
    if not FILES_DIR.is_dir():
        return 0
    folder.mkdir(parents=True, exist_ok=True)
    have, n = {f.name for f in folder.iterdir()}, 0
    for src in FILES_DIR.iterdir():
        if not src.is_file() or src.name in have or not src.stat().st_size:
            continue
        part = folder / (src.name + ".part")
        try:
            shutil.copyfile(src, part)
            os.replace(part, folder / src.name)              # whole or not at all
        finally:
            part.unlink(missing_ok=True)
        n += 1
    return n


def auto_mirror(engine, force: bool = False) -> tuple[bool | None, str]:
    """Backup copy once a day if configured. (None, '') = not configured / already done today; (True, path); (False,
    error). The result is written to the settings (shown in Settings and the start-up notification)."""
    with session_scope(engine) as s:
        target = get_setting(s, "backup_mirror_dir", "")
        last = get_setting(s, "backup_mirror_last", "")
    if not target or (not force and last.startswith(datetime.now().strftime("%Y-%m-%d"))):
        return None, ""
    try:
        dest = mirror_backup(engine, target)
        ok, msg = True, str(dest)
    except OSError as e:
        ok, msg = False, str(e)
    with session_scope(engine) as s:
        if ok:
            set_setting(s, "backup_mirror_last", datetime.now().strftime("%Y-%m-%d %H:%M"))
        set_setting(s, "backup_mirror_error", "" if ok else msg)
    from . import log as applog
    (applog.get("db").info if ok else applog.get("db").error)("BACKUP COPY | %s | %s", "ok" if ok else "ERROR", msg)
    return ok, msg


def _kept_backup(engine, sub: str, keep: int = 5) -> Path:
    """Automatic safety backup (before a schema migration / restore): under backups/<sub>/, the newest `keep` are kept —
    so they do not pile up without limit and fill the disk. Manual backups are never touched."""
    from . import paths
    folder = DATA_DIR / paths.BACKUPS / sub
    dest = backup_database(engine, folder)
    for old in paths.backup_files(folder)[:-keep]:
        old.unlink(missing_ok=True)
    return dest


def auto_backup(engine, keep: int = 14) -> Path | None:
    """Automatic backup once a day (at app start); the newest `keep` automatic backups are kept.
    If no backup can be taken it does not stop the app; returns None."""
    src = engine.url.database
    if not src or src == ":memory:":
        return None
    from . import paths
    folder = DATA_DIR / paths.BACKUPS / paths.AUTO
    today = f"{datetime.now():%Y%m%d}"
    try:
        if any(paths._stamp(p).startswith(today) for p in paths.backup_files(folder)):
            return None
        dest = backup_database(engine, folder)
        for old in paths.backup_files(folder)[:-keep]:
            old.unlink(missing_ok=True)
        return dest
    except OSError:
        return None
