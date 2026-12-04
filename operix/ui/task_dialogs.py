# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Task windows: the form (new task / proposal / edit plan), the task card (status actions, deadlines, delays and
holds, requests, notes, files, history) and the small event windows (start, update, hold, delay, complete, request…).
Every action goes through services/tasks.py, which checks the permission, the rule and the version again; a refused
action shows the service's message. Each window asks only what its event needs (the standard's §19.1)."""
from datetime import date, timedelta
from html import escape

from PyQt6.QtCore import QDate, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDateEdit, QDialog, QFileDialog, QFormLayout, QFrame,
                             QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QScrollArea,
                             QSlider, QTabWidget, QTextEdit, QVBoxLayout, QWidget)

from .. import fmt
from ..errors import DomainError
from ..i18n import t as tr_
from ..services import departments, picklists, tasks
from .base import Cell, fit_rows, key_at, make_table, selected_key, set_rows
from .pick_combo import PickCombo
from .theme import T
from .widgets import Badge, button, flow_host, label


def _detail_box() -> QLabel:
    """Below a table: the chosen row in full (long texts are cut in the cells)."""
    box = QLabel()
    box.setObjectName("detailBox")
    box.setWordWrap(True)
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    box.hide()
    return box


def _html(text) -> str:
    return escape(str(text or "")).replace("\n", "<br>")


def _choose(table, keys: list):
    """Select the row of the first key (an open request / delay first), so its detail shows at once."""
    table.clearSelection()
    for row in range(table.rowCount()):
        if keys and key_at(table, row) == keys[0]:
            table.selectRow(row)
            return

PRIORITY_TONE = {"LOW": "muted", "NORMAL": "muted", "HIGH": "warning", "CRITICAL": "danger"}


def _qdate(d: date | None) -> QDate:
    d = d or date.today()
    return QDate(d.year, d.month, d.day)


def _pydate(q: QDate) -> date:
    return date(q.year(), q.month(), q.day())


def date_edit(d: date | None = None) -> QDateEdit:
    e = QDateEdit(_qdate(d))
    e.setCalendarPopup(True)
    e.setDisplayFormat("dd.MM.yyyy")
    e.setMinimumHeight(36)
    return e


def _err_label():
    lb = label("", wrap=True)
    lb.setStyleSheet(f"color:{T.c['danger']}; font-weight:600;")
    lb.hide()
    return lb


def _buttons(dlg: QDialog, ok_text: str, ok_icon: str = "check", variant: str = "primary") -> QHBoxLayout:
    row = QHBoxLayout()
    row.addStretch(1)
    c = button("Vazgeç")
    c.clicked.connect(dlg.reject)
    row.addWidget(c)
    ok = button(ok_text, ok_icon, variant=variant)
    ok.setDefault(True)
    ok.clicked.connect(dlg.save)
    row.addWidget(ok)
    return row


def _line(placeholder: str, n: int = 200) -> QLineEdit:
    e = QLineEdit()
    e.setMaxLength(n)
    e.setPlaceholderText(placeholder)
    e.setMinimumHeight(36)
    return e


def _text(placeholder: str, h: int = 72) -> QTextEdit:
    e = QTextEdit()
    e.setAcceptRichText(False)
    e.setFixedHeight(h)
    e.setPlaceholderText(placeholder)
    return e


def _combo(items, current=None) -> QComboBox:
    c = QComboBox()
    c.setMinimumHeight(36)
    for value, text in items:
        c.addItem(text, value)
    if current is not None:
        c.setCurrentIndex(max(0, c.findData(current)))
    return c


class _Dialog(QDialog):
    """Title, a short explanation, a form, the error line and the buttons."""

    def __init__(self, parent, title: str, text: str = "", width: int = 520):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(width)
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(24, 22, 24, 20)
        self.lay.setSpacing(10)
        self.lay.addWidget(label(title, h2=True))
        if text:
            self.lay.addWidget(label(text, muted=True, wrap=True))
        self.form = QFormLayout()
        self.form.setVerticalSpacing(10)
        self.lay.addLayout(self.form)
        self.err = _err_label()

    def finish(self, ok_text: str, variant: str = "primary"):
        self.lay.addWidget(self.err)
        self.lay.addLayout(_buttons(self, ok_text, variant=variant))

    def fail(self, msg: str):
        self.err.setText(msg)
        self.err.show()


class _OptionalDate(QWidget):
    """A date that may be left empty (a check box turns it on)."""

    def __init__(self, text: str, d: date | None = None, minimum: date | None = None):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.on = QCheckBox(text)
        self.date = date_edit(d or date.today() + timedelta(days=2))
        if minimum:
            self.date.setMinimumDate(_qdate(minimum))
        self.on.setChecked(d is not None)
        self.date.setEnabled(d is not None)
        self.on.toggled.connect(self.date.setEnabled)
        row.addWidget(self.on)
        row.addWidget(self.date)
        row.addStretch(1)

    def value(self) -> date | None:
        return _pydate(self.date.date()) if self.on.isChecked() else None


# ------------------------------------------------------------------ new / edit
class TaskFormDialog(QDialog):
    """New task (a manager assigns it; staff propose their own), or the plan of an open task: description, unit,
    owner, priority, line / area, machine, category, plan start and deadline, closing approval. Who opens it is the
    signed-in user: never asked."""

    def __init__(self, ctx, task: dict | None = None, parent=None, preset: dict | None = None):
        super().__init__(parent)
        self.ctx, self.task = ctx, task
        self.task_id = task["id"] if task else None
        self.manager = ctx.can("task_create")
        proposal = not self.manager and not task
        self.setWindowTitle(f"İşi düzenle · #{task['id']}" if task else "Yeni iş" if self.manager else "İş öner")
        self.setMinimumWidth(640)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(self.windowTitle(), h2=True))
        form = QFormLayout()
        form.setVerticalSpacing(10)
        self.title = QLineEdit()
        self.title.setMaxLength(tasks.TITLE_MAX)
        self.title.setPlaceholderText("Kısa ve açık bir iş tanımı (örn. Pres 2 kamera montajı)")
        self.title.setMinimumHeight(36)
        self.desc = QTextEdit()
        self.desc.setPlaceholderText("Kapsam, yapılacaklar, dikkat edilecekler (isteğe bağlı)")
        self.desc.setAcceptRichText(False)
        self.desc.setFixedHeight(84)
        self.dept = QComboBox()
        self.owner = QComboBox()
        self.priority = QComboBox()
        for k, v in tasks.PRIORITY_LABELS.items():
            self.priority.addItem(v, k)
        self.category = PickCombo(ctx, picklists.CATEGORY, none_text="— kategori yok —")
        self.place = PickCombo(ctx, picklists.PLACE, none_text="— hat / bölge yok —")
        self.machine = PickCombo(ctx, picklists.MACHINE, none_text="— makine / ekipman yok —")
        self.start_on = QCheckBox("Başlangıç")
        self.start = date_edit()
        self.end = date_edit()
        self.start_on.toggled.connect(self.start.setEnabled)
        self.approval = QCheckBox("Tamamlanınca onayıma gelsin")
        self.approval.setToolTip("İşaretli değilse sorumlu 'Tamamlandı' dediğinde iş doğrudan kapanır")
        self.reason = QLineEdit()
        self.reason.setPlaceholderText("Termin değiştiyse nedeni (ilk termin geçmişte kalır)")
        self.reason.setMinimumHeight(36)
        for w in (self.dept, self.owner, self.priority):
            w.setMinimumHeight(36)
        with ctx.scope() as s:
            depts = departments.names(s)
            self._users = tasks.assignable_users(s, ctx.user)
        all_dept = ctx.user["role"] == "ADMIN"
        if all_dept:
            self.dept.addItem("— birim yok —", None)
        for did, name in depts:
            if all_dept or did == ctx.user.get("department_id"):
                self.dept.addItem(name, did)
        if not self.dept.count():
            self.dept.addItem("— birim yok —", None)
        self.dept.currentIndexChanged.connect(self._fill_owners)
        self.dept.currentIndexChanged.connect(lambda *_: self.place.set_department(self.dept.currentData()))
        self.place.set_department(self.dept.currentData())
        dates = QHBoxLayout()
        dates.addWidget(self.start_on)
        dates.addWidget(self.start)
        dates.addSpacing(16)
        dates.addWidget(label("Termin"))
        dates.addWidget(self.end)
        dates.addStretch(1)
        form.addRow("İş tanımı", self.title)
        form.addRow("Açıklama", self.desc)
        form.addRow("Birim", self.dept)
        form.addRow("Sorumlu", self.owner)
        form.addRow("Öncelik", self.priority)
        form.addRow("Hat / bölge", self.place)
        form.addRow("Makine / ekipman", self.machine)
        form.addRow("Kategori", self.category)
        form.addRow("Plan", dates)
        if task and task.get("status") != tasks.PROPOSED:
            form.addRow("Neden", self.reason)
        if self.manager:
            form.addRow("Kapanış", self.approval)
        lay.addLayout(form)
        hint = ("Planınız birim yöneticisinin onayına gider; onaylanınca termin ilk termin olarak sabitlenir. "
                "İş bitince kapanışı da onaylanır." if proposal else
                "Termin zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. Sorumluya atandığı bildirilir.")
        lay.addWidget(label(hint, muted=True, wrap=True))
        self.err = _err_label()
        lay.addWidget(self.err)
        lay.addLayout(_buttons(self, "Kaydet" if not proposal else "Onaya gönder"))
        t = task or {}
        preset = preset or {}
        self.title.setText(t.get("title", ""))
        self.desc.setPlainText(t.get("description", ""))
        i = self.dept.findData(t.get("department_id", preset.get("department_id", ctx.user.get("department_id"))))
        self.dept.setCurrentIndex(max(0, i))
        self._fill_owners(keep=t.get("owner_id", preset.get("owner_id", None if self.manager else ctx.user["id"])))
        self.priority.setCurrentIndex(max(0, self.priority.findData(t.get("priority", "NORMAL"))))
        self.category.set_value(t.get("category", ""))
        self.place.set_value(t.get("place", preset.get("place", "")))
        self.machine.set_value(t.get("machine", ""))
        self.start_on.setChecked(bool(t.get("plan_start")) or not task)
        self.start.setEnabled(self.start_on.isChecked())
        self.start.setDate(_qdate(t.get("plan_start")))
        self.end.setDate(_qdate(t.get("plan_end") or date.today()))
        self.approval.setChecked(t.get("needs_approval", True))
        if not self.manager:                           # a proposal: for oneself, in one's own unit
            for w in (self.dept, self.owner):
                w.setEnabled(False)
        self.title.setFocus()

    def _fill_owners(self, *_a, keep=None):
        keep = self.owner.currentData() if keep is None else keep
        did = self.dept.currentData()
        self.owner.blockSignals(True)
        self.owner.clear()
        self.owner.addItem("— sorumlu yok —", None)
        same = [u for u in self._users if did is not None and u["department_id"] == did]
        other = [u for u in self._users if u not in same]
        for u in same:
            self.owner.addItem(u["name"], u["id"])
        if same and other:
            self.owner.insertSeparator(self.owner.count())
        for u in other:
            self.owner.addItem(u["name"], u["id"])
        self.owner.blockSignals(False)
        i = self.owner.findData(keep)
        if i < 0 and keep and self.task:               # a passive owner stays shown on an old task
            self.owner.addItem(self.task.get("owner") or "(pasif)", keep)
            i = self.owner.count() - 1
        self.owner.setCurrentIndex(max(0, i))

    def values(self) -> dict:
        v = {"title": self.title.text(), "description": self.desc.toPlainText(),
             "category": self.category.value(), "place": self.place.value(), "machine": self.machine.value(),
             "priority": self.priority.currentData(),
             "plan_start": _pydate(self.start.date()) if self.start_on.isChecked() else None,
             "plan_end": _pydate(self.end.date())}
        if self.manager:
            v.update(department_id=self.dept.currentData(), owner_id=self.owner.currentData(),
                     needs_approval=self.approval.isChecked())
        return v

    def save(self):
        v = self.values()
        try:
            with self.ctx.scope() as s:
                if self.task_id:
                    self.changed = tasks.update_task(s, self.ctx.user, self.task_id, reason=self.reason.text(),
                                                     version=self.task.get("version"), **v)
                else:
                    self.task_id = tasks.create_task(s, self.ctx.user, **v)
        except DomainError as e:
            self.err.setText(str(e))
            self.err.show()
            return
        self.accept()


# ------------------------------------------------------------------ small questions
class AskDialog(QDialog):
    """One question of a task action: a date, a progress, a note / reason (required or not)."""

    def __init__(self, parent, title: str, text: str, *, ok_text: str, date_label: str = "",
                 default_date: date | None = None, min_date: date | None = None, note: str = "",
                 note_required: bool = False, progress: int | None = None, variant: str = "primary",
                 ahead: bool = False):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(480)
        self.note_required = note_required
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label(title, h2=True))
        if text:
            lay.addWidget(label(text, muted=True, wrap=True))
        form = QFormLayout()
        self.date = None
        if date_label:
            self.date = date_edit(default_date)
            if ahead:                                  # a date to come (a new deadline)
                self.date.setMinimumDate(_qdate(date.today()))
            else:                                      # a date the work happened
                self.date.setMaximumDate(_qdate(date.today()))
            if min_date:
                self.date.setMinimumDate(_qdate(min_date))
            form.addRow(date_label, self.date)
        self.slider = None
        if progress is not None:
            row = QHBoxLayout()
            self.slider = QSlider(Qt.Orientation.Horizontal)
            self.slider.setRange(0, 100)
            self.slider.setSingleStep(5)
            self.slider.setPageStep(10)
            self.slider.setValue(progress)
            val = label(f"%{progress}", h2=True)
            val.setMinimumWidth(56)
            self.slider.valueChanged.connect(lambda v: val.setText(f"%{v}"))
            row.addWidget(self.slider, 1)
            row.addWidget(val)
            form.addRow("İlerleme", row)
        self.note = QTextEdit()
        self.note.setAcceptRichText(False)
        self.note.setFixedHeight(80)
        self.note.setPlaceholderText(note or "Not (isteğe bağlı)")
        if note or note_required:
            form.addRow("Not" if not note_required else "Neden", self.note)
        self.form = form
        lay.addLayout(form)
        self.err = _err_label()
        lay.addWidget(self.err)
        lay.addLayout(_buttons(self, ok_text, variant=variant))

    def save(self):
        if self.note_required and len(self.note.toPlainText().strip()) < 3:
            self.err.setText("Nedenini kısaca yazın")
            self.err.show()
            return
        self.accept()

    @property
    def day(self) -> date | None:
        return _pydate(self.date.date()) if self.date else None

    @property
    def text(self) -> str:
        return self.note.toPlainText().strip()

    @property
    def value(self) -> int:
        return self.slider.value() if self.slider else 0


class _LateBox(QWidget):
    """The reason of a slip (late start, missed follow-up target, missed deadline): a reason code and what happened.
    Shown only when the slip needs it."""

    def __init__(self, hint: str = ""):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 4, 0, 0)
        self.hint = label(hint, wrap=True)
        self.hint.setStyleSheet(f"color:{T.c['danger']}; font-weight:600;")
        lay.addWidget(self.hint)
        form = QFormLayout()
        self.reason = _combo([(k, f"{k} · {v}") for k, v in tasks.DELAY_REASONS.items()])
        self.note = _text("Ne oldu, neden kaydı (zorunlu)", 56)
        form.addRow("Neden", self.reason)
        form.addRow("Açıklama", self.note)
        lay.addLayout(form)

    def value(self) -> dict | None:
        return {"reason": self.reason.currentData(), "note": self.note.toPlainText()} if not self.isHidden() else None

    def problem(self) -> str:
        return "Nedenin açıklamasını yazın" if not self.isHidden() and len(self.note.toPlainText().strip()) < 3 else ""


def _missed_text(t: dict) -> str:
    """What the next update of the task must explain."""
    parts = []
    if t.get("target_missing"):
        parts.append(f"Takip tarihi ({fmt.day(t['follow_up'])}) geçti: nedenini girin")
    if t.get("delay_missing"):
        parts.append(f"Termin ({fmt.day(t['plan_end'])}) geçti: nedenini, sıradaki adımı ve takip tarihini girin")
    return "\n".join(parts)


class StartDialog(AskDialog):
    """Start: the day work began; after the planned start, the reason of the late start."""

    def __init__(self, parent, t: dict):
        super().__init__(parent, "İşi başlat", "İşe başladığınız tarih (bugün veya önce).", ok_text="Başlat",
                         date_label="Başlangıç", default_date=date.today())
        self.plan_start = t.get("plan_start")
        self.late = _LateBox()
        self.layout().insertWidget(self.layout().count() - 2, self.late)
        self.date.dateChanged.connect(self._check)
        self._check()

    def _check(self, *_):
        late = bool(self.plan_start and self.day > self.plan_start)
        self.late.setVisible(late)
        self.late.hint.setText(f"Plan başlangıcı {fmt.day(self.plan_start)} idi: geç başlamanın nedenini girin."
                               if late else "")
        self.adjustSize()

    def save(self):
        if self.late.problem():
            self.err.setText(self.late.problem())
            self.err.show()
            return
        self.accept()


class UpdateDialog(AskDialog):
    """The 'update' event: progress, what was done, the next action and its follow-up date; a missed follow-up
    target or deadline asks for its reason first."""

    def __init__(self, parent, t: dict):
        super().__init__(parent, "Güncelle", "İlerleme, yapılanlar ve sıradaki adım. Not eklerseniz işin notlarına "
                                             "yazılır.", ok_text="Kaydet", progress=t["progress"],
                         note="Ne yapıldı, ne kaldı (isteğe bağlı)")
        self.action = _line("Sıradaki adım (örn. Parça montajı ve test)")
        self.action.setText(t.get("next_action", ""))
        follow = t.get("follow_up")
        self.follow = _OptionalDate("Takip tarihi", follow if follow and follow >= date.today() else
                                    (date.today() + timedelta(days=2) if t.get("target_missing") or
                                     t.get("delay_missing") else follow), date.today())
        self.form.addRow("Sonraki aksiyon", self.action)
        self.form.addRow("Takip", self.follow)
        self.due = bool(t.get("delay_missing"))
        start_late = bool(t.get("status") == tasks.PLANNED and t.get("plan_start")
                          and t["plan_start"] < date.today())
        text = _missed_text(t) or ("Plan başlangıcı geçti: ilerleme girince iş başlar, geç başlamanın nedenini "
                                   "girin." if start_late else "")
        self.late = _LateBox(text)
        self.late.setVisible(bool(text))
        self.layout().insertWidget(self.layout().count() - 2, self.late)

    def save(self):
        msg = self.late.problem()
        if not msg and self.due and (len(self.action.text().strip()) < 3 or not self.follow.value()):
            msg = "Termin geçti: sıradaki adımı ve takip tarihini girin"
        if msg:
            self.err.setText(msg)
            self.err.show()
            return
        self.accept()


class HoldDialog(_Dialog):
    """Hold: the reason, who / what it waits for, the next check."""

    def __init__(self, parent):
        super().__init__(parent, "İşi beklet", "İş ilerleyemiyorsa (parça, servis, başka birim…) bekletin. Termin "
                                               "durmaz; bekleme süresi ayrıca kayıtlı kalır.")
        self.reason = _line("Neden bekliyor (örn. Yedek parça bekleniyor)")
        self.party = _line("Kimi / neyi bekliyor (örn. Tedarikçi, Satın alma)", 120)
        self.follow = _OptionalDate("Takip tarihi", date.today() + timedelta(days=2), date.today())
        self.form.addRow("Neden", self.reason)
        self.form.addRow("Beklenen taraf", self.party)
        self.form.addRow("Takip", self.follow)
        self.finish("Beklet")

    def save(self):
        if len(self.reason.text().strip()) < 3:
            return self.fail("Bekleme nedenini yazın")
        self.accept()


class DelayDialog(_Dialog):
    """A delay record (the standard's §7): reason code, explanation, source, impact, action and who acts, follow-up,
    and optionally a revised deadline (a manager applies it, the person doing the task asks for it)."""

    def __init__(self, parent, ctx, t: dict, users: list[dict]):
        manager = t["can"]["edit"]
        super().__init__(parent, "Gecikme bildir",
                         "Gecikme kendiliğinden görünür; burada nedenini, kaynağını ve ne yapılacağını kaydedersiniz. "
                         + ("Revize termin hemen uygulanır." if manager else
                            "Revize termin yöneticinin onayına talep olarak gider."), 560)
        self.reason = _combo([(k, f"{k} · {v}") for k, v in tasks.DELAY_REASONS.items()])
        self.note = _text("Ne oldu, neden gecikti (zorunlu)")
        self.kind = _combo([("", "— kaynak —"), *tasks.SOURCE_KINDS.items()])
        self.source = _line("Hangi birim / tedarikçi", 120)
        self.impact = _line("Etkisi (örn. Hat 1 planlı duruşa kaydı)")
        self.action = _line("Gecikmeyi gidermek için ne yapılacak (zorunlu)")
        self.owner = _combo([(u["id"], u["name"]) for u in users], t.get("owner_id"))
        self.follow = date_edit(date.today() + timedelta(days=2))
        self.follow.setMinimumDate(_qdate(date.today()))
        self.revised = _OptionalDate("Yeni termin", None, date.today())
        src = QHBoxLayout()
        src.addWidget(self.kind)
        src.addWidget(self.source, 1)
        self.form.addRow("Neden", self.reason)
        self.form.addRow("Açıklama", self.note)
        self.form.addRow("Kaynak", src)
        self.form.addRow("Etki", self.impact)
        self.form.addRow("Aksiyon", self.action)
        self.form.addRow("Aksiyon sorumlusu", self.owner)
        self.form.addRow("Takip tarihi", self.follow)
        self.form.addRow("Revize termin", self.revised)
        self.finish("Kaydet")

    def values(self) -> dict:
        return {"reason": self.reason.currentData(), "note": self.note.toPlainText(), "action": self.action.text(),
                "follow_up": _pydate(self.follow.date()), "source_kind": self.kind.currentData(),
                "source": self.source.text(), "impact": self.impact.text(), "action_owner_id": self.owner.currentData(),
                "revised_due": self.revised.value()}

    def save(self):
        v = self.values()
        if len(v["note"].strip()) < 3:
            return self.fail("Gecikmenin açıklamasını yazın")
        if len(v["action"].strip()) < 3:
            return self.fail("Yapılacak aksiyonu yazın")
        self.accept()


class CompleteDialog(_Dialog):
    """Complete: the real end date, the result (required), permanent / temporary solution, and — when it ends after
    the first deadline without a delay record — the delay reason."""

    def __init__(self, parent, t: dict, direct: bool):
        super().__init__(parent, "İş tamamlandı", ("İş doğrudan kapanır." if direct else
                                                   "İş, birim yöneticisinin onayına gider.") +
                         " Gerçek bitiş tarihi ve yapılan iş zorunludur.", 540)
        self.t = t
        self.date = date_edit(date.today())
        self.date.setMaximumDate(_qdate(date.today()))
        if t.get("actual_start"):
            self.date.setMinimumDate(_qdate(t["actual_start"]))
        self.result = _text("Yapılan iş, sonuç (zorunlu)", 80)
        self.solution = _combo([("", "— çözüm türü —"), *tasks.SOLUTION_LABELS.items()])
        self.reason = _combo([(k, f"{k} · {v}") for k, v in tasks.DELAY_REASONS.items()])
        self.why = _text("Neden geç bitti (zorunlu)", 56)
        self.form.addRow("Bitiş tarihi", self.date)
        self.form.addRow("Sonuç", self.result)
        self.form.addRow("Çözüm", self.solution)
        self.late_hint = label("", wrap=True)
        self.late_hint.setStyleSheet(f"color:{T.c['danger']}; font-weight:600;")
        self.lay.addWidget(self.late_hint)
        self.late_form = QFormLayout()
        self.late_form.addRow("Gecikme nedeni", self.reason)
        self.late_form.addRow("Açıklama", self.why)
        self.late_box = QWidget()
        self.late_box.setLayout(self.late_form)
        self.lay.addWidget(self.late_box)
        self.date.dateChanged.connect(self._late)
        self.finish("Tamamlandı")
        self._late()

    def needs_reason(self) -> bool:
        first = self.t.get("first_due") or self.t.get("plan_end")
        return bool(first and _pydate(self.date.date()) > first
                    and not any(d.get("stage", "DUE") in tasks.DEADLINE_STAGES for d in self.t.get("delays", [])))

    def _late(self, *_):
        late = self.needs_reason()
        self.late_box.setVisible(late)
        self.late_hint.setVisible(late)
        first = self.t.get("first_due") or self.t.get("plan_end")
        self.late_hint.setText(f"İş ilk terminden ({fmt.day(first)}) sonra bitiyor: gecikme nedenini girin."
                               if late else "")

    def values(self) -> dict:
        v = {"on": _pydate(self.date.date()), "result": self.result.toPlainText(),
             "solution": self.solution.currentData()}
        if self.needs_reason():
            v["delay"] = {"reason": self.reason.currentData(), "note": self.why.toPlainText()}
        return v

    def save(self):
        v = self.values()
        if len(v["result"].strip()) < 3:
            return self.fail("Yapılan işi / sonucu yazın")
        if "delay" in v and len(v["delay"]["note"].strip()) < 3:
            return self.fail("Gecikmenin nedenini yazın")
        self.accept()


class RequestDialog(_Dialog):
    """Ask the manager (the standard's P08): a new deadline, a transfer, support, a priority change, a spare part, a
    technical service, a production stop or cancelling. Until the decision the task stays as it is."""

    def __init__(self, parent, t: dict, users: list[dict]):
        super().__init__(parent, "Talep", "Birim yöneticisi karar verir; karar verilene kadar iş olduğu gibi kalır. "
                                          "Parça, servis ve duruş talepleri onaylanınca yöneticiye aksiyon açılır.")
        self.kind = _combo(list(tasks.REQUEST_LABELS.items()))
        self.due = date_edit((t.get("plan_end") or date.today()) + timedelta(days=7))
        self.due.setMinimumDate(_qdate(date.today()))
        self.owner = _combo([(u["id"], u["name"]) for u in users if u["id"] != t.get("owner_id")])
        self.prio = _combo([(k, v) for k, v in tasks.PRIORITY_LABELS.items() if k != t.get("priority")])
        self.what = _line("Ne gerekiyor (örn. 6205 rulman, 2 adet)", 40)
        self.reason = _text("Gerekçe (zorunlu)")
        self.form.addRow("Talep", self.kind)
        self.form.addRow("Tarih", self.due)
        self.form.addRow("Kişi", self.owner)
        self.form.addRow("Yeni öncelik", self.prio)
        self.form.addRow("Ne gerekiyor", self.what)
        self.form.addRow("Gerekçe", self.reason)
        self.kind.currentIndexChanged.connect(self._kind)
        self.finish("Gönder")
        self._kind()

    def _kind(self, *_):
        k = self.kind.currentData()
        for w, on in ((self.due, k in ("DUE", "STOP")), (self.owner, k in ("TRANSFER", "SUPPORT")),
                      (self.prio, k == "PRIORITY"), (self.what, k in ("PART", "SERVICE"))):
            w.setVisible(on)
            self.form.labelForField(w).setVisible(on)

    def save(self):
        k = self.kind.currentData()
        if k in ("PART", "SERVICE") and len(self.what.text().strip()) < 2:
            return self.fail("Ne gerektiğini kısaca yazın")
        if len(self.reason.toPlainText().strip()) < 3:
            return self.fail("Talebin gerekçesini yazın")
        self.accept()

    def values(self) -> tuple[str, str, str]:
        k = self.kind.currentData()
        value = (_pydate(self.due.date()).isoformat() if k in ("DUE", "STOP") else
                 str(self.owner.currentData()) if k in ("TRANSFER", "SUPPORT") else
                 self.prio.currentData() if k == "PRIORITY" else self.what.text() if k in ("PART", "SERVICE") else "")
        return k, value, self.reason.toPlainText()


class SupportDialog(_Dialog):
    """Support staff of a task: they see it, write notes and attach files; the task stays the owner's."""

    def __init__(self, parent, ctx, t: dict, users: list[dict]):
        super().__init__(parent, "Destek personeli", "Destek verenler işi görür, not ve dosya ekler; iş sorumlusunun "
                                                     "kalır, destek verenin iş sayısına eklenmez.")
        self.ctx, self.t = ctx, t
        self.current = make_table(["Destek veren"], stretch=[0])
        self.current.setMinimumHeight(140)
        self.lay.addWidget(self.current)
        row = QHBoxLayout()
        taken = {s["id"] for s in t.get("supporters", [])} | {t.get("owner_id")}
        self.pick = _combo([(u["id"], u["name"]) for u in users if u["id"] not in taken])
        add = button("Ekle", "plus", variant="primary")
        add.clicked.connect(self.add)
        rem = button("Çıkar", "x")
        rem.clicked.connect(self.remove)
        row.addWidget(self.pick, 1)
        row.addWidget(add)
        row.addWidget(rem)
        self.lay.addLayout(row)
        self.lay.addWidget(self.err)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        self.lay.addWidget(close, 0, Qt.AlignmentFlag.AlignRight)
        self.changed = False
        self._fill()

    def _fill(self):
        set_rows(self.current, [[x["name"]] for x in self.t.get("supporters", [])],
                 [x["id"] for x in self.t.get("supporters", [])])

    def _run(self, fn):
        try:
            with self.ctx.scope() as s:
                fn(s)
                self.t = tasks.get_task(s, self.ctx.user, self.t["id"])
        except DomainError as e:
            return self.fail(str(e))
        self.changed = True
        self.err.hide()
        self._fill()

    def add(self):
        if self.pick.currentData() is None:
            return self.fail("Destek verecek kişiyi seçin")
        self._run(lambda s: tasks.add_supporter(s, self.ctx.user, self.t["id"], self.pick.currentData()))

    def remove(self):
        uid = selected_key(self.current)
        if uid is None:
            return self.fail("Önce listeden birini seçin")
        self._run(lambda s: tasks.remove_supporter(s, self.ctx.user, self.t["id"], uid))

    def save(self):
        if len(self.reason.toPlainText().strip()) < 3:
            return self.fail("Talebin gerekçesini yazın")
        self.accept()


# ------------------------------------------------------------------ the task card
class TaskDialog(QDialog):
    """Everything about one task, with the buttons of what the user may do now."""

    def __init__(self, ctx, task_id: int, parent=None):
        super().__init__(parent)
        self.ctx, self.task_id = ctx, task_id
        self.changed = False
        self.t: dict = {}
        self.setMinimumSize(900, 620)
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        room = screen.availableGeometry() if screen else None
        self.resize(min(1240, room.width() - 80) if room else 1240, min(880, room.height() - 60) if room else 880)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 18)
        lay.setSpacing(12)
        head = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        self.h = label("", h2=True)
        self.h.setWordWrap(True)
        self.sub = label("", muted=True, wrap=True)
        col.addWidget(self.h)
        col.addWidget(self.sub)
        head.addLayout(col, 1)
        self.badges = QHBoxLayout()
        head.addLayout(self.badges)
        lay.addLayout(head)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setFixedHeight(10)
        self.progress.setTextVisible(False)
        lay.addWidget(self.progress)
        # body: the facts in a side panel (grouped, scrolls on its own), the alert and the tabs at full height
        body = QHBoxLayout()
        body.setSpacing(16)
        side = QScrollArea()
        side.setObjectName("factPanel")
        side.setWidgetResizable(True)
        side.setFrameShape(QFrame.Shape.NoFrame)
        side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side.setFixedWidth(300)
        host = QWidget()
        host.setObjectName("factHost")
        self.info = QVBoxLayout(host)
        self.info.setContentsMargins(14, 12, 14, 12)
        self.info.setSpacing(4)
        side.setWidget(host)
        body.addWidget(side)
        right = QVBoxLayout()
        right.setSpacing(10)
        self.alert = label("", wrap=True)
        right.addWidget(self.alert)
        self.tabs = QTabWidget()
        right.addWidget(self.tabs, 1)
        body.addLayout(right, 1)
        lay.addLayout(body, 1)
        # description and result
        self.desc = QTextEdit()
        self.desc.setReadOnly(True)
        self.tabs.addTab(self.desc, "Açıklama")
        # notes
        notes = QWidget()
        nl = QVBoxLayout(notes)
        self.notes = QListWidget()
        self.notes.setWordWrap(True)
        self.notes.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        nl.addWidget(self.notes, 1)
        add = QHBoxLayout()
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText("Not yazın: ilerleme, sorun… (Enter ile ekle)")
        self.note_edit.setMinimumHeight(36)
        self.note_edit.returnPressed.connect(self.add_note)
        self.note_btn = button("Ekle", "message")
        self.note_btn.clicked.connect(self.add_note)
        add.addWidget(self.note_edit, 1)
        add.addWidget(self.note_btn)
        nl.addLayout(add)
        self.tabs.addTab(notes, "Notlar")
        # delays and holds
        self.delays = make_table(["Zaman", "Neden", "Açıklama", "Kaynak", "Aksiyon", "Takip", "Durum"],
                                 stretch=[2], keep=[0])
        self.holds = make_table(["Başladı", "Tür", "Neden", "Beklenen", "Bitti", "İş günü"], stretch=[2], keep=[0])
        dw = QWidget()
        dl = QVBoxLayout(dw)
        dl.setSpacing(8)
        sub = lambda text: (lambda w: (w.setStyleSheet("font-weight:600;"), w)[1])(label(text))
        dl.addWidget(sub("Gecikme kayıtları"))
        self.no_delays = label("Gecikme kaydı yok.", muted=True)
        dl.addWidget(self.no_delays)
        dl.addWidget(self.delays)                        # as tall as its rows (_fit_rows), the detail below
        self.delay_detail = _detail_box()               # the chosen record in full: the table cuts long texts
        dl.addWidget(self.delay_detail)
        self.delays.itemSelectionChanged.connect(self._show_delay)
        dl.addSpacing(8)
        self.holds_lbl = sub("Bekleme ve askı dönemleri")
        dl.addWidget(self.holds_lbl)
        dl.addWidget(self.holds)
        self.hold_detail = _detail_box()                # the chosen period in full: its reason is not cut
        dl.addWidget(self.hold_detail)
        self.holds.itemSelectionChanged.connect(self._show_hold)
        dl.addStretch(1)
        dscroll = QScrollArea()                          # a short window: the tab scrolls, nothing overlaps
        dscroll.setWidgetResizable(True)
        dscroll.setFrameShape(QFrame.Shape.NoFrame)
        dscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        dscroll.setWidget(dw)
        self.tabs.addTab(dscroll, "Gecikme ve bekleme")
        # requests
        rw = QWidget()
        rl = QVBoxLayout(rw)
        self.reqs = make_table(["Zaman", "Talep", "Değer", "Gerekçe", "İsteyen", "Durum", "Karar"], stretch=[3],
                               keep=[0])
        self.reqs.setMinimumHeight(100)
        rl.addWidget(self.reqs, 1)
        self.req_detail = _detail_box()                 # the chosen request in full: the reason is not cut
        rl.addWidget(self.req_detail)
        self.reqs.itemSelectionChanged.connect(self._show_req)
        rrow = QHBoxLayout()
        self.r_ok = button("Onayla", "check", variant="primary")
        self.r_ok.clicked.connect(lambda: self.decide(True))
        self.r_no = button("Reddet", "x")
        self.r_no.clicked.connect(lambda: self.decide(False))
        rrow.addWidget(self.r_ok)
        rrow.addWidget(self.r_no)
        rrow.addStretch(1)
        rl.addLayout(rrow)
        self.tabs.addTab(rw, "Talepler")
        # files
        files = QWidget()
        fl = QVBoxLayout(files)
        self.files = make_table(["Dosya", "Boyut", "Ekleyen", "Zaman"], stretch=[0], keep=[3])
        self.files.doubleClicked.connect(lambda _: self.open_file())
        fl.addWidget(self.files, 1)
        self.preview = QLabel()                        # the chosen picture, without leaving the card
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setObjectName("detailBox")
        self.preview.hide()
        fl.addWidget(self.preview, 2)
        self.files.itemSelectionChanged.connect(self._show_file)
        frow = QHBoxLayout()
        self.f_add = button("Dosya / fotoğraf ekle", "paperclip")
        self.f_add.clicked.connect(self.add_file)
        self.f_open = button("Aç", "file")
        self.f_open.clicked.connect(self.open_file)
        self.f_remove = button("Kaldır", "trash", variant="danger")
        self.f_remove.clicked.connect(self.remove_file)
        for b in (self.f_add, self.f_open, self.f_remove):
            frow.addWidget(b)
        frow.addStretch(1)
        fl.addLayout(frow)
        self.tabs.addTab(files, "Dosyalar")
        # history
        self.hist = make_table(["Zaman", "Kullanıcı", "Değişiklik", "Eski", "Yeni"], stretch=[4], keep=[0],
                               sort=(0, Qt.SortOrder.DescendingOrder))
        self.tabs.addTab(self.hist, "Geçmiş")
        from .risk_pane import RiskPane                 # risks, actions, decisions, dependencies (before the history)
        self.risk_pane = RiskPane(self)
        self.tabs.insertTab(5, self.risk_pane, "Risk ve aksiyon")
        # actions: they wrap onto a second line in a narrow window
        bottom = QHBoxLayout()
        self.act_host = flow_host(8)
        self.act_row = self.act_host.layout()
        bottom.addWidget(self.act_host, 1)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        bottom.addWidget(close, 0, Qt.AlignmentFlag.AlignBottom)
        lay.addLayout(bottom)
        self.reload()

    # ---- data ----
    def reload(self):
        with self.ctx.scope() as s:
            self.t = tasks.get_task(s, self.ctx.user, self.task_id)
            tasks.mark_read(s, self.ctx.user, [n["id"] for n in tasks.notifications(s, self.ctx.user, True, 500)
                                               if n["task_id"] == self.task_id])
            self._users = tasks.assignable_users(s, self.ctx.user, self.t["department_id"])
        t = self.t
        self.setWindowTitle(f"İş kartı · #{t['id']}")
        self.h.setText(f"#{t['id']}  {escape(t['title'])}")
        self.sub.setText(" · ".join(x for x in (t["department"], t["place"], t["machine"], t["category"],
                                                f"açan {t['created_by']} · {fmt.stamp(t['created_at'])}") if x))
        while self.badges.count():
            w = self.badges.takeAt(0).widget()
            if w:
                w.setParent(None)
        if t["priority"] != "NORMAL":
            self.badges.addWidget(Badge(t["priority_label"], PRIORITY_TONE[t["priority"]]))
        if t["overdue"] and t["status_name"] != t["status_label"]:
            self.badges.addWidget(Badge(t["status_name"], "warning" if t["status"] in (tasks.ON_HOLD,
                                                                                         tasks.SUSPENDED) else "muted"))
        self.badges.addWidget(Badge(t["status_label"], t["tone"]))
        self.progress.setValue(t["progress"])
        self.progress.setToolTip(f"İlerleme %{t['progress']}")
        fg = T.tone("danger" if t["overdue"] else "success" if t["status"] == tasks.DONE else "primary")[0]
        self.progress.setStyleSheet(f"QProgressBar::chunk {{ background:{fg}; border-radius:4px; }}")
        self._fill_info(t)
        text = t["description"] or "Açıklama yok."
        if t["result"]:
            text += f"\n\nSonuç{' (' + t['solution_label'] + ')' if t['solution_label'] else ''}:\n{t['result']}"
        if t["quality_note"]:
            text += f"\n\nVeri kalitesi: {t['quality_note']}"
        self.desc.setPlainText(text)
        self.notes.clear()
        for c in t["comments"]:
            QListWidgetItem(f"{fmt.stamp(c['ts'])} · {c['username']}\n{c['text']}", self.notes)
        if not t["comments"]:
            QListWidgetItem("Henüz not yok.", self.notes)
        self.tabs.setTabText(1, f"Notlar ({len(t['comments'])})")
        set_rows(self.delays, [[Cell(fmt.stamp(x["ts"]), num=x["ts"].timestamp(), align="left"),
                                f"{x['stage_label']} · {x['reason']} {x['reason_label']}", x["note"],
                                " · ".join(y for y in (x["source_kind_label"], x["source"]) if y),
                                " · ".join(y for y in (x["action"], x["action_owner"]) if y), fmt.day(x["follow_up"]),
                                Cell("kayıtlı" if x["stage"] in ("START", "TARGET") else "çözüldü" if
                                     x["resolved_at"] else "açık", "muted" if x["resolved_at"] else "warning")]
                                for x in t["delays"]], [x["id"] for x in t["delays"]])
        _choose(self.delays, [x["id"] for x in t["delays"] if not x["resolved_at"]] or [x["id"] for x in t["delays"]])
        self._show_delay()
        set_rows(self.holds, [[Cell(fmt.stamp(h["started_at"]), num=h["started_at"].timestamp(), align="left"),
                               h["label"], h["reason"], h["party"],
                               fmt.stamp(h["ended_at"]) or Cell("sürüyor", "warning"), h["days"]]
                              for h in t["holds"]], [h["id"] for h in t["holds"]])
        self.holds_lbl.setVisible(bool(t["holds"]))
        self.holds.setVisible(bool(t["holds"]))
        self.delays.setVisible(bool(t["delays"]))
        self.no_delays.setVisible(not t["delays"])
        fit_rows(self.delays)
        fit_rows(self.holds, 4)
        _choose(self.holds, [h["id"] for h in t["holds"] if not h["ended_at"]] or [h["id"] for h in t["holds"]])
        self._show_hold()
        self.tabs.setTabText(2, f"Gecikme ve bekleme ({len(t['delays']) + len(t['holds'])})")
        set_rows(self.reqs, [[Cell(fmt.stamp(r["ts"]), num=r["ts"].timestamp(), align="left"), r["label"],
                              r["shown"], r["reason"], r.get("requester") or r["username"],
                              Cell({"OPEN": "karar bekliyor", "APPROVED": "onaylandı", "REJECTED": "reddedildi"}[
                                  r["status"]], {"OPEN": "warning", "APPROVED": "success"}.get(r["status"], "muted")),
                              " · ".join(y for y in (r.get("decider") or r["decided_by"], r["decision_note"]) if y)]
                             for r in t["requests"]], [r["id"] for r in t["requests"]])
        _choose(self.reqs, [r["id"] for r in t["requests"] if r["status"] == "OPEN"] or [r["id"] for r in t["requests"]])
        self._show_req()
        open_reqs = [r for r in t["requests"] if r["status"] == "OPEN"]
        self.tabs.setTabText(3, f"Talepler ({len(open_reqs)} açık)" if open_reqs else f"Talepler ({len(t['requests'])})")
        for b in (self.r_ok, self.r_no):
            b.setVisible(bool(open_reqs) and t["can"]["edit"])
        live = [f for f in t["files"] if not f["removed"]]
        set_rows(self.files, [[Cell(f["name"] + (" (kaldırıldı)" if f["removed"] else ""),
                                    "muted" if f["removed"] else None),
                               Cell(f"{f['size'] / 1024:,.0f} KB".replace(",", "."), num=f["size"]),
                               f["username"], Cell(fmt.stamp(f["ts"]), num=f["ts"].timestamp(), align="left")]
                              for f in t["files"]], [f["id"] for f in t["files"]])
        _choose(self.files, [f["id"] for f in live if f["name"].lower().endswith(self.IMAGES)])   # a picture: seen
        self._show_file()
        self.tabs.setTabText(4, f"Dosyalar ({len(live)})")
        set_rows(self.hist, [[Cell(fmt.stamp(h["ts"]), num=h["ts"].timestamp(), align="left"), h["username"],
                              h["label"], h["old"], h["new"]] for h in t["history"]])
        can = t["can"]
        self.note_edit.setEnabled(can["comment"])
        self.note_btn.setEnabled(can["comment"])
        self.f_add.setEnabled(can["attach"])
        self.f_remove.setEnabled(can["attach"] or can["edit"])
        self._fill_actions(can)
        self.risk_pane.reload()
        rd = self.risk_pane.data
        open_risks = sum(r["status"] in ("OPEN", "CONTROLLED") for r in rd["risks"])
        open_acts = sum(a["status"] == "OPEN" for a in rd["actions"])
        self.tabs.setTabText(5, f"Risk ve aksiyon ({open_risks + open_acts})" if open_risks + open_acts
                             else "Risk ve aksiyon")

    def _fill_info(self, t: dict):
        while self.info.count():
            w = self.info.takeAt(0).widget()
            if w:
                w.setParent(None)
        dash = "—"
        due = fmt.day(t["plan_end"]) or dash
        if t["revisions"]:
            due += f"  ({t['revisions']} revizyon)"
        late = (f"{t['late_first']} iş günü" if t["late_first"] else "yok")
        groups = [
            ("Kişiler", [("Sorumlu", t["owner"] or "atanmadı"), ("Açan", t["requester"] or dash),
                         ("Destek", ", ".join(x["name"] for x in t.get("supporters", [])) or dash),
                         ("Onaylayan", f"{t['approved_by']} · {fmt.stamp(t['approved_at'])}" if t["approved_by"]
                          else dash)]),
            ("Tarihler", [("İlk termin", fmt.day(t["first_due"]) or dash), ("Güncel termin", due),
                          ("Plan başlangıç", fmt.day(t["plan_start"]) or dash),
                          ("Gerçek başlangıç", fmt.day(t["actual_start"]) or (dash if t["status"] in (
                              tasks.PROPOSED, tasks.PLANNED) else "bilinmiyor")),
                          ("Gerçek bitiş", fmt.day(t["actual_end"]) or dash)]),
            ("Süreler", [("Plan süresi", fmt.days(t["plan_days"]) or dash),
                         ("Gerçek süre", fmt.days(t["actual_days"]) or dash),
                         ("Gecikme (ilk termine göre)", late),
                         ("Sapma", (f"{t['variance_days']:+d} iş günü" if t["variance_days"] is not None else dash)),
                         ("İlerleme", f"%{t['progress']}")]),
            ("Takip", [("Sonraki aksiyon", t["next_action"] or dash), ("Takip tarihi", fmt.day(t["follow_up"]) or dash),
                       ("Kapanış onayı", "gerekli" if t["needs_approval"] else "gerekmez")]),
        ]
        long_ = {"Sonraki aksiyon", "Destek", "Onaylayan"}             # long texts: under their name, wrapped
        for g, (title, cells) in enumerate(groups):
            head = label(title, muted=True)
            head.setStyleSheet(f"font-size:11px; font-weight:700; color:{T.c['muted']};"
                               f" padding-top:{10 if g else 0}px;")
            self.info.addWidget(head)
            for k, v in cells:
                red = (k.startswith("Gecikme") and t["late_first"]) or (k == "Takip tarihi" and t["follow_up_late"])
                vl = label(v, wrap=k in long_ and v != dash)
                vl.setStyleSheet(f"font-weight:{700 if red else 600};" + (f" color:{T.c['danger']};" if red else ""))
                vl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                kl = label(k, muted=True)
                if k in long_ and v != dash:
                    self.info.addWidget(kl)
                    self.info.addWidget(vl)
                    continue
                row = QHBoxLayout()
                row.setSpacing(8)
                row.addWidget(kl, 1)
                vl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                row.addWidget(vl)
                w = QWidget()
                w.setLayout(row)
                row.setContentsMargins(0, 2, 0, 2)
                self.info.addWidget(w)
        self.info.addStretch(1)
        msg, tone = "", None
        if t["overdue"]:
            msg, tone = ((f"⛔ Termin {t['late_days']} iş günü önce geçti; iş hâlâ bitmedi." if t["late_days"] else
                          "⛔ Termin geçti; iş hâlâ bitmedi."), "danger")
            if t["delay_missing"]:
                msg += " Gecikme nedeni ve aksiyonu girilmedi — 'Gecikme bildir' ile kaydedin."
        elif t["status"] == tasks.PROPOSED:
            msg, tone = "Bu iş önerildi; birim yöneticisinin plan onayını bekliyor.", "warning"
        elif t["status"] in (tasks.ON_HOLD, tasks.SUSPENDED):
            h = next((x for x in t["holds"] if not x["ended_at"]), None)
            msg, tone = (f"{t['status_name']}: {h['reason'] if h else ''}" +
                         (f" · bekleniyor: {h['party']}" if h and h["party"] else "")), "warning"
        elif t["status"] == tasks.WAITING:
            msg, tone = "✔ Sorumlu işi tamamladı; birim yöneticisinin onayını bekliyor.", "warning"
        elif t["status"] == tasks.CANCELLED:
            msg, tone = f"İptal nedeni: {t['cancel_reason']}", "muted"
        elif t["follow_up_late"]:
            msg, tone = f"Takip tarihi ({fmt.day(t['follow_up'])}) geçti; durumu güncelleyin.", "warning"
        elif t["due_soon"]:
            msg, tone = ("Bugün bitmeli." if t["days_left"] == 0 else
                         f"Termine {t['days_left']} iş günü kaldı."), "warning"
        self.alert.setVisible(bool(msg))
        if msg:
            fg, bg = T.tone(tone)
            self.alert.setText(msg)
            self.alert.setStyleSheet(f"background:{bg}; color:{T.c['text']}; border-left:4px solid {fg}; "
                                     f"border-radius:6px; padding:8px 12px; font-weight:600;")

    def _fill_actions(self, can: dict):
        while self.act_row.count():
            item = self.act_row.takeAt(0)
            w = item.widget() if item else None
            if w:
                w.setParent(None)
        proposal = self.t["status"] == tasks.PROPOSED
        spec = [("approve_plan", "Planı onayla", "check-square", "primary", self.approve_plan),
                ("edit", "Düzenle", "edit", "", self.edit), ("start", "Başlat", "play", "", self.start),
                ("progress", "Güncelle", "activity", "", self.update),
                ("hold", "Beklet", "clock", "", self.hold), ("resume", "Devam ettir", "play", "", self.resume),
                ("delay", "Gecikme bildir", "alert", "", self.delay), ("request", "Talep", "message", "", self.request),
                ("support", "Destek personeli", "users", "", self.support),
                ("complete", "Tamamlandı", "check", "primary", self.complete),
                ("approve", "Onayla", "check-square", "primary", self.approve),
                ("return", "Geri gönder", "rotate-ccw", "", self.send_back),
                ("suspend", "Askıya al", "lock", "", self.suspend),
                ("reopen", "Yeniden aç", "refresh", "", self.reopen),
                ("cancel", "Reddet" if proposal else "İptal et", "x", "danger", self.cancel)]
        for key, text, ic, variant, fn in spec:
            if can.get(key):
                b = button(text, ic, variant=variant)
                b.clicked.connect(fn)
                self.act_row.addWidget(b)

    def _run(self, fn, ok: str) -> bool:
        try:
            with self.ctx.scope() as s:
                fn(s)
        except DomainError as e:
            self.ctx.fail(str(e))
            self.reload()                       # e.g. someone else changed it: show the latest state
            return False
        self.changed = True
        self.ctx.ok(ok)
        self.ctx.data_changed.emit()
        self.reload()
        return True

    @property
    def v(self) -> int:
        return self.t["version"]

    # ---- actions ----
    def edit(self):
        dlg = TaskFormDialog(self.ctx, self.t, self)
        if dlg.exec():
            self.changed = True
            self.ctx.ok("İş güncellendi: " + (", ".join(getattr(dlg, "changed", [])) or "değişiklik yok"))
            self.ctx.data_changed.emit()
            self.reload()

    def approve_plan(self):
        d = AskDialog(self, "Planı onayla", "İş planlanmış iş olur; termin ilk termin olarak sabitlenir.",
                      ok_text="Onayla", note="Not (isteğe bağlı)")
        if d.exec():
            self._run(lambda s: tasks.approve_plan(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "Plan onaylandı")

    def start(self):
        d = StartDialog(self, self.t)
        if d.exec():
            self._run(lambda s: tasks.start_task(s, self.ctx.user, self.task_id, d.day, version=self.v,
                                                 late=d.late.value()), "İş başlatıldı")

    def update(self):
        d = UpdateDialog(self, self.t)
        if d.exec():
            self._run(lambda s: tasks.set_progress(s, self.ctx.user, self.task_id, d.value, d.text,
                                                   next_action=d.action.text(), follow_up=d.follow.value(),
                                                   version=self.v, late=d.late.value()), f"Güncellendi · %{d.value}")

    set_progress = update                              # the older name

    def hold(self):
        d = HoldDialog(self)
        if d.exec():
            self._run(lambda s: tasks.hold_task(s, self.ctx.user, self.task_id, d.reason.text(), d.party.text(),
                                                d.follow.value(), version=self.v), "İş beklemeye alındı")

    def resume(self):
        d = AskDialog(self, "Devam ettir", "İş yeniden 'Devam ediyor' olur; bekleme dönemi kapanır.",
                      ok_text="Devam ettir", note_required=True, note="Engel nasıl çözüldü")
        if d.exec():
            self._run(lambda s: tasks.resume_task(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "İş devam ediyor")

    def suspend(self):
        d = AskDialog(self, "Askıya al", "Yönetici kararıyla durdurulur; ilk termin silinmez, gecikme sayılmaya "
                                         "devam eder.", ok_text="Askıya al", note_required=True,
                      note="Askıya alma nedeni")
        if d.exec():
            self._run(lambda s: tasks.suspend_task(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "İş askıya alındı")

    def delay(self):
        d = DelayDialog(self, self.ctx, self.t, self._users)
        if d.exec():
            self._run(lambda s: tasks.add_delay(s, self.ctx.user, self.task_id, version=self.v, **d.values()),
                      "Gecikme kaydedildi")

    def request(self):
        d = RequestDialog(self, self.t, self._users)
        if d.exec():
            kind, value, reason = d.values()
            self._run(lambda s: tasks.request_change(s, self.ctx.user, self.task_id, kind, value, reason,
                                                     version=self.v), "Talep yöneticiye gönderildi")

    def support(self):
        d = SupportDialog(self, self.ctx, self.t, self._users)
        d.exec()
        if d.changed:
            self.changed = True
            self.ctx.data_changed.emit()
            self.reload()

    def _show_req(self):
        r = next((x for x in self.t.get("requests", []) if x["id"] == selected_key(self.reqs)), None)
        self.req_detail.setVisible(r is not None)
        if r is None:
            return
        state = {"OPEN": "karar bekliyor", "APPROVED": "onaylandı", "REJECTED": "reddedildi"}[r["status"]]
        head = f"<b>{escape(tr_(r['label']))}</b>"
        if r["shown"] and r["shown"] != "—":
            head += f" · {tr_('İstenen')}: <b>{escape(str(r['shown']))}</b>"
        lines = [head + f" · {escape(r.get('requester') or r['username'])} · {fmt.stamp(r['ts'])} · {tr_(state)}",
                 f"<span style='color:{T.c['muted']}'>{tr_('Gerekçe')}:</span> {_html(r['reason'])}"]
        if r["status"] != "OPEN":
            lines.append(f"<span style='color:{T.c['muted']}'>{tr_('Karar')}:</span> "
                         f"{escape(r.get('decider') or r['decided_by'] or '')} · {fmt.stamp(r['decided_at'])}"
                         + (f" — {_html(r['decision_note'])}" if r["decision_note"] else ""))
        self.req_detail.setText("<br>".join(lines))

    def _show_hold(self):
        h = next((x for x in self.t.get("holds", []) if x["id"] == selected_key(self.holds)), None)
        self.hold_detail.setVisible(h is not None)
        if h is None:
            return
        m = lambda k: f"<span style='color:{T.c['muted']}'>{tr_(k)}:</span> "
        end = fmt.stamp(h["ended_at"]) if h["ended_at"] else tr_("sürüyor")
        lines = [(f"<b>{escape(tr_(h['label']))}</b> · {fmt.stamp(h['started_at'])} → {escape(end)}"
                  f" · {tr_('{} iş günü').replace('{}', str(h['days']))}"), m("Neden") + _html(h["reason"])]
        if h["party"]:
            lines.append(m("Beklenen") + escape(h["party"]))
        self.hold_detail.setText("<br>".join(lines))

    def _show_delay(self):
        x = next((d for d in self.t.get("delays", []) if d["id"] == selected_key(self.delays)), None)
        self.delay_detail.setVisible(x is not None)
        if x is None:
            return
        m = lambda k: f"<span style='color:{T.c['muted']}'>{tr_(k)}:</span> "
        lines = [(f"<b>{escape(tr_(x['stage_label']))} · {escape(x['reason'])} {escape(tr_(x['reason_label']))}</b> · "
                 f"{fmt.stamp(x['ts'])}")]
        if x["note"]:
            lines.append(m("Açıklama") + _html(x["note"]))
        src = " · ".join(y for y in (tr_(x["source_kind_label"]) if x["source_kind_label"] else "", x["source"]) if y)
        if src:
            lines.append(m("Kaynak") + escape(src))
        act = " · ".join(y for y in (x["action"], x["action_owner"]) if y)
        if act:
            lines.append(m("Aksiyon") + escape(act) + (f" · {tr_('takip')} {fmt.day(x['follow_up'])}" if x["follow_up"] else ""))
        self.delay_detail.setText("<br>".join(lines))

    def decide(self, approve: bool):
        rid = selected_key(self.reqs)
        r = next((x for x in self.t["requests"] if x["id"] == rid), None)
        if r is None or r["status"] != "OPEN":
            return self.ctx.fail("Önce karar bekleyen bir talep seçin")
        d = AskDialog(self, "Talebi onayla" if approve else "Talebi reddet", f"{r['label']}: {r['shown']}",
                      ok_text="Onayla" if approve else "Reddet", note_required=not approve,
                      note="Not (isteğe bağlı)" if approve else "Reddetme gerekçesi",
                      variant="primary" if approve else "danger")
        if d.exec():
            self._run(lambda s: tasks.decide_request(s, self.ctx.user, rid, approve, d.text),
                      "Talep onaylandı" if approve else "Talep reddedildi")

    def complete(self):
        direct = (not self.t["needs_approval"] or self.t["can"]["approve"] or
                  (self.ctx.can("task_approve") and self.t["can"]["edit"]))
        d = CompleteDialog(self, self.t, direct)
        if d.exec():
            out, v = {}, d.values()
            if self._run(lambda s: out.setdefault("st", tasks.complete_task(
                    s, self.ctx.user, self.task_id, v["on"], result=v["result"], solution=v["solution"],
                    delay=v.get("delay"), version=self.v)), "İş tamamlandı"):
                if out.get("st") == tasks.WAITING:
                    self.ctx.info("Yönetici onayına gönderildi")

    def approve(self):
        d = AskDialog(self, "İşi onayla", "İş kapanır, raporlara ve arşive geçer.", ok_text="Onayla",
                      note="Onay notu (isteğe bağlı)")
        if d.exec():
            self._run(lambda s: tasks.approve_task(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "İş onaylandı")

    def send_back(self):
        d = AskDialog(self, "Geri gönder", "İş sorumlusuna geri döner ve yeniden 'Devam ediyor' olur.",
                      ok_text="Geri gönder", note_required=True, note="Neyin eksik olduğunu yazın")
        if d.exec():
            self._run(lambda s: tasks.return_task(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "İş geri gönderildi")

    def cancel(self):
        proposal = self.t["status"] == tasks.PROPOSED
        d = AskDialog(self, "Öneriyi reddet" if proposal else "İşi iptal et",
                      "İş silinmez; nedeniyle birlikte kayıtta kalır.", ok_text="Reddet" if proposal else "İptal et",
                      note_required=True, note="Reddetme nedeni" if proposal else "İptal nedeni", variant="danger")
        if d.exec():
            self._run(lambda s: tasks.cancel_task(s, self.ctx.user, self.task_id, d.text, version=self.v),
                      "Öneri reddedildi" if proposal else "İş iptal edildi")

    def reopen(self):
        due = self.t.get("plan_end")
        passed = bool(due and due < date.today())
        d = AskDialog(self, "Yeniden aç", "İş 'Devam ediyor' olur; bitiş tarihi ve onay temizlenir (geçmişte kalır). "
                      + ("Termin geçmiş: yeniden yapılacak iş için yeni termin seçin. " if passed else "")
                      + "Sorumluya bildirilir.", ok_text="Yeniden aç", note_required=True,
                      note="Yeniden açma nedeni", date_label="Termin", ahead=True,
                      default_date=date.today() + timedelta(days=7) if passed or not due else due)
        if d.exec():
            new = d.day if d.day != due else None
            self._run(lambda s: tasks.reopen_task(s, self.ctx.user, self.task_id, d.text, version=self.v,
                                                  plan_end=new), "İş yeniden açıldı")

    def add_note(self):
        text = self.note_edit.text().strip()
        if not text:
            return
        if self._run(lambda s: tasks.add_comment(s, self.ctx.user, self.task_id, text), "Not eklendi"):
            self.note_edit.clear()

    def _file_id(self):
        return selected_key(self.files)

    def add_file(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Dosya / fotoğraf ekle", "",
                                                "Fotoğraf ve belgeler (" + " ".join(f"*{e}" for e in
                                                                                    sorted(tasks.FILE_TYPES)) + ")")
        for p in paths:
            from pathlib import Path
            if not self._run(lambda s, p=p: tasks.add_file(s, self.ctx.user, self.task_id, Path(p).name, src=p),
                             f"Dosya eklendi: {Path(p).name}"):
                break
        if paths:
            self.tabs.setCurrentIndex(4)

    IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")

    def _show_file(self):
        """A picture is shown under the list (scaled to the room); other files open with double-click."""
        from PyQt6.QtGui import QPixmap
        fid = self._file_id()
        f = next((x for x in self.t.get("files", []) if x["id"] == fid), None)
        if not f or f["removed"] or not f["name"].lower().endswith(self.IMAGES):
            self.preview.hide()
            return
        try:
            with self.ctx.scope() as s:
                path, _name = tasks.file_path(s, self.ctx.user, fid)
        except Exception:  # noqa: BLE001 — missing on disk: no preview, double-click explains
            self.preview.hide()
            return
        pm = QPixmap(str(path))
        if pm.isNull():
            self.preview.hide()
            return
        self.preview.setPixmap(pm.scaled(min(pm.width(), 640), min(pm.height(), 360),
                                         Qt.AspectRatioMode.KeepAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation))
        self.preview.setToolTip(f"{f['name']} · {tr_('çift tıklayınca tam boyut açılır')}")
        self.preview.show()

    def open_file(self):
        fid = self._file_id()
        if fid is None:
            return self.ctx.fail("Önce bir dosya seçin")
        try:
            with self.ctx.scope() as s:
                path, _name = tasks.file_path(s, self.ctx.user, fid)
        except DomainError as e:
            return self.ctx.fail(str(e))
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def remove_file(self):
        fid = self._file_id()
        if fid is None:
            return self.ctx.fail("Önce bir dosya seçin")
        from PyQt6.QtWidgets import QMessageBox
        if QMessageBox.question(self, "Dosyayı kaldır", "Dosya listeden kaldırılsın mı? Kayıt ve dosya geçmiş için "
                                                       "saklanır.") != QMessageBox.StandardButton.Yes:
            return
        self._run(lambda s: tasks.remove_file(s, self.ctx.user, fid), "Dosya kaldırıldı")


def open_card(page, task_id) -> bool:
    """The task card over the page the user is on (calendar, dashboard, panel, reports, risks, lists — as on the web),
    not a jump to the Tasks page; the page is refreshed when something changed. True when it changed."""
    from ..errors import DomainError
    if not task_id:
        return False
    try:
        dlg = TaskDialog(page.ctx, int(task_id), page)
    except DomainError as e:                          # a task the user may not see / that does not exist
        page.ctx.fail(str(e))
        return False
    dlg.exec()
    if dlg.changed and hasattr(page, "refresh"):
        page.refresh()
    return dlg.changed
