# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Calendar: a Gantt time line of the tasks. Each task is a row: the light bar is the planned span, the solid bar the
actual span (until today while it runs), red is the delay after the planned end; the vertical line is today.
Week / month / quarter view, back / forward, department and owner filters; double-click opens the task."""
from datetime import date, timedelta

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QFontMetrics, QPainter, QPen
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QScrollArea, QSizePolicy, QWidget

from ... import fmt
from ...services import departments, tasks
from ..base import Page
from ..theme import T, qcolor
from ..widgets import Card, Segmented, button, flow_host, label

TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
             "Aralık"]
SPANS = {"week": 14, "month": 35, "quarter": 91}
STEP = {"week": 7, "month": 28, "quarter": 91}


class Gantt(QWidget):
    """Drawn time line. set_data(rows, start, days)."""
    opened = pyqtSignal(int)
    LABEL_W, HEAD_H, ROW_H = 280, 46, 34

    def __init__(self):
        super().__init__()
        self.rows: list[dict] = []
        self.start, self.days = date.today(), 35
        self.hover: int | None = None
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        T.changed.connect(self.update)

    def set_data(self, rows: list[dict], start: date, days: int):
        self.rows, self.start, self.days = rows, start, days
        self.setFixedHeight(self.HEAD_H + max(1, len(rows)) * self.ROW_H + 8)
        self.update()

    def _x(self, d: date) -> float:
        w = self.width() - self.LABEL_W - 8
        return self.LABEL_W + w * (d - self.start).days / self.days

    def _row_at(self, y: float) -> int | None:
        i = int((y - self.HEAD_H) // self.ROW_H)
        return i if 0 <= i < len(self.rows) and y >= self.HEAD_H else None

    def mouseMoveEvent(self, e):
        h = self._row_at(e.position().y())
        if h != self.hover:
            self.hover = h
            r = self.rows[h] if h is not None else None
            self.setToolTip("" if r is None else
                            f"#{r['id']} {r['title']}\n{r['owner'] or 'sorumlu yok'} · {r['status_label']}\n"
                            f"Plan: {fmt.day(r['plan_start']) or '—'} → {fmt.day(r['plan_end'])}\n"
                            + (f"İlk termin: {fmt.day(r['first_due'])}\n"
                               if r.get("first_due") and r["first_due"] != r["plan_end"] else "") +
                            f"Gerçek: {fmt.day(r['actual_start']) or '—'} → {fmt.day(r['actual_end']) or '…'}")
            self.update()

    def leaveEvent(self, e):
        self.hover = None
        self.update()

    def mouseDoubleClickEvent(self, e):
        h = self._row_at(e.position().y())
        if h is not None:
            self.opened.emit(self.rows[h]["id"])

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = T.c
        f = p.font()
        f.setPixelSize(12)
        p.setFont(f)
        fm = QFontMetrics(f)
        right = self.width() - 8
        today = tasks.today()
        # header: months on top, days below (weekends shaded across the whole height)
        per_day = (right - self.LABEL_W) / self.days
        for i in range(self.days):
            d = self.start + timedelta(days=i)
            x = self.LABEL_W + per_day * i
            if d.weekday() >= 5:
                p.fillRect(QRectF(x, self.HEAD_H, per_day, self.height() - self.HEAD_H), qcolor(c["grid"], 110))
            show = per_day >= 22 or (per_day >= 9 and d.weekday() == 0) or d.day == 1
            if show:
                p.setPen(qcolor(c["faint"]))
                p.drawText(QRectF(x, 24, max(per_day, 26), 18), Qt.AlignmentFlag.AlignLeft, f"{d.day}")
                p.setPen(QPen(qcolor(c["grid"]), 1))
                p.drawLine(QPointF(x, self.HEAD_H), QPointF(x, self.height()))
            first_of_next = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
            if d.day == 1 or (i == 0 and (first_of_next - d).days >= 7):   # no two month names on top of each other
                p.setPen(qcolor(c["text"]))
                bold = p.font()
                bold.setBold(True)
                p.setFont(bold)
                p.drawText(QRectF(x + 2, 2, 160, 18), Qt.AlignmentFlag.AlignLeft, f"{TR_MONTHS[d.month - 1]} {d.year}")
                p.setFont(f)
        p.setPen(QPen(qcolor(c["border"]), 1))
        p.drawLine(QPointF(0, self.HEAD_H - 0.5), QPointF(right, self.HEAD_H - 0.5))
        if not self.rows:
            p.setPen(qcolor(c["faint"]))
            p.drawText(QRectF(self.LABEL_W, self.HEAD_H, right - self.LABEL_W, self.ROW_H),
                       Qt.AlignmentFlag.AlignCenter, "Bu aralıkta iş yok")
        end = self.start + timedelta(days=self.days)
        clip = lambda d: min(max(d, self.start), end)
        for i, r in enumerate(self.rows):
            y = self.HEAD_H + i * self.ROW_H
            if i == self.hover:
                p.fillRect(QRectF(0, y, right, self.ROW_H), qcolor(c["surface2"]))
            tone = "danger" if r["overdue"] else {"DONE": "success", "CANCELLED": "muted", "WAITING_APPROVAL": "warning",
                                                  "IN_PROGRESS": "primary"}.get(r["status"], "primary")
            fg, soft = T.tone(tone)
            p.setPen(qcolor(c["text"] if r["status"] != tasks.CANCELLED else c["faint"]))
            p.drawText(QRectF(10, y, self.LABEL_W - 16, self.ROW_H / 2 + 4), Qt.AlignmentFlag.AlignBottom,
                       fm.elidedText(f"#{r['id']} {r['title']}", Qt.TextElideMode.ElideRight, self.LABEL_W - 20))
            p.setPen(qcolor(c["faint"]))
            sm = p.font()
            sm.setPixelSize(11)
            p.setFont(sm)
            p.drawText(QRectF(10, y + self.ROW_H / 2 + 2, self.LABEL_W - 16, self.ROW_H / 2 - 2),
                       Qt.AlignmentFlag.AlignTop, QFontMetrics(sm).elidedText(
                           f"{r['owner'] or 'sorumlu yok'} · {r['status_label']}", Qt.TextElideMode.ElideRight,
                           self.LABEL_W - 20))
            p.setFont(f)
            ps, pe = r["plan_start"] or r["plan_end"], r["plan_end"]
            if ps and pe and pe >= self.start and ps < end:            # planned span (light)
                x1, x2 = self._x(clip(ps)), self._x(clip(pe + timedelta(days=1)))
                p.setPen(QPen(qcolor(fg), 1))
                p.setBrush(qcolor(soft))
                p.drawRoundedRect(QRectF(x1, y + 7, max(4.0, x2 - x1), self.ROW_H - 14), 5, 5)
            first = r.get("first_due")
            if first and pe and first != pe and self.start <= first < end:   # the first deadline (baseline), grey
                x = self._x(first + timedelta(days=1))
                p.setPen(QPen(qcolor(c["muted"]), 2))
                p.drawLine(QPointF(x, y + 4), QPointF(x, y + self.ROW_H - 4))
            a_s = r["actual_start"]
            a_e = r["actual_end"] or (today if a_s and r["status"] in tasks.OPEN else None)
            if a_s and a_e and a_e >= self.start and a_s < end:         # actual span (solid)
                x1, x2 = self._x(clip(a_s)), self._x(clip(a_e + timedelta(days=1)))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(fg))
                p.drawRoundedRect(QRectF(x1, y + 12, max(4.0, x2 - x1), self.ROW_H - 24), 4, 4)
            if r["overdue"] and pe:                                    # delay: after the planned end up to today
                d1, d2 = pe + timedelta(days=1), today + timedelta(days=1)
                if d2 > self.start and d1 < end:
                    x1, x2 = self._x(clip(d1)), self._x(clip(d2))
                    p.setPen(QPen(qcolor(T.c["danger"]), 2, Qt.PenStyle.DashLine))
                    p.drawLine(QPointF(x1, y + self.ROW_H / 2), QPointF(x2, y + self.ROW_H / 2))
        if self.start <= today < end:                                  # today
            x = self._x(today) + per_day / 2
            p.setPen(QPen(qcolor(c["danger"]), 2))
            p.drawLine(QPointF(x, self.HEAD_H - 6), QPointF(x, self.height()))
            p.setBrush(qcolor(c["danger"]))
            p.drawEllipse(QPointF(x, self.HEAD_H - 6), 3.5, 3.5)


class CalendarPage(Page):
    title = "Takvim"
    subtitle = "İşlerin zaman çizelgesi: planlanan ve gerçekleşen süreler, gecikmeler"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.mode = "month"
        self.anchor = date.today()
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.seg = Segmented([("week", "2 hafta"), ("month", "Ay"), ("quarter", "3 ay")], "month")
        self.seg.changed.connect(self._set_mode)
        bar.addWidget(self.seg)
        prev = button("", "chevron-left", tip="Geri")
        prev.clicked.connect(lambda: self._move(-1))
        nxt = button("", "chevron-right", tip="İleri")
        nxt.clicked.connect(lambda: self._move(1))
        today = button("Bugün", "calendar")
        today.clicked.connect(self._today)
        for b in (prev, today, nxt):
            bar.addWidget(b)
        self.range_lbl = label("", h2=True)
        bar.addWidget(self.range_lbl)
        bar.addStretch(1)
        filters = flow_host(8)                       # a narrow window: the filters go on in the next line
        self.f_view = QComboBox()
        for k, v in (("open", "Açık işler"), ("all", "Tüm işler"), ("mine", "Bana atanan")):
            self.f_view.addItem(v, k)
        self.f_dept, self.f_owner = QComboBox(), QComboBox()
        for box in (self.f_view, self.f_dept, self.f_owner):
            box.setMinimumHeight(38)
            box.setFixedWidth(190)
            box.currentIndexChanged.connect(self.refresh)
            filters.layout().addWidget(box)
        self.body.addLayout(bar)
        self.body.addWidget(filters)
        card = Card()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.gantt = Gantt()
        self.gantt.opened.connect(self._open)
        scroll.setWidget(self.gantt)
        card.body.addWidget(scroll, 1)
        legend = label("", muted=True)
        legend.setTextFormat(Qt.TextFormat.RichText)
        self.legend = legend
        card.body.addWidget(legend)
        self.body.addWidget(card, 1)
        self._filters_loaded = False

    def _load_filters(self):
        with self.ctx.scope() as s:
            depts = departments.names(s)
            users = tasks.assignable_users(s, self.ctx.user)
        for box, first, items in ((self.f_dept, "Tüm birimler", depts),
                                  (self.f_owner, "Tüm sorumlular", [(u["id"], u["name"]) for u in users])):
            box.blockSignals(True)
            box.clear()
            box.addItem(first, None)
            for k, v in items:
                box.addItem(v, k)
            box.blockSignals(False)
        self._filters_loaded = True

    def _set_mode(self, mode: str):
        self.mode = mode
        self.refresh()

    def _move(self, step: int):
        self.anchor += timedelta(days=STEP[self.mode] * step)
        self.refresh()

    def _today(self):
        self.anchor = date.today()
        self.refresh()

    def _range(self) -> tuple[date, int]:
        days = SPANS[self.mode]
        if self.mode == "week":
            start = self.anchor - timedelta(days=self.anchor.weekday())
        elif self.mode == "month":
            start = self.anchor.replace(day=1)
            start -= timedelta(days=start.weekday())
        else:
            start = self.anchor.replace(day=1) - timedelta(days=self.anchor.replace(day=1).weekday())
        return start, days

    def refresh(self, *_):
        super().refresh()
        if not self._filters_loaded:
            self._load_filters()
        start, days = self._range()
        end = start + timedelta(days=days - 1)
        filters = {"view": self.f_view.currentData() or "open"}
        if self.f_dept.currentData():
            filters["department_id"] = self.f_dept.currentData()
        if self.f_owner.currentData():
            filters["owner_id"] = self.f_owner.currentData()
        with self.ctx.scope() as s:
            rows = tasks.timeline(s, self.ctx.user, start, end, **filters)
        self.range_lbl.setText(f"{fmt.day(start)} – {fmt.day(end)}")
        self.gantt.set_data(rows, start, days)
        c = T.c
        late = sum(r["overdue"] for r in rows)
        self.legend.setText(f"{len(rows)} iş · <span style='color:{c['danger']}'>{late} geciken</span> &nbsp;·&nbsp; "
                            f"açık çubuk: plan · koyu çubuk: gerçekleşen · gri çizgi: ilk termin · "
                            f"kesikli kırmızı: gecikme · "
                            f"kırmızı dikey çizgi: bugün · çift tıklayınca iş açılır")

    def _open(self, task_id: int):
        self.ctx.navigate.emit("tasks", {"task_id": task_id})
