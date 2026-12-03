# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Reports: per unit / line / machine / owner / category (open by state, completion and first-deadline success,
given time and time to finish in work days), plan versus actual, the delay and action report, delay reasons (Pareto)
and data quality. The tables come from services/reports.py — the same as the web and Excel."""
from datetime import datetime

from PyQt6.QtWidgets import QHBoxLayout, QHeaderView

from ... import fmt
from ...services import reports
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..theme import T
from ..widgets import Card, HBarChart, KpiCard, Segmented, TileRow, TrendChart, button, label

REPORTS = reports.REPORTS


class ReportsPage(Page):
    title = "Raporlar"
    subtitle = "İş ve süreç performansı, gecikmeler ve nedenleri, veri kalitesi · bütün süreler iş günü"

    def __init__(self, ctx):
        super().__init__(ctx)
        xl = button("Excel'e aktar", "download")
        xl.clicked.connect(self.export)
        self.actions.addWidget(xl)
        self.seg = Segmented(REPORTS, "department")
        self.seg.changed.connect(lambda _: self.refresh())
        self.body.addWidget(self.seg)
        self.k = {key: KpiCard(t, ic, tone) for key, t, ic, tone in (
            ("rate", "Tamamlanma oranı", "check", "success"), ("ontime", "İlk termin başarısı", "clock", "primary"),
            ("late", "Toplam gecikme", "alert", "danger"), ("var", "Ortalama sapma", "activity", "warning"))}
        self.body.addWidget(TileRow(self.k.values(), min_w=170))
        self.chart_card = Card("Gecikme nedenleri", "Geciken iş sayısına göre, en çok görülen önce")
        self.chart = HBarChart(3)
        self.chart_card.body.addWidget(self.chart)
        self.body.addWidget(self.chart_card)
        self.cfd_card = Card("Kümülatif akış", "Hafta sonlarında durumlara göre iş sayısı (son 12 hafta)")
        self.cfd = TrendChart()
        self.cfd.setMinimumHeight(200)
        self.cfd_card.body.addWidget(self.cfd)
        self.body.addWidget(self.cfd_card)
        card = Card()
        self.table = make_table([""], stretch=[0])
        self.table.doubleClicked.connect(self._open)
        card.body.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.note = label("", muted=True, wrap=True)
        row.addWidget(self.note, 1)
        card.body.addLayout(row)
        self.body.addWidget(card, 1)
        self.rep: dict = {}

    def open_with(self, report: str | None = None, **kw):
        super().open_with(**kw)
        if report in self.seg.buttons:
            self.seg.set_current(report, emit=False)
            self._dirty = True

    def refresh(self):
        super().refresh()
        key = self.seg.current
        with self.ctx.scope() as s:
            self.rep = rep = reports.build(s, self.ctx.user, key)
        k = rep["kpis"]
        if key == "quality":
            q = rep["quality"]
            self.k["rate"].set(fmt.pct(q["completeness"]), "eksiksizlik: dolu zorunlu alanlar")
            self.k["ontime"].set(fmt.pct(q["validity"]), "geçerlilik: bulgusuz işler")
            self.k["late"].set(fmt.num(q["with_issue"]), f"bulgulu iş · {q['checked']} iş denetlendi",
                               "danger" if q["with_issue"] else "success")
            self.k["var"].set(fmt.num(sum(q["by_rule"].values())), "bulgu (bir işte birden çok olabilir)")
        else:
            self.k["rate"].set(fmt.pct(k["completion_rate"]), f"{k['done']} / {k['done_open']} iş bitti")
            self.k["ontime"].set(fmt.pct(k["on_time_rate"]), "ilk terminde ya da önce biten")
            self.k["late"].set(f"{fmt.num(k['late_days'])} iş günü", f"{k['overdue']} iş şu an gecikmede",
                               "danger" if k["overdue"] else "muted")
            var = k["avg_variance"]
            self.k["var"].set("—" if var is None else f"{var:+.1f} iş günü".replace(".", ","),
                              "gerçek − plan (biten işler)" if var is not None else "biten ve planı olan iş yok")
        self.chart_card.setVisible(key == "pareto")
        self.cfd_card.setVisible(key == "flow")
        if key == "flow":
            cols = [T.tone("muted")[0], T.tone("primary")[0], T.tone("warning")[0], T.tone("success")[0]]
            self.cfd.set_data(rep["cfd"]["labels"], [(name, [float(x) for x in vals], cols[i % 4])
                                                     for i, (name, vals) in enumerate(rep["cfd"]["bands"])])
        if key == "pareto":
            self.chart.set_data([(n, float(c)) for n, c in rep["pareto"]])
        heads = [h["t"] for h in rep["heads"]]
        t = self.table
        t.setSortingEnabled(False)
        t.setColumnCount(len(heads))
        t.setHorizontalHeaderLabels(heads)
        stretch = next((i for i, h in enumerate(heads) if h in ("İş tanımı",)), 0)
        for i in range(len(heads)):
            t.horizontalHeader().setSectionResizeMode(
                i, QHeaderView.ResizeMode.Stretch if i == stretch else QHeaderView.ResizeMode.Interactive)
        t.setProperty("stretch_cols", [stretch])
        t.setProperty("auto_cols", [i for i in range(len(heads)) if i != stretch])
        t.setSortingEnabled(True)
        data = [[Cell(c["t"], c["tone"], bold=c["bold"],
                      num=c["v"] if h["n"] and isinstance(c["v"], (int, float)) else None)
                 for h, c in zip(rep["heads"], r["cells"])] for r in rep["rows"]]
        set_rows(t, data, [r["key"] for r in rep["rows"]])
        self.note.setText(rep["note"])

    def _open(self, *_):
        k = selected_key(self.table)
        row = next((r for r in self.rep.get("rows", []) if r["key"] == k), None)
        if row and row["task"]:
            self.ctx.navigate.emit("tasks", {"task_id": row["task"]})

    def export(self):
        from PyQt6.QtWidgets import QFileDialog
        name = dict(REPORTS)[self.seg.current].lower().replace(" / ", "_").replace(" ", "_")
        path, _ = QFileDialog.getSaveFileName(self, "Excel'e aktar", f"rapor_{name}_{datetime.now():%Y%m%d}.xlsx",
                                              "Excel (*.xlsx)")
        if path:
            from ...services import excel
            heads, values = reports.excel_rows(self.rep)
            self.ctx.save_file(lambda: excel.write(path, self.rep["title"][:30].replace("/", "-"), heads, values),
                               "Rapor Excel'e aktarıldı")
