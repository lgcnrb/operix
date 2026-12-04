# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Lists texts left untranslated in the English UI: opens every page, the task form and the task card with sample data
and prints the visible label / button / title / tooltip texts that contain Turkish characters.

Usage:  python tools/i18n_check.py          (task titles and names in the sample data are Turkish; they are data)
Exit code 0; --json prints a machine-readable list (used by the test)."""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TR = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
# words that read the same in English (a visible source text without Turkish letters is otherwise checked too:
# "Takvim", "Notlar" have no Turkish letter but are Turkish)
SAME = {"Plan", "Normal", "Risk", "OPERIX", "Excel", "PDF", "CSV", "Python", "Desktop", "Office", "Root", "Notice",
        "Enter", "Esc", "Web", "E-posta", "SMTP", "HTTPS", "IP", "PIN", "OK", "Windows", "Logo", "Admin",
        "Port", "openpyxl", "qrcode", "none"}


def source_texts() -> set[str]:
    """The string constants of the screens and the services: what a user can see without Turkish letters."""
    import ast
    out = set()
    files = list((ROOT / "operix" / "ui").rglob("*.py")) + list((ROOT / "operix" / "services").glob("*.py"))
    for f in files:
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                s = n.value.strip()
                if s and not TR.search(s) and re.search(r"[a-z]", s) and re.fullmatch(r"[A-Za-z][\w /().,:'-]*", s):
                    out.add(s)
    return out - SAME


def main():
    os.environ.setdefault("OPERIX_NO_ANIM", "1")
    tmp = Path(tempfile.mkdtemp())
    os.environ["OPERIX_HOME"] = str(tmp)
    from PyQt6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QGroupBox, QLabel, QLineEdit,
                                 QTableWidget, QTabWidget)
    from sqlalchemy import select
    from operix import i18n
    app = QApplication.instance() or QApplication([])
    i18n.install("en")
    from operix.db import init_db, make_engine, session_scope
    from operix.models import Department, Task, TaskComment, User
    from operix.services import auth, demo
    from operix.ui.base import Context
    from operix.ui.main_window import NAV, MainWindow

    eng = make_engine(f"sqlite:///{tmp / 'i18n.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        demo.seed_demo(s)
        user = auth.user_dict(s.scalar(select(User).where(User.username == "admin")))
        from operix.config import AUTHOR
        data = {"Türkçe", AUTHOR}                            # data: task titles, people, departments, notes
        for x in s.scalars(select(Task)):
            data.update(filter(None, (x.title, x.description, x.cancel_reason, x.place, x.machine, x.next_action,
                                      x.result)))
        from operix.models import TaskDelay, TaskHold, TaskRequest
        for x in s.scalars(select(TaskDelay)):
            data.update(filter(None, (x.note, x.action, x.source, x.impact)))
        for x in s.scalars(select(TaskHold)):
            data.update(filter(None, (x.reason, x.party)))
        data.update(x for r in s.scalars(select(TaskRequest)) for x in (r.reason, r.value) if x)   # value: e.g. a party
        data.update(c.text for c in s.scalars(select(TaskComment)))
        data.update(u.full_name for u in s.scalars(select(User)))
        data.update(d.name for d in s.scalars(select(Department)))
        tid = s.scalar(select(Task.id).where(Task.status == "WAITING_APPROVAL"))
    left: dict[str, str] = {}
    SOURCE = source_texts()

    def is_data(txt: str) -> bool:
        if any(d and d in txt for d in data if TR.search(d)):
            return True
        # "who · date · reason cut short": every part with Turkish letters is (the start of) a data text
        parts = [p.strip().rstrip("…").strip() for p in txt.split(" · ")]
        return len(parts) > 1 and all(not TR.search(p) or any(d.startswith(p) for d in data) for p in parts)

    def scan(root, where, extra=()):
        texts = list(extra)
        for w in root.findChildren(QLabel):
            texts.append(w.text())
        for w in root.findChildren(QAbstractButton):
            texts.append(w.text())
        for w in root.findChildren(QGroupBox):
            texts.append(w.title())
        for w in root.findChildren(QLineEdit):
            texts.append(w.placeholderText())
        for w in root.findChildren(QComboBox):
            texts.append(w.placeholderText())
        for w in root.findChildren(QTabWidget):
            texts += [w.tabText(i) for i in range(w.count())]
        for w in root.findChildren(QTableWidget):
            texts += [w.horizontalHeaderItem(i).text() for i in range(w.columnCount()) if w.horizontalHeaderItem(i)]
        for w in root.findChildren(QAbstractButton) + root.findChildren(QLabel):
            texts.append(w.toolTip())
        for txt in texts:
            plain = re.sub(r"<[^>]+>", " ", txt or "")
            for line in plain.split("\n"):
                line = line.strip()
                # contains Turkish letters, or is in the dictionary but not translated (e.g. "Tema", "Marka")
                plain_tr = line in SOURCE and i18n.t(line) == line          # "Takvim": no Turkish letter
                if line and (TR.search(line) or plain_tr or i18n.t(line) != line) and not is_data(line) \
                        and line not in data:
                    left.setdefault(line, where)

    w = MainWindow(Context(eng, user), app)
    w.show()
    for item in NAV:
        w.go(item[0])
        app.processEvents()
        page = w.stack.currentWidget()
        scan(page, item[0])
        for seg in [x for x in vars(page).values() if type(x).__name__ == "Segmented"]:   # every view / tab
            for key in list(seg.buttons):
                seg.set_current(key)
                app.processEvents()
                scan(page, f"{item[0]}:{key}")
        if item[0] == "reports":                                       # every report of the list, and its print
            from operix.services.reports import REPORTS
            from operix.ui.pages.reports import PreviewDialog
            for key, _title in REPORTS:
                page.select(key)
                app.processEvents()
                scan(page, f"reports:{key}")
                pv = PreviewDialog(w.ctx, page.rep, w)
                scan(pv, f"reports:{key}:preview", pv.doc.toPlainText().splitlines())
                pv.close()
    scan(w, "main")
    from operix.ui.task_dialogs import AskDialog, TaskDialog, TaskFormDialog
    for dlg, where in ((TaskFormDialog(w.ctx), "task form"), (TaskDialog(w.ctx, tid), "task card"),
                       (AskDialog(w, "İşi onayla", "İş kapanır, raporlara ve arşive geçer.", ok_text="Onayla",
                                  date_label="Bitiş tarihi", progress=40, note="Onay notu"), "action")):
        scan(dlg, where)
        if isinstance(dlg, TaskDialog):
            for i in range(dlg.tabs.count()):
                dlg.tabs.setCurrentIndex(i)
                scan(dlg, f"{where}:{i}")
        dlg.close()
    w.close()
    if "--json" in sys.argv:
        print(json.dumps(left, ensure_ascii=False))
    else:
        for k, v in sorted(left.items(), key=lambda x: x[1]):
            print(f"{v}\t{k}")
        print(f"# {len(left)} çevrilmemiş metin", file=sys.stderr)


if __name__ == "__main__":
    main()
