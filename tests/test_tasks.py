"""Task rules (services/tasks.py): the status flow, who may do what, computed facts (overdue, durations, rates) and the
fixes of the old spreadsheet, history and seals, notifications, attachments, lists, departments, email, sample data."""
from datetime import date, timedelta

import pytest
from sqlalchemy import select, text

from operix import authz, seal, workdays
from operix.db import session_scope
from operix.models import Notification, Task, TaskDelay, TaskLog
from operix.services import auth, departments, mailer, picklists, reports, tasks

TODAY = date.today()
PW = "abc12345"
CAL = workdays.DEFAULT                     # Monday–Saturday, no holidays (the default settings)
wd = CAL.between
LATE = {"reason": "G03", "note": "Tedarikçi parçayı geç getirdi"}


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
                                 ("top", "DEPT_MANAGER", None)):
            users[name] = auth.create_user(s, name, name.title(), role, PW, department_id=dept)
        s.flush()
        departments.update(s, bakim, "Bakım", users["mudur"].id)
        departments.update(s, uretim, "Üretim", users["umudur"].id)
        u = {k: auth.user_dict(v) for k, v in users.items()}
    return engine, u, {"bakim": bakim, "uretim": uretim}


SLOW = {"reason": "G07", "note": "Önceki iş uzadı"}       # a late start's reason (used only when late)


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
        tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi")
        t = s.get(Task, tid)
        assert t.status == tasks.WAITING and t.actual_end == TODAY and t.actual_start
    with session_scope(eng) as s:
        assert tasks.integrity(s) == []


def test_friday_deadline_on_saturday_and_monday(org):
    eng, users, _ = org
    friday = date(2026, 12, 4)
    with session_scope(eng) as session:
        tid = tasks.create_task(session, users["mudur"], title="Hafta sonu işi", plan_end=friday)
        task = session.get(Task, tid)
        for day, expected in [(5, 1), (6, 1), (7, 2)]:
            facts = tasks.facts(task, date(2026, 12, day))
            assert facts["overdue"] and facts["late_days"] == expected


def test_weekend_deadline_shows_its_date_until_the_due_day(org):
    from operix import fmt
    from operix.services import web_pages
    eng, users, _ = org
    sunday = date(2026, 12, 6)
    with session_scope(eng) as s:
        tid = tasks.create_task(s, users["mudur"], title="Hafta sonu kontrolü", plan_end=sunday)
        task = s.get(Task, tid)
        for on, expected in ((sunday - timedelta(days=1), "Termin: 06.12.2026"), (sunday, "bugün bitmeli")):
            row = tasks.to_dict(task, tasks.View(s, on))
            assert row["days_left"] == 0 and row["due_soon"]
            assert web_pages._row(row)["due_today"] == (on == sunday)
            assert fmt.due_text(row["plan_end"], row["days_left"], row["due_today"]) == expected


def test_planned_and_actual_durations_are_separate(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-5)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=9), late=SLOW)
        with pytest.raises(tasks.TaskError, match="gecikme nedenini"):     # after the first deadline: a reason
            tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=2), result="Yapıldı")
        tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=2), result="Yapıldı, kontrol edildi", delay=LATE)
        d = tasks.get_task(s, u["ali"], tid)
    t = lambda n: TODAY + timedelta(days=n)
    plan, actual = wd(t(-10), t(-5)), wd(t(-9), t(-2))                     # work days, the same day = 0
    assert d["plan_days"] == plan and d["actual_days"] == actual and d["variance_days"] == actual - plan
    assert d["late_days"] == wd(t(-5), t(-2)) == d["late_first"] and d["on_time"] is False
    assert not d["overdue"] and d["status_label"] == "Onay bekliyor"
    fin = [x for x in d["delays"] if x["stage"] in tasks.DEADLINE_STAGES]
    assert [(x["stage"], x["reason"]) for x in fin] == [("FINISH", "G03")] and fin[0]["resolved_at"]


def test_overdue_is_computed_never_stored(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        late = _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        soon = _new(s, u["mudur"], u["ali"], start=-1, end=1, title="Yaklaşan iş")
        later = _new(s, u["mudur"], u["ali"], start=0, end=20, title="Uzak iş")
        rows = {r["id"]: r for r in tasks.list_tasks(s, u["ali"], view="all")}
    assert rows[late]["overdue"] and rows[late]["late_days"] == wd(TODAY - timedelta(days=2), TODAY) and rows[late]["status_label"] == "Gecikti"
    assert rows[soon]["due_soon"] and not rows[soon]["overdue"] and rows[soon]["days_left"] == wd(TODAY, TODAY + timedelta(days=1))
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
        tasks.complete_task(s, u["ali"], c, result="Yapıldı, kontrol edildi")
        tasks.approve_task(s, u["mudur"], c)                                     # DONE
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
        tasks.start_task(s, u["ali"], tid, late=SLOW)
        tasks.set_progress(s, u["ali"], tid, 40, "yarısı yakında")
        assert tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi") == tasks.WAITING
        with pytest.raises(tasks.TaskError, match="nedenini"):
            tasks.return_task(s, u["mudur"], tid, "")
        tasks.return_task(s, u["mudur"], tid, "Fotoğraf eksik")
        t = s.get(Task, tid)
        assert t.status == tasks.IN_PROGRESS and t.actual_end is None and t.progress <= 90
        tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi")
        tasks.approve_task(s, u["mudur"], tid)
        assert t.status == tasks.DONE and t.approved_by == "mudur" and t.approved_at
        with pytest.raises(tasks.TaskError, match="Kapanmış"):
            tasks.update_task(s, u["mudur"], tid, title="Yeni ad")
        tasks.reopen_task(s, u["mudur"], tid, "Arıza tekrarladı")
        assert t.status == tasks.IN_PROGRESS and not t.approved_by and t.actual_end is None
        fields = [r.field for r in s.scalars(select(TaskLog).where(TaskLog.task_id == tid).order_by(TaskLog.id))]
    assert fields[0] == "new" and {"status", "progress", "comment", "returned", "approved", "reopened"} <= set(fields)


def test_only_the_owner_does_the_work_the_manager_plans_and_approves(org):
    """A manager never starts, holds, reports progress or a delay, or completes someone else's task: the person
    doing it fills in the work's fields. A manager's own task is the manager's to do (and closes directly)."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        t = s.get(Task, tid)
        can = tasks.actions(tasks.actor(s, u["mudur"]), t)
        assert not any(can[k] for k in ("start", "progress", "hold", "delay", "complete", "request"))
        assert can["edit"] and can["cancel"] and can["suspend"]
        for call in (lambda: tasks.start_task(s, u["mudur"], tid),
                     lambda: tasks.set_progress(s, u["mudur"], tid, 50, "yarısı"),
                     lambda: tasks.update_follow_up(s, u["mudur"], tid, "Parça gelecek", TODAY),
                     lambda: tasks.hold_task(s, u["mudur"], tid, "Parça bekleniyor"),
                     lambda: tasks.add_delay(s, u["mudur"], tid, "G01", "Parça gelmedi"),
                     lambda: tasks.complete_task(s, u["mudur"], tid, result="Yapıldı, kontrol edildi")):
            with pytest.raises(tasks.TaskError, match="yalnız"):
                call()
        with pytest.raises(tasks.TaskError, match="Değiştirilemeyen"):
            tasks.update_task(s, u["mudur"], tid, next_action="Başla")
        tasks.start_task(s, u["ali"], tid, late=SLOW)
        assert tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi") == tasks.WAITING
        own = _new(s, u["mudur"], u["mudur"], title="Müdürün kendi işi")
        assert tasks.complete_task(s, u["mudur"], own, result="Yapıldı, kontrol edildi") == tasks.DONE
        assert s.get(Task, own).approved_by == "mudur"


def test_dates_are_checked(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        with pytest.raises(tasks.TaskError, match="önce olamaz"):
            _new(s, u["mudur"], u["ali"], start=5, end=1)
        with pytest.raises(tasks.TaskError, match="Termin girilmeli"):
            tasks.create_task(s, u["mudur"], title="Bitişsiz")
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="ileri bir tarih"):
            tasks.start_task(s, u["ali"], tid, TODAY + timedelta(days=1))
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=1), late=SLOW)
        with pytest.raises(tasks.TaskError, match="başladığı tarihten önce"):
            tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=3), result="Yapıldı, kontrol edildi")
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
    # every manager sees every task (top management and the unit manager are one role)
    assert seen["mudur"] == seen["umudur"] == seen["top"] == seen["admin"] == {b, b2, p}
    with session_scope(eng) as s:
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.get_task(s, u["ali"], p)
        assert tasks.get_task(s, u["mudur"], p)["can"]["approve"] is False      # sees it, decides for his unit only
        assert tasks.get_task(s, u["top"], p)["can"]["edit"] is True            # no unit: manages every unit
    del d


def test_what_each_role_may_do(org):
    eng, u, d = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        own = _new(s, u["ali"], u["ayse"])                                 # staff: a proposal, for oneself
        assert s.get(Task, own).status == tasks.PROPOSED and s.get(Task, own).owner_id == u["ali"]["id"]
        assert s.get(Task, _new(s, u["top"], u["emre"], department_id=d["uretim"])).department_id == d["uretim"]
        with pytest.raises(tasks.TaskError, match="kendi biriminize"):
            _new(s, u["mudur"], u["emre"], department_id=d["uretim"])
        with pytest.raises(tasks.TaskError, match="planını değiştirme"):
            tasks.update_task(s, u["ali"], tid, title="Ben değiştirdim")
        with pytest.raises(tasks.TaskError):
            tasks.start_task(s, u["ayse"], tid)                             # not her task
        tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi")
        with pytest.raises(tasks.TaskError, match="onaylama yetkiniz"):
            tasks.approve_task(s, u["ali"], tid)
        with pytest.raises(tasks.TaskError, match="yetkiniz"):
            tasks.approve_task(s, u["umudur"], tid)                          # another department's manager
        tasks.approve_task(s, u["admin"], tid)                               # the administrator may
        assert tasks.actions(s.get(auth.User, u["ali"]["id"]), s.get(Task, tid)) == {
            "edit": False, "approve_plan": False, "start": False, "progress": False, "hold": False, "resume": False,
            "suspend": False, "delay": False, "request": False, "complete": False, "approve": False, "return": False,
            "cancel": False, "reopen": False, "comment": True, "attach": True, "support": False}


def test_inactive_user_cannot_act(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        s.get(auth.User, u["ali"]["id"]).active = False
        with pytest.raises(tasks.TaskError, match="Oturum geçersiz"):
            tasks.start_task(s, u["ali"], tid, late=SLOW)
        with pytest.raises(tasks.TaskError, match="pasif"):
            tasks.update_task(s, u["mudur"], tid, owner_id=u["ali"]["id"])


# ---------------------------------------------------------------- history, seal, notifications
def test_every_change_is_in_the_sealed_history(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        changed = tasks.update_task(s, u["mudur"], tid, title="Kompresör yıllık bakımı", owner_id=u["ayse"]["id"],
                                    priority="HIGH", plan_end=TODAY + timedelta(days=9), description="yeni kapsam",
                                    reason="Kapsam genişledi")
        assert set(changed) == {"Başlık", "Sorumlu", "Öncelik", "Termin", "Açıklama"}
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
        assert tasks.reminders(s) == 4                     # overdue: owner + manager, reason missing; due soon
        assert tasks.reminders(s) == 0                     # once per task and plan date
        assert set(kinds("ali")) == {"ASSIGNED", "OVERDUE", "NO_REASON"} and "OVERDUE" in kinds("mudur")
        assert "DUE_SOON" in kinds("ayse")
        tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi", delay=LATE)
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
        tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi")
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
        with pytest.raises(departments.DepartmentError, match="Birim yöneticisi"):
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
        with pytest.raises(auth.AuthError, match="silinemez"):
            auth.delete_user(s, u["ali"]["id"], "admin")
        with pytest.raises(auth.AuthError, match="silinemez"):
            auth.delete_user(s, u["top"]["id"], "admin")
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
        both = tasks.timeline(s, u["admin"], TODAY - timedelta(days=10), TODAY + timedelta(days=30), group="department")
        assert [(r["group"], r["id"]) for r in both] == [("Bakım", a), ("Üretim", b)]      # sorted by group name
        assert both[0]["bar"] == {"tone": "danger", "hatch": False, "dashed": False}       # overdue: red
        assert both[1]["bar"]["tone"] == "primary" and both[1]["group"] == "Üretim"
        by_owner = tasks.timeline(s, u["admin"], TODAY - timedelta(days=10), TODAY + timedelta(days=30), group="owner")
        assert {r["group"] for r in by_owner} == {u["ali"]["full_name"], u["emre"]["full_name"]}
        style = lambda status, overdue=False: tasks.bar_style({"status": status, "overdue": overdue})
        assert style(tasks.SUSPENDED) == {"tone": "muted", "hatch": True, "dashed": False}
        assert style(tasks.ON_HOLD)["hatch"] and style(tasks.ON_HOLD)["tone"] == "warning"
        assert style(tasks.PROPOSED)["dashed"] and style(tasks.DONE)["tone"] == "success"
        assert style(tasks.ON_HOLD, overdue=True)["tone"] == "danger"                       # late wins the colour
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


def test_excel_exports_literal_text_and_preserves_previous_file(tmp_path, monkeypatch):
    from openpyxl import Workbook, load_workbook
    from operix.services import excel
    path = tmp_path / "rapor.xlsx"
    excel.write(path, "Rapor", ["İş", "Değer"], [["=Kontrol", 2], ["#N/A", -5]])
    with path.open("rb") as source:
        book = load_workbook(source, data_only=True)
        try:
            assert list(book.active.values)[4:] == [("=Kontrol", 2), ("#N/A", -5)]
            assert book.active["A6"].data_type == "s"
        finally:
            book.close()
    original = path.read_bytes()

    def fail_save(self, staged):
        staged.write_bytes(b"partial")
        raise OSError("test write failure")

    monkeypatch.setattr(Workbook, "save", fail_save)
    with pytest.raises(OSError, match="write failure"):
        excel.write(path, "Yeni rapor", ["İş"], [["Bakım"]])
    assert path.read_bytes() == original and list(tmp_path.iterdir()) == [path]


def test_excel_export_has_the_separate_durations(org, tmp_path):
    from openpyxl import load_workbook
    from operix.services import excel
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-5)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=9), late=SLOW)
        tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=2), result="Yapıldı, kontrol edildi",
                            delay=LATE)
        tasks.approve_task(s, u["mudur"], tid)
        rows = tasks.list_tasks(s, u["admin"], view="all")
        path = excel.export_tasks(rows, str(tmp_path / "x.xlsx"), tasks.summary(s, u["admin"]))
    book = load_workbook(path)
    head = [c.value for c in book["İşler"][excel.HEAD_ROW]]
    row = dict(zip(head, [c.value for c in book["İşler"][excel.HEAD_ROW + 1]]))
    t = lambda n: TODAY + timedelta(days=n)
    assert row["Plan süresi (iş günü)"] == wd(t(-10), t(-5)) and row["Gerçek süre (iş günü)"] == wd(t(-9), t(-2))
    assert row["Gecikme (iş günü)"] == wd(t(-5), t(-2))
    assert row["Durum"] == "Tamamlandı" and book["Özet"][f"B{excel.HEAD_ROW + 1}"].value == 1
    assert book["İşler"]["A1"].value == "OPERIX · İş listesi" and book["İşler"].print_title_rows


def test_mixed_indicator_units_survive_report_export(tmp_path):
    from openpyxl import load_workbook
    from operix.services import excel
    rep = {"title": "Kapanış kalitesi", "heads": [{"t": "Gösterge", "n": False}, {"t": "Değer", "n": True}],
           "rows": [{"cells": [reports.cell(label), reports.cell(shown, value)]}
                    for label, shown, value in [("Sayı", "12", 12), ("Oran", "%25", 25), ("Sapma", "-1", -1),
                                                ("Eksik", "—", -1)]]}
    dest = tmp_path / "karisik.xlsx"
    excel.report_book(rep, dest)
    book = load_workbook(dest, data_only=True)
    try:
        values = [book.active.cell(row, 2) for row in range(5, 9)]
        assert [c.value for c in values] == [12, 0.25, -1, "—"]
        assert ["%" in c.number_format for c in values] == [False, True, False, False]
        assert reports.excel_rows(rep)[1][2][1] == -1
    finally:
        book.close()


def test_excel_report_is_a_finished_report(org, tmp_path):
    """A report in Excel: title and facts, the indicators, real numbers and percentages, the note under the table,
    the header row printed on every page and a native chart where the report has one."""
    from openpyxl import load_workbook
    from operix.services import excel
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-5)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=9), late=SLOW)
        _new(s, u["mudur"], u["ali"], title="Açık iş")
        rep = reports.build(s, u["mudur"], "owner")
        excel.report_book(rep, str(tmp_path / "r.xlsx"))
        excel.report_book(reports.build(s, u["mudur"], "delays"), str(tmp_path / "d.xlsx"))
    book = load_workbook(tmp_path / "r.xlsx")
    ws = book.worksheets[0]
    assert ws["A1"].value == "OPERIX · Personel" and "Formül sürümü" in ws["A2"].value
    head = [ws.cell(8, k).value for k in range(1, 15)]
    assert head[:3] == ["Personel", "Toplam", "Tamamlanan"] and ws.print_title_rows == "$8:$8"
    row = {h: ws.cell(9, k + 1) for k, h in enumerate(head)}
    assert row["Toplam"].value == 2 and row["Tamamlanma"].number_format == "0.0%" and row["Tamamlanma"].value == 0
    assert any("iş günü" in str(ws.cell(r, 1).value) for r in range(10, 14))           # the report's note
    assert "Grafik" in book.sheetnames and book["Grafik"]._charts
    d = load_workbook(tmp_path / "d.xlsx").worksheets[0]
    first = [d.cell(9, k).value for k in range(1, 4)]
    assert first[0] == tid and d.cell(9, 1).number_format == '"#"0'                    # the task number as #12


def test_demo_data_is_consistent(engine):
    from operix.services import demo
    with session_scope(engine) as s:
        res = demo.seed_demo(s)
    assert res["tasks"] >= 60 and res["departments"] == 7
    with session_scope(engine) as s:
        assert tasks.integrity(s) == []
        admin = auth.user_dict(s.scalar(select(auth.User).where(auth.User.username == "admin")))
        sm = tasks.summary(s, admin)
        assert sm["overdue"] and sm["done"] and sm["cancelled"] and sm["waiting"] and sm["due_soon"]
        for chain in seal.CHAINS.values():
            assert seal.verify(s, chain)["ok"]
        from operix.models import Task, TaskFile
        titles = set(s.scalars(select(Task.title)))
        assert set(demo.ATTACH) <= titles                          # every attachment found its task
        files = list(s.scalars(select(TaskFile)))
        assert len(files) == sum(map(len, demo.ATTACH.values()))
        assert {f.name.rsplit(".", 1)[1] for f in files} >= {"png", "xlsx", "csv", "txt"}
        png = next(f for f in files if f.name.endswith(".png"))
        assert (tasks.FILES_DIR / png.stored).read_bytes()[1:4] == b"PNG"             # a real picture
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
        tasks.start_task(s, u["ali"], tid, late=SLOW)                       # working on it = seen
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
        tasks.complete_task(s, u["ali"], done, result="Yapıldı, kontrol edildi")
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
        assert "path" not in str(d) and set(d) == {"todo", "works", "notices", "counts", "week_end", "week_start", "week", "status", "requests", "mine",
                                               "approve", "assigned"}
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


# ---------------------------------------------------------------- the standard: deadlines, delays, holds, requests
def test_first_deadline_never_changes_and_a_revision_needs_a_reason(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-3, end=2)
        with pytest.raises(tasks.TaskError, match="nedenini"):
            tasks.update_task(s, u["mudur"], tid, plan_end=TODAY + timedelta(days=9))
        tasks.update_task(s, u["mudur"], tid, plan_end=TODAY + timedelta(days=9), reason="Parça gecikti")
        d = tasks.get_task(s, u["mudur"], tid)
        assert d["first_due"] == TODAY + timedelta(days=2) and d["plan_end"] == TODAY + timedelta(days=9)
        assert d["revisions"] == 1 and d["extension"] == wd(TODAY + timedelta(days=2), TODAY + timedelta(days=9))
        assert any("Neden: Parça gecikti" in c["text"] for c in d["comments"])
    from operix.errors import DataGuardError
    with pytest.raises(DataGuardError, match="İlk termin"):
        with session_scope(eng) as s:
            s.get(Task, tid).first_due = TODAY                           # around the services: the guard holds


def test_on_time_is_judged_by_the_first_deadline(org):
    """A revised deadline met is still late against the first one: the revision never improves the rate."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-10, end=-6)
        tasks.update_task(s, u["mudur"], tid, plan_end=TODAY, reason="Kapsam genişledi")
        tasks.complete_task(s, u["ali"], tid, TODAY - timedelta(days=1), result="Bitti", delay=LATE)
        d = tasks.get_task(s, u["ali"], tid)
        assert d["late_days"] == 0 and d["late_first"] > 0 and d["on_time"] is False
        assert tasks.summary(s, u["admin"])["on_time_rate"] == 0.0


def test_hold_suspend_and_resume(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-5, end=-1)
        tasks.start_task(s, u["ali"], tid, TODAY - timedelta(days=4), late=SLOW)
        with pytest.raises(tasks.TaskError, match="nedenini"):
            tasks.hold_task(s, u["ali"], tid, "")
        tasks.hold_task(s, u["ali"], tid, "Yedek parça bekleniyor", "Tedarikçi", TODAY + timedelta(days=2))
        d = tasks.get_task(s, u["ali"], tid)
        assert d["status"] == tasks.ON_HOLD and d["overdue"]              # the deadline does not stop
        assert d["holds"][0]["reason"] == "Yedek parça bekleniyor" and d["holds"][0]["ended_at"] is None
        assert "HOLD" in [n["kind"] for n in tasks.notifications(s, u["mudur"])]
        with pytest.raises(tasks.TaskError, match="devam ettirin"):
            tasks.complete_task(s, u["ali"], tid, result="Bitti", delay=LATE)
        with pytest.raises(tasks.TaskError, match="askıya alabilir"):
            tasks.suspend_task(s, u["ali"], tid, "Ben durdurdum")
        tasks.suspend_task(s, u["mudur"], tid, "Yıllık duruşa kadar bekleyecek")
        with pytest.raises(tasks.TaskError, match="yetkiniz"):
            tasks.resume_task(s, u["ali"], tid, "Devam")                  # a manager's decision: a manager lifts it
        tasks.resume_task(s, u["mudur"], tid, "Duruş tarihi öne alındı")
        d = tasks.get_task(s, u["ali"], tid)
        assert d["status"] == tasks.IN_PROGRESS and all(h["ended_at"] for h in d["holds"]) and len(d["holds"]) == 2


def test_a_staff_task_is_approved_twice_and_a_manager_chooses_closing_approval(org):
    eng, u, d = org
    with session_scope(eng) as s:
        own = tasks.create_task(s, u["ali"], title="Atölye düzeni", plan_end=TODAY + timedelta(days=3),
                                owner_id=u["ayse"]["id"], needs_approval=False)
        t = s.get(Task, own)
        assert (t.status, t.owner_id, t.department_id, t.needs_approval, t.first_due) == (
            tasks.PROPOSED, u["ali"]["id"], d["bakim"], True, None)
        assert "PLAN" in [n["kind"] for n in tasks.notifications(s, u["mudur"])]
        assert own in [r["id"] for r in tasks.my_panel(s, u["mudur"])["approve"]]
        with pytest.raises(tasks.TaskError):
            tasks.start_task(s, u["ali"], own)                            # not before the plan is approved
        tasks.update_task(s, u["ali"], own, plan_end=TODAY + timedelta(days=4))   # the proposer may still edit
        with pytest.raises(tasks.TaskError, match="onaylama yetkiniz"):
            tasks.approve_plan(s, u["ali"], own)
        tasks.approve_plan(s, u["mudur"], own)
        assert s.get(Task, own).first_due == TODAY + timedelta(days=4)
        assert tasks.complete_task(s, u["ali"], own, result="Düzenlendi") == tasks.WAITING     # and closing too
        quick = _new(s, u["mudur"], u["ali"], start=-1, end=3, title="Basit iş", needs_approval=False)
        assert tasks.complete_task(s, u["ali"], quick, result="Yapıldı") == tasks.DONE         # manager chose so
        assert s.get(Task, quick).approved_by == "ali"
        rejected = tasks.create_task(s, u["ali"], title="Gereksiz iş", plan_end=TODAY + timedelta(days=3))
        tasks.cancel_task(s, u["mudur"], rejected, "Bu iş başka ekipte")
        assert s.get(Task, rejected).status == tasks.CANCELLED


def test_a_save_on_an_old_version_is_refused(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        v = tasks.get_task(s, u["mudur"], tid)["version"]
    with session_scope(eng) as s:
        tasks.update_task(s, u["mudur"], tid, title="Birinci kişinin başlığı", version=v)
    with session_scope(eng) as s:
        with pytest.raises(tasks.TaskError, match="başka biri"):
            tasks.update_task(s, u["mudur"], tid, title="İkinci kişinin başlığı", version=v)
        assert s.get(Task, tid).title == "Birinci kişinin başlığı" and s.get(Task, tid).version > v


def test_admin_can_add_and_retire_delay_reason(org):
    from operix.errors import DomainError
    from operix.services import delay_reasons, web_pages

    eng, users, _ = org
    admin, manager, lead = users["admin"], users["mudur"], users["ali"]
    with session_scope(eng) as s:
        with pytest.raises(DomainError):
            delay_reasons.change(s, manager, label="Kalibrasyon bekleniyor")
        code = delay_reasons.change(s, admin, label="Kalibrasyon bekleniyor")
        assert code == "G17"
        with pytest.raises(DomainError):
            delay_reasons.change(s, admin, label="kalibrasyon BEKLENIYOR")
        tid = _new(s, manager, lead)
        tasks.add_delay(s, lead, tid, code, "Cihaz kalibrasyonda", "Servisi arayın", follow_up=TODAY)
        assert {"key": code, "label": "Kalibrasyon bekleniyor"} in web_pages.task_options(s, lead, {})["reasons"]
        delay_reasons.change(s, admin, code=code, label="Kalibrasyon süreci", active=False)
    with session_scope(eng) as s:
        card = tasks.get_task(s, lead, tid)
        assert code not in card["delay_reasons"]
        assert card["delays"][0]["reason_label"] == "Kalibrasyon süreci"
        assert any("Kalibrasyon bekleniyor" in log["new"] for log in card["history"])
        with pytest.raises(tasks.TaskError):
            tasks.add_delay(s, lead, tid, code, "Cihaz kalibrasyonda", "Servisi arayın", follow_up=TODAY)


def test_delay_records_reasons_actions_and_the_missing_reason_flag(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        assert tasks.get_task(s, u["ali"], tid)["delay_missing"]
        assert tasks.summary(s, u["admin"])["delay_missing"] == 1
        with pytest.raises(tasks.TaskError, match="listeden"):
            tasks.add_delay(s, u["ali"], tid, "G99", "olmaz", "aksiyon", TODAY)
        with pytest.raises(tasks.TaskError, match="aksiyon"):
            tasks.add_delay(s, u["ali"], tid, "G01", "Parça yok", "", TODAY)
        tasks.add_delay(s, u["ali"], tid, "G01", "Parça yok", "Sipariş takibi", TODAY + timedelta(days=1),
                        source_kind="OUT", source="Tedarikçi", revised_due=TODAY + timedelta(days=5))
        d = tasks.get_task(s, u["ali"], tid)
        assert not d["delay_missing"] and d["next_action"] == "Sipariş takibi"
        assert d["plan_end"] == TODAY - timedelta(days=2)                 # staff: the new date is only asked for
        assert d["requests"][0]["kind"] == "DUE" and d["requests"][0]["status"] == "OPEN"
        assert "REQUEST" in [n["kind"] for n in tasks.notifications(s, u["mudur"])]
        tasks.add_delay(s, u["ali"], tid, "G03", "Tedarikçi teslimi kaydı", "Yeni tarih teyidi",
                        TODAY + timedelta(days=2))
        recs = tasks.get_task(s, u["ali"], tid)["delays"]
        assert [x["reason"] for x in recs] == ["G03", "G01"] and recs[1]["resolved_at"] and not recs[0]["resolved_at"]
    from operix.errors import DataGuardError
    with pytest.raises(DataGuardError, match="Gecikme kaydı"):
        with session_scope(eng) as s:
            s.delete(s.scalars(select(tasks.TaskDelay)).first())


def test_requests_are_decided_by_the_manager(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-2, end=3)
        assert tasks.actions(s.get(auth.User, u["ali"]["id"]), s.get(Task, tid))["request"]
        rid = tasks.request_change(s, u["ali"], tid, "DUE", (TODAY + timedelta(days=8)).isoformat(), "Servis geç")
        with pytest.raises(tasks.TaskError, match="zaten var"):
            tasks.request_change(s, u["ali"], tid, "DUE", (TODAY + timedelta(days=9)).isoformat(), "Yine")
        assert [r["id"] for r in tasks.my_panel(s, u["mudur"])["requests"]] == [rid]
        req = tasks.my_panel(s, u["mudur"])["requests"][0]                  # the person's name, the reason in full
        assert req["requester"] == u["ali"]["full_name"] and req["reason"] == "Servis geç" and req["decider"] == ""
        with pytest.raises(tasks.TaskError, match="yetkiniz"):
            tasks.decide_request(s, u["ali"], rid, True)
        tasks.decide_request(s, u["mudur"], rid, True)
        done = next(r for r in tasks.get_task(s, u["mudur"], tid)["requests"] if r["id"] == rid)
        assert done["decider"] == u["mudur"]["full_name"] and done["status"] == "APPROVED"
        t = s.get(Task, tid)
        assert t.plan_end == TODAY + timedelta(days=8) and t.first_due == TODAY + timedelta(days=3)
        assert "DECIDED" in [n["kind"] for n in tasks.notifications(s, u["ali"])]
        move = tasks.request_change(s, u["ali"], tid, "TRANSFER", str(u["ayse"]["id"]), "İzne çıkıyorum")
        with pytest.raises(tasks.TaskError, match="gerekçesini"):
            tasks.decide_request(s, u["mudur"], move, False)
        tasks.decide_request(s, u["mudur"], move, False, "Önce işi bitir")
        assert s.get(Task, tid).owner_id == u["ali"]["id"]


def test_calendar_partial_weeks_and_holidays_match_daily_count():
    start = date(2026, 12, 1)
    for week in ("1", "67", "135", "12345", "1234567"):
        cal = workdays.WorkCalendar(week, [start + timedelta(days=d) for d in (0, 2, 6, 7, 20)])
        for offset in range(7):
            first = start + timedelta(days=offset)
            expected = 0
            for span in range(22):
                last = first + timedelta(days=span)
                expected += int(span > 0 and cal.is_workday(last))
                assert cal.between(first, last) == expected and cal.between(last, first) == -expected


def test_approval_queue_scopes_managers_to_their_units(org):
    eng, users, _ = org
    with session_scope(eng) as s:
        first = _new(s, users["ali"])
        second = _new(s, users["emre"])
        for who, expected in (("mudur", {first}), ("umudur", {second}), ("top", {first, second}),
                              ("admin", {first, second}), ("ali", set())):
            assert {r["id"] for r in tasks.to_decide(s, users[who])} == expected


def test_view_counts_respect_visibility_and_calendar(org):
    from operix.db import set_setting
    eng, users, _ = org
    with session_scope(eng) as s:
        set_setting(s, "work_week", "13")
        set_setting(s, "holidays", (TODAY + timedelta(days=3)).isoformat())
        for offset in range(-1, 22):
            _new(s, users["mudur"], users["ali"], start=None, end=offset)
        _new(s, users["umudur"], users["emre"], start=None)
        _new(s, users["ali"], start=None)
        for role in ("admin", "mudur", "ali", "emre"):
            who = users[role]
            counts = tasks.view_counts(s, who)
            assert counts == {v: len(tasks.list_tasks(s, who, view=v)) for v in counts}
            due = [r for r in tasks.list_tasks(s, who, view="open") if r["due_soon"]]
            assert counts["due_soon"] == len(due)


def test_durations_are_work_days_with_holidays(org):
    from operix.db import set_setting
    eng, u, _ = org
    mon = TODAY - timedelta(days=TODAY.weekday())                         # this week's Monday
    with session_scope(eng) as s:
        set_setting(s, "holidays", (mon + timedelta(days=2)).isoformat())  # Wednesday is a holiday
        off = (mon - TODAY).days
        tid = _new(s, u["mudur"], u["ali"], start=off, end=off + 4)
        d = tasks.get_task(s, u["ali"], tid)
        assert d["plan_days"] == 3                                        # Tue, Thu, Fri (Wed is a holiday)
    assert workdays.WorkCalendar().between(mon, mon) == 0 and workdays.WorkCalendar().between(mon + timedelta(4),
                                                                                             mon + timedelta(7)) == 2


# ---------------------------------------------------------------- stage 2: data quality, report engine, dashboard
def test_data_quality_findings_and_the_two_rates(org):
    from operix.services import quality
    eng, u, _ = org
    with session_scope(eng) as s:
        assert quality.findings(s, u["admin"])["completeness"] is None          # nothing to check: "—", not 0
        late = _new(s, u["mudur"], u["ali"], start=-6, end=-2, category="Arıza / onarım")
        tasks.start_task(s, u["ali"], late, TODAY - timedelta(days=5), late=SLOW)
        _new(s, u["mudur"], None, start=-1, end=5, title="Sahipsiz iş", category="Proje")
        _new(s, u["mudur"], u["ali"], start=0, end=9, title="Kompresör bakımı ", category="Proje")
        q = quality.findings(s, u["admin"])
        compact = quality.findings(s, u["admin"], details=False)
        assert compact == {**q, "items": []}
        codes = {(x["code"], x["task_id"]) for x in q["items"]}
        assert ("Q01", late) in codes and ("Q03", late) in codes                 # reason and follow-up missing
        assert any(c == "Q04" for c, _ in codes) and sum(c == "Q07" for c, _ in codes) == 2   # no owner; twins
        assert q["checked"] == 3 and q["with_issue"] == 3 and q["validity"] == 0.0
        assert 0 < q["completeness"] < 100                                       # field rate ≠ record rate
        tasks.add_delay(s, u["ali"], late, "G01", "Parça yok", "Sipariş takibi", TODAY + timedelta(days=1))
        q2 = quality.findings(s, u["admin"])
        assert not any(x["task_id"] == late and x["code"] in ("Q01", "Q03") for x in q2["items"])


def test_report_engine_delays_and_pareto_count_a_task_once(org):
    from operix.services import reports
    eng, u, _ = org
    with session_scope(eng) as s:
        a = _new(s, u["mudur"], u["ali"], start=-9, end=-4, title="Pompa değişimi")
        b = _new(s, u["mudur"], u["ali"], start=-9, end=-3, title="Fan bakımı")
        tasks.add_delay(s, u["ali"], a, "G01", "Parça yok", "Sipariş", TODAY + timedelta(days=1))
        tasks.add_delay(s, u["ali"], a, "G03", "Tedarikçi geç", "Teyit", TODAY + timedelta(days=1))
        rep = reports.build(s, u["admin"], "delays")
        assert [r["task"] for r in rep["rows"]] == [a, b]                        # the latest first by delay
        reason = {r["task"]: r["cells"][9]["t"] for r in rep["rows"]}
        assert reason[a].startswith("G03") and reason[b] == "neden girilmedi"
        par = reports.build(s, u["admin"], "pareto")
        counts = {r["key"]: r["cells"][1]["v"] for r in par["rows"]}
        assert counts == {"G03": 1, "—": 1}                                     # G01 is replaced, never counted twice
        assert par["rows"][-1]["cells"][2]["t"] == "%100"
        heads, values = reports.excel_rows(reports.build(s, u["admin"], "owner"))
        assert heads[0] == "Personel" and isinstance(values[0][1], int)          # numbers stay numbers in Excel
        with pytest.raises(tasks.TaskError):
            reports.build(s, u["admin"], "olmayan")


def test_dashboard_periods_and_previous_period(org):
    from operix.services import analytics
    eng, u, _ = org
    with session_scope(eng) as s:
        a, b, pa, pb = analytics.period_range("prev_month", date(2026, 3, 15))
        assert (a, b, pa, pb) == (date(2026, 2, 1), date(2026, 2, 28), date(2026, 1, 4), date(2026, 1, 31))
        done = _new(s, u["mudur"], u["ali"], start=-3, end=2)
        tasks.complete_task(s, u["ali"], done, result="Bitti")
        _new(s, u["mudur"], u["ayse"], start=-1, end=20, priority="CRITICAL", title="Kritik iş")
        d = analytics.dashboard(s, u["admin"], "month")
        assert d["tiles"]["done"]["n"] == 1 and d["tiles"]["open"]["n"] == 2 and d["performance"]["finished"] == 1
        assert [g["title"] for g in d["gantt"]] == ["Kritik iş"] and d["workload"]
        assert analytics.dashboard(s, u["admin"], "all")["tiles"]["done"]["prev"] is None
        mine = analytics.dashboard(s, u["admin"], "month", owner_id=u["ayse"]["id"])
        assert mine["tiles"]["open"]["n"] == 1


# ---------------------------------------------------------------- stage 3: risks, actions, decisions, dependencies
def test_risk_levels_follow_the_qualitative_matrix_and_risks_stay(org):
    from operix.services import risks
    assert risks.level(5, 1) == "Orta" and risks.level(4, 4) == "Kritik" and risks.level(1, 5) == "Yüksek"
    assert risks.level(1, 1) == "Düşük" and risks.level(None, 3) is None
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="kategorisini"):
            risks.add_risk(s, u["ali"], tid, "Parça gecikebilir", "XX", 3, 3)
        rid = risks.add_risk(s, u["ali"], tid, "Parça gecikebilir", "SUPPLY", 5, 4, prevention="İkinci tedarikçi")
        assert "RISK" in [n["kind"] for n in tasks.notifications(s, u["mudur"])]      # critical: at once
        with pytest.raises(tasks.TaskError, match="Ne olduğunu"):
            risks.update_risk(s, u["ali"], rid, status="OCCURRED")
        risks.update_risk(s, u["ali"], rid, status="CONTROLLED", residual_probability=2, residual_impact=3)
        d = risks.task_data(s, u["ali"], tid)["risks"][0]
        assert d["level"] == "Kritik" and d["residual"] == "Orta" and d["status_label"] == "Kontrol altında"
        assert any(h["field"] == "risk" for h in tasks.get_task(s, u["ali"], tid)["history"])
        with pytest.raises(tasks.TaskError):
            risks.add_risk(s, u["emre"], tid, "Başkasının işi", "SUPPLY", 3, 3)  # cannot see / work on it
    from operix.errors import DataGuardError
    with pytest.raises(DataGuardError, match="Risk kaydı silinemez"):
        with session_scope(eng) as s:
            s.delete(s.get(risks.TaskRisk, rid))


def test_actions_are_done_then_verified_and_decisions_by_the_manager(org):
    from operix.services import risks
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="terminini"):
            risks.add_action(s, u["ali"], tid, "Teklif al", u["ali"]["id"], None)
        aid = risks.add_action(s, u["mudur"], tid, "Teklif al", u["ali"]["id"], TODAY - timedelta(days=1))
        assert "ACTION" in [n["kind"] for n in tasks.notifications(s, u["ali"])]
        assert tasks.reminders(s) >= 1 and "ACTION_LATE" in [n["kind"] for n in tasks.notifications(s, u["ali"])]
        with pytest.raises(tasks.TaskError, match="yapıldığı"):
            risks.set_action(s, u["mudur"], aid, "VERIFIED")
        risks.set_action(s, u["ali"], aid, "DONE", "Teklif geldi")
        with pytest.raises(tasks.TaskError, match="doğrular"):
            risks.set_action(s, u["ali"], aid, "VERIFIED")
        risks.set_action(s, u["mudur"], aid, "VERIFIED")
        did = risks.ask_decision(s, u["ali"], tid, "Revizyon mu, yeni parça mı?", "Birim yöneticisi")
        with pytest.raises(tasks.TaskError, match="yöneticisi"):
            risks.decide(s, u["ali"], did, "Yeni parça")
        risks.decide(s, u["mudur"], did, "Yeni parça alınacak")
        d = risks.task_data(s, u["ali"], tid)
        assert d["actions"][0]["status"] == "VERIFIED" and d["decisions"][0]["status"] == "DECIDED"


def test_dependencies_refuse_cycles_and_the_critical_path_has_floats(org):
    from operix.services import risks
    eng, u, _ = org
    with session_scope(eng) as s:
        a = _new(s, u["mudur"], u["ali"], start=0, end=4, title="Çizim")
        b = _new(s, u["mudur"], u["ali"], start=0, end=10, title="Satın alma")
        c = _new(s, u["mudur"], u["ayse"], start=0, end=2, title="Alan hazırlığı")
        z = _new(s, u["mudur"], u["ayse"], start=0, end=20, title="Montaj")
        risks.link(s, u["mudur"], a, b)
        risks.link(s, u["mudur"], b, z)
        risks.link(s, u["mudur"], c, z)
        with pytest.raises(tasks.TaskError, match="döngü"):
            risks.link(s, u["mudur"], z, a)                                    # A → B → Z → A
        with pytest.raises(tasks.TaskError, match="kendisine"):
            risks.link(s, u["mudur"], a, a)
        with pytest.raises(tasks.TaskError, match="yöneticisi"):
            risks.link(s, u["ali"], a, b)                                      # staff: not the manager
        cp = {r["id"]: r for r in risks.critical_path(s, u["admin"])["rows"]}
        assert cp[a]["critical"] and cp[b]["critical"] and cp[z]["critical"] and not cp[c]["critical"]
        assert cp[c]["float"] > 0 and cp[b]["es"] == cp[a]["ef"]
        d = risks.task_data(s, u["mudur"], z)
        assert {p["task_id"] for p in d["before"]} == {b, c} and all(p["blocking"] for p in d["before"])
        link_id = d["before"][0]["id"]
        risks.unlink(s, u["mudur"], link_id)
        assert any(h["field"] == "unlink" for h in tasks.get_task(s, u["mudur"], z)["history"])


def test_early_warnings_and_the_overview(org):
    from operix.services import risks
    eng, u, _ = org
    with session_scope(eng) as s:
        late_start = _new(s, u["mudur"], u["ali"], start=-2, end=5, title="Başlamadı")
        crit = _new(s, u["mudur"], u["ayse"], start=1, end=9, priority="CRITICAL", title="Kritik bekleyen")
        rev = _new(s, u["mudur"], u["ali"], start=0, end=6, title="Revize")
        for n in (8, 12):
            tasks.update_task(s, u["mudur"], rev, plan_end=TODAY + timedelta(days=n), reason="Kapsam")
        risks.add_risk(s, u["mudur"], crit, "Duruş kayabilir", "PRODUCTION", 4, 4)
        o = risks.overview(s, u["mudur"])
        codes = {(w["code"], w["task_id"]) for w in o["warnings"]}
        assert {("W1", late_start), ("W4", rev), ("W5", crit)} <= codes
        assert o["counts"]["critical"] == 1 and o["counts"]["no_action"] == 1 and sum(map(sum, o["matrix"])) == 1
        assert risks.overview(s, u["emre"])["risks"] == []                      # another unit: nothing visible


# ---------------------------------------------------------------- stage 4: flow, bottlenecks, closing quality
def test_flow_bottlenecks_and_closing_quality(org):
    from operix.services import reports
    eng, u, _ = org
    with session_scope(eng) as s:
        a = _new(s, u["mudur"], u["ali"], start=-3, end=4)
        tasks.start_task(s, u["ali"], a, TODAY - timedelta(days=2), late=SLOW)
        tasks.hold_task(s, u["ali"], a, "Parça bekleniyor", "Tedarikçi")
        b = _new(s, u["mudur"], u["ayse"], start=-3, end=4, title="Biten iş")
        tasks.complete_task(s, u["ayse"], b, result="Bitti", solution="TEMPORARY")
        tasks.approve_task(s, u["mudur"], b)
        tasks.reopen_task(s, u["mudur"], b, "Kalıcı çözüm gerekiyor")
        flow = reports.build(s, u["admin"], "flow")
        now = {r["key"]: r["cells"][1]["v"] for r in flow["rows"]}
        assert now["Bekleme (engel)"] == 1 and len(flow["cfd"]["labels"]) == 12
        assert sum(v[-1] for _, v in flow["cfd"]["bands"]) == 2                  # both tasks open at week end
        f = flow["flow"]                                    # the stages in the order of the flow, the bottleneck
        assert [x["key"] for x in f["stages"]][:3] == ["Plan onayı", "Başlama", "Kapanış onayı"]
        assert {x["lane"] for x in f["stages"][3:]} == {"side"} and f["bottleneck"] == "Bekleme (engel)"
        assert f["verdict"].startswith("Darboğaz: Bekleme (engel)") and f["verdict"] not in flow["note"]
        assert len(f["weeks"]["arrived"]) == len(f["weeks"]["finished"]) == 12 and sum(f["weeks"]["arrived"]) == 2
        assert sum(f["weeks"]["finished"]) == 0 and f["wip"] == 2 and f["lead_n"] == 0     # reopened: not finished
        assert [x["label"] for x in reports.kpi_tiles(flow)] == ["Haftalık bitiş", "Teslim süresi", "Darboğaz",
                                                                 "Süreçteki iş"]
        assert reports._p85([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) == 9.0 and reports._p85([]) is None
        closing = {r["key"]: r["cells"][1] for r in reports.build(s, u["admin"], "closing")["rows"]}
        assert closing["Yeniden açılan iş"]["v"] == 1 and closing["Yeniden açılma oranı"]["t"] == "%100"
        assert closing["Son 4 hafta: yeni iş"]["v"] == 2
        later = _new(s, u["mudur"], u["ali"], start=5, end=9, title="Gelecek hafta")   # not due: nobody waits
        starts = {x["key"]: x for x in reports.build(s, u["admin"], "flow")["flow"]["stages"]}["Başlama"]
        assert starts["now"] == 0 and later


# ---------------------------------------------------------------- support staff, more requests, evidence, report files
def test_support_staff_see_and_help_but_the_task_stays_the_owners(org):
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"])
        with pytest.raises(tasks.TaskError, match="görme yetkiniz"):
            tasks.get_task(s, u["ayse"], tid)
        with pytest.raises(tasks.TaskError, match="yöneticisi"):
            tasks.add_supporter(s, u["ali"], tid, u["ayse"]["id"])
        tasks.add_supporter(s, u["mudur"], tid, u["ayse"]["id"])
        assert "SUPPORT" in [n["kind"] for n in tasks.notifications(s, u["ayse"])]
        d = tasks.get_task(s, u["ayse"], tid)
        assert [x["name"] for x in d["supporters"]] == ["Ayse"] and d["can"]["comment"] and d["can"]["attach"]
        assert not d["can"]["complete"] and not d["can"]["start"]
        tasks.add_comment(s, u["ayse"], tid, "Pompayı ben söktüm")
        tasks.add_file(s, u["ayse"], tid, "foto.jpg", data=b"\xff\xd8\xff" + b"0" * 20)
        assert tid in [r["id"] for r in tasks.list_tasks(s, u["ayse"], view="all")]
        assert tasks.my_panel(s, u["ayse"])["mine"] == []                     # never counted as her task
        tasks.remove_supporter(s, u["mudur"], tid, u["ayse"]["id"])
        with pytest.raises(tasks.TaskError):
            tasks.get_task(s, u["ayse"], tid)


def test_more_request_kinds(org):
    from operix.services import risks
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-1, end=5)
        for kind, value in (("SUPPORT", str(u["ayse"]["id"])), ("PRIORITY", "CRITICAL"), ("PART", "6205 rulman")):
            rid = tasks.request_change(s, u["ali"], tid, kind, value, "Gerekli")
            tasks.decide_request(s, u["mudur"], rid, True)
        t = s.get(Task, tid)
        assert t.priority == "CRITICAL" and [x["name"] for x in tasks.get_task(s, u["mudur"], tid)["supporters"]] == ["Ayse"]
        assert any("Yedek parça" in a["text"] for a in risks.task_data(s, u["mudur"], tid)["actions"])
        with pytest.raises(tasks.TaskError, match="Ne gerektiğini"):
            tasks.request_change(s, u["ali"], tid, "SERVICE", "", "Servis lazım")
        rid = tasks.request_change(s, u["ali"], tid, "CANCEL", "", "İhtiyaç kalmadı")
        tasks.decide_request(s, u["mudur"], rid, True)
        assert s.get(Task, tid).status == tasks.CANCELLED


def test_closing_evidence_rule(org):
    from operix.db import set_setting
    eng, u, _ = org
    with session_scope(eng) as s:
        set_setting(s, "evidence_rule", "critical")
        crit = _new(s, u["mudur"], u["ali"], priority="CRITICAL", title="Kritik iş")
        normal = _new(s, u["mudur"], u["ali"], title="Normal iş")
        osh = _new(s, u["mudur"], u["ali"], title="Yangın tüpü", category="İş güvenliği")
        tasks.complete_task(s, u["ali"], normal, result="Bitti")                # not needed here
        for tid in (crit, osh):
            with pytest.raises(tasks.TaskError, match="kanıt"):
                tasks.complete_task(s, u["ali"], tid, result="Bitti")
        tasks.add_file(s, u["ali"], crit, "foto.jpg", data=b"\xff\xd8\xff" + b"0" * 20)
        tasks.complete_task(s, u["ali"], crit, result="Bitti")


def test_report_files_csv_pdf_and_saved_versions(org):
    from operix.services import report_files, reports
    eng, u, _ = org
    with session_scope(eng) as s:
        _new(s, u["mudur"], u["ali"], title='=HYPERLINK("x") deneme')
        rep = reports.build(s, u["admin"], "owner")
        data = report_files.csv_bytes(reports.build(s, u["admin"], "quality"))
        assert data.startswith(b"\xef\xbb\xbf") and b"'=HYPERLINK" in data   # UTF-8 BOM; never a formula
        pdf = report_files.pdf_bytes(rep)
        assert pdf.startswith(b"%PDF") and len(pdf) > 1000
        import re                                          # a readable file: every xref offset points at its object
        offs = [int(m) for m in re.findall(rb"(\d{10}) 00000 n", pdf)]
        assert offs and all(pdf[o:].startswith(f"{n} 0 obj".encode()) for n, o in enumerate(offs, 1))
        assert b"/Gbreve /gbreve /Idotaccent /dotlessi /Scedilla /scedilla" in pdf
        assert report_files._pdf_text("İş (ağ)") == bytes([130, 133]) + rb" \(a" + bytes([129]) + rb"\)"
        with authz.acting("STAFF", "ali"), pytest.raises(report_files.ReportFileError):
            report_files.save_version(s, u["ali"], "owner")
        sid = report_files.save_version(s, u["mudur"], "owner")
        assert [v["id"] for v in report_files.versions(s, u["mudur"])] == [sid]
        assert [v["id"] for v in report_files.versions(s, u["admin"])] == [sid]   # administrators see all
        assert [v["id"] for v in report_files.versions(s, u["umudur"])] == [sid]   # every manager sees them
        v = report_files.version(s, u["mudur"], sid)
        assert v["rows"] == rep["rows"] and v["saved"]["id"] == sid and v["meta"]["formula_version"] == reports.FORMULA_VERSION
    from operix.errors import DataGuardError
    from operix.models import ReportSnapshot
    with pytest.raises(DataGuardError, match="Kayıtlı rapor"):
        with session_scope(eng) as s:
            s.get(ReportSnapshot, sid).title = "Değiştirildi"


def test_report_period_unit_and_printable_document(org):
    """A report can be of one period (the tasks alive in it: opened, worked on or finished then) and of one unit;
    every output says which. The printable document (preview / print) carries the same rows, data escaped."""
    from operix.services import report_files, reports
    eng, u, _ = org
    with session_scope(eng) as s:
        _new(s, u["mudur"], u["ali"], start=-6, end=-2, title="Kompresör <b>bakımı</b>")
        _new(s, u["umudur"], u["emre"], start=3, end=9, title="Gelecek iş")
        allr = reports.build(s, u["admin"], "delays")
        assert reports.scope(allr) == "" and allr["about"] and allr["meta"]["period"] == "all"
        bakim = next(i for i, n in departments.names(s) if n == "Bakım")
        one = reports.build(s, u["admin"], "owner", "month", bakim)
        assert one["meta"]["department"] == "Bakım" and one["meta"]["tasks"] == 1      # only Bakım's task
        assert "Bu ay (" in reports.scope(one) and "Birim: Bakım" in reports.scope(one)
        with pytest.raises(tasks.TaskError, match="dönem"):
            reports.build(s, u["admin"], "owner", "decade")
        row = lambda **k: {"created_at": None, "plan_start": None, "actual_start": None, "actual_end": None,
                           "status": tasks.IN_PROGRESS, "updated_at": None} | k
        start, end = TODAY - timedelta(days=30), TODAY - timedelta(days=20)
        assert reports.in_period(row(plan_start=TODAY - timedelta(days=40)), start, end)          # open: still alive
        assert not reports.in_period(row(plan_start=TODAY - timedelta(days=40), status=tasks.DONE,
                                         actual_end=TODAY - timedelta(days=35)), start, end)     # done before
        assert not reports.in_period(row(plan_start=TODAY), start, end)                          # began after
        assert [x["label"] for x in reports.kpi_tiles(allr)][0] == "Tamamlanma oranı"
        doc = report_files.html_doc(one)
        assert "<p class='h1'>Personel</p>" in doc and ">Bakım</p>" in doc and "Ali" in doc         # the unit box
        late = report_files.html_doc(reports.build(s, u["admin"], "delays"), web=True)
        assert "Kompresör &lt;b&gt;bakımı&lt;/b&gt;" in late and "<b>bakımı" not in late    # data never markup
        assert "/print.js" in late and "id='print'" in late
        assert "size: A4 portrait" in late and "counter(pages)" in late
        assert "DÖNEM" in doc and "BİRİM" in doc                                  # Turkish capitals: İ, not I
        assert b"/MediaBox [0 0 595 842]" in report_files.pdf_bytes(one)
        sections = report_files._detail_tables(one)
        assert len(sections) == 2 and all(heads[0] == one["heads"][0] for heads, _ in sections)
        assert {h["t"] for heads, _ in sections for h in heads} == {h["t"] for h in one["heads"]}
        fl = reports.build(s, u["admin"], "flow")
        fdoc = report_files.html_doc(fl)
        assert all(x in fdoc for x in ("Aşamalar", "Ana akış", "Haftalık akış", "Aşama ayrıntısı", "Darboğaz: "))
        fsid = report_files.save_version(s, u["admin"], "flow")                   # a saved flow: dates as text
        fv = report_files.version(s, u["admin"], fsid)
        assert "Haftalık akış" in report_files.html_doc(fv) and report_files.pdf_bytes(fv).startswith(b"%PDF")
        assert b"Kapsam: Bu ay" in report_files.pdf_bytes(one)
        sid = report_files.save_version(s, u["admin"], "owner", "month", bakim)
        v = report_files.version(s, u["admin"], sid)
        assert v["meta"]["department"] == "Bakım" and reports.scope(v) == reports.scope(one)
        assert "Birim: Bakım" in next(x["title"] for x in report_files.versions(s, u["admin"]) if x["id"] == sid)


def test_every_slip_needs_its_reason(org):
    """A late start, a missed follow-up target, a passed deadline and a late finish each need their reason; they are
    kept apart (stage), so a late start never explains a late finish."""
    eng, u, _ = org
    with session_scope(eng) as s:
        tid = _new(s, u["mudur"], u["ali"], start=-6, end=-1)
        cal = tasks.View(s).cal
        if cal.between(TODAY - timedelta(days=6), TODAY) > 0:
            with pytest.raises(tasks.TaskError, match="geç başlamanın nedenini"):
                tasks.start_task(s, u["ali"], tid)
        tasks.start_task(s, u["ali"], tid, late={"reason": "G07", "note": "Önceki iş uzadı"})
        with pytest.raises(tasks.TaskError, match="Termin .* geçti: önce nedenini"):
            tasks.set_progress(s, u["ali"], tid, 30)
        with pytest.raises(tasks.TaskError, match="sıradaki adımı ve takip tarihini"):
            tasks.set_progress(s, u["ali"], tid, 30, late={"reason": "G01", "note": "Parça yok"})
        tasks.set_progress(s, u["ali"], tid, 30, late={"reason": "G01", "note": "Parça yok"},
                           next_action="Parça gelince montaj", follow_up=TODAY + timedelta(days=1))
        tasks.set_progress(s, u["ali"], tid, 40)                         # explained: no question again
        t = s.get(Task, tid)
        t.follow_up = TODAY - timedelta(days=1)                         # the follow-up target passes
        assert tasks.get_task(s, u["ali"], tid)["target_missing"]
        with pytest.raises(tasks.TaskError, match="Takip tarihi .* geçti: önce nedenini"):
            tasks.update_follow_up(s, u["ali"], tid, "Montaj", TODAY + timedelta(days=2))
        tasks.update_follow_up(s, u["ali"], tid, "Montaj", TODAY + timedelta(days=2),
                               late={"reason": "G03", "note": "Tedarikçi gecikti"})
        stages = [d.stage for d in s.scalars(select(TaskDelay).where(TaskDelay.task_id == tid).order_by(TaskDelay.id))]
        assert stages[-2:] == ["DUE", "TARGET"] and set(stages) <= {"START", "DUE", "TARGET"}
        assert tasks.complete_task(s, u["ali"], tid, result="Yapıldı, kontrol edildi") == tasks.WAITING  # DUE explains it
        rep = reports.build(s, u["mudur"], "slips")
        kinds = {r["cells"][3]["t"] for r in rep["rows"]}
        assert "Takip hedefi kaçtı" in kinds and rep["heads"][0]["t"] == "No"
        pareto = reports.build(s, u["mudur"], "pareto")
        assert [r["key"] for r in pareto["rows"]] == ["G01"]                 # only deadline reasons count there
    with session_scope(eng) as s:
        with pytest.raises(Exception, match="değiştirilemez"):           # the stage is fixed like the rest
            s.execute(text("UPDATE task_delay SET stage = 'DUE' WHERE stage = 'TARGET'"))


def _kinds(s, user_id, tid):
    return {n.kind for n in s.scalars(select(Notification).where(Notification.user_id == user_id,
                                                                 Notification.task_id == tid))}


def test_the_workflow_leaves_no_loose_ends(org):
    """Every step tells the person it concerns, and nothing stays open after the work ends: a reopened task gets a
    deadline of its own and reaches its owner, a resumed task reaches the other side, a changed deadline / owner
    reaches the owner(s), requests end with the work, a cancelled task's actions end with it."""
    from operix.models import TaskAction, TaskRequest, TaskSupport
    from operix.services import risks
    eng, u, _ = org
    ali, ayse, mudur = u["ali"], u["ayse"], u["mudur"]
    with session_scope(eng) as s:
        # reopening after the deadline passed: a new deadline, the owner is told, no reason asked for the rework
        tid = _new(s, mudur, ali, start=-8, end=-4)
        tasks.start_task(s, ali, tid, TODAY - timedelta(days=8))
        tasks.complete_task(s, ali, tid, TODAY - timedelta(days=5), result="Yapıldı, kontrol edildi")
        tasks.approve_task(s, mudur, tid)
        with pytest.raises(tasks.TaskError, match="yeni termin girin"):
            tasks.reopen_task(s, mudur, tid, "Arıza tekrarladı")
        with pytest.raises(tasks.TaskError, match="geçmiş bir gün olamaz"):
            tasks.reopen_task(s, mudur, tid, "Arıza tekrarladı", plan_end=TODAY - timedelta(days=1))
        tasks.reopen_task(s, mudur, tid, "Arıza tekrarladı", plan_end=TODAY + timedelta(days=3))
        t = s.get(Task, tid)
        assert t.status == tasks.IN_PROGRESS and t.plan_end == TODAY + timedelta(days=3)
        assert t.first_due == TODAY - timedelta(days=4)                    # the first deadline never moves
        assert "REOPENED" in _kinds(s, ali["id"], tid)
        tasks.set_progress(s, ali, tid, 50)                               # the new deadline is ahead: no question
        # a task cancelled before it started comes back planned, not started
        tid2 = _new(s, mudur, ali, start=2, end=6)
        tasks.cancel_task(s, mudur, tid2, "Gerek kalmadı")
        tasks.reopen_task(s, mudur, tid2, "Yine gerekli")
        t2 = s.get(Task, tid2)
        assert t2.status == tasks.PLANNED and t2.actual_start is None and t2.progress == 0
        # resuming: a suspension lifted reaches the owner, a hold ended reaches the managers
        tasks.suspend_task(s, mudur, tid, "Üretim önceliği")
        tasks.resume_task(s, mudur, tid, "Üretim izin verdi")
        assert "RESUMED" in _kinds(s, ali["id"], tid)
        with pytest.raises(tasks.TaskError, match="Takip tarihi geçmiş"):
            tasks.hold_task(s, ali, tid, "Parça bekleniyor", "Tedarikçi", TODAY - timedelta(days=1))
        tasks.hold_task(s, ali, tid, "Parça bekleniyor", "Tedarikçi", TODAY + timedelta(days=2))
        tasks.resume_task(s, ali, tid, "Parça geldi")
        assert "RESUMED" in _kinds(s, mudur["id"], tid)
        # a deadline the manager changes reaches the owner; a handover reaches the old owner too, and a support
        # person who becomes the owner is no longer a support person
        tasks.update_task(s, mudur, tid, reason="Kapsam büyüdü", plan_end=TODAY + timedelta(days=5))
        assert "DUE_CHANGED" in _kinds(s, ali["id"], tid)
        tasks.add_supporter(s, mudur, tid, ayse["id"])
        tasks.update_task(s, mudur, tid, owner_id=ayse["id"])
        assert "UNASSIGNED" in _kinds(s, ali["id"], tid) and "ASSIGNED" in _kinds(s, ayse["id"], tid)
        assert s.scalar(select(TaskSupport.id).where(TaskSupport.task_id == tid)) is None
        # requests end with the work
        r = tasks.request_change(s, ayse, tid, "DUE", (TODAY + timedelta(days=9)).isoformat(), "Parça geç gelecek")
        tasks.complete_task(s, ayse, tid, result="Yapıldı, kontrol edildi", delay={"reason": "G09", "note": "Tekrar"})
        req = s.get(TaskRequest, r)
        assert req.status == "REJECTED" and req.decision_note == "İş tamamlandı; talep geçersiz"
        # a cancelled task's open actions end with it and leave the risk page
        tid3 = _new(s, mudur, ali, start=-1, end=4)
        risks.add_risk(s, mudur, tid3, "Duruş", "PRODUCTION", 4, 4, "Hat durur")
        a = risks.add_action(s, mudur, tid3, "Yedek hat hazırla", ali["id"], TODAY - timedelta(days=1))
        risks.ask_decision(s, mudur, tid3, "Hafta sonu çalışılsın mı?", "Müdür", TODAY - timedelta(days=1))
        tasks.cancel_task(s, mudur, tid3, "Plan değişti")
        assert s.get(TaskAction, a).status == "CANCELLED"
        page = risks.overview(s, mudur)
        assert all(x["task_id"] != tid3 for x in page["risks"] + page["actions"] + page["decisions"])
    with session_scope(eng) as s:
        assert tasks.integrity(s) == []


def test_my_panel_tells_each_role_what_to_do(org, monkeypatch, tmp_path):
    """'Yapmanız gerekenler': the owner is told to give the missing reason, the manager to approve and decide, the
    administrator also what the setup still needs; every item says what to do and where."""
    from operix.services import todo
    eng, u, _ = org
    monkeypatch.setattr(todo, "last_backup", lambda: None)
    with session_scope(eng) as s:
        late = _new(s, u["mudur"], u["ali"], start=-6, end=-2)
        tasks.start_task(s, u["ali"], late, TODAY - timedelta(days=6))
        done = _new(s, u["mudur"], u["ali"], start=-1, end=3, title="Pano kontrolü")
        tasks.complete_task(s, u["ali"], done, result="Yapıldı, kontrol edildi")
        tasks.request_change(s, u["ali"], late, "PART", "Rulman 6204", "Stokta yok")
        keys = lambda who: {x["key"]: x for x in todo.todo(s, who)}
        mine = keys(u["ali"])
        assert mine["reason"]["count"] == 1 and mine["reason"]["page"] == "tasks" and mine["reason"]["hint"]
        mgr = keys(u["mudur"])
        assert mgr["closing"]["count"] == 1 and mgr["requests"]["count"] == 1 and mgr["team_reason"]["count"] == 1
        assert "reason" not in mgr and not {"units", "backup", "holidays"} & set(mgr)      # setup: the admin's
        adm = keys(u["admin"])
        assert {"backup", "holidays", "mail"} <= set(adm) and adm["backup"]["params"] == {"section": "data"}
        assert todo.todo(s, u["emre"]) == []                     # nothing waits for him


def test_engineer_assignment_revocation_and_closed_correction(org):
    from operix.errors import DomainError
    from operix.services import engineer_areas
    eng, users, depts = org
    admin, ali = users["admin"], users["ali"]
    with session_scope(eng) as s:
        picklists.canonical(s, picklists.PLACE, "Hat A")
        picklists.canonical(s, picklists.MACHINE, "Pres A")
        with pytest.raises(DomainError):
            engineer_areas.change(s, users["mudur"], ali["id"], "Hat A", "Pres A")
        engineer_areas.change(s, admin, ali["id"], "Hat A", "Pres A")
        assert engineer_areas.available(s, ali["id"]) == {ali["id"]: {"Hat A": ["Pres A"]}}
        for owner, place, machine in ((ali, "Hat B", ""), (ali, "Hat A", "Pres B"), (admin, "", "")):
            with pytest.raises(DomainError):
                _new(s, admin, owner, place=place, machine=machine, engineer_form=True)
        tid = _new(s, admin, ali, place="Hat A", machine="Pres A", engineer_form=True)
        assert s.get(Task, tid).department_id == depts["bakim"]
        engineer_areas.change(s, admin, ali["id"], "Hat A", "Pres A", active=False)
        with pytest.raises(DomainError):
            _new(s, admin, ali, place="Hat A", machine="Pres A", engineer_form=True)
        tasks.cancel_task(s, admin, tid, "Proje durduruldu")
        with pytest.raises(DomainError):
            tasks.update_task(s, admin, tid, title="Düzeltilmiş kayıt")
        tasks.update_task(s, admin, tid, title="Düzeltilmiş kayıt", reason="Başlık yanlış girilmiş", engineer_form=True)
    with session_scope(eng) as s:
        record = s.get(Task, tid)
        assert (record.title, record.status, record.machine) == ("Düzeltilmiş kayıt", tasks.CANCELLED, "Pres A")
        log = s.scalar(select(TaskLog).where(TaskLog.task_id == tid, TaskLog.field == "correction"))
        assert (log.username, log.new) == ("admin", "Başlık yanlış girilmiş")


def test_task_areas_inherit_unit_lines_and_machines(org):
    from operix.services import engineer_areas

    eng, users, depts = org
    with session_scope(eng) as s:
        _new(s, users["admin"], users["ayse"], department_id=depts["bakim"], place="Hat A", machine="Pres A")
        _new(s, users["admin"], users["emre"], department_id=depts["uretim"], place="Hat B", machine="Pres B")
        picklists.link_place(s, "Hat A", depts["uretim"], True)
        _new(s, users["admin"], users["emre"], department_id=depts["uretim"], place="Hat A", machine="Pres C")
        uid = users["ali"]["id"]
        assert engineer_areas.task_areas(s, uid) == {uid: {"Hat A": ["Pres A"]}}
        tid = _new(s, users["mudur"], users["ali"], place="Hat A", machine="Pres A", engineer_form=True)
        assert s.get(Task, tid).department_id == depts["bakim"]
