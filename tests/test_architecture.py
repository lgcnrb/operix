"""Architectural safeguards: database guards, versioned schema migrations, error hierarchy, health check, backups."""
from datetime import date, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from operix import db
from operix.db import health_check, init_db, make_engine, migrate, schema_version, session_scope
from operix.errors import DataGuardError, DomainError, SchemaVersionError, guard_message
from operix.models import AuditLog, Task, TaskLog
from operix.services import auth, departments, picklists, tasks


def _with_task(s, done: bool = False) -> int:
    u = auth.create_user(s, "admin", "Yönetici", "ADMIN", "abc12345")
    s.flush()
    me = auth.user_dict(u)
    tid = tasks.create_task(s, me, title="Deneme işi", owner_id=u.id, plan_start=date.today() - timedelta(days=3),
                            plan_end=date.today())
    if done:
        tasks.complete_task(s, me, tid, result="Yapıldı, kontrol edildi")
    return tid


def _raw(engine, sql):
    with engine.begin() as c:
        c.exec_driver_sql(sql)


def test_history_cannot_be_updated_or_deleted_even_outside_app(engine):
    with session_scope(engine) as s:
        _with_task(s)
    for sql in ("UPDATE task_log SET new = 'x'", "DELETE FROM task_log", "DELETE FROM task",
                "UPDATE audit_log SET detail = 'x'", "DELETE FROM audit_log"):
        with pytest.raises(IntegrityError) as e:
            _raw(engine, sql)
        assert guard_message(e.value), sql
    with session_scope(engine) as s:
        assert s.scalar(select(TaskLog.field)) == "new"


def test_orm_update_of_history_is_blocked(engine):
    with session_scope(engine) as s:
        _with_task(s)
    with pytest.raises(DataGuardError, match="değiştirilemez"):     # turned into a business-rule error in the session
        with session_scope(engine) as s:
            s.scalar(select(TaskLog)).new = "x"


def test_task_rules_hold_even_outside_app(engine):
    """A code bug or a write from DB Browser: the database refuses what would break the task rules."""
    with session_scope(engine) as s:
        tid = _with_task(s)
    bad = [f"UPDATE task SET status = 'DONE', approved_by = 'x' WHERE id = {tid}",           # done without an end date
           f"UPDATE task SET status = 'WAITING_APPROVAL' WHERE id = {tid}",
           f"UPDATE task SET status = 'DONE', actual_end = '2026-01-01' WHERE id = {tid}",   # done without approval
           f"UPDATE task SET status = 'CANCELLED' WHERE id = {tid}",                         # cancelled without a reason
           f"UPDATE task SET status = 'HELD' WHERE id = {tid}",                              # unknown status
           f"UPDATE task SET priority = 'URGENT' WHERE id = {tid}",
           f"UPDATE task SET plan_start = '2026-02-02', plan_end = '2026-01-01' WHERE id = {tid}",
           f"UPDATE task SET progress = 140 WHERE id = {tid}"]
    for sql in bad:
        with pytest.raises(IntegrityError) as e:
            _raw(engine, sql)
        assert guard_message(e.value), sql
    with session_scope(engine) as s:
        assert tasks.integrity(s) == []


def test_closed_task_is_locked(engine):
    with session_scope(engine) as s:
        tid = _with_task(s, done=True)
    with pytest.raises(IntegrityError) as e:
        _raw(engine, f"UPDATE task SET title = 'başka', plan_end = '2030-01-01' WHERE id = {tid}")
    assert "Kapanmış" in guard_message(e.value)


def test_department_with_tasks_cannot_be_deleted(engine):
    with session_scope(engine) as s:
        u = auth.create_user(s, "admin", "Yönetici", "ADMIN", "abc12345")
        s.flush()
        d = departments.create(s, "Bakım")
        tasks.create_task(s, auth.user_dict(u), title="Pano kontrolü", department_id=d, plan_end=date.today())
    with pytest.raises(IntegrityError):
        _raw(engine, f"DELETE FROM department WHERE id = {d}")


def test_audit_log_is_append_only(engine):
    with session_scope(engine) as s:
        auth.audit(s, "ali", "SETTING", "deneme")
    with pytest.raises(IntegrityError):
        _raw(engine, "DELETE FROM audit_log")
    with session_scope(engine) as s:
        assert s.scalar(select(AuditLog.detail)) == "deneme"


def test_schema_version_and_newer_db_refused(engine):
    assert schema_version(engine) == db.SCHEMA_VERSION
    assert migrate(engine) == []                                    # running it again does nothing
    _raw(engine, f"PRAGMA user_version = {db.SCHEMA_VERSION + 1}")
    with pytest.raises(SchemaVersionError):
        init_db(engine)


def test_missing_guards_are_rebuilt(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'eski.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        _with_task(s)
    with eng.begin() as c:                                          # guards removed from outside
        for name in db.GUARDS:
            c.exec_driver_sql(f"DROP TRIGGER {name}")
    assert any("korumaları eksik" in p for p in health_check(eng))
    init_db(eng)
    assert schema_version(eng) == db.SCHEMA_VERSION and health_check(eng) == []
    eng.dispose()


def test_error_hierarchy():
    for cls in (tasks.TaskError, departments.DepartmentError, picklists.PickListError, auth.AuthError,
                DataGuardError, SchemaVersionError):
        assert issubclass(cls, DomainError)


def test_health_check_clean(engine):
    assert health_check(engine) == []


def test_backup_restore_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'canli.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        _with_task(s)
    bak = db.backup_database(eng, tmp_path / "Yedek #1 %20")
    with session_scope(eng) as s:
        me = auth.user_dict(s.scalar(select(auth.User).where(auth.User.username == "admin")))
        tasks.create_task(s, me, title="Sonradan açılan", plan_end=date.today())
    info = db.inspect_backup(bak)
    assert info["tasks"] == 1 and info["users"] == 1 and info["history"] == 1
    safety = db.restore_database(eng, bak)
    assert safety.exists()
    with session_scope(eng) as s:
        assert [t.title for t in s.scalars(select(Task))] == ["Deneme işi"]
    assert health_check(eng) == []                     # guards rebuilt
    junk = tmp_path / "x.db"
    junk.write_bytes(b"not a db")
    with pytest.raises(ValueError):
        db.inspect_backup(junk)
    eng.dispose()


def test_recover_mirrored_attachment_on_empty_install(engine, tmp_path, monkeypatch):
    source_files = tmp_path / "original"
    monkeypatch.setattr(db, "FILES_DIR", source_files)
    monkeypatch.setattr(tasks, "FILES_DIR", source_files)
    with session_scope(engine) as session:
        tid = _with_task(session)
        user = auth.user_dict(session.scalar(select(auth.User)))
        fid = tasks.add_file(session, user, tid, "kanit.txt", data=b"evidence")
    backup = db.mirror_backup(engine, tmp_path)
    fresh = make_engine(f"sqlite:///{tmp_path / 'fresh.db'}")
    init_db(fresh)
    monkeypatch.setattr(db, "FILES_DIR", tmp_path / "new-files")
    monkeypatch.setattr(tasks, "FILES_DIR", db.FILES_DIR)
    mirrored = next((backup.parent / "files").iterdir())
    mirror_bytes = mirrored.read_bytes()
    mirrored.write_bytes(b"")
    assert db.restore_attachments_preview(backup) == (0, 0, {mirrored.name})
    with pytest.raises(ValueError, match="eksik"):
        db.restore_database(fresh, backup)
    assert db.inspect_backup(fresh.url.database)["tasks"] == 0
    mirrored.write_bytes(mirror_bytes)
    assert db.restore_attachments_preview(backup) == (0, 1, frozenset())
    db.restore_database(fresh, backup)
    with session_scope(fresh) as session:
        path, name = tasks.file_path(session, user, fid)
        assert name == "kanit.txt" and path.read_bytes() == b"evidence"
    assert db.restore_attachments_preview(backup) == (1, 0, frozenset())
    fresh.dispose()


def test_schema_matches_models(tmp_path, monkeypatch):
    """Every table / column in the model exists in the database. If a new column is added and _NEW_COLUMNS / the
    migration is forgotten, this test and the health check catch it."""
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    fresh = make_engine(f"sqlite:///{tmp_path / 'yeni.db'}")
    init_db(fresh)
    assert db.missing_columns(fresh) == [] and health_check(fresh) == []
    old = make_engine(f"sqlite:///{tmp_path / 'eski.db'}")       # a table missing: create_all completes it
    init_db(old)
    with old.begin() as c:
        c.exec_driver_sql("DROP TABLE notification")
    assert "notification (tablo)" in db.missing_columns(old)
    assert any("Şema modelle uyumsuz" in p for p in health_check(old))
    init_db(old)
    assert db.missing_columns(old) == [] and db.schema_version(old) == db.SCHEMA_VERSION
    fresh.dispose()
    old.dispose()


def test_network_database_does_not_use_wal(tmp_path, monkeypatch):
    """WAL is unsafe on a network folder (several computers): there the rollback journal is used."""
    import sqlite3
    from contextlib import closing
    assert db.is_network_path(r"\\server\share\operix\operix.db") and db.is_network_path("//server/share/w.db")
    assert not db.is_network_path(str(tmp_path / "w.db")) and not db.is_network_path(":memory:")
    for net, want in ((False, "wal"), (True, "delete")):
        monkeypatch.setattr(db, "is_network_path", lambda p, net=net: net)
        f = tmp_path / f"{want}.db"
        e = db.make_engine(f"sqlite:///{f.as_posix()}")
        db.init_db(e)
        e.dispose()
        with closing(sqlite3.connect(f)) as c:
            assert c.execute("PRAGMA journal_mode").fetchone()[0] == want


def test_failed_restore_trial_keeps_live_data(engine, tmp_path, monkeypatch):
    with session_scope(engine) as s:
        _with_task(s)
    backup = db.backup_database(engine, tmp_path)
    before = db.inspect_backup(engine.url.database)
    monkeypatch.setattr(db, "health_check", lambda trial: ["trial failed"])
    with pytest.raises(ValueError, match="trial failed"):
        db.restore_database(engine, backup)
    assert db.inspect_backup(engine.url.database) == before


def test_tampered_history_blocks_restore(engine, tmp_path):
    """A backup whose history was changed from outside (guards removed, a record edited) is not restored."""
    import sqlite3
    from contextlib import closing
    with session_scope(engine) as s:
        _with_task(s)
    bak = db.backup_database(engine, tmp_path)
    with closing(sqlite3.connect(bak)) as c:
        c.execute("DROP TRIGGER trg_task_log_no_update")
        c.execute("UPDATE task_log SET new = 'sahte'")
        c.commit()
    with pytest.raises(ValueError, match="mühr"):
        db.restore_database(engine, bak)


def test_schema_2_database_gets_department_units(tmp_path, monkeypatch):
    """A database from before department units (schema 2, no place_department table) is upgraded on start: the
    table appears, existing units stay shared by every department and the tasks keep their unit."""
    from operix.services import picklists
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'v2.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        me = auth.user_dict(auth.create_user(s, "admin", "Yönetici", "ADMIN", "parola1234"))
    with session_scope(eng) as s:
        tid = tasks.create_task(s, me, title="Eski iş", place="Hat 1", plan_end=date.today())
    with eng.begin() as c:
        c.exec_driver_sql("DROP TABLE place_department")
        c.exec_driver_sql("PRAGMA user_version = 2")
    init_db(eng)
    assert db.schema_version(eng) == db.SCHEMA_VERSION and db.missing_columns(eng) == []
    with session_scope(eng) as s:
        assert picklists.place_links(s) == {"Hat 1": []}
        assert s.get(Task, tid).place == "Hat 1"
    eng.dispose()


def test_schema_3_database_gets_first_deadlines_from_the_history(tmp_path, monkeypatch):
    """An old database (schema 3): the new columns and tables appear, the status guards accept the new statuses and
    the first deadline of a task whose deadline was changed is the one before the first change."""
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'v3.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        me = auth.user_dict(auth.create_user(s, "admin", "Yönetici", "ADMIN", "parola1234"))
    with session_scope(eng) as s:
        tid = tasks.create_task(s, me, title="Eski iş", plan_end=date(2026, 11, 10))
        tasks.update_task(s, me, tid, plan_end=date(2026, 11, 20), reason="Erteleme")
    with eng.begin() as c:
        c.exec_driver_sql("DROP TRIGGER trg_task_first_due")              # what an old database looks like
        c.exec_driver_sql("UPDATE task SET first_due = NULL")
        for name in ("task_delay", "task_hold", "task_request"):
            c.exec_driver_sql(f"DROP TABLE {name}")
        c.exec_driver_sql("PRAGMA user_version = 3")
    init_db(eng)
    assert db.schema_version(eng) == db.SCHEMA_VERSION and db.missing_columns(eng) == [] and health_check(eng) == []
    with session_scope(eng) as s:
        assert s.get(Task, tid).first_due == date(2026, 11, 10)
        s.get(Task, tid).status = "ON_HOLD"                               # a new status passes the rebuilt guard
    eng.dispose()


def test_schema_4_database_gets_risk_tables(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'v4.db'}")
    init_db(eng)
    with eng.begin() as c:
        for name in ("task_risk", "task_action", "task_decision", "task_link"):
            c.exec_driver_sql(f"DROP TABLE {name}")
        c.exec_driver_sql("PRAGMA user_version = 4")
    init_db(eng)
    assert db.schema_version(eng) == db.SCHEMA_VERSION and db.missing_columns(eng) == [] and health_check(eng) == []
    eng.dispose()


def test_schema_5_database_gets_support_and_report_versions(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'v5.db'}")
    init_db(eng)
    with eng.begin() as c:
        for name in ("task_support", "report_snapshot"):
            c.exec_driver_sql(f"DROP TABLE {name}")
        c.exec_driver_sql("PRAGMA user_version = 5")
    init_db(eng)
    assert db.schema_version(eng) == db.SCHEMA_VERSION and db.missing_columns(eng) == [] and health_check(eng) == []
    eng.dispose()


def test_schema_6_delay_records_get_their_stage(tmp_path, monkeypatch):
    """Old delay records were about the deadline: they become DUE, and the guard holds the new column too."""
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'v6.db'}")
    init_db(eng)
    with eng.begin() as c:
        c.exec_driver_sql("INSERT INTO task (title, status, priority, progress, created_by, created_at, updated_at) "
                          "VALUES ('Eski iş', 'IN_PROGRESS', 'NORMAL', 0, 'x', '2026-01-01', '2026-01-01')")
        c.exec_driver_sql("DROP TRIGGER trg_task_delay_fixed")
        c.exec_driver_sql("ALTER TABLE task_delay DROP COLUMN stage")
        c.exec_driver_sql("INSERT INTO task_delay (task_id, ts, username, reason, note, source_kind, source, impact, "
                          "action) VALUES (1, '2026-01-02', 'x', 'G01', 'Parça yok', '', '', '', '')")
        c.exec_driver_sql("PRAGMA user_version = 6")
    init_db(eng)
    assert db.schema_version(eng) == db.SCHEMA_VERSION and db.missing_columns(eng) == [] and health_check(eng) == []
    with eng.begin() as c:
        assert c.exec_driver_sql("SELECT stage FROM task_delay").scalar() == "DUE"
    with pytest.raises(Exception, match="değiştirilemez"), eng.begin() as c:
        c.exec_driver_sql("UPDATE task_delay SET stage = 'START'")
    eng.dispose()


def test_work_records_take_the_time_from_the_clock():
    """Task and risk records are written with clock.now() (the demo lives each story on its day); a stray
    datetime.now() there would stamp a demo event with today and break its order."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "operix"
    for rel in ("services/tasks.py", "services/risks.py", "services/picklists.py", "models.py"):
        text = (root / rel).read_text(encoding="utf-8")
        assert "datetime.now()" not in text and "default=datetime.now" not in text, rel
    from datetime import datetime, timedelta
    from operix import clock
    past = datetime.now() - timedelta(days=30)
    with clock.at(past):
        assert clock.now() == past and clock.today() == past.date()
    with clock.at(datetime.now() + timedelta(days=5)):          # the future cannot have happened
        assert clock.now() <= datetime.now()
    assert abs((clock.now() - datetime.now()).total_seconds()) < 5


def test_a_real_installation_keeps_its_windows_names():
    """The single-instance lock, the start-up entry and the taskbar id stay 'OPERIX' unless OPERIX_INSTANCE says
    otherwise — only the demo build (tools/demo_entry.py) sets it, so it never replaces a real installation's."""
    import os
    from pathlib import Path
    from operix import autostart, config
    assert os.environ.get("OPERIX_INSTANCE") is None and config.INSTANCE == "OPERIX" and autostart.NAME == "OPERIX"
    entry = (Path(__file__).resolve().parents[1] / "tools" / "demo_entry.py").read_text(encoding="utf-8")
    assert 'os.environ["OPERIX_INSTANCE"] = "OPERIX_Demo"' in entry and "OPERIX_SEAL_KEY_FILE" in entry


def test_every_code_folder_is_a_package():
    """Every folder of operix with Python files has an __init__.py: PyInstaller leaves a namespace folder's modules
    out when they are loaded by name (the demo package once missed every page of operix/ui/pages)."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "operix"
    missing = [str(d.relative_to(root.parent)) for d in [root, *root.rglob("*")]
               if d.is_dir() and d.name != "__pycache__" and any(d.glob("*.py")) and not (d / "__init__.py").exists()]
    assert missing == []


def test_staff_calendar_migration_from_every_day(engine):
    from datetime import date
    from operix.workdays import from_settings

    with db.session_scope(engine) as s:
        db.set_setting(s, "work_week", "1234567")
    with engine.begin() as c:
        c.exec_driver_sql("PRAGMA user_version = 9")
    db.migrate(engine, backup=False)
    with db.session_scope(engine) as s:
        calendar = from_settings(s)
        assert calendar.is_workday(date(2026, 12, 5))
        assert not calendar.is_workday(date(2026, 12, 6))
        assert calendar.between(date(2026, 12, 4), date(2026, 12, 7)) == 2
