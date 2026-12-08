# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Panelim (the standard's P01 'Çalışma panelim'): the user's own home page. On top 'Yapmanız gerekenler': what to do
now, one plain sentence each, with the page that does it (services/todo.py; the administrator also sees the setup).
Then the tiles (open, done, overdue, due today,
on hold, new), my tasks in the order to do them (a missing delay reason, follow-up due, overdue, due today, new),
my notifications (a task given to me appears here at once), this week's deadlines per day and my tasks by state;
for managers the plans, closings and requests waiting for their decision and the tasks they gave to others, with
whether the owner has seen them yet. The same data as the web page (services.tasks.my_panel)."""
from datetime import timedelta

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from ... import fmt
from ...i18n import t as tr_
from ...models import Task
from ...services import tasks, todo
from ..base import Page
from ..main_window import today_tr
from ..theme import T
from ..widgets import (Badge, Card, DonutChart, ElideLabel, HBarChart, KpiCard, TileRow, button, clear_layout,
                       empty_box, label)
from .dashboard import PRIORITY_TONE, ago, when_text

NOTICE_TONE = {"OVERDUE": "danger", "RETURNED": "warning", "DUE_SOON": "warning", "APPROVAL": "warning",
               "CANCELLED": "warning", "APPROVED": "success", "ASSIGNED": "primary"}
SHOWN = 8                                        # rows per card; the rest behind "Tümünü göster"
TWO_COLUMNS = 1100                               # "Yapmanız gerekenler" in two columns from this card width on


class HomePage(Page):
    title = "Panelim"

    def __init__(self, ctx):
        super().__init__(ctx)
        u = ctx.user
        self.h1.setText(f"Merhaba, {u['full_name'].split()[0] if u['full_name'] else u['username']}")
        self.h_sub.setText(today_tr())
        if ctx.can("task_create") or ctx.can("task_propose"):
            b = button("Yeni iş" if ctx.can("task_create") else "İş öner", "plus", variant="primary")
            b.clicked.connect(lambda: ctx.navigate.emit("tasks", {"new": True}))
            self.actions.addWidget(b)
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

        # does the user do work (staff, or anyone with tasks of their own)? A manager who only plans, assigns and
        # approves sees no empty personal tiles and charts: the decisions come first.
        with ctx.scope() as s:
            from sqlalchemy import func, select
            self.works = ctx.user["role"] == "STAFF" or bool(s.scalar(
                select(func.count()).select_from(Task).where(Task.owner_id == ctx.user["id"])))
        self.todo_card = Card("Yapmanız gerekenler", icon_name="check-square")
        self.todo_grid = QGridLayout()                  # one or two columns, by the card's width
        self.todo_grid.setHorizontalSpacing(18)
        self.todo_grid.setVerticalSpacing(4)
        self.todo_card.body.addLayout(self.todo_grid)
        self.todo_items: list = []
        self._todo_cols = 0
        self.todo_card.installEventFilter(self)

        # (key, title, icon, tone, where it leads)
        spec = [] if not self.works else [("open", "Açık işlerim", "check-square", "primary", ("tasks", {"view": "mine"})),
                ("done", "Tamamlanan", "check", "success", ("tasks", {"view": "done"})),
                ("overdue", "Geciken", "alert", "danger", ("tasks", {"view": "mine"})),
                ("today", "Bugünkü termin", "calendar", "warning", ("tasks", {"view": "mine"})),
                ("hold", "Bekleyen", "clock", "warning", ("tasks", {"view": "hold"})),
                ("new", "Yeni atanan", "inbox", "primary", ("tasks", {"view": "mine"}))]
        if ctx.can("task_approve"):
            spec.append(("approve", "Onayımı bekleyen", "check", "warning", ("tasks", {"view": "waiting"})))
        if ctx.can("task_create"):
            spec.append(("assigned", "Atadığım işler", "user-check", "primary", None))
        if not self.works:
            spec.extend([
                ("assigned_late", "Atadığım geciken işler", "alert", "danger", None),
                ("notices", "Okunmamış bildirimler", "bell", "primary", None),
            ])
        self.kpis = {}
        for key, title, ic, tone, target in spec:
            k = KpiCard(title, ic, tone)
            k.setProperty("panelTile", True)
            if target:
                k.set_clickable(lambda t=target: self.ctx.navigate.emit(t[0], dict(t[1])))
            self.kpis[key] = k
        if self.kpis:
            self.grid.addWidget(TileRow(self.kpis.values(), min_w=150), 0, 0, 1, 12)

        self.mine_card = Card("Öncelikli işlerim", "Önce yapılacaklar: gecikme nedeni eksik, takibi gelen, geciken, "
                                                   "bugün biten, yeni · satıra tıklayınca iş açılır", icon_name="flag")
        more = button("Tümü", variant="link")
        more.clicked.connect(lambda: ctx.navigate.emit("tasks", {"view": "mine"}))
        self.mine_card.actions.addWidget(more)
        self.mine_list = self._list(self.mine_card)
        if self.works:
            self.grid.addWidget(self.mine_card, 1, 0, 1, 7)
        else:
            self.mine_card.hide()

        self.note_card = Card("Bildirimlerim", "Okunmamış · tıklayınca iş açılır ve okundu sayılır", icon_name="bell")
        self.read_all = button("Tümünü okundu say", variant="link")
        self.read_all.clicked.connect(self._read_all)
        self.note_card.actions.addWidget(self.read_all)
        self.note_list = self._list(self.note_card)
        if self.works:
            self.grid.addWidget(self.note_card, 1, 7, 1, 5)

        self.week_card = Card("Bu haftaki iş yoğunluğum", "Termini bu hafta olan açık işlerim, güne göre",
                              icon_name="calendar")
        self.week_bars = HBarChart(0)
        self.week_card.body.addWidget(self.week_bars)
        self.week_card.body.addStretch(1)
        chart_row = 5                                   # the user's own charts: below the decisions
        self.state_card = Card("İşlerimin durum dağılımı", "Bana atanan bütün işler", icon_name="activity")
        self.donut = DonutChart()
        self.state_card.body.addWidget(self.donut)
        if self.works:
            self.grid.addWidget(self.week_card, chart_row, 0, 1, 7)
            self.grid.addWidget(self.state_card, chart_row, 7, 1, 5)
        else:
            self.week_card.hide()
            self.state_card.hide()

        self.assigned_card = self.approve_card = None
        if ctx.can("task_create"):
            self.assigned_card = Card("Atadığım işler", "Başkasına verdiğiniz açık işler · görmeyenler önce",
                                      icon_name="user-check")
            self.assigned_list = self._list(self.assigned_card)
        if ctx.can("task_approve"):
            self.approve_card = Card("Kararımı bekleyenler", "Plan onayı, kapanış onayı ve talepler", icon_name="shield")
            b = button("Tümü", variant="link")
            b.clicked.connect(lambda: ctx.navigate.emit("tasks", {"view": "waiting"}))
            self.approve_card.actions.addWidget(b)
            self.approve_list = self._list(self.approve_card)
        # a manager: what waits for the decision next to the notifications, then the tasks given to others
        if self.works:
            self.grid.addWidget(self.todo_card, 2, 0, 1, 12)
            row = 3
            if self.approve_card:
                self.grid.addWidget(self.approve_card, row, 0, 1, 7 if self.assigned_card else 12)
            if self.assigned_card:
                self.grid.addWidget(self.assigned_card, row, 7 if self.approve_card else 0, 1,
                                    5 if self.approve_card else 12)
        else:                                        # decisions on the left; notifications and given tasks on the right
            side = QWidget()
            sl = QVBoxLayout(side)
            sl.setContentsMargins(0, 0, 0, 0)
            sl.setSpacing(14)
            sl.addWidget(self.todo_card)
            sl.addWidget(self.note_card)
            if self.assigned_card:
                sl.addWidget(self.assigned_card)
            sl.addStretch(1)
            if self.approve_card:
                self.grid.addWidget(self.approve_card, 1, 0, 1, 7, Qt.AlignmentFlag.AlignTop)
            self.grid.addWidget(side, 1, 7 if self.approve_card else 0, 1, 5 if self.approve_card else 12)
        for w in host.findChildren(Card) + list(self.kpis.values()):
            w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.grid.setRowStretch(6, 1)
        self.data: dict = {}

    @staticmethod
    def _list(card: Card) -> QVBoxLayout:
        lay = QVBoxLayout()
        lay.setSpacing(6)
        card.body.addLayout(lay)
        card.body.addStretch(1)
        return lay

    # ---------- data ----------
    def refresh(self):
        super().refresh()
        with self.ctx.scope() as s:
            self.data = d = tasks.my_panel(s, self.ctx.user)
            items = todo.todo(s, self.ctx.user, d)
        self.todo_items = items
        self._todo_cols = 0
        self._place_todo()
        c = d["counts"]
        self._fill_decisions(d)
        if "approve" in self.kpis:
            self.kpis["approve"].set(fmt.num(c["approve"]), "onayınızı bekliyor" if c["approve"] else "bekleyen yok",
                                     "warning" if c["approve"] else "muted")
        if "assigned" in self.kpis:
            sub = (f"{c['unseen']} kişi henüz görmedi" if c["unseen"] else
                   f"{c['assigned_late']} gecikmede" if c["assigned_late"] else "hepsi görüldü")
            self.kpis["assigned"].set(fmt.num(c["assigned"]), sub,
                                      "warning" if c["unseen"] else "danger" if c["assigned_late"] else "muted")
        if "assigned_late" in self.kpis:
            self.kpis["assigned_late"].set(fmt.num(c["assigned_late"]))
            self.kpis["notices"].set(fmt.num(c["unread"]))
        if not self.works:
            return
        self.kpis["open"].set(fmt.num(c["open"]), f"{c['ongoing']} devam ediyor", "muted")
        self.kpis["done"].set(fmt.num(c["done"]), "bana atanan", "success")
        self.kpis["overdue"].set(fmt.num(c["overdue"]),
                                 (f"{c['delay_missing']} işte neden eksik" if c["delay_missing"] else "termin geçti")
                                 if c["overdue"] else "geciken işiniz yok",
                                 "danger" if c["overdue"] else "success")
        self.kpis["today"].set(fmt.num(c["today"]), f"bu hafta {c['week']} iş", "warning" if c["today"] else "muted")
        self.kpis["hold"].set(fmt.num(c["hold"]), "beklemede / askıda" if c["hold"] else "bekleyen yok",
                              "warning" if c["hold"] else "muted")
        self.kpis["new"].set(fmt.num(c["new"]), "henüz açmadınız" if c["new"] else "yeni iş yok",
                             "primary" if c["new"] else "muted")
        days = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        self.week_bars.set_data([(f"{tr_(days[i])} {fmt.day(d['week_start'] + timedelta(days=i))[:5]}", float(n))
                                 for i, n in enumerate(d["week"])])
        st = d["status"]
        tone = lambda k: T.tone(k)[0]
        self.donut.set_data([("Tamamlanan", st["done"]), ("Devam eden", st["ongoing"]), ("Beklemede", st["hold"]),
                             ("Geciken", st["overdue"])], "iş",
                            [tone("success"), tone("primary"), tone("warning"), tone("danger")])
        self._fill(self.mine_list, d["mine"], self._mine_row, "Size atanmış açık iş yok. ✓", ("tasks", {"view": "mine"}))

    def _fill_decisions(self, d: dict):
        self._fill(self.note_list, d["notices"], self._notice_row, "Yeni bildirim yok. ✓", None)
        self.read_all.setVisible(bool(d["notices"]))
        if self.assigned_card:
            self._fill(self.assigned_list, d["assigned"], self._assigned_row,
                       "Başkasına verdiğiniz açık iş yok.", ("tasks", {"view": "open"}))
        if self.approve_card:                         # grouped: plan approvals, closing approvals, requests
            plans = [("task", r) for r in d["approve"] if r["status"] == tasks.PROPOSED]
            closings = [("task", r) for r in d["approve"] if r["status"] != tasks.PROPOSED]
            reqs = [("req", r) for r in reversed(d["requests"])]
            items = []
            for head, rows in (("Plan onayı", plans), ("Kapanış onayı", closings), ("Talepler", reqs)):
                if rows:
                    items += [("head", f"{tr_(head)} ({len(rows)})")] + rows
            self._fill(self.approve_list, items, self._decision_row, "Kararınızı bekleyen bir şey yok. ✓",
                       ("tasks", {"view": "waiting"}), shown=SHOWN + 3)

    def _place_todo(self):
        """The to-do rows in one column, or two on a wide card (filled down the first column, then the second)."""
        cols = 2 if self.todo_card.width() >= TWO_COLUMNS and len(self.todo_items) > 2 else 1
        if cols == self._todo_cols:
            return
        self._todo_cols = cols
        clear_layout(self.todo_grid)
        items = self.todo_items[:12]
        if not items:
            self.todo_grid.addWidget(empty_box("Şu an sizi bekleyen bir şey yok.", "success"), 0, 0)
            return
        per = -(-len(items) // cols)
        for c in range(cols):                        # each column stacks on its own: a long hint moves only its column
            col = QVBoxLayout()
            col.setSpacing(4)
            for it in items[c * per:(c + 1) * per]:
                col.addWidget(self._todo_row(it))
            col.addStretch(1)
            self.todo_grid.addLayout(col, 0, c)
        for c in range(2):
            self.todo_grid.setColumnStretch(c, 1 if c < cols else 0)

    def eventFilter(self, obj, e):
        if obj is self.todo_card and e.type() == QEvent.Type.Resize and self.todo_items:
            self._place_todo()                       # the card got its width: one or two columns
        return super().eventFilter(obj, e)

    def _fill(self, lay: QVBoxLayout, rows: list, make, empty: str, more_target, shown: int = SHOWN):
        clear_layout(lay)
        if not rows:
            clean = empty.replace(" ✓", "")
            lay.addWidget(empty_box(clean, "success" if "✓" in empty else "muted"))
        for r in rows[:shown]:
            lay.addWidget(make(r))
        if len(rows) > shown and more_target:
            b = button(f"Tümünü göster ({len(rows)})", variant="link")
            b.clicked.connect(lambda: self.ctx.navigate.emit(more_target[0], dict(more_target[1])))
            lay.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)

    @staticmethod
    def _panel_row() -> QWidget:
        """A clickable row that lights up under the mouse."""
        w = QWidget()
        w.setObjectName("panelRow")
        w.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        w.setCursor(Qt.CursorShape.PointingHandCursor)
        return w

    def _row(self, task_id: int | None, title: str, sub: str, badges: list[tuple[str, str]], on_click=None,
             note: str = "") -> QWidget:
        w = self._panel_row()
        w.mousePressEvent = lambda _e: (on_click or (lambda: self._open(task_id)))()
        row = QHBoxLayout(w)
        row.setContentsMargins(12, 8, 12, 8)
        col = QVBoxLayout()
        col.setSpacing(1)
        head = ElideLabel(title)
        head.setStyleSheet("font-weight:600;")
        col.addWidget(head)
        s = label(sub, muted=True)
        s.setWordWrap(True)
        col.addWidget(s)
        if note:                                    # a reason in full: what the person wrote
            q = QLabel(note)
            q.setObjectName("quote")
            q.setWordWrap(True)
            q.setTextFormat(Qt.TextFormat.PlainText)
            col.addSpacing(3)
            col.addWidget(q)
        row.addLayout(col, 1)
        for text, tone in badges:
            row.addWidget(Badge(text, tone), 0, Qt.AlignmentFlag.AlignTop)
        return w

    def _todo_row(self, it: dict) -> QWidget:
        """One thing to do: the count, what it is and the sentence of what to do; a click opens the page."""
        w = self._panel_row()
        w.mousePressEvent = lambda _e: self.ctx.navigate.emit(it["page"], dict(it["params"]))
        row = QHBoxLayout(w)
        row.setContentsMargins(10, 8, 10, 8)
        row.setSpacing(12)
        n = Badge(fmt.num(it["count"]), it["tone"])
        n.setMinimumWidth(36)
        n.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(n, 0, Qt.AlignmentFlag.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(0)
        head = QHBoxLayout()
        head.setSpacing(8)
        t = label(it["title"])
        t.setStyleSheet("font-weight:600;")
        head.addWidget(t)
        if it["late"]:
            head.addWidget(Badge(f"{it['late']} gecikmiş", "danger"))
        head.addStretch(1)
        col.addLayout(head)
        h = label(it["hint"], muted=True)
        h.setWordWrap(True)
        col.addWidget(h)
        row.addLayout(col, 1)
        go = button("", "chevron-right", variant="ghost", tip="Aç")
        go.setAccessibleName(tr_("Aç"))
        go.clicked.connect(lambda: self.ctx.navigate.emit(it["page"], dict(it["params"])))
        row.addWidget(go, 0, Qt.AlignmentFlag.AlignVCenter)
        return w

    def _open(self, task_id: int | None):
        from ..task_dialogs import open_card
        open_card(self, task_id)                        # over the panel, as on the web

    @staticmethod
    def _when(r: dict) -> tuple[str, str]:
        return when_text(r), "danger" if r["overdue"] else "warning" if r["due_soon"] else "muted"

    def _mine_row(self, r: dict) -> QWidget:
        where = " · ".join(x for x in (r["machine"], r["category"], r["place"]) if x)
        sub = " · ".join(x for x in (where, r["status_name"], f"%{r['progress']}") if x)
        if r["next_action"]:
            sub += f" · sıradaki: {r['next_action']}"
        badges = [("Yeni", "primary")] if r["new"] else []
        if r["delay_missing"]:
            badges.append(("neden eksik", "danger"))
        elif r["follow_up_late"]:
            badges.append(("takip geçti", "warning"))
        if r["priority"] not in ("NORMAL", "LOW"):
            badges.append((r["priority_label"], PRIORITY_TONE[r["priority"]]))
        badges.append(self._when(r) if r["status"] not in (tasks.WAITING, tasks.PROPOSED) else
                      ("onayda" if r["status"] == tasks.WAITING else "plan onayında", "warning"))
        return self._row(r["id"], f"#{r['id']}  {r['title']}", sub, badges)

    def _notice_row(self, n: dict) -> QWidget:
        def go():
            with self.ctx.scope() as s:
                tasks.mark_read(s, self.ctx.user, [n["id"]])
            self.ctx.data_changed.emit()
            self._open(n["task_id"])
        return self._row(n["task_id"], n["text"], ago(n["ts"]), [(n["title"], NOTICE_TONE.get(n["kind"], "primary"))],
                         go)

    def _assigned_row(self, r: dict) -> QWidget:
        seen = (("Henüz görmedi", "warning") if r["seen"] is False else
                (f"Gördü · {ago(r['seen_at'])}", "success") if r["seen"] else None)
        sub = " · ".join(x for x in (r["owner"], r["place"] or r["department"], r["status_label"], f"%{r['progress']}")
                         if x)
        return self._row(r["id"], f"#{r['id']}  {r['title']}", sub, [b for b in (seen, self._when(r)) if b])

    def _decision_row(self, item) -> QWidget:
        kind, r = item
        if kind == "head":                           # the group's title: Plan onayı (2)…
            h = label(r, muted=True)
            h.setStyleSheet("font-weight:700; font-size:11px; letter-spacing:0.5px; padding-top:4px;")
            return h
        if kind == "req":
            sub = f"{r.get('requester') or r['username']} · {fmt.stamp(r['ts'])}"
            if r["shown"] and r["shown"] != "—":
                sub = f"{tr_('İstenen')}: {r['shown']} · {sub}"
            return self._row(r["task_id"], f"#{r['task_id']}  {r['title']}", sub, [(r["label"], "warning")],
                             note=r["reason"])
        if r["status"] == tasks.PROPOSED:
            return self._row(r["id"], f"#{r['id']}  {r['title']}",
                             f"{r['owner'] or r['created_by']} önerdi · termin {fmt.day(r['plan_end'])}",
                             [("plan onayı", "primary")])
        sub = f"{r['owner'] or 'sorumlu yok'} · bitti {fmt.day(r['actual_end'])}"
        late = [("geç bitti", "danger")] if r["actual_end"] and r["plan_end"] and r["actual_end"] > r["plan_end"] else []
        return self._row(r["id"], f"#{r['id']}  {r['title']}", sub, [("kapanış onayı", "warning")] + late)

    def _read_all(self):
        with self.ctx.scope() as s:
            tasks.mark_read(s, self.ctx.user)
        self.ctx.data_changed.emit()
