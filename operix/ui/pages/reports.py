# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Reports: per unit / line / machine / owner / category (open by state, completion and first-deadline success,
given time and time to finish in work days), plan versus actual, the delay and action report, delay reasons (Pareto)
and data quality. The tables come from services/reports.py — the same as the web and Excel.

Layout: the reports listed on the left in three sections (by group · time and delay · process and quality), the
chosen one on the right with what it answers, its scope (period, unit), the four figures, its chart and table.
'Ön izleme' shows the printed document (services/report_files.html_doc, A4 portrait) page by page: print it or save
it as PDF from there. Excel / CSV / PDF files under 'Dışa aktar'."""
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QMarginsF, QPointF, QSize, QSizeF, Qt
from PyQt6.QtGui import QPageLayout, QPageSize, QTextDocument
from PyQt6.QtWidgets import (QComboBox, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QListWidget, QListWidgetItem,
                             QMenu, QVBoxLayout, QWidget)

from ...i18n import t as tr_
from ...services import departments, report_files, reports
from ..base import Cell, Page, fit_rows, make_table, selected_key, set_rows
from ..theme import T
from ..charts import CumulativeFlow, StagePipeline, WeekBars
from ..widgets import Card, HBarChart, KpiCard, TileRow, button, label, scroll_column

REPORTS = reports.REPORTS
KEY_ROLE = Qt.ItemDataRole.UserRole


def _shape(t, heads: list[str]):
    """A report table's columns: the task text (or the first column) takes the free room, the others fit their
    content."""
    t.setColumnCount(len(heads))
    t.setHorizontalHeaderLabels(heads)
    stretch = next((i for i, h in enumerate(heads) if h in ("İş tanımı",)), 0)
    for i in range(len(heads)):
        t.horizontalHeader().setSectionResizeMode(
            i, QHeaderView.ResizeMode.Stretch if i == stretch else QHeaderView.ResizeMode.Interactive)
    t.setProperty("stretch_cols", [stretch])
    t.setProperty("auto_cols", [i for i in range(len(heads)) if i != stretch])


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
        area, right = scroll_column(12)                       # a low window scrolls instead of squeezing the flow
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
        # the flow report: its stages as a line of cards, the cumulative flow and the weekly arrivals / finishes
        self.flow_box = QWidget()
        fl = QVBoxLayout(self.flow_box)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(12)
        self.stage_card = Card("Aşamalar", "Şu an bekleyen işler ve bekleme süreleri (iş günü) · ayrıntı için "
                                            "kartın üzerine gelin")
        self.stages = StagePipeline()
        self.stage_card.body.addWidget(self.stages)
        fl.addWidget(self.stage_card)
        charts = QHBoxLayout()
        charts.setSpacing(12)
        self.cfd_card = Card("Kümülatif akış", "Hafta sonlarında durumlara göre iş sayısı (son 12 hafta)")
        self.cfd = CumulativeFlow()
        self.cfd_card.body.addWidget(self.cfd)
        self.week_card = Card("Gelen ve biten iş", "Haftalık: açılan işler ve gerçek bitişi olan işler")
        self.weeks = WeekBars()
        self.week_card.body.addWidget(self.weeks)
        charts.addWidget(self.cfd_card, 3)
        charts.addWidget(self.week_card, 2)
        fl.addLayout(charts)
        right.addWidget(self.flow_box)
        card = Card()
        self.table = make_table([""], stretch=[0])
        self.table.doubleClicked.connect(self._open)
        card.body.addWidget(self.table, 1)
        self.note = label("", muted=True, wrap=True)
        card.body.addWidget(self.note)
        right.addWidget(card, 1)
        main.addWidget(area, 1)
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
        self.flow_box.setVisible(key == "flow")
        if key == "flow":
            f = rep["flow"]
            self.stages.set_data(f["stages"])
            band = {"Tamamlandı": T.c["success"], "Onay bekliyor": T.c["warning"], "Devam / bekleme": T.c["primary"],
                    "Başlanmamış": T.c["faint"]}
            self.cfd.set_data(rep["cfd"]["labels"], [(name, [float(x) for x in vals], band.get(name, T.c["muted"]))
                                                     for name, vals in rep["cfd"]["bands"]])
            w = f["weeks"]
            self.weeks.set_data(w["labels"], [("Gelen", [float(x) for x in w["arrived"]], T.c["primary"]),
                                              ("Biten", [float(x) for x in w["finished"]], T.c["success"])])
        if key == "pareto":
            self.chart.set_data([(n, float(c)) for n, c in rep["pareto"]])
        heads = [h["t"] for h in rep["heads"]]
        t = self.table
        t.setSortingEnabled(False)
        if key != getattr(self, "_shown", None):             # another report: its own order (the flow's stages)
            t.horizontalHeader().setSortIndicator(-1, Qt.SortOrder.AscendingOrder)
            self._shown = key
        _shape(t, heads)
        t.setSortingEnabled(True)
        data = [[Cell(c["t"], c["tone"], bold=c["bold"],
                      num=c["v"] if h["n"] and isinstance(c["v"], (int, float)) else None)
                 for h, c in zip(rep["heads"], r["cells"])] for r in rep["rows"]]
        set_rows(t, data, [r["key"] for r in rep["rows"]])
        t.setMinimumHeight(min(420, 46 + 42 * len(data)) if key == "flow" else 0)   # the seven stages in full
        m = rep.get("meta", {})
        verdict = f"{tr_(rep['flow']['verdict'])}\n" if rep.get("flow") else ""
        self.note.setText(f"{verdict}{rep['note']}\n{m.get('generated_at', '')} · formül sürümü {m.get('formula_version', '')}"
                          f" · süreler iş günü · {len(rep['rows'])} satır")

    def _open(self, *_):
        k = selected_key(self.table)
        row = next((r for r in self.rep.get("rows", []) if r["key"] == k), None)
        if row and row["task"]:
            from ..task_dialogs import open_card
            open_card(self, row["task"])                # over the report, as on the web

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
    """The report as it will be printed (A4 portrait, page by page, the report's name at the top and 'Sayfa i / n' at
    the bottom of every page): zoom, print, save as PDF."""
    HEAD, FOOT = 26.0, 24.0                                  # points above / below the text of every page

    def __init__(self, ctx, rep: dict, parent=None):
        super().__init__(parent)
        from PyQt6.QtPrintSupport import QPrinter, QPrintPreviewWidget
        self.ctx, self.rep = ctx, rep
        self.setWindowTitle(f"{tr_('Ön izleme')} · {tr_(rep['title'])}")
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        tall = screen.availableGeometry().height() - 60 if screen else 1000
        self.resize(900, max(700, min(1100, tall)))
        self.doc = QTextDocument(self)
        self.doc.setHtml(report_files.html_doc(rep, t=tr_))
        self.printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        self.printer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4), QPageLayout.Orientation.Portrait,
                                               QMarginsF(12, 10, 12, 10), QPageLayout.Unit.Millimeter))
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
        self.view.paintRequested.connect(self._render)
        self.view.previewChanged.connect(self._pages)
        zo.clicked.connect(lambda: self.view.zoomOut())
        zi.clicked.connect(lambda: self.view.zoomIn())
        fit.clicked.connect(lambda: self.view.fitInView())
        lay.addWidget(self.view, 1)
        # the whole page in view: 'fit to width' on a portrait page can swing for ever (the scroll bar comes and
        # goes as the zoom changes)
        self.view.fitInView()

    def _render(self, printer):
        """Every page: the running header (OPERIX · report · scope), the page's part of the document, the footer
        (generated at · formula version, 'Sayfa i / n'). The document is laid out at its true size: a point in it
        is a point on paper."""
        from PyQt6.QtCore import QRectF
        from PyQt6.QtGui import QColor, QFont, QPainter, QPen
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        dpi = screen.logicalDotsPerInchY() if screen else 96.0
        k = dpi / 72.0                                       # document units per point
        area = printer.pageLayout().paintRectPoints()
        body_h = area.height() - self.HEAD - self.FOOT
        self.doc.setDocumentMargin(0)
        self.doc.setPageSize(QSizeF(area.width() * k, body_h * k))
        n = self.doc.pageCount()
        p = QPainter(printer)
        dev = printer.resolution() / 72.0                    # device pixels per point
        rep, m = self.rep, self.rep.get("meta", {})
        scope = reports.scope(rep)
        small = QFont("Segoe UI")
        small.setPointSizeF(7.5)
        bold = QFont(small)
        bold.setBold(True)
        muted, line, accent = QColor("#5F6B7A"), QColor("#DDE3EA"), QColor("#005FB8")
        W = area.width() * dev
        for i in range(n):
            if i:
                printer.newPage()
            # header
            p.setFont(bold)
            p.setPen(accent)
            p.drawText(QRectF(0, 0, W, self.HEAD * dev - 8 * dev), Qt.AlignmentFlag.AlignLeft |
                       Qt.AlignmentFlag.AlignVCenter, "OPERIX")
            off = p.fontMetrics().horizontalAdvance("OPERIX  ")
            p.setFont(small)
            p.setPen(muted)
            p.drawText(QRectF(off, 0, W - off, self.HEAD * dev - 8 * dev), Qt.AlignmentFlag.AlignLeft |
                       Qt.AlignmentFlag.AlignVCenter, tr_(rep["title"]))
            p.drawText(QRectF(0, 0, W, self.HEAD * dev - 8 * dev), Qt.AlignmentFlag.AlignRight |
                       Qt.AlignmentFlag.AlignVCenter, scope)
            p.setPen(QPen(line, 0.6 * dev))
            p.drawLine(QPointF(0, (self.HEAD - 6) * dev), QPointF(W, (self.HEAD - 6) * dev))
            # body
            p.save()
            p.translate(0, self.HEAD * dev)
            p.setClipRect(QRectF(0, 0, W, body_h * dev))
            p.scale(dev / k, dev / k)
            p.translate(0, -i * body_h * k)
            self.doc.drawContents(p, QRectF(0, i * body_h * k, area.width() * k, body_h * k))
            p.restore()
            # footer
            fy = (self.HEAD + body_h + 6) * dev
            p.setPen(QPen(line, 0.6 * dev))
            p.drawLine(QPointF(0, fy), QPointF(W, fy))
            p.setFont(small)
            p.setPen(muted)
            box = QRectF(0, fy + 2 * dev, W, (self.FOOT - 8) * dev)
            p.drawText(box, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       f"{tr_('Oluşturulma')}: {m.get('generated_at', '')} · {tr_('Formül sürümü')} "
                       f"{m.get('formula_version', '')} · {tr_('Süreler: iş günü')}")
            p.drawText(box, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       tr_("Sayfa {} / {}").replace("{}", str(i + 1), 1).replace("{}", str(n), 1))
        p.end()

    def _pages(self):
        self.pages.setText(tr_("{} sayfa · A4 dikey").replace("{}", str(self.view.pageCount())))

    def print_(self):
        from PyQt6.QtPrintSupport import QPrintDialog
        dlg = QPrintDialog(self.printer, self)
        if dlg.exec():
            self._render(self.printer)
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
        out.setDocName(tr_(self.rep["title"]))
        self.ctx.save_file(lambda: self._render(out), "Rapor PDF olarak kaydedildi")


class VersionsDialog(QDialog):
    """The saved versions of the reports (never changed): open one to see it as it was, export it."""

    def __init__(self, ctx, parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.setWindowTitle("Kayıtlı rapor sürümleri")
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        room = screen.availableGeometry() if screen else None
        self.resize(min(1240, room.width() - 80) if room else 1240, min(860, room.height() - 60) if room else 860)
        lay = QVBoxLayout(self)
        lay.addWidget(label("Kayıtlı rapor sürümleri", h2=True))
        lay.addWidget(label("Kaydedildiği andaki hâliyle; sonradan değişen veriler kayıtlı sürümü değiştirmez.",
                            muted=True, wrap=True))
        self.list = make_table(["No", "Rapor", "Kaydeden", "Zaman", "Satır", "Formül", "Veri sürümü"], stretch=[1])
        self.list.doubleClicked.connect(lambda _: self.open_version())
        self.list.itemSelectionChanged.connect(lambda: self.open_version(quiet=True))   # chosen = shown
        lay.addWidget(self.list)
        self.info = label("", wrap=True)
        self.info.setStyleSheet("font-weight:600;")
        lay.addWidget(self.info)
        self.view = make_table([""], stretch=[0])
        lay.addWidget(self.view, 1)
        self.empty = label("Kayıtlı sürüm yok. Raporlar sayfasında 'Sürüm kaydet' ile bir raporun bu hâlini "
                           "saklayın.", muted=True, wrap=True)
        lay.addWidget(self.empty)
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
        fit_rows(self.list, 6)
        self.list.setVisible(bool(self.items))
        self.view.setVisible(bool(self.items))
        self.empty.setVisible(not self.items)
        self.rep: dict | None = None
        if self.items:
            self.list.selectRow(0)                       # the newest open at once

    def open_version(self, quiet: bool = False):
        sid = selected_key(self.list)
        if sid is None:
            return None if quiet else self.ctx.fail("Önce bir sürüm seçin")
        with self.ctx.scope() as s:
            self.rep = rep = report_files.version(s, self.ctx.user, sid)
        _shape(self.view, [h["t"] for h in rep["heads"]])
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
