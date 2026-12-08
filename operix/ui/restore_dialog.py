# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Restore from a backup (Settings → Data and backup): what the backup contains, the administrator's password again,
then the database is replaced and the app closes."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QDialog, QHBoxLayout, QLineEdit, QMessageBox, QVBoxLayout

from .widgets import button, label


class ConfirmDialog(QDialog):
    """The administrator's password again."""

    def __init__(self, title: str, text: str, action: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(440)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 20, 22, 18)
        lay.setSpacing(10)
        lay.addWidget(label(title, h2=True))
        lay.addWidget(label(text, wrap=True))
        lay.addWidget(label("Yönetici parolanız", muted=True))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        lay.addWidget(self.password)
        row = QHBoxLayout()
        row.addStretch(1)
        cancel = button("Vazgeç")
        cancel.clicked.connect(self.reject)
        cancel.setAutoDefault(False)
        self.ok = button(action, "lock", variant="primary")
        self.ok.clicked.connect(self.accept)
        row.addWidget(cancel)
        row.addWidget(self.ok)
        lay.addSpacing(4)
        lay.addLayout(row)
        self.password.textChanged.connect(lambda t: self.ok.setEnabled(bool(t)))
        self.ok.setEnabled(False)
        self.password.setFocus()


def _alone(ctx, work):
    """Runs work() on the GUI thread without handling events: no timer may write while the database is replaced. The
    web server is stopped; it comes back if nothing was changed."""
    from . import web_control
    web = web_control.instance()
    if web is not None:
        web.stop()
    ctx.closing = True                               # no heartbeat: the new database does not know this session
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        return work()
    except BaseException:
        ctx.closing = False
        if web is not None:
            web.apply()
        raise
    finally:
        QApplication.restoreOverrideCursor()


def run_restore(parent, ctx, path: str, text: str):
    """text: what the backup contains."""
    from ..services import restore
    from ..db import restore_attachments_preview
    from ..i18n import t
    try:
        available, copies, missing = restore_attachments_preview(path)
    except (OSError, ValueError) as e:
        return ctx.fail(str(e))
    text += "\n\n" + t(f"İş ekleri: {available} mevcut · {copies} yedekten kopyalanacak · {len(missing)} eksik")
    if missing:
        text += "\n" + t("Eksik ekler açılamayacak. Yedeğin files klasörünü getirebilir veya bu ekler olmadan devam edebilirsiniz.")
    action = "Eksik eklerle geri yükle" if missing else "Geri yükle"
    ask = ConfirmDialog("Yedekten geri yükle", text, action, parent=parent)
    if ask.exec() != QDialog.DialogCode.Accepted:
        return
    try:
        safety = _alone(ctx, lambda: restore.restore(ctx.engine, ctx.username, ask.password.text(), path,
                                                     ctx.session_id, allowed_missing=missing))
    except Exception as e:  # noqa: BLE001
        return ctx.fail(f"Geri yükleme başarısız: {e}")
    QMessageBox.information(parent, "Geri yüklendi",
                            f"Veritabanı geri yüklendi.\nÖnceki durumun yedeği: {safety}\n\nUygulama şimdi kapanacak.")
    QApplication.instance().quit()
