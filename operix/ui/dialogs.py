# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""User dialogs: new / edit user, reset password."""
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLineEdit, QVBoxLayout)

from ..config import ROLES
from ..services import auth
from .widgets import button, label


def _err_label() -> object:
    e = label("", wrap=True)
    e.setProperty("error", True)
    return e


def _show_err(lb, msg: str):
    lb.setText(msg)
    lb.style().unpolish(lb)
    lb.style().polish(lb)


def _password_row(edit: QLineEdit) -> QHBoxLayout:
    """Password box + Generate + Show + Copy. A temporary password may be visible so the admin can pass it on."""
    from PyQt6.QtWidgets import QApplication
    edit.setEchoMode(QLineEdit.EchoMode.Password)
    edit.setMinimumHeight(36)
    row = QHBoxLayout()
    row.addWidget(edit, 1)
    gen = button("Oluştur", "refresh", tip="Kurala uyan rastgele geçici parola üret")
    show = QCheckBox("Göster")
    copy = button("", "copy", variant="ghost", tip="Panoya kopyala")

    def make():
        edit.setText(auth.generate_password())
        show.setChecked(True)
    gen.clicked.connect(make)
    show.toggled.connect(lambda on: edit.setEchoMode(QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
    copy.clicked.connect(lambda: QApplication.clipboard().setText(edit.text()))
    for w in (gen, show, copy):
        row.addWidget(w)
    return row


class UserDialog(QDialog):
    """New user / edit. When a role is chosen, that role's permissions are explained."""

    def __init__(self, ctx, user: dict | None = None, parent=None):
        from ..config import ROLE_INFO
        super().__init__(parent)
        self.ctx, self.user = ctx, user
        self.role_info = ROLE_INFO
        self.setWindowTitle("Kullanıcıyı düzenle" if user else "Yeni kullanıcı")
        self.setMinimumWidth(620)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(self.windowTitle(), h2=True))
        form = QFormLayout()
        form.setVerticalSpacing(10)
        self.username, self.full = QLineEdit(), QLineEdit()
        self.username.setPlaceholderText("örn. ayse.k  (harf, rakam, . veya _ · en az 3)")
        self.full.setPlaceholderText("Ad soyad")
        self.role = QComboBox()
        for k, v in ROLES.items():
            self.role.addItem(v, k)
        self.role.setCurrentIndex(self.role.findData("STAFF"))
        self.dept = QComboBox()
        self.dept.addItem("— birim yok —", None)
        from ..services import departments
        with ctx.scope() as s:
            for did, name in departments.names(s):
                self.dept.addItem(name, did)
        self.email = QLineEdit()
        self.email.setPlaceholderText("ad.soyad@ornek.com · iş bildirimleri buraya gider (isteğe bağlı)")
        self.role_desc = label("", muted=True, wrap=True)
        self.role.currentIndexChanged.connect(self._role_changed)
        self.pw = QLineEdit()
        self.active = QCheckBox("Hesap aktif (giriş yapabilir)")
        self.active.setChecked(True)
        self.must_change = QCheckBox("Bir sonraki girişte parolasını değiştirsin")
        self.web = QCheckBox("Web arayüzüne girebilir (telefon / tablet / tarayıcı)")
        self.web.setToolTip("Ayarlar → Web arayüzü açıkken bu kullanıcı tarayıcıdan aynı yetkilerle giriş yapabilir")
        for w in (self.username, self.full, self.role, self.dept, self.email):
            w.setMinimumHeight(36)
        form.addRow("Kullanıcı adı", self.username)
        form.addRow("Ad soyad", self.full)
        form.addRow("Rol", self.role)
        form.addRow("", self.role_desc)
        form.addRow("Birim", self.dept)
        form.addRow("E-posta", self.email)
        self_edit = bool(user) and user["username"] == ctx.username
        if user:
            self.username.setText(user["username"])
            self.username.setEnabled(False)
            self.full.setText(user["full_name"])
            self.role.setCurrentIndex(self.role.findData(user["role"]))
            self.active.setChecked(user["active"])
            self.must_change.setChecked(user["must_change"])
            self.web.setChecked(user.get("web_access", False))
            i = self.dept.findData(user.get("department_id"))
            if i < 0 and user.get("department_id"):           # a department out of use: still shown, kept
                self.dept.addItem(user.get("department") or "(kullanım dışı)", user["department_id"])
                i = self.dept.count() - 1
            self.dept.setCurrentIndex(max(0, i))
            self.email.setText(user.get("email", ""))
            form.addRow("", self.active)
            form.addRow("", self.must_change)
            form.addRow("", self.web)
            if self_edit:     # so nobody locks themselves out
                self.active.setEnabled(False)
                self.role.setEnabled(user["role"] != "ADMIN")
                self.active.setToolTip("Kendi hesabınızı pasife alamazsınız")
        else:
            form.addRow("Geçici parola", _password_row(self.pw))
            form.addRow("", self.web)
        lay.addLayout(form)
        self._pages_box(lay, user)
        if not user:
            lay.addWidget(label("Kullanıcı ilk girişte parolasını değiştirmek zorunda kalır. Geçici parolayı "
                                "kullanıcıya güvenli bir yoldan iletin.", muted=True, wrap=True))
        self.err = _err_label()
        lay.addWidget(self.err)
        row = QHBoxLayout()
        row.addStretch(1)
        c = button("Vazgeç")
        c.clicked.connect(self.reject)
        row.addWidget(c)
        ok = button("Kaydet", "check", variant="primary")
        ok.setDefault(True)
        ok.clicked.connect(self.save)
        row.addWidget(ok)
        lay.addLayout(row)
        self._role_changed()
        (self.full if user else self.username).setFocus()

    def _role_changed(self, *_):
        self.role_desc.setText(self.role_info.get(self.role.currentData(), ""))
        # a wrapped label in a form keeps the height of one line: give it the height its text needs
        width = max(self.role.width(), self.minimumWidth() - 180)
        self.role_desc.setMinimumHeight(self.role_desc.heightForWidth(width))
        self.adjustSize()
        if hasattr(self, "page_checks"):
            self._fill_pages(default=True)

    # ---- pages this user sees (the administrator chooses; role default otherwise)
    def _pages_box(self, lay, user):
        from PyQt6.QtWidgets import QGridLayout, QGroupBox
        from ..navigation import NAV
        box = QGroupBox("Açık sayfalar")
        v = QVBoxLayout(box)
        v.addWidget(label("Kullanıcının menüsünde görünen sayfalar. İşaretlenmeyen sayfa menüde çıkmaz ve açılamaz. "
                          "Yönetici her sayfayı görür.", muted=True, wrap=True))
        self.page_grid = QGridLayout()
        self.page_grid.setHorizontalSpacing(18)
        from ..navigation import NOT_CHOSEN
        self.page_checks: dict[str, QCheckBox] = {key: QCheckBox(title) for key, title, *_r in NAV
                                                  if key not in NOT_CHOSEN}      # part of Settings, not a page
        v.addLayout(self.page_grid)
        reset = button("Rol varsayılanına dön", "refresh", variant="ghost")
        reset.clicked.connect(lambda: self._fill_pages(default=True))
        v.addWidget(reset)
        lay.addWidget(box)
        self._chosen = user.get("pages") if user else None
        self._fill_pages(default=False)

    def _fill_pages(self, default: bool):
        from ..navigation import ALWAYS, pages_for, permitted
        role = self.role.currentData()
        allowed = set(permitted(role))
        shown = set(pages_for({"role": role, "pages": None if default else self._chosen}))
        for cb in self.page_checks.values():
            self.page_grid.removeWidget(cb)
        i = 0
        for key, cb in self.page_checks.items():          # only the pages the role may open, no gaps
            cb.setVisible(key in allowed)
            if key in allowed:
                self.page_grid.addWidget(cb, i // 3, i % 3)
                i += 1
            cb.setChecked(key in shown)
            cb.setEnabled(role != "ADMIN" and key not in ALWAYS)

    def _pages_value(self):
        """None when it equals the role default (follows later default changes), else the chosen list."""
        from ..navigation import pages_for
        role = self.role.currentData()
        chosen = [k for k, cb in self.page_checks.items() if cb.isVisible() and cb.isChecked()]
        return None if set(chosen) == set(pages_for({"role": role, "pages": None})) else chosen

    def save(self):
        try:
            with self.ctx.scope() as s:
                if self.user:
                    auth.update_user(s, self.user["id"], self.full.text(), self.role.currentData(),
                                     self.active.isChecked(), self.ctx.username, must_change=self.must_change.isChecked(),
                                     web_access=self.web.isChecked(), department_id=self.dept.currentData(),
                                     email=self.email.text())
                    uid = self.user["id"]
                else:
                    uid = auth.create_user(s, self.username.text(), self.full.text(), self.role.currentData(),
                                           self.pw.text(), actor=self.ctx.username, must_change=True,
                                           web_access=self.web.isChecked(), department_id=self.dept.currentData(),
                                           email=self.email.text()).id
                auth.set_user_pages(s, uid, self._pages_value(), self.ctx.username)
        except auth.AuthError as e:
            return _show_err(self.err, str(e))
        self.accept()


class ResetPasswordDialog(QDialog):
    """Sets a temporary password; also unlocks. The user sets their own password at the next sign-in."""

    def __init__(self, ctx, user: dict, parent=None):
        super().__init__(parent)
        self.ctx, self.user = ctx, user
        self.setWindowTitle("Parola sıfırla")
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(f"{user['full_name']} ({user['username']}) için geçici parola", h2=True))
        self.pw = QLineEdit()
        self.pw.setPlaceholderText("En az 8 karakter, harf ve rakam · Oluştur ile üretebilirsiniz")
        lay.addLayout(_password_row(self.pw))
        lay.addWidget(label("Hesap kilitliyse kilit de açılır. Kullanıcı bir sonraki girişte yeni parolasını belirler.",
                            muted=True, wrap=True))
        self.err = _err_label()
        lay.addWidget(self.err)
        row = QHBoxLayout()
        row.addStretch(1)
        c = button("Vazgeç")
        c.clicked.connect(self.reject)
        row.addWidget(c)
        ok = button("Sıfırla", "lock", variant="primary")
        ok.clicked.connect(self.save)
        row.addWidget(ok)
        lay.addLayout(row)

    def save(self):
        try:
            with self.ctx.scope() as s:
                auth.reset_password(s, self.user["id"], self.pw.text(), self.ctx.username)
        except auth.AuthError as e:
            return _show_err(self.err, str(e))
        self.accept()
