"""Screens stay in sync: a change made anywhere (this program, the web server, another computer on the same
database) is detected; heartbeats and the access log are not changes."""
import sqlite3
from datetime import date

from operix.db import init_db, make_engine, session_scope
from operix.services import auth, changes, tasks


def _eng(tmp_path):
    e = make_engine(f"sqlite:///{tmp_path / 's.db'}")
    init_db(e)
    with session_scope(e) as s:
        auth.create_user(s, "admin", "Yönetici", "ADMIN", "parola1234")
    return e, tmp_path / "s.db"


def _admin(s):
    return auth.user_dict(s.scalar(auth.select(auth.User).where(auth.User.username == "admin")))


def test_watcher_sees_changes_from_any_connection(tmp_path):
    eng, path = _eng(tmp_path)
    w = changes.Watcher(eng)
    start = w.poll()
    assert w.poll() == start                                           # nothing changed
    with session_scope(eng) as s:
        tasks.create_task(s, _admin(s), title="Birinci iş", plan_end=date.today())
    after_app = w.poll()
    assert after_app == start + 1                                      # this program (desktop / web server)
    other = make_engine(f"sqlite:///{path}")                         # another computer running the app on the same DB
    with session_scope(other) as s:
        tasks.create_task(s, _admin(s), title="İkinci iş", plan_end=date.today())
    other.dispose()
    assert w.poll() == after_app + 1
    w.close()
    eng.dispose()


def test_heartbeats_and_access_log_are_not_changes(tmp_path):
    """Every web request writes (session heartbeat, access log); only business data counts as a change."""
    from datetime import datetime
    from operix.models import User
    from operix.services import sessions
    eng, path = _eng(tmp_path)
    w = changes.Watcher(eng)
    start = w.poll()
    with session_scope(eng) as s:
        u = s.query(User).filter_by(username="admin").one()
        sid = sessions.start(s, auth.user_dict(u), "web", "PC-1", "1.2.3.4")
        u.last_login = datetime.now()
    with session_scope(eng) as s:
        sessions.touch(s, sid)
    raw = sqlite3.connect(path)                                          # the access log is written in batches
    raw.execute("INSERT INTO web_access_log (ts, username, ip, device, method, path, action, status, ms, detail) "
                "VALUES ('2026-11-24 10:00:00', 'admin', '1.2.3.4', 'x', 'GET', '/api/version', '', 200, 3, '')")
    raw.commit()
    raw.close()
    assert w.poll() == start                                             # nothing a screen shows has changed
    with session_scope(eng) as s:
        tasks.create_task(s, _admin(s), title="Yeni iş", plan_end=date.today())
    assert w.poll() == start + 1
    w.close()
    eng.dispose()
