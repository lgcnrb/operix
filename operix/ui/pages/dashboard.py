# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Management dashboard: the task counts (total = done + ongoing + overdue + cancelled), status distribution, rates,
departments, weekly trend, the tasks needing attention and the latest changes. Everything is limited to the tasks the
user may see (staff: their own; a department manager: their department)."""
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QProgressBar, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from ... import fmt
from ...services import tasks
from ..base import Page
from ..main_window import today_tr
from ..theme import T
from ..widgets import (Badge, Card, DonutChart, ElideLabel, HBarChart, KpiCard, Segmented, TileRow, TrendChart,
                       button, clear_layout, label)

# status → tone; the web UI uses the same colours (tools/web_meta.py)
STATUS_TONE = {"PLANNED": "neutral", "IN_PROGRESS": "primary", "WAITING_APPROVAL": "warning", "DONE": "success",
               "CANCELLED": "muted", "OVERDUE": "danger"}
PRIORITY_TONE = {"LOW": "muted", "NORMAL": "muted", "HIGH": "warning", "CRITICAL": "danger"}


def ago(ts: datetime | None) -> str:
    if ts is None:
        return ""
    d = datetime.now() - ts
    m = int(d.total_seconds() // 60)
    if m < 1:
        return "az önce"
    if m < 60:
        return f"{m} dk önce"
    if m < 60 * 24:
        return f"{m // 60} sa önce"
    return f"{d.days} gün önce" if d.days < 7 else ts.strftime("%d.%m.%Y")


def when_text(r: dict) -> str:
    """Short, human text about the task's date in work days: '3 iş günü gecikti', 'bugün bitmeli', '2 iş günü kaldı',
    'bitti 05.12'."""
    if r["overdue"]:
        return f"{r['late_days']} iş günü gecikti" if r["late_days"] else "gecikti"
    if r["status"] in (tasks.DONE, tasks.WAITING) and r["actual_end"]:
        late = r.get("late_first", r["late_days"])
        return f"bitti {fmt.day(r['actual_end'])}" + (f" · {late} iş günü geç" if late else "")
    if r["status"] == tasks.CANCELLED:
        return "iptal"
    if r["days_left"] is None:
        return "tarih yok"
    return "bugün bitmeli" if r["days_left"] == 0 else f"{r['days_left']} iş günü kaldı"


class DashboardPage(Page):
    title = "Yönetim paneli"

    def __init__(self, ctx):
        super().__init__(ctx)
        first = ctx.user["full_name"].split()[0]
        self.h1.setText(f"Merhaba, {first}")
        scope = ("tüm birimler" if ctx.can("task_all") else
                 "biriminiz" if ctx.can("task_create") else "size atanan işler")
        self.h_sub.setText(f"{today_tr()} · {scope}")
        if ctx.can("task_create"):
            b = button("Yeni iş", "plus", variant="primary")
            b.clicked.connect(lambda: ctx.navigate.emit("tasks", {"new": True}))
            self.actions.addWidget(b)
        mine = button("Bana atananlar", "user")
        mine.clicked.connect(lambda: ctx.navigate.emit("tasks", {"view": "mine"}))
        self.actions.addWidget(mine)
        rf = button("", "refresh", variant="ghost", tip="Yenile")
        rf.clicked.connect(self.refresh)
        self.actions.addWidget(rf)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        host = QWidget()
        host.setObjectName("scrollBody")
        scroll.setWidget(host)
        self.body.addWidget(scroll)
        self.grid = QGridLayout(host)
        self.grid.setContentsMargins(0, 0, 8, 0)
        self.grid.setSpacing(14)
        for c in range(12):
            self.grid.setColumnStretch(c, 1)

        # (key, title, icon, tone, the list it opens)
        spec = [("total", "Toplam iş", "check-square", "primary", "all"),
                ("done", "Tamamlanan", "check", "success", "done"),
                ("ongoing", "Devam eden", "activity", "primary", "open"),
                ("overdue", "Geciken", "alert", "danger", "overdue"),
                ("cancelled", "İptal edilen", "x", "muted", "cancelled"),
                ("priority", "Yüksek / kritik", "flag", "warning", "open")]
        self.kpis = {}
        for key, title, ic, tone, view in spec:
            k = KpiCard(title, ic, tone)
            k.setCursor(Qt.CursorShape.PointingHandCursor)
            k.setToolTip("Tıklayınca bu işlerin listesi açılır")
            params = {"view": view} | ({"priority": "HIGH"} if key == "priority" else {})
            k.mousePressEvent = lambda _e, p=params: self.ctx.navigate.emit("tasks", dict(p))
            self.kpis[key] = k
        self.tiles = TileRow(self.kpis.values(), min_w=150)
        self.grid.addWidget(self.tiles, 0, 0, 1, 12)

        # tasks needing attention: overdue / due soon / waiting for approval
        self.att_card = Card("Dikkat gerektiren işler", "Satıra tıklayınca iş açılır")
        views = [("overdue", "Geciken"), ("due_soon", "Yaklaşan")]
        if ctx.can("task_approve"):
            views.append(("waiting", "Onay bekleyen"))
        self.att_seg = Segmented(views, "overdue")
        self.att_seg.changed.connect(lambda _: self._fill_attention())
        self.att_card.actions.addWidget(self.att_seg)
        self.att_list = QVBoxLayout()
        self.att_list.setSpacing(10)
        self.att_card.body.addLayout(self.att_list)
        self.att_card.body.addStretch(1)
        self.grid.addWidget(self.att_card, 1, 0, 1, 7)

        self.status_card = Card("İş durumu", "Tüm işlerin dağılımı")
        self.donut = DonutChart()
        self.status_card.body.addWidget(self.donut)
        self.rates = QHBoxLayout()
        self.rate_done = self._rate_box("Tamamlanma oranı", "İptal edilenler dışındaki işlerin yüzde kaçı bitti")
        self.rate_time = self._rate_box("Zamanında bitirme", "Biten işlerin yüzde kaçı plan tarihinde ya da önce "
                                                             "bitti")
        self.status_card.body.addLayout(self.rates)
        self.grid.addWidget(self.status_card, 1, 7, 1, 5)

        self.trend_card = Card("Haftalık akış", "Açılan ve biten işler (son 12 hafta)")
        self.trend = TrendChart()
        self.trend_card.body.addWidget(self.trend)
        self.grid.addWidget(self.trend_card, 2, 0, 1, 7)

        self.dept_card = Card("Birimler", "Açık ve geciken iş sayısı")
        self.dept_seg = Segmented([("department", "Birim"), ("place", "Hat / bölge"), ("owner", "Personel")],
                                  "department")
        self.dept_seg.changed.connect(lambda _: self._fill_groups())
        self.dept_card.actions.addWidget(self.dept_seg)
        self.open_bar = HBarChart(0)
        self.late_bar = HBarChart(3)
        self.dept_card.body.addWidget(label("Açık işler", muted=True))
        self.dept_card.body.addWidget(self.open_bar)
        self.dept_card.body.addWidget(label("Geciken işler", muted=True))
        self.dept_card.body.addWidget(self.late_bar)
        self.dept_card.body.addStretch(1)
        self.grid.addWidget(self.dept_card, 2, 7, 1, 5)

        self.rec_card = Card("Son değişen işler", "Kim, hangi işte, ne zaman")
        more = button("Tüm işler", variant="link")
        more.clicked.connect(lambda: ctx.navigate.emit("tasks", {"view": "all"}))
        self.rec_card.actions.addWidget(more)
        self.rec_list = QVBoxLayout()
        self.rec_list.setSpacing(9)
        self.rec_card.body.addLayout(self.rec_list)
        self.rec_card.body.addStretch(1)
        self.grid.addWidget(self.rec_card, 3, 0, 1, 12)
        for w in host.findChildren(Card) + list(self.kpis.values()):
            w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.grid.setRowStretch(4, 1)
        self._rows: list[dict] = []

    def _rate_box(self, title: str, tip: str) -> dict:
        box = QVBoxLayout()
        box.setSpacing(4)
        t = label(title, muted=True)
        t.setToolTip(tip)
        v = label("—", h2=True)
        v.setToolTip(tip)
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setTextVisible(False)
        bar.setFixedHeight(8)
        box.addWidget(t)
        box.addWidget(v)
        box.addWidget(bar)
        self.rates.addLayout(box, 1)
        return {"value": v, "bar": bar}

    @staticmethod
    def _set_rate(box: dict, value: float | None):
        box["value"].setText(fmt.pct(value))
        box["bar"].setValue(int(round(value or 0)))
        tone = "muted" if value is None else "success" if value >= 80 else "warning" if value >= 50 else "danger"
        box["bar"].setStyleSheet(f"QProgressBar::chunk {{ background:{T.tone(tone)[0]}; border-radius:4px; }}")

    # ---------- data ----------
    def refresh(self):
        super().refresh()
        u = self.ctx.user
        with self.ctx.scope() as s:
            self._sum = tasks.summary(s, u)
            self._rows = tasks.list_tasks(s, u, view="all", limit=10 ** 6)
            tr = tasks.trend(s, u)
            self._groups = {k: tasks.group_counts(s, u, k) for k in ("department", "place", "owner")}
        sm = self._sum
        self.kpis["total"].set(fmt.num(sm["total"]), "kayıtlı iş")
        self.kpis["done"].set(fmt.num(sm["done"]), f"oran {fmt.pct(sm['completion_rate'])}", "success")
        self.kpis["ongoing"].set(fmt.num(sm["ongoing"]),
                                 f"{sm['waiting']} onay bekliyor" if sm["waiting"] else "plan içinde",
                                 "warning" if sm["waiting"] else "muted")
        self.kpis["overdue"].set(fmt.num(sm["overdue"]), "plan tarihi geçti" if sm["overdue"] else "geciken iş yok",
                                 "danger" if sm["overdue"] else "success")
        self.kpis["cancelled"].set(fmt.num(sm["cancelled"]), "nedeniyle kayıtlı")
        self.kpis["priority"].set(fmt.num(sm["priority"]), "açık · öncelikli / kritik",
                                  "warning" if sm["priority"] else "muted")
        tone = lambda k: T.tone(k)[0]
        self.donut.set_data([("Tamamlandı", sm["done"]), ("Devam ediyor", sm["ongoing"]), ("Gecikti", sm["overdue"]),
                             ("İptal", sm["cancelled"])], "iş",
                            [tone("success"), tone("primary"), tone("danger"), tone("muted")])
        self._set_rate(self.rate_done, sm["completion_rate"])
        self._set_rate(self.rate_time, sm["on_time_rate"])
        c = T.c["chart"]
        self.trend.set_data(tr["labels"], [("Açılan", [float(x) for x in tr["created"]], c[0]),
                                           ("Biten", [float(x) for x in tr["finished"]], c[5 % len(c)]),
                                           ("Geç biten", [float(x) for x in tr["late"]], c[3])])
        self._fill_groups()
        self._fill_attention()
        self._fill_recent()

    def _fill_groups(self):
        gs = self._groups.get(self.dept_seg.current, [])
        self.dept_card.title.setText({"department": "Birimler", "place": "Hatlar / bölgeler"}.get(
            self.dept_seg.current, "Personel"))
        self.open_bar.set_data(sorted(((g["name"], float(g["ongoing"] + g["overdue"])) for g in gs
                                       if g["ongoing"] + g["overdue"]), key=lambda x: -x[1])[:8])
        self.late_bar.set_data(sorted(((g["name"], float(g["overdue"])) for g in gs if g["overdue"]),
                                      key=lambda x: -x[1])[:8])

    def _fill_attention(self):
        view = self.att_seg.current
        rows = [r for r in self._rows if (r["overdue"] if view == "overdue" else r["due_soon"] if view == "due_soon"
                                          else r["status"] == tasks.WAITING)]
        if view == "overdue":
            rows.sort(key=lambda r: (-r["late_days"], tasks.PRIORITY_ORDER.get(r["priority"], 9)))
        else:
            rows.sort(key=lambda r: (r["plan_end"] or datetime.max.date(), tasks.PRIORITY_ORDER.get(r["priority"], 9)))
        counts = {"overdue": sum(r["overdue"] for r in self._rows), "due_soon": sum(r["due_soon"] for r in self._rows),
                  "waiting": sum(r["status"] == tasks.WAITING for r in self._rows)}
        for key, text in (("overdue", "Geciken"), ("due_soon", "Yaklaşan"), ("waiting", "Onay bekleyen")):
            if key in self.att_seg.buttons:
                self.att_seg.set_text(key, f"{text} ({counts[key]})")
        clear_layout(self.att_list)
        if not rows:
            msg = {"overdue": "✓ Geciken iş yok.", "due_soon": "Bitişi yaklaşan iş yok.",
                   "waiting": "Onayınızı bekleyen iş yok."}[view]
            self.att_list.addWidget(label(msg, muted=True))
        for r in rows[:7]:
            self.att_list.addWidget(self._task_row(r))
        if len(rows) > 7:
            b = button(f"Tümünü göster ({len(rows)})", variant="link")
            b.clicked.connect(lambda: self.ctx.navigate.emit("tasks", {"view": view}))
            self.att_list.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)

    def _task_row(self, r: dict) -> QWidget:
        w = QWidget()
        w.setCursor(Qt.CursorShape.PointingHandCursor)
        w.mousePressEvent = lambda _e, tid=r["id"]: self.ctx.navigate.emit("tasks", {"task_id": tid})
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(ElideLabel(f"#{r['id']}  {r['title']}"))
        who = " · ".join(x for x in (r["owner"] or "sorumlu yok", r["department"]) if x)
        col.addWidget(label(f"{who} · plan {fmt.day(r['plan_end'])}", muted=True))
        row.addLayout(col, 1)
        if r["priority"] != "NORMAL":
            row.addWidget(Badge(r["priority_label"], PRIORITY_TONE[r["priority"]]), 0, Qt.AlignmentFlag.AlignTop)
        tone = "danger" if r["overdue"] else "warning" if r["status"] == tasks.WAITING or r["due_soon"] else "muted"
        row.addWidget(Badge(when_text(r), tone), 0, Qt.AlignmentFlag.AlignTop)
        return w

    def _fill_recent(self):
        clear_layout(self.rec_list)
        rows = sorted(self._rows, key=lambda r: r["updated_at"] or datetime.min, reverse=True)[:8]
        if not rows:
            msg = ("Henüz iş yok. 'Yeni iş' ile ilk işi açın." if self.ctx.can("task_create")
                   else "Size atanmış iş yok.")
            self.rec_list.addWidget(label(msg, muted=True))
        for r in rows:
            st = "OVERDUE" if r["overdue"] else r["status"]
            fg = T.tone(STATUS_TONE.get(st, "muted"))[0]
            lb = label("")
            lb.setTextFormat(Qt.TextFormat.RichText)
            lb.setWordWrap(True)
            lb.setCursor(Qt.CursorShape.PointingHandCursor)
            lb.mousePressEvent = lambda _e, tid=r["id"]: self.ctx.navigate.emit("tasks", {"task_id": tid})
            from html import escape
            lb.setText(f"<span style='color:{fg}; font-weight:700'>●</span> <b>#{r['id']} {escape(r['title'])}</b> · "
                       f"<span style='color:{fg}'>{escape(r['status_label'])}</span>"
                       f"<br><span style='color:{T.c['muted']}; font-size:12px'>"
                       f"{escape(r['owner'] or 'sorumlu yok')} · {escape(r['department'] or '—')} · "
                       f"%{r['progress']} · {ago(r['updated_at'])}</span>")
            self.rec_list.addWidget(lb)
