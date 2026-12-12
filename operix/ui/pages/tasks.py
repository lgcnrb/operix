# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Tasks: the list with its views (open, mine, overdue, due soon, waiting for approval, done, cancelled, all), filters
(department, owner, priority, category, text), the task card on double-click, new task, Excel export."""
from datetime import date, datetime

from PyQt6.QtWidgets import QComboBox, QHBoxLayout

from ... import fmt
from ...services import departments, picklists, tasks
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..task_dialogs import PRIORITY_TONE, TaskFormDialog, open_card
from ..widgets import Card, Segmented, button, divider, flow_host, label, search_edit

VIEWS = [("open", "Açık"), ("mine", "Bana atanan"), ("overdue", "Geciken"), ("due_soon", "Yaklaşan"),
         ("hold", "Beklemede"), ("waiting", "Onay bekleyen"), ("done", "Tamamlanan"), ("cancelled", "İptal"),
         ("all", "Tümü")]


def when(r: dict) -> Cell:
    """Remaining / late work days as a coloured, sortable cell (late: against the current deadline; a missing delay
    reason is said)."""
    if r["overdue"]:
        text = f"{r['late_days']} iş günü gecikti" if r["late_days"] else "Termin geçti (0 iş günü)"
        return Cell(text + (" · neden yok" if r["delay_missing"] else ""), "danger", num=-r["late_days"] - 1,
                    bold=True)
    if r["status"] in (tasks.DONE, tasks.WAITING):
        late = r["late_first"]
        return Cell(f"{late} iş günü geç bitti" if late else "geç bitti" if r["on_time"] is False else "zamanında",
                    "warning" if r["on_time"] is False else "success", num=10 ** 5 + late)
    if r["status"] in (tasks.CANCELLED, tasks.PROPOSED) or r["days_left"] is None:
        return Cell("—", "muted", num=10 ** 6)
    left = r["days_left"]
    return Cell(fmt.due_text(r["plan_end"], left, r["due_today"]), "warning" if r["due_soon"] else None, num=left)


class TasksPage(Page):
    title = "İşler"
    subtitle = "İşlerin planlanması, atanması ve takibi: kim, neyi, ne zamana kadar yapıyor"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.rows: list[dict] = []
        if ctx.can("task_create") or ctx.can("task_propose"):
            new = button("Yeni iş" if ctx.can("task_create") else "İş öner", "plus", variant="primary",
                         tip=None if ctx.can("task_create") else "Kendi işinizi açın; plan yöneticinin onayına gider")
            new.clicked.connect(lambda: self.new_task())
            self.actions.addWidget(new)
        if ctx.can("task_create"):
            imp = button("Excel'den aktar", "upload", tip="Excel iş planındaki işleri önizleyip aktarın")
            imp.clicked.connect(self.import_excel)
            self.actions.addWidget(imp)
        xl = button("Excel'e aktar", "download")
        xl.clicked.connect(self.export)
        self.actions.addWidget(xl)

        views = [v for v in VIEWS if v[0] != "waiting" or ctx.can("task_approve")]
        self.seg = Segmented(views, "open")
        self.seg.changed.connect(lambda _: self.refresh())
        self.body.addWidget(self.seg)

        card = Card()
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search = search_edit("İş no, tanım, kişi, birim ara…")
        self.search.changed.connect(self._fill)
        bar.addWidget(self.search, 1)
        filters = flow_host(8)                       # a narrow window: the filters go on in the next line
        self.f_dept, self.f_owner, self.f_prio, self.f_cat = QComboBox(), QComboBox(), QComboBox(), QComboBox()
        self.f_place = QComboBox()
        for box, w in ((self.f_dept, 190), (self.f_place, 190), (self.f_owner, 190), (self.f_prio, 150),
                       (self.f_cat, 190)):
            box.setMinimumHeight(38)
            box.setFixedWidth(w)
            filters.layout().addWidget(box)
        self.f_prio.addItem("Tüm öncelikler", "")
        for k, v in tasks.PRIORITY_LABELS.items():
            self.f_prio.addItem(v, k)
        self.f_prio.addItem("Yüksek + kritik", "HIGH+")
        self.b_clear = button("Temizle", "x", variant="ghost", tip="Filtreleri temizle")
        self.b_clear.clicked.connect(self.clear_filters)
        self.b_clear.setVisible(False)
        filters.layout().addWidget(self.b_clear)
        card.body.addLayout(bar)
        card.body.addWidget(filters)
        card.body.addWidget(divider())
        self.table = make_table(["No", "İş tanımı", "Birim", "Hat / bölge", "Makine", "Sorumlu", "Öncelik", "Durum",
                                 "İlerleme", "Termin", "Süre durumu"], stretch=[1], keep=[0, 7, 9, 10])
        self.table.doubleClicked.connect(lambda _: self.open_task(selected_key(self.table)))
        self.table.itemSelectionChanged.connect(self._selection_changed)
        card.body.addWidget(self.table, 1)
        card.body.addWidget(divider())
        foot = QHBoxLayout()
        foot.setSpacing(12)
        self.count = label("", muted=True)
        foot.addWidget(self.count)
        self.sel_info = label("", muted=True)
        foot.addWidget(self.sel_info, 1)
        self.b_open = button("İşi aç", "check-square", variant="primary")
        self.b_open.clicked.connect(lambda: self.open_task(selected_key(self.table)))
        foot.addWidget(self.b_open)
        card.body.addLayout(foot)
        self.body.addWidget(card, 1)
        self._fill_filters()
        for box in (self.f_dept, self.f_place, self.f_owner, self.f_prio, self.f_cat):
            box.currentIndexChanged.connect(self._fill)

    # ---- filters ----
    def _fill_filters(self):
        keep = {b: b.currentData() for b in (self.f_dept, self.f_owner, self.f_cat, self.f_place)}
        with self.ctx.scope() as s:
            depts = departments.names(s, active_only=False)
            users = tasks.assignable_users(s, self.ctx.user)
            cats = picklists.values(s, picklists.CATEGORY, with_inactive=True)
            places = picklists.values(s, picklists.PLACE, with_inactive=True)
        for box, first, items in ((self.f_dept, "Tüm birimler", depts),
                                  (self.f_owner, "Tüm sorumlular", [(u["id"], u["name"]) for u in users]),
                                  (self.f_cat, "Tüm kategoriler", [(c, c) for c in cats]),
                                  (self.f_place, "Tüm hatlar / bölgeler", [(c, c) for c in places])):
            box.blockSignals(True)
            box.clear()
            box.addItem(first, None)
            for k, v in items:
                box.addItem(v, k)
            i = box.findData(keep[box]) if keep[box] is not None else 0
            box.setCurrentIndex(max(0, i))
            box.blockSignals(False)
        self.f_dept.setVisible(self.ctx.can("task_all") or len(depts) > 1)
        self.f_place.setVisible(bool(places))

    def clear_filters(self):
        for box in (self.f_dept, self.f_place, self.f_owner, self.f_prio, self.f_cat):
            box.blockSignals(True)
            box.setCurrentIndex(0)
            box.blockSignals(False)
        self.search.setText("")
        self._fill()

    @staticmethod
    def _select(box: QComboBox, value):
        i = box.findData(value)
        if i >= 0:
            box.blockSignals(True)
            box.setCurrentIndex(i)
            box.blockSignals(False)

    def open_with(self, view: str | None = None, task_id: int | None = None, new: bool = False,
                  owner_id: int | None = None, department_id: int | None = None, priority: str | None = None, **kw):
        super().open_with(**kw)
        if view or owner_id or department_id or priority:
            self.clear_filters()
        if view in self.seg.buttons:
            self.seg.set_current(view, emit=False)
        if owner_id:
            self._select(self.f_owner, owner_id)
        if department_id:
            self._select(self.f_dept, department_id)
        if priority:
            self._select(self.f_prio, "HIGH+" if priority == "HIGH" else priority)
        self._dirty = True
        if task_id:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, lambda: self.open_task(task_id))
        if new:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, self.new_task)

    # ---- data ----
    def refresh(self):
        super().refresh()
        self._fill_filters()
        with self.ctx.scope() as s:
            self.rows = tasks.list_tasks(s, self.ctx.user, view=self.seg.current)
            counts = tasks.view_counts(s, self.ctx.user)
        for key, text in VIEWS:
            if key in counts and key in self.seg.buttons:
                self.seg.set_text(key, f"{text} ({counts[key]})")
        self._fill()

    def _visible_rows(self) -> list[dict]:
        d, o, p, c = (self.f_dept.currentData(), self.f_owner.currentData(), self.f_prio.currentData(),
                      self.f_cat.currentData())
        pl = self.f_place.currentData()
        q = picklists.key(self.search.text())
        out = []
        for r in self.rows:
            if d and r["department_id"] != d or o and r["owner_id"] != o or c and r["category"] != c \
                    or pl and r["place"] != pl:
                continue
            if p == "HIGH+" and r["priority"] not in ("HIGH", "CRITICAL") or p and p != "HIGH+" and r["priority"] != p:
                continue
            if q and q not in picklists.key(f"{r['id']} {r['title']} {r['description']} {r['owner']} "
                                            f"{r['department']} {r['category']} {r['place']} {r['machine']}"):
                continue
            out.append(r)
        return out

    def _active_filter_count(self) -> int:
        n = sum(1 for box in (self.f_dept, self.f_place, self.f_owner, self.f_prio, self.f_cat) if box.currentData())
        return n + (1 if self.search.text().strip() else 0)

    def _fill(self, *_):
        rows = self._visible_rows()
        af = self._active_filter_count()
        self.b_clear.setVisible(af > 0)
        if af > 0:
            self.b_clear.setText(f"Temizle ({af})")
        self.table.empty_text = ("Seçili filtrelere uyan iş yok — filtreleri temizleyin" if af else
                                 "Bu görünümde henüz iş yok")
        set_rows(self.table, [[Cell(f"#{r['id']}", num=r["id"], align="left"),
                               Cell(r["title"], bold=r["priority"] in ("HIGH", "CRITICAL")), r["department"] or "—",
                               r["place"] or "—", r["machine"] or "—",
                               r["owner"] or Cell("atanmadı", "warning"),
                               Cell(r["priority_label"], PRIORITY_TONE[r["priority"]] if r["priority"] != "NORMAL"
                                    else None, num=tasks.PRIORITY_ORDER.get(r["priority"], 9)),
                               Cell(r["status_label"], r["tone"] if r["tone"] != "neutral" else None),
                               Cell(f"%{r['progress']}", num=r["progress"]),
                               Cell(fmt.day(r["plan_end"]), num=(r["plan_end"] or date.max).toordinal(),
                                    align="left"),
                               when(r)] for r in rows], [r["id"] for r in rows], preserve_selection=True)
        late = sum(r["overdue"] for r in rows)
        self.count.setText(f"{len(rows)} iş" + (f" · {late} geciken" if late else "")
                           + ("" if len(rows) == len(self.rows) else f" (filtre: {len(self.rows)} içinden)"))
        self.b_open.setEnabled(bool(rows))
        self._selection_changed()

    def _selection_changed(self):
        tid = selected_key(self.table)
        row = next((r for r in self.rows if r["id"] == tid), None)
        if not row:
            self.sel_info.setText("")
            return
        nxt = row.get("next_action") or ""
        parts = [f"#{row['id']}", f"%{row['progress']}"]
        if nxt:
            parts.append(nxt)
        self.sel_info.setText(" · ".join(parts))

    # ---- actions ----
    def open_task(self, task_id):
        if task_id is None:
            return self.ctx.fail("Önce listeden bir iş seçin")
        open_card(self, task_id)

    def import_excel(self):
        from ..task_import_dialog import TaskImportDialog
        dlg = TaskImportDialog(self.ctx, self)
        if dlg.exec() and dlg.result_:
            self.seg.set_current("all")

    def new_task(self):
        manager = self.ctx.can("task_create")
        if not (manager or self.ctx.can("task_propose")):
            return
        preset = {"department_id": self.f_dept.currentData(), "owner_id": self.f_owner.currentData(),
                  "place": self.f_place.currentData() or ""}
        dlg = TaskFormDialog(self.ctx, None, self, preset)
        if dlg.exec():
            text = (f"İş açıldı: #{dlg.task_id}" if manager else
                    f"İş önerildi: #{dlg.task_id} · yönetici onayına gitti")
            self.ctx.ok(text, action=("Aç", lambda: self.open_task(dlg.task_id)))
            self.ctx.data_changed.emit()

    def export(self):
        rows = self._visible_rows()
        if not rows:
            return self.ctx.fail("Aktarılacak iş yok")
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(self, "Excel'e aktar", f"isler_{datetime.now():%Y%m%d_%H%M}.xlsx",
                                              "Excel (*.xlsx)")
        if not path:
            return
        from ...services import excel
        with self.ctx.scope() as s:
            summary = tasks.summary(s, self.ctx.user)
        self.ctx.save_file(lambda: excel.export_tasks(rows, path, summary), f"{len(rows)} iş Excel'e aktarıldı")
