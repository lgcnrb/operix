# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The task card's 'Risk ve aksiyon' tab: the task's risks (qualitative matrix level), actions (CAPA), decisions it
waits for, and its dependencies (what it waits for, what waits for it). Every change goes through services/risks.py."""
from datetime import date, timedelta

from PyQt6.QtWidgets import QHBoxLayout, QMessageBox, QScrollArea, QVBoxLayout, QWidget

from .. import fmt
from ..services import risks
from ..i18n import t as tr_
from .base import Cell, fit_rows, make_table, selected_key, set_rows
from .task_dialogs import (AskDialog, _combo, _detail_box, _Dialog, _html, _line, _OptionalDate, _pydate, _qdate,
                           _text, date_edit)
from .theme import T
from .widgets import button, label


SECTION_HELP = {
    'Riskler': (
        'İşi etkileyebilecek bir olay için Risk ekle seçeneğini kullanın. Seviye, seçtiğiniz olasılık ve etkiden hesaplanır.',
        'Önlem, olayın olasılığını veya etkisini azaltmak içindir. B planı, olay gerçekleşirse ne yapılacağını belirtir. Takip tarihi, riski yeniden değerlendireceğiniz gündür.',
    ),
    'Aksiyonlar': (
        'Yapılacak somut işi, sorumlusunu ve terminini kaydedin. Aksiyonu isterseniz bir riske bağlayabilirsiniz.',
        'İş tamamlanınca Yapıldı ile bildirin. Müdür veya Yönetici (Admin), sonucu kontrol edip Doğrula ile kaydeder. İptal için gerekçe gerekir.',
    ),
    'Kararlar': (
        'Yönetim kararı gerektiren bir konu için Karar talebi açın. Beklenen kararı yazın, gerekiyorsa yetkiliyi ve hedef tarihi belirtin.',
        'Müdür veya Yönetici (Admin), seçili talebe verilen yanıtı Kararı kaydet ile iş geçmişine işler.',
    ),
    'Bağımlılıklar': (
        'Bu iş başka bir işe bağlıysa öncül işi ve bağlantı türünü seçin. Örneğin Bitiş → başlangıç, öncül iş tamamlanınca bu işin başlayabileceğini ifade eder.',
        'Gecikme alanı iki iş arasındaki zaman farkını iş günü olarak gösterir. Bağlantıyı işin yönetim yetkisine sahip kişi düzenler.',
    ),
}


class RiskDialog(_Dialog):
    def __init__(self, parent, users: list[dict], owner_id=None):
        super().__init__(parent, "Risk ekle", "Henüz gerçekleşmemiş olası bir olay. Seviye nitel matristen gelir "
                                              "(puan değildir); kritik riskte yöneticiye hemen bildirim gider.", 560)
        self.title = _line("Risk (örn. Yedek parça tedarikinde gecikme)")
        self.cat = _combo(list(risks.CATEGORIES.items()))
        self.prob = _combo(list(reversed(list(risks.PROBABILITY.items()))), 3)
        self.imp = _combo(list(risks.IMPACT.items()), 3)
        self.level = label("", wrap=True)
        self.why = _text("Gerekçe: neden bu olasılık ve etki (isteğe bağlı)", 56)
        self.owner = _combo([(u["id"], u["name"]) for u in users], owner_id)
        self.prevention = _line("Önleyici aksiyon (örn. İkinci tedarikçiden teklif)")
        self.fallback = _line("Alternatif plan (isteğe bağlı)")
        self.follow = _OptionalDate("Takip tarihi", date.today() + timedelta(days=7), date.today())
        for w, k in ((self.title, "Risk"), (self.cat, "Kategori"), (self.prob, "Olasılık"), (self.imp, "Etki"),
                     (self.level, "Seviye"), (self.why, "Gerekçe"), (self.owner, "Sorumlu"),
                     (self.prevention, "Önlem"), (self.fallback, "Alternatif"), (self.follow, "Takip")):
            self.form.addRow(k, w)
        for box in (self.prob, self.imp):
            box.currentIndexChanged.connect(self._level)
        self._level()
        self.finish("Kaydet")

    def _level(self, *_):
        self.level.setText(risks.level(self.prob.currentData(), self.imp.currentData()) or "—")

    def values(self) -> dict:
        return {"title": self.title.text(), "category": self.cat.currentData(), "probability": self.prob.currentData(),
                "impact": self.imp.currentData(), "rationale": self.why.toPlainText(),
                "owner_id": self.owner.currentData(), "prevention": self.prevention.text(),
                "fallback": self.fallback.text(), "follow_up": self.follow.value()}

    def save(self):
        if len(self.title.text().strip()) < 3:
            return self.fail("Riskin tanımını yazın")
        self.accept()


class RiskStateDialog(_Dialog):
    def __init__(self, parent, r: dict):
        super().__init__(parent, "Riski güncelle", f"{r['title']} · şu an {r['level']}")
        self.status = _combo(list(risks.RISK_STATUS.items()), r["status"])
        self.rprob = _combo([(None, "— kalan risk değerlendirilmedi —"),
                             *reversed(list(risks.PROBABILITY.items()))], r.get("residual_probability"))
        self.rimp = _combo([(None, "—"), *risks.IMPACT.items()], r.get("residual_impact"))
        self.note = _text("Ne oldu / neden (gerçekleşti ve kapatıldı için zorunlu)", 56)
        self.form.addRow("Durum", self.status)
        self.form.addRow("Kalan olasılık", self.rprob)
        self.form.addRow("Kalan etki", self.rimp)
        self.form.addRow("Not", self.note)
        self.finish("Kaydet")

    def save(self):
        if self.status.currentData() in ("OCCURRED", "CLOSED") and len(self.note.toPlainText().strip()) < 3:
            return self.fail("Ne olduğunu kısaca yazın")
        self.accept()


class ActionDialog(_Dialog):
    def __init__(self, parent, users: list[dict], owner_id, risks_: list[dict]):
        super().__init__(parent, "Aksiyon ekle", "Düzeltici / önleyici aksiyon: kim, neyi, ne zamana kadar yapacak. "
                                                 "Yapılınca yönetici doğrular.")
        self.text = _line("Aksiyon (örn. Duruş tarihini üretimle teyit et)")
        self.owner = _combo([(u["id"], u["name"]) for u in users], owner_id)
        self.due = date_edit(date.today() + timedelta(days=3))
        self.due.setMinimumDate(_qdate(date.today()))
        self.risk = _combo([(None, "— bir riske bağlı değil —"), *((r["id"], r["title"]) for r in risks_
                                                                     if r["status"] in ("OPEN", "CONTROLLED"))])
        self.form.addRow("Aksiyon", self.text)
        self.form.addRow("Sorumlu", self.owner)
        self.form.addRow("Termin", self.due)
        self.form.addRow("Risk", self.risk)
        self.finish("Kaydet")

    def save(self):
        if len(self.text.text().strip()) < 3:
            return self.fail("Aksiyonu yazın")
        self.accept()


class DecisionDialog(_Dialog):
    def __init__(self, parent):
        super().__init__(parent, "Karar talebi", "İşin ilerlemesi için beklenen yönetim kararı; yönetici karar verene "
                                                 "kadar açık kalır.")
        self.q = _line("Beklenen karar (örn. Revizyon mu, yeni parça mı?)")
        self.who = _line("Yetkili (örn. Birim yöneticisi, Satın alma)", 120)
        self.target = _OptionalDate("Hedef tarih", date.today() + timedelta(days=3), date.today())
        self.form.addRow("Karar", self.q)
        self.form.addRow("Yetkili", self.who)
        self.form.addRow("Hedef", self.target)
        self.finish("Gönder")

    def save(self):
        if len(self.q.text().strip()) < 3:
            return self.fail("Beklenen kararı yazın")
        self.accept()


class LinkDialog(_Dialog):
    def __init__(self, parent, options: list[tuple[int, str]]):
        super().__init__(parent, "Bağımlılık ekle", "Bu iş, seçilen işe bağlıdır (ön koşul). Döngü oluşturan "
                                                    "bağımlılık eklenmez; tarihler kendiliğinden değişmez.")
        self.before = _combo(options)
        self.kind = _combo(list(risks.LINK_KINDS.items()), "FS")
        self.lag = _line("0", 4)
        self.lag.setText("0")
        self.form.addRow("Ön koşul işi", self.before)
        self.form.addRow("Tür", self.kind)
        self.form.addRow("Gecikme / örtüşme (iş günü)", self.lag)
        self.finish("Ekle")

    def save(self):
        if self.before.currentData() is None:
            return self.fail("Ön koşul işini seçin")
        self.accept()


def _muted(k: str) -> str:
    return f"<span style='color:{T.c['muted']}'>{tr_(k)}:</span> "


class RiskPane(QWidget):
    def __init__(self, card):
        super().__init__()
        self.card = card                               # the TaskDialog: ctx, task_id, _users, _run
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()                         # four lists: they scroll together, each shows a few rows
        scroll.setWidgetResizable(True)
        host = QWidget()
        scroll.setWidget(host)
        outer.addWidget(scroll)
        lay = QVBoxLayout(host)
        lay.setSpacing(6)
        self.empty: dict = {}

        def section(title, heads, stretch, buttons, empty_text, detail=None):
            head = label(title)
            head.setStyleSheet("font-weight:600;")
            lay.addSpacing(4)
            heading = QHBoxLayout()
            heading.setSpacing(6)
            heading.addWidget(head)
            info = button("", "info", variant="ghost", tip="Bu bölüm nasıl kullanılır?")
            info.setAccessibleName(tr_("Bu bölüm nasıl kullanılır?") + " " + tr_(title))
            info.clicked.connect(lambda: self._show_section_help(title))
            heading.addWidget(info)
            heading.addStretch(1)
            lay.addLayout(heading)
            tb = make_table(heads, stretch=[stretch], keep=[0])
            lay.addWidget(tb)                          # as tall as its rows (fit_rows)
            none = label(empty_text, muted=True)       # nothing yet: one line, not an empty table
            lay.addWidget(none)
            self.empty[id(tb)] = none
            if detail:                                 # the chosen row in full: the cells cut long texts
                box = _detail_box()
                lay.addWidget(box)
                tb.itemSelectionChanged.connect(lambda: detail(tb, box))
            row = QHBoxLayout()
            for text, ic, fn in buttons:
                b = button(text, ic)
                b.clicked.connect(fn)
                row.addWidget(b)
            row.addStretch(1)
            lay.addLayout(row)
            return tb, row

        self.risks, self.r_row = section("Riskler", ["Risk", "Kategori", "Olasılık / etki", "Seviye", "Önlem",
                                                     "Takip", "Durum"], 0,
                                         [("Risk ekle", "plus", self.add_risk), ("Güncelle", "edit", self.risk_state)],
                                         "Bu işte kayıtlı risk yok.", self._risk_detail)
        self.acts, self.a_row = section("Aksiyonlar", ["Aksiyon", "Sorumlu", "Termin", "Durum", "Not"], 0,
                                        [("Aksiyon ekle", "plus", self.add_action),
                                         ("Yapıldı", "check", lambda: self.action("DONE")),
                                         ("Doğrula", "check-square", lambda: self.action("VERIFIED")),
                                         ("İptal", "x", lambda: self.action("CANCELLED"))],
                                        "Aksiyon yok.", self._action_detail)
        self.decs, self.d_row = section("Kararlar", ["Beklenen karar", "Yetkili", "Hedef", "Karar"], 0,
                                        [("Karar talebi", "message", self.ask), ("Kararı kaydet", "check", self.decide)],
                                        "Bekleyen ya da verilmiş karar yok.", self._decision_detail)
        self.links, self.l_row = section("Bağımlılıklar", ["İş", "Yön", "Tür", "Gecikme", "Durum"], 0,
                                         [("Bağımlılık ekle", "plus", self.add_link),
                                          ("Kaldır", "trash", self.remove_link)], "Bağlı iş yok.")
        lay.addStretch(1)
        self.data: dict = {}

    def _show_section_help(self, title: str):
        QMessageBox.information(self, tr_(title), "\n\n".join(tr_(line) for line in SECTION_HELP[title]))

    def reload(self):
        c = self.card
        with c.ctx.scope() as s:
            self.data = d = risks.task_data(s, c.ctx.user, c.task_id)
        set_rows(self.risks, [[Cell(r["title"], bold=True), r["category_label"],
                               f"{r['probability_label']} / {r['impact_label']}",
                               Cell(r["level"], r["tone"], num=risks.LEVEL_ORDER.get(r["level"], 9)),
                               r["prevention"] or Cell("önlem yok", "warning"), fmt.day(r["follow_up"]) or "—",
                               r["status_label"] + (f" · kalan {r['residual']}" if r["residual"] else "")]
                              for r in d["risks"]], [r["id"] for r in d["risks"]])
        set_rows(self.acts, [[a["text"], a["owner"] or "—",
                              Cell(fmt.day(a["due"]), "danger" if a["late"] else None, num=a["due"].toordinal()
                                   if a["due"] else 0, align="left"),
                              Cell(a["status_label"], "danger" if a["late"] else "success" if a["status"] == "VERIFIED"
                                   else None), a["done_note"] or ""] for a in d["actions"]],
                 [a["id"] for a in d["actions"]])
        set_rows(self.decs, [[x["question"], x["authority"] or "—",
                              Cell(fmt.day(x["target"]) or "—", "danger" if x["late"] else None),
                              x["decision"] or Cell("bekleniyor", "warning")] for x in d["decisions"]],
                 [x["id"] for x in d["decisions"]])
        rows = [[f"#{p['task_id']} {p['title']}", "bekliyor (ön koşul)", p["kind_label"],
                 f"{p['lag']:+d}" if p["lag"] else "—",
                 Cell("bitmedi" if p["blocking"] else "tamam", "warning" if p["blocking"] else "success")]
                for p in d["before"]] + [[f"#{p['task_id']} {p['title']}", "bunu bekliyor", p["kind_label"],
                                          f"{p['lag']:+d}" if p["lag"] else "—", ""] for p in d["after"]]
        set_rows(self.links, rows, [p["id"] for p in d["before"]] + [p["id"] for p in d["after"]])
        for tb, items in ((self.risks, d["risks"]), (self.acts, d["actions"]), (self.decs, d["decisions"]),
                          (self.links, d["before"] + d["after"])):
            tb.setVisible(bool(items))
            self.empty[id(tb)].setVisible(not items)
            fit_rows(tb, 4)
            if items and not tb.selectedItems():
                tb.selectRow(0)                        # its detail shows at once
        work, manage = d["can"]["work"], d["can"]["manage"]
        for row, on in ((self.r_row, work), (self.a_row, work), (self.d_row, True), (self.l_row, manage)):
            for i in range(row.count()):
                w = row.itemAt(i).widget()
                if w:
                    w.setEnabled(on)

    def _pick(self, tb, items):
        k = selected_key(tb)
        return next((x for x in items if x["id"] == k), None)

    @staticmethod
    def _show(box, lines):
        box.setVisible(bool(lines))
        box.setText("<br>".join(lines))

    def _risk_detail(self, tb, box):
        r = self._pick(tb, self.data.get("risks", []))
        m = _muted
        self._show(box, [] if r is None else [
            (f"<b>{_html(r['title'])}</b> · {_html(tr_(r['category_label']))} · "
             f"{_html(tr_(r['probability_label']))} / {_html(tr_(r['impact_label']))} · "
             f"<span style='color:{T.tone(r['tone'])[0]}'><b>{_html(tr_(r['level']))}</b></span>"),
            m("Önlem") + (_html(r["prevention"]) if r["prevention"] else _html(tr_("önlem yok"))),
            *([m("B planı") + _html(r["fallback"])] if r.get("fallback") else []),
            m("Durum") + _html(tr_(r["status_label"])) + (f" · {tr_('takip')} {fmt.day(r['follow_up'])}"
                                                          if r["follow_up"] else "")])

    def _action_detail(self, tb, box):
        a = self._pick(tb, self.data.get("actions", []))
        m = _muted
        self._show(box, [] if a is None else [
            f"<b>{_html(a['text'])}</b>",
            m("Sorumlu") + _html(a["owner"] or "—") + f" · {tr_('termin')} {fmt.day(a['due']) or '—'} · "
            + _html(tr_(a["status_label"])),
            *([m("Not") + _html(a["done_note"])] if a["done_note"] else [])])

    def _decision_detail(self, tb, box):
        x = self._pick(tb, self.data.get("decisions", []))
        m = _muted
        self._show(box, [] if x is None else [
            f"<b>{_html(x['question'])}</b>",
            m("Yetkili") + _html(x["authority"] or "—") + f" · {tr_('hedef')} {fmt.day(x['target']) or '—'}",
            m("Karar") + (_html(x["decision"]) if x["decision"] else _html(tr_("bekleniyor")))
            + (f" — {_html(x['rationale'])}" if x.get("rationale") else "")])

    def _users(self):
        return self.card._users

    def add_risk(self):
        d = RiskDialog(self, self._users(), self.card.t.get("owner_id"))
        if d.exec():
            self.card._run(lambda s: risks.add_risk(s, self.card.ctx.user, self.card.task_id, **d.values()),
                           "Risk kaydedildi")

    def risk_state(self):
        rid = selected_key(self.risks)
        r = next((x for x in self.data.get("risks", []) if x["id"] == rid), None)
        if r is None:
            return self.card.ctx.fail("Önce bir risk seçin")
        d = RiskStateDialog(self, r)
        if d.exec():
            self.card._run(lambda s: risks.update_risk(
                s, self.card.ctx.user, rid, status=d.status.currentData(),
                residual_probability=d.rprob.currentData(), residual_impact=d.rimp.currentData(),
                note=d.note.toPlainText()), "Risk güncellendi")

    def add_action(self):
        d = ActionDialog(self, self._users(), self.card.t.get("owner_id"), self.data.get("risks", []))
        if d.exec():
            self.card._run(lambda s: risks.add_action(s, self.card.ctx.user, self.card.task_id, d.text.text(),
                                                      d.owner.currentData(), _pydate(d.due.date()),
                                                      d.risk.currentData()), "Aksiyon kaydedildi")

    def action(self, status: str):
        aid = selected_key(self.acts)
        if aid is None:
            return self.card.ctx.fail("Önce bir aksiyon seçin")
        titles = {"DONE": "Aksiyon yapıldı", "VERIFIED": "Aksiyonu doğrula", "CANCELLED": "Aksiyonu iptal et"}
        d = AskDialog(self, titles[status], "", ok_text=titles[status].split()[-1].capitalize(),
                      note_required=status == "CANCELLED",
                      note="İptal nedeni" if status == "CANCELLED" else "Ne yapıldı / kanıt (isteğe bağlı)")
        if d.exec():
            self.card._run(lambda s: risks.set_action(s, self.card.ctx.user, aid, status, d.text),
                           risks.ACTION_STATUS[status])

    def ask(self):
        d = DecisionDialog(self)
        if d.exec():
            self.card._run(lambda s: risks.ask_decision(s, self.card.ctx.user, self.card.task_id, d.q.text(),
                                                        d.who.text(), d.target.value()), "Karar talebi gönderildi")

    def decide(self):
        did = selected_key(self.decs)
        x = next((y for y in self.data.get("decisions", []) if y["id"] == did), None)
        if x is None or x["status"] != "OPEN":
            return self.card.ctx.fail("Önce bekleyen bir karar seçin")
        d = AskDialog(self, "Kararı kaydet", x["question"], ok_text="Kaydet", note_required=True,
                      note="Verilen karar")
        if d.exec():
            self.card._run(lambda s: risks.decide(s, self.card.ctx.user, did, d.text), "Karar kaydedildi")

    def add_link(self):
        from ..services import tasks
        with self.card.ctx.scope() as s:
            rows = tasks.list_tasks(s, self.card.ctx.user, view="open", limit=10 ** 9)
        options = [(r["id"], f"#{r['id']} {r['title']}") for r in rows if r["id"] != self.card.task_id]
        if not options:
            return self.card.ctx.fail("Bağlanacak başka açık iş yok")
        d = LinkDialog(self, options)
        if d.exec():
            self.card._run(lambda s: risks.link(s, self.card.ctx.user, d.before.currentData(), self.card.task_id,
                                                d.kind.currentData(), d.lag.text() or 0), "Bağımlılık eklendi")

    def remove_link(self):
        lid = selected_key(self.links)
        if lid is None:
            return self.card.ctx.fail("Önce bir bağımlılık seçin")
        self.card._run(lambda s: risks.unlink(s, self.card.ctx.user, lid), "Bağımlılık kaldırıldı")
