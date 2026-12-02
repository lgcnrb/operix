"""Task rules (services/tasks.py): the status flow, who may do what, computed facts (overdue, durations, rates) and the
fixes of the old spreadsheet, history and seals, notifications, attachments, lists, departments, email, sample data."""
from datetime import date, timedelta

import pytest
from sqlalchemy import select

from operix import authz, seal
from operix.db import session_scope
from operix.models import Notification, Task, TaskLog
from operix.services import auth, departments, mailer, picklists, tasks

TODAY = date.today()
PW = "abc12345"


@pytest.fixture
def org(engine, tmp_path, monkeypatch):
    """Two departments, a manager for each, staff, management, an administrator."""
    monkeypatch.setattr(tasks, "FILES_DIR", tmp_path / "files")
    with session_scope(engine) as s:
        admin = auth.create_user(s, "admin", "Yönetici", "ADMIN", PW)
        s.flush()
        bakim, uretim = departments.create(s, "Bakım"), departments.create(s, "Üretim")
        users = {"admin": admin}
        for name, role, dept in (("mudur", "DEPT_MANAGER", bakim), ("umudur", "DEPT_MANAGER", uretim),
                                 ("ali", "STAFF", bakim), ("ayse", "STAFF", bakim), ("emre", "STAFF", uretim),
                                 ("top", "MANAGEMENT", None)):
            users[name] = auth.create_user(s, name, name.title(), role, PW, department_id=dept)
        s.flush()
        departments.update(s, bakim, "Bakım", users["mudur"].id)
        departments.update(s, uretim, "Üretim", users["umudur"].id)
        u = {k: auth.user_dict(v) for k, v in users.items()}
    return engine, u, {"bakim": bakim, "uretim": uretim}


def _new(s, who, owner=None, start=-3, end=2, **kw):
    return tasks.create_task(s, who, title=kw.pop("title", "Kompresör bakımı"), owner_id=owner["id"] if owner else None,
                             plan_start=TODAY + timedelta(days=start) if start is not None else None,
                             plan_end=TODAY + timedelta(days=end), **kw)


# ---------------------------------------------------------------- the old spreadsheet's problems
def test_done_needs_the_actual_end_date(org):
    """Excel showed a task as completed without a completion date: here that is impossible."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        tasks.complete_task(s, u["ali"], tid)
        t = s.get(Task, tid)
        assert t.status == tasks.WAITING and t.actual_end == TODAY and t.actual_start
    with session_scope(eng) as s:
        assert tasks.integrity(s) == []


def test_planned_and_actual_durations_are_separate(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-5)          # planned 6 days (inclusive)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=9))
        tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=2))  # actual 8 days, 3 days late
        d = tasks.get_task(s, u["ali"], tid)
    assert d["plan_days"] == 6 and d["actual_days"] == 8 and d["variance_days"] == 2 and d["late_days"] == 3
    assert not d["overdue"] and d["status_label"] == "Onay bekliyor"


def test_overdue_is_computed_never_stored(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        late = _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        soon = _new(s, u["mudur"], u["ali"], start=-1, end=1, title="Yaklaşan iş")
        later = _new(s, u["mudur"], u["ali"], start=0, end=20, title="Uzak iş")
        rows = {r["id"]: r for r in tasks.list_tasks(s, u["ali"], view="all")}
    assert rows[late]["overdue"] and rows[late]["late_days"] == 2 and rows[late]["status_label"] == "Gecikti"
    assert rows[soon]["due_soon"] and not rows[soon]["overdue"] and rows[soon]["days_left"] == 1
    assert not rows[later]["due_soon"] and not rows[later]["overdue"]
    with session_scope(eng) as s:
        assert s.get(Task, late).status == tasks.PLANNED                 # nothing "overdue" in the database
        assert [r["id"] for r in tasks.list_tasks(s, u["ali"], view="overdue")] == [late]
        assert [r["id"] for r in tasks.list_tasks(s, u["ali"], view="due_soon")] == [soon]
    on_the_day = tasks.facts(Task(status="IN_PROGRESS", plan_end=TODAY), TODAY)
    assert not on_the_day["overdue"] and on_the_day["due_soon"] and on_the_day["days_left"] == 0


def test_rates_never_divide_by_zero(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        sm = tasks.summary(s, u["admin"])
        assert sm["total"] == 0 and sm["completion_rate"] is None and sm["on_time_rate"] is None
        tid = _new(s, u["mudur"], u["ali"])
        tasks.cancel_task(s, u["mudur"], tid, "Gerek kalmadı")
        sm = tasks.summary(s, u["admin"])
    assert sm["total"] == 1 and sm["cancelled"] == 1 and sm["completion_rate"] is None     # 0 / (1 − 1)
    assert tasks.rate(1, 4) == 25.0 and tasks.rate(0, 0) is None


def test_summary_buckets_add_up(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        a = _new(s, u["mudur"], u["ali"], start=-5, end=-1)                      # overdue
        b = _new(s, u["mudur"], u["ali"], title="Devam eden iş")                  # ongoing
        c = _new(s, u["mudur"], u["ali"], title="Bitecek iş")
        d = _new(s, u["mudur"], u["ali"], title="İptal edilecek iş", priority="CRITICAL")
        tasks.complete_task(s, u["mudur"], c)                                   # manager closes it: DONE
        tasks.cancel_task(s, u["mudur"], d, "Bütçe yok")
        sm = tasks.summary(s, u["admin"])
    assert (sm["done"], sm["ongoing"], sm["overdue"], sm["cancelled"]) == (1, 1, 1, 1)
    assert sm["total"] == sm["done"] + sm["ongoing"] + sm["overdue"] + sm["cancelled"] == 4
    assert sm["completion_rate"] == pytest.approx(33.3) and sm["on_time_rate"] == 100.0 and sm["priority"] == 0
    del a, b


# ---------------------------------------------------------------- status flow
def test_full_flow_with_approval_return_and_reopen(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        tasks.start_task(s, u["ali"], tid)
        tasks.set_progress(s, u["ali"], tid, 40, "yarısı yakında")
        assert tasks.complete_task(s, u["ali"], tid) == tasks.WAITING
        with pytest.raises(tasks.TaskError, match="nedenini"):
            tasks.return_task(s, u["mudur"], tid, "")
        tasks.return_task(s, u["mudur"], tid, "Fotoğraf eksik")
        t = s.get(Task, tid)
        assert t.status == tasks.IN_PROGRESS and t.actual_end is None and t.progress <= 90
        tasks.complete_task(s, u["ali"], tid)
        tasks.approve_task(s, u["mudur"], tid)
        assert t.status == tasks.DONE and t.approved_by == "mudur" and t.approved_at
        with pytest.raises(tasks.TaskError, match="Kapanmış"):
            tasks.update_task(s, u["mudur"], tid, title="Yeni ad")
        tasks.reopen_task(s, u["mudur"], tid, "Arıza tekrarladı")
        assert t.status == tasks.IN_PROGRESS and not t.approved_by and t.actual_end is None
        fields = [r.field for r in s.scalars(select(TaskLog).where(TaskLog.task_id == tid).order_by(TaskLog.id))]
    assert fields[0] == "new" and {"status", "progress", "comment", "returned", "approved", "reopened"} <= set(fields)


def test_manager_completes_own_department_task_directly(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        assert tasks.complete_task(s, u["mudur"], tid) == tasks.DONE
        assert s.get(Task, tid).approved_by == "mudur"


def test_dates_are_checked(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        with pytest.raises(tasks.TaskError, match="önce olamaz"):
            _new(s, u["mudur"], u["ali"], start=5, end=1)
        with pytest.raises(tasks.TaskError, match="Planlanan bitiş"):
            tasks.create_task(s, u["mudur"], title="Bitişsiz")
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="ileri bir tarih"):
            tasks.start_task(s, u["ali"], tid, TODAY + timedelta(days=1))
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=1))
        with pytest.raises(tasks.TaskError, match="başladığı tarihten önce"):
            tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=3))
        with pytest.raises(tasks.TaskError, match="0 ile 100"):
            tasks.set_progress(s, u["ali"], tid, 120)


def test_cancel_needs_a_reason_and_keeps_the_task(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="İptal nedenini"):
            tasks.cancel_task(s, u["mudur"], tid, " ")
        tasks.cancel_task(s, u["mudur"], tid, "Öncelik değişti")
        t = s.get(Task, tid)
        assert t.status == tasks.CANCELLED and t.cancel_reason == "Öncelik değişti"
        assert [r["id"] for r in tasks.list_tasks(s, u["admin"], view="cancelled")] == [tid]


# ---------------------------------------------------------------- who may do what
def test_visibility_by_role(org):
    eng, u, d = org
    with session_scope(eng) as s:
        b = _new(s, u["mudur"], u["ali"], title="Bakım işi")
        b2 = _new(s, u["mudur"], u["ayse"], title="Ayşe'nin işi")
        p = _new(s, u["umudur"], u["emre"], title="Üretim işi")
        seen = {k: {r["id"] for r in tasks.list_tasks(s, u[k], view="all")} for k in u}
    assert seen["ali"] == {b} and seen["ayse"] == {b2} and seen["emre"] == {p}
    assert seen["mudur"] == {b, b2} and seen["umudur"] == {p}
    assert seen["top"] == seen["admin"] == {b, b2, p}
    with session_scope(eng) as s:
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.get_task(s, u["ali"], p)
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.get_task(s, u["mudur"], p)
    del d


def test_what_each_role_may_do(org):
    eng, u, d = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="oluşturma yetkiniz"):
            _new(s, u["ali"], u["ali"])
        with pytest.raises(tasks.TaskError, match="oluşturma yetkiniz"):
            _new(s, u["top"], u["ali"])
        with pytest.raises(tasks.TaskError, match="kendi departmanınıza"):
            _new(s, u["mudur"], u["emre"], department_id=d["uretim"])
        with pytest.raises(tasks.TaskError, match="planını değiştirme"):
            tasks.update_task(s, u["ali"], tid, title="Ben değiştirdim")
        with pytest.raises(tasks.TaskError):
            tasks.start_task(s, u["ayse"], tid)                             # not her task
        tasks.complete_task(s, u["ali"], tid)
        with pytest.raises(tasks.TaskError, match="onaylama yetkiniz"):
            tasks.approve_task(s, u["ali"], tid)
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.approve_task(s, u["umudur"], tid)                          # another department's manager
        tasks.approve_task(s, u["admin"], tid)                               # the administrator may
        assert tasks.actions(s.get(auth.User, u["ali"]["id"]), s.get(Task, tid)) == {
            "edit": False, "start": False, "progress": False, "complete": False, "approve": False, "return": False,
            "cancel": False, "reopen": False, "comment": True, "attach": True}


def test_inactive_user_cannot_act(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        s.get(auth.User, u["ali"]["id"]).active = False
        with pytest.raises(tasks.TaskError, match="Oturum geçersiz"):
            tasks.start_task(s, u["ali"], tid)
        with pytest.raises(tasks.TaskError, match="pasif"):
            tasks.update_task(s, u["mudur"], tid, owner_id=u["ali"]["id"])


# ---------------------------------------------------------------- history, seal, notifications
def test_every_change_is_in_the_sealed_history(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        changed = tasks.update_task(s, u["mudur"], tid, title="Kompresör yıllık bakımı", owner_id=u["ayse"]["id"],
                                    priority="HIGH", plan_end=TODAY + timedelta(days=9), description="yeni kapsam")
        assert set(changed) == {"Başlık", "Sorumlu", "Öncelik", "Plan bitiş", "Açıklama"}
        assert tasks.update_task(s, u["mudur"], tid, title="Kompresör yıllık bakımı") == []   # nothing changed
        hist = tasks.get_task(s, u["mudur"], tid)["history"]
        owner = next(h for h in hist if h["field"] == "owner")
        assert owner["old"] == "Ali" and owner["new"] == "Ayse" and owner["username"] == "mudur"
        for chain in seal.CHAINS.values():
            assert seal.verify(s, chain)["ok"]


def test_notifications_on_assign_approval_and_reminders(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-5, end=-1)
        soon = _new(s, u["mudur"], u["ayse"], start=-1, end=1, title="Yaklaşan iş")
        kinds = lambda who: [n["kind"] for n in tasks.notifications(s, u[who])]
        assert kinds("ali") == ["ASSIGNED"] and kinds("ayse") == ["ASSIGNED"]
        assert tasks.reminders(s) == 3                     # overdue: owner + manager; due soon: owner
        assert tasks.reminders(s) == 0                     # once per task and plan date
        assert set(kinds("ali")) == {"ASSIGNED", "OVERDUE"} and "OVERDUE" in kinds("mudur")
        assert "DUE_SOON" in kinds("ayse")
        tasks.complete_task(s, u["ali"], tid)
        assert "APPROVAL" in kinds("mudur")
        tasks.approve_task(s, u["mudur"], tid)
        assert "APPROVED" in kinds("ali")
        n = tasks.unread_count(s, u["ali"])
        assert tasks.mark_read(s, u["ali"]) == n and tasks.unread_count(s, u["ali"]) == 0
        others = s.scalars(select(Notification).where(Notification.user_id == u["ayse"]["id"])).all()
        assert all(x.read_at is None for x in others)       # only one's own are marked
    del soon


def test_no_manager_means_administrators_approve(org):
    eng, u, d = org
    with session_scope(eng) as s:
        departments.update(s, d["bakim"], "Bakım", None)
        tid = _new(s, u["admin"], u["ali"], department_id=d["bakim"])
        tasks.complete_task(s, u["ali"], tid)
        assert [n["kind"] for n in tasks.notifications(s, u["admin"])] == ["APPROVAL"]


# ---------------------------------------------------------------- comments and attachments
def test_comments_and_attachments(org, tmp_path):
    eng, u, _ = org
    src = tmp_path / "rapor.pdf"
    src.write_bytes(b"%PDF-1.4 deneme")
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        tasks.add_comment(s, u["ali"], tid, "Malzeme bekleniyor")
        with pytest.raises(tasks.TaskError, match="boş"):
            tasks.add_comment(s, u["ali"], tid, "  ")
        fid = tasks.add_file(s, u["ali"], tid, "rapor.pdf", src=src)
        with pytest.raises(tasks.TaskError, match="dosya türü"):
            tasks.add_file(s, u["ali"], tid, "kurulum.exe", data=b"MZ")
        with pytest.raises(tasks.TaskError, match="boş"):
            tasks.add_file(s, u["ali"], tid, "bos.jpg", data=b"")
        path, name = tasks.file_path(s, u["mudur"], fid)
        assert path.read_bytes() == b"%PDF-1.4 deneme" and name == "rapor.pdf" and path.name != "rapor.pdf"
        with pytest.raises(tasks.TaskError):
            tasks.file_path(s, u["emre"], fid)                               # cannot see the task
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.remove_file(s, u["emre"], fid)                             # another department
        tasks.remove_file(s, u["mudur"], fid)
        d = tasks.get_task(s, u["ali"], tid)
        assert d["comments"][0]["text"] == "Malzeme bekleniyor" and d["files"][0]["removed"]
        assert path.exists()                                                  # evidence is kept


# ---------------------------------------------------------------- lists, departments
def test_category_is_always_the_lists_spelling(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], category="periyodik   BAKIM")
        assert s.get(Task, tid).category == "Periyodik bakım"
        tid2 = _new(s, u["mudur"], u["ali"], category="Yağlama", title="Yağlama turu")
        assert "Yağlama" in picklists.values(s, picklists.CATEGORY)
        with authz.acting("STAFF", "ali"), pytest.raises(picklists.PickListError, match="Yetkiniz yok"):
            picklists.add(s, picklists.CATEGORY, "Boya")
        with pytest.raises(picklists.SimilarExists):
            picklists.add(s, picklists.CATEGORY, "Yaglamaa", "mudur")
        picklists.add(s, picklists.CATEGORY, "Yaglama işi", "mudur", confirm_similar=True)
        n = picklists.merge(s, picklists.CATEGORY, "Periyodik bakım", ["Yağlama"], "mudur")
        assert n == 1 and s.get(Task, tid2).category == "Periyodik bakım"
        assert {r["name"]: r["uses"] for r in picklists.rows(s, picklists.CATEGORY)}["Periyodik bakım"] == 2
        picklists.set_active(s, picklists.CATEGORY, "Eğitim", False, "mudur")
        assert "Eğitim" not in picklists.values(s, picklists.CATEGORY)


def test_departments(org):
    eng, u, d = org
    with session_scope(eng) as s:
        with pytest.raises(departments.DepartmentError, match="zaten var"):
            departments.create(s, "bakim")
        with pytest.raises(departments.DepartmentError, match="Departman yöneticisi"):
            departments.update(s, d["bakim"], "Bakım", u["ali"]["id"])
        with authz.acting("DEPT_MANAGER", "mudur"), pytest.raises(departments.DepartmentError, match="Yetkiniz yok"):
            departments.create(s, "Kalite")
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(departments.DepartmentError, match="açık iş"):
            departments.set_active(s, d["bakim"], False)
        tasks.cancel_task(s, u["mudur"], tid, "Gerek yok")
        departments.set_active(s, d["bakim"], False)
        rows = {x["name"]: x for x in departments.list_departments(s)}
        assert not rows["Bakım"]["active"] and rows["Bakım"]["manager"] == "Mudur" and rows["Bakım"]["total"] == 1
        with pytest.raises(tasks.TaskError, match="kullanımda değil"):
            _new(s, u["admin"], u["ali"], department_id=d["bakim"])


def test_user_with_history_is_never_deleted(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        _new(s, u["mudur"], u["ali"])
        with pytest.raises(auth.AuthError, match="iş kayıtlarında"):
            auth.delete_user(s, u["ali"]["id"], "admin")
        auth.delete_user(s, u["top"]["id"], "admin")                       # never in a task: may go
        acts = auth.user_activity(s, "mudur")
        assert acts and acts[0]["kind"] == "İş"


# ---------------------------------------------------------------- reports, email, sample data
def test_group_counts_and_timeline(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        a = _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        b = _new(s, u["umudur"], u["emre"], start=3, end=9, title="Gelecek iş")
        g = {x["name"]: x for x in tasks.group_counts(s, u["admin"], "department")}
        assert g["Bakım"]["overdue"] == 1 and g["Üretim"]["ongoing"] == 1 and g["Bakım"]["completion_rate"] == 0.0
        line = tasks.timeline(s, u["admin"], TODAY - timedelta(days=10), TODAY)
        assert [r["id"] for r in line] == [a]
        assert {r["id"] for r in tasks.timeline(s, u["admin"], TODAY, TODAY + timedelta(days=30))} == {a, b}
        tr = tasks.trend(s, u["admin"], weeks=4)
        assert sum(tr["created"]) == 2 and len(tr["labels"]) == 4


def test_email_summary_personal_and_weekly(org):
    eng, u, _ = org
    from operix.db import set_setting
    with session_scope(eng) as s:
        _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        s.get(auth.User, u["ali"]["id"]).email = "ali@ornek.com"
        tasks.reminders(s)
        subject, html, text, n = mailer.build_summary(s)
        assert "geciken" in subject and "Geciken işler" in text and n >= 1
        assert mailer.pending_personal(s) == []                            # personal emails are off
        for k, v in (("mail_enabled", "1"), ("mail_personal", "1"), ("mail_host", "smtp.ornek.com")):
            set_setting(s, k, v)
        batch = mailer.pending_personal(s)
        assert [m["email"] for m in batch] == ["ali@ornek.com"] and "İş gecikti" in batch[0]["text"]
        mailer.mark_personal_sent(s, batch[0]["ids"])
        assert mailer.pending_personal(s) == []
        subject, _html, _text, att = mailer.build_weekly(s)
        assert att[0][0].endswith(".xlsx") and att[0][1][:2] == b"PK"


def test_excel_export_has_the_separate_durations(org, tmp_path):
    from openpyxl import load_workbook
    from operix.services import excel
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-5)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=9))
        tasks.complete_task(s, u["mudur"], tid, TODAY - timedelta(days=2))
        rows = tasks.list_tasks(s, u["admin"], view="all")
        path = excel.export_tasks(rows, str(tmp_path / "x.xlsx"), tasks.summary(s, u["admin"]))
    book = load_workbook(path)
    head = [c.value for c in book["İşler"][1]]
    row = dict(zip(head, [c.value for c in book["İşler"][2]]))
    assert row["Plan süresi (gün)"] == 6 and row["Gerçek süre (gün)"] == 8 and row["Gecikme (gün)"] == 3
    assert row["Durum"] == "Tamamlandı" and book["Özet"]["B2"].value == 1


def test_demo_data_is_consistent(engine):
    from operix.services import demo
    with session_scope(engine) as s:
        res = demo.seed_demo(s)
    assert res["tasks"] >= 20 and res["departments"] == 4
    with session_scope(engine) as s:
        assert tasks.integrity(s) == []
        admin = auth.user_dict(s.scalar(select(auth.User).where(auth.User.username == "admin")))
        sm = tasks.summary(s, admin)
        assert sm["overdue"] and sm["done"] and sm["cancelled"] and sm["waiting"] and sm["due_soon"]
        for chain in seal.CHAINS.values():
            assert seal.verify(s, chain)["ok"]
        with pytest.raises(ValueError):
            demo.seed_demo(s)


# ---------------------------------------------------------------- Panelim: the personal panel
def test_assigned_task_reaches_the_owners_panel_at_once(org):
    """A manager gives a task to Ali: Ali's panel shows it as new with the notification (who gave it); the manager sees
    that Ali has not seen it yet. Once Ali works on it, both change; nobody else's panel shows it."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=0, end=3, title="Pres 2 yağ değişimi")
        p = tasks.my_panel(s, u["ali"])
        assert [r["id"] for r in p["mine"]] == [tid] and p["mine"][0]["new"] and p["counts"]["new"] == 1
        n = p["notices"][0]
        assert n["kind"] == "ASSIGNED" and n["task_id"] == tid and "Mudur atadı" in n["text"]
        m = tasks.my_panel(s, u["mudur"])
        assert [r["id"] for r in m["assigned"]] == [tid] and m["assigned"][0]["seen"] is False
        assert m["counts"]["unseen"] == 1 and m["mine"] == [] and m["notices"] == []
        assert tasks.my_panel(s, u["ayse"])["mine"] == [] and tasks.my_panel(s, u["ayse"])["notices"] == []
    with session_scope(eng) as s:
        tasks.start_task(s, u["ali"], tid)                       # working on it = seen
    with session_scope(eng) as s:
        p = tasks.my_panel(s, u["ali"])
        assert not p["mine"][0]["new"] and p["notices"] == [] and p["counts"]["ongoing"] == 1
        m = tasks.my_panel(s, u["mudur"])
        assert m["assigned"][0]["seen"] is True and m["assigned"][0]["seen_at"] and m["counts"]["unseen"] == 0


def test_panel_order_counts_and_approvals(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        late = _new(s, u["mudur"], u["ali"], start=-9, end=-4, title="Geciken iş")
        later = _new(s, u["mudur"], u["ali"], start=0, end=40, title="Uzak iş")
        week = _new(s, u["mudur"], u["ali"], start=-1, end=0, title="Bugün biten iş")
        done = _new(s, u["mudur"], u["ali"], start=-2, end=1, title="Biten iş")
        tasks.complete_task(s, u["ali"], done)
    with session_scope(eng) as s:
        p = tasks.my_panel(s, u["ali"])
        assert [r["id"] for r in p["mine"]] == [late, week, later, done]      # overdue first, waiting last
        assert p["counts"]["overdue"] == 1 and p["counts"]["week"] == 1 and p["counts"]["open"] == 4
        m = tasks.my_panel(s, u["mudur"])
        assert [r["id"] for r in m["approve"]] == [done] and m["counts"]["approve"] == 1
        assert any(n["kind"] == "APPROVAL" and n["task_id"] == done for n in m["notices"])
        assert m["counts"]["assigned_late"] == 1
        assert tasks.my_panel(s, u["ali"])["approve"] == []              # staff approve nothing
        assert tasks.my_panel(s, u["umudur"])["approve"] == []           # another department's manager neither
    with session_scope(eng) as s:
        tasks.approve_task(s, u["mudur"], done)
    with session_scope(eng) as s:
        assert not s.scalars(select(Notification).where(Notification.task_id == done, Notification.kind == "APPROVAL",
                                                        Notification.read_at.is_(None))).all()
        p = tasks.my_panel(s, u["ali"])
        assert done not in [r["id"] for r in p["mine"]]
        assert any(n["kind"] == "APPROVED" and n["task_id"] == done for n in p["notices"])


def test_reassigning_asks_the_new_owner_and_imports_stay_unknown(org):
    """A new owner gets the task as new again; a task sent without a notification shows no 'seen' state."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        tasks.get_task(s, u["ali"], tid)
        tasks.update_task(s, u["mudur"], tid, owner_id=u["ayse"]["id"])
        quiet = tasks.create_task(s, u["mudur"], title="Sessiz iş", owner_id=u["ayse"]["id"], plan_end=TODAY,
                                  notify_owner=False)
    with session_scope(eng) as s:
        assert [r["new"] for r in tasks.my_panel(s, u["ayse"])["mine"] if r["id"] == tid] == [True]
        assert tasks.my_panel(s, u["ali"])["mine"] == []
        seen = {r["id"]: r["seen"] for r in tasks.my_panel(s, u["mudur"])["assigned"]}
        assert seen == {tid: False, quiet: None}


def test_panel_on_the_web_and_the_management_dashboard_for_managers_only(org):
    from operix.services import web_pages
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        d = web_pages.call(s, u["ali"], "home", "r", {})
        assert d["mine"][0]["id"] == tid and d["mine"][0]["new"] and d["counts"]["new"] == 1
        assert "path" not in str(d) and set(d) == {"notices", "counts", "week_end", "mine", "approve", "assigned"}
        assert web_pages.call(s, u["mudur"], "home", "r", {})["assigned"][0]["seen"] is False
        with pytest.raises(web_pages.PageError):
            web_pages.call(s, u["ali"], "dashboard", "r", {})            # staff: Panelim, not the management view
        assert web_pages.call(s, u["top"], "dashboard", "r", {})["summary"]["total"] == 1
        web_pages.call(s, u["ali"], "task", "r", {"id": tid})            # the owner opens the task on the web
    with session_scope(eng) as s:
        assert web_pages.call(s, u["mudur"], "home", "r", {})["assigned"][0]["seen"] is True


# ---------------------------------------------------------------- units / lines of a department
def test_units_belong_to_departments_and_can_be_shared(org):
    """Maintenance has its own units; a line both maintenance and production work on is shared by the two; a unit
    with no department is offered everywhere. The task form offers a department its own and the shared ones."""
    eng, u, d = org
    P = picklists.PLACE
    with session_scope(eng) as s, authz.acting("ADMIN", "admin"):
        picklists.add(s, P, "Mekanik atölye", "admin", department_id=d["bakim"])
        picklists.add(s, P, "Hat 1", "admin", department_id=d["bakim"])
        assert picklists.link_place(s, "Hat 1", d["uretim"], True, "admin")
        assert not picklists.link_place(s, "Hat 1", d["uretim"], True, "admin")      # already there
        picklists.add(s, P, "Ortak depo", "admin")
    with session_scope(eng) as s:
        assert picklists.places_for(s, d["bakim"]) == ["Hat 1", "Mekanik atölye", "Ortak depo"]
        assert picklists.places_for(s, d["uretim"]) == ["Hat 1", "Ortak depo"]
        assert len(picklists.places_for(s, None)) == 3
        mine = {r["name"]: r for r in picklists.department_places(s, d["bakim"])}
        assert set(mine) == {"Hat 1", "Mekanik atölye"} and mine["Hat 1"]["others"] == ["Üretim"]
        assert {x["name"]: x["places"] for x in departments.list_departments(s)} == {"Bakım": 2, "Üretim": 1}
    # a department manager: what they add is theirs; another department's units are not
    with session_scope(eng) as s, authz.acting("DEPT_MANAGER", "mudur"):
        picklists.add(s, P, "Elektrik atölye", "mudur")
        with pytest.raises(picklists.PickListError):
            picklists.link_place(s, "Elektrik atölye", d["uretim"], True, "mudur")
        with pytest.raises(picklists.PickListError):
            picklists.link_place(s, "Elektrik atölye", d["uretim"], True, "admin")    # the signed-in user counts
    with session_scope(eng) as s:
        assert "Elektrik atölye" in picklists.places_for(s, d["bakim"])
        assert "Elektrik atölye" not in picklists.places_for(s, d["uretim"])
    # a unit typed in a task (form / Excel import) belongs to the task's department
    with session_scope(eng) as s:
        tid = _new(s, u["umudur"], u["emre"], department_id=d["uretim"], place="hat-2 ")
    with session_scope(eng) as s:
        assert s.get(Task, tid).place == "hat-2" and picklists.place_links(s)["hat-2"] == [d["uretim"]]
        with authz.acting("ADMIN", "admin"):
            assert picklists.link_place(s, "Hat 1", d["uretim"], False, "admin")
            picklists.merge(s, P, "Hat 1", ["hat-2"], "admin")               # links follow the kept spelling
    with session_scope(eng) as s:
        assert s.get(Task, tid).place == "Hat 1"                             # removing a link never touches tasks
        assert sorted(picklists.place_links(s)["Hat 1"]) == sorted([d["bakim"], d["uretim"]])
        assert "hat-2" not in picklists.place_links(s)
    with session_scope(eng) as s, authz.acting("STAFF", "ali"):
        with pytest.raises(picklists.PickListError):
            picklists.link_place(s, "Hat 1", d["bakim"], False, "ali")


def test_department_units_on_the_web(org):
    from operix.services import web_pages
    eng, u, d = org
    with session_scope(eng) as s, authz.acting("ADMIN", "admin"):
        web_pages.call(s, u["admin"], "place_link", "w", {"id": d["bakim"], "new": 1, "name": "Mekanik atölye"})
        web_pages.call(s, u["admin"], "place_link", "w", {"id": d["uretim"], "name": "Mekanik atölye", "on": 1})
    with session_scope(eng) as s:
        rows = web_pages.call(s, u["admin"], "department_places", "r", {"id": d["bakim"]})
        assert [r["name"] for r in rows] == ["Mekanik atölye"] and rows[0]["others"] == ["Üretim"]
        opt = web_pages.call(s, u["mudur"], "task_options", "r", {})
        assert opt["place_links"]["Mekanik atölye"] == sorted([d["bakim"], d["uretim"]])
        lists = web_pages.call(s, u["mudur"], "picklists", "r", {"kind": "place"})
        assert lists["rows"][0]["departments"] == ["Bakım", "Üretim"]
        with pytest.raises(web_pages.PageError):
            web_pages.call(s, u["mudur"], "department_places", "r", {"id": d["bakim"]})   # the departments page: admin
