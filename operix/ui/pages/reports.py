# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Reports: per unit / line / machine / owner / category (open by state, completion and first-deadline success,
given time and time to finish in work days), plan versus actual, the delay and action report, delay reasons (Pareto)
and data quality. The tables come from services/reports.py — the same as the web and Excel.

Layout: the reports listed on the left in three sections (by group · time and delay · process and quality), the
chosen one on the right with what it answers, its scope (period, unit), the four figures, its chart and table.
'Ön izleme' shows the printed document (services/report_files.html_doc, A4 landscape) page by page: print it or save
it as PDF from there. Excel / CSV / PDF files under 'Dışa aktar'."""
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QMarginsF, QSize, QSizeF, Qt
from PyQt6.QtGui import QPageLayout, QPageSize, QTextDocument
from PyQt6.QtWidgets import (QComboBox, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QListWidget, QListWidgetItem,
                             QMenu, QVBoxLayout, QWidget)

from ...i18n import t as tr_
from ...services import departments, report_files, reports
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..theme import T
from ..widgets import Card, HBarChart, KpiCard, TileRow, TrendChart, button, label

REPORTS = reports.REPORTS
KEY_ROLE = Qt.ItemDataRole.UserRole


def _file_stem(rep: dict) -> str:
    name = rep["title"].lower().replace(" / ", "_").replace(" ", "_")
    return f"rapor_{name}_{datetime.now():%Y%m%d}"


class ReportsPage(Page):
    title = "Raporlar"
    subtitle = "İş ve süreç performansı, gecikmeler ve nedenleri, veri kalitesi · bütün süreler iş günü"

    def __init__(self, ctx):
        super().__init__(ctx)
        prev = button("Ön izleme", "eye", variant="primary", tip="Raporun yazdırılacak hâli: yazdırın ya da PDF kaydedin")
        prev.clicked.connect(self.preview)
        self.actions.addWidget(prev)
        out = button("Dışa aktar", "download")
        menu = QMenu(out)
        for text, fmt_ in (("Excel (.xlsx)", "xlsx"), ("CSV (.csv)", "csv"), ("PDF (.pdf)", "pdf")):
            menu.addAction(text, lambda f=fmt_: self.export_file(f))
        out.setMenu(menu)
        self.actions.addWidget(out)
        save = button("Sürüm kaydet", "archive", tip="Raporun bu hâlini değişmez bir sürüm olarak sakla")
        save.clicked.connect(self.save_version)
        self.actions.addWidget(save)
        hist = button("Kayıtlı sürümler", "clock")
        hist.clicked.connect(self.show_versions)
        self.actions.addWidget(hist)

        main = QHBoxLayout()
        main.setSpacing(14)
        # left: the reports in sections
        nav = Card("Raporlar")
        nav.setFixedWidth(250)
        self.nav = QListWidget()
        self.nav.setObjectName("reportNav")
        self.nav.setFrameShape(QListWidget.Shape.NoFrame)
        self.nav.setIconSize(QSize(1, 1))
        for section, keys in reports.SECTIONS:
            head = QListWidgetItem(tr_(section).upper())
            head.setFlags(Qt.ItemFlag.NoItemFlags)
            f = head.font()
            f.setPixelSize(10)
            f.setBold(True)
            head.setFont(f)
            head.setSizeHint(QSize(0, 30))
            self.nav.addItem(head)
            for k in keys:
                it = QListWidgetItem(dict(REPORTS)[k])
                it.setData(KEY_ROLE, k)
                it.setToolTip(reports.ABOUT[k])
                it.setSizeHint(QSize(0, 32))
                self.nav.addItem(it)
        self.nav.currentItemChanged.connect(lambda *_: self.refresh())
        nav.body.addWidget(self.nav, 1)
        main.addWidget(nav)

        # right: filters, the report's head, figures, chart, table
        right = QVBoxLayout()
        right.setSpacing(12)
        top = QHBoxLayout()
        head_col = QVBoxLayout()
        head_col.setSpacing(2)
        self.r_title = label("", h2=True)
        self.r_about = label("", muted=True, wrap=True)
        head_col.addWidget(self.r_title)
        head_col.addWidget(self.r_about)
        top.addLayout(head_col, 1)
        self.f_period, self.f_dept = QComboBox(), QComboBox()
        for k, v in reports.PERIODS:
            self.f_period.addItem(v, k)
        for box, tip in ((self.f_period, "Dönem: o tarihlerde açılan, üzerinde çalışılan ya da biten işler"),
                         (self.f_dept, "Birim")):
            box.setToolTip(tip)
            box.setMinimumHeight(36)
            box.setMinimumWidth(170)
            box.currentIndexChanged.connect(lambda *_: self.refresh())
            top.addWidget(box, 0, Qt.AlignmentFlag.AlignTop)
        right.addLayout(top)
        self.k = [KpiCard("", ic, tone) for ic, tone in (("check", "success"), ("clock", "primary"),
                                                          ("alert", "danger"), ("activity", "warning"))]
        right.addWidget(TileRow(self.k, min_w=170))
        self.chart_card = Card("Gecikme nedenleri", "Geciken iş sayısına göre, en çok görülen önce")
        self.chart = HBarChart(3)
        self.chart_card.body.addWidget(self.chart)
        right.addWidget(self.chart_card)
        self.cfd_card = Card("Kümülatif akış", "Hafta sonlarında durumlara göre iş sayısı (son 12 hafta)")
        self.cfd = TrendChart()
        self.cfd.setMinimumHeight(200)
        self.cfd_card.body.addWidget(self.cfd)
        right.addWidget(self.cfd_card)
        card = Card()
        self.table = make_table([""], stretch=[0])
        self.table.doubleClicked.connect(self._open)
        card.body.addWidget(self.table, 1)
        self.note = label("", muted=True, wrap=True)
        card.body.addWidget(self.note)
        right.addWidget(card, 1)
        holder = QWidget()
        holder.setLayout(right)
        right.setContentsMargins(0, 0, 0, 0)
        main.addWidget(holder, 1)
        self.body.addLayout(main, 1)
        self.rep: dict = {}
        self._depts_loaded = False
        self.select("department", refresh=False)

    # ---------- choosing ----------
    @property
    def current(self) -> str:
        it = self.nav.currentItem()
        return (it.data(KEY_ROLE) if it else None) or "department"

    def select(self, key: str, refresh: bool = True):
        for i in range(self.nav.count()):
            if self.nav.item(i).data(KEY_ROLE) == key:
                self.nav.blockSignals(not refresh)
                self.nav.setCurrentRow(i)
                self.nav.blockSignals(False)
                return

    def open_with(self, report: str | None = None, **kw):
        super().open_with(**kw)
        if report in dict(REPORTS):
            self.select(report, refresh=False)
            self._dirty = True

    def _filters(self) -> dict:
        return {"period": self.f_period.currentData() or "all", "department_id": self.f_dept.currentData()}

    def _load_depts(self):
        with self.ctx.scope() as s:
            items = departments.names(s)
        self.f_dept.blockSignals(True)
        self.f_dept.clear()
        self.f_dept.addItem("Tüm birimler", None)
        for k, v in items:
            self.f_dept.addItem(v, k)
        self.f_dept.blockSignals(False)
        self.f_dept.setVisible(len(items) > 1)               # one unit: nothing to choose
        self._depts_loaded = True

    # ---------- data ----------
    def refresh(self):
        super().refresh()
        if not self._depts_loaded:
            self._load_depts()
        key = self.current
        with self.ctx.scope() as s:
            self.rep = rep = reports.build(s, self.ctx.user, key, **self._filters())
        self.r_title.setText(rep["title"])
        scope = reports.scope(rep)
        self.r_about.setText(tr_(rep["about"]) + (f" · {scope}" if scope else ""))
        for tile, x in zip(self.k, reports.kpi_tiles(rep)):
            tile.title.setText(tr_(x["label"]))
            tile.set(x["value"], x["sub"], x["sub_tone"])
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

    # ---------- outputs ----------
    def preview(self):
        if self.rep:
            PreviewDialog(self.ctx, self.rep, self).exec()

    def export(self):                                        # kept for callers of the old Excel button
        self.export_file("xlsx")

    def export_file(self, fmt_: str):
        export_report(self, self.ctx, self.rep, fmt_)

    def save_version(self):
        from ...errors import DomainError
        try:
            with self.ctx.scope() as s:
                sid = report_files.save_version(s, self.ctx.user, self.current, **self._filters())
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"Rapor sürümü kaydedildi: #{sid}")

    def show_versions(self):
        VersionsDialog(self.ctx, self).exec()


def export_report(parent, ctx, rep: dict, fmt_: str, stem: str | None = None):
    """Excel / CSV / PDF file of a report (the page or a saved version), after asking where to save it."""
    label_ = {"xlsx": "Excel", "csv": "CSV", "pdf": "PDF"}[fmt_]
    path, _ = QFileDialog.getSaveFileName(parent, f"{label_} olarak kaydet", f"{stem or _file_stem(rep)}.{fmt_}",
                                          f"{label_} (*.{fmt_})")
    if not path:
        return
    if fmt_ == "xlsx":
        from ...services import excel
        ctx.save_file(lambda: excel.report_book(rep, path), "Rapor Excel'e aktarıldı")
    else:
        data = report_files.csv_bytes(rep) if fmt_ == "csv" else report_files.pdf_bytes(rep)
        ctx.save_file(lambda: Path(path).write_bytes(data), f"Rapor {label_} olarak kaydedildi")


class PreviewDialog(QDialog):
    """The report as it will be printed (A4 landscape, page by page): zoom, print, save as PDF."""

    def __init__(self, ctx, rep: dict, parent=None):
        super().__init__(parent)
        from PyQt6.QtPrintSupport import QPrinter, QPrintPreviewWidget
        self.ctx, self.rep = ctx, rep
        self.setWindowTitle(f"{tr_('Ön izleme')} · {tr_(rep['title'])}")
        self.resize(1100, 820)
        self.doc = QTextDocument(self)
        self.doc.setHtml(report_files.html_doc(rep, t=tr_))
        self.printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        self.printer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4), QPageLayout.Orientation.Landscape,
                                               QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter))
        lay = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.pages = label("", muted=True)
        zo = button("", "zoom-out", tip="Uzaklaştır")
        zi = button("", "zoom-in", tip="Yakınlaştır")
        fit = button("Sayfaya sığdır")
        bar.addWidget(zo)
        bar.addWidget(zi)
        bar.addWidget(fit)
        bar.addWidget(self.pages)
        bar.addStretch(1)
        pdf = button("PDF olarak kaydet", "file")
        pdf.clicked.connect(self.save_pdf)
        prn = button("Yazdır", "printer", variant="primary")
        prn.clicked.connect(self.print_)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        for b in (pdf, prn, close):
            bar.addWidget(b)
        lay.addLayout(bar)
        self.view = QPrintPreviewWidget(self.printer, self)
        self.view.paintRequested.connect(self._paint)
        self.view.previewChanged.connect(self._pages)
        zo.clicked.connect(lambda: self.view.zoomOut())
        zi.clicked.connect(lambda: self.view.zoomIn())
        fit.clicked.connect(lambda: self.view.fitToWidth())
        lay.addWidget(self.view, 1)
        self.view.fitToWidth()

    def _paint(self, printer):
        self._fit(printer)
        self.doc.print(printer)

    def _fit(self, printer):
        """The document laid out on the printer's own page (else Qt adds a 2 cm margin of its own)."""
        self.doc.setPageSize(QSizeF(printer.pageLayout().paintRectPoints().size()))
        self.doc.setDocumentMargin(0)

    def _pages(self):
        self.pages.setText(tr_("{} sayfa · A4 yatay").replace("{}", str(self.view.pageCount())))

    def print_(self):
        from PyQt6.QtPrintSupport import QPrintDialog
        dlg = QPrintDialog(self.printer, self)
        if dlg.exec():
            self._fit(self.printer)
            self.doc.print(self.printer)
            self.ctx.ok("Rapor yazıcıya gönderildi")

    def save_pdf(self):
        """The same document as the preview, into a PDF file."""
        from PyQt6.QtPrintSupport import QPrinter
        path, _ = QFileDialog.getSaveFileName(self, "PDF olarak kaydet", f"{_file_stem(self.rep)}.pdf", "PDF (*.pdf)")
        if not path:
            return
        out = QPrinter(QPrinter.PrinterMode.HighResolution)
        out.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        out.setPageLayout(self.printer.pageLayout())
        out.setOutputFileName(path)
        self._fit(out)
        self.ctx.save_file(lambda: self.doc.print(out), "Rapor PDF olarak kaydedildi")


class VersionsDialog(QDialog):
    """The saved versions of the reports (never changed): open one to see it as it was, export it."""

    def __init__(self, ctx, parent=None):
        super().__init__(parent)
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
        pv = button("Ön izleme", "eye")
        pv.clicked.connect(self.preview)
        row.addWidget(pv)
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

    def preview(self):
        if not self.rep:
            return self.ctx.fail("Önce bir sürümü açın")
        PreviewDialog(self.ctx, self.rep, self).exec()

    def export(self, fmt_: str):
        if not self.rep:
            return self.ctx.fail("Önce bir sürümü açın")
        export_report(self, self.ctx, self.rep, fmt_, f"rapor_surum_{self.rep['saved']['id']}")
