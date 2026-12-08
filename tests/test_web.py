"""Built-in web server: HTTPS on the LAN, the app's users with per-user web access, the same task rules as the desktop
(who sees / manages / works on a task), CSRF guard, access log, sessions, attachments."""
import base64
import json
import ssl
import urllib.error
import urllib.request
from datetime import date, timedelta
from http.cookiejar import CookieJar

import pytest
from sqlalchemy import select

from operix.db import init_db, make_engine, session_scope
from operix.models import Task, User
from operix.services import auth, departments, tasks

PW = "parola1234"


@pytest.fixture
def web(tmp_path, monkeypatch):
    from operix.web.server import WebServer
    import operix.services.tasks as tmod
    monkeypatch.setattr(tmod, "FILES_DIR", tmp_path / "files")
    eng = make_engine(f"sqlite:///{tmp_path / 'w.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        admin = auth.create_user(s, "admin", "Yönetici", "ADMIN", "admin12345")
        s.flush()
        d1, d2 = departments.create(s, "Bakım"), departments.create(s, "Üretim")
        mgr = auth.create_user(s, "mudur", "Ayşe Müdür", "DEPT_MANAGER", PW, web_access=True, department_id=d1)
        ali = auth.create_user(s, "ali", "Ali Personel", "STAFF", PW, web_access=True, department_id=d1)
        veli = auth.create_user(s, "veli", "Veli", "STAFF", PW, department_id=d2)                   # no web access
        auth.create_user(s, "top", "Üst Yönetim", "DEPT_MANAGER", PW, web_access=True)
        s.flush()
        departments.update(s, d1, "Bakım", mgr.id)
        aid, vid = ali.id, veli.id
        a = auth.user_dict(admin)
        t_bakim = tasks.create_task(s, auth.user_dict(mgr), title="Kompresör bakımı", owner_id=ali.id,
                                    plan_start=date.today() - timedelta(days=5), plan_end=date.today() - timedelta(days=1))
        t_uretim = tasks.create_task(s, a, title="Hat 2 düzenleme", department_id=d2,
                                     plan_end=date.today() + timedelta(days=10))
    changes = []
    srv = WebServer(eng, tmp_path / "data", port=0, host="127.0.0.1", on_change=lambda: changes.append(1))
    srv.start()
    yield srv, eng, {"bakim": t_bakim, "uretim": t_uretim, "d1": d1, "d2": d2, "ali": aid, "veli": vid}, changes
    srv.stop()
    eng.dispose()


class Client:
    def __init__(self, srv):
        self.base = f"https://127.0.0.1:{srv.port}"
        ctx = ssl.create_default_context()
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE                # self-signed (as on a phone)
        self.op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx),
                                              urllib.request.HTTPCookieProcessor(CookieJar()))

    def req(self, path, data=None, headers=None, raw=False):
        hdr = {"Content-Type": "application/json", "X-OPERIX": "1"} if data is not None else {}
        hdr.update(headers or {})
        r = urllib.request.Request(self.base + path, data=None if data is None else json.dumps(data).encode(),
                                   headers=hdr, method="POST" if data is not None else "GET")
        try:
            with self.op.open(r, timeout=20) as resp:
                body = resp.read()
                return resp.status, (body if raw else json.loads(body)), resp.headers
        except urllib.error.HTTPError as e:
            body = e.read() or b"{}"
            try:
                return e.code, json.loads(body), e.headers
            except ValueError:
                return e.code, body, e.headers

    def login(self, user, password=PW):
        st, body, _ = self.req("/api/login", {"username": user, "password": password})
        assert st == 200, body
        return body


def _web_access(eng, username):
    with session_scope(eng) as s:
        s.scalar(select(User).where(User.username == username)).web_access = True


def test_login_requires_web_access_and_csrf_header(web):
    srv, eng, *_ = web
    c = Client(srv)
    assert c.req("/api/me")[0] == 401
    st, body, _ = c.req("/api/login", {"username": "veli", "password": PW})
    assert st == 403 and "web erişimi yok" in body["error"]
    st, body, _ = c.req("/api/login", {"username": "ali", "password": "yanlis-parola"})
    assert st == 400
    st, body, hdr = c.req("/api/login", {"username": "ali", "password": PW})
    assert st == 200 and body["username"] == "ali" and not body["can"]["task_create"] and body["id"]
    cookie = hdr["Set-Cookie"]
    assert "HttpOnly" in cookie and "Secure" in cookie and "SameSite=Strict" in cookie
    assert c.req("/api/me")[1]["full_name"] == "Ali Personel"
    st, _, _ = c.req("/api/logout", {}, headers={"X-OPERIX": ""})      # what a form on another site would send
    assert st == 403
    with session_scope(eng) as s:
        assert {a.action for a in s.scalars(select(auth.AuditLog))} >= {"WEB_LOGIN", "WEB_LOGIN_DENIED"}


def test_web_first_login_and_password_change(web):
    srv, eng, *_ = web
    with session_scope(eng) as s:
        auth.create_user(s, "yeni", "Yeni kullanıcı", "STAFF", "Gecici1234", must_change=True, web_access=True)
    client = Client(srv)
    credentials = {"username": "yeni", "password": "Gecici1234"}
    status, result, headers = client.req("/api/login", credentials)
    assert status == 200 and result == {"must_change": True}
    assert "Set-Cookie" not in headers
    assert client.req("/api/me")[0] == 401
    assert client.req("/api/login", {**credentials, "new_password": "Kalici1234"})[0] == 200
    other = Client(srv)
    assert other.req("/api/login", {**credentials, "password": "Kalici1234"})[0] == 200
    assert client.req("/api/password", {"password": "Kalici1234", "new_password": "SonParola1234"})[0] == 200
    assert client.req("/api/me")[0] == 200
    assert other.req("/api/me")[0] == 401


def test_staff_sees_only_own_tasks_and_works_on_them(web):
    srv, eng, ids, changes = web
    ali = Client(srv)
    ali.login("ali")
    rows = ali.req("/api/r/tasks?view=all")[1]["rows"]
    assert [r["id"] for r in rows] == [ids["bakim"]] and rows[0]["overdue"]
    from operix.workdays import WorkCalendar
    assert rows[0]["late_days"] == WorkCalendar().between(date.today() - timedelta(days=1), date.today())
    assert ali.req(f"/api/r/task?id={ids['uretim']}")[0] == 400                    # not his task
    st, r, _ = ali.req("/api/w/task_create", {"title": "Kendi işim", "plan_end": date.today().isoformat()})
    assert st == 200 and "önerildi" in r["text"]                                     # staff: a proposal
    card = ali.req(f"/api/r/task?id={ids['bakim']}")[1]
    assert card["can"]["start"] and card["can"]["complete"] and not card["can"]["approve"] and not card["can"]["edit"]
    assert all("path" not in f for f in card["files"])
    assert card["target_missing"] is False and card["delay_missing"] is True
    st, r, _ = ali.req("/api/w/task_start", {"id": ids["bakim"]})
    assert st == 400 and "geç başlamanın nedenini" in r["error"]                      # started after its plan
    assert ali.req("/api/w/task_start", {"id": ids["bakim"], "late_reason": "G07",
                                         "late_note": "Önceki iş uzadı"})[0] == 200
    st, r, _ = ali.req("/api/w/task_progress", {"id": ids["bakim"], "progress": 60, "note": "yarısı bitti"})
    assert st == 400 and "nedenini" in r["error"]                                    # the deadline passed: why?
    later = (date.today() + timedelta(days=2)).isoformat()
    assert ali.req("/api/w/task_progress", {"id": ids["bakim"], "progress": 60, "note": "yarısı bitti",
                                            "late_reason": "G01", "late_note": "Parça bekleniyor",
                                            "next_action": "Parça gelince montaj", "follow_up": later})[0] == 200
    stages = [d["stage"] for d in ali.req(f"/api/r/task?id={ids['bakim']}")[1]["delays"]]
    assert sorted(stages) == ["DUE", "START"]
    assert ali.req("/api/w/task_complete", {"id": ids["bakim"], "date": date.today().isoformat()})[0] == 400
    st, r, _ = ali.req("/api/w/task_complete", {"id": ids["bakim"], "date": date.today().isoformat(),
                                                 "note": "Kablolar çekildi, test edildi",
                                                 "reason": "G01", "why": "Parça geç geldi"})
    assert st == 200 and r["status"] == "WAITING_APPROVAL" and changes
    future = (date.today() + timedelta(days=2)).isoformat()
    assert ali.req("/api/w/task_approve", {"id": ids["bakim"]})[0] == 400        # staff cannot approve
    with session_scope(eng) as s:
        t = s.get(Task, ids["bakim"])
        assert t.status == "WAITING_APPROVAL" and t.actual_end == date.today() and t.progress == 100
    assert ali.req("/api/w/task_complete", {"id": ids["bakim"], "date": future})[0] == 400   # already waiting


def test_manager_approves_returns_and_a_manager_without_a_unit_manages_all(web):
    srv, eng, ids, _ = web
    ali, mgr, top = Client(srv), Client(srv), Client(srv)
    ali.login("ali")
    mgr.login("mudur")
    top.login("top")
    ali.req("/api/w/task_complete", {"id": ids["bakim"], "note": "Bitti, kontrol edildi", "reason": "G01",
                                     "why": "Parça geç geldi"})
    shell = mgr.req("/api/r/shell")[1]
    assert shell["waiting"] == 1 and shell["unread"] >= 1                       # "waiting for approval" notification
    assert any(n["kind"] == "APPROVAL" for n in shell["notifications"])
    assert mgr.req("/api/w/task_return", {"id": ids["bakim"], "note": ""})[0] == 400   # a reason is required
    assert mgr.req("/api/w/task_return", {"id": ids["bakim"], "note": "Fotoğraf eksik"})[0] == 200
    assert ali.req("/api/r/shell")[1]["unread"] >= 1
    ali.req("/api/w/task_complete", {"id": ids["bakim"], "note": "Bitti, kontrol edildi", "reason": "G01",
                                     "why": "Parça geç geldi"})
    assert mgr.req("/api/w/task_approve", {"id": ids["bakim"], "note": "Tamam"})[0] == 200
    # every manager sees every task; the manager of Bakım decides for Bakım, a manager without a unit for every unit
    assert {r["id"] for r in mgr.req("/api/r/tasks?view=all")[1]["rows"]} == {ids["bakim"], ids["uretim"]}
    assert {r["id"] for r in top.req("/api/r/tasks?view=all")[1]["rows"]} == {ids["bakim"], ids["uretim"]}
    assert mgr.req("/api/w/task_cancel", {"id": ids["uretim"], "note": "deneme"})[0] == 400
    assert top.req("/api/w/task_create", {"title": "Yönetim işi", "owner_id": ids["veli"], "department_id": ids["d2"],
                                          "plan_end": date.today().isoformat()})[0] == 200
    with session_scope(eng) as s:
        t = s.get(Task, ids["bakim"])
        assert t.status == "DONE" and t.approved_by == "mudur"
        assert tasks.integrity(s) == []


def test_manager_creates_in_own_department_only_and_edits_plan(web):
    srv, eng, ids, _ = web
    mgr = Client(srv)
    mgr.login("mudur")
    opt = mgr.req("/api/r/task_options")[1]
    assert [d["id"] for d in opt["form_departments"]] == [ids["d1"]] and not opt["admin"]
    end = (date.today() + timedelta(days=7)).isoformat()
    st, body, _ = mgr.req("/api/w/task_create", {"title": "Başka birime iş", "owner_id": ids["veli"], "department_id": ids["d2"],
                                                  "plan_end": end})
    assert st == 400 and "kendi biriminize" in body["error"]
    assert mgr.req("/api/w/task_create", {"title": "Bitişsiz iş"})[0] == 400       # the planned end is required
    st, body, _ = mgr.req("/api/w/task_create", {"title": "Pano termal ölçümü", "owner_id": ids["ali"], "priority": "CRITICAL",
                                                  "category": "denetim / KONTROL", "plan_end": end})
    assert st == 200
    new = body["id"]
    card = mgr.req(f"/api/r/task?id={new}")[1]
    assert card["department_id"] == ids["d1"] and card["category"] == "Denetim / kontrol"   # the list's spelling
    st, body, _ = mgr.req("/api/w/task_update", {"id": new, "title": "Pano termal ölçümü (A blok)",
                                                  "priority": "HIGH", "plan_end": end, "department_id": ids["d1"]})
    assert st == 200 and "Başlık" in body["text"]
    hist = mgr.req(f"/api/r/task?id={new}")[1]["history"]
    assert {h["field"] for h in hist} >= {"new", "title", "priority"}
    assert mgr.req("/api/w/task_update", {"id": new, "title": "x", "plan_end": end})[0] == 400


def test_admin_manages_delay_reasons_over_web(web):
    srv, eng, _, _ = web
    _web_access(eng, "admin")
    admin, manager = Client(srv), Client(srv)
    admin.login("admin", "admin12345")
    manager.login("mudur")
    name = {"label": "Ölçüm cihazı bekleniyor"}
    assert manager.req("/api/w/delay_reason_edit", name)[0] == 400
    assert admin.req("/api/w/delay_reason_edit", name)[0] == 200
    rows = admin.req("/api/r/delay_reason_catalog")[1]["rows"]
    code = next(row["code"] for row in rows if row["label"] == name["label"])
    assert any(row["key"] == code for row in manager.req("/api/r/task_options")[1]["reasons"])
    assert admin.req("/api/w/delay_reason_edit", {"code": code, "active": False})[0] == 200
    assert all(row["key"] != code for row in manager.req("/api/r/task_options")[1]["reasons"])


def test_engineer_assignment_controls_web_task_entry(web):
    from operix.services import picklists
    srv, eng, ids, _ = web
    admin, manager = Client(srv), Client(srv)
    _web_access(eng, "admin")
    admin.login("admin", "admin12345")
    manager.login("mudur")
    with session_scope(eng) as s:
        picklists.canonical(s, picklists.PLACE, "Hat A")
        picklists.canonical(s, picklists.MACHINE, "Pres A")
    area = {"id": ids["ali"], "place": "Hat A", "machine": "Pres A", "active": True}
    assert manager.req("/api/w/engineer_assignment", area)[0] == 400
    assert admin.req("/api/w/engineer_assignment", area)[0] == 200
    opts = manager.req("/api/r/task_options")[1]
    assert opts["areas"][str(ids["ali"])] == {"Hat A": ["Pres A"]}
    body = {"title": "Pres kontrolü", "owner_id": ids["ali"], "place": "Hat A",
            "machine": "Pres A", "plan_end": date.today().isoformat()}
    assert manager.req("/api/w/task_create", {**body, "machine": "Pres B"})[0] == 400
    status, result, _ = manager.req("/api/w/task_create", body)
    assert status == 200
    assert admin.req("/api/w/engineer_assignment", {**area, "active": False})[0] == 200
    assert manager.req("/api/w/task_create", body)[0] == 400
    card = manager.req(f"/api/r/task?id={result['id']}")[1]
    assert (card["department_id"], card["place"], card["machine"]) == (ids["d1"], "Hat A", "Pres A")


def test_attachments_upload_download_and_remove(web, tmp_path):
    srv, eng, ids, _ = web
    ali, mgr, other = Client(srv), Client(srv), Client(srv)
    ali.login("ali")
    mgr.login("mudur")
    _web_access(eng, "veli")
    other.login("veli")
    png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * 100).decode()
    assert ali.req("/api/w/task_file", {"id": ids["bakim"], "name": "foto.png",
                                        "data": "data:image/png;base64," + png})[0] == 200
    assert ali.req("/api/w/task_file", {"id": ids["bakim"], "name": "virus.exe", "data": png})[0] == 400
    fid = ali.req(f"/api/r/task?id={ids['bakim']}")[1]["files"][0]["id"]
    st, data, hdr = ali.req(f"/api/file?id={fid}", raw=True)
    assert st == 200 and data.startswith(b"\x89PNG") and "inline" in hdr["Content-Disposition"]
    assert other.req(f"/api/file?id={fid}", raw=True)[0] == 400                 # a task he may not see
    assert mgr.req("/api/w/task_file_remove", {"file_id": fid})[0] == 200
    files = mgr.req(f"/api/r/task?id={ids['bakim']}")[1]["files"]
    assert files[0]["removed"] and ali.req(f"/api/file?id={fid}", raw=True)[0] == 400


def test_dashboard_calendar_reports_and_exports(web):
    srv, eng, ids, _ = web
    _web_access(eng, "admin")
    admin, ali = Client(srv), Client(srv)
    admin.login("admin", "admin12345")
    ali.login("ali")
    d = admin.req("/api/r/dashboard")[1]
    assert d["summary"]["total"] == 2 and d["summary"]["overdue"] == 1 and d["counts"]["overdue"] == 1
    assert d["attention"]["overdue"][0]["id"] == ids["bakim"] and len(d["trend"]["labels"]) == 12
    cal = admin.req(f"/api/r/calendar?start={(date.today() - timedelta(days=7)).isoformat()}&days=35&view=all")[1]
    assert {r["id"] for r in cal["rows"]} == {ids["bakim"], ids["uretim"]}
    q = f"/api/r/calendar?start={(date.today() - timedelta(days=7)).isoformat()}&days=35&view=all"
    grouped = admin.req(q + "&group=department")[1]["rows"]              # grouped like the desktop, with bar styles
    assert [r["group"] for r in grouped] == ["Bakım", "Üretim"] and all("tone" in r["bar"] for r in grouped)
    assert admin.req(q + "&group=nope")[0] == 400
    rep = admin.req("/api/r/report?key=department")[1]
    assert {g["key"] for g in rep["rows"]} == {"Bakım", "Üretim"} and rep["heads"][0]["t"] == "Birim"
    for key in ("machine", "delays", "pareto", "quality"):                      # the same engine as the desktop
        assert admin.req(f"/api/r/report?key={key}")[0] == 200
    assert [s_[0] for s_ in rep["sections"]] == ["Gruplara göre", "Süre ve gecikme", "Süreç ve kalite"]
    assert len(rep["tiles"]) == 4 and rep["about"]
    assert admin.req("/api/r/report?key=owner&period=decade")[0] == 400
    st, doc, hdr = admin.req("/api/x/report?fmt=html&key=delays&period=year", raw=True)   # the preview: shown
    assert st == 200 and hdr["Content-Type"].startswith("text/html") and "attachment" not in hdr.get("Content-Disposition", "")
    assert "script-src 'self'" in hdr["Content-Security-Policy"] and b"Bu y" in doc and b"/print.js" in doc
    assert ali.req("/api/x/report?fmt=html&key=delays", raw=True)[0] in (400, 403)          # staff: no reports
    fl = admin.req("/api/r/report?key=flow")[1]                                           # the flow's own parts
    assert len(fl["flow"]["stages"]) == 7 and len(fl["flow"]["weeks"]["labels"]) == 12 and fl["flow"]["verdict"]
    assert [x["label"] for x in fl["tiles"]][2] == "Darboğaz"
    late = admin.req("/api/r/report?key=delays")[1]
    assert [r["task"] for r in late["rows"]] == [ids["bakim"]] and late["rows"][0]["cells"][9]["t"] == "neden girilmedi"
    d2 = admin.req("/api/r/dashboard?period=year&group_by=machine")[1]
    assert d2["tiles"]["overdue"]["n"] == 1 and d2["tiles"]["missing"]["n"] == 1 and d2["group_by"] == "machine"
    assert ali.req("/api/r/report?key=department")[0] == 400                  # staff: no reports permission
    for path in ("/api/x/tasks?view=all", "/api/x/report?key=owner", "/api/x/report?key=variance"):
        st, data, hdr = admin.req(path, raw=True)
        assert st == 200 and data[:2] == b"PK" and "attachment" in hdr["Content-Disposition"], (path, st, str(data)[:200])
    st, data, _ = ali.req("/api/x/tasks?view=all", raw=True)
    from io import BytesIO
    from openpyxl import load_workbook
    book = load_workbook(BytesIO(data), read_only=True)
    from operix.services.excel import HEAD_ROW
    rows = list(book["İşler"].values)[HEAD_ROW:]
    book.close()
    assert [r[0] for r in rows] == [ids["bakim"]]                              # only what he may see


def test_departments_lists_users_and_notifications_over_web(web):
    srv, eng, ids, _ = web
    _web_access(eng, "admin")
    admin, mgr = Client(srv), Client(srv)
    admin.login("admin", "admin12345")
    mgr.login("mudur")
    assert mgr.req("/api/r/departments")[0] == 400                             # administrator only
    assert admin.req("/api/w/department_save", {"name": "İdari İşler"})[0] == 200
    assert admin.req("/api/w/department_save", {"name": "idari isler"})[0] == 400        # same name
    st, body, _ = admin.req("/api/w/department_active", {"id": ids["d1"], "active": False})
    assert st == 400 and "açık iş" in body["error"]
    assert mgr.req("/api/w/picklist_edit", {"action": "add", "name": "Kalibrasyon"})[0] == 200
    st, body, _ = mgr.req("/api/w/picklist_edit", {"action": "add", "name": "Kalibrasyonn"})
    assert st == 400 and "Benzer" in body["error"]
    st, body, _ = admin.req("/api/w/user_create", {"username": "zeynep", "full_name": "Zeynep", "role": "STAFF",
                                                    "department_id": ids["d1"], "email": "zeynep@ornek.com"})
    assert st == 200 and body["password"]
    users = {u["username"]: u for u in admin.req("/api/r/users")[1]["rows"]}
    assert users["zeynep"]["department"] == "Bakım" and users["zeynep"]["email"] == "zeynep@ornek.com"
    assert admin.req("/api/w/user_create", {"username": "kotu", "full_name": "K", "role": "STAFF",
                                            "email": "adres-yok"})[0] == 400
    n = mgr.req("/api/r/shell")[1]["unread"]
    assert mgr.req("/api/w/notifications_read", {})[1]["count"] == n
    assert mgr.req("/api/r/shell")[1]["unread"] == 0


def test_revoking_web_access_ends_the_session(web):
    srv, eng, *_ = web
    c = Client(srv)
    c.login("ali")
    with session_scope(eng) as s:
        u = s.scalar(select(User).where(User.username == "ali"))
        auth.update_user(s, u.id, u.full_name, u.role, True, "admin", web_access=False)
    assert c.req("/api/me")[0] == 401                                              # takes effect at once


def test_static_files_headers_and_no_path_traversal(web):
    srv, *_ = web
    c = Client(srv)
    st, body, hdr = c.req("/", raw=True)
    assert st == 200 and b"app.js" in body and b"OPERIX" in body
    assert "default-src 'self'" in hdr["Content-Security-Policy"] and hdr["X-Frame-Options"] == "DENY"
    assert c.req("/app.js", raw=True)[0] == 200
    for bad in ("/../server.py", "/%2e%2e/server.py", "/..%2fserver.py", "/static/../../db.py"):
        assert c.req(bad, raw=True)[0] == 404
    assert c.req("/api/nope")[0] == 404
    tr = c.req("/api/i18n", {"texts": ["Kaydet"]})[1]
    assert tr["map"]["Kaydet"]


def test_certificate_is_valid_and_reused(tmp_path):
    from operix.web import tls
    c1, k1, fp1 = tls.ensure(tmp_path)
    c2, k2, fp2 = tls.ensure(tmp_path)
    assert fp1 == fp2                                                              # not regenerated needlessly
    ctx = ssl.create_default_context(cafile=str(c1))                                # server certificate + local CA
    srv = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    srv.load_cert_chain(c1, k1)
    assert ctx.cert_store_stats()["x509"] == 2 and ctx.cert_store_stats()["x509_ca"] == 1


def test_local_alias_is_first_url_and_tls_name(engine, tmp_path):
    import socket
    from operix.web import tls

    with pytest.raises(ValueError):
        tls.local_alias("operix.example.com")
    from operix.web.server import WebServer
    server = WebServer(engine, tmp_path, port=0, host="127.0.0.1", alias="OPERIX.internal.")
    server.start()
    try:
        assert server.urls[0] == f"https://operix.internal:{server.port}"
        ctx = ssl.create_default_context(cafile=str(tmp_path / "web" / "ca.pem"))
        with socket.create_connection(("127.0.0.1", server.port), timeout=5) as connection:
            with ctx.wrap_socket(connection, server_hostname="operix.internal") as secure:
                assert ("DNS", "operix.internal") in secure.getpeercert()["subjectAltName"]
    finally:
        server.stop()


def test_silent_client_does_not_block_the_server(web):
    """A connection that never starts TLS must not stop others from being served (handshake per thread)."""
    import socket
    srv, *_ = web
    idle = socket.create_connection(("127.0.0.1", srv.port))
    try:
        st, body, _ = Client(srv).req("/", raw=True)
        assert st == 200 and b"app.js" in body
    finally:
        idle.close()


def test_access_log_and_session_management(web):
    """Every sign-in (also failed / refused), write and error goes to the access log with user, IP, device, status and
    duration; page files do not. The administrator can see open sessions and end them."""
    from operix.services import web_log
    srv, eng, ids, _ = web
    phone = Client(srv)
    phone.op.addheaders = [("User-Agent", "Mozilla/5.0 (Linux; Android 14) AppleWebKit Chrome/131.0 Mobile Safari/537.36")]
    phone.req("/api/login", {"username": "ali", "password": "yanlis"})
    phone.req("/api/login", {"username": "veli", "password": PW})
    phone.req("/api/login", {"username": "ali", "password": PW})
    phone.req("/app.js", raw=True)
    phone.req("/api/w/task_start", {"id": ids["bakim"], "late_reason": "G07", "late_note": "Önceki iş uzadı"})
    phone.req("/api/w/task_approve", {"id": ids["bakim"]})                                  # refused
    sess = srv.list_sessions()
    assert len(sess) == 1 and sess[0]["username"] == "ali" and sess[0]["device"] == "Android · Chrome"
    assert srv.kick(sess[0]["sid"], "admin") == 1 and srv.list_sessions() == []
    assert phone.req("/api/me")[0] == 401
    srv.flush_log()
    with session_scope(eng) as s:
        rows = web_log.query(s)
        acts = [r["action"] for r in reversed(rows)]
        assert acts[:3] == ["LOGIN_FAILED", "LOGIN_DENIED", "LOGIN"]
        assert "WRITE" in acts and "SESSION_ENDED" in acts and not any("app.js" in r["path"] for r in rows)
        ok = next(r for r in rows if r["action"] == "WRITE" and r["status"] == 200)
        assert "task_start" in ok["detail"] and ok["username"] == "ali"
        assert any(r["status"] == 400 and "task_approve" in r["path"] for r in rows)
        from datetime import datetime
        sm = web_log.summary(s, datetime.now() - timedelta(days=1))          # 'Bugün işlem': the writes that went through
        assert sm["operations"] == 1 and sm["failed_logins"] == 2


def test_access_log_retention_and_device_names(tmp_path):
    from datetime import datetime
    from operix.services import web_log
    eng = make_engine(f"sqlite:///{tmp_path / 'r.db'}")
    init_db(eng)
    with session_scope(eng) as s:
        web_log.write(s, [{"ts": datetime.now() - timedelta(days=web_log.RETENTION_DAYS + 1), "action": "LOGIN"},
                          {"action": "LOGIN"}])
    with session_scope(eng) as s:
        assert web_log.prune(s) == 1 and len(web_log.query(s)) == 1
    ua = {"Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit Version/17.0 Mobile Safari/604.1": "iPhone · Safari",
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36 Edg/131.0": "Windows · Edge",
          "Python-urllib/3.13": "Python-urllib"}
    assert {k: web_log.device_name(k) for k in ua} == ua
    eng.dispose()


def test_web_admin_settings_integrity_and_backup(web):
    from operix.db import get_setting, inspect_backup
    srv, eng, *_ = web
    staff, admin = Client(srv), Client(srv)
    staff.login("ali")
    _web_access(eng, "admin")
    admin.login("admin", "admin12345")
    for path, body in [("/api/r/settings", None), ("/api/r/access_log", None), ("/api/web_admin", None),
                       ("/api/integrity", None), ("/api/backup", {}), ("/api/end_sessions", {"all": True}),
                       ("/api/w/setting_save", {"key": "company_name", "value": "B"})]:
        assert staff.req(path, body)[0] in (400, 403)
    assert admin.req("/api/w/setting_save", {"key": "company_name", "value": "  A   B "})[1]["value"] == "A B"
    assert admin.req("/api/w/setting_save", {"key": "due_soon_days", "value": 5})[1]["value"] == "5"
    with session_scope(eng) as s:
        assert get_setting(s, "company_name") == "A B" and tasks.due_soon_days(s) == 5
    for key, value in [("due_soon_days", 31), ("session_idle_min", -1), ("report_weekday", 7), ("mail_pass", "x")]:
        assert admin.req("/api/w/setting_save", {"key": key, "value": value})[0] == 400
    v = admin.req("/api/integrity")[1]
    assert v["history"]["ok"] and v["audit"]["ok"] and v["tasks"] == [] and v["problems"] == []
    st, backup, _ = admin.req("/api/backup", {})
    assert st == 200 and inspect_backup(srv.data_dir / "backups" / "manual" / backup["file"])["tasks"] == 2
    about = admin.req("/api/about")[1]
    assert about["version"] and "license" not in about and str(srv.data_dir) not in str(about)
    sessions = admin.req("/api/web_admin")[1]["sessions"]
    target = next(x for x in sessions if x["username"] == "ali")
    assert admin.req("/api/end_sessions", {"sid": target["sid"]})[1]["ended"] == 1
    assert staff.req("/api/me")[0] == 401


def test_web_menu_matches_desktop_for_every_role():
    from operix.config import ROLES, can
    from operix.navigation import NAV, SECTION_OF, hosted_for, pages_for
    from operix.services import web_pages
    for role in ROLES:
        user = {"role": role, "pages": None}
        mine = set(pages_for(user))
        assert web_pages.nav(user) == [
            {"key": key, "title": title, "icon": ic, "group": SECTION_OF[key]} for key, title, ic, perm, _, _ in NAV
            if (perm is None or can(role, perm)) and key in mine and key not in hosted_for(user)]


def test_every_web_action_is_permission_checked():
    """Writes and reads either carry a page permission or go through a service that checks the user itself."""
    from operix.services import web_pages
    open_reads = {"shell", "notifications", "home", "calendar", "tasks", "task_options", "task", "risks", "task_risks"}
    open_writes = {"notifications_read", "task_create", "task_update", "task_start", "task_progress", "task_complete",
                   "task_approve", "task_return", "task_cancel", "task_reopen", "task_comment", "task_file",
                   "task_file_remove", "task_plan_ok", "task_hold", "task_resume", "task_suspend", "task_delay",
                   "task_request", "task_decide", "risk_add", "risk_update", "action_add", "action_set",
                   "decision_ask", "decision_set", "link_add", "link_remove", "task_support"}
    for name, (_fn, mode, perm) in web_pages.REG.items():
        if perm is None:
            assert name in (open_reads if mode == "r" else open_writes), name


def test_web_look_is_generated_from_the_desktop():
    """meta.js and theme.css come from the desktop UI: run tools/web_meta.py after changing it."""
    import importlib.util
    from pathlib import Path
    from PyQt6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("web_meta", root / "tools" / "web_meta.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    js, css = mod.build()
    static = root / "operix" / "web" / "static"
    assert (static / "meta.js").read_text(encoding="utf-8") == js, "run: python tools/web_meta.py"
    assert (static / "theme.css").read_text(encoding="utf-8") == css, "run: python tools/web_meta.py"
    html = (static / "index.html").read_text(encoding="utf-8")
    assert all(f in html for f in ("theme.css", "meta.js", "app.js", "pages.js", "boot.js"))


def test_every_web_text_key_is_defined():
    """t("key") / fill("key") in the web pages: every key has its Turkish text in L (an undefined key shows its
    name on the screen, e.g. 'noTodo'). Keys built at run time ("legal_" + …) are left out."""
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "operix" / "web" / "static"
    src = "\n".join(p.read_text(encoding="utf-8") for p in root.glob("*.js") if p.name != "meta.js")
    defined = set(re.findall(r"(?:^|[\s{,])([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\"", src, re.M))
    used = set(re.findall(r"\b(?:t|fill)\(\s*\"([A-Za-z0-9_]+)\"", src))
    assert used - defined - {"legal_"} == set()
