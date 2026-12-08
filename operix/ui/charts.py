# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Charts drawn like the others in widgets.py (theme colours, text beside colour):
  - StackedBars: one bar per person / unit, split by state (done, going on, on hold, overdue), the total at the end;
  - MiniGantt: critical and high tasks on a day axis — the first plan as a grey bar, the current plan in the state's
    colour, the overdue part red, today as a red line. Clicking a row opens the task;
  - the flow report: StagePipeline (the stages as cards, the bottleneck in red), CumulativeFlow (stacked bands per
    week end) and WeekBars (arrived / finished per week)."""
from datetime import date, timedelta

from PyQt6.QtCore import QEvent, QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QFontMetrics, QHelpEvent, QPainterPath, QPen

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


# ---------------------------------------------------------------- the flow report: stages, cumulative flow, weeks
def _tip_box(p, owner, x: float, top: float, lines: list[str]):
    """A hover box (date first, muted) beside x — the same box as the trend chart's."""
    c = T.c
    fm = QFontMetrics(owner._font(12))
    w = max(fm.horizontalAdvance(t) for t in lines) + 20
    h = 14 + 17 * len(lines)
    bx = x + 12 if x + 12 + w < owner.width() else x - 12 - w
    box = QRectF(bx, top, w, h)
    p.setPen(QPen(qcolor(c["border2"]), 1))
    p.setBrush(qcolor(c["surface"]))
    p.drawRoundedRect(box, 8, 8)
    p.setFont(owner._font(12))
    for k, t in enumerate(lines):
        p.setPen(qcolor(c["text"] if k else c["muted"]))
        p.drawText(QRectF(box.left() + 10, box.top() + 7 + 17 * k, w - 12, 17), Qt.AlignmentFlag.AlignVCenter, t)


def _days_text(v) -> str:
    return "—" if v is None else f"{fmt.num(v)} iş günü"


def _legend(p, owner, items: list[tuple[str, str]], left: float, width: float, draw: bool = True) -> float:
    """Swatch + label pairs in rows that wrap; returns the height used."""
    from ..i18n import t as tr_
    fm = QFontMetrics(owner._font(12))
    x, y = left, 0.0
    if draw:
        p.setFont(owner._font(12))
    for label, col in items:
        w = 14 + fm.horizontalAdvance(tr_(label)) + 18                 # drawText shows it translated
        if x > left and x + w - 18 > left + width:
            x, y = left, y + 20
        if draw:
            p.setBrush(qcolor(col))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(x, y + 8, 10, 10), 2, 2)
            p.setPen(qcolor(T.c["muted"]))
            p.drawText(QRectF(x + 14, y + 3, w, 20), Qt.AlignmentFlag.AlignVCenter, label)
        x += w
    return y + 26


class StagePipeline(_Chart):
    """The stages of the flow as cards: the main line (plan approval → start → closing approval) with arrows, the
    stops on the way (blocks, suspensions, requests, decisions) below. Each card: how many wait there now, for how
    long on average and at most, and its share of all waiting tasks; the bottleneck in red. Hover: what the stage
    measures and the finished waits."""
    CARD = 112
    LANE = 22

    def __init__(self):
        super().__init__()
        self.stages: list[dict] = []
        self.rects: list[tuple[QRectF, dict]] = []
        self.setMinimumHeight(2 * (self.LANE + self.CARD) + 16)
        self.setMouseTracking(True)

    def set_data(self, stages: list[dict]):
        changed = stages != self.stages
        self.stages = stages
        if changed:
            self._grow()
        self.update()

    def event(self, e):
        if isinstance(e, QHelpEvent) and e.type() == QEvent.Type.ToolTip:
            from PyQt6.QtWidgets import QToolTip
            position = QPointF(e.pos())
            hit = next((s for r, s in self.rects if r.contains(position)), None)
            if hit:
                lines = [f"<b>{hit['key']}</b>", hit["hint"],
                         f"Biten bekleme: {hit['done']}" + (f" · ort. {_days_text(hit['avg'])} · medyan "
                                                             f"{_days_text(hit['median'])} · %85 sınırı "
                                                             f"{_days_text(hit['p85'])}" if hit["done"] else "")]
                QToolTip.showText(e.globalPos(), "<br>".join(lines), self)
            else:
                QToolTip.hideText()
            return True
        return super().event(e)

    def paintEvent(self, e):
        p = self._painter()
        if not self.stages:
            return self._empty(p)
        c = T.c
        self.rects = []
        lanes = [("Ana akış", [s for s in self.stages if s["lane"] == "main"], 34.0),
                 ("Engeller ve kararlar", [s for s in self.stages if s["lane"] == "side"], 12.0)]
        y = 0.0
        for title, items, gap in lanes:
            p.setFont(self._font(10, True))
            p.setPen(qcolor(c["muted"]))
            p.drawText(QRectF(0, y, self.width(), self.LANE - 6), Qt.AlignmentFlag.AlignVCenter,
                       title)
            y += self.LANE
            n = max(1, len(items))
            w = (self.width() - gap * (n - 1)) / n
            for i, st in enumerate(items):
                r = QRectF(i * (w + gap), y, w, self.CARD)
                self.rects.append((r, st))
                self._card(p, r, st)
                if gap > 20 and i < n - 1:                     # the arrow to the next stage of the main line
                    ax, ay = r.right() + gap / 2, r.center().y()
                    pen = QPen(qcolor(c["faint"]), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                               Qt.PenJoinStyle.RoundJoin)
                    p.setPen(pen)
                    p.drawLine(QPointF(ax - 9, ay), QPointF(ax + 7, ay))
                    p.drawLine(QPointF(ax + 2, ay - 5), QPointF(ax + 7, ay))
                    p.drawLine(QPointF(ax + 2, ay + 5), QPointF(ax + 7, ay))
            y += self.CARD + 16

    def _card(self, p, r: QRectF, st: dict):
        c = T.c
        bad = st["bottleneck"]
        ink = c["danger"] if bad else c["text"]
        p.setPen(QPen(qcolor(c["danger"] if bad else c["border"]), 1.5 if bad else 1))
        p.setBrush(qcolor(c["danger_soft"] if bad else c["surface2"]))
        p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)
        x, w = r.left() + 14, r.width() - 28
        fm = QFontMetrics(self._font(12, True))
        p.setFont(self._font(12, True))
        p.setPen(qcolor(c["muted"] if not bad else c["danger"]))
        tag_w = 0
        if bad:                                               # 'Darboğaz' tag at the top right
            p.setFont(self._font(10, True))
            tag = "DARBOĞAZ"
            tw = QFontMetrics(self._font(10, True)).horizontalAdvance(tag) + 14
            tr = QRectF(r.right() - 12 - tw, r.top() + 10, tw, 18)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(c["danger"]))
            p.drawRoundedRect(tr, 9, 9)
            p.setPen(qcolor("#FFFFFF"))
            p.drawText(tr, Qt.AlignmentFlag.AlignCenter, tag)
            tag_w = tw + 6
            p.setFont(self._font(12, True))
            p.setPen(qcolor(c["danger"]))
        p.drawText(QRectF(x, r.top() + 10, w - tag_w, 18), Qt.AlignmentFlag.AlignVCenter,
                   fm.elidedText(st["key"], Qt.TextElideMode.ElideRight, int(w - tag_w)))
        big = self._font(30, True)
        p.setFont(big)
        p.setPen(qcolor(ink))
        num = fmt.num(st["now"])
        nw = QFontMetrics(big).horizontalAdvance(num)
        p.drawText(QRectF(x, r.top() + 30, nw + 4, 38), Qt.AlignmentFlag.AlignVCenter, num)
        p.setFont(self._font(12))
        p.setPen(qcolor(c["muted"]))
        p.drawText(QRectF(x + nw + 8, r.top() + 42, w - nw - 8, 22), Qt.AlignmentFlag.AlignVCenter,
                   "iş bekliyor" if st["now"] else "bekleyen yok")
        p.setFont(self._font(11))
        sub = (f"ort. {_days_text(st['now_avg'])} · en uzun {_days_text(st['now_max'])}" if st["now"]
               else f"biten: {st['done']} · ort. {_days_text(st['avg'])}" if st["done"] else "kayıt yok")
        p.drawText(QRectF(x, r.top() + 70, w, 16), Qt.AlignmentFlag.AlignVCenter,
                   QFontMetrics(self._font(11)).elidedText(sub, Qt.TextElideMode.ElideRight, int(w)))
        track = QRectF(x, r.bottom() - 16, w, 5)              # share of all tasks waiting now
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(qcolor(c["grid"]))
        p.drawRoundedRect(track, 2.5, 2.5)
        if st["share"]:
            p.setBrush(qcolor(c["danger"] if bad else c["primary"]))
            p.drawRoundedRect(QRectF(x, track.top(), max(5.0, w * st["share"] / 100 * self.progress), 5), 2.5, 2.5)


class CumulativeFlow(_Chart):
    """Cumulative flow: at each week end, the tasks in each state stacked (done at the bottom, then waiting for
    approval, going on, not started on top). The top edge is everything that arrived, the top of the done band
    everything that finished; the bands between are the work in progress. Hover: the week's figures."""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(240)
        self.setMouseTracking(True)
        self.labels: list[date] = []
        self.bands: list[tuple[str, list[float], str]] = []
        self.hover: int | None = None

    def set_data(self, labels: list[date], bands: list[tuple[str, list[float], str]]):
        self.labels, self.bands, self.hover = labels, bands, None
        self.update()

    def _items(self) -> list[tuple[str, str]]:
        return [(f"{name} ({fmt.num(vals[-1])})", col) for name, vals, col in reversed(self.bands)]

    def _plot(self) -> QRectF:
        top = _legend(None, self, self._items(), 0, self.width(), draw=False) + 8
        return QRectF(36, top, self.width() - 36 - 10, self.height() - top - 24)

    def _x(self, i: int, r: QRectF) -> float:
        n = len(self.labels)
        return r.left() + (r.width() * i / (n - 1) if n > 1 else r.width() / 2)

    def mouseMoveEvent(self, e):
        r, n = self._plot(), len(self.labels)
        if n > 1 and r.adjusted(-10, -10, 10, 10).contains(e.position()):
            self.hover = min(n - 1, max(0, round((e.position().x() - r.left()) / r.width() * (n - 1))))
        else:
            self.hover = None
        self.update()

    def leaveEvent(self, e):
        self.hover = None
        self.update()

    def paintEvent(self, e):
        from .widgets import nice_max
        p = self._painter()
        n = len(self.labels)
        if n < 2 or not any(any(b[1]) for b in self.bands):
            return self._empty(p, "Bu aralıkta hareket yok")
        r, c = self._plot(), T.c
        tops = [sum(b[1][i] for b in self.bands) for i in range(n)]
        top = nice_max(max(tops))
        p.setFont(self._font(11))
        for k in range(5):
            y = r.bottom() - r.height() * k / 4
            p.setPen(QPen(qcolor(c["grid"]), 1))
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            p.setPen(qcolor(c["faint"]))
            p.drawText(QRectF(0, y - 9, r.left() - 8, 18), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{top * k / 4:g}")
        step = max(1, n // 6)
        for i in range(0, n, step):
            p.setPen(qcolor(c["faint"]))
            p.drawText(QRectF(self._x(i, r) - 24, r.bottom() + 5, 48, 16), Qt.AlignmentFlag.AlignCenter,
                       self.labels[i].strftime("%d.%m"))
        base = [0.0] * n
        yv = lambda v: r.bottom() - r.height() * v / top * self.progress
        for _name, vals, col in self.bands:                   # bottom band first
            upper = [b + v for b, v in zip(base, vals)]
            path = QPainterPath(QPointF(self._x(0, r), yv(upper[0])))
            for i in range(1, n):
                path.lineTo(QPointF(self._x(i, r), yv(upper[i])))
            for i in range(n - 1, -1, -1):
                path.lineTo(QPointF(self._x(i, r), yv(base[i])))
            path.closeSubpath()
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(col, 215))
            p.drawPath(path)
            p.setPen(QPen(qcolor(c["surface"]), 1.5))           # a thin surface line between the bands
            for i in range(1, n):
                p.drawLine(QPointF(self._x(i - 1, r), yv(upper[i - 1])), QPointF(self._x(i, r), yv(upper[i])))
            base = upper
        _legend(p, self, self._items(), 0, self.width())     # top band first, as stacked
        if self.hover is not None:
            i = self.hover
            hx = self._x(i, r)
            p.setPen(QPen(qcolor(c["border2"]), 1, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(hx, r.top()), QPointF(hx, r.bottom()))
            wip = tops[i] - self.bands[0][1][i]
            lines = [self.labels[i].strftime("%d.%m.%Y")] + [f"{nm}: {fmt.num(vs[i])}" for nm, vs, _ in
                                                             reversed(self.bands)] + [f"Süreçte: {fmt.num(wip)}"]
            _tip_box(p, self, hx, r.top() + 4, lines)


class WeekBars(_Chart):
    """Arrived and finished tasks per week, two thin bars side by side; hover shows the week and the difference."""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(240)
        self.setMouseTracking(True)
        self.labels: list[date] = []
        self.series: list[tuple[str, list[float], str]] = []
        self.hover: int | None = None

    def set_data(self, labels: list[date], series: list[tuple[str, list[float], str]]):
        changed = series != self.series
        self.labels, self.series, self.hover = labels, series, None
        if changed:
            self._grow()
        self.update()

    def _items(self) -> list[tuple[str, str]]:
        return [(f"{name} ({fmt.num(sum(vals))})", col) for name, vals, col in self.series]

    def _plot(self) -> QRectF:
        top = _legend(None, self, self._items(), 0, self.width(), draw=False) + 8
        return QRectF(36, top, self.width() - 36 - 10, self.height() - top - 24)

    def mouseMoveEvent(self, e):
        r, n = self._plot(), len(self.labels)
        i = int((e.position().x() - r.left()) // (r.width() / n)) if n else -1
        self.hover = i if 0 <= i < n and r.adjusted(0, -10, 0, 10).contains(e.position()) else None
        self.update()

    def leaveEvent(self, e):
        self.hover = None
        self.update()

    def paintEvent(self, e):
        from .widgets import nice_max
        p = self._painter()
        n = len(self.labels)
        if not n or not any(any(s[1]) for s in self.series):
            return self._empty(p, "Bu aralıkta hareket yok")
        r, c = self._plot(), T.c
        top = nice_max(max(max(s[1]) for s in self.series))
        p.setFont(self._font(11))
        for k in range(5):
            y = r.bottom() - r.height() * k / 4
            p.setPen(QPen(qcolor(c["grid"]), 1))
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            p.setPen(qcolor(c["faint"]))
            p.drawText(QRectF(0, y - 9, r.left() - 8, 18), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{top * k / 4:g}")
        slot = r.width() / n
        bw = max(3.0, min(16.0, slot * 0.3))
        if self.hover is not None:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(c["grid"], 120))
            p.drawRoundedRect(QRectF(r.left() + self.hover * slot + 2, r.top(), slot - 4, r.height()), 6, 6)
        for i in range(n):
            cx = r.left() + slot * (i + 0.5)
            k0 = -len(self.series) / 2
            for j, (_nm, vals, col) in enumerate(self.series):
                h = r.height() * vals[i] / top * self.progress
                bx = cx + (k0 + j) * (bw + 2) + 1
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(col))
                if h > 0:
                    path = QPainterPath()
                    path.addRoundedRect(QRectF(bx, r.bottom() - h, bw, h + 4), 3, 3)
                    p.save()
                    p.setClipRect(QRectF(bx - 1, r.top() - 2, bw + 2, r.height() + 2))
                    p.drawPath(path)
                    p.restore()
            if i % max(1, n // 6) == 0:
                p.setPen(qcolor(c["faint"]))
                p.drawText(QRectF(cx - 24, r.bottom() + 5, 48, 16), Qt.AlignmentFlag.AlignCenter,
                           self.labels[i].strftime("%d.%m"))
        _legend(p, self, self._items(), 0, self.width())
        if self.hover is not None:
            i = self.hover
            vals = [s[1][i] for s in self.series]
            lines = [f"{self.labels[i] - timedelta(days=6):%d.%m} – {self.labels[i]:%d.%m.%Y}"] + \
                [f"{nm}: {fmt.num(vs[i])}" for nm, vs, _ in self.series]
            if len(vals) == 2:
                lines.append(f"Fark: {vals[0] - vals[1]:+g}")
            _tip_box(p, self, r.left() + slot * (i + 1) - 6, r.top() + 4, lines)
