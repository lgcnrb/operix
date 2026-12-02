# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Departments (administrator): name, manager (approves the department's completed tasks), people, open / overdue
tasks. A department with tasks is never deleted: it is taken out of use."""
from PyQt6.QtWidgets import QComboBox, QDialog, QFormLayout, QHBoxLayout, QLineEdit, QVBoxLayout

from ...errors import DomainError
from ...models import User
from ...services import departments
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..widgets import Card, button, label


class DepartmentDialog(QDialog):
    def __init__(self, ctx, dept: dict | None, parent=None):
        super().__init__(parent)
        self.ctx, self.dept = ctx, dept
        self.setWindowTitle("Departmanı düzenle" if dept else "Yeni departman")
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(self.windowTitle(), h2=True))
        form = QFormLayout()
        self.name = QLineEdit(dept["name"] if dept else "")
        self.name.setPlaceholderText("örn. Bakım, Üretim, İdari İşler")
        self.manager = QComboBox()
        self.manager.addItem("— yönetici yok —", None)
        from sqlalchemy import select
        with ctx.scope() as s:
            for u in s.scalars(select(User).where(User.active.is_(True), User.role.in_(("ADMIN", "DEPT_MANAGER")))
                               .order_by(User.full_name)):
                self.manager.addItem(u.full_name or u.username, u.id)
        if dept:
            self.manager.setCurrentIndex(max(0, self.manager.findData(dept["manager_id"])))
        for w in (self.name, self.manager):
            w.setMinimumHeight(36)
        form.addRow("Ad", self.name)
        form.addRow("Yönetici", self.manager)
        lay.addLayout(form)
        lay.addWidget(label("Yönetici, rolü 'Departman yöneticisi' veya 'Sistem yöneticisi' olan bir kullanıcıdır; "
                            "departmanın tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine "
                            "gider.", muted=True, wrap=True))
        self.err = label("", wrap=True)
        self.err.hide()
        lay.addWidget(self.err)
        row = QHBoxLayout()
        row.addStretch(1)
        c = button("Vazgeç")
        c.clicked.connect(self.reject)
        ok = button("Kaydet", "check", variant="primary")
        ok.setDefault(True)
        ok.clicked.connect(self.save)
        row.addWidget(c)
        row.addWidget(ok)
        lay.addLayout(row)

    def save(self):
        try:
            with self.ctx.scope() as s:
                if self.dept:
                    departments.update(s, self.dept["id"], self.name.text(), self.manager.currentData(),
                                       self.ctx.username)
                else:
                    departments.create(s, self.name.text(), self.manager.currentData(), self.ctx.username)
        except DomainError as e:
            from ..theme import T
            self.err.setStyleSheet(f"color:{T.c['danger']}; font-weight:600;")
            self.err.setText(str(e))
            self.err.show()
            return
        self.accept()


class DepartmentsPage(Page):
    title = "Departmanlar"
    subtitle = "İşlerin bağlı olduğu birimler ve yöneticileri"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.items: dict[int, dict] = {}
        add = button("Yeni departman", "plus", variant="primary")
        add.clicked.connect(lambda: self.edit(None))
        self.actions.addWidget(add)
        card = Card()
        self.table = make_table(["Departman", "Yönetici", "Kişi", "Açık iş", "Geciken", "Toplam iş", "Durum"],
                                stretch=[0])
        self.table.doubleClicked.connect(lambda _: self.edit(selected_key(self.table)))
        self.table.itemSelectionChanged.connect(self._sel)
        card.body.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.b_edit = button("Düzenle", "edit")
        self.b_edit.clicked.connect(lambda: self.edit(selected_key(self.table)))
        self.b_tasks = button("İşlerini göster", "check-square")
        self.b_tasks.clicked.connect(self.show_tasks)
        self.b_toggle = button("Kullanımdan kaldır", "archive")
        self.b_toggle.clicked.connect(self.toggle)
        for b in (self.b_edit, self.b_tasks, self.b_toggle):
            row.addWidget(b)
        row.addStretch(1)
        card.body.addLayout(row)
        self.body.addWidget(card, 1)

    def refresh(self):
        super().refresh()
        with self.ctx.scope() as s:
            rows = departments.list_departments(s)
        self.items = {d["id"]: d for d in rows}
        set_rows(self.table, [[Cell(d["name"], bold=True), d["manager"] or Cell("yok", "warning"), d["people"],
                               d["open"], Cell(str(d["overdue"]), "danger" if d["overdue"] else None, num=d["overdue"]),
                               d["total"], Cell("Kullanımda" if d["active"] else "Kullanım dışı",
                                                "success" if d["active"] else "muted")] for d in rows],
                 [d["id"] for d in rows], preserve_selection=True)
        self._sel()

    def _sel(self):
        d = self.items.get(selected_key(self.table))
        for b in (self.b_edit, self.b_tasks, self.b_toggle):
            b.setEnabled(d is not None)
        self.b_toggle.setText("Kullanıma al" if d and not d["active"] else "Kullanımdan kaldır")

    def edit(self, dept_id):
        d = self.items.get(dept_id) if dept_id else None
        if DepartmentDialog(self.ctx, d, self).exec():
            self.ctx.ok("Departman kaydedildi")
            self.ctx.data_changed.emit()

    def show_tasks(self):
        did = selected_key(self.table)
        if did:
            self.ctx.navigate.emit("tasks", {"view": "all", "department_id": did})

    def toggle(self):
        d = self.items.get(selected_key(self.table))
        if not d:
            return
        try:
            with self.ctx.scope() as s:
                departments.set_active(s, d["id"], not d["active"], self.ctx.username)
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"{d['name']}: " + ("kullanıma alındı" if not d["active"] else "kullanımdan kaldırıldı"))
        self.ctx.data_changed.emit()
