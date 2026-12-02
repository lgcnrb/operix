# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Reports: performance per department / owner / category (total, done, ongoing, overdue, cancelled, completion and
on-time rates, days of delay) and plan versus actual duration of the finished tasks. Every table goes to Excel."""
from datetime import datetime

from PyQt6.QtWidgets import QHBoxLayout

from ... import fmt
from ...services import tasks
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..widgets import Card, KpiCard, Segmented, TileRow, button, label

REPORTS = [("department", "Departman"), ("place", "Birim / hat"), ("owner", "Personel"), ("category", "Kategori"),
           ("variance", "Plan / gerçek süre")]


def _rate(v: float | None) -> Cell:
    tone = None if v is None else "success" if v >= 80 else "warning" if v >= 50 else "danger"
    return Cell(fmt.pct(v), tone, num=-1 if v is None else v)


class ReportsPage(Page):
    title = "Raporlar"
    subtitle = "İş ve süreç performansı: departman, personel, kategori; planlanan ve gerçekleşen süreler"

    def __init__(self, ctx):
        super().__init__(ctx)
        xl = button("Excel'e aktar", "download")
        xl.clicked.connect(self.export)
        self.actions.addWidget(xl)
        self.seg = Segmented(REPORTS, "department")
        self.seg.changed.connect(lambda _: self.refresh())
        self.body.addWidget(self.seg)
        self.k = {key: KpiCard(t, ic, tone) for key, t, ic, tone in (
            ("rate", "Tamamlanma oranı", "check", "success"), ("ontime", "Zamanında bitirme", "clock", "primary"),
            ("late", "Toplam gecikme", "alert", "danger"), ("var", "Ortalama sapma", "activity", "warning"))}
        self.body.addWidget(TileRow(self.k.values(), min_w=170))
        card = Card()
        self.table = make_table([""], stretch=[0])
        self.table.doubleClicked.connect(self._open)
        card.body.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.note = label("", muted=True, wrap=True)
        row.addWidget(self.note, 1)
        card.body.addLayout(row)
        self.body.addWidget(card, 1)

    def open_with(self, report: str | None = None, **kw):
        super().open_with(**kw)
        if report in self.seg.buttons:
            self.seg.set_current(report, emit=False)
            self._dirty = True

    def refresh(self):
        super().refresh()
        key = self.seg.current
        with self.ctx.scope() as s:
            sm = tasks.summary(s, self.ctx.user)
            rows = tasks.list_tasks(s, self.ctx.user, view="all", limit=10 ** 9)
            groups = tasks.group_counts(s, self.ctx.user, key) if key != "variance" else []
        finished = [r for r in rows if r["status"] in (tasks.DONE, tasks.WAITING) and r["variance_days"] is not None]
        var = (sum(r["variance_days"] for r in finished) / len(finished)) if finished else None
        self.k["rate"].set(fmt.pct(sm["completion_rate"]), f"{sm['done']} / {sm['total'] - sm['cancelled']} iş bitti")
        self.k["ontime"].set(fmt.pct(sm["on_time_rate"]), "biten işler içinde")
        late = sum(r["late_days"] for r in rows if r["status"] != tasks.CANCELLED)
        self.k["late"].set(f"{fmt.num(late)} gün", f"{sm['overdue']} iş şu an gecikmede",
                           "danger" if sm["overdue"] else "muted")
        self.k["var"].set("—" if var is None else f"{var:+.1f} gün".replace(".", ","),
                          "gerçek − plan (biten işler)" if var is not None else "biten ve planı olan iş yok")
        t = self.table
        t.setSortingEnabled(False)
        if key == "variance":
            heads = ["No", "İş tanımı", "Departman", "Sorumlu", "Plan (gün)", "Gerçek (gün)", "Sapma (gün)",
                     "Gecikme (gün)", "Bitiş"]
            data = [[Cell(f"#{r['id']}", num=r["id"], align="left"), r["title"], r["department"] or "—",
                     r["owner"] or "—", r["plan_days"], r["actual_days"],
                     Cell(f"{r['variance_days']:+d}", "danger" if r["variance_days"] > 0 else "success",
                          num=r["variance_days"]),
                     Cell(str(r["late_days"]), "danger" if r["late_days"] else None, num=r["late_days"]),
                     Cell(fmt.day(r["actual_end"]), num=r["actual_end"].toordinal(), align="left")]
                    for r in sorted(finished, key=lambda r: -r["variance_days"])]
            keys = [r["id"] for r in sorted(finished, key=lambda r: -r["variance_days"])]
            self.note.setText("Biten (veya onay bekleyen) ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − "
                              "planlanan süre; artı değer işin planından uzun sürdüğünü gösterir. Çift tıklayınca iş "
                              "açılır.")
        else:
            name = dict(REPORTS)[key]
            heads = [name, "Toplam", "Tamamlanan", "Devam eden", "Geciken", "İptal", "Tamamlanma", "Zamanında",
                     "Gecikme (gün)"]
            data = [[Cell(g["name"], bold=True), g["total"], g["done"], g["ongoing"],
                     Cell(str(g["overdue"]), "danger" if g["overdue"] else None, num=g["overdue"]), g["cancelled"],
                     _rate(g["completion_rate"]), _rate(g["on_time_rate"]), g["late_days"]] for g in groups]
            keys = [g["name"] for g in groups]
            self.note.setText("Tamamlanma = tamamlanan ÷ (toplam − iptal). Zamanında = plan bitiş tarihinde ya da önce "
                              "biten işlerin oranı. İş yoksa oran '—' görünür.")
        t.setColumnCount(len(heads))
        t.setHorizontalHeaderLabels(heads)
        from PyQt6.QtWidgets import QHeaderView
        for i in range(len(heads)):
            t.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch if i == (1 if key == "variance"
                                                      else 0) else QHeaderView.ResizeMode.Interactive)
        t.setProperty("stretch_cols", [1 if key == "variance" else 0])
        t.setProperty("auto_cols", [i for i in range(len(heads)) if i != (1 if key == "variance" else 0)])
        t.setSortingEnabled(True)
        set_rows(t, data, keys)

    def _open(self, *_):
        k = selected_key(self.table)
        if k is None:
            return
        if self.seg.current == "variance":
            self.ctx.navigate.emit("tasks", {"task_id": k})

    def export(self):
        from PyQt6.QtWidgets import QFileDialog
        name = dict(REPORTS)[self.seg.current].lower().replace(" / ", "_").replace(" ", "_")
        path, _ = QFileDialog.getSaveFileName(self, "Excel'e aktar", f"rapor_{name}_{datetime.now():%Y%m%d}.xlsx",
                                              "Excel (*.xlsx)")
        if path:
            self.ctx.save_file(lambda: self.table.export_excel(path), "Rapor Excel'e aktarıldı")
