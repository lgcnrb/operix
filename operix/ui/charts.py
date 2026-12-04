# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Two charts of the management dashboard, drawn like the others in widgets.py (theme colours, text beside colour):
  - StackedBars: one bar per person / unit, split by state (done, going on, on hold, overdue), the total at the end;
  - MiniGantt: critical and high tasks on a day axis — the first plan as a grey bar, the current plan in the state's
    colour, the overdue part red, today as a red line. Clicking a row opens the task."""
from datetime import date, timedelta

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QFontMetrics, QPen

from .. import fmt
from .theme import T, qcolor
from .widgets import _Chart


class StackedBars(_Chart):
    ROW = 30

    def __init__(self):
        super().__init__()
        self.rows: list[tuple[str, list[float]]] = []
        self.parts: list[tuple[str, str]] = []           # (label, colour)
        self.setMinimumHeight(80)

    def set_data(self, rows: list[tuple[str, list[float]]], parts: list[tuple[str, str]]):
        changed = rows != self.rows
        self.rows, self.parts = rows, parts
        self.setMinimumHeight(max(80, len(rows) * self.ROW + 34))
        if changed:
            self._grow()
        self.update()

    def paintEvent(self, e):
        p = self._painter()
        if not self.rows:
            return self._empty(p)
        c = T.c
        fm = QFontMetrics(self._font(12))
        mx = max(sum(v) for _, v in self.rows) or 1
        lw = min(150, int(self.width() * 0.28))
        x = 0.0                                           # legend
        p.setFont(self._font(11))
        for label, col in self.parts:
            p.setBrush(qcolor(col))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(x, 6, 10, 10), 2, 2)
            p.setPen(qcolor(c["muted"]))
            w = QFontMetrics(self._font(11)).horizontalAdvance(label)
            p.drawText(QRectF(x + 14, 0, w + 6, 22), Qt.AlignmentFlag.AlignVCenter, label)
            x += w + 30
        for i, (name, vals) in enumerate(self.rows):
            y = 30 + i * self.ROW
            p.setFont(self._font(12))
            p.setPen(qcolor(c["text"]))
            p.drawText(QRectF(0, y, lw - 8, self.ROW), Qt.AlignmentFlag.AlignVCenter,
                       fm.elidedText(name, Qt.TextElideMode.ElideRight, lw - 10))
            full = self.width() - lw - 44
            left = float(lw)
            for (_label, col), v in zip(self.parts, vals):
                if v <= 0:
                    continue
                w = full * v / mx * self.progress
                r = QRectF(left, y + 6, max(1.0, w - 1), self.ROW - 12)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(col))
                p.drawRect(r)
                if w > 22:
                    p.setPen(qcolor("#ffffff"))
                    p.setFont(self._font(11, True))
                    p.drawText(r, Qt.AlignmentFlag.AlignCenter, fmt.num(v))
                left += w
            p.setPen(qcolor(c["muted"]))
            p.setFont(self._font(12, True))
            p.drawText(QRectF(left + 6, y, 40, self.ROW), Qt.AlignmentFlag.AlignVCenter, fmt.num(sum(vals)))


class MiniGantt(_Chart):
    ROW = 28
    opened = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.rows: list[dict] = []
        self.start = self.end = date.today()
        self.setMinimumHeight(90)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_data(self, rows: list[dict], start: date, end: date):
        self.rows, self.start, self.end = rows, start, end
        self.setMinimumHeight(max(90, len(rows) * self.ROW + 34))
        self.update()

    def _geom(self):
        lw = min(220, int(self.width() * 0.34))
        days = max(1, (self.end - self.start).days + 1)
        return lw, (self.width() - lw - 6) / days

    def _x(self, d: date, lw: float, per: float) -> float:
        return lw + max(0, min((d - self.start).days, (self.end - self.start).days + 1)) * per

    def mousePressEvent(self, e):
        i = int((e.position().y() - 26) // self.ROW)
        if 0 <= i < len(self.rows):
            self.opened.emit(self.rows[i]["id"])

    def paintEvent(self, e):
        p = self._painter()
        if not self.rows:
            return self._empty(p, "Açık yüksek / kritik iş yok")
        c = T.c
        lw, per = self._geom()
        fm = QFontMetrics(self._font(12))
        p.setFont(self._font(10))
        d = self.start
        step = 1 if per >= 26 else 2 if per >= 13 else 7
        while d <= self.end:                              # day axis
            x = self._x(d, lw, per)
            p.setPen(qcolor(c["muted"]))
            p.drawText(QRectF(x, 0, per * step, 20), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       d.strftime("%d.%m"))
            p.setPen(QPen(qcolor(c["grid"]), 1))
            p.drawLine(int(x), 22, int(x), self.height())
            d += timedelta(days=step)
        today = date.today()
        for i, r in enumerate(self.rows):
            y = 26 + i * self.ROW
            p.setFont(self._font(12))
            p.setPen(qcolor(c["text"]))
            p.drawText(QRectF(0, y, lw - 8, self.ROW), Qt.AlignmentFlag.AlignVCenter,
                       fm.elidedText(f"#{r['id']} {r['title']}", Qt.TextElideMode.ElideRight, lw - 10))
            a = r["plan_start"] or r["first_due"] or r["plan_end"]
            first, cur = r["first_due"] or r["plan_end"], r["plan_end"]
            if a and first:                               # the first plan (baseline)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(c["grid"]))
                x1, x2 = self._x(a, lw, per), self._x(first + timedelta(days=1), lw, per)
                p.drawRoundedRect(QRectF(x1, y + 7, max(3, x2 - x1), self.ROW - 14), 4, 4)
            if a and cur:                                 # the current plan, in the state's colour
                tone = ("warning" if r["status"] in ("ON_HOLD", "SUSPENDED") else
                        "success" if r["status"] in ("DONE", "WAITING_APPROVAL") else "primary")
                x1, x2 = self._x(r["actual_start"] or a, lw, per), self._x(cur + timedelta(days=1), lw, per)
                p.setBrush(qcolor(T.tone(tone)[0]))
                p.drawRoundedRect(QRectF(x1, y + 9, max(3, x2 - x1), self.ROW - 18), 3, 3)
                if r["overdue"]:                          # late: it runs on until today
                    xl = self._x(today + timedelta(days=1), lw, per)
                    p.setBrush(qcolor(T.tone("danger")[0]))
                    p.drawRoundedRect(QRectF(x2, y + 9, max(3, xl - x2), self.ROW - 18), 3, 3)
        if self.start <= today <= self.end:
            x = self._x(today, lw, per) + per / 2
            p.setPen(QPen(qcolor(T.tone("danger")[0]), 2))
            p.drawLine(int(x), 20, int(x), self.height())
