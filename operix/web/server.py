# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Built-in web server (HTTPS, LAN only): the web UI for phones, tablets and other PCs runs inside the desktop app.

- Standard library only (http.server + ssl); one thread per request. Writes use the same services as the desktop
  (authz with the signed-in user's role; BEGIN IMMEDIATE serialises writers, so the history seal chain stays intact).
- Sign-in: the app's users, only those with 'web_access'; the account is re-checked on every request (deactivating
  a user or removing web access takes effect at once). Session cookie: HttpOnly, Secure, SameSite=Strict.
- CSRF: every POST must be JSON and carry the X-OPERIX header (a cross-site form cannot send either).
- Security headers: CSP (only this server), no framing, no sniffing, no referrer; API answers are never cached."""
import json
import mimetypes
import secrets
import ssl
import sys
import threading
import time
from datetime import date, datetime
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .. import authz, i18n
from .. import log as applog
from ..db import session_scope
from ..errors import DomainError
from ..models import User
from ..services import auth, tasks, web_log, web_pages

_log = applog.get("web")
DEFAULT_PORT = 8443
SESSION_IDLE = 12 * 3600                 # seconds without a request before the session ends
MAX_BODY = 256 * 1024
MAX_UPLOAD = 36 * 1024 * 1024            # task attachment uploads (25 MB file as base64 in JSON)
UPLOADS = {"task_file"}
COOKIE = "operix_s"
CONN_TIMEOUT = 30                        # seconds a connection may stay silent
LOG_FLUSH_SECONDS = 3                    # access log rows are written in batches (not on the request path)


def static_dir() -> Path:
    """operix/web/static — in the package next to the app (PyInstaller datas), in development next to this file."""
    meipass = getattr(sys, "_MEIPASS", None)
    return (Path(meipass) / "operix" / "web" / "static") if meipass else Path(__file__).resolve().parent / "static"


# api path → access-log action
API_ACTIONS = {"login": "LOGIN", "logout": "LOGOUT", "me": "ME", "i18n": "I18N", "file": "FILE"}


class _TLSServer(ThreadingHTTPServer):
    """TLS handshake in the request's own thread (not in the accept loop): a client that connects and never speaks
    cannot block the server. Every connection has a time limit."""
    daemon_threads = True
    ssl_ctx: ssl.SSLContext

    def finish_request(self, request, client_address):
        request.settimeout(CONN_TIMEOUT)
        try:
            conn = self.ssl_ctx.wrap_socket(request, server_side=True)
        except (ssl.SSLError, OSError):                     # plain http, port scan, rejected certificate…
            return
        try:
            self.RequestHandlerClass(conn, client_address, self)
        except (ConnectionError, ssl.SSLError):             # the client went away (closed tab, phone asleep): nothing to answer
            _log.debug("connection closed by %s", client_address[0])
        finally:
            try:
                conn.close()
            except OSError:
                pass


class WebError(Exception):
    def __init__(self, msg: str, status: int = 400):
        super().__init__(msg)
        self.status = status


def _json_default(v):
    if isinstance(v, (datetime, date)):
        return v.isoformat(timespec="minutes") if isinstance(v, datetime) else v.isoformat()
    if isinstance(v, Path):
        return str(v)
    raise TypeError(type(v))


class WebServer:
    """start() / stop(); `urls` are the addresses to open on a phone. on_change() is called (from a server thread)
    after every successful write so the desktop can refresh. Sessions carry who / IP / device for the Web server page;
    every request (except page files) goes to the access log, written in batches by a background thread."""

    def __init__(self, engine, data_dir: Path, port: int = DEFAULT_PORT, on_change=None, host: str = "0.0.0.0", alias: str = ""):
        self.engine, self.data_dir, self.port, self.host = engine, Path(data_dir), int(port), host
        from ..services import changes
        self.watch = changes.Watcher(engine)        # data version for the browsers' live refresh (GET /api/version)
        from .tls import local_alias
        self.alias = local_alias(alias)
        self.on_change = on_change
        self.sessions: dict[str, dict] = {}
        self.kicked: dict[str, str] = {}             # token → why it was ended (signed in on another platform)
        self.lock = threading.Lock()
        self.httpd: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None
        self.fingerprint = ""
        self.cert_until = ""
        self.urls: list[str] = []                          # to open on a phone, the best one first (QR, /ca link)
        self.other_urls: list[str] = []                    # other network cards: usually virtual (WSL, VMware) or a VPN
        self.started_at: datetime | None = None
        self.requests = 0
        self._log_rows: list[dict] = []
        self._log_lock = threading.Lock()
        self._stop = threading.Event()
        self._writer: threading.Thread | None = None
        self._pruned = 0.0

    # ---- life cycle ----
    def start(self):
        from . import tls
        cert, key, self.fingerprint = tls.ensure(self.data_dir / "web", self.alias)
        self.cert_until = tls.valid_until(self.data_dir / "web")
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(cert, key)
        handler = type("Handler", (_Handler,), {"app": self})
        self.httpd = _TLSServer((self.host, self.port), handler)
        self.httpd.ssl_ctx = ctx
        self.port = self.httpd.server_address[1]
        host, _dns, ips = tls.local_names()
        import ipaddress                                  # loopback / link-local (169.254) cannot be reached by phones
        lan = [ip for ip in ips if not (ipaddress.ip_address(ip).is_loopback or ipaddress.ip_address(ip).is_link_local)]
        main = tls.lan_address()
        first = [main] if main in lan else lan              # unknown: every address, as before
        self.urls = [f"https://{ip}:{self.port}" for ip in first] + [f"https://{host}:{self.port}"]
        if self.alias:
            self.urls.insert(0, f"https://{self.alias}:{self.port}")
        self.other_urls = [f"https://{ip}:{self.port}" for ip in lan if ip not in first]
        self.started_at, self.requests = datetime.now(), 0
        self._stop.clear()
        self._writer = threading.Thread(target=self._write_loop, name="operix-web-log", daemon=True)
        self._writer.start()
        self.thread = threading.Thread(target=self.httpd.serve_forever, name="operix-web", daemon=True)
        self.thread.start()
        _log.info("WEB SERVER STARTED | port %s | %s", self.port, ", ".join(self.urls))

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            _log.info("WEB SERVER STOPPED")
        self.httpd = self.thread = None
        self._stop.set()
        if self._writer:
            self._writer.join(timeout=10)
            self._writer = None
        self.flush_log()                                   # whatever is left
        with self.lock:
            self.sessions.clear()
        self.started_at = None

    @property
    def running(self) -> bool:
        return self.thread is not None and self.thread.is_alive()

    # ---- sessions ----
    @staticmethod
    def _sid(token: str) -> str:
        """Public session id for the management screen (the cookie value itself is never shown)."""
        import hashlib
        return hashlib.sha256(token.encode()).hexdigest()[:16]

    def new_session(self, user: dict, ip: str = "", device: str = "", db_sid: int | None = None) -> str:
        token = secrets.token_urlsafe(32)
        with self.lock:
            now = time.time()
            for k in [k for k, v in self.sessions.items() if v["seen"] < now - SESSION_IDLE]:
                del self.sessions[k]
            self.sessions[token] = {"uid": user["id"], "username": user["username"],
                                    "full_name": user.get("full_name", ""), "role": user.get("role", ""),
                                    "ip": ip, "device": device, "created": now, "seen": now, "requests": 0,
                                    "sid": self._sid(token), "db_sid": db_sid, "touched": now}
        return token

    def session_user(self, token: str, ip: str = "") -> dict | None:
        with self.lock:
            sess = self.sessions.get(token or "")
            if not sess or sess["seen"] < time.time() - SESSION_IDLE:
                self.sessions.pop(token or "", None)
                return None
            sess["seen"] = time.time()
            sess["requests"] += 1
            if ip:
                sess["ip"] = ip
            uid = sess["uid"]
            beat = sess["seen"] - sess.get("touched", 0) >= 60      # one platform at a time: heartbeat once a minute
            if beat:
                sess["touched"] = sess["seen"]
        with session_scope(self.engine) as s:          # re-checked on every request
            u = s.get(User, uid)
            if u is None or not u.active or not u.web_access or u.must_change:
                with self.lock:
                    self.sessions.pop(token, None)
                return None
            if beat:
                from ..services import sessions
                if not sessions.touch(s, sess.get("db_sid")):     # signed in on another platform: this one ends
                    with self.lock:
                        self.sessions.pop(token, None)
                        self.kicked[token] = sessions.ended_reason(s, sess.get("db_sid"))
                    return None
            return auth.user_dict(u)

    def end_session(self, token: str):
        with self.lock:
            sess = self.sessions.pop(token or "", None)
        if sess and sess.get("db_sid"):
            from ..services import sessions
            with session_scope(self.engine) as s:
                sessions.end(s, sess["db_sid"], "çıkış")

    def end_user_sessions(self, uid: int, keep: str = ""):
        with self.lock:
            for key in [k for k, v in self.sessions.items() if v["uid"] == uid and k != keep]:
                del self.sessions[key]

    def list_sessions(self) -> list[dict]:
        """Open sessions (newest activity first) for the management screen — no tokens."""
        now = time.time()
        with self.lock:
            rows = [{k: v for k, v in s.items() if k != "uid"} for s in self.sessions.values()
                    if s["seen"] >= now - SESSION_IDLE]
        for r in rows:
            r["created"] = datetime.fromtimestamp(r["created"])
            r["seen"] = datetime.fromtimestamp(r["seen"])
        return sorted(rows, key=lambda r: r["seen"], reverse=True)

    def kick(self, sid: str | None, by: str) -> int:
        """Ends one session (sid) or all of them (sid None). The device must sign in again. Logged."""
        with self.lock:
            gone = [(k, v) for k, v in self.sessions.items() if sid is None or v["sid"] == sid]
            for k, _ in gone:
                del self.sessions[k]
        for _, v in gone:
            self.record({"username": v["username"], "ip": v["ip"], "device": v["device"], "action": "SESSION_ENDED",
                         "status": 200, "detail": f"kapatan: {by}"})
        return len(gone)

    # ---- access log (batched, off the request path) ----
    def record(self, row: dict):
        row.setdefault("ts", datetime.now())
        with self._log_lock:
            self._log_rows.append(row)
            self.requests += 1

    def flush_log(self) -> int:
        from ..services import web_log
        with self._log_lock:
            rows, self._log_rows = self._log_rows, []
        if not rows:
            return 0
        try:
            with session_scope(self.engine) as s:
                web_log.write(s, rows)
                if time.time() - self._pruned > 24 * 3600:     # retention: once a day
                    web_log.prune(s)
                    self._pruned = time.time()
        except Exception:                                  # noqa: BLE001 — the log must never stop the server
            _log.exception("WEB ACCESS LOG | %s rows could not be written", len(rows))
            return 0
        return len(rows)

    def _write_loop(self):
        while not self._stop.wait(LOG_FLUSH_SECONDS):
            self.flush_log()

    def changed(self):
        if self.on_change:
            try:
                self.on_change()
            except Exception:                               # noqa: BLE001 — a refresh must never break the request
                _log.exception("on_change")


def endpoint_catalog():
    """Canonical routes; aliases and arbitrary unrecognised requests stay out of the catalog."""
    routes = []
    for attr in vars(_Handler):
        if attr.startswith(("api_get_", "api_post_")):
            _, method, name = attr.split("_", 2)
            routes.append((method.upper(), "/api/" + name))
    routes.extend(("GET" if kind == "r" else "POST", f"/api/{kind}/{name}")
                  for name, (_, kind, _) in web_pages.REG.items())
    routes.extend(("GET", "/api/x/" + name) for name in web_pages.EXPORT_NAMES)
    return sorted(routes)


class _Handler(BaseHTTPRequestHandler):
    app: WebServer
    server_version = "OPERIX"
    sys_version = ""

    def log_message(self, fmt, *args):                     # requests go to the app log, not stderr
        _log.debug("%s %s", self.client_address[0], fmt % args)

    # ---- plumbing ----
    def _headers(self, status: int, ctype: str, length: int, extra: dict | None = None, *, csp: str | None = None):
        self._status = status
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        self.send_header("Content-Security-Policy", csp or ("default-src 'self'; img-src 'self' blob: data:; "
                                                    "media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; "
                                                    "form-action 'self'"))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Strict-Transport-Security", "max-age=31536000")
        self.send_header("Permissions-Policy", "camera=(self), microphone=(), geolocation=()")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def _send_json(self, data, status: int = 200, extra: dict | None = None):
        body = json.dumps(data, default=_json_default, ensure_ascii=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(body), {"Cache-Control": "no-store", **(extra or {})})
        self.wfile.write(body)

    def _token(self) -> str:
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return c[COOKIE].value if COOKIE in c else ""

    def _cookie(self, token: str, clear: bool = False) -> str:
        if clear:
            return f"{COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict"
        return f"{COOKIE}={token}; Path=/; HttpOnly; Secure; SameSite=Strict"

    def _body(self, limit: int = MAX_BODY) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit:
            self.close_connection = True
            raise WebError("İstek çok büyük", 413)
        raw = self.rfile.read(n) if n > 0 else b""          # read first: an unread body would reset the connection
        if self.headers.get("X-OPERIX") != "1" or not self.headers.get("Content-Type", "").startswith("application/json"):
            raise WebError("İstek reddedildi", 403)                      # CSRF guard
        try:
            data = json.loads(raw or b"{}")
        except ValueError:
            raise WebError("Geçersiz istek") from None
        if not isinstance(data, dict):
            raise WebError("Geçersiz istek")
        return data

    def _user(self) -> dict:
        u = self.app.session_user(self._token(), self.client_address[0])
        if u is None:
            why = self.app.kicked.pop(self._token(), None)
            if why is not None:
                raise WebError(f"Oturumunuz kapatıldı: {why or 'başka bir yerden giriş yapıldı'}. Kullanıcı aynı "
                               "anda yalnız bir yerden girebilir.", 401)
            raise WebError("Oturum yok veya süresi doldu — yeniden giriş yapın", 401)
        self._who = u["username"]
        return u

    def _device(self) -> str:
        return web_log.device_name(self.headers.get("User-Agent", ""))

    # ---- routing ----
    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def _dispatch(self, method: str):
        url = urlparse(self.path)
        t0 = time.monotonic()
        self._status, self._who, self._detail = 0, "", ""
        name = url.path[5:] if url.path.startswith("/api/") else ""
        self._act = API_ACTIONS.get(name, "PAGE" if url.path in ("/", "/index.html") else "")
        if name[:2] in ("r/", "w/", "x/"):                  # page actions: logged with the action name
            self._act = {"r/": "VIEW", "w/": "WRITE", "x/": "EXPORT"}[name[:2]]
            self._detail = name[2:42]
        try:
            self._route(method, url)
        finally:
            if (self._act or name) and not (name == "version" and self._status == 200):   # files / sync polls: not logged
                act = self._act or "NOT_FOUND"
                if self._status == 403 and act not in ("LOGIN_DENIED",):
                    act = "DENIED"
                elif self._status == 404 and name and name not in API_ACTIONS:
                    act = "NOT_FOUND"
                elif self._status >= 500:
                    act = "ERROR"
                self.app.record({"username": self._who, "ip": self.client_address[0], "device": self._device(),
                                 "method": method, "path": url.path[:80], "action": act, "status": self._status,
                                 "ms": int((time.monotonic() - t0) * 1000), "detail": self._detail})

    def _route(self, method: str, url):
        try:
            if url.path.startswith(("/api/r/", "/api/w/", "/api/x/")):
                return self._page_action(method, url)
            if url.path.startswith("/api/"):
                fn = getattr(self, f"api_{method.lower()}_{url.path[5:].replace('/', '_')}", None)
                if fn is None:
                    raise WebError("Bulunamadı", 404)
                q = {k: v[-1] for k, v in parse_qs(url.query).items()}
                return fn(q)
            if method != "GET":
                raise WebError("Bulunamadı", 404)
            if url.path in ("/ca", "/ca.crt", "/ca.mobileconfig"):
                return self._ca(url.path)
            return self._static(url.path)
        except WebError as e:
            self._detail = self._detail or str(e)
            self._send_json({"error": i18n.t(str(e))}, e.status)
        except (DomainError, auth.AuthError, web_pages.PageError) as e:
            self._detail = str(e)
            self._send_json({"error": i18n.t(str(e))}, 400)
        except (KeyError, ValueError, TypeError):
            self._detail = "Geçersiz istek"
            self._send_json({"error": i18n.t("Geçersiz istek")}, 400)
        except (ConnectionError, ssl.SSLError):             # also "aborted" (WinError 10053): not a server error
            self.close_connection = True
        except Exception:                                   # noqa: BLE001 — logged; the client gets a short message
            _log.exception("WEB %s %s", method, url.path)
            self._detail = "Sunucu hatası"
            self._send_json({"error": i18n.t("Sunucu hatası — ayrıntı uygulama günlüğünde")}, 500)

    def _ca(self, path: str):
        """Local certificate for devices (no sign-in: it is needed before the browser trusts this server)."""
        from . import ca_page, tls
        folder = self.app.data_dir / "web"
        self._act = "CA"
        if path == "/ca.crt":
            data, ctype, name = tls.ca_der(folder), "application/x-x509-ca-cert", "operix-ca.crt"
        elif path == "/ca.mobileconfig":
            data, ctype, name = tls.mobileconfig(folder), "application/x-apple-aspen-config", "operix.mobileconfig"
        else:
            data, ctype, name = ca_page.html(tls.ca_info(folder)).encode("utf-8"), "text/html; charset=utf-8", ""
        extra = {"Cache-Control": "no-store"}
        if name:
            extra["Content-Disposition"] = f'attachment; filename="{name}"'
        self._headers(200, ctype, len(data), extra)
        self.wfile.write(data)

    def _static(self, path: str):
        root = static_dir()
        name = "index.html" if path in ("/", "") else path.lstrip("/")
        f = (root / name).resolve()
        if root.resolve() not in f.parents or not f.is_file():            # no path traversal
            raise WebError("Bulunamadı", 404)
        data = f.read_bytes()
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        self._headers(200, ctype, len(data), {"Cache-Control": "no-cache"})
        self.wfile.write(data)

    def _page_action(self, method: str, url):
        """/api/r/<name> (GET, read), /api/w/<name> (POST, write), /api/x/<name> (GET, Excel) — services.web_pages."""
        kind, name = url.path[5], url.path[7:]
        u = self._user()
        q = {k: v[-1] for k, v in parse_qs(url.query).items()}
        if kind in ("r", "w"):
            entry = web_pages.REG.get(name)
            if entry is None or entry[1] != kind:
                raise WebError("Bulunamadı", 404)
        if kind == "x":
            if method != "GET" or name not in web_pages.EXPORT_NAMES:
                raise WebError("Bulunamadı", 404)
            fname, data = self._read(u, lambda s: web_pages.export_file(s, name, q, u))
            if fname.endswith(".html"):                   # a report preview: shown, printed by the browser
                self._headers(200, "text/html; charset=utf-8", len(data), {"Cache-Control": "no-store"},
                              csp="default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; "
                                  "frame-ancestors 'none'; base-uri 'none'")
                self.wfile.write(data)
                return
            ctype = {"csv": "text/csv; charset=utf-8", "pdf": "application/pdf"}.get(
                fname.rsplit(".", 1)[-1], "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            self._headers(200, ctype, len(data),
                          {"Content-Disposition": f'attachment; filename="{fname}"', "Cache-Control": "no-store"})
            self.wfile.write(data)
            return
        if kind == "r":
            if method != "GET":
                raise WebError("Bulunamadı", 404)
            return self._send_json(self._read(u, lambda s: web_pages.call(s, u, name, "r", q)))
        if method != "POST":
            raise WebError("Bulunamadı", 404)
        d = self._body(MAX_UPLOAD if name in UPLOADS else MAX_BODY)
        res = self._write(u, lambda s: web_pages.call(s, u, name, "w", d))
        if name in UPLOADS:
            self._act = "UPLOAD"
        if isinstance(res, dict) and "text" in res:
            self._detail = f"{name}: {res['text']}"[:200]
            res["text"] = i18n.t(res["text"])
        _log.info("WEB WRITE | %s | %s", u["username"], self._detail or name)
        self._send_json(res)

    def _scope(self, user: dict):
        """DB session acting as the web user (the services check the role)."""
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(authz.acting(user["role"], user["username"]))
        s = stack.enter_context(session_scope(self.app.engine))
        return stack, s

    def _write(self, user: dict, fn):
        stack, s = self._scope(user)
        with stack:
            res = fn(s)
        self.app.changed()
        return res

    def _read(self, user: dict, fn):
        stack, s = self._scope(user)
        with stack:
            return fn(s)

    # ---- API: session ----
    def api_post_login(self, _q):
        d = self._body()
        self._act, self._who = "LOGIN_FAILED", str(d.get("username", "")).strip().lower()[:40]
        with session_scope(self.app.engine) as s:
            u = auth.authenticate(s, str(d.get("username", "")), str(d.get("password", "")))
            if not u.get("web_access"):
                self._act = "LOGIN_DENIED"
                auth.audit(s, u["username"], "WEB_LOGIN_DENIED", self.client_address[0])
                s.commit()                                   # the refusal is recorded although an error follows
                raise WebError("Bu hesabın web erişimi yok — yöneticiden Kullanıcılar ekranında izin isteyin", 403)
            if u.get("must_change"):
                if not d.get("new_password"):
                    self._act = "PASSWORD_REQUIRED"
                    return self._send_json({"must_change": True})
                auth.change_password(s, u["id"], str(d["password"]), str(d["new_password"]))
            from ..services import sessions
            try:
                sid = sessions.start(s, u, "web", self._device(), self.client_address[0], bool(d.get("takeover")))
            except sessions.SessionBusy as e:
                self._act = "LOGIN_BUSY"
                return self._send_json({"error": i18n.t(str(e)), "busy": True}, 409)
            auth.audit(s, u["username"], "WEB_LOGIN", self.client_address[0])
        if u.get("must_change"):
            self.app.end_user_sessions(u["id"])
        self._act = "LOGIN"
        token = self.app.new_session(u, self.client_address[0], self._device(), sid)
        self._send_json(self._me(u), extra={"Set-Cookie": self._cookie(token)})

    def api_post_password(self, _q):
        u, d = self._user(), self._body()
        self._act = "PASSWORD_CHANGE"
        self._write(u, lambda s: auth.change_password(s, u["id"], str(d["password"]), str(d["new_password"])))
        self.app.end_user_sessions(u["id"], keep=self._token())
        self._send_json({"ok": True})

    def api_post_logout(self, _q):
        self._body()
        u = self.app.session_user(self._token())
        self._who = u["username"] if u else ""
        self.app.end_session(self._token())
        self._send_json({"ok": True}, extra={"Set-Cookie": self._cookie("", clear=True)})

    def api_get_version(self, _q):
        """Data version: goes up whenever anything is saved (here, on the desktop or another computer)."""
        self._user()
        self._send_json({"v": self.app.watch.poll()})

    def api_get_me(self, _q):
        self._send_json(self._me(self._user()))

    def _administrator(self):
        from ..config import can
        user = self._user()
        if not can(user["role"], "settings"):
            raise WebError("Yetkiniz yok", 403)
        return user

    def api_get_web_admin(self, _q):
        self._administrator()
        self._act = "VIEW"
        self._send_json({"sessions": self.app.list_sessions(), "urls": self.app.urls,
                         "other_urls": self.app.other_urls, "port": self.app.port,
                         "started_at": self.app.started_at, "fingerprint": self.app.fingerprint,
                         "cert_until": self.app.cert_until})

    def api_post_end_sessions(self, _q):
        body = self._body()
        user = self._administrator()
        sid = body.get("sid")
        if not (isinstance(sid, str) and len(sid) == 16) and body != {"all": True}:
            raise WebError("Geçersiz istek")
        self._act = "WRITE"
        self._send_json({"ended": self.app.kick(sid, user["username"])})

    def api_get_integrity(self, _q):
        """Task rules, history / audit-log seals and the database guards (Settings → Task rules on the web)."""
        from .. import seal
        from ..db import health_check
        u = self._administrator()
        self._act = "VIEW"
        defects = health_check(self.app.engine)

        def snapshot(s):
            return {"history": seal.verify(s, seal.HISTORY), "audit": seal.verify(s, seal.AUDIT),
                    "tasks": tasks.integrity(s), "problems": defects}
        self._send_json(self._read(u, snapshot))

    def api_get_support_info(self, _q):
        from ..services import support
        self._administrator()
        self._act = "VIEW"
        self._send_json({"rows": support.system_info(self.app.engine)})

    def api_get_about(self, _q):
        import platform
        from .. import about
        from ..config import AUTHOR, AUTHOR_URL, VERSION
        from ..db import SCHEMA_VERSION
        self._administrator()
        self._act = "VIEW"
        self._send_json({"version": VERSION, "schema": SCHEMA_VERSION, "author": AUTHOR, "author_url": AUTHOR_URL,
                         "runtime": f"Python {platform.python_version()}",
                         "system": f"{platform.system()} {platform.release()} ({platform.machine()})",
                         "tagline": i18n.t(about.TAGLINE), "copyright": i18n.t(about.copyright_line()),
                         "components": [[name, i18n.t(use), i18n.t(lic)] for name, use, lic in about.COMPONENTS],
                         "legal": [{"key": key, "title": title, "tr": about.legal_text(key, "tr"),
                                    "en": about.legal_text(key, "en")} for key, title in about.LEGAL],
                         "packaged": bool(getattr(sys, "frozen", False))})

    def api_get_guide(self, _q):
        import base64
        import hashlib
        import re
        from ..help import manual_html
        self._user()
        self._act = "VIEW"
        source = manual_html()
        hashes = [base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
                  for script in re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)]
        scripts = " ".join(f"'sha256-{digest}'" for digest in hashes) or "'none'"
        csp = ("default-src 'none'; style-src 'unsafe-inline'; img-src data:; "
               f"script-src {scripts}; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        data = source.encode("utf-8")
        self._headers(200, "text/html; charset=utf-8", len(data), {"Cache-Control": "no-store"}, csp=csp)
        self.wfile.write(data)

    def api_post_backup(self, _q):
        from ..db import backup_database
        self._body()
        user = self._administrator()
        self._act = "WRITE"
        path = backup_database(self.app.engine, self.app.data_dir / "backups" / "manual")
        self._write(user, lambda s: auth.audit(s, user["username"], "BACKUP", f"yedek: {path.name}"))
        self._send_json({"file": path.name})

    def _me(self, u: dict) -> dict:
        from ..config import PERMISSIONS, can
        from ..db import get_setting
        with session_scope(self.app.engine) as s:
            company = get_setting(s, "company_name", "")
        return {"username": u["username"], "full_name": u["full_name"], "role": u["role"],
                "role_label": i18n.t(u["role_label"]), "lang": i18n.LANG,
                "can": {p: can(u["role"], p) for p in PERMISSIONS},
                "nav": [{**n, "title": i18n.t(n["title"]), "group": i18n.t(n["group"])} for n in web_pages.nav(u)],
                "hosted": web_pages.hosted(u), "home": web_pages.start_page(u), "id": u["id"], "department_id": u.get("department_id"),
                "company": company}

    def api_post_i18n(self, _q):
        d = self._body()
        texts = [str(x) for x in d.get("texts", [])][:4000]
        self._send_json({"lang": i18n.LANG, "map": {x: i18n.t(x) for x in texts}})

    # ---- API: task attachments ----
    def api_get_file(self, q):
        """An attachment of a task the user may see (download; images open in the browser)."""
        u = self._user()
        path, name = self._read(u, lambda s: tasks.file_path(s, u, int(q["id"])))
        self._detail = name[:80]
        data = path.read_bytes()
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        inline = ctype.startswith("image/") or ctype == "application/pdf"
        from urllib.parse import quote
        disp = f"{'inline' if inline else 'attachment'}; filename*=UTF-8''{quote(name)}"
        self._headers(200, ctype, len(data), {"Content-Disposition": disp, "Cache-Control": "private, no-store"},
                      csp="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'self'")
        self.wfile.write(data)
