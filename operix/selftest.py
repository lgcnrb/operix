# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Installation check: `OPERIX.exe --selftest` (or `python run.py --selftest`).

Runs the main parts of the app on a temporary database: database + guards, a task through its whole flow (create,
start, complete, approve, history seal), Excel export, email summary, SVG icon, main window, web server. Does not touch
real data. The result is written to `selftest.txt` (and to the console if there is one); exit code 0 = success.
"""
import sys
import tempfile
import traceback
from pathlib import Path



def _need(ok, msg="") -> None:
    """Instead of assert: asserts are stripped when the package is compiled with -OO; the self-test must still check."""
    if not ok:
        raise AssertionError(msg or "denetim başarısız")

def run(report: str | None = None) -> int:
    lines, ok = [], True

    def step(name, fn):
        nonlocal ok
        try:
            r = fn()
            lines.append(f"[ OK ] {name}" + (f" — {r}" if r else ""))
        except Exception as e:
            ok = False
            lines.append(f"[HATA] {name} — {e}\n{traceback.format_exc()}")

    tmp = Path(tempfile.mkdtemp(prefix="operix_selftest_"))
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv[:1])
    from .config import VERSION
    from .db import health_check, init_db, make_engine, session_scope
    eng = make_engine(f"sqlite:///{tmp / 'test.db'}")
    st = {}

    def db():
        init_db(eng)
        problems = health_check(eng)
        _need(not problems, problems)
        from . import seal
        if getattr(sys, "frozen", False):           # a package must carry the real seal keys (not the dev keys)
            _need(seal.KEY_SOURCE == "build", f"mühür anahtarları pakette değil ({seal.KEY_SOURCE})")
        return f"şema + korumalar · mühür anahtarı: {seal.KEY_SOURCE}"

    def task_flow():
        from datetime import date, timedelta
        from . import seal
        from .services import auth, departments, tasks
        with session_scope(eng) as s:
            u = auth.create_user(s, "selftest", "Self Test", "ADMIN", "Selftest123!")
            s.flush()
            d = departments.create(s, "Test", u.id, "selftest")
            me = auth.user_dict(u)
            tid = tasks.create_task(s, me, title="Deneme işi", department_id=d, owner_id=u.id,
                                    plan_start=date.today() - timedelta(days=2), plan_end=date.today())
            tasks.start_task(s, me, tid, date.today() - timedelta(days=2))
            _need(tasks.complete_task(s, me, tid, result="Yapıldı, kontrol edildi") == tasks.DONE)
            _need(not tasks.integrity(s), "iş tutarlılığı")
            for chain in seal.CHAINS.values():
                _need(seal.verify(s, chain)["ok"], f"mühür {chain.table}")
            st["user"] = me
        return "oluştur · başlat · tamamla · onay · mühür"

    def excel():
        from .services import excel, mailer, tasks
        with session_scope(eng) as s:
            rows = tasks.list_tasks(s, st["user"], view="all")
            excel.export_tasks(rows, str(tmp / "isler.xlsx"), tasks.summary(s, st["user"]))
            mailer.build_summary(s)
            mailer.build_weekly(s)
        return "iş listesi · günlük özet · haftalık rapor"

    def ui():
        from .ui.app_icon import app_icon
        from .ui.theme import apply_theme
        _need(not app_icon().isNull())
        from .ui import icons                      # are icons really drawn (is the SVG image plug-in in the package)
        img = icons.pixmap("check-square", "#FF0000", 24).toImage()
        _need(any(img.pixelColor(x, y).alpha() > 0 for x in range(img.width()) for y in range(img.height())))
        apply_theme(app, "light")
        from .ui.base import Context
        from .ui.main_window import MainWindow
        w = MainWindow(Context(eng, st["user"]), app)
        for key in list(w.nav_buttons):
            w.go(key)
        w.grab()
        w.close()
        return f"ana pencere · {len(w.nav_buttons)} sayfa"

    def web():
        """Built-in web UI in the package: TLS certificate, HTTPS server, the page files (operix/web/static)."""
        import ssl
        import urllib.request
        from .web.server import WebServer
        srv = WebServer(eng, tmp / "data", port=0, host="127.0.0.1")
        srv.start()
        try:
            ctx = ssl.create_default_context(cafile=str(tmp / "data" / "web" / "cert.pem"))
            ctx.check_hostname = False                  # 127.0.0.1 is in the certificate; the chain itself is verified
            with urllib.request.urlopen(f"https://127.0.0.1:{srv.port}/", context=ctx, timeout=15) as r:
                page = r.read()
            _need(b"app.js" in page, "web sayfası pakette yok")
        finally:
            srv.stop()
        return f"https · sertifika {srv.fingerprint[:12]}"

    lines.append(f"OPERIX {VERSION} öz denetim · {sys.version.split()[0]}"
                 + (" · paket" if getattr(sys, "frozen", False) else ""))
    for name, fn in (("Veritabanı", db), ("İş akışı", task_flow), ("Excel ve e-posta", excel), ("Arayüz", ui),
                     ("Web arayüzü", web)):
        step(name, fn)
    lines.append("SONUÇ: " + ("BAŞARILI" if ok else "BAŞARISIZ"))
    text = "\n".join(lines)
    eng.dispose()
    out = Path(report) if report else tmp / "selftest.txt"
    try:
        out.write_text(text, encoding="utf-8")
    except OSError:
        pass
    try:
        if sys.stdout is not None:
            print(text, flush=True)
    except (OSError, ValueError):                        # closed output or a letter it cannot write: the report file
        pass                                             # has the text, the result must not change
    return 0 if ok else 1
