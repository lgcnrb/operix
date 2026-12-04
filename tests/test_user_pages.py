"""The administrator chooses each user's pages; the menus (desktop and web) follow, always within the role."""
from sqlalchemy import select

from operix import authz
from operix.db import init_db, make_engine, session_scope
from operix.models import User
from operix.navigation import hosted_for, pages_for, start_page
from operix.services import auth, web_pages


def test_admin_chooses_pages_and_menus_follow(tmp_path):
    eng = make_engine(f"sqlite:///{tmp_path / 'u.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        auth.create_user(s, "ali", "Ali", "DEPT_MANAGER", "parola1234")
        uid = s.scalar(select(User.id).where(User.username == "ali"))
        u = auth.user_dict(s.get(User, uid))
        assert pages_for(u) == ["home", "dashboard", "tasks", "calendar", "risks", "reports", "audit_log", "picklists"]   # role default
        with authz.acting("ADMIN", "admin"):
            auth.set_user_pages(s, uid, ["tasks", "picklists", "users"], "admin")   # users: role may not → dropped
        u = auth.user_dict(s.get(User, uid))
        assert pages_for(u) == ["home", "tasks", "picklists"]                        # Panelim always open
        assert [n["key"] for n in web_pages.nav(u)] == ["home", "tasks", "picklists"]
        with authz.acting("ADMIN", "admin"):
            auth.set_user_pages(s, uid, None, "admin")
        assert pages_for(auth.user_dict(s.get(User, uid)))[-1] == "picklists"
    assert pages_for({"role": "ADMIN", "pages": ["tasks"]})[-1] == "web_admin"   # administrators see everything
    eng.dispose()


def test_staff_menu_is_short():
    assert pages_for({"role": "STAFF", "pages": None}) == ["home", "tasks", "calendar", "risks"]   # no management dashboard
    assert start_page({"role": "STAFF", "pages": None}) == "home"
    assert start_page({"role": "DEPT_MANAGER", "pages": None}) == "home"
    assert start_page({"role": "MANAGEMENT", "pages": None}) == "home"         # old top management: now a manager
    assert "audit_log" in pages_for({"role": "DEPT_MANAGER", "pages": None})


def test_pages_inside_other_pages_only_when_both_are_open():
    """Audit log inside Users, Web server inside Settings — only when the user can open both; otherwise the page stays
    in the menu (or is not offered at all)."""
    admin = hosted_for({"role": "ADMIN", "pages": None})
    assert set(admin) == {"audit_log", "web_admin"}
    management = hosted_for({"role": "DEPT_MANAGER", "pages": None})
    assert management == {}                                           # no Users page: Audit log in the menu
    assert [n["key"] for n in web_pages.nav({"role": "DEPT_MANAGER", "pages": None})].count("audit_log") == 1
    assert web_pages.hosted({"role": "ADMIN", "pages": None})["audit_log"] == "#/users/audit"
