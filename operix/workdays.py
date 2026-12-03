# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Work-day calendar: every duration, delay and "days left" is counted in work days.

Rules (the standard's §5, with work days instead of calendar days):
  - between(a, b) = the number of work days in (a, b]: the same day is 0, Friday → Monday is 1.
    Negative when b is before a (an early finish).
  - The working week and the holidays come from the settings ("work_week": ISO weekday digits, "12345" = Monday–
    Friday; "holidays": ISO dates separated by commas). Missing settings → Monday–Friday, no holidays.
  - A deadline holds until the end of its day: overdue is a calendar fact (today > deadline); how late it is, is
    counted in work days (so a task due on Friday is overdue on Saturday with 0 work days late)."""
from __future__ import annotations

from datetime import date, timedelta

DEFAULT_WEEK = "12345"


class WorkCalendar:
    def __init__(self, week: str = DEFAULT_WEEK, holidays=()):
        self.week = frozenset(int(c) for c in (week or DEFAULT_WEEK) if c in "1234567") or frozenset(range(1, 6))
        self.holidays = frozenset(holidays)

    def is_workday(self, d: date) -> bool:
        return d.isoweekday() in self.week and d not in self.holidays

    def between(self, a: date | None, b: date | None) -> int | None:
        """Work days in (a, b]; 0 for the same day; negative when b < a; None when a date is missing."""
        if a is None or b is None:
            return None
        if b < a:
            return -self.between(b, a)
        span = (b - a).days
        weeks, rest = divmod(span, 7)
        n = weeks * len(self.week)                       # every full week has the same work days
        d = a + timedelta(days=7 * weeks)
        for _ in range(rest):
            d += timedelta(days=1)
            if d.isoweekday() in self.week:
                n += 1
        n -= sum(1 for h in self.holidays if a < h <= b and h.isoweekday() in self.week)
        return n

    def add(self, d: date, n: int) -> date:
        """The work day n work days after d (n ≥ 0); used for suggested deadlines."""
        while n > 0:
            d += timedelta(days=1)
            if self.is_workday(d):
                n -= 1
        return d


DEFAULT = WorkCalendar()


WEEKS = {"12345": "Pazartesi – Cuma", "123456": "Pazartesi – Cumartesi", "1234567": "Her gün"}


def _one(part: str) -> date | None:
    from datetime import datetime
    for f in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(part, f).date()
        except ValueError:
            pass
    return None


def parse_holidays(text: str) -> list[date]:
    """Dates separated by commas / lines, as 2026-12-31 or 31.12.2026; anything else is ignored."""
    out = []
    for part in (text or "").replace(";", ",").replace("\n", ",").split(","):
        d = _one(part.strip()) if part.strip() else None
        if d:
            out.append(d)
    return sorted(set(out))


def clean_holidays(text: str) -> str:
    """The stored form of the holidays setting (ISO dates, comma separated); ValueError on a date it cannot read."""
    bad = [p.strip() for p in (text or "").replace(";", ",").replace("\n", ",").split(",")
           if p.strip() and _one(p.strip()) is None]
    if bad:
        raise ValueError(f"Tarih okunamadı: {', '.join(bad[:3])} (gg.aa.yyyy yazın)")
    return ",".join(d.isoformat() for d in parse_holidays(text))


def from_settings(s) -> WorkCalendar:
    """The calendar of this installation (Settings → Task rules)."""
    from .db import get_setting
    return WorkCalendar(get_setting(s, "work_week", DEFAULT_WEEK), parse_holidays(get_setting(s, "holidays", "")))
