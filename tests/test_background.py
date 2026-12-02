"""Background running: jobs (backup, copy, task reminders, email), flow (continue / quit when the window closes),
single instance, Windows start-up entry."""
import sys
from datetime import date, datetime, timedelta

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from operix import db
from operix.config import APP_ORG
from operix.db import init_db, make_engine, session_scope
from operix.models import Notification
from operix.services import auth, mailer, tasks
from operix.ui import background as bg


@pytest.fixture
def eng(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    e = make_engine(f"sqlite:///{tmp_path / 'b.db'}")
    init_db(e)
    yield e
    e.dispose()


def test_jobs_backup_reminders_and_mail(eng, tmp_path, monkeypatch):
    jobs = bg.BackgroundJobs(eng)
    got = []
    jobs.notify.connect(lambda t, m, k: got.append((t, m, k)))
    with session_scope(eng) as s:
        u = auth.create_user(s, "admin", "Yönetici", "ADMIN", "parola1234", email="admin@ornek.com")
        s.flush()
        tasks.create_task(s, auth.user_dict(u), title="Geciken iş", owner_id=u.id,
                          plan_start=date.today() - timedelta(days=5), plan_end=date.today() - timedelta(days=1))
        db.set_setting(s, "backup_mirror_dir", str(tmp_path / "yok"))     # unreachable copy folder
    jobs.tick()
    assert list((tmp_path / "backups" / "auto").glob("operix_backup_*.db"))   # daily backup
    assert ("Yedek kopyası alınamadı", ) == tuple(g[0] for g in got if g[2] == "error")
    assert QSettings(APP_ORG, "OPERIX").value("bg/last")
    assert jobs.status["overdue"] == 1
    with session_scope(eng) as s:                                   # the overdue reminder was written once
        assert [n.kind for n in s.query(Notification)].count("OVERDUE") == 1
    jobs.tick()
    with session_scope(eng) as s:
        assert [n.kind for n in s.query(Notification)].count("OVERDUE") == 1
    # email: time has come → sent in the background, marked
    with session_scope(eng) as s:
        mailer.save_config(s, {"mail_enabled": True, "mail_host": "smtp.x.com", "mail_port": 587,
                               "mail_security": "starttls", "mail_to": "a@x.com", "mail_hour": 0}, password="p")
    sent = []
    monkeypatch.setattr(mailer, "send", lambda cfg, *a, **k: sent.append(cfg["recipients"]))
    jobs._mail()
    for _ in range(50):
        QApplication.instance().processEvents()
        if not jobs._mail_busy:
            break
        import time
        time.sleep(0.02)
    assert sent == [["a@x.com"]] and any(g[0] == "Günlük özet gönderildi" for g in got)
    with session_scope(eng) as s:
        assert db.get_setting(s, "mail_last_sent") == datetime.now().strftime("%Y-%m-%d")
    sent.clear()
    jobs._mail()                                                    # sent today: no repeat
    assert sent == []


def test_job_failure_does_not_stop_others(eng, monkeypatch):
    jobs = bg.BackgroundJobs(eng)
    calls = []
    monkeypatch.setattr(jobs, "_backup", lambda: (_ for _ in ()).throw(RuntimeError("disk")))
    monkeypatch.setattr(jobs, "_reminders", lambda: calls.append("hatırlatma"))
    monkeypatch.setattr(jobs, "_mail", lambda: calls.append("mail"))
    jobs.tick()
    assert calls == ["hatırlatma", "mail"]


def test_controller_close_keeps_running_and_logout(eng, monkeypatch):
    from operix.services import auth
    from operix.ui import login
    with session_scope(eng) as s:
        auth.create_user(s, "admin", "Ad Soyad", "ADMIN", "admin12345")
    with session_scope(eng) as s:
        user = auth.user_dict(s.scalar(auth.select(auth.User).where(auth.User.username == "admin")))
    logins = []

    class FakeLogin:
        def __init__(self, engine):
            self.user = user

        def exec(self):
            logins.append(1)
            return 1
    monkeypatch.setattr(login, "LoginDialog", FakeLogin)
    app = QApplication.instance()
    quits = []
    monkeypatch.setattr(app, "quit", lambda: quits.append(1))

    class FakeTray:
        msgs = []

        def message(self, t, m, k="info"):
            self.msgs.append(t)

        def hide(self):
            pass
    bg.set_bg_enabled(True)
    ctrl = bg.AppController(app, eng, use_tray=False)
    ctrl.tray = FakeTray()                                          # background on, notification area available
    ctrl.open_ui()
    assert ctrl.win is not None and len(logins) == 1
    ctrl.win.close()                                                # window closed → session ends, app keeps running
    assert ctrl.win is None and quits == [] and FakeTray.msgs == ["OPERIX"]
    ctrl.open_ui()                                                  # icon → Open: sign in again
    assert ctrl.win is not None and len(logins) == 2
    ctrl.open_ui()                                                  # again while open: no new window / sign-in
    assert len(logins) == 2
    ctrl.win.logout_requested.emit()                                # sign out → login window again
    app.processEvents()
    assert len(logins) == 3 and ctrl.win is not None
    bg.set_bg_enabled(False)                                        # background off: the app ends when the window closes
    ctrl.win.close()
    assert quits == [1]
    bg.set_bg_enabled(True)
    ctrl2 = bg.AppController(app, eng, use_tray=False)              # without a notification area it always ends
    ctrl2.open_ui()
    ctrl2.win.close()
    assert quits == [1, 1]
    # background notification inside the app while the window is open, Windows notification while closed
    ctrl3 = bg.AppController(app, eng, use_tray=False)
    ctrl3.tray = FakeTray()
    FakeTray.msgs.clear()
    ctrl3._job_notice("Günlük özet gönderildi", "a@x.com", "info")
    assert FakeTray.msgs == ["Günlük özet gönderildi"]
    ctrl3.open_ui()
    n0 = len(ctrl3.win.notices.items)
    ctrl3._job_notice("Günlük özet gönderildi", "a@x.com", "info")
    assert len(ctrl3.win.notices.items) == n0 + 1 and FakeTray.msgs == ["Günlük özet gönderildi"]
    ctrl3.quit()


def test_single_instance():
    a = bg.SingleInstance()
    a.name += "-test"
    assert not a.already_running()
    a.listen()
    hits = []
    a.activated.connect(lambda: hits.append(1))
    b = bg.SingleInstance()
    b.name = a.name
    assert b.already_running()
    for _ in range(50):
        QApplication.instance().processEvents()
        if hits:
            break
    assert hits == [1]
    a.server.close()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows kayıt defteri")
def test_autostart_registry(monkeypatch):
    from operix import autostart
    monkeypatch.setattr(autostart, "NAME", "OPERIX_TEST")
    try:
        assert autostart.set_enabled(True) and autostart.is_enabled()
        assert "--tray" in autostart.command()
        assert not autostart.set_enabled(False) and not autostart.is_enabled()
    finally:
        autostart.set_enabled(False)
