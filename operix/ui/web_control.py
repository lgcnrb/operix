# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Desktop side of the built-in web server: on / off and port per computer (QSettings — the database may be shared
by several PCs, only the chosen one serves), start / stop with the app, and a refresh of the open window after a write
from the web. Owned by AppController, so it keeps serving while the app runs in the notification area."""
from PyQt6.QtCore import QObject, QSettings, pyqtSignal

from .. import log as applog
from ..config import APP_ORG, DATA_DIR

_log = applog.get("web")
KEY_ON, KEY_PORT = "web/enabled", "web/port"
KEY_ALIAS = "web/local_alias"
_INSTANCE: "WebControl | None" = None


def instance() -> "WebControl | None":
    """The running app's controller (None in tests / after the app object is gone)."""
    try:
        if _INSTANCE is not None:
            _INSTANCE.objectName()                      # raises RuntimeError if the Qt object was deleted
        return _INSTANCE
    except RuntimeError:
        return None


class WebControl(QObject):
    changed = pyqtSignal()                 # data written from the web (delivered in the GUI thread)
    status_changed = pyqtSignal()
    _ping = pyqtSignal()                   # emitted from a server thread → queued to the GUI thread

    def __init__(self, engine, parent=None):
        super().__init__(parent)
        global _INSTANCE
        _INSTANCE = self
        self.engine = engine
        self.server = None
        self.error = ""
        self._ping.connect(self.changed)

    # ---- settings (this computer) ----
    @staticmethod
    def enabled() -> bool:
        return str(QSettings(APP_ORG, "OPERIX").value(KEY_ON, "0")) == "1"

    @staticmethod
    def port() -> int:
        from ..web.server import DEFAULT_PORT
        try:
            return int(QSettings(APP_ORG, "OPERIX").value(KEY_PORT, DEFAULT_PORT))
        except (TypeError, ValueError):
            return DEFAULT_PORT

    @staticmethod
    def alias() -> str:
        return str(QSettings(APP_ORG, "OPERIX").value(KEY_ALIAS, ""))

    def configure(self, on: bool, port: int, alias: str | None = None):
        qs = QSettings(APP_ORG, "OPERIX")
        if alias is not None:
            from ..web.tls import local_alias
            qs.setValue(KEY_ALIAS, local_alias(alias))
        qs.setValue(KEY_ON, "1" if on else "0")
        qs.setValue(KEY_PORT, int(port))
        self.apply()

    # ---- life cycle ----
    def apply(self):
        """Starts / stops / restarts the server to match the settings."""
        want, port, alias = self.enabled(), self.port(), self.alias()
        if self.server and (not want or self.server.port != port or self.server.alias != alias):
            self.stop()
        if want and not self.server:
            from ..web.server import WebServer
            srv = WebServer(self.engine, DATA_DIR, port, on_change=self._ping.emit, alias=alias)
            try:
                srv.start()
            except OSError as e:
                self.error = f"Web arayüzü başlatılamadı (port {port}): {e.strerror or e}"
                _log.error("WEB | %s", self.error)
                self.status_changed.emit()
                return
            self.server, self.error = srv, ""
        self.status_changed.emit()

    def stop(self):
        if self.server:
            self.server.stop()
            self.server = None
        self.status_changed.emit()

    @property
    def running(self) -> bool:
        return self.server is not None and self.server.running

    @property
    def urls(self) -> list[str]:
        return self.server.urls if self.running else []

    @property
    def fingerprint(self) -> str:
        return self.server.fingerprint if self.server else ""


def qr_pixmap(text: str, side: int):
    """QR of the web address (to open it on a phone by scanning)."""
    import qrcode
    from PyQt6.QtCore import QRectF, Qt
    from PyQt6.QtGui import QColor, QPainter, QPixmap
    qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(text)
    qr.make(fit=True)
    m = qr.get_matrix()
    pm = QPixmap(side, side)
    pm.fill(Qt.GlobalColor.white)
    p = QPainter(pm)
    cell = (side - 12) / len(m)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#000000"))
    for y, row in enumerate(m):
        for x, on in enumerate(row):
            if on:
                p.drawRect(QRectF(6 + x * cell, 6 + y * cell, cell + 0.3, cell + 0.3))
    p.end()
    return pm
