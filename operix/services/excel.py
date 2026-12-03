# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Excel output: any table (the table's right-click menu), the task list and the reports — one shared style."""
from datetime import date, datetime

from .. import fmt


def write(path: str, title: str, headers: list[str], rows: list[list], widths: list[int] | None = None,
          sheets: list[tuple[str, list[str], list[list]]] | None = None) -> str:
    """One formatted sheet (header row, frozen, filtered); `sheets` adds more (title, headers, rows)."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    head, thin = PatternFill("solid", fgColor="1F6B52"), Side(style="thin", color="D0D7E2")
    wb = Workbook()
    first = True
    for name, hdr, data, w in [(title, headers, rows, widths), *((t, h, r, None) for t, h, r in (sheets or []))]:
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = name[:30]
        ws.append(hdr)
        for c in ws[1]:
            c.font, c.fill = Font(name="Arial", bold=True, color="FFFFFF"), head
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for r in data:
            ws.append([v.replace(tzinfo=None) if isinstance(v, datetime) else v for v in r])
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name="Arial", size=10)
                c.border = Border(bottom=thin)
                if isinstance(c.value, datetime):
                    c.number_format = "DD.MM.YYYY HH:MM"
                elif isinstance(c.value, date):
                    c.number_format = "DD.MM.YYYY"
        for i, h in enumerate(hdr):
            ws.column_dimensions[get_column_letter(i + 1)].width = (w[i] if w and i < len(w) else max(12, len(h) + 4))
        ws.freeze_panes = "A2"
        if data:
            ws.auto_filter.ref = ws.dimensions
    wb.save(path)
    return path


TASK_HEADERS = ["No", "İş tanımı", "Kategori", "Birim", "Hat / bölge", "Makine / ekipman", "Sorumlu", "Öncelik",
                "Durum", "İlerleme %", "Plan başlangıç", "İlk termin", "Termin", "Gerçek başlangıç", "Gerçek bitiş",
                "Plan süresi (iş günü)", "Gerçek süre (iş günü)", "Sapma (iş günü)", "Gecikme (iş günü)",
                "Sonraki aksiyon", "Takip tarihi", "Sonuç", "Onaylayan", "Oluşturan", "Açıklama"]
TASK_WIDTHS = [7, 40, 18, 18, 20, 20, 20, 11, 15, 10, 13, 13, 13, 13, 13, 11, 11, 10, 10, 30, 13, 40, 14, 14, 50]


def task_row(r: dict) -> list:
    """Durations and delay in work days; the delay is counted from the FIRST deadline (a revision never hides it)."""
    return [r["id"], r["title"], r["category"], r["department"], r["place"], r.get("machine", ""), r["owner"],
            r["priority_label"], r["status_label"], r["progress"], r["plan_start"], r.get("first_due") or r["plan_end"],
            r["plan_end"], r["actual_start"], r["actual_end"], r["plan_days"], r["actual_days"], r["variance_days"],
            r.get("late_first", r["late_days"]) or None, r.get("next_action", ""), r.get("follow_up"),
            r.get("result", ""), r["approved_by"], r["created_by"], r["description"]]


def export_tasks(rows: list[dict], path: str, summary: dict | None = None) -> str:
    """The task list as Excel; with `summary` a second sheet with the dashboard numbers."""
    sheets = None
    if summary is not None:
        sheets = [("Özet", ["Gösterge", "Değer"], [
            ["Toplam iş", summary["total"]], ["Tamamlanan", summary["done"]], ["Devam eden", summary["ongoing"]],
            ["Geciken", summary["overdue"]], ["İptal edilen", summary["cancelled"]],
            ["Onay bekleyen", summary["waiting"]], ["Yüksek / kritik (açık)", summary["priority"]],
            ["Tamamlanma oranı", fmt.pct(summary["completion_rate"])],
            ["İlk termin başarısı", fmt.pct(summary["on_time_rate"])]])]
    return write(path, "İşler", TASK_HEADERS, [task_row(r) for r in rows], TASK_WIDTHS, sheets)
