"""Excel import of a task plan (services/task_import.py, ui/task_import_dialog.py) and the unit / line field.
The test workbook copies the STRUCTURE of a real plan (headers, formula columns, codes as owners); every task, person
and place in it is invented."""
from datetime import date, datetime, timedelta

import pytest
from openpyxl import Workbook, load_workbook
from sqlalchemy import select

from operix import seal
from operix.db import get_setting, session_scope
from operix.models import Notification, Task, TaskComment, TaskLog
from operix.services import auth, departments, picklists, task_import, tasks

TODAY = date.today()
D = lambda n: datetime.combine(TODAY + timedelta(days=n), datetime.min.time())     # noqa: E731
HEAD = ["#", "Projenin Tanımı", "Başlangıç Zamanı", "Planlanan Bitiş Zamanı", "Gerçekleşen Tamamlanma",
        "Kritiklik Seviyesi", "Planlanan Tamamlanma Süresi / \nGerçekleşen Tamamlanma Süresi", "Notlar",
        "Güncel Durumu", "Sorumlu"]


def _plan(path, rows):
    """A plan like the original: a title row, the header in row 2, a duration formula, codes as owners."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Plan"
    ws.append(["İş Takip Planı"])
    ws.append(HEAD)
    for i, r in enumerate(rows, start=1):
        n = i + 2
        ws.append([i, r[0], r[1], r[2], r[3], r[4], f'=IF($C{n}="","",IF($E{n}<>"",$E{n}-$C{n},""))', r[5], r[6], r[7]])
    other = wb.create_sheet("Grafik")
    other.append(["Toplam İş Sayısı", "Tamamlanan İş Sayısı"])
    wb.save(path)
    return path


ROWS = [  # title, start, plan end, actual end, criticality, notes, status, owner
    ("Pano kablolarının yenilenmesi", D(-20), D(-15), D(-15), "Normal", "", "Tamamlandı", "Q"),
    ("Konveyör bandı değişimi", D(-30), D(-10), None, "Öncelikli", "", "Tamamlandı", "Q"),     # done w/o date
    ("Kompresör bakımı", D(-5), D(10), None, "Normal", "Parça bekleniyor.", "Devam Ediyor", "W"),
    ("Yedek parça listesi", None, None, None, "Normal", "", "Devam Ediyor", "W"),                # no dates
    ("Hat 2 aydınlatma", D(-10), D(-12), D(-2), "Normal", "", "Tamamlandı", "E"),              # start > end
    ("Pano kablolarının yenilenmesi", D(-20), D(-15), D(-14), "Normal", "", "Tamamlandı", "E"),   # repeated
    ("Forklift bakımı", D(-3), D(5), None, "Normal", "", "İptal", "Q"),
    ("Robot servis ziyareti", D(-8), D(-1), None, "Kritik", "", "Devam Ediyor", "R"),           # overdue
    ("Makine yedeği alınması", D(3), None, None, "", "", "", ""),                                # planned
]


@pytest.fixture
def org(engine, tmp_path, monkeypatch):
    monkeypatch.setattr(tasks, "FILES_DIR", tmp_path / "files")
    with session_scope(engine) as s:
        admin = auth.create_user(s, "admin", "Yönetici", "ADMIN", "abc12345")
        s.flush()
        d = departments.create(s, "Bakım")
        mgr = auth.create_user(s, "mudur", "Ayşe Müdür", "DEPT_MANAGER", "abc12345", department_id=d)
        q = auth.create_user(s, "ali.k", "Ali Koç", "STAFF", "abc12345", department_id=d)
        w = auth.create_user(s, "veli.y", "W", "STAFF", "abc12345", department_id=d)      # registered under the code
        staff = auth.create_user(s, "emre", "Emre", "STAFF", "abc12345", department_id=d)
        s.flush()
        departments.update(s, d, "Bakım", mgr.id)
        u = {k: auth.user_dict(v) for k, v in dict(admin=admin, mgr=mgr, q=q, w=w, staff=staff).items()}
    return engine, u, d, _plan(tmp_path / "İş_Takip_Planı.xlsx", ROWS)


def test_headers_of_the_old_plan_and_of_the_own_export_are_recognised():
    f = task_import.field_of
    assert [f(h) for h in HEAD] == [None, "title", "plan_start", "plan_end", "actual_end", "priority", None, "notes",
                                    "status", "owner"]
    from operix.services.excel import TASK_HEADERS
    got = {f(h): h for h in TASK_HEADERS if f(h)}
    assert got == {"title": "İş tanımı", "category": "Kategori", "place": "Hat / bölge", "owner": "Sorumlu",
                   "priority": "Öncelik", "status": "Durum", "plan_start": "Plan başlangıç", "plan_end": "Termin",
                   "first_due": "İlk termin", "machine": "Makine / ekipman", "actual_end": "Gerçek bitiş",
                   "notes": "Açıklama", "result": "Sonuç"}
    assert f("Birim") is None and f("Gecikme (gün)") is None


def test_preview_decides_every_row_and_writes_nothing(org):
    eng, u, d, path = org
    with session_scope(eng) as s:
        pv = task_import.read(s, u["mgr"], path)
        assert s.scalar(select(Task.id)) is None                                # nothing written
    assert pv.sheet == "Plan" and len(pv.rows) == 9
    by = {r.line - 2: r for r in pv.rows}
    assert by[1].target == tasks.DONE and by[1].include
    assert by[2].target == tasks.IN_PROGRESS and "bitiş tarihi yok" in by[2].notes_out[0][1]
    assert by[3].target == tasks.IN_PROGRESS and by[3].notes == "Parça bekleniyor."
    assert by[4].plan_end == TODAY + timedelta(days=task_import.PLAN_DAYS) and by[4].level == "warn"
    assert by[5].plan_start is None and by[5].target == tasks.DONE                # start after the end: dropped
    assert not by[6].include and "tekrar" in by[6].notes_out[0][1]                # repeated description
    assert by[7].target == tasks.CANCELLED
    assert by[8].priority == "CRITICAL" and any("gecikmiş" in x for _, x in by[8].notes_out)
    assert by[9].target == tasks.PLANNED and any("Sorumlu yok" in x for _, x in by[9].notes_out)
    assert pv.owners == {"E": None, "Q": None, "R": None, "W": u["w"]["id"]}       # code = a user's name
    assert pv.counts()["import"] == 8


def test_import_creates_tasks_through_the_rules_and_never_twice(org):
    eng, u, d, path = org
    with session_scope(eng) as s:
        pv = task_import.read(s, u["mgr"], path)
        res = task_import.apply(s, u["mgr"], pv, {"Q": u["q"]["id"], "W": u["w"]["id"]}, d, "Fabrika 1 · Hat 2")
    assert res["imported"] == 8 and res["errors"] == []
    assert res["by_target"] == {tasks.PLANNED: 1, tasks.IN_PROGRESS: 4, tasks.DONE: 2, tasks.CANCELLED: 1}
    with session_scope(eng) as s:
        rows = {t.title: t for t in s.scalars(select(Task))}
        done = rows["Pano kablolarının yenilenmesi"]
        assert done.status == tasks.DONE and done.actual_end == TODAY - timedelta(days=15) and done.approved_by == "mudur"
        assert done.owner_id == u["q"]["id"] and done.department_id == d and done.place == "Fabrika 1 · Hat 2"
        assert rows["Konveyör bandı değişimi"].status == tasks.IN_PROGRESS and rows["Konveyör bandı değişimi"].actual_end is None
        assert rows["Forklift bakımı"].status == tasks.CANCELLED
        assert rows["Robot servis ziyareti"].owner_id is None                    # code R not mapped
        notes = [c.text for c in s.scalars(select(TaskComment))]
        assert notes == ["Excel notu: Parça bekleniyor."]
        imported = [x.new for x in s.scalars(select(TaskLog).where(TaskLog.field == "imported"))]
        assert len(imported) == 8 and imported[0].startswith("İş_Takip_Planı.xlsx · ")
        kinds = [n.kind for n in s.scalars(select(Notification))]
        assert kinds == ["ASSIGNED"] * 3                                          # only the open, mapped tasks
        assert tasks.integrity(s) == [] and all(seal.verify(s, c)["ok"] for c in seal.CHAINS.values())
        assert '"W"' in get_setting(s, task_import.OWNER_MAP)                     # remembered for the next import
        again = task_import.read(s, u["mgr"], path)
        assert again.counts()["import"] == 0 and all("daha önce aktarıldı" in r.notes_out[0][1] or
                                                     "tekrar" in r.notes_out[0][1] for r in again.rows)
        assert again.owners["Q"] == u["q"]["id"]                                  # suggested from the last import


def test_ambiguous_owner_requires_selection_and_remembers_it(org, tmp_path):
    eng, users, dept, _ = org
    source = _plan(tmp_path / "isimler.xlsx", [
        ("Kontrol", D(-2), D(2), None, "Normal", "", "", "Ali Koç"),
        ("Bakım", D(-2), D(2), None, "Normal", "", "", "ali.k"),
    ])
    with session_scope(eng) as s:
        other = auth.create_user(s, "ali.ikinci", "Ali Koç", "STAFF", "abc12345", department_id=dept)
        s.flush()
        preview = task_import.read(s, users["mgr"], source)
        assert preview.owners == {"Ali Koç": None, "ali.k": users["q"]["id"]}
        labels = {u["id"]: u["name"] for u in tasks.assignable_users(s, users["mgr"])}
        assert labels[other.id] == "Ali Koç (ali.ikinci)" and labels[users["q"]["id"]] == "Ali Koç (ali.k)"
        task_import.apply(s, users["mgr"], preview, {**preview.owners, "Ali Koç": other.id}, dept)
        assert task_import.read(s, users["mgr"], source).owners["Ali Koç"] == other.id


def test_user_choices_on_the_preview_are_applied(org):
    eng, u, d, path = org
    with session_scope(eng) as s:
        pv = task_import.read(s, u["admin"], path)
        for r in pv.rows:
            r.include = r.title == "Yedek parça listesi"
            r.plan_end = TODAY + timedelta(days=3)
        res = task_import.apply(s, u["admin"], pv, {}, d)
        assert res["imported"] == 1
        t = s.scalar(select(Task))
        assert t.plan_end == TODAY + timedelta(days=3) and t.owner_id is None


def test_only_task_creators_import_and_bad_files_are_explained(org, tmp_path):
    eng, u, d, path = org
    with session_scope(eng) as s:
        with pytest.raises(task_import.ImportError_, match="yetkiniz yok"):
            task_import.read(s, u["staff"], path)
        junk = tmp_path / "bozuk.xlsx"
        junk.write_bytes(b"not excel")
        with pytest.raises(task_import.ImportError_, match="açılamadı"):
            task_import.read(s, u["mgr"], junk)
        empty = tmp_path / "bos.xlsx"
        wb = Workbook()
        wb.active.append(["Ad", "Soyad"])
        wb.save(empty)
        with pytest.raises(task_import.ImportError_, match="İş tanımı"):
            task_import.read(s, u["mgr"], empty)


def test_every_workflow_status_survives_excel_export_and_import(org, tmp_path):
    from operix.services import excel
    eng, users, dept, _ = org
    path = tmp_path / "durum.xlsx"
    states = list(tasks.STATUS_LABELS)
    source = [(state + " görev", D(-5), D(-2), D(-3) if state in (tasks.WAITING, tasks.DONE) else None,
               "Normal", "", tasks.STATUS_LABELS[state], "W") for state in states]
    with session_scope(eng) as session:
        preview = task_import.read(session, users["mgr"], _plan(path, source))
        task_import.apply(session, users["mgr"], preview, preview.owners, dept)
        rows = tasks.list_tasks(session, users["mgr"], view="all")
        assert {r["status"] for r in rows} == set(states)
        out = tmp_path / "export.xlsx"
        excel.export_tasks(rows, str(out))
        session.rollback()  # the destination has the same users and no tasks
    with session_scope(eng) as session:
        back = task_import.read(session, users["mgr"], out)
        assert all(r.include for r in back.rows)
        task_import.apply(session, users["mgr"], back, back.owners, dept)
        assert {t.title: t.status for t in session.scalars(select(Task))} == {r["title"]: r["status"] for r in rows}
        assert {r.title: r.target for r in back.rows} == {r["title"]: r["status"] for r in rows}
        waiting = session.scalar(select(Task).where(Task.status == tasks.WAITING))
        assert waiting.actual_end == TODAY - timedelta(days=3) and not waiting.approved_by


def test_template_and_own_export_read_back(org, tmp_path):
    eng, u, d, _path = org
    tpl = tmp_path / "sablon.xlsx"
    task_import.template(tpl)
    wb = load_workbook(tpl)
    ws = wb.active
    ws.append([1, "Pompa contası değişimi", "Fabrika 2 · Hat 1", "Pompa P-2", "Arıza / onarım", "Ali Koç", "Kritik",
               D(-2), D(4), None, "Devam ediyor", "İlk not"])
    wb.save(tpl)
    with session_scope(eng) as s:
        pv = task_import.read(s, u["mgr"], tpl)
        r = pv.rows[0]
        assert (r.place, r.category, r.priority, r.target) == ("Fabrika 2 · Hat 1", "Arıza / onarım", "CRITICAL",
                                                               tasks.IN_PROGRESS)
        assert pv.owners == {"Ali Koç": u["q"]["id"]}                             # full name matches
        task_import.apply(s, u["mgr"], pv, pv.owners, d)
        from operix.services import excel
        out = tmp_path / "disa.xlsx"
        excel.export_tasks(tasks.list_tasks(s, u["mgr"], view="all"), str(out))
        back = task_import.read(s, u["mgr"], out)
        assert back.rows[0].place == "Fabrika 2 · Hat 1" and not back.rows[0].include   # already in OPERIX


def test_place_is_a_list_with_filters_reports_and_merge(org):
    eng, u, d, _path = org
    with session_scope(eng) as s:
        a = tasks.create_task(s, u["mgr"], title="Hat bakımı", place="fabrika 1 · hat 2", plan_end=TODAY)
        tasks.create_task(s, u["mgr"], title="Pano kontrolü", place="Fabrika 1 · Hat 3", plan_end=TODAY)
        assert s.get(Task, a).place == "fabrika 1 · hat 2"                       # the first spelling is the list's
        tasks.create_task(s, u["mgr"], title="Kablo kontrolü", place="FABRIKA 1 · HAT 2", plan_end=TODAY)
        assert picklists.values(s, picklists.PLACE) == ["fabrika 1 · hat 2", "Fabrika 1 · Hat 3"]
        assert len(tasks.list_tasks(s, u["mgr"], view="all", place="fabrika 1 · hat 2")) == 2
        groups = {g["name"]: g["total"] for g in tasks.group_counts(s, u["mgr"], "place")}
        assert groups == {"fabrika 1 · hat 2": 2, "Fabrika 1 · Hat 3": 1}
        picklists.rename(s, picklists.PLACE, "fabrika 1 · hat 2", "Fabrika 1 · Hat 2", "mudur")
        assert s.get(Task, a).place == "Fabrika 1 · Hat 2"
        changed = tasks.update_task(s, u["mgr"], a, place="Fabrika 1 · Hat 3")
        assert changed == ["Hat / bölge"]


def test_import_window(org, monkeypatch):
    from PyQt6.QtCore import QDate, Qt
    from operix.ui.base import Context
    from operix.ui.task_import_dialog import TaskImportDialog
    eng, u, d, path = org
    dlg = TaskImportDialog(Context(eng, u["mgr"]), path=str(path))
    dlg.resize(800, 600)
    dlg.show()
    from PyQt6.QtWidgets import QApplication
    QApplication.processEvents()
    assert not dlg.mapping_panel.isVisible() and dlg.table.height() >= 180
    dlg.mapping_toggle.click()
    assert dlg.mapping_panel.isVisible()
    assert dlg.body.isVisibleTo(dlg) and dlg.table.rowCount() == 9 and "Aktar (8 iş)" == dlg.ok_btn.text()
    assert set(dlg.owner_boxes) == {"", "E", "Q", "R", "W"} and dlg.owner_boxes["W"].currentData() == u["w"]["id"]
    dlg.owner_boxes["Q"].setCurrentIndex(dlg.owner_boxes["Q"].findData(u["q"]["id"]))
    for code in ("E", "R"):
        dlg.owner_boxes[code].setCurrentIndex(dlg.owner_boxes[code].findData(u["staff"]["id"]))
    assert "Ali Koç" in dlg.table.item(0, 4).text()
    dlg.table.item(8, 0).setCheckState(Qt.CheckState.Unchecked)                  # untick the last row
    assert dlg.ok_btn.text() == "Aktar (7 iş)"
    dlg.dates[0].setDate(QDate(TODAY.year, TODAY.month, TODAY.day).addDays(-100))
    assert not dlg.ok_btn.isEnabled()
    dlg.dates[0].setDate(QDate(TODAY.year, TODAY.month, TODAY.day))
    assert dlg.ok_btn.isEnabled()
    dlg.only_warn.setChecked(True)
    assert dlg.table.isRowHidden(0) and not dlg.table.isRowHidden(1)
    dlg.dates[3].setDate(QDate(TODAY.year, TODAY.month, TODAY.day).addDays(9))  # the suggested end of row 4
    dlg.run_import()
    assert dlg.result_["imported"] == 7
    with session_scope(eng) as s:
        t = s.scalar(select(Task).where(Task.title == "Yedek parça listesi"))
        assert t.plan_end == TODAY + timedelta(days=9)
        assert s.scalar(select(Task).where(Task.title == "Makine yedeği alınması")) is None
