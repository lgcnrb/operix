# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Calendar: a Gantt time line of the tasks. Each task is a row: the bar is the planned span with the progress inside,
the thin line under it the actual span (until today while it runs), red dashes the delay after the deadline, ◆ the
follow-up date (the next target), the grey tick the first deadline; the vertical line is today. Colour by state
(hatched: on hold / suspended). The dates stay on top while the list scrolls; rows can be grouped by unit, owner or
line. 2 weeks / month / 3 months, back / forward, filters; double-click (or Enter) opens the task."""
from datetime import date, timedelta
from html import escape

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QFontMetrics, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QScrollArea, QSizePolicy, QToolTip, QWidget

from ... import fmt
from ...i18n import t
from ...services import departments, tasks
from ..base import Page
from ..theme import T, qcolor
from ..widgets import Card, Segmented, button, flow_host, label

TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
             "Aralık"]
SPANS = {"week": 14, "month": 35, "quarter": 91}
STEP = {"week": 7, "month": 28, "quarter": 91}
PRIORITY_DOT = {"CRITICAL": "danger", "HIGH": "warning"}


def _esc(text) -> str:
    return escape(str(text or ""))


def _on(hex_: str) -> str:
    """Black or white text, whichever reads better on this colour."""
    r, g, b = (int(hex_.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "#000000" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55 else "#FFFFFF"


class Gantt(QWidget):
    """Drawn time line. set_data(rows, start, days, grouped); attach(scroll) keeps the date row on top."""
    opened = pyqtSignal(int)
    LABEL_W, HEAD_H, ROW_H, GROUP_H = 300, 52, 40, 30

    def __init__(self):
        super().__init__()
        self.rows: list[dict] = []
        self.items: list[dict] = []           # what is drawn, top to bottom: group headers and tasks with their y
        self.start, self.days = date.today(), 35
        self.hover: int | None = None
        self.current: int | None = None       # keyboard: the chosen task row
        self.scroll: QScrollArea | None = None
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        T.changed.connect(self.update)

    def attach(self, scroll: QScrollArea):
        self.scroll = scroll
        scroll.verticalScrollBar().valueChanged.connect(self.update)      # the date row is drawn where the view is

    def set_data(self, rows: list[dict], start: date, days: int, grouped: bool = False):
        self.rows, self.start, self.days = rows, start, days
        self.items, y, group = [], self.HEAD_H, None
        for r in rows:
            if grouped and r.get("group") != group:
                group = r.get("group")
                members = [x for x in rows if x.get("group") == group]
                self.items.append({"kind": "group", "y": y, "h": self.GROUP_H, "label": group, "n": len(members),
                                   "late": sum(x["overdue"] for x in members)})
                y += self.GROUP_H
            self.items.append({"kind": "task", "y": y, "h": self.ROW_H, "row": r})
            y += self.ROW_H
        self.hover = self.current = None
        self.setFixedHeight(max(y, self.HEAD_H + self.ROW_H) + 8)
        self.update()

    # ------------------------------------------------------------ geometry
    def _top(self) -> int:
        return self.scroll.verticalScrollBar().value() if self.scroll else 0

    def _per_day(self) -> float:
        return (self.width() - 8 - self.LABEL_W) / self.days

    def _x(self, d: date) -> float:
        return self.LABEL_W + self._per_day() * (d - self.start).days

    def _item_at(self, y: float) -> int | None:
        if y < self._top() + self.HEAD_H:
            return None                                       # under the date row
        for i, it in enumerate(self.items):
            if it["y"] <= y < it["y"] + it["h"]:
                return i
        return None

    # ------------------------------------------------------------ mouse / keyboard
    def mouseMoveEvent(self, e):
        i = self._item_at(e.position().y())
        if i is not None and self.items[i]["kind"] != "task":
            i = None
        if i != self.hover:
            self.hover = i
            self.update()
        if i is None:
            QToolTip.hideText()
        else:
            QToolTip.showText(e.globalPosition().toPoint(), self._tip(self.items[i]["row"]), self)

    def leaveEvent(self, e):
        self.hover = None
        self.update()

    def mousePressEvent(self, e):
        i = self._item_at(e.position().y())
        if i is not None and self.items[i]["kind"] == "task":
            self.current = i
            self.update()

    def mouseDoubleClickEvent(self, e):
        i = self._item_at(e.position().y())
        if i is not None and self.items[i]["kind"] == "task":
            self.opened.emit(self.items[i]["row"]["id"])

    def keyPressEvent(self, e):
        tasks_ = [i for i, it in enumerate(self.items) if it["kind"] == "task"]
        if not tasks_:
            return super().keyPressEvent(e)
        if e.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
            pos = tasks_.index(self.current) if self.current in tasks_ else -1
            pos = min(len(tasks_) - 1, pos + 1) if e.key() == Qt.Key.Key_Down else max(0, pos - 1)
            self.current = tasks_[pos]
            it = self.items[self.current]
            if self.scroll:
                self.scroll.ensureVisible(0, int(it["y"] + it["h"]), 0, 4)
                top = self._top()
                if it["y"] < top + self.HEAD_H:                 # not behind the date row
                    self.scroll.verticalScrollBar().setValue(int(it["y"] - self.HEAD_H))
            self.update()
        elif e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.current is not None:
            self.opened.emit(self.items[self.current]["row"]["id"])
        else:
            super().keyPressEvent(e)

    def _tip(self, r: dict) -> str:
        rows = [(t("Durum"), _esc(t(r["status_label"]))), (t("Sorumlu"), _esc(r["owner"] or t("sorumlu yok"))),
                (t("Öncelik"), _esc(t(r["priority_label"]))),
                (t("Plan"), f"{fmt.day(r['plan_start']) or '—'} → {fmt.day(r['plan_end']) or '—'}")]
        if r.get("first_due") and r["first_due"] != r["plan_end"]:
            rows.append((t("İlk termin"), fmt.day(r["first_due"])))
        if r["actual_start"]:
            rows.append((t("Gerçek"), f"{fmt.day(r['actual_start'])} → {fmt.day(r['actual_end']) or '…'}"))
        if r["status"] in tasks.OPEN:
            rows.append((t("İlerleme"), f"%{r['progress'] or 0}"))
        if r.get("next_action"):
            rows.append((t("Sonraki aksiyon"), _esc(r["next_action"])))
        if r.get("follow_up") and r["status"] in tasks.OPEN:
            late = f" <span style='color:{T.c['danger']}'>({t('geçti')})</span>" if r.get("follow_up_late") else ""
            rows.append((t("Takip tarihi"), fmt.day(r["follow_up"]) + late))
        if r["overdue"]:
            text = t("{} iş günü gecikti").replace("{}", str(r["late_days"])) if r["late_days"] else t("Gecikti")
            if r.get("delay_missing"):
                text += " · " + t("gecikme nedeni eksik")
            rows.append(("", f"<b style='color:{T.c['danger']}'>{_esc(text)}</b>"))
        elif r["status"] in tasks.ACTIVE and r.get("days_left") is not None:
            rows.append(("", _esc(t("Termine {} iş günü kaldı.").replace("{}", str(r["days_left"])))))
        body = "".join(f"<tr><td style='color:{T.c['muted']};padding-right:10px'>{k}</td><td>{v}</td></tr>" for k, v in rows)
        return f"<b>#{r['id']} {_esc(r['title'])}</b><table style='margin-top:4px'>{body}</table>"

    # ------------------------------------------------------------ drawing
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = T.c
        f = p.font()
        f.setPixelSize(12)
        p.setFont(f)
        right = self.width() - 8
        per_day = self._per_day()
        today = tasks.today()
        end = self.start + timedelta(days=self.days)
        # the days behind the rows: weekends shaded, a line at every Monday
        for i in range(self.days):
            d = self.start + timedelta(days=i)
            x = self.LABEL_W + per_day * i
            if d.weekday() >= 5:
                p.fillRect(QRectF(x, self.HEAD_H, per_day, self.height() - self.HEAD_H), qcolor(c["grid"], 110))
            if d.weekday() == 0 or per_day >= 22:
                p.setPen(QPen(qcolor(c["border"] if d.weekday() == 0 else c["grid"]), 1))
                p.drawLine(QPointF(x, self.HEAD_H), QPointF(x, self.height()))
        if not self.rows:
            p.setPen(qcolor(c["faint"]))
            p.drawText(QRectF(self.LABEL_W, self.HEAD_H, right - self.LABEL_W, self.ROW_H),
                       Qt.AlignmentFlag.AlignCenter, t("Bu aralıkta iş yok"))
        for i, it in enumerate(self.items):
            if it["kind"] == "group":
                self._group(p, it, right)
            else:
                self._task(p, it, i, right, today, end)
        if self.start <= today < end:                                  # today
            x = self._x(today) + per_day / 2
            p.setPen(QPen(qcolor(c["danger"]), 2))
            p.drawLine(QPointF(x, self.HEAD_H), QPointF(x, self.height()))
        self._header(p, right, per_day, today, end)

    def _header(self, p: QPainter, right: float, per_day: float, today: date, end: date):
        """The month names and days, drawn at the top of what is visible (stays while the rows scroll)."""
        c = T.c
        top = self._top()
        p.fillRect(QRectF(0, top, self.width(), self.HEAD_H), qcolor(c["surface"]))
        f = p.font()
        bold = QFontMetrics(f)
        p.setPen(qcolor(c["muted"]))
        p.drawText(QRectF(10, top + 6, self.LABEL_W - 20, 18), Qt.AlignmentFlag.AlignLeft,
                   t("{} iş").replace("{}", str(len(self.rows))))
        for i in range(self.days):
            d = self.start + timedelta(days=i)
            x = self.LABEL_W + per_day * i
            first_of_next = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
            if d.day == 1 or (i == 0 and (first_of_next - d).days >= 7):   # no two month names on top of each other
                g = p.font()
                g.setBold(True)
                p.setFont(g)
                p.setPen(qcolor(c["text"]))
                p.drawText(QRectF(x + 3, top + 4, 160, 18), Qt.AlignmentFlag.AlignLeft,
                           f"{t(TR_MONTHS[d.month - 1])} {d.year}")
                p.setFont(f)
                p.setPen(QPen(qcolor(c["border2"]), 1))
                p.drawLine(QPointF(x, top + 4), QPointF(x, top + self.HEAD_H))
            show = per_day >= 20 or (per_day >= 8 and d.weekday() == 0) or d == today
            if not show:
                continue
            text = str(d.day)
            cell = QRectF(x, top + 26, max(per_day, bold.horizontalAdvance(text) + 10), 20)
            if d == today:                                             # today: a pill in the accent colour
                pill = QRectF(x + per_day / 2 - 13, top + 26, 26, 20)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(qcolor(c["danger"]))
                p.drawRoundedRect(pill, 10, 10)
                p.setPen(qcolor("#FFFFFF"))
                p.drawText(pill, Qt.AlignmentFlag.AlignCenter, text)
                continue
            p.setPen(qcolor(c["faint"] if d.weekday() >= 5 else c["muted"]))
            align = Qt.AlignmentFlag.AlignHCenter if per_day >= 20 else Qt.AlignmentFlag.AlignLeft
            p.drawText(cell if per_day < 20 else QRectF(x, top + 26, per_day, 20), align | Qt.AlignmentFlag.AlignVCenter,
                       text)
        p.setPen(QPen(qcolor(c["border"]), 1))
        p.drawLine(QPointF(0, top + self.HEAD_H - 0.5), QPointF(right, top + self.HEAD_H - 0.5))

    def _group(self, p: QPainter, it: dict, right: float):
        c = T.c
        y, h = it["y"], it["h"]
        p.fillRect(QRectF(0, y, right, h), qcolor(c["surface2"]))
        p.setPen(QPen(qcolor(c["border"]), 1))
        p.drawLine(QPointF(0, y + h - 0.5), QPointF(right, y + h - 0.5))
        f = p.font()
        g = p.font()
        g.setBold(True)
        p.setFont(g)
        p.setPen(qcolor(c["text"]))
        name = QFontMetrics(g).elidedText(it["label"], Qt.TextElideMode.ElideRight, self.LABEL_W - 120)
        p.drawText(QRectF(10, y, self.LABEL_W, h), Qt.AlignmentFlag.AlignVCenter, name)
        x = 10 + QFontMetrics(g).horizontalAdvance(name) + 10
        p.setFont(f)
        p.setPen(qcolor(c["muted"]))
        count = t("{} iş").replace("{}", str(it["n"]))
        p.drawText(QRectF(x, y, 200, h), Qt.AlignmentFlag.AlignVCenter, count)
        if it["late"]:
            x += QFontMetrics(f).horizontalAdvance(count) + 8
            p.setPen(qcolor(c["danger"]))
            p.drawText(QRectF(x, y, 200, h), Qt.AlignmentFlag.AlignVCenter,
                       t("{} geciken").replace("{}", str(it["late"])))

    def _task(self, p: QPainter, it: dict, i: int, right: float, today: date, end: date):
        c = T.c
        r, y, h = it["row"], it["y"], it["h"]
        if i == self.hover or i == self.current:
            p.fillRect(QRectF(0, y, right, h), qcolor(c["surface2"] if i == self.hover else c["primary_soft"]))
        bar = r.get("bar") or tasks.bar_style(r)
        fg, soft = T.tone(bar["tone"])
        f = p.font()
        fm = QFontMetrics(f)
        # the label: priority dot, number and title; owner · state · how late
        tx = 12
        if r["priority"] in PRIORITY_DOT:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(T.tone(PRIORITY_DOT[r["priority"]])[0]))
            p.drawEllipse(QPointF(14, y + h / 2 - 7), 3.5, 3.5)
            tx = 22
        p.setPen(qcolor(c["text"] if r["status"] != tasks.CANCELLED else c["faint"]))
        p.drawText(QRectF(tx, y + 3, self.LABEL_W - tx - 10, h / 2), Qt.AlignmentFlag.AlignBottom,
                   fm.elidedText(f"#{r['id']} {r['title']}", Qt.TextElideMode.ElideRight, self.LABEL_W - tx - 12))
        sm = p.font()
        sm.setPixelSize(11)
        p.setFont(sm)
        sfm = QFontMetrics(sm)
        sub = f"{r['owner'] or t('sorumlu yok')} · {t(r['status_label'])}"
        late = ""
        if r["overdue"]:
            late = t("{} iş günü gecikti").replace("{}", str(r["late_days"])) if r["late_days"] else t("Gecikti")
        room = self.LABEL_W - tx - 12 - (sfm.horizontalAdvance(" · " + late) if late else 0)
        sub = sfm.elidedText(sub, Qt.TextElideMode.ElideRight, max(40, room))
        p.setPen(qcolor(c["faint"]))
        p.drawText(QRectF(tx, y + h / 2 + 2, self.LABEL_W, h / 2 - 2), Qt.AlignmentFlag.AlignTop, sub)
        if late:
            p.setPen(qcolor(c["danger"]))
            p.drawText(QRectF(tx + sfm.horizontalAdvance(sub), y + h / 2 + 2, self.LABEL_W, h / 2 - 2),
                       Qt.AlignmentFlag.AlignTop, " · " + late)
        p.setFont(f)
        p.setPen(QPen(qcolor(c["grid"]), 1))
        p.drawLine(QPointF(0, y + h - 0.5), QPointF(right, y + h - 0.5))
        # the time line, clipped to the days shown
        p.save()
        p.setClipRect(QRectF(self.LABEL_W, y, right - self.LABEL_W, h))
        ps, pe = r["plan_start"] or r["plan_end"], r["plan_end"]
        top, bh = y + 8, h - 19
        if ps and pe:
            x1, x2 = self._x(ps), self._x(pe + timedelta(days=1))
            box = QRectF(x1, top, max(5.0, x2 - x1), bh)
            pen = QPen(qcolor(fg), 1.2, Qt.PenStyle.DashLine if bar["dashed"] else Qt.PenStyle.SolidLine)
            p.setPen(pen)
            p.setBrush(qcolor(soft))
            p.drawRoundedRect(box, 5, 5)
            if bar["hatch"]:
                p.setBrush(QBrush(qcolor(fg, 110), Qt.BrushStyle.BDiagPattern))
                p.drawRoundedRect(box, 5, 5)
            share = 100 if r["status"] == tasks.DONE else (r["progress"] or 0)
            if share and not bar["hatch"]:                         # progress inside the plan
                path = QPainterPath()
                path.addRoundedRect(box, 5, 5)
                p.save()
                p.setClipPath(path, Qt.ClipOperation.IntersectClip)
                p.fillRect(QRectF(x1, top, box.width() * share / 100, bh), qcolor(fg, 200))
                p.restore()
            vis = box.intersected(QRectF(self.LABEL_W, y, right - self.LABEL_W, h))
            if r["status"] in tasks.OPEN and vis.width() >= 46:
                sm = p.font()
                sm.setPixelSize(10)
                sm.setBold(True)
                p.setFont(sm)
                covered = not bar["hatch"] and x1 + box.width() * share / 100 >= vis.right() - 30
                p.setPen(qcolor(_on(fg) if covered else c["text"]))     # readable on the fill or on the soft bar
                p.drawText(vis.adjusted(4, 0, -6, 0), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                           f"%{r['progress'] or 0}")
                p.setFont(f)
            first = r.get("first_due")
            if first and first != pe:                              # the first deadline (baseline): a grey tick
                x = self._x(first + timedelta(days=1))
                p.setPen(QPen(qcolor(c["muted"]), 2))
                p.drawLine(QPointF(x, y + 4), QPointF(x, y + h - 6))
            p.setPen(qcolor(fg))                                   # goes on beyond the days shown
            if ps < self.start:
                p.drawText(QRectF(self.LABEL_W + 2, top, 12, bh), Qt.AlignmentFlag.AlignCenter, "‹")
            if pe >= end:
                p.drawText(QRectF(right - 14, top, 12, bh), Qt.AlignmentFlag.AlignCenter, "›")
        a_s = r["actual_start"]
        a_e = r["actual_end"] or (today if a_s and r["status"] in tasks.OPEN else None)
        if a_s and a_e:                                            # actual span: a thin line under the bar
            x1, x2 = self._x(a_s), self._x(a_e + timedelta(days=1))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(qcolor(fg))
            p.drawRoundedRect(QRectF(x1, top + bh + 3, max(4.0, x2 - x1), 3), 1.5, 1.5)
        if r["overdue"] and pe:                                    # delay: after the deadline up to today
            x1, x2 = self._x(pe + timedelta(days=1)), self._x(today + timedelta(days=1))
            p.setPen(QPen(qcolor(c["danger"]), 2, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(x1, top + bh / 2), QPointF(x2, top + bh / 2))
            p.setBrush(qcolor(c["danger"]))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(x2, top + bh / 2), 3, 3)
        fu = r.get("follow_up")
        if fu and r["status"] in tasks.OPEN:                       # the follow-up date: the next target, a diamond
            x = self._x(fu) + self._per_day() / 2
            col = c["danger"] if r.get("follow_up_late") else c["primary"]
            p.setPen(QPen(qcolor(c["surface"]), 1.5))
            p.setBrush(qcolor(col))
            m = top + bh / 2
            p.drawPolygon(QPolygonF([QPointF(x, m - 6), QPointF(x + 6, m), QPointF(x, m + 6), QPointF(x - 6, m)]))
        p.restore()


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
        self.f_group = QComboBox()
        for k, v in (("", "Gruplama yok"), ("department", "Birime göre"), ("owner", "Sorumluya göre"),
                     ("place", "Hat / bölgeye göre")):
            self.f_group.addItem(v, k)
        for box in (self.f_view, self.f_dept, self.f_owner, self.f_group):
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
        self.gantt.attach(scroll)
        card.body.addWidget(scroll, 1)
        legend = label("", muted=True, wrap=True)
        legend.setTextFormat(Qt.TextFormat.RichText)
        self.legend = legend
        card.body.addWidget(legend)
        self.body.addWidget(card, 1)
        self._filters_loaded = False
        T.changed.connect(self._paint_legend)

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
        else:
            start = self.anchor.replace(day=1)
            start -= timedelta(days=start.weekday())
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
        group = self.f_group.currentData() or ""
        with self.ctx.scope() as s:
            rows = tasks.timeline(s, self.ctx.user, start, end, group=group, **filters)
        self.range_lbl.setText(f"{fmt.day(start)} – {fmt.day(end)}")
        self.gantt.set_data(rows, start, days, grouped=bool(group))
        self._paint_legend()

    def _paint_legend(self):
        c = T.c
        rows = self.gantt.rows
        late = sum(r["overdue"] for r in rows)
        sw = lambda col, ch="■": f"<span style='color:{col}'>{ch}</span>"
        parts = [f"{len(rows)} {t('iş')} · <span style='color:{c['danger']}'>{late} {t('geciken')}</span>",
                 f"{sw(c['primary'])} {t('devam ediyor')}", f"{sw(c['warning'])} {t('beklemede / onay bekliyor')}",
                 f"{sw(c['muted'], '▨')} {t('askıda')}", f"{sw(c['success'])} {t('tamamlandı')}",
                 f"{sw(c['danger'])} {t('gecikti')}", f"{sw(c['primary'], '▬')} {t('çubuğun içi: ilerleme')}",
                 f"{sw(c['muted'], '━')} {t('alttaki ince çizgi: gerçekleşen')}",
                 f"{sw(c['primary'], '◆')} {t('takip tarihi')}", f"{sw(c['muted'], '┃')} {t('ilk termin')}",
                 f"{sw(c['danger'], '┅')} {t('gecikme')}", t("çift tıklayınca ya da Enter ile iş açılır")]
        self.legend.setText(" &nbsp;·&nbsp; ".join(parts))

    def _open(self, task_id: int):
        from ..task_dialogs import open_card
        open_card(self, task_id)                        # over the calendar, as on the web
