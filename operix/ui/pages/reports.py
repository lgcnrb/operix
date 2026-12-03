# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Reports: per unit / line / machine / owner / category (open by state, completion and first-deadline success,
given time and time to finish in work days), plan versus actual, the delay and action report, delay reasons (Pareto)
and data quality. The tables come from services/reports.py — the same as the web and Excel."""
from datetime import datetime

from PyQt6.QtWidgets import QDialog, QHBoxLayout, QHeaderView, QVBoxLayout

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
        for text, fmt_ in (("CSV", "csv"), ("PDF", "pdf")):
            b = button(text, "file", tip=f"Raporu {text} olarak kaydet")
            b.clicked.connect(lambda _c=False, f=fmt_: self.export_file(f))
            self.actions.addWidget(b)
        save = button("Sürüm kaydet", "archive", tip="Raporun bu hâlini değişmez bir sürüm olarak sakla")
        save.clicked.connect(self.save_version)
        self.actions.addWidget(save)
        hist = button("Kayıtlı sürümler", "clock")
        hist.clicked.connect(self.show_versions)
        self.actions.addWidget(hist)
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
        m = rep.get("meta", {})
        self.note.setText(f"{rep['note']}\n{m.get('generated_at', '')} · formül sürümü {m.get('formula_version', '')}"
                          f" · süreler iş günü · {len(rep['rows'])} satır")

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

    def export_file(self, fmt_: str):
        from PyQt6.QtWidgets import QFileDialog
        from ...services import report_files
        name = dict(REPORTS)[self.seg.current].lower().replace(" / ", "_").replace(" ", "_")
        path, _ = QFileDialog.getSaveFileName(self, f"{fmt_.upper()} olarak kaydet",
                                              f"rapor_{name}_{datetime.now():%Y%m%d}.{fmt_}", f"{fmt_.upper()} (*.{fmt_})")
        if path:
            data = report_files.csv_bytes(self.rep) if fmt_ == "csv" else report_files.pdf_bytes(self.rep)
            from pathlib import Path
            self.ctx.save_file(lambda: Path(path).write_bytes(data), f"Rapor {fmt_.upper()} olarak kaydedildi")

    def save_version(self):
        from ...errors import DomainError
        from ...services import report_files
        try:
            with self.ctx.scope() as s:
                sid = report_files.save_version(s, self.ctx.user, self.seg.current)
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"Rapor sürümü kaydedildi: #{sid}")

    def show_versions(self):
        VersionsDialog(self.ctx, self).exec()


class VersionsDialog(QDialog):
    """The saved versions of the reports (never changed): open one to see it as it was, export it."""

    def __init__(self, ctx, parent=None):
        super().__init__(parent)
        from ...services import report_files
        self.ctx = ctx
        self.setWindowTitle("Kayıtlı rapor sürümleri")
        self.resize(900, 560)
        lay = QVBoxLayout(self)
        lay.addWidget(label("Kayıtlı rapor sürümleri", h2=True))
        lay.addWidget(label("Kaydedildiği andaki hâliyle; sonradan değişen veriler kayıtlı sürümü değiştirmez.",
                            muted=True, wrap=True))
        self.list = make_table(["No", "Rapor", "Kaydeden", "Zaman", "Satır", "Formül", "Veri sürümü"], stretch=[1])
        self.list.doubleClicked.connect(lambda _: self.open_version())
        lay.addWidget(self.list, 1)
        self.view = make_table([""], stretch=[0])
        lay.addWidget(self.view, 2)
        self.info = label("", muted=True, wrap=True)
        lay.addWidget(self.info)
        row = QHBoxLayout()
        op = button("Aç", "file", variant="primary")
        op.clicked.connect(self.open_version)
        row.addWidget(op)
        for text, f in (("Excel", "xlsx"), ("CSV", "csv"), ("PDF", "pdf")):
            b = button(text, "download")
            b.clicked.connect(lambda _c=False, ff=f: self.export(ff))
            row.addWidget(b)
        row.addStretch(1)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        row.addWidget(close)
        lay.addLayout(row)
        with ctx.scope() as s:
            self.items = report_files.versions(s, ctx.user)
        set_rows(self.list, [[Cell(f"#{v['id']}", num=v["id"], align="left"), v["title"], v["username"],
                              Cell(v["ts"].strftime("%d.%m.%Y %H:%M"), num=v["ts"].timestamp(), align="left"),
                              v["rows"], v["formula_version"], v["data_version"]] for v in self.items],
                 [v["id"] for v in self.items])
        self.rep: dict | None = None

    def open_version(self):
        from ...services import report_files
        sid = selected_key(self.list)
        if sid is None:
            return self.ctx.fail("Önce bir sürüm seçin")
        with self.ctx.scope() as s:
            self.rep = rep = report_files.version(s, self.ctx.user, sid)
        heads = [h["t"] for h in rep["heads"]]
        self.view.setColumnCount(len(heads))
        self.view.setHorizontalHeaderLabels(heads)
        set_rows(self.view, [[Cell(c["t"], c.get("tone"), bold=c.get("bold", False)) for c in r["cells"]]
                             for r in rep["rows"]], list(range(len(rep["rows"]))))
        sv = rep["saved"]
        self.info.setText(f"#{sv['id']} · {rep['title']} · {sv['username']} · {sv['ts'][:16].replace('T', ' ')} · "
                          f"formül {rep.get('meta', {}).get('formula_version', '')} · veri sürümü {sv['data_version']}")

    def export(self, fmt_: str):
        from PyQt6.QtWidgets import QFileDialog
        from ...services import excel, report_files
        if not self.rep:
            return self.ctx.fail("Önce bir sürümü açın")
        path, _ = QFileDialog.getSaveFileName(self, "Kaydet", f"rapor_surum_{self.rep['saved']['id']}.{fmt_}",
                                              f"{fmt_.upper()} (*.{fmt_})")
        if not path:
            return
        from pathlib import Path
        if fmt_ == "xlsx":
            heads, values = reports.excel_rows(self.rep)
            self.ctx.save_file(lambda: excel.write(path, self.rep["title"][:30].replace("/", "-"), heads, values),
                               "Rapor sürümü kaydedildi")
        else:
            data = report_files.csv_bytes(self.rep) if fmt_ == "csv" else report_files.pdf_bytes(self.rep)
            self.ctx.save_file(lambda: Path(path).write_bytes(data), "Rapor sürümü kaydedildi")
