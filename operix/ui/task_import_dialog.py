# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Excel → tasks in one window: choose the file → see what will happen to every row (nothing is written yet) → map the
owner codes, untick or correct a row → Import. The rules are in services/task_import.py."""
from html import escape
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFileDialog, QGridLayout, QHBoxLayout,
                             QScrollArea, QTableWidgetItem, QToolButton, QVBoxLayout, QWidget)

from ..errors import DomainError
from ..services import task_import, tasks
from .base import make_table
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
        self.setMinimumSize(720, 500)
        available = self.screen().availableGeometry()
        self.resize(min(1240, available.width() - 40), min(800, available.height() - 72))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 18)
        lay.setSpacing(12)
        lay.addWidget(label("Excel'den iş aktar", h2=True))
        self.instructions = label("Dosyayı seçin: her satırın ne olacağı aşağıda gösterilir, siz 'Aktar' diyene kadar hiçbir "
                                  "şey kaydedilmez. Aynı dosyayı yeniden aktarmak iş çoğaltmaz.", muted=True, wrap=True)
        lay.addWidget(self.instructions)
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
        self.mapping_toggle = QToolButton()
        self.mapping_toggle.setText("Sorumlu ekip lideri eşleştirmeleri")
        self.mapping_toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.mapping_toggle.setCheckable(True)
        self.mapping_toggle.setChecked(True)
        self.mapping_toggle.setArrowType(Qt.ArrowType.DownArrow)
        bl.addWidget(self.mapping_toggle, 0, Qt.AlignmentFlag.AlignLeft)
        self.mapping_panel = QWidget()
        row = QHBoxLayout(self.mapping_panel)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)
        with ctx.scope() as s:
            dept_id = ctx.user.get("department_id")
            self._users = [u for u in tasks.assignable_users(s, ctx.user) if u["role"] == "STAFF" and
                           (ctx.user["role"] == "ADMIN" or dept_id is None or u["department_id"] == dept_id)]
        self.owner_card = Card("Sorumlu ekip lideriler", "Her sorumlu kodunu bir ekip lideriyle eşleyin. Birim ekip liderinden, "
                                                      "hat ve makine dosyadan alınır.")
        owner_scroll = QScrollArea()
        owner_scroll.setWidgetResizable(True)
        owner_scroll.setMaximumHeight(140)
        owner_content = QWidget()
        owner_scroll.setWidget(owner_content)
        self.owner_grid = QGridLayout(owner_content)
        self.owner_grid.setHorizontalSpacing(10)
        self.owner_card.body.addWidget(owner_scroll)
        row.addWidget(self.owner_card, 1)
        bl.addWidget(self.mapping_panel)
        self.mapping_toggle.toggled.connect(self._show_mapping)
        self._initial_layout = True
        sumrow = QHBoxLayout()
        self.summary = label("", wrap=True)
        self.summary.setTextFormat(Qt.TextFormat.RichText)
        self.only_warn = QCheckBox("Yalnız uyarılı ve atlanan satırları göster")
        self.only_warn.toggled.connect(self._filter)
        sumrow.addWidget(self.summary, 1)
        sumrow.addWidget(self.only_warn)
        bl.addLayout(sumrow)
        self.table = make_table(["Aktar", "", "Satır", "İş tanımı", "Sorumlu", "Başlangıç", "Termin", "Olacak durum",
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

    def showEvent(self, event):
        super().showEvent(event)
        if self._initial_layout:
            self._initial_layout = False
            self.mapping_toggle.setChecked(self.height() >= 700)

    def _show_mapping(self, expanded):
        self.mapping_panel.setVisible(expanded)
        self.table.setMinimumHeight(70 if expanded else 180)
        self.mapping_toggle.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)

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
            self.instructions.show()
            self.file_lbl.setToolTip("")
            self.ok_btn.setEnabled(False)
            self.file_lbl.setText(f"<span style='color:{T.c['danger']}'>{escape(str(e))}</span>")
            return
        pv = self.preview
        found = ", ".join(task_import.FIELDS[f] for f in task_import.FIELDS if f in pv.columns)
        self.instructions.hide()
        self.file_lbl.setText(f"<b>{escape(Path(path).name)}</b> · {escape(pv.sheet)}")
        self.file_lbl.setToolTip(found)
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
            counts[r.owner_code] = counts.get(r.owner_code, 0) + 1
        for i, code in enumerate(counts):
            uid = self.preview.owners.get(code)
            box = QComboBox()
            box.setMinimumHeight(34)
            box.addItem("Ekip lideri seçin", None)
            for u in self._users:
                box.addItem(u["name"], u["id"])
            box.setCurrentIndex(max(0, box.findData(uid)))
            box.currentIndexChanged.connect(self._update_rows_owner)
            r, c = divmod(i, 2)
            self.owner_grid.addWidget(label(f"<b>{escape(code or 'Sorumlusu boş satırlar')}</b> <span style='color:{T.c['muted']}'>({counts.get(code, 0)} iş)"
                                            "</span>"), r, c * 2)
            self.owner_grid.addWidget(box, r, c * 2 + 1)
            self.owner_boxes[code] = box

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
            self._paint(i)
        self._filter()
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
            d.dateChanged.connect(lambda q, index=i: self._date_changed(index, q))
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
        level = self._level(r)
        mark, tone, tip = LEVEL[level]
        detail = " · ".join(text for _, text in r.notes_out)
        if r.plan_start and r.plan_end < r.plan_start:
            detail = "Termin başlangıçtan önce olamaz" + (" · " + detail if detail else "")
        cell = self.table.item(i, 8)
        cell.setText(detail)
        cell.setToolTip(detail)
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
        self._filter()
        self._summary()

    def _level(self, r):
        if r.include and ((r.plan_start and r.plan_end < r.plan_start)
                          or not self.owner_boxes[r.owner_code].currentData()):
            return "warn"
        return r.level

    def _date_changed(self, index, q):
        r = self.preview.rows[index]
        r.plan_end = _pydate(q)
        r.notes_out = [x for x in r.notes_out if "Plan bitişi yoktu" not in x[1] and not x[1].endswith(" gün gecikmiş")]
        if r.target in (tasks.PLANNED, tasks.IN_PROGRESS) and r.plan_end < tasks.today():
            r.notes_out.append(("ok", f"{(tasks.today() - r.plan_end).days} gün gecikmiş"))
        self._paint(index)
        self._filter()
        self._summary()

    def _filter(self, *_):
        if self.preview is None:
            return
        only = self.only_warn.isChecked()
        for i, r in enumerate(self.preview.rows):
            self.table.setRowHidden(i, only and self._level(r) == "ok")

    def _summary(self):
        n = self.preview.counts()
        owners = self.owners()
        unmapped = sum(1 for r in self.preview.rows if r.include and not owners.get(r.owner_code))
        by = n["by_target"]
        parts = [f"{task_import.TARGET_LABELS[t]} {by[t]}" for t in task_import.TARGET_LABELS if by[t]]
        c = T.c
        text = (f"<b>{n['rows']}</b> satır · <b style='color:{c['success']}'>{n['import']}</b> aktarılacak"
                + (f" · <span style='color:{c['muted']}'>{n['skip']} atlanacak</span>" if n["skip"] else "")
                + (f" · <span style='color:{c['warning']}'>{n['warn']} düzeltilerek</span>" if n["warn"] else "")
                + (f" — {', '.join(parts)}" if parts else "")
                + (f"<br><span style='color:{c['warning']}'>{unmapped} işin sorumlusu eşlenmedi</span>" if unmapped else ""))
        invalid = any(r.include and r.plan_start and r.plan_end < r.plan_start for r in self.preview.rows)
        if invalid:
            from ..i18n import t
            text += "<br>" + t("Aktarmak için başlangıçtan önceki terminleri düzeltin.")
        self.summary.setText(text)
        self.ok_btn.setText(f"Aktar ({n['import']} iş)")
        self.ok_btn.setEnabled(n["import"] > 0 and not invalid and not unmapped)
        self.ok_btn.setToolTip("Termin başlangıçtan önce olamaz" if invalid else "")

    # ---- import ----
    def run_import(self):
        for r, d in zip(self.preview.rows, self.dates):
            r.plan_end = _pydate(d.date())
        try:
            with self.ctx.scope() as s:
                self.result_ = task_import.apply(s, self.ctx.user, self.preview, self.owners(), engineer_form=True)
        except DomainError as e:
            return self.ctx.fail(str(e))
        res = self.result_
        by = ", ".join(f"{task_import.TARGET_LABELS[t]} {n}" for t, n in res["by_target"].items() if n)
        self.ctx.ok(f"{res['imported']} iş aktarıldı ({by})", "Excel'den aktarım")
        for err in res["errors"][:5]:
            self.ctx.warn(err, "Aktarılamayan satır")
        self.ctx.data_changed.emit()
        self.accept()

