# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Management dashboard (the standard's M01 'Genel durum'): filters (period, owner, machine, category), the tiles with
the previous period, weekly flow, workload per person / unit / line / machine, the tasks needing attention, a Gantt
summary of the open high / critical tasks, the period's performance and data quality. Everything comes from
services/analytics.py (the same as the web) and is limited to the tasks the user may see."""
from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea, QSizePolicy,
                             QVBoxLayout, QWidget)

from ... import fmt
from ...services import analytics, picklists, tasks
from .. import icons
from ..base import Page
from ..charts import MiniGantt, StackedBars
from ..main_window import today_tr
from ..theme import T
from ..widgets import (Badge, Card, ElideLabel, KpiCard, Segmented, TileRow, TrendChart, button, clear_layout,
                       flow_host, label)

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
        return f"{r['late_days']} iş günü gecikti" if r["late_days"] else "Termin geçti (0 iş günü)"
    if r["status"] in (tasks.DONE, tasks.WAITING) and r["actual_end"]:
        late = r.get("late_first", r["late_days"])
        return f"bitti {fmt.day(r['actual_end'])}" + (f" · {late} iş günü geç" if late else "")
    if r["status"] == tasks.CANCELLED:
        return "iptal"
    if r["days_left"] is None:
        return "tarih yok"
    return fmt.due_text(r["plan_end"], r["days_left"], r["due_today"])


def delta_text(n: int, prev: int | None, worse_when_up: bool) -> tuple[str, str]:
    """'önceki dönem: 43 · ▼ 5' with a tone: up is bad for open / overdue, good for finished."""
    if prev is None:
        return "", "muted"
    d = n - prev
    if d == 0:
        return f"önceki dönem: {prev} · değişmedi", "muted"
    arrow = "▲" if d > 0 else "▼"
    bad = (d > 0) == worse_when_up
    return f"önceki dönem: {prev} · {arrow} {abs(d)}", "danger" if bad else "success"


class _ClickRow(QFrame):
    """Clickable dashboard list row with subtle border highlight on hover and keyboard focus."""
    clicked = pyqtSignal()

    def __init__(self, handler):
        super().__init__()
        self.setObjectName("dashRow")
        self.setProperty("clickable", True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.clicked.connect(handler)

    def mouseReleaseEvent(self, e):           # noqa: N802 (Qt name)
        if e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()
            e.accept()
            return
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):               # noqa: N802 (Qt name)
        if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.clicked.emit()
            e.accept()
            return
        super().keyPressEvent(e)


def _empty_box(text: str, tone: str = "muted", action=None) -> QFrame:
    """Dashed empty-state box with an icon and optional quick action button."""
    box = QFrame()
    box.setObjectName("dashEmpty")
    row = QHBoxLayout(box)
    row.setContentsMargins(14, 12, 14, 12)
    row.setSpacing(10)
    ic = QLabel()
    ic.setFixedSize(26, 26)
    ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
    fg, bg = T.tone(tone)
    ic.setStyleSheet(f"background:{bg}; border-radius:6px;")
    ic.setPixmap(icons.pixmap("check" if tone == "success" else "info", fg, 14))
    row.addWidget(ic, 0, Qt.AlignmentFlag.AlignVCenter)
    row.addWidget(label(text, muted=True, wrap=True), 1)
    if action is not None:
        row.addWidget(action, 0, Qt.AlignmentFlag.AlignVCenter)
    return box


class DashboardPage(Page):
    title = "Yönetim paneli"

    def __init__(self, ctx):
        super().__init__(ctx)
        first = ctx.user["full_name"].split()[0] if ctx.user["full_name"] else ctx.user["username"]
        self.h1.setText(f"Merhaba, {first}")
        scope = ("tüm birimler" if ctx.can("task_all") else
                 "biriminiz" if ctx.can("task_create") else "size atanan işler")
        self.h_sub.setText(f"{today_tr()} · {scope}")
        if ctx.can("task_create"):
            b = button("Yeni iş", "plus", variant="primary")
            b.clicked.connect(lambda: ctx.navigate.emit("tasks", {"new": True}))
            self.actions.addWidget(b)
        rf = button("", "refresh", variant="ghost", tip="Yenile")
        rf.clicked.connect(self.refresh)
        self.actions.addWidget(rf)

        filters = flow_host(8)                       # the standard's filters: period, owner, machine, category
        self.f_period, self.f_owner, self.f_machine, self.f_cat = QComboBox(), QComboBox(), QComboBox(), QComboBox()
        for k, v in analytics.PERIODS:
            self.f_period.addItem(v, k)
        for box, w in ((self.f_period, 150), (self.f_owner, 190), (self.f_machine, 190), (self.f_cat, 190)):
            box.setMinimumHeight(36)
            box.setFixedWidth(w)
            filters.layout().addWidget(box)
        self.body.addWidget(filters)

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
        spec = [("open", "Açık işler", "check-square", "primary", "open"),
                ("done", "Tamamlanan", "check", "success", "done"),
                ("overdue", "Geciken", "alert", "danger", "overdue"),
                ("soon", "Yaklaşan terminler", "calendar", "warning", "due_soon"),
                ("decide", "Karar bekleyen", "check-square", "warning", "waiting"),
                ("missing", "Gecikme nedeni eksik", "flag", "danger", "overdue")]
        self.kpis = {}
        for key, title, ic, tone, view in spec:
            k = KpiCard(title, ic, tone)
            k.setToolTip("Tıklayınca bu işlerin listesi açılır")
            k.set_clickable(lambda v=view: self.ctx.navigate.emit("tasks", {"view": v}))
            self.kpis[key] = k
        self.tiles = TileRow(self.kpis.values(), min_w=150)
        self.grid.addWidget(self.tiles, 0, 0, 1, 12)

        self.trend_card = Card("Haftalık faaliyet", "Açılan ve biten işler, hafta sonunda açık iş (son 12 hafta)",
                               icon_name="trend")
        self.trend = TrendChart()
        self.trend_card.body.addWidget(self.trend)
        self.grid.addWidget(self.trend_card, 1, 0, 1, 7)

        self.load_card = Card("İş yükü dağılımı", "Dönemde biten + bugün açık işler, duruma göre", icon_name="users")
        self.load_seg = Segmented(analytics.GROUP_BY, "owner")
        self.load_seg.changed.connect(lambda _: self.refresh())
        self.load_card.body.addWidget(self.load_seg)
        self.load_bars = StackedBars()
        self.load_card.body.addWidget(self.load_bars)
        self.load_card.body.addStretch(1)
        self.grid.addWidget(self.load_card, 1, 7, 1, 5)

        self.att_card = Card("Dikkat gerektiren işler", "Satıra tıklayınca iş açılır", icon_name="alert")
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
        self.grid.addWidget(self.att_card, 2, 0, 1, 7)

        self.gantt_card = Card("Gantt özeti", "Açık yüksek / kritik işler · gri: ilk plan · kırmızı çizgi: bugün",
                               icon_name="calendar")
        self.gantt = MiniGantt()
        self.gantt.opened.connect(self._card)
        self.gantt_card.body.addWidget(self.gantt)
        self.gantt_card.body.addStretch(1)
        self.grid.addWidget(self.gantt_card, 2, 7, 1, 5)

        self.perf_card = Card("Dönem performansı", "", icon_name="activity")
        self.perf = {key: KpiCard(title, ic, tone) for key, title, ic, tone in (
            ("ontime", "İlk termin başarısı", "clock", "success"), ("finish", "Ort. tamamlama süresi", "activity", "primary"),
            ("delay", "Ort. gecikme süresi", "alert", "danger"), ("complete", "Veri eksiksizliği", "shield", "success"))}
        self.perf_card.body.addWidget(TileRow(self.perf.values(), min_w=150))
        self.grid.addWidget(self.perf_card, 3, 0, 1, 8)

        self.q_card = Card("Veri kalitesi", "Düzeltilmesi gereken kayıtlar", icon_name="shield")
        more = button("Ayrıntı", variant="link")
        more.clicked.connect(lambda: ctx.navigate.emit("reports", {"report": "quality"}) if ctx.can("reports") else None)
        self.q_card.actions.addWidget(more)
        self.q_list = QVBoxLayout()
        self.q_list.setSpacing(6)
        self.q_card.body.addLayout(self.q_list)
        self.q_card.body.addStretch(1)
        self.grid.addWidget(self.q_card, 3, 8, 1, 4)

        self.rec_card = Card("Son değişen işler", "Kim, hangi işte, ne zaman", icon_name="clock")
        allb = button("Tüm işler", variant="link")
        allb.clicked.connect(lambda: ctx.navigate.emit("tasks", {"view": "all"}))
        self.rec_card.actions.addWidget(allb)
        self.rec_list = QVBoxLayout()
        self.rec_list.setSpacing(9)
        self.rec_card.body.addLayout(self.rec_list)
        self.rec_card.body.addStretch(1)
        self.grid.addWidget(self.rec_card, 4, 0, 1, 12)
        for w in host.findChildren(Card) + list(self.kpis.values()):
            w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.grid.setRowStretch(5, 1)
        self.data: dict = {}
        self._fill_filters()
        for box in (self.f_period, self.f_owner, self.f_machine, self.f_cat):
            box.currentIndexChanged.connect(lambda *_: self.refresh())

    def _fill_filters(self):
        with self.ctx.scope() as s:
            users = tasks.assignable_users(s, self.ctx.user)
            machines = picklists.values(s, picklists.MACHINE, with_inactive=True)
            cats = picklists.values(s, picklists.CATEGORY, with_inactive=True)
        for box, first, items in ((self.f_owner, "Tüm sorumlular", [(u["id"], u["name"]) for u in users]),
                                  (self.f_machine, "Tüm makineler", [(m, m) for m in machines]),
                                  (self.f_cat, "Tüm kategoriler", [(c, c) for c in cats])):
            keep = box.currentData()
            box.blockSignals(True)
            box.clear()
            box.addItem(first, None)
            for k, v in items:
                box.addItem(v, k)
            box.setCurrentIndex(max(0, box.findData(keep)) if keep is not None else 0)
            box.blockSignals(False)
        self.f_machine.setVisible(bool(machines))

    # ---------- data ----------
    def _card(self, task_id):
        from ..task_dialogs import open_card
        open_card(self, task_id)                        # over the dashboard, as on the web

    def refresh(self):
        super().refresh()
        u = self.ctx.user
        with self.ctx.scope() as s:
            self.data = d = analytics.dashboard(s, u, self.f_period.currentData() or "month",
                                                owner_id=self.f_owner.currentData(),
                                                machine=self.f_machine.currentData() or "",
                                                category=self.f_cat.currentData() or "",
                                                group_by=self.load_seg.current)
        self._sum = d["summary"]
        tl = d["tiles"]
        a, b = d["range"]
        self.perf_card.sub.setText(f"{fmt.day(a)} – {fmt.day(b)} · süreler iş günü")
        sub, tone = delta_text(tl["open"]["n"], tl["open"].get("prev"), True)
        self.kpis["open"].set(fmt.num(tl["open"]["n"]), sub or "bugün açık", tone)
        sub, tone = delta_text(tl["done"]["n"], tl["done"].get("prev"), False)
        self.kpis["done"].set(fmt.num(tl["done"]["n"]), sub or "dönemde biten", tone)
        sub, tone = delta_text(tl["overdue"]["n"], tl["overdue"].get("prev"), True)
        self.kpis["overdue"].set(fmt.num(tl["overdue"]["n"]), sub or ("termin geçti" if tl["overdue"]["n"]
                                                                      else "geciken iş yok"), tone)
        self.kpis["soon"].set(fmt.num(tl["soon"]["n"]), "önümüzdeki 7 gün", "warning" if tl["soon"]["n"] else "muted")
        self.kpis["decide"].set(fmt.num(tl["decide"]["n"]), "plan, kapanış, talep",
                                "warning" if tl["decide"]["n"] else "muted")
        self.kpis["missing"].set(fmt.num(tl["missing"]["n"]), "geciken işte neden yok" if tl["missing"]["n"]
                                 else "hepsi kayıtlı", "danger" if tl["missing"]["n"] else "success")
        c = T.c["chart"]
        tr = d["trend"]
        self.trend.set_data(tr["labels"], [("Açılan", [float(x) for x in tr["created"]], c[0]),
                                           ("Biten", [float(x) for x in tr["finished"]], c[5 % len(c)]),
                                           ("Açık (hafta sonu)", [float(x) for x in tr["open"]], c[2 % len(c)])])
        tone = lambda k: T.tone(k)[0]
        self.load_card.title.setText({"owner": "Personel iş yükü"}.get(d["group_by"], "İş yükü dağılımı"))
        self.load_bars.set_data([(n, [float(x) for x in v]) for n, v in d["workload"]],
                                [("Tamamlanan", tone("success")), ("Devam eden", tone("primary")),
                                 ("Bekleyen", tone("warning")), ("Geciken", tone("danger"))])
        g0, g1 = d["gantt_range"]
        self.gantt.set_data(d["gantt"], g0, g1)
        pf = d["performance"]
        self.perf["ontime"].set(fmt.pct(pf["on_time_rate"]), f"{pf['finished']} biten iş içinde",
                                "success" if (pf["on_time_rate"] or 0) >= 80 else "warning")
        self.perf["finish"].set("—" if pf["avg_finish"] is None else fmt.num(pf["avg_finish"]), "iş günü (biten işler)")
        self.perf["delay"].set("—" if pf["avg_delay"] is None else fmt.num(pf["avg_delay"]), "iş günü (geciken işler)",
                               "danger" if pf["avg_delay"] else "muted")
        self.perf["complete"].set(fmt.pct(pf["completeness"]), f"geçerlilik {fmt.pct(pf['validity'])}",
                                  "success" if (pf["completeness"] or 0) >= 90 else "warning")
        self._fill_quality()
        self._fill_attention()
        self._fill_recent()

    def _fill_quality(self):
        q = self.data["quality"]
        clear_layout(self.q_list)
        head = label(f"Eksiksizlik {fmt.pct(q['completeness'])} · {q['with_issue']} / {q['checked']} işte bulgu")
        head.setStyleSheet("font-weight:700;")
        self.q_list.addWidget(head)
        shown = [(k, n) for k, n in q["by_rule"].items() if n]
        if not shown:
            self.q_list.addWidget(_empty_box("Bulgu yok, kayıtlar eksiksiz.", "success"))
        for k, n in sorted(shown, key=lambda x: -x[1])[:6]:
            row = QHBoxLayout()
            row.addWidget(label(q["labels"][k]), 1)
            row.addWidget(Badge(str(n), "danger" if k in ("Q01", "Q04") else "warning"))
            w = QWidget()
            w.setLayout(row)
            row.setContentsMargins(0, 0, 0, 0)
            self.q_list.addWidget(w)

    def _fill_attention(self):
        if not self.data:
            return
        view = self.att_seg.current
        att = self.data["attention"]
        rows = att.get(view, [])
        for key, text in (("overdue", "Geciken"), ("due_soon", "Yaklaşan"), ("waiting", "Onay bekleyen")):
            if key in self.att_seg.buttons:
                self.att_seg.set_text(key, f"{text} ({len(att.get(key, []))})")
        clear_layout(self.att_list)
        if not rows:
            msg = {"overdue": "Geciken iş yok.", "due_soon": "Termini yaklaşan iş yok.",
                   "waiting": "Onayınızı bekleyen iş yok."}[view]
            self.att_list.addWidget(_empty_box(msg, "success" if view == "overdue" else "muted"))
        for r in rows[:7]:
            self.att_list.addWidget(self._task_row(r))
        if len(rows) > 7:
            b = button(f"Tümünü göster ({len(rows)})", variant="link")
            b.clicked.connect(lambda: self.ctx.navigate.emit("tasks", {"view": view}))
            self.att_list.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)

    def _task_row(self, r: dict) -> QWidget:
        w = _ClickRow(lambda tid=r["id"]: self._card(tid))
        row = QHBoxLayout(w)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(ElideLabel(f"#{r['id']}  {r['title']}"))
        who = " · ".join(x for x in (r["owner"] or "sorumlu yok", r["machine"] or r["department"]) if x)
        col.addWidget(label(f"{who} · termin {fmt.day(r['plan_end'])}", muted=True))
        row.addLayout(col, 1)
        if r["delay_missing"]:
            row.addWidget(Badge("neden eksik", "danger"), 0, Qt.AlignmentFlag.AlignVCenter)
        if r["priority"] in ("HIGH", "CRITICAL"):
            row.addWidget(Badge(r["priority_label"], PRIORITY_TONE[r["priority"]]), 0, Qt.AlignmentFlag.AlignVCenter)
        tone = "danger" if r["overdue"] else "warning" if r["status"] == tasks.WAITING or r["due_soon"] else "muted"
        text = "plan onayı" if r["status"] == tasks.PROPOSED else when_text(r)
        row.addWidget(Badge(text, tone), 0, Qt.AlignmentFlag.AlignVCenter)
        return w

    def _fill_recent(self):
        clear_layout(self.rec_list)
        rows = self.data["recent"]
        if not rows:
            msg = ("Henüz iş yok. 'Yeni iş' ile ilk işi açın." if self.ctx.can("task_create")
                   else "Size atanmış iş yok.")
            act = None
            if self.ctx.can("task_create"):
                act = button("Yeni iş", "plus", variant="primary")
                act.clicked.connect(lambda: self.ctx.navigate.emit("tasks", {"new": True}))
            self.rec_list.addWidget(_empty_box(msg, "muted", act))
        from html import escape
        for r in rows:
            st = "OVERDUE" if r["overdue"] else r["status"]
            fg = T.tone(STATUS_TONE.get(st, "muted"))[0]
            box = _ClickRow(lambda tid=r["id"]: self._card(tid))
            rl = QHBoxLayout(box)
            rl.setContentsMargins(12, 8, 12, 8)
            lb = label("")
            lb.setTextFormat(Qt.TextFormat.RichText)
            lb.setWordWrap(True)
            lb.setText(f"<span style='color:{fg}; font-weight:700'>●</span> <b>#{r['id']} {escape(r['title'])}</b> · "
                       f"<span style='color:{fg}'>{escape(r['status_label'])}</span>"
                       f"<br><span style='color:{T.c['muted']}; font-size:12px'>"
                       f"{escape(r['owner'] or 'sorumlu yok')} · {escape(r['department'] or '—')} · "
                       f"%{r['progress']} · {ago(r['updated_at'])}</span>")
            rl.addWidget(lb, 1)
            self.rec_list.addWidget(box)
