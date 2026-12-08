# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Excel output in one style: a title and what the file holds on top, then a table (coloured header, frozen, filtered,
striped rows, real numbers / percentages / dates, column widths from the content), the report's note under it, and
print settings (landscape, one page wide, the header row on every page, page numbers).
  - write: any table (a table's right-click menu, the access log);
  - export_tasks: the task list with a summary sheet (the import reads it back);
  - report_book: a report of the report engine — the same figures as on screen, its indicators on top, a chart sheet
    for the reports that have a chart."""
from datetime import date, datetime

from ..paths import staged_output

BRAND, INK, MUTED, LINE, STRIPE = "005FB8", "1F2937", "6B7280", "D0D7E2", "F4F7F6"
TONES = {"danger": "B42318", "warning": "B54708", "success": "067647"}
HEAD_ROW = 4                       # title, facts, empty row, then the table (task lists and plain tables)


def _styles():
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    return Alignment, Border, Font, PatternFill, Side


def _cell(ws, row, column, value):
    cell = ws.cell(row, column, value)
    if isinstance(value, str):
        cell.data_type = "s"  # export literal text, including leading equals signs and Excel error names
    return cell


def save_workbook(wb, path):
    with staged_output(path) as staged:
        wb.save(staged)
    return path


def _title(ws, title: str, facts: str, width: int):
    """Row 1: the title, row 2: what the file holds (when, how much, the units)."""
    _a, _b, Font, _p, _s = _styles()
    _cell(ws, 1, 1, title)
    ws["A1"].font = Font(name="Arial", size=15, bold=True, color=BRAND)
    _cell(ws, 2, 1, facts)
    ws["A2"].font = Font(name="Arial", size=9, color=MUTED)
    ws.row_dimensions[1].height = 24


def _width_of(v) -> int:
    if v is None:
        return 0
    if isinstance(v, datetime):
        return 16
    if isinstance(v, date):
        return 11
    if isinstance(v, float):
        return len(f"{v:.1f}")
    return max((len(x) for x in str(v).split("\n")), default=0)


def _table(ws, top: int, headers: list[str], rows: list[list], widths: list[int] | None = None,
           tones: list[list[str | None]] | None = None, bold: list[list[bool]] | None = None,
           formats: list[str | None] | None = None, percent_cells: set[tuple[int, int]] | None = None) -> int:
    """Writes the table with its header on row `top`; returns the last row. `formats` per column: 'pct' (a
    percentage given as 0…100), 'int', 'dec', 'id' (#12) or None (as the value is)."""
    Alignment, Border, Font, PatternFill, Side = _styles()
    from openpyxl.utils import get_column_letter
    head, thin = PatternFill("solid", fgColor=BRAND), Side(style="thin", color=LINE)
    stripe = PatternFill("solid", fgColor=STRIPE)
    for k, h in enumerate(headers, start=1):
        c = _cell(ws, top, k, h)
        c.font, c.fill = Font(name="Arial", bold=True, color="FFFFFF", size=10), head
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(left=thin, right=thin)
    ws.row_dimensions[top].height = 30
    # a long header wraps on two lines, but its longest word must fit
    longest = [max(len(h) // 2 + 4, max(len(w) for w in h.split()) + 4) if len(h) > 14 else len(h) + 3
               for h in headers]
    for i, r in enumerate(rows):
        n = top + 1 + i
        for k, v in enumerate(r):
            f = formats[k] if formats and k < len(formats) else None
            if percent_cells and (i, k) in percent_cells:
                f = "pct"
            if isinstance(v, datetime):
                v = v.replace(tzinfo=None)
            if f == "pct" and isinstance(v, (int, float)) and not isinstance(v, bool):
                v = v / 100
            c = _cell(ws, n, k + 1, v)
            tone = tones[i][k] if tones and k < len(tones[i]) else None
            c.font = Font(name="Arial", size=10, bold=bool(bold and k < len(bold[i]) and bold[i][k]),
                          color=TONES.get(tone, INK))
            c.border = Border(bottom=thin)
            if i % 2:
                c.fill = stripe
            if isinstance(v, datetime):
                c.number_format = "DD.MM.YYYY HH:MM"
            elif isinstance(v, date):
                c.number_format = "DD.MM.YYYY"
            elif f == "pct" and isinstance(v, (int, float)):
                c.number_format = "0.0%"
            elif f == "id" and isinstance(v, int):
                c.number_format = '"#"0'
            elif isinstance(v, float):
                c.number_format = "#,##0.0"
            elif isinstance(v, int) and not isinstance(v, bool):
                c.number_format = "#,##0"
            if isinstance(v, str) and v in ("—", "-"):
                c.alignment = Alignment(horizontal="center")
            elif isinstance(v, str) and len(v) > 45:
                c.alignment = Alignment(wrap_text=True, vertical="top")
            else:
                c.alignment = Alignment(vertical="top")
            if k < len(longest):
                longest[k] = max(longest[k], _width_of(v) + 2)
    for k in range(len(headers)):
        w = widths[k] if widths and k < len(widths) else min(55, max(8, longest[k]))
        ws.column_dimensions[get_column_letter(k + 1)].width = w
    from textwrap import wrap
    column_widths = [ws.column_dimensions[get_column_letter(k + 1)].width for k in range(len(headers))]
    for i, values in enumerate(rows, start=top + 1):
        lines = 1
        for k, (value, width) in enumerate(zip(values, column_widths), start=1):
            if isinstance(value, str) and ("\n" in value or _width_of(value) > width - 2):
                ws.cell(i, k).alignment = Alignment(vertical="top", wrap_text=True)
                lines = max(lines, sum(max(1, len(wrap(part, width=max(4, int(width) - 3))))
                                       for part in value.split("\n")))
        ws.row_dimensions[i].height = min(405, max(19, 14 * lines + 6))
    last = top + len(rows)
    ws.freeze_panes = ws.cell(top + 1, 1)
    if rows:
        ws.auto_filter.ref = f"A{top}:{get_column_letter(len(headers))}{last}"
    return last


def _note(ws, row: int, text: str, ncols: int):
    if not text:
        return
    Alignment, _b, Font, _p, _s = _styles()
    from openpyxl.utils import get_column_letter
    ws.merge_cells(f"A{row}:{get_column_letter(max(1, ncols))}{row}")
    c = _cell(ws, row, 1, text)
    c.font = Font(name="Arial", size=9, italic=True, color=MUTED)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    width = sum((ws.column_dimensions[get_column_letter(k + 1)].width or 10) for k in range(max(1, ncols)))
    ws.row_dimensions[row].height = max(15, 13 * (len(text) // max(20, int(width * 1.1)) + 1))


def _print(ws, title: str, head_row: int, portrait: bool = False):
    ws.page_setup.orientation = "portrait" if portrait else "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{head_row}:{head_row}"
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.6
    ws.oddHeader.left.text = f"OPERIX · {title}"
    ws.oddHeader.left.size = 8
    ws.oddFooter.right.text = "Sayfa &P / &N"
    ws.oddFooter.right.size = 8
    ws.sheet_view.showGridLines = False


def _book(title: str):
    from openpyxl import Workbook
    wb = Workbook()
    wb.properties.creator = "OPERIX"
    wb.properties.title = title
    return wb


def _sheet_name(s: str) -> str:
    for ch in "[]:*?/\\":
        s = s.replace(ch, "-")
    return s[:30] or "Sayfa"


def _now() -> str:
    return datetime.now().strftime("%d.%m.%Y %H:%M")


def write(path: str, title: str, headers: list[str], rows: list[list], widths: list[int] | None = None,
          sheets: list[tuple[str, list[str], list[list]]] | None = None) -> str:
    """A table as Excel (title, facts, table); `sheets` adds more tables (title, headers, rows)."""
    wb = _book(title)
    first = True
    for name, hdr, data, w in [(title, headers, rows, widths), *((t, h, r, None) for t, h, r in (sheets or []))]:
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = _sheet_name(name)
        _title(ws, name, f"{len(data)} satır · {_now()}", len(hdr))
        _table(ws, HEAD_ROW, hdr, data, w)
        _print(ws, name, HEAD_ROW)
    return save_workbook(wb, path)


TASK_HEADERS = ["No", "İş tanımı", "Kategori", "Birim", "Hat / bölge", "Makine / ekipman", "Sorumlu", "Öncelik",
                "Durum", "İlerleme %", "Plan başlangıç", "İlk termin", "Termin", "Gerçek başlangıç", "Gerçek bitiş",
                "Plan süresi (iş günü)", "Gerçek süre (iş günü)", "Sapma (iş günü)", "Gecikme (iş günü)",
                "Sonraki aksiyon", "Takip tarihi", "Sonuç", "Onaylayan", "Oluşturan", "Açıklama"]
TASK_WIDTHS = [7, 40, 18, 18, 20, 20, 20, 11, 20, 10, 13, 13, 13, 13, 13, 11, 11, 10, 10, 30, 13, 40, 14, 14, 50]
_STATUS_TONE = {"DONE": "success", "WAITING_APPROVAL": "warning", "ON_HOLD": "warning", "SUSPENDED": "warning",
                "PROPOSED": "warning"}


def task_row(r: dict) -> list:
    """Durations and delay in work days; the delay is counted from the FIRST deadline (a revision never hides it)."""
    return [r["id"], r["title"], r["category"], r["department"], r["place"], r.get("machine", ""), r["owner"],
            r["priority_label"], r.get("status_name", r["status_label"]), r["progress"], r["plan_start"], r.get("first_due") or r["plan_end"],
            r["plan_end"], r["actual_start"], r["actual_end"], r["plan_days"], r["actual_days"], r["variance_days"],
            r.get("late_first", r["late_days"]) or None, r.get("next_action", ""), r.get("follow_up"),
            r.get("result", ""), r["approved_by"], r["created_by"], r["description"]]


def _task_tones(r: dict) -> list[str | None]:
    late = r.get("late_first", r["late_days"]) or 0
    t: list[str | None] = [None] * len(TASK_HEADERS)
    t[7] = "danger" if r["priority"] == "CRITICAL" else "warning" if r["priority"] == "HIGH" else None
    t[8] = "danger" if r.get("overdue") else _STATUS_TONE.get(r["status"])
    t[12] = "danger" if r.get("overdue") else None
    t[18] = "danger" if late > 0 else None
    t[20] = "danger" if r.get("follow_up_late") else None
    return t


def export_tasks(rows: list[dict], path: str, summary: dict | None = None) -> str:
    """The task list as Excel; with `summary` a second sheet with the dashboard numbers."""
    wb = _book("İş listesi")
    ws = wb.active
    ws.title = "İşler"
    late = sum(1 for r in rows if r.get("overdue"))
    _title(ws, "OPERIX · İş listesi", f"{len(rows)} iş · {late} geciken · {_now()} · süreler iş günü; gecikme ilk "
                                      f"termine göre sayılır", len(TASK_HEADERS))
    fmt_ = ["id"] + [None] * (len(TASK_HEADERS) - 1)
    _table(ws, HEAD_ROW, TASK_HEADERS, [task_row(r) for r in rows], TASK_WIDTHS,
           tones=[_task_tones(r) for r in rows], bold=[[k == 1 for k in range(len(TASK_HEADERS))] for _ in rows],
           formats=fmt_)
    ws.freeze_panes = ws.cell(HEAD_ROW + 1, 3)            # number and description stay in sight
    _print(ws, "İş listesi", HEAD_ROW)
    if summary is not None:
        sm = wb.create_sheet("Özet")
        _title(sm, "OPERIX · Özet", f"{summary['total']} iş · {_now()}", 3)
        items = [("Toplam iş", summary["total"], None, "Bütün işler (iptal dahil)"),
                 ("Tamamlanan", summary["done"], "success", ""), ("Devam eden", summary["ongoing"], None, ""),
                 ("Geciken", summary["overdue"], "danger" if summary["overdue"] else None, "Termini geçmiş açık işler"),
                 ("İptal edilen", summary["cancelled"], None, ""),
                 ("Onay bekleyen", summary["waiting"], "warning" if summary["waiting"] else None, ""),
                 ("Yüksek / kritik (açık)", summary["priority"], None, ""),
                 ("Tamamlanma oranı", summary["completion_rate"], None, "Tamamlanan ÷ (tamamlanan + açık)"),
                 ("İlk termin başarısı", summary["on_time_rate"], None, "İlk terminde ya da önce biten işler")]
        _table(sm, HEAD_ROW, ["Gösterge", "Değer", "Açıklama"],
               [[a, "—" if b is None else b, d] for a, b, _t, d in items], [28, 14, 44],
               tones=[[None, t, None] for _a, _b, t, _d in items], bold=[[True, True, False] for _ in items])
        for i in (7, 8):                                   # the two rates are real percentages
            c = sm.cell(HEAD_ROW + 1 + i, 2)
            if isinstance(c.value, (int, float)):
                c.value, c.number_format = c.value / 100, "0.0%"
        sm.auto_filter.ref = None
        _print(sm, "Özet", HEAD_ROW)
    return save_workbook(wb, path)


# ---------------------------------------------------------------- reports
def _report_values(rep: dict):
    """Mixed indicator columns keep the unit of each cell, including counts next to percentages."""
    from .reports import excel_rows
    heads, data = excel_rows(rep)
    formats = ["id" if h == "No" else None for h in heads]
    percent_cells = set()
    for i, row in enumerate(rep["rows"]):
        for k, cell in enumerate(row["cells"]):
            if formats[k] == "id" and isinstance(cell["v"], int):
                data[i][k] = cell["v"]
            elif rep["heads"][k]["n"] and "%" in cell["t"]:
                percent_cells.add((i, k))
    return heads, data, formats, percent_cells


def _facts(rep: dict) -> str:
    m = rep.get("meta", {})
    parts = [f"Oluşturulma: {m.get('generated_at', '')}", f"Formül sürümü: {m.get('formula_version', '')}",
             "Süreler: iş günü", f"Satır: {len(rep.get('rows', []))}", f"Kapsamdaki iş: {m.get('tasks', '')}"]
    from .reports import scope
    if scope(rep):
        parts.insert(0, f"Kapsam: {scope(rep)}")
    saved = rep.get("saved")
    if saved:
        parts.insert(0, f"Kayıtlı sürüm #{saved['id']} ({saved.get('username', '')})")
    return " · ".join(parts)


def _kpis(ws, row: int, rep: dict):
    """The report's four indicators as tiles above the table (the same as on screen)."""
    Alignment, Border, Font, PatternFill, Side = _styles()
    k = rep.get("kpis") or {}
    if not k:
        return False
    from .reports import kpi_tiles
    tiles = kpi_tiles(rep)
    ncols = len(rep["heads"])
    # Fit the indicators within the report columns, even for narrow three-column reports.
    spans = [(1, ncols)] * 4 if ncols < 8 else [
        (1 + i * ncols // 4, (i + 1) * ncols // 4) for i in range(4)]
    for i, (tile, (start, end)) in enumerate(zip(tiles, spans)):
        color = {**TONES, "primary": BRAND}.get(tile["tone"], BRAND)
        if ncols < 8:
            cells = [(row + i, f"{tile['label']}   {tile['value']}   ·   {tile['sub']}",
                      Font(name="Arial", size=10, bold=True, color=color))]
        else:
            cells = [(row, tile["label"], Font(name="Arial", size=9, bold=True, color=MUTED)),
                     (row + 1, tile["value"], Font(name="Arial", size=15, bold=True, color=color)),
                     (row + 2, tile["sub"], Font(name="Arial", size=9, color=MUTED))]
        for r, text, font in cells:
            if start < end:
                ws.merge_cells(start_row=r, start_column=start, end_row=r, end_column=end)
            for col in range(start, end + 1):
                ws.cell(r, col).fill = PatternFill("solid", fgColor="EEF4FB")
                if r == row or ncols < 8:
                    ws.cell(r, col).border = Border(top=Side(style="medium", color=color))
            c = _cell(ws, r, start, text)
            c.font = font
            c.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
            ws.row_dimensions[r].height = 29 if ncols < 8 or r == row + 2 else 24
    return True


def report_book(rep: dict, path: str) -> str:
    """A report as a finished Excel file: title and facts, the indicators, the table (tones and bold as on screen),
    the report's note, print settings; a 'Grafik' sheet for the reports with a chart."""
    title = f"OPERIX · {rep.get('title', '')}"
    wb = _book(title)
    ws = wb.active
    ws.title = _sheet_name(rep.get("title", "Rapor"))
    heads, data, formats, percent_cells = _report_values(rep)
    _title(ws, title, _facts(rep), len(heads))
    top = (9 if len(heads) < 8 else 8) if _kpis(ws, 4, rep) else HEAD_ROW
    last = _table(ws, top, heads, data, tones=[[c.get("tone") for c in r["cells"]] for r in rep["rows"]],
                  bold=[[bool(c.get("bold")) for c in r["cells"]] for r in rep["rows"]], formats=formats,
                  percent_cells=percent_cells)
    if not data:
        _note(ws, top + 1, "Bu raporda gösterilecek kayıt yok.", len(heads))
        last = top + 1
    _note(ws, last + 2, rep.get("note", ""), len(heads))
    ws.freeze_panes = f"{'B' if len(heads) > 3 else 'A'}{top + 1}"
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from .reports import wide_for_print
    edge = get_column_letter(len(heads))
    ws.merge_cells(f"A1:{edge}1")
    ws.merge_cells(f"A2:{edge}2")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[2].height = 30
    ws.print_area = f"A1:{edge}{last + (2 if rep.get('note') else 0)}"
    _print(ws, rep.get("title", ""), top, portrait=not wide_for_print(rep))
    _chart(wb, ws, rep, top, last if data else top)
    return save_workbook(wb, path)


_SERIES = {"Tamamlanan": "0F7B0F", "Tamamlandı": "0F7B0F", "Açık": "0078D4", "Devam / bekleme": "0078D4",
           "Geciken": "D92D20", "Onay bekliyor": "F79009", "Başlanmamış": "98A2B3", "Geciken iş": BRAND,
           "Kümülatif %": "D92D20", "Gelen": "0078D4", "Biten": "0F7B0F"}


def _look(ch, top: float | None = None, legend: str = "b"):
    """Visible axes (newer openpyxl hides them), the legend under the chart (not over it), the palette of the
    screens; `top` = the largest count: whole steps on the count axis."""
    from openpyxl.chart.shapes import GraphicalProperties
    from openpyxl.drawing.line import LineProperties
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.legend.position, ch.legend.overlay = legend, False
    if ch.title is not None:
        ch.title.overlay = False
    if top is not None:
        ch.y_axis.number_format, ch.y_axis.majorUnit = "0", max(1, -(-int(top) // 8))
    ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E4E7EC"))
    for s in ch.series:
        color = _SERIES.get(_series_name(s), "667085")
        s.graphicalProperties.solidFill = color
        s.graphicalProperties.line.solidFill = color


def _series_name(s) -> str:
    return getattr(s, "_name", "")


def _named(ch, names: list[str]):
    """openpyxl does not cache the series names; keep them to colour the series."""
    for s, n in zip(ch.series, names):
        s._name = n


def _max(ws, top: int, last: int, cols: list[int]) -> float:
    vals = [ws.cell(r, c).value for r in range(top + 1, last + 1) for c in cols]
    return max((v for v in vals if isinstance(v, (int, float))), default=0)


def _chart(wb, ws, rep: dict, top: int, last: int):
    """Native Excel charts: the Pareto of delay reasons, the cumulative flow, the units / people / … compared."""
    from openpyxl.chart import AreaChart, BarChart, LineChart, Reference
    key = rep.get("key")
    if last <= top:
        return
    if key == "pareto":
        cs = wb.create_sheet("Grafik")
        bar = BarChart()
        bar.title = "Gecikme nedenleri (Pareto)"
        bar.add_data(Reference(ws, min_col=2, min_row=top, max_row=last), titles_from_data=True)
        bar.set_categories(Reference(ws, min_col=1, min_row=top + 1, max_row=last))
        bar.gapWidth = 60
        _named(bar, ["Geciken iş"])
        _look(bar, _max(ws, top, last, [2]))
        line = LineChart()
        line.add_data(Reference(ws, min_col=3, min_row=top, max_row=last), titles_from_data=True)
        _named(line, ["Kümülatif %"])
        _look(line)
        line.y_axis.axId, line.y_axis.number_format = 200, "0%"
        line.y_axis.scaling.min, line.y_axis.scaling.max = 0, 1
        line.y_axis.crosses = "max"
        line.y_axis.majorGridlines = None
        bar += line
        bar.width, bar.height = 26, 13
        cs.add_chart(bar, "A1")
    elif key == "flow" and rep.get("cfd"):
        cs = wb.create_sheet("Grafik")
        cfd = rep["cfd"]
        cs.append(["Hafta sonu", *[b[0] for b in cfd["bands"]]])
        for i, d in enumerate(cfd["labels"]):
            day = date.fromisoformat(d) if isinstance(d, str) else d
            cs.append([day.strftime("%d.%m") if day else "", *[b[1][i] for b in cfd["bands"]]])
        ch = AreaChart()
        ch.grouping, ch.title = "stacked", "Kümülatif akış (hafta sonlarında iş sayısı)"
        n = len(cfd["labels"])
        ch.add_data(Reference(cs, min_col=2, max_col=1 + len(cfd["bands"]), min_row=1, max_row=1 + n),
                    titles_from_data=True)
        ch.set_categories(Reference(cs, min_col=1, min_row=2, max_row=1 + n))
        _named(ch, [b[0] for b in cfd["bands"]])
        _look(ch, max((sum(b[1][i] for b in cfd["bands"]) for i in range(n)), default=0))
        ch.width, ch.height = 26, 13
        cs.add_chart(ch, f"A{n + 4}")
        w = (rep.get("flow") or {}).get("weeks")
        if w:                                              # arrived and finished per week, beside the bands
            col = 2 + len(cfd["bands"])
            cs.cell(row=1, column=col, value="Gelen")
            cs.cell(row=1, column=col + 1, value="Biten")
            for i in range(n):
                cs.cell(row=2 + i, column=col, value=w["arrived"][i])
                cs.cell(row=2 + i, column=col + 1, value=w["finished"][i])
            wb_ = BarChart()
            wb_.title, wb_.gapWidth = "Gelen ve biten iş (haftalık)", 80
            wb_.add_data(Reference(cs, min_col=col, max_col=col + 1, min_row=1, max_row=1 + n), titles_from_data=True)
            wb_.set_categories(Reference(cs, min_col=1, min_row=2, max_row=1 + n))
            _named(wb_, ["Gelen", "Biten"])
            _look(wb_, max([*w["arrived"], *w["finished"], 0]))
            wb_.width, wb_.height = 26, 11
            cs.add_chart(wb_, f"A{n + 32}")
    elif key in ("department", "place", "machine", "owner", "category"):
        cs = wb.create_sheet("Grafik")
        cols = {h: k + 1 for k, h in enumerate(h["t"] for h in rep["heads"])}
        bar = BarChart()
        bar.type, bar.grouping = "bar", "clustered"           # open includes overdue: side by side
        bar.title = f"{rep.get('title', '')}: tamamlanan, açık ve geciken iş"
        end = min(last, top + 15)                          # the first 15 groups stay readable
        names = [n for n in ("Tamamlanan", "Açık", "Geciken") if n in cols]
        for name in names:
            bar.add_data(Reference(ws, min_col=cols[name], min_row=top, max_row=end), titles_from_data=True)
        bar.set_categories(Reference(ws, min_col=1, min_row=top + 1, max_row=end))
        _named(bar, names)
        _look(bar, _max(ws, top, end, [cols[n] for n in names]))
        bar.x_axis.scaling.orientation = "maxMin"         # the table's order, top to bottom
        bar.y_axis.crosses = "max"                        # … and the count axis stays at the bottom
        bar.width, bar.height = 26, max(8, 0.9 * (end - top) + 4)
        cs.add_chart(bar, "A1")
