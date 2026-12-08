# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Screenshots for the user guide: the pages and the task dialogs the guide talks about, taken in the light theme
on the invented sample data (services/demo.py) in a temporary data folder — nothing real is touched.

    python tools/guide_screens.py              # Turkish and English → docs/guide/tr, docs/guide/en
    python tools/guide_screens.py --lang en    # one language
Each language runs in its own process (the UI texts are translated when a widget is made)."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "guide"
WIDTH = 1280                                   # pictures wider than this are scaled down (smaller guide file)


def _settle(app, seconds: float = 0.5):
    t = time.time()
    while time.time() - t < seconds:
        app.processEvents()


def shoot(lang: str) -> int:
    home = Path(tempfile.mkdtemp(prefix="operix_guide_"))
    os.environ.update(OPERIX_HOME=str(home), QT_QPA_PLATFORM="offscreen", OPERIX_NO_ANIM="1",
                      OPERIX_SETTINGS_ORG="OPERIX_GuideScreens")
    os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
    sys.path.insert(0, str(ROOT))
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from operix import i18n
    i18n.install(lang)
    from sqlalchemy import select
    from operix.db import init_db, make_engine, session_scope
    from operix.models import Task, User
    from operix.services import auth, demo, tasks
    from operix.ui import task_dialogs as td
    from operix.ui.base import Context
    from operix.ui.main_window import MainWindow
    from operix.ui.theme import apply_theme
    eng = make_engine(f"sqlite:///{(home / 'g.db').as_posix()}")
    init_db(eng)
    with session_scope(eng) as s:
        demo.seed_demo(s)
    out = OUT / lang
    out.mkdir(parents=True, exist_ok=True)
    apply_theme(app, "light")

    def user(name):
        with session_scope(eng) as s:
            return auth.user_dict(s.scalar(select(User).where(User.username == name)))

    def task(title, who="admin"):                  # as the person in the picture: the dialog shows what they may do
        viewer = user(who)
        with session_scope(eng) as s:
            t = s.scalar(select(Task).where(Task.title == title))
            return tasks.get_task(s, viewer, t.id)

    def save(widget, name):
        img = widget.grab().toImage()
        if img.width() > WIDTH:
            img = img.scaledToWidth(WIDTH, Qt.TransformationMode.SmoothTransformation)
        img.save(str(out / f"{name}.png"))
        print(f"{lang} {name}")

    windows = {}

    def window(name):
        if name not in windows:
            w = MainWindow(Context(eng, user(name)), app)
            w.resize(1440, 900)
            w.show()
            windows[name] = w
        return windows[name]

    def page(name, who, key, params=None):
        w = window(who)
        w.go(key, params or {})
        _settle(app, 0.8)
        save(w, name)

    def dialog(name, make, tab=None):
        d = make()
        if tab is not None:
            d.tabs.setCurrentIndex(tab)
        d.show()
        _settle(app, 0.4)
        save(d, name)
        d.close()

    from operix.ui.login import LoginDialog
    dialog("01_login", lambda: LoginDialog(eng))
    page("02_home_staff", "ali.k", "home")
    page("03_home_manager", "bakim.mudur", "home")
    page("04_home_admin", "admin", "home")
    page("05_tasks", "bakim.mudur", "tasks", {"view": "open"})
    mgr, ali = window("bakim.mudur"), window("ali.k")
    dialog("06_task_form", lambda: td.TaskFormDialog(mgr.ctx, preset={"owner_id": user("ali.k")["id"]}, parent=mgr))
    hose = task("TX-2 banyo pompası salmastra değişimi", "ali.k")                          # Ali's planned task
    comp = task("DI su ünitesi filtre değişimi", "ali.k")                     # Ali's task in progress
    dialog("07_task_card", lambda: td.TaskDialog(ali.ctx, comp["id"], ali))
    dialog("08_start", lambda: td.StartDialog(ali, hose))
    dialog("09_update", lambda: td.UpdateDialog(ali, comp))
    dialog("10_hold", lambda: td.HoldDialog(ali))
    ali_user = user("ali.k")
    with session_scope(eng) as s:
        users = tasks.assignable_users(s, ali_user, comp["department_id"])
    dialog("11_delay", lambda: td.DelayDialog(ali, ali.ctx, comp, users))
    dialog("12_request", lambda: td.RequestDialog(ali, comp, users))
    dialog("13_complete", lambda: td.CompleteDialog(ali, comp, False))
    late = task("Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası")                      # overdue, reason missing
    owner = next(u for u in ("emre.s", "selin.c") if user(u)["id"] == late["owner_id"])
    late = task("Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası", owner)
    lw = window(owner)
    dialog("14_update_late", lambda: td.UpdateDialog(lw, late))
    dialog("15_task_card_history", lambda: td.TaskDialog(lw.ctx, late["id"], lw), tab=2)
    waiting = task("Kimyasal besleme odası acil duş ve göz yıkama testi")                   # waits for the manager
    dialog("16_task_card_approve", lambda: td.TaskDialog(mgr.ctx, waiting["id"], mgr))
    page("17_dashboard", "bakim.mudur", "dashboard")
    page("18_calendar", "bakim.mudur", "calendar")
    page("19_risks", "bakim.mudur", "risks")
    page("20_reports", "bakim.mudur", "reports", {"report": "pareto"})
    page("21_reports_delays", "bakim.mudur", "reports", {"report": "delays"})
    page("21_reports_flow", "bakim.mudur", "reports", {"report": "flow"})            # the preview below shows it
    from operix.ui.pages.reports import PreviewDialog
    top = window("bakim.mudur")
    dialog("21_reports_preview", lambda: PreviewDialog(top.ctx, top.pages["reports"].rep, top))
    page("22_departments", "admin", "departments")
    page("23_users", "admin", "users")
    page("24_picklists", "admin", "picklists")
    page("25_settings_rules", "admin", "settings", {"section": "rules"})
    page("26_settings_data", "admin", "settings", {"section": "data"})
    page("27_settings_web", "admin", "settings", {"section": "web"})
    for w in windows.values():
        w.close()
    shutil.rmtree(home, ignore_errors=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", choices=["tr", "en"])
    a = ap.parse_args()
    if a.lang:
        return shoot(a.lang)
    for lang in ("tr", "en"):                  # one process per language
        r = subprocess.run([sys.executable, __file__, "--lang", lang], cwd=ROOT)
        if r.returncode:
            return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
