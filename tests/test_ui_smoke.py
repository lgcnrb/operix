"""Desktop UI: every page in both themes, the task form and the task card through a whole flow, dashboard, calendar,
reports, departments, lists, users, global search, notifications, the self-test — offscreen Qt with real data."""
from datetime import date, timedelta

import pytest
from sqlalchemy import select

pytest.importorskip("PyQt6")

from operix.db import init_db, make_engine, session_scope  # noqa: E402
from operix.models import Task, User  # noqa: E402
from operix.services import auth, demo, tasks  # noqa: E402


def _demo(tmp_path, name="d.db"):
    eng = make_engine(f"sqlite:///{tmp_path / name}")
    init_db(eng)
    with session_scope(eng) as s:
        demo.seed_demo(s)
    return eng


def _user(eng, username):
    with session_scope(eng) as s:
        return auth.user_dict(s.scalar(select(User).where(User.username == username)))


def _window(eng, username="admin", monkeypatch=None):
    from PyQt6.QtWidgets import QApplication
    from operix.ui.base import Context
    from operix.ui.main_window import MainWindow
    if monkeypatch is not None:
        monkeypatch.setattr(MainWindow, "_startup_audit", lambda _self: None)
    w = MainWindow(Context(eng, _user(eng, username)), QApplication.instance())
    w.resize(1400, 900)
    w.show()
    return w


def test_table_refresh_preserves_record_selection_only_when_it_still_matches():
    from PyQt6.QtCore import Qt
    from operix.ui.base import make_table, selected_key, set_rows

    table = make_table(["İş"], sort=(0, Qt.SortOrder.AscendingOrder))
    set_rows(table, [["Alpha"], ["Bravo"]], [11, 22], preserve_selection=True)
    table.selectRow(1)
    assert selected_key(table) == 22
    set_rows(table, [["Alpha"], ["Aardvark"]], [11, 22], preserve_selection=True)
    assert selected_key(table) == 22 and table.selectedItems()[0].row() == 0
    set_rows(table, [["Alpha"]], [11], preserve_selection=True)
    assert selected_key(table) is None


def test_desktop_theme_contrast_and_native_palette():
    from PyQt6.QtGui import QPalette
    from PyQt6.QtWidgets import QApplication
    from operix.ui.theme import ACCENTS, THEMES, T, apply_theme, contrast

    app = QApplication.instance()
    previous, accent = T.name, T.c.get("accent", "mavi")
    try:
        for theme, _ in THEMES:
            for color in ACCENTS if theme in ("light", "dark") else ("mavi",):
                apply_theme(app, theme, color)
                c = T.c
                for foreground, background in (
                    ("faint", "surface2"), ("muted", "bg"), ("primary", "surface"),
                    ("on_primary", "primary"), ("on_primary", "primary_hover"), ("text", "selection"),
                    ("success", "success_soft"), ("warning", "warning_soft"), ("danger", "danger_soft"),
                ):
                    assert contrast(c[foreground], c[background]) >= 4.5, (theme, color, foreground, background)
                assert app.palette().color(QPalette.ColorRole.Base).name().lower() == c["surface"].lower()
    finally:
        apply_theme(app, previous, accent)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_all_pages_open(tmp_path, theme, monkeypatch):
    from PyQt6.QtWidgets import QApplication
    from operix.ui.main_window import NAV
    from operix.ui.theme import apply_theme
    app = QApplication.instance()
    apply_theme(app, theme)
    eng = _demo(tmp_path)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        for key, *_ in NAV:
            w.go(key)
            app.processEvents()
            assert w.current in (key, "users", "settings")      # hosted pages open inside their host
            w.grab()
        assert w.nav_badges["tasks"].property("count") >= 1     # overdue tasks
        assert not w.alert.isVisibleTo(w)                       # the banners belong to the dashboard only
        w.go("dashboard")
        assert w.alert_boxes["overdue"].isVisibleTo(w) and w.alert_boxes["waiting"].isVisibleTo(w)
        w.close()
    finally:
        apply_theme(app, "light")
        eng.dispose()


@pytest.mark.parametrize("username, visible, hidden", [
    ("ali.k", {"home", "tasks", "calendar"}, {"dashboard", "reports", "departments", "picklists", "users", "settings"}),
    ("bakim.mudur", {"home", "dashboard", "tasks", "calendar", "reports", "picklists", "audit_log"},
     {"departments", "users", "settings"}),
    ("wet.lider", {"home", "tasks", "calendar"}, {"users", "departments", "audit_log"}),
    ("admin", {"departments", "users", "settings", "picklists"}, set()),
])
def test_role_navigation(tmp_path, monkeypatch, username, visible, hidden):
    eng = _demo(tmp_path)
    try:
        w = _window(eng, username, monkeypatch)
        assert visible <= set(w.nav_buttons) and not hidden & set(w.nav_buttons)
        w.close()
    finally:
        eng.dispose()


def test_dashboard_numbers_and_navigation(tmp_path, monkeypatch):
    from PyQt6.QtWidgets import QApplication
    eng = _demo(tmp_path)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        assert w.current == "home"                                  # the app opens on the user's own panel
        w.go("dashboard")
        page = w.pages["dashboard"]
        sm, tl = page._sum, page.data["tiles"]
        assert page.kpis["open"].value.text() == str(tl["open"]["n"]) and tl["open"]["n"] == sm["open"]
        assert sm["total"] == sm["done"] + sm["ongoing"] + sm["overdue"] + sm["cancelled"] + sm["proposed"]
        assert page.load_bars.rows and page.gantt.rows                 # workload and the Gantt summary are drawn
        page.f_period.setCurrentIndex(page.f_period.findData("year"))  # a filter refreshes everything
        page.load_seg.set_current("machine")
        assert page.data["group_by"] == "machine"
        assert page.att_list.count() >= 1 and "Geciken" in page.att_seg.buttons["overdue"].text()
        page.att_seg.set_current("waiting")
        page.kpis["overdue"].mousePressEvent(None)                 # card → the overdue list
        QApplication.instance().processEvents()
        assert w.current == "tasks" and w.pages["tasks"].seg.current == "overdue"
        assert all(r["overdue"] for r in w.pages["tasks"].rows)
        w.close()
    finally:
        eng.dispose()


def test_new_task_refreshes_line_and_machine_after_inline_assignment(engine, monkeypatch):
    from PyQt6.QtWidgets import QDialog
    from operix.services import engineer_areas, picklists
    from operix.ui.base import Context
    from operix.ui.engineer_areas import EngineerAreaDialog
    from operix.ui.task_dialogs import TaskFormDialog

    with session_scope(engine) as s:
        admin = auth.create_user(s, "admin", "Admin", "ADMIN", "Admin12345")
        lead = auth.create_user(s, "lider", "Ekip Lideri", "STAFF", "Lider12345")
        s.flush()
        who, uid = auth.user_dict(admin), lead.id
        picklists.canonical(s, picklists.PLACE, "Hat A")
        picklists.canonical(s, picklists.MACHINE, "Pres A")
    ctx = Context(engine, who)
    form = TaskFormDialog(ctx, preset={"owner_id": uid})
    form.title.setText("Pres kontrolü")
    assert not form.place.box.isEnabled()

    def assign(dialog):
        with ctx.scope() as s:
            engineer_areas.change(s, who, dialog.uid, "Hat A", "Pres A")
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(EngineerAreaDialog, "exec", assign)
    form.manage_areas.click()
    assert form.place.value() == "Hat A" and form.machine.box.findData("Pres A") >= 0
    assert form.title.text() == "Pres kontrolü"


def test_team_lead_can_propose_from_tasks_page(engine, monkeypatch):
    from PyQt6.QtWidgets import QPushButton
    from operix.ui.base import Context
    from operix.ui.pages.tasks import TasksPage
    from operix.ui.task_dialogs import TaskFormDialog

    with session_scope(engine) as s:
        lead = auth.create_user(s, "lider", "Ekip Lideri", "STAFF", "Lider12345")
        s.flush()
        user = auth.user_dict(lead)

    submitted = []

    def submit(form):
        assert not form.owner.isEnabled() and form.owner.currentData() == user["id"]
        form.title.setText("Bakım kontrolü önerisi")
        form.save()
        submitted.append(form.task_id)
        return form.result()

    monkeypatch.setattr(TaskFormDialog, "exec", submit)
    page = TasksPage(Context(engine, user))
    next(button for button in page.findChildren(QPushButton) if button.text() == "İş öner").click()
    assert submitted and submitted[0]
    with session_scope(engine) as s:
        task = s.get(Task, submitted[0])
        assert task.status == tasks.PROPOSED and task.owner_id == user["id"]


def test_task_form_and_card_through_the_whole_flow(tmp_path, monkeypatch):
    """Manager opens a task in the form → staff starts, reports progress, completes (waiting for approval) →
    the manager returns it, then approves; every step is in the card's history; the staff sees no approve button."""
    from PyQt6.QtWidgets import QApplication
    from operix.ui import task_dialogs as td
    from operix.ui.base import Context
    app = QApplication.instance()
    monkeypatch.setattr(td, "FILES_DIR", tmp_path / "f", raising=False)
    monkeypatch.setattr(tasks, "FILES_DIR", tmp_path / "files")
    eng = _demo(tmp_path)
    try:
        mgr, ali = Context(eng, _user(eng, "bakim.mudur")), Context(eng, _user(eng, "ali.k"))
        form = td.TaskFormDialog(mgr)
        assert form.owner.findData(mgr.user["id"]) == -1             # managers assign work to engineers
        form.title.setText("Pres 2 kamera montajı")
        form.owner.setCurrentIndex(form.owner.findData(ali.user["id"]))
        from operix.services import engineer_areas
        with session_scope(eng) as s:
            lines = engineer_areas.task_areas(s, ali.user["id"])[ali.user["id"]]
        assert form.dept.text() == "WET"
        assert {form.place.box.itemData(i) for i in range(1, form.place.box.count())} == set(lines)
        line = next(name for name, machines in lines.items() if machines)
        form.place.set_value(line)
        assert [form.machine.box.itemData(i) for i in range(1, form.machine.box.count())] == lines[line]
        form.machine.set_value(lines[line][0])
        form.priority.setCurrentIndex(form.priority.findData("HIGH"))
        form.end.setDate(form.end.date().addDays(5))
        form.save()
        assert form.result() and form.task_id
        tid = form.task_id
        # answers of the action windows (no modal windows in the tests)
        answers = {}

        def fake_exec(self):
            a = answers.pop(self.windowTitle(), {})
            if "note" in a:
                self.note.setPlainText(a["note"])
            if "progress" in a:
                self.slider.setValue(a["progress"])
            return 1
        monkeypatch.setattr(td.AskDialog, "exec", fake_exec)

        def fake_complete(self):                                   # the closing window: the result is required
            self.result.setPlainText("Montaj bitti, test edildi")
            return 1
        monkeypatch.setattr(td.CompleteDialog, "exec", fake_complete)
        card = td.TaskDialog(ali, tid)
        names = lambda c: {c.act_row.itemAt(i).widget().text().strip() for i in range(c.act_row.count())
                           if c.act_row.itemAt(i).widget()}
        assert {"Başlat", "Tamamlandı"} <= names(card) and "Onayla" not in names(card) and "Düzenle" not in names(card)
        card.start()
        answers["Güncelle"] = {"progress": 60, "note": "Kablolar çekildi"}
        card.set_progress()
        card.note_edit.setText("Kamera geldi")
        card.add_note()
        src = tmp_path / "foto.jpg"
        src.write_bytes(b"\xff\xd8\xff" + b"0" * 50)
        from PyQt6.QtWidgets import QFileDialog
        monkeypatch.setattr(QFileDialog, "getOpenFileNames", lambda *a, **k: ([str(src)], ""))
        card.add_file()
        card.complete()
        assert card.t["status"] == tasks.WAITING and card.changed
        assert card.files.rowCount() == 1 and card.notes.count() == 2
        mcard = td.TaskDialog(mgr, tid)
        assert {"Onayla", "Geri gönder"} <= names(mcard)
        answers["Geri gönder"] = {"note": "Açı ayarı eksik"}
        mcard.send_back()
        assert mcard.t["status"] == tasks.IN_PROGRESS
        card.reload()
        card.complete()
        mcard.reload()
        mcard.approve()
        assert mcard.t["status"] == tasks.DONE and mcard.t["approved_by"] == "bakim.mudur"
        fields = {mcard.hist.item(r, 2).text() for r in range(mcard.hist.rowCount())}
        mcard.history_search.setText("ilerleme")
        mcard.history_search.apply_search()
        visible = [mcard.hist.item(r, 2).text() for r in range(mcard.hist.rowCount())
                   if not mcard.hist.isRowHidden(r)]
        assert visible == ["İlerleme"] and "İlerleme" in mcard.history_detail.text()
        mcard.history_search.clear()
        mcard.history_search.apply_search()
        assert {"İş oluşturuldu", "Durum", "İlerleme", "Not eklendi", "Dosya eklendi", "Geri gönderildi",
                "Onaylandı"} <= fields
        assert "Yeniden aç" in names(mcard)
        for c in (card, mcard):
            c.close()
        app.processEvents()
        with session_scope(eng) as s:
            assert s.get(Task, tid).status == tasks.DONE and tasks.integrity(s) == []
    finally:
        eng.dispose()


def test_tasks_page_views_filters_and_export(tmp_path, monkeypatch):
    from PyQt6.QtWidgets import QFileDialog
    from openpyxl import load_workbook
    eng = _demo(tmp_path)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        w.go("tasks", {"view": "all"})
        page = w.pages["tasks"]
        total = page.table.rowCount()
        assert total == len(page.rows) and "Tümü" in page.seg.buttons["all"].text()
        page.f_prio.setCurrentIndex(page.f_prio.findData("HIGH+"))
        assert 0 < page.table.rowCount() < total and all(r["priority"] in ("HIGH", "CRITICAL")
                                                          for r in page._visible_rows())
        page.clear_filters()
        page.search.setText("salmastra")
        page._fill()
        assert page.table.rowCount() == 1
        path = tmp_path / "isler.xlsx"
        monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(path), ""))
        monkeypatch.setattr(w.ctx, "save_file", lambda write, _m: write() or True)
        page.export()
        book = load_workbook(path, read_only=True)
        from operix.services.excel import HEAD_ROW
        assert len(list(book["İşler"].values)) == HEAD_ROW + 1 and "Özet" in book.sheetnames
        book.close()
        w.go("tasks", {"view": "mine"})
        assert page.seg.current == "mine" and page.rows == []        # the administrator owns no task
        w.close()
    finally:
        eng.dispose()


def test_calendar_reports_departments_and_lists(tmp_path, monkeypatch):
    from PyQt6.QtWidgets import QApplication, QFileDialog
    app = QApplication.instance()
    eng = _demo(tmp_path)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        w.go("calendar")
        cal = w.pages["calendar"]
        assert cal.gantt.rows and any(r["overdue"] for r in cal.gantt.rows)
        for key, n in (("w1", 7), ("w2", 14), ("q", 91), ("h", 182), ("y", 365), ("m1", 35)):
            cal.seg.set_current(key)                            # every width draws
            assert cal.days == n
            cal.gantt.grab()
        first = cal.start
        cal._move(1)                                            # the arrows: half of what is shown
        assert (cal.start - first).days == 17
        cal.gantt.panned.emit(-3)                               # a drag / Shift + wheel
        assert (cal.start - first).days == 14
        at = cal.start + timedelta(days=10)
        cal.gantt.zoomed.emit(0.8, at)                          # Ctrl + wheel: closer, the date under the mouse stays
        assert cal.days == 28 and (at - cal.start).days == round(10 / 35 * 28)
        assert cal.seg.current == ""                            # no preset is that width
        from PyQt6.QtCore import QDate
        cal.d_from.setDate(QDate(2026, 1, 5))                   # any range by its dates
        cal.d_to.setDate(QDate(2026, 6, 30))
        assert cal.start == date(2026, 1, 5) and cal.days == 177
        assert cal.d_to.date().toPyDate() == date(2026, 6, 30)
        cal._today()
        opened = []
        cal.gantt.opened.disconnect()                     # the real slot opens the (modal) task card
        cal.gantt.opened.connect(opened.append)
        cal.gantt.mouseDoubleClickEvent(type("E", (), {"position": lambda self: type("P", (), {
            "y": lambda _s: cal.gantt.HEAD_H + 5})()})())
        assert opened == [cal.gantt.rows[0]["id"]]
        cal.f_group.setCurrentIndex(cal.f_group.findData("department"))      # grouped: a header row above each unit
        g = cal.gantt
        heads = [it for it in g.items if it["kind"] == "group"]
        assert heads and heads[0]["y"] == g.HEAD_H and sum(it["n"] for it in heads) == len(g.rows)
        assert all(r["bar"]["tone"] for r in g.rows) and "<table" in g._tip(g.rows[0])
        g.grab()
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QKeyEvent
        g.keyPressEvent(QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Down, Qt.KeyboardModifier.NoModifier))
        g.keyPressEvent(QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier))
        assert opened[-1] == g.items[1]["row"]["id"]                      # the first task, under its unit's header
        w.go("reports")
        rep = w.pages["reports"]
        for key in ("department", "owner", "category", "variance"):
            rep.select(key)
            app.processEvents()
            assert rep.current == key and rep.table.rowCount() > 0 and rep.r_title.text(), key
        rep.select("flow")                                                  # the flow: stages, cumulative flow, weeks
        app.processEvents()
        assert not rep.flow_box.isHidden() and len(rep.stages.stages) == 7 and len(rep.weeks.labels) == 12
        assert [rep.table.item(i, 0).text() for i in range(3)] == ["Plan onayı", "Başlama", "Kapanış onayı"]
        rep.stages.grab(), rep.cfd.grab(), rep.weeks.grab()                 # they paint
        rep.select("department")
        assert rep.flow_box.isHidden()
        rep.f_period.setCurrentIndex(rep.f_period.findData("year"))           # a period: the scope is shown
        assert rep.rep["meta"]["period"] == "year" and "Bu yıl" in rep.scope_line.text()
        from operix.ui.pages.reports import PreviewDialog
        pv = PreviewDialog(w.ctx, rep.rep, w)                              # the printed document, page by page
        pv.show()
        app.processEvents()
        assert pv.view.pageCount() >= 1 and "A4 dikey" in pv.pages.text()
        pdf = tmp_path / "onizleme.pdf"
        monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(pdf), ""))
        monkeypatch.setattr(w.ctx, "save_file", lambda write, _m: write() or True)
        pv.save_pdf()
        assert pdf.read_bytes().startswith(b"%PDF")
        pv.close()
        path = tmp_path / "rapor.xlsx"
        monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(path), ""))
        monkeypatch.setattr(w.ctx, "save_file", lambda write, _m: write() or True)
        rep.export()
        assert path.exists()
        from operix.ui import task_dialogs                    # the calendar opens the card over itself
        seen = []
        monkeypatch.setattr(task_dialogs.TaskDialog, "exec", lambda self: seen.append(self.task_id) or 0)
        w.go("calendar")
        cal = w.pages["calendar"]
        cal._open(1)
        assert seen == [1] and w.stack.currentWidget() is cal
        w.go("departments")
        dep = w.pages["departments"]
        assert dep.table.rowCount() == 7
        w.go("picklists")
        pl = w.pages["picklists"]
        assert pl.table.rowCount() >= 10
        assert pl.table.selectedItems() and pl.tasks.rowCount() > 0      # a value chosen at once: its tasks shown
        pl.table.selectRow(0)
        pl.seg.set_current("similar")
        w.close()
    finally:
        eng.dispose()


def test_users_page_with_department_and_email(tmp_path, monkeypatch):
    from PyQt6.QtWidgets import QMessageBox
    from operix.ui.base import Context
    from operix.ui.dialogs import UserDialog
    from operix.ui.pages.users import UsersPage
    eng = _demo(tmp_path)
    try:
        ctx = Context(eng, _user(eng, "admin"))
        dlg = UserDialog(ctx)
        dlg.username.setText("yeni.kisi")
        dlg.full.setText("Yeni Kişi")
        dlg.pw.setText("Gecici1234")
        dlg.dept.setCurrentIndex(1)
        dlg.email.setText("yeni@ornek.com")
        dlg.save()
        assert dlg.result()
        page = UsersPage(ctx)
        page.show()
        page.refresh()
        users = {u["username"]: u for u in page.users.values()}
        assert users["yeni.kisi"]["email"] == "yeni@ornek.com" and users["yeni.kisi"]["department"]
        assert users["ali.k"]["open_tasks"] >= 1
        rows = {page.utable.item(r, 0).text().split()[0]: r for r in range(page.utable.rowCount())}
        page.utable.selectRow(rows["ali.k"])
        monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)
        assert page.b_areas.isEnabled() and not hasattr(page, "b_delete")
        page.refresh()
        assert "ali.k" in {u["username"] for u in page.users.values()}
        assert page.d_activity.count() >= 1
        for key in ("roles", "audit", "users"):
            page.seg.set_current(key)
        page.close()
    finally:
        eng.dispose()


def test_global_search_finds_tasks_people_and_departments(tmp_path, monkeypatch):
    eng = _demo(tmp_path)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        gs = w.search
        gs.RECENT_KEY = "test/search_recent"
        titles = [h[0] for h in gs.search("texturing")]
        assert any("Texturing" in t for t in titles)
        assert any(h[3] == "tasks" and "owner_id" in h[4] for h in gs.search("ali koç"))
        assert any(h[3] == "tasks" and "department_id" in h[4] for h in gs.search("diffusion"))
        assert any(h[0] == "Yeni iş" for h in gs.search("yeni iş"))
        gs._update("")
        assert gs.popup.isVisible()
        w.close()
        # staff: only his own tasks are searchable
        w = _window(eng, "ali.k", monkeypatch)
        mine = {h[4].get("task_id") for h in w.search.search("#") if h[3] == "tasks"} - {None}
        with session_scope(eng) as s:
            own = set(s.scalars(select(Task.id).where(Task.owner_id == w.ctx.user["id"])))
        assert mine <= own and not any(h[0] == "Yeni iş" for h in w.search.search("yeni iş"))
        w.close()
    finally:
        eng.dispose()


def test_task_notifications_reach_the_bell(tmp_path, monkeypatch):
    eng = _demo(tmp_path)
    try:
        from datetime import date
        mgr, ali = _user(eng, "bakim.mudur"), _user(eng, "ali.k")
        with session_scope(eng) as s:
            tasks.reminders(s)
            tasks.create_task(s, mgr, title="Yeni atama bildirimi", owner_id=ali["id"], plan_end=date.today(),
                              engineer_form=True)
        w = _window(eng, "ali.k", monkeypatch)
        assert "Size iş atandı" in {n.title for n in w.notices.items}
        with session_scope(eng) as s:
            note = next(n for n in tasks.notifications(s, w.ctx.user) if n["task_id"])
        opened = []
        monkeypatch.setattr(type(w), "go", lambda self, key, params=None: opened.append((key, params)))
        w._open_notice(note["id"], note["task_id"])
        assert opened == [("tasks", {"task_id": note["task_id"]})]
        with session_scope(eng) as s:
            assert note["id"] not in {n["id"] for n in tasks.notifications(s, w.ctx.user, unread_only=True)}
        w.close()
    finally:
        eng.dispose()


def test_kpi_and_empty_table_render():
    from PyQt6.QtWidgets import QApplication
    from operix.ui.base import make_table
    from operix.ui.widgets import KpiCard
    k = KpiCard("Deneme", "check")
    k.set("1.250", "alt")
    assert k.value.text() == "1.250"
    k.set("%40,9")
    assert k.value.text() == "%40,9"
    t = make_table(["A", "B"])
    t.resize(300, 200)
    t.show()
    QApplication.instance().processEvents()
    assert t.grab().width() == 300
    t.close()


def test_no_qt_font_warnings_and_no_stray_windows(tmp_path, monkeypatch):
    from PyQt6.QtCore import QEvent, QObject, qInstallMessageHandler
    from PyQt6.QtWidgets import QApplication
    from operix.ui.main_window import NAV
    app = QApplication.instance()
    eng = _demo(tmp_path)
    msgs, stray = [], []

    class Spy(QObject):
        def eventFilter(self, o, e):
            if (e.type() == QEvent.Type.Show and o.isWidgetType() and o.isWindow()
                    and o.windowType().name in ("Widget", "Window") and type(o).__name__ != "MainWindow"):
                stray.append(type(o).__name__)
            return False
    spy = Spy()
    old = qInstallMessageHandler(lambda mode, ctx, text: msgs.append(text))
    app.installEventFilter(spy)
    try:
        w = _window(eng, monkeypatch=monkeypatch)
        for key, *_ in NAV:
            w.go(key)
            app.processEvents()
            w.grab()
        w.ctx.fail("deneme hatası", action=("Aç", lambda: None))
        app.processEvents()
        w.notif_panel.popup_at(w.bell)
        w.notif_panel.grab()
        w.notif_panel.close()
        w.close()
    finally:
        app.removeEventFilter(spy)
        qInstallMessageHandler(old)
        eng.dispose()
    assert not [m for m in msgs if "Point size" in m or "Pixel size" in m]
    assert [x for x in stray if x not in ("ToastCard", "NotificationPanel")] == []


def test_app_icon(tmp_path):
    from operix.ui.app_icon import app_icon, write_ico
    ic = app_icon()
    assert not ic.isNull() and len(ic.availableSizes()) >= 5
    assert ic.pixmap(32, 32).toImage().pixelColor(16, 16).alpha() != 0
    assert write_ico(tmp_path / "operix.ico") and (tmp_path / "operix.ico").stat().st_size > 1000


def test_selftest_passes(tmp_path):
    from operix.selftest import run
    rep = tmp_path / "st.txt"
    assert run(str(rep)) == 0
    text = rep.read_text(encoding="utf-8")
    assert "SONUÇ: BAŞARILI" in text and "İş akışı" in text


def test_selftest_result_does_not_depend_on_the_output(tmp_path, monkeypatch):
    """The exit code is what counts: output that cannot show Turkish letters, or is closed, must not turn a good
    result into an error, and a failed check must still be one."""
    import io
    import sys
    from operix import selftest
    rep = tmp_path / "st.txt"
    strict = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    closed = io.StringIO()
    closed.close()
    for stream in (strict, closed, None):
        monkeypatch.setattr(sys, "stdout", stream)
        assert selftest.run(str(rep)) == 0
    from operix.services import excel
    monkeypatch.setattr(excel, "export_tasks", lambda *a, **k: 1 / 0)
    monkeypatch.setattr(sys, "stdout", strict)
    assert selftest.run(str(rep)) == 1 and "SONUÇ: BAŞARISIZ" in rep.read_text(encoding="utf-8")


def test_dates_in_forms_round_trip():
    from operix.ui.task_dialogs import _pydate, _qdate
    d = date.today() + timedelta(days=17)
    assert _pydate(_qdate(d)) == d


def test_home_panel_shows_a_new_task_and_opens_it(tmp_path, monkeypatch):
    """Panelim: a task the manager gives Ali appears on Ali's panel as new with its notification; a click on the
    notification marks it read and opens the task; the manager's panel shows whether Ali has seen it."""
    from datetime import date, timedelta
    from PyQt6.QtWidgets import QApplication
    from operix.services import tasks
    from operix.ui import task_dialogs
    eng = _demo(tmp_path)
    try:
        mgr, ali = _user(eng, "bakim.mudur"), _user(eng, "ali.k")
        with session_scope(eng) as s:
            tid = tasks.create_task(s, mgr, title="Yeni pano kontrolü", owner_id=ali["id"],
                                    plan_end=date.today() + timedelta(days=5))
        opened = []
        monkeypatch.setattr(task_dialogs.TaskDialog, "exec", lambda self: opened.append(self.task_id) or 0)
        w = _window(eng, "ali.k", monkeypatch)
        app = QApplication.instance()
        page = w.pages["home"]
        assert w.current == "home"
        mine = {r["id"]: r for r in page.data["mine"]}
        assert mine[tid]["new"] and page.kpis["new"].value.text() == str(page.data["counts"]["new"])
        note = next(n for n in page.data["notices"] if n["task_id"] == tid)
        i = page.data["notices"].index(note)                      # the newest: first in the card
        assert i == 0
        page.note_list.itemAt(i).widget().mousePressEvent(None)
        app.processEvents()
        assert opened == [tid]
        with session_scope(eng) as s:
            p = tasks.my_panel(s, ali)
        assert [r["new"] for r in p["mine"] if r["id"] == tid] == [False]
        assert all(n["task_id"] != tid for n in p["notices"])
        w.close()
        m = _window(eng, "bakim.mudur", monkeypatch)
        hp = m.pages["home"]
        assert {r["id"]: r["seen"] for r in hp.data["assigned"]}[tid] is True
        assert hp.assigned_card is not None and hp.approve_card is not None
        with session_scope(eng) as s:                              # a request: grouped, the reason shown in full
            reason = "Yedek parça gelmedi; tedarikçi yeni tarihi yarın bildirecek, montaj ondan sonra yapılacak."
            tasks.request_change(s, ali, tid, "DUE", (date.today() + timedelta(days=9)).isoformat(), reason)
        hp.refresh()
        texts = [hp.approve_list.itemAt(i).widget() for i in range(hp.approve_list.count())]
        from PyQt6.QtWidgets import QLabel
        labels = [lb.text() for w_ in texts if w_ for lb in ([w_] if isinstance(w_, QLabel) else w_.findChildren(QLabel))]
        assert any(label.startswith("Talepler (") for label in labels) and reason in labels                # not cut at 60 characters any more
        hp.todo_card.resize(1300, 400)
        hp._place_todo()
        assert hp._todo_cols == (2 if len(hp.todo_items) > 2 else 1)
        mc = task_dialogs.TaskDialog(m.ctx, tid)                    # the task card: the open request in full below
        assert not mc.req_detail.isHidden() and reason in mc.req_detail.text() and "Ali" in mc.req_detail.text()
        mc.close()
        hold = "Üretim yeni ürüne geçiyor; ayar, deneme üretiminden sonra yapılacak, hat boşalınca devam edilecek."
        with session_scope(eng) as s:                              # a hold: its reason in full beside the table
            tasks.hold_task(s, ali, tid, hold, "Üretim")
        mc = task_dialogs.TaskDialog(m.ctx, tid)
        assert not mc.hold_detail.isHidden() and hold in mc.hold_detail.text()
        assert mc.no_delays.isVisibleTo(mc.no_delays.parentWidget()) and mc.delays.isHidden()   # no delay: one line
        assert mc.findChild(QLabel, "") is not None and mc.info.count() > 15    # the facts in the side panel
        rp = mc.risk_pane                                           # no decision yet: one line, not an empty table
        assert rp.decs.isHidden() and not rp.empty[id(rp.decs)].isHidden()
        from PyQt6.QtWidgets import QMessageBox, QPushButton
        help_text = {}
        monkeypatch.setattr(QMessageBox, "information", lambda _parent, title, text: help_text.update({title: text}))
        for info in rp.findChildren(QPushButton):
            if info.accessibleName().startswith("Bu bölüm nasıl kullanılır?"):
                info.click()
        assert set(help_text) == {"Riskler", "Aksiyonlar", "Kararlar", "Bağımlılıklar"}
        assert "Doğrula" in help_text["Aksiyonlar"] and "Kararı kaydet" in help_text["Kararlar"]
        mc.close()
        m.close()
    finally:
        eng.dispose()


def test_every_task_dialog_can_save():
    """Every dialog with an OK button has its save() (the request dialog had none: 'Talep' crashed on opening)."""
    import inspect
    from operix.ui import task_dialogs as td
    found = [c for _n, c in inspect.getmembers(td, inspect.isclass)
             if issubclass(c, (td._Dialog, td.AskDialog)) and c not in (td._Dialog,) and c.__module__ == td.__name__]
    assert td.RequestDialog in found and len(found) >= 8
    assert all(callable(getattr(c, "save", None)) for c in found), [c.__name__ for c in found
                                                                      if not hasattr(c, "save")]


def test_same_as_windows_theme_and_the_icon_follow_windows(monkeypatch):
    """'Windows ile aynı' (the default): light / dark and the accent come from Windows and follow it while the program
    runs; the app icon is drawn in that accent; the moon / sun button goes to the explicit opposite."""
    from PyQt6.QtWidgets import QApplication
    from operix.ui import app_icon, theme
    app = QApplication.instance() or QApplication([])
    purple = ("#E6D6FF", "#C9A8FF", "#A374F0", "#8A4FD8", "#6F35B8", "#4E1F8A", "#2E0F5C")
    look = {"v": (False, purple)}
    monkeypatch.setattr(theme, "windows_look", lambda: look["v"])
    assert theme.DEFAULT_THEME == theme.SYSTEM and theme.DESKTOP_THEMES[0][0] == theme.SYSTEM
    try:
        theme.apply_theme(app, theme.SYSTEM)
        c = theme.T.c
        assert theme.T.name == theme.SYSTEM and not theme.T.is_dark and c["fixed_accent"]
        assert theme.contrast(c["primary"], c["surface"]) >= 4.5 and c["primary"].upper() == purple[4]
        assert app_icon.colors() == (purple[3], purple[5], purple[0])
        timer = theme.follow_windows(app, seconds=60)
        look["v"] = (True, purple)                        # Windows switched to dark
        app.applicationStateChanged.emit(app.applicationState())
        assert theme.T.is_dark and theme.T.name == theme.SYSTEM
        assert theme.contrast(theme.T.c["primary"], theme.T.c["surface"]) >= 4.5
        timer.stop()
        theme.apply_theme(app, "light", "mavi")
        assert app_icon.colors() == app_icon.DEFAULT_TONE                 # Windows' default blue
    finally:
        theme.apply_theme(app, "light")


def test_flow_stage_handles_native_qt_tooltip(monkeypatch):
    from PyQt6.QtCore import QEvent, QPoint, QRectF
    from PyQt6.QtGui import QHelpEvent
    from PyQt6.QtWidgets import QToolTip
    from operix.ui.charts import StagePipeline

    events = []
    monkeypatch.setattr(QToolTip, "showText", lambda point, text, _host: events.append((point, text)))
    monkeypatch.setattr(QToolTip, "hideText", lambda: events.append(None))
    stage = StagePipeline()
    stage.rects = [(QRectF(0, 0, 100, 100), {"key": "Plan", "hint": "Plan onayı", "done": 0})]
    screen_point = QPoint(210, 130)
    assert stage.event(QHelpEvent(QEvent.Type.ToolTip, QPoint(10, 20), screen_point))
    assert events[0][0] == screen_point and "Plan onayı" in events[0][1]
    assert stage.event(QHelpEvent(QEvent.Type.ToolTip, QPoint(200, 200), screen_point))
    assert events[-1] is None
