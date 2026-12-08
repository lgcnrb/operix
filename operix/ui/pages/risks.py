# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Risk ve aksiyon (the standard's M12–M14 / P07): the qualitative risk matrix of the open risks (a cell filters the
list), the open risks, the open actions, the decisions waiting, the early warnings and the critical path of the
dependent tasks. Everything comes from services/risks.py (the same as the web) over the tasks the user may see."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel

from ... import fmt
from ...services import risks
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..theme import T
from ..widgets import Card, KpiCard, Segmented, TileRow, button, divider, label

VIEWS = [("risks", "Riskler"), ("actions", "Aksiyonlar"), ("decisions", "Kararlar"), ("warnings", "Erken uyarılar"),
         ("critical", "Kritik yol")]


class RisksPage(Page):
    title = "Risk ve aksiyon"
    subtitle = "Gerçekleşmeden önce riskler, düzeltici / önleyici aksiyonlar, bekleyen kararlar ve kritik yol"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.k = {key: KpiCard(t, ic, tone) for key, t, ic, tone in (
            ("risks", "Açık risk", "alert", "warning"), ("critical", "Kritik risk", "flag", "danger"),
            ("actions_late", "Geciken aksiyon", "clock", "danger"), ("decisions", "Bekleyen karar", "check-square",
                                                                      "warning"),
            ("warnings", "Erken uyarı", "activity", "primary"), ("critical_path", "Kritik yoldaki iş", "trend", "danger"))}
        for key, card in self.k.items():
            view = {"risks": "risks", "critical": "risks", "actions_late": "actions", "decisions": "decisions",
                    "warnings": "warnings", "critical_path": "critical"}[key]
            card.set_clickable(lambda v=view: self.seg.set_current(v))
        self.body.addWidget(TileRow(self.k.values(), min_w=150))
        self.seg = Segmented(VIEWS, "risks")
        self.seg.changed.connect(lambda _: self._fill())
        self.body.addWidget(self.seg)
        row = QHBoxLayout()
        row.setSpacing(14)
        self.m_card = Card("Risk matrisi", "Açık riskler · olasılık × etki · hücreye tıklayınca liste süzülür",
                           icon_name="shield")
        self.b_clear_cell = button("Süzgeci kaldır", "x", variant="ghost")
        self.b_clear_cell.clicked.connect(self._clear_cell)
        self.b_clear_cell.hide()
        self.m_card.actions.addWidget(self.b_clear_cell)
        self.matrix = QGridLayout()
        self.matrix.setSpacing(4)
        self.m_card.body.addLayout(self.matrix)
        self.m_card.body.addStretch(1)
        row.addWidget(self.m_card, 0)                    # as wide as the matrix; the list gets the rest
        card = Card()
        self.table = make_table([""], stretch=[1])
        self.table.doubleClicked.connect(self._open)
        card.body.addWidget(self.table, 1)
        from ..task_dialogs import _detail_box
        self.detail = _detail_box()                     # the chosen row in full: the narrow cells cut long texts
        detail_row = QHBoxLayout()
        detail_row.setSpacing(10)
        detail_row.addWidget(self.detail, 1)
        self.b_open = button("İşi aç", "check-square", variant="primary")
        self.b_open.clicked.connect(self._open)
        self.b_open.hide()
        detail_row.addWidget(self.b_open, 0, Qt.AlignmentFlag.AlignVCenter)
        card.body.addLayout(detail_row)
        self.table.itemSelectionChanged.connect(self._show)
        card.body.addWidget(divider())
        self.note = label("", muted=True, wrap=True)
        card.body.addWidget(self.note)
        row.addWidget(card, 1)
        self.body.addLayout(row, 1)
        self.data: dict = {}
        self.cell: tuple[int, int] | None = None

    def refresh(self):
        super().refresh()
        with self.ctx.scope() as s:
            self.data = d = risks.overview(s, self.ctx.user)
        c = d["counts"]
        self.k["risks"].set(fmt.num(c["risks"]), f"{c['no_action']} riskte önlem yok" if c["no_action"] else
                            "hepsinde önlem var", "warning" if c["no_action"] else "muted")
        self.k["critical"].set(fmt.num(c["critical"]), "kritik seviyede", "danger" if c["critical"] else "success")
        self.k["actions_late"].set(fmt.num(c["actions_late"]), f"{len(d['actions'])} açık aksiyon",
                                   "danger" if c["actions_late"] else "muted")
        self.k["decisions"].set(fmt.num(c["decisions"]), "yönetim kararı bekleniyor", "warning" if c["decisions"]
                                else "muted")
        self.k["warnings"].set(fmt.num(c["warnings"]), "sinyal, kesin gecikme değil", "muted")
        end = d["critical"]["end"]
        self.k["critical_path"].set(fmt.num(c["critical_path"]), f"tahmini bitiş {fmt.day(end)}" if end
                                    else "bağımlı iş yok", "danger" if c["critical_path"] else "muted")
        self._matrix()
        self._fill()

    def _matrix(self):
        while self.matrix.count():
            w = self.matrix.takeAt(0).widget()
            if w:
                w.setParent(None)
        d = self.data
        c = T.c
        self.matrix.addWidget(label("Olasılık \\ Etki", muted=True), 0, 0)
        for j, name in enumerate(d["impact"].values()):
            lb = label(name, muted=True)
            lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.matrix.addWidget(lb, 0, j + 1)
        for i, p in enumerate(range(5, 0, -1)):
            self.matrix.addWidget(label(d["probability"][p], muted=True), i + 1, 0)
            for j in range(5):
                lv = d["levels"][i][j]
                n = d["matrix"][i][j]
                fg, bg = T.tone(risks.LEVEL_TONE[lv])
                box = QLabel(f"{lv}\n{n}" if n else lv)
                box.setAlignment(Qt.AlignmentFlag.AlignCenter)
                box.setMinimumSize(58, 44)
                sel = self.cell == (p, j + 1)
                box.setStyleSheet(f"background:{bg}; color:{fg}; border-radius:6px; font-weight:{700 if n else 400};"
                                  f" border:{'2px solid ' + c['text'] if sel else '1px solid ' + c['border']};")
                box.setToolTip(f"{d['probability'][p]} olasılık · {d['impact'][j + 1]} etki · {n} risk")
                box.setCursor(Qt.CursorShape.PointingHandCursor)
                box.mousePressEvent = lambda _e, pp=p, ii=j + 1: self._pick(pp, ii)
                self.matrix.addWidget(box, i + 1, j + 1)

    def _clear_cell(self):
        self.cell = None
        self.b_clear_cell.hide()
        self._matrix()
        self._fill()

    def _pick(self, p: int, i: int):
        self.cell = None if self.cell == (p, i) else (p, i)
        self.b_clear_cell.setVisible(self.cell is not None)
        self.seg.set_current("risks")
        self._matrix()
        self._fill()

    def _fill(self):
        d, view = self.data, self.seg.current
        if not d:
            return
        self.m_card.setVisible(view == "risks")
        if view == "risks":
            rows = [r for r in d["risks"] if not self.cell or (r["probability"], r["impact"]) == self.cell]
            heads = ["No", "Risk", "İş", "Kategori", "Seviye", "Sorumlu", "Önlem", "Takip", "Durum"]
            data = [[Cell(f"#{r['task_id']}", num=r["task_id"], align="left"), Cell(r["title"], bold=True),
                     r["task_title"], r["category_label"],
                     Cell(r["level"], r["tone"], num=risks.LEVEL_ORDER.get(r["level"], 9)), r["owner"] or "—",
                     r["prevention"] or Cell("önlem yok", "warning"), fmt.day(r["follow_up"]) or "—",
                     r["status_label"]] for r in rows]
            self.note.setText("Seviye nitel matristen gelir (puan değildir). Kritik güvenlik riskinde matris "
                              "beklenmeden İSG prosedürü uygulanır." + (" · Hücre süzgeci açık: tekrar tıklayınca "
                                                                        "kalkar." if self.cell else ""))
        elif view == "actions":
            heads = ["No", "Aksiyon", "İş", "Sorumlu", "Termin", "Durum"]
            rows = d["actions"]
            data = [[Cell(f"#{a['task_id']}", num=a["task_id"], align="left"), Cell(a["text"], bold=True),
                     a["task_title"], a["owner"] or "—",
                     Cell(fmt.day(a["due"]), "danger" if a["late"] else None,
                          num=a["due"].toordinal() if a["due"] else 0, align="left"),
                     Cell(a["status_label"] + (" · doğrulama bekliyor" if a["status"] == "DONE" else ""),
                          "danger" if a["late"] else "warning" if a["status"] == "DONE" else None)] for a in rows]
            self.note.setText("Açık ve doğrulama bekleyen aksiyonlar; termini geçen kırmızı. Yapıldı / doğrulama iş "
                              "kartının 'Risk ve aksiyon' sekmesinden.")
        elif view == "decisions":
            heads = ["No", "Beklenen karar", "İş", "Yetkili", "Hedef", "İsteyen"]
            rows = d["decisions"]
            data = [[Cell(f"#{x['task_id']}", num=x["task_id"], align="left"), Cell(x["question"], bold=True),
                     x["task_title"], x["authority"] or "—",
                     Cell(fmt.day(x["target"]) or "—", "danger" if x["late"] else None), x["username"]] for x in rows]
            self.note.setText("Haftalık toplantıda karar gerektiren işler ayrı gündemdir; hedef tarihi geçen kırmızı.")
        elif view == "warnings":
            heads = ["No", "İş", "Sorumlu", "Sinyal"]
            rows = d["warnings"]
            data = [[Cell(f"#{w['task_id']}", num=w["task_id"], align="left"), w["title"], w["owner"] or "—",
                     Cell(w["text"], "warning")] for w in rows]
            self.note.setText("Erken uyarılar risk sinyalidir, kesin gecikme tahmini değildir.")
        else:
            heads = ["No", "İş", "Sorumlu", "En erken başlangıç", "En erken bitiş", "Bolluk", "Tahmini bitiş",
                     "Termin"]
            rows = d["critical"]["rows"]
            data = [[Cell(f"#{r['id']}", num=r["id"], align="left"), Cell(r["title"], bold=r["critical"]),
                     r["owner"] or "—", Cell(f"+{r['es']} iş günü", num=r["es"]), Cell(f"+{r['ef']} iş günü",
                                                                                       num=r["ef"]),
                     Cell(f"{r['float']} iş günü", "danger" if r["critical"] else None, num=r["float"]),
                     Cell(fmt.day(r["end_date"]), "danger" if r["late"] else None,
                          num=r["end_date"].toordinal(), align="left"), fmt.day(r["deadline"])] for r in rows]
            self.note.setText("Bağımlı açık işler, bugünden itibaren iş günüyle: bolluk = geç başlangıç − erken "
                              "başlangıç; 0 kritik yoldur, eksi değer termine plana göre yetişilemeyeceğini gösterir. "
                              "Tarihler kendiliğinden değiştirilmez.")
        t = self.table
        t.setSortingEnabled(False)
        t.setColumnCount(len(heads))
        t.setHorizontalHeaderLabels(heads)
        from PyQt6.QtWidgets import QHeaderView
        for i in range(len(heads)):
            t.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch if i == 1 else
                                                      QHeaderView.ResizeMode.Interactive)
        t.setProperty("stretch_cols", [1])
        t.setProperty("auto_cols", [i for i in range(len(heads)) if i != 1])
        t.setSortingEnabled(True)
        set_rows(t, data, list(range(len(rows))))           # the row's place: its detail and its task
        self._rows, self._view = rows, view
        if rows:
            t.selectRow(0)
        self._show()

    def _current(self) -> dict | None:
        k = selected_key(self.table)
        rows = getattr(self, "_rows", [])
        return rows[k] if k is not None and 0 <= k < len(rows) else None

    def _show(self):
        """The chosen row in full below the table, with its task."""
        from html import escape
        from ...i18n import t as tr_
        x, v = self._current(), getattr(self, "_view", "")
        self.detail.setVisible(x is not None)
        self.b_open.setVisible(x is not None)
        if x is None:
            return
        e = lambda s: escape(str(s or "—"))
        m = lambda k: f"<span style='color:{T.c['muted']}'>{tr_(k)}:</span> "
        tid = x.get("task_id") or x.get("id")
        task = x.get("task_title") or x.get("title")
        lines = []
        if v == "risks":
            lines = [(f"<b>{e(x['title'])}</b> · {e(tr_(x['category_label']))} · "
                      f"<span style='color:{T.tone(x['tone'])[0]}'><b>{e(tr_(x['level']))}</b></span>"),
                     m("Önlem") + (e(x["prevention"]) if x["prevention"] else e(tr_("önlem yok"))),
                     m("Sorumlu") + e(x["owner"]) + f" · {tr_('takip')} {fmt.day(x['follow_up']) or '—'} · "
                     + e(tr_(x["status_label"]))]
        elif v == "actions":
            lines = [f"<b>{e(x['text'])}</b>", m("Sorumlu") + e(x["owner"]) + f" · {tr_('termin')} "
                     f"{fmt.day(x['due']) or '—'} · " + e(tr_(x["status_label"]))]
        elif v == "decisions":
            lines = [f"<b>{e(x['question'])}</b>", m("Yetkili") + e(x["authority"]) + f" · {tr_('hedef')} "
                     f"{fmt.day(x['target']) or '—'} · {tr_('isteyen')} " + e(x["username"])]
        elif v == "warnings":
            lines = [f"<b>{e(x['text'])}</b>", m("Sorumlu") + e(x["owner"])]
        else:
            lines = [m("Tahmini bitiş") + (fmt.day(x["end_date"]) or "—") + f" · {tr_('termin')} "
                     f"{fmt.day(x['deadline']) or '—'} · {tr_('bolluk')} {x['float']} {tr_('iş günü')}"]
        lines.append(m("İş") + f"#{tid} " + e(task) + f" <span style='color:{T.c['muted']}'>· "
                     f"{tr_('çift tıklayınca iş açılır')}</span>")
        self.detail.setText("<br>".join(lines))

    def _open(self, *_):
        x = self._current()
        tid = x and (x.get("task_id") or x.get("id"))
        if tid:
            from ..task_dialogs import open_card
            open_card(self, tid)                        # over the page, as on the web
