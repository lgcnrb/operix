# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Turkish display formats shared by the desktop, the web data and the Excel export: numbers, rates, dates."""
from datetime import date, datetime


def num(v, thousands: bool = True) -> str:
    """1.250 · 2,5 · 0,125 (no needless zeros)."""
    if v is None:
        return ""
    v = round(float(v), 3)
    if v == int(v):
        return f"{int(v):,}".replace(",", ".") if thousands else str(int(v))
    s = f"{v:,.3f}".rstrip("0").rstrip(".")
    return s.replace(",", "§").replace(".", ",").replace("§", ".") if thousands else s.replace(",", "").replace(".", ",")


def pct(v: float | None) -> str:
    """%72,5 — or "—" when there was nothing to divide by (never an error, never a misleading 0)."""
    return "—" if v is None else f"%{num(v)}"


def due_text(end: date, left: int, due_today: bool) -> str:
    if due_today:
        return "bugün bitmeli"
    if left == 0:
        return f"Termin: {day(end)}"
    return f"{left} iş günü kaldı"


def day(d: date | datetime | None) -> str:
    if d is None:
        return ""
    return d.strftime("%d.%m.%Y")


def stamp(d: datetime | None) -> str:
    if d is None:
        return ""
    return d.strftime("%d.%m.%Y %H:%M")


def days(n: int | None) -> str:
    return "" if n is None else f"{n} iş günü"           # every duration is counted in work days
