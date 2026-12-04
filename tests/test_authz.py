"""Service-layer authorisation: role × operation matrix, completeness check, row-level task rules even when the UI is
bypassed, and the UI context carries the signed-in user's role."""
import ast
import inspect
from datetime import date
from pathlib import Path

import pytest
from sqlalchemy import func, select

from operix import authz
from operix.config import PERMISSIONS, ROLES, can
from operix.db import init_db, make_engine, session_scope
from operix.errors import DomainError
from operix.models import Task
from operix.services import auth, departments, picklists, report_files, tasks

ROOT = Path(__file__).resolve().parents[1]


def test_matrix_every_guarded_function_every_role():
    """A role without permission is rejected by every protected function — without touching the database (s=None)."""
    mods = {"auth": auth, "picklists": picklists, "departments": departments, "report_files": report_files}
    assert len(authz.REGISTRY) >= 14
    checked = 0
    for name, perm in authz.REGISTRY.items():
        assert perm in PERMISSIONS, name
        mod, fn = name.split(".")
        f = getattr(mods[mod], fn)
        nargs = len([p for p in inspect.signature(f).parameters.values()
                     if p.default is inspect.Parameter.empty and p.kind == p.POSITIONAL_OR_KEYWORD])
        for role in ROLES:
            if can(role, perm):
                continue
            with authz.acting(role, "x"), pytest.raises(DomainError, match="Yetkiniz yok"):
                f(*([None] * nargs))
            checked += 1
    assert checked > 20                          # three roles since top management joined the unit manager
    with authz.acting("STAFF", "p"):                          # staff: no management function at all
        assert not any(authz.allowed(p) for p in set(authz.REGISTRY.values()))


def test_every_writing_task_function_checks_the_actor():
    """Every public writing function of tasks.py reads the acting user from the database first (tasks.actor) — this
    catches a new function that forgot the row-level check."""
    tree = ast.parse((ROOT / "operix" / "services" / "tasks.py").read_text(encoding="utf-8"))
    readonly = {"today", "rate", "facts", "to_dict", "due_soon_days", "reminders", "notify", "manages", "works", "does", "importing", "sees",
                "actions", "actor", "integrity", "bar_style"}
    missing = []
    for n in tree.body:
        if not isinstance(n, ast.FunctionDef) or n.name.startswith("_") or n.name in readonly:
            continue
        calls = {c.func.id for c in ast.walk(n) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
        if "actor" not in calls and not calls & {"list_tasks"}:
            missing.append(n.name)
    assert missing == [], f"kullanıcıyı denetlemeyen fonksiyonlar: {missing}"


@pytest.fixture
def eng(tmp_path):
    e = make_engine(f"sqlite:///{tmp_path / 'a.db'}")
    init_db(e)
    with session_scope(e) as s:                                # setup: system job (no role)
        a = auth.create_user(s, "admin", "Yönetici", "ADMIN", "Parola1234")
        s.flush()
        d = departments.create(s, "Bakım")
        p = auth.create_user(s, "ali", "Ali", "STAFF", "Parola1234", department_id=d)
        top = auth.create_user(s, "top", "Yönetim", "DEPT_MANAGER", "Parola1234")
        s.flush()
        tid = tasks.create_task(s, auth.user_dict(a), title="Kompresör bakımı", department_id=d, owner_id=p.id,
                                plan_end=date.today())
        users = {u.username: auth.user_dict(u) for u in (a, p, top)}
    yield e, users, tid
    e.dispose()


def _tasks(e):
    with session_scope(e) as s:
        return s.scalar(select(func.count()).select_from(Task))


def test_real_flows_by_role(eng):
    e, u, tid = eng
    n0 = _tasks(e)
    with authz.acting("STAFF", "ali"):
        for call in (lambda s: auth.create_user(s, "veli", "V", "STAFF", "Parola1234"),
                     lambda s: departments.create(s, "Kalite"),
                     lambda s: picklists.add(s, picklists.CATEGORY, "Boya")):
            with pytest.raises(DomainError, match="Yetkiniz yok"):
                with session_scope(e) as s:
                    call(s)
        with session_scope(e) as s:                            # his own task: only a proposal
            own = tasks.create_task(s, u["ali"], title="Kendi işim", plan_end=date.today())
            assert s.get(Task, own).status == tasks.PROPOSED
            with pytest.raises(tasks.TaskError, match="onaylama yetkiniz"):
                tasks.approve_plan(s, u["ali"], own)
        with session_scope(e) as s:                            # and works on his own task
            tasks.start_task(s, u["ali"], tid)
    assert _tasks(e) == n0 + 1
    with authz.acting("DEPT_MANAGER", "mudur"), pytest.raises(DomainError, match="Yetkiniz yok"):
        with session_scope(e) as s:
            auth.create_user(s, "veli", "V", "STAFF", "Parola1234")   # users: administrator only


def test_a_forged_user_dict_gives_no_rights(eng):
    """The services read the user from the database: a dict that claims ADMIN for a staff account changes nothing."""
    e, u, tid = eng
    forged = dict(u["ali"], role="ADMIN")
    with session_scope(e) as s:
        fake = tasks.create_task(s, forged, title="Sahte yönetici işi", plan_end=date.today(), owner_id=u["top"]["id"])
        assert s.get(Task, fake).status == tasks.PROPOSED                 # a staff member's proposal, nothing more
        assert s.get(Task, fake).owner_id == u["ali"]["id"]
        with pytest.raises(tasks.TaskError, match="iptal etme yetkiniz"):
            tasks.cancel_task(s, forged, tid, "deneme")
        with pytest.raises(tasks.TaskError, match="Oturum geçersiz"):
            tasks.list_tasks(s, {"id": 999})


def test_ui_context_carries_role(eng):
    """The UI session (ctx.scope) carries the signed-in user's role: even if a button were reachable, the service
    rejects the operation and nothing is written."""
    from PyQt6.QtWidgets import QApplication
    from operix.ui.base import Context
    QApplication.instance() or QApplication([])
    e, u, _tid = eng
    ctx = Context(e, u["top"])                                 # a manager: no unit management
    with pytest.raises(DomainError, match="Yetkiniz yok"):
        with ctx.scope() as s:
            departments.create(s, "Kalite")
    assert authz.actor() is None                               # the role context is cleared when the block ends
    with pytest.raises(DomainError, match="Yetkiniz yok"):
        with ctx.scope() as s:
            auth.create_user(s, "x.y", "X Y", "STAFF", "Parola1234")      # users: the administrator only


def test_top_management_becomes_the_unit_manager(tmp_path):
    """Schema 8: top management and the unit manager are one role. An old top management account becomes a unit
    manager without a unit: sees and manages every unit; the step can run twice."""
    from operix.db import _migrate_8
    from operix.models import User
    from operix.services import tasks
    e = make_engine(f"sqlite:///{(tmp_path / 'm.db').as_posix()}")
    init_db(e)
    with session_scope(e) as s:
        auth.create_user(s, "eski", "Eski Yönetim", "STAFF", "Parola1234")
    with e.begin() as c:
        c.exec_driver_sql("UPDATE app_user SET role = 'MANAGEMENT' WHERE username = 'eski'")
    _migrate_8(e)
    _migrate_8(e)
    with session_scope(e) as s:
        u = s.scalar(select(User).where(User.username == "eski"))
        assert u.role == "DEPT_MANAGER" and u.department_id is None
        assert "MANAGEMENT" not in ROLES and can("MANAGEMENT", "audit") and can("DEPT_MANAGER", "task_all")
        assert tasks.manages(u, type("T", (), {"department_id": 99, "created_by": "x"})())
    e.dispose()
