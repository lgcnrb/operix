# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Assign catalog lines and machines to an engineer without changing historical tasks."""
from PyQt6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QListWidget, QVBoxLayout

from ..errors import DomainError
from ..services import engineer_areas, picklists
from .pick_combo import PickCombo
from .widgets import button, label


class EngineerAreaDialog(QDialog):
    def __init__(self, ctx, user, parent=None):
        super().__init__(parent)
        self.ctx, self.uid = ctx, user["id"]
        self.setWindowTitle("Ekip lideri sorumlulukları")
        self.resize(540, 420)
        layout = QVBoxLayout(self)
        layout.addWidget(label(user["full_name"], h2=True))
        layout.addWidget(label("Bir hat seçin. Ekip lideri belirli makinelerde çalışıyorsa her makineyi ayrı atayın.",
                               wrap=True))
        self.place = PickCombo(ctx, picklists.PLACE, none_text="Hat seçin")
        self.machine = PickCombo(ctx, picklists.MACHINE, none_text="Hat geneli / makine seçilmedi")
        fields = QFormLayout()
        fields.addRow("Hat / bölge", self.place)
        fields.addRow("Makine / ekipman", self.machine)
        layout.addLayout(fields)
        self.items = QListWidget()
        layout.addWidget(self.items, 1)
        self.message = label("", wrap=True)
        layout.addWidget(self.message)
        actions = QHBoxLayout()
        add = button("Sorumluluk ata", "plus", variant="primary")
        add.clicked.connect(lambda: self.change(True))
        remove = button("Atamayı kaldır")
        remove.clicked.connect(lambda: self.change(False))
        close = button("Kapat")
        close.clicked.connect(self.accept)
        for b in (add, remove, close):
            actions.addWidget(b)
        layout.addLayout(actions)
        self.reload()

    def reload(self):
        with self.ctx.scope() as s:
            self.rows = engineer_areas.assignments(s, self.uid)
        self.items.clear()
        for row in self.rows:
            self.items.addItem(row["place"] + " · " + (row["machine"] or "Hat geneli"))

    def change(self, active):
        if active:
            place, machine = self.place.value(), self.machine.value()
        else:
            index = self.items.currentRow()
            if index < 0:
                self.message.setText("Önce bir atama seçin")
                return
            place, machine = self.rows[index]["place"], self.rows[index]["machine"]
        try:
            with self.ctx.scope() as s:
                engineer_areas.change(s, self.ctx.user, self.uid, place, machine, active=active)
        except DomainError as e:
            self.message.setText(str(e))
            return
        self.message.setText("Sorumluluklar güncellendi")
        self.reload()
        self.ctx.data_changed.emit()
