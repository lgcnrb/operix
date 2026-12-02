# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Excel → tasks in one window: choose the file → see what will happen to every row (nothing is written yet) → map the
owner codes, untick or correct a row → Import. The rules are in services/task_import.py."""
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QGridLayout, QHBoxLayout,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from ..errors import DomainError
from ..services import departments, picklists, task_import, tasks
from .base import make_table
from .pick_combo import PickCombo
from .task_dialogs import _pydate, date_edit
from .theme import T, qcolor
from .widgets import Card, button, label

def _brush(name: str) -> QBrush:
    """A theme colour by name (text, faint…) or tone (success, warning…)."""
    return QBrush(qcolor(T.c[name] if name in T.c and isinstance(T.c[name], str) else T.tone(name)[0]))


LEVEL = {"ok": ("✓", "success", "Aktarılmaya hazır"), "warn": ("⚠", "warning", "Düzeltilerek aktarılacak"),
         "skip": ("✕", "muted", "Aktarılmayacak")}


class TaskImportDialog(QDialog):
    def __init__(self, ctx, parent=None, path: str | None = None):
        super().__init__(parent)
        self.ctx, self.preview, self.result_ = ctx, None, None
        self.setWindowTitle("Excel'den iş aktar")
        self.setMinimumSize(1000, 680)
        self.resize(1240, 800)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 18)
        lay.setSpacing(12)
        lay.addWidget(label("Excel'den iş aktar", h2=True))
        lay.addWidget(label("Dosyayı seçin: her satırın ne olacağı aşağıda gösterilir, siz 'Aktar' diyene kadar hiçbir "
                            "şey kaydedilmez. Aynı dosyayı yeniden aktarmak iş çoğaltmaz.", muted=True, wrap=True))
        top = QHBoxLayout()
        pick = button("Excel dosyası seç…", "upload", variant="primary")
        pick.clicked.connect(self.choose)
        self.file_lbl = label("Dosya seçilmedi", muted=True)
        tpl = button("Boş şablon indir", "download", variant="ghost",
                     tip="Aktarımın tanıdığı sütunlar ve açılır listelerle boş bir iş planı")
        tpl.clicked.connect(self.save_template)
        top.addWidget(pick)
        top.addWidget(self.file_lbl, 1)
        top.addWidget(tpl)
        lay.addLayout(top)

        self.body = QWidget()
        bl = QVBoxLayout(self.body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(12)
        row = QHBoxLayout()
        row.setSpacing(14)
        where = Card("Nereye", "Tüm satırlar bu departmana girer; birim / hat Excel'de yoksa buradaki kullanılır")
        form = QFormLayout()
        self.dept = QComboBox()
        self.dept.setMinimumHeight(36)
        with ctx.scope() as s:
            depts = departments.names(s)
            self._users = tasks.assignable_users(s, ctx.user)
        admin = ctx.user["role"] == "ADMIN"
        for did, name in depts:
            if admin or did == ctx.user.get("department_id"):
                self.dept.addItem(name, did)
        if not self.dept.count():
            self.dept.addItem("— departman yok —", None)
        own = self.dept.findData(ctx.user.get("department_id"))
        self.dept.setCurrentIndex(max(0, own))
        self.place = PickCombo(ctx, picklists.PLACE, none_text="— birim / hat seçilmedi —")
        self.place.set_department(self.dept.currentData())
        self.dept.currentIndexChanged.connect(lambda *_: self.place.set_department(self.dept.currentData()))
        form.addRow("Departman", self.dept)
        form.addRow("Birim / hat", self.place)
        where.body.addLayout(form)
        row.addWidget(where, 1)
        self.owner_card = Card("Sorumlular", "Excel'deki her sorumlu kodunu bir kullanıcıya eşleyin; seçiminiz sonraki "
                                             "aktarımda hatırlanır")
        self.owner_grid = QGridLayout()
        self.owner_grid.setHorizontalSpacing(10)
        self.owner_card.body.addLayout(self.owner_grid)
        row.addWidget(self.owner_card, 1)
        bl.addLayout(row)
        sumrow = QHBoxLayout()
        self.summary = label("", wrap=True)
        self.summary.setTextFormat(Qt.TextFormat.RichText)
        self.only_warn = QCheckBox("Yalnız uyarılı ve atlanan satırları göster")
        self.only_warn.toggled.connect(self._filter)
        sumrow.addWidget(self.summary, 1)
        sumrow.addWidget(self.only_warn)
        bl.addLayout(sumrow)
        self.table = make_table(["Aktar", "", "Satır", "İş tanımı", "Sorumlu", "Başlangıç", "Plan bitiş", "Olacak durum",
                                 "Açıklama"], stretch=[3, 8], widths={0: 64, 1: 36, 2: 60, 6: 130})
        self.table.setSortingEnabled(False)
        self.table.setWordWrap(True)
        self.table.itemChanged.connect(self._toggled)
        bl.addWidget(self.table, 1)
        lay.addWidget(self.body, 1)
        self.body.setVisible(False)

        bar = QHBoxLayout()
        bar.addStretch(1)
        c = button("Vazgeç")
        c.clicked.connect(self.reject)
        self.ok_btn = button("Aktar", "check", variant="primary")
        self.ok_btn.clicked.connect(self.run_import)
        self.ok_btn.setEnabled(False)
        bar.addWidget(c)
        bar.addWidget(self.ok_btn)
        lay.addLayout(bar)
        if path:
            self.load(path)

    # ---- file ----
    def choose(self):
        path, _ = QFileDialog.getOpenFileName(self, "İş planı (Excel)", str(Path.home()), "Excel (*.xlsx *.xlsm)")
        if path:
            self.load(path)

    def load(self, path: str):
        try:
            with self.ctx.scope() as s:
                self.preview = task_import.read(s, self.ctx.user, path)
        except DomainError as e:
            self.preview = None
            self.body.setVisible(False)
            self.ok_btn.setEnabled(False)
            self.file_lbl.setText(f"<span style='color:{T.c['danger']}'>{e}</span>")
            return
        pv = self.preview
        found = ", ".join(task_import.FIELDS[f] for f in task_import.FIELDS if f in pv.columns)
        self.file_lbl.setText(f"<b>{Path(path).name}</b> · {pv.sheet} sayfası · tanınan sütunlar: {found}")
        self._fill_owners()
        self._fill_rows()
        self.body.setVisible(True)

    def save_template(self):
        path, _ = QFileDialog.getSaveFileName(self, "Boş iş planı", str(Path.home() / "is_plani_sablonu.xlsx"),
                                              "Excel (*.xlsx)")
        if path:
            self.ctx.save_file(lambda: task_import.template(path), "Boş iş planı kaydedildi")

    # ---- owners ----
    def _fill_owners(self):
        while self.owner_grid.count():
            w = self.owner_grid.takeAt(0).widget()
            if w:
                w.setParent(None)
        self.owner_boxes: dict[str, QComboBox] = {}
        counts = {}
        for r in self.preview.rows:
            if r.owner_code:
                counts[r.owner_code] = counts.get(r.owner_code, 0) + 1
        for i, (code, uid) in enumerate(self.preview.owners.items()):
            box = QComboBox()
            box.setMinimumHeight(34)
            box.addItem("— atanmasın —", None)
            for u in self._users:
                box.addItem(u["name"], u["id"])
            box.setCurrentIndex(max(0, box.findData(uid)))
            box.currentIndexChanged.connect(self._update_rows_owner)
            r, c = divmod(i, 2)
            self.owner_grid.addWidget(label(f"<b>{code}</b> <span style='color:{T.c['muted']}'>({counts.get(code, 0)} iş)"
                                            "</span>"), r, c * 2)
            self.owner_grid.addWidget(box, r, c * 2 + 1)
            self.owner_boxes[code] = box
        if not self.owner_boxes:
            self.owner_grid.addWidget(label("Dosyada sorumlu sütunu yok; işler sorumlusuz aktarılır.", muted=True), 0, 0)

    def owners(self) -> dict[str, int | None]:
        return {code: box.currentData() for code, box in getattr(self, "owner_boxes", {}).items()}

    def _update_rows_owner(self):
        names = {u["id"]: u["name"] for u in self._users}
        own = self.owners()
        for i, r in enumerate(self.preview.rows):
            uid = own.get(r.owner_code)
            text = f"{r.owner_code} → {names[uid]}" if uid else (r.owner_code + " → atanmadı" if r.owner_code else "—")
            it = self.table.item(i, 4)
            if it is not None:
                it.setText(text)
                it.setForeground(_brush("warning") if r.owner_code and not uid else _brush("text"))
        self._summary()

    # ---- rows ----
    def _fill_rows(self):
        rows = self.preview.rows
        self.table.blockSignals(True)
        self.table.setRowCount(len(rows))
        self.dates = []
        for i, r in enumerate(rows):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            chk.setCheckState(Qt.CheckState.Checked if r.include else Qt.CheckState.Unchecked)
            self.table.setItem(i, 0, chk)
            for c, text in ((2, str(r.line)), (3, r.title), (4, ""), (5, r.plan_start.strftime("%d.%m.%Y")
                                                                    if r.plan_start else "—"),
                            (7, task_import.TARGET_LABELS[r.target]), (8, " · ".join(x for _, x in r.notes_out))):
                it = QTableWidgetItem(text)
                it.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                if c in (3, 8):
                    it.setToolTip(text)
                self.table.setItem(i, c, it)
            d = date_edit(r.plan_end)
            d.setFixedHeight(32)
            d.dateChanged.connect(lambda q, row=r: self._date_changed(row, q))
            host = QWidget()                              # in the middle of the row, whatever its height
            hl = QVBoxLayout(host)
            hl.setContentsMargins(4, 0, 4, 0)
            hl.addWidget(d, 0, Qt.AlignmentFlag.AlignVCenter)
            self.table.setCellWidget(i, 6, host)
            self.dates.append(d)
            self._paint(i)
        self.table.blockSignals(False)
        self.table.resizeRowsToContents()
        self._update_rows_owner()
        self._filter()

    def _paint(self, i: int):
        r = self.preview.rows[i]
        mark, tone, tip = LEVEL[r.level]
        it = QTableWidgetItem(mark)
        it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        it.setForeground(_brush(tone))
        it.setToolTip(tip)
        it.setFlags(Qt.ItemFlag.ItemIsEnabled)
        self.table.setItem(i, 1, it)
        for c in (2, 3, 5, 7, 8):
            cell = self.table.item(i, c)
            if cell is not None:
                cell.setForeground(_brush("faint") if not r.include else _brush("text"))

    def _toggled(self, item):
        if item.column() != 0 or self.preview is None:
            return
        r = self.preview.rows[item.row()]
        r.include = item.checkState() == Qt.CheckState.Checked
        self.table.blockSignals(True)
        self._paint(item.row())
        self.table.blockSignals(False)
        self._summary()

    def _date_changed(self, r, q):
        r.plan_end = _pydate(q)
        r.notes_out = [x for x in r.notes_out if "Plan bitişi yoktu" not in x[1]]

    def _filter(self, *_):
        if self.preview is None:
            return
        only = self.only_warn.isChecked()
        for i, r in enumerate(self.preview.rows):
            self.table.setRowHidden(i, only and r.level == "ok")

    def _summary(self):
        n = self.preview.counts()
        unmapped = sum(1 for r in self.preview.rows if r.include and r.owner_code and not self.owners().get(r.owner_code))
        by = n["by_target"]
        parts = [f"{task_import.TARGET_LABELS[t]} {by[t]}" for t in task_import.TARGET_LABELS if by[t]]
        c = T.c
        text = (f"<b>{n['rows']}</b> satır · <b style='color:{c['success']}'>{n['import']}</b> aktarılacak"
                + (f" · <span style='color:{c['muted']}'>{n['skip']} atlanacak</span>" if n["skip"] else "")
                + (f" · <span style='color:{c['warning']}'>{n['warn']} düzeltilerek</span>" if n["warn"] else "")
                + (f" — {', '.join(parts)}" if parts else "")
                + (f"<br><span style='color:{c['warning']}'>{unmapped} işin sorumlusu eşlenmedi</span>" if unmapped else ""))
        self.summary.setText(text)
        self.ok_btn.setText(f"Aktar ({n['import']} iş)")
        self.ok_btn.setEnabled(n["import"] > 0)

    # ---- import ----
    def run_import(self):
        for r, d in zip(self.preview.rows, self.dates):
            r.plan_end = _pydate(d.date())
        try:
            with self.ctx.scope() as s:
                self.result_ = task_import.apply(s, self.ctx.user, self.preview, self.owners(), self.dept.currentData(),
                                                 self.place.value())
        except DomainError as e:
            return self.ctx.fail(str(e))
        res = self.result_
        by = ", ".join(f"{task_import.TARGET_LABELS[t]} {n}" for t, n in res["by_target"].items() if n)
        self.ctx.ok(f"{res['imported']} iş aktarıldı ({by})", "Excel'den aktarım")
        for err in res["errors"][:5]:
            self.ctx.warn(err, "Aktarılamayan satır")
        self.ctx.data_changed.emit()
        self.accept()

