# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Departments (administrator): name, manager (approves the department's completed tasks), people, open / overdue
tasks, and the units / lines the department works in (Bakım → Wafer, Coating…). A department with tasks is never
deleted: it is taken out of use."""
from PyQt6.QtWidgets import QComboBox, QDialog, QFormLayout, QHBoxLayout, QLineEdit, QVBoxLayout

from ...services import picklists
from ..pick_combo import PickCombo

from ...errors import DomainError
from ...models import User
from ...services import departments
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..widgets import Card, button, dialog_header, divider, label


class DepartmentDialog(QDialog):
    def __init__(self, ctx, dept: dict | None, parent=None):
        super().__init__(parent)
        self.ctx, self.dept = ctx, dept
        self.setWindowTitle("Birimi düzenle" if dept else "Yeni birim")
        self.setMinimumWidth(480)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(12)
        lay.addWidget(dialog_header(
            self.windowTitle(),
            "Birim adı ve onay yetkisine sahip yöneticiyi belirleyin",
            "layers", tone="primary"))
        card = Card()
        form = QFormLayout()
        form.setVerticalSpacing(10)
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
        card.body.addLayout(form)
        card.body.addWidget(label("Yönetici, rolü 'Birim yöneticisi' veya 'Sistem yöneticisi' olan bir kullanıcıdır; "
                                  "birimin tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine "
                                  "gider.", muted=True, wrap=True))
        lay.addWidget(card)
        self.err = label("", wrap=True)
        self.err.setObjectName("loginErr")
        self.err.setProperty("error", True)
        self.err.hide()
        lay.addWidget(self.err)
        lay.addWidget(divider())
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
    title = "Birimler"
    subtitle = "Bakımın birimleri, yöneticileri ve hatları / bölgeleri"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.items: dict[int, dict] = {}
        add = button("Yeni birim", "plus", variant="primary")
        add.clicked.connect(lambda: self.edit(None))
        self.actions.addWidget(add)
        card = Card("Birimler", "Birime tıklayınca bağlı hatlar / bölgeler sağda açılır", icon_name="layers")
        self.table = make_table(["Birim", "Yönetici", "Kişi", "Hat", "Açık iş", "Geciken", "Toplam iş"],
                                stretch=[0])
        self.table.doubleClicked.connect(lambda _: self.edit(selected_key(self.table)))
        self.table.itemSelectionChanged.connect(self._sel)
        card.body.addWidget(self.table, 1)
        card.body.addWidget(divider())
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
        split = QHBoxLayout()
        split.setSpacing(14)
        split.addWidget(card, 1)
        units = self._units_card()
        units.setMaximumWidth(500)                         # the units of one unit: narrow; the table gets the room
        units.setMinimumWidth(380)
        split.addWidget(units)
        self.body.addLayout(split, 1)

    # ---------- units / lines of the selected department ----------
    def _units_card(self) -> Card:
        self.u_card = Card("Hatlar / bölgeler", "Birim seçin", icon_name="pin")
        self.u_table = make_table(["Hat / bölge", "Açık iş", "Ortak olduğu"], stretch=[0])
        self.u_card.body.addWidget(self.u_table, 1)
        add = QHBoxLayout()
        self.u_pick = PickCombo(self.ctx, picklists.PLACE, none_text="— hat / bölge seçin —")
        self.u_pick.set_department(None, only=False)
        self.u_pick.added.connect(lambda _n: self._units_changed())          # a new one: already in this department
        self.u_add = button("Ekle", "plus", variant="primary", tip="Seçilen hattı / bölgeyi bu birime ekle")
        self.u_add.clicked.connect(self.add_unit)
        add.addWidget(self.u_pick, 1)
        add.addWidget(self.u_add)
        self.u_card.body.addLayout(add)
        self.u_remove = button("Birimden çıkar", "x")
        self.u_remove.clicked.connect(self.remove_unit)
        self.u_card.body.addWidget(self.u_remove)
        self.u_card.body.addWidget(label("Listede + ile yeni hat / bölge açabilirsiniz; bu birime eklenir. Hiçbir "
                                         "birime bağlı olmayan hat tüm birimlerde ortak kullanılır. Çıkarmak "
                                         "işlere dokunmaz.", muted=True, wrap=True))
        self.u_table.itemSelectionChanged.connect(self._unit_sel)
        return self.u_card

    def _fill_units(self):
        d = self.items.get(selected_key(self.table))
        self.u_pick.set_department(d["id"] if d else None, only=False)
        rows = []
        if d:
            with self.ctx.scope() as s:
                rows = picklists.department_places(s, d["id"])
        self.u_card.title.setText(f"Hatlar / bölgeler · {d['name']}" if d else "Hatlar / bölgeler")
        self.u_card.sub.setText(f"{len(rows)} hat / bölge" if d else "Birim seçin")
        set_rows(self.u_table, [[Cell(r["name"], bold=True), r["open"],
                                 Cell(", ".join(r["others"]) or "—", "muted")]
                                for r in rows], [r["name"] for r in rows], preserve_selection=True)
        for w in (self.u_pick, self.u_add):
            w.setEnabled(d is not None)
        self._unit_sel()

    def _unit_sel(self):
        self.u_remove.setEnabled(selected_key(self.u_table) is not None)

    def _units_changed(self):
        self.ctx.data_changed.emit()

    def add_unit(self):
        d = self.items.get(selected_key(self.table))
        name = self.u_pick.value()
        if not d or not name:
            return self.ctx.fail("Önce listeden bir hat / bölge seçin ya da + ile yenisini açın")
        try:
            with self.ctx.scope() as s:
                done = picklists.link_place(s, name, d["id"], True, self.ctx.username)
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"{d['name']}: {name} eklendi" if done else f"{name} zaten bu birimde")
        self.u_pick.set_value("")
        self._units_changed()

    def remove_unit(self):
        d = self.items.get(selected_key(self.table))
        name = selected_key(self.u_table)
        if not d or not name:
            return
        try:
            with self.ctx.scope() as s:
                picklists.link_place(s, name, d["id"], False, self.ctx.username)
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"{d['name']}: {name} çıkarıldı")
        self._units_changed()

    def refresh(self):
        super().refresh()
        with self.ctx.scope() as s:
            rows = departments.list_departments(s)
        self.items = {d["id"]: d for d in rows}
        first = selected_key(self.table) is None and rows
        set_rows(self.table, [[Cell(d["name"], bold=True) if d["active"] else
                               Cell(f"{d['name']} · kullanım dışı", "muted"),
                               d["manager"] or Cell("yok", "warning"), d["people"],
                               d["places"] or Cell("—", "muted", num=0), d["open"],
                               Cell(str(d["overdue"]), "danger" if d["overdue"] else None, num=d["overdue"]),
                               d["total"]] for d in rows],
                 [d["id"] for d in rows], preserve_selection=True)
        if first:
            self.table.selectRow(0)                     # its units are shown at once
        self._sel()

    def _sel(self):
        d = self.items.get(selected_key(self.table))
        for b in (self.b_edit, self.b_tasks, self.b_toggle):
            b.setEnabled(d is not None)
        self.b_toggle.setText("Kullanıma al" if d and not d["active"] else "Kullanımdan kaldır")
        self._fill_units()

    def edit(self, dept_id):
        d = self.items.get(dept_id) if dept_id else None
        if DepartmentDialog(self.ctx, d, self).exec():
            self.ctx.ok("Birim kaydedildi")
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
