# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Task windows: the form (new / edit plan), the task card (status actions, notes, files, history) and the small
question windows of the actions (date, progress, reason). Every action goes through services/tasks.py, which checks
the permission and the rule again; a refused action shows the service's message."""
from datetime import date
from html import escape

from PyQt6.QtCore import QDate, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDateEdit, QDialog, QFileDialog, QFormLayout, QGridLayout,
                             QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QSlider, QTabWidget,
                             QTextEdit, QVBoxLayout, QWidget)

from .. import fmt
from ..errors import DomainError
from ..services import departments, picklists, tasks
from .base import Cell, make_table, selected_key, set_rows
from .pick_combo import PickCombo
from .theme import T
from .widgets import Badge, button, label

PRIORITY_TONE = {"NORMAL": "muted", "HIGH": "warning", "CRITICAL": "danger"}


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


# ------------------------------------------------------------------ new / edit
class TaskFormDialog(QDialog):
    """New task or the plan of an open task: description, department, unit / line, owner, priority, category,
    planned dates."""

    def __init__(self, ctx, task: dict | None = None, parent=None, preset: dict | None = None):
        super().__init__(parent)
        self.ctx, self.task = ctx, task
        self.task_id = task["id"] if task else None
        self.setWindowTitle(f"İşi düzenle · #{task['id']}" if task else "Yeni iş")
        self.setMinimumWidth(620)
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
        self.desc.setFixedHeight(96)
        self.dept = QComboBox()
        self.owner = QComboBox()
        self.priority = QComboBox()
        for k, v in tasks.PRIORITY_LABELS.items():
            self.priority.addItem(v, k)
        self.category = PickCombo(ctx, picklists.CATEGORY, none_text="— kategori yok —")
        self.place = PickCombo(ctx, picklists.PLACE, none_text="— birim / hat yok —")
        self.start_on = QCheckBox("Başlangıç tarihi")
        self.start = date_edit()
        self.end = date_edit()
        self.start_on.toggled.connect(self.start.setEnabled)
        for w in (self.dept, self.owner, self.priority):
            w.setMinimumHeight(36)
        with ctx.scope() as s:
            depts = departments.names(s)
            self._users = tasks.assignable_users(s, ctx.user)
        all_dept = ctx.user["role"] == "ADMIN"
        if all_dept:
            self.dept.addItem("— departman yok —", None)
        for did, name in depts:
            if all_dept or did == ctx.user.get("department_id"):
                self.dept.addItem(name, did)
        if not self.dept.count():
            self.dept.addItem("— departman yok —", None)
        self.dept.currentIndexChanged.connect(self._fill_owners)
        self.dept.currentIndexChanged.connect(lambda *_: self.place.set_department(self.dept.currentData()))
        self.place.set_department(self.dept.currentData())
        dates = QHBoxLayout()
        dates.addWidget(self.start_on)
        dates.addWidget(self.start)
        dates.addSpacing(16)
        dates.addWidget(label("Plan bitiş"))
        dates.addWidget(self.end)
        dates.addStretch(1)
        form.addRow("İş tanımı", self.title)
        form.addRow("Açıklama", self.desc)
        form.addRow("Departman", self.dept)
        form.addRow("Sorumlu", self.owner)
        form.addRow("Öncelik", self.priority)
        form.addRow("Birim / hat", self.place)
        form.addRow("Kategori", self.category)
        form.addRow("Plan", dates)
        lay.addLayout(form)
        lay.addWidget(label("Plan bitiş tarihi zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. "
                            "Sorumluya atandığı bildirilir.", muted=True, wrap=True))
        self.err = _err_label()
        lay.addWidget(self.err)
        lay.addLayout(_buttons(self, "Kaydet"))
        t = task or {}
        preset = preset or {}
        self.title.setText(t.get("title", ""))
        self.desc.setPlainText(t.get("description", ""))
        i = self.dept.findData(t.get("department_id", preset.get("department_id", ctx.user.get("department_id"))))
        self.dept.setCurrentIndex(max(0, i))
        self._fill_owners(keep=t.get("owner_id", preset.get("owner_id")))
        self.priority.setCurrentIndex(max(0, self.priority.findData(t.get("priority", "NORMAL"))))
        self.category.set_value(t.get("category", ""))
        self.place.set_value(t.get("place", preset.get("place", "")))
        self.start_on.setChecked(bool(t.get("plan_start")) or not task)
        self.start.setEnabled(self.start_on.isChecked())
        self.start.setDate(_qdate(t.get("plan_start")))
        self.end.setDate(_qdate(t.get("plan_end") or date.today()))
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
        return {"title": self.title.text(), "description": self.desc.toPlainText(),
                "category": self.category.value(), "place": self.place.value(),
                "department_id": self.dept.currentData(),
                "owner_id": self.owner.currentData(), "priority": self.priority.currentData(),
                "plan_start": _pydate(self.start.date()) if self.start_on.isChecked() else None,
                "plan_end": _pydate(self.end.date())}

    def save(self):
        v = self.values()
        try:
            with self.ctx.scope() as s:
                if self.task_id:
                    changed = tasks.update_task(s, self.ctx.user, self.task_id, **v)
                    self.changed = changed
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
                 note_required: bool = False, progress: int | None = None, variant: str = "primary"):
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


# ------------------------------------------------------------------ the task card
class TaskDialog(QDialog):
    """Everything about one task, with the buttons of what the user may do now."""

    def __init__(self, ctx, task_id: int, parent=None):
        super().__init__(parent)
        self.ctx, self.task_id = ctx, task_id
        self.changed = False
        self.setMinimumSize(820, 640)
        self.resize(940, 720)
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
        self.info = QGridLayout()
        self.info.setHorizontalSpacing(24)
        self.info.setVerticalSpacing(6)
        lay.addLayout(self.info)
        self.alert = label("", wrap=True)
        lay.addWidget(self.alert)
        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)
        # description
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
        self.note_edit.setPlaceholderText("Not yazın: ilerleme, sorun, gecikme nedeni… (Enter ile ekle)")
        self.note_edit.setMinimumHeight(36)
        self.note_edit.returnPressed.connect(self.add_note)
        self.note_btn = button("Ekle", "message")
        self.note_btn.clicked.connect(self.add_note)
        add.addWidget(self.note_edit, 1)
        add.addWidget(self.note_btn)
        nl.addLayout(add)
        self.tabs.addTab(notes, "Notlar")
        # files
        files = QWidget()
        fl = QVBoxLayout(files)
        self.files = make_table(["Dosya", "Boyut", "Ekleyen", "Zaman"], stretch=[0], keep=[3])
        self.files.doubleClicked.connect(lambda _: self.open_file())
        fl.addWidget(self.files, 1)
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
        # actions
        self.act_row = QHBoxLayout()
        self.act_row.setSpacing(8)
        lay.addLayout(self.act_row)
        self.reload()

    # ---- data ----
    def reload(self):
        with self.ctx.scope() as s:
            self.t = tasks.get_task(s, self.ctx.user, self.task_id)
            tasks.mark_read(s, self.ctx.user, [n["id"] for n in tasks.notifications(s, self.ctx.user, True, 500)
                                               if n["task_id"] == self.task_id])
        t = self.t
        self.setWindowTitle(f"İş kartı · #{t['id']}")
        self.h.setText(f"#{t['id']}  {escape(t['title'])}")
        self.sub.setText(" · ".join(x for x in (t["department"], t["place"], t["category"],
                                                f"açan {t['created_by']} · {fmt.stamp(t['created_at'])}") if x))
        while self.badges.count():
            w = self.badges.takeAt(0).widget()
            if w:
                w.setParent(None)
        if t["priority"] != "NORMAL":
            self.badges.addWidget(Badge(t["priority_label"], PRIORITY_TONE[t["priority"]]))
        self.badges.addWidget(Badge(t["status_label"], t["tone"]))
        self.progress.setValue(t["progress"])
        self.progress.setToolTip(f"İlerleme %{t['progress']}")
        fg = T.tone("danger" if t["overdue"] else "success" if t["status"] == tasks.DONE else "primary")[0]
        self.progress.setStyleSheet(f"QProgressBar::chunk {{ background:{fg}; border-radius:4px; }}")
        self._fill_info(t)
        self.desc.setPlainText(t["description"] or "Açıklama yok.")
        self.notes.clear()
        for c in t["comments"]:
            QListWidgetItem(f"{fmt.stamp(c['ts'])} · {c['username']}\n{c['text']}", self.notes)
        if not t["comments"]:
            QListWidgetItem("Henüz not yok.", self.notes)
        self.tabs.setTabText(1, f"Notlar ({len(t['comments'])})")
        live = [f for f in t["files"] if not f["removed"]]
        set_rows(self.files, [[Cell(f["name"] + (" (kaldırıldı)" if f["removed"] else ""),
                                    "muted" if f["removed"] else None),
                               Cell(f"{f['size'] / 1024:,.0f} KB".replace(",", "."), num=f["size"]),
                               f["username"], Cell(fmt.stamp(f["ts"]), num=f["ts"].timestamp(), align="left")]
                              for f in t["files"]], [f["id"] for f in t["files"]])
        self.tabs.setTabText(2, f"Dosyalar ({len(live)})")
        set_rows(self.hist, [[Cell(fmt.stamp(h["ts"]), num=h["ts"].timestamp(), align="left"), h["username"],
                              h["label"], h["old"], h["new"]] for h in t["history"]])
        can = t["can"]
        self.note_edit.setEnabled(can["comment"])
        self.note_btn.setEnabled(can["comment"])
        self.f_add.setEnabled(can["attach"])
        self.f_remove.setEnabled(can["attach"] or can["edit"])
        self._fill_actions(can)

    def _fill_info(self, t: dict):
        while self.info.count():
            w = self.info.takeAt(0).widget()
            if w:
                w.setParent(None)
        dash = "—"
        cells = [("Sorumlu", t["owner"] or "atanmadı"), ("Departman", t["department"] or dash),
                 ("Plan başlangıç", fmt.day(t["plan_start"]) or dash), ("Plan bitiş", fmt.day(t["plan_end"]) or dash),
                 ("Gerçek başlangıç", fmt.day(t["actual_start"]) or dash),
                 ("Gerçek bitiş", fmt.day(t["actual_end"]) or dash),
                 ("Plan süresi", fmt.days(t["plan_days"]) or dash),
                 ("Gerçek süre", fmt.days(t["actual_days"]) or dash),
                 ("Sapma", (f"{t['variance_days']:+d} gün" if t["variance_days"] is not None else dash)),
                 ("Gecikme", f"{t['late_days']} gün" if t["late_days"] else "yok"),
                 ("Onaylayan", f"{t['approved_by']} · {fmt.stamp(t['approved_at'])}" if t["approved_by"] else dash),
                 ("İlerleme", f"%{t['progress']}")]
        for i, (k, v) in enumerate(cells):
            r, c = divmod(i, 4)
            box = QVBoxLayout()
            box.setSpacing(0)
            kl = label(k, muted=True)
            vl = label(v)
            vl.setStyleSheet("font-weight:600;")
            if k == "Gecikme" and t["late_days"]:
                vl.setStyleSheet(f"font-weight:700; color:{T.c['danger']};")
            box.addWidget(kl)
            box.addWidget(vl)
            w = QWidget()
            w.setLayout(box)
            self.info.addWidget(w, r, c)
        msg, tone = "", None
        if t["overdue"]:
            msg, tone = f"⛔ Plan bitiş tarihi {t['late_days']} gün önce geçti; iş hâlâ bitmedi.", "danger"
        elif t["status"] == tasks.WAITING:
            msg, tone = "✔ Sorumlu işi tamamladı; departman yöneticisinin onayını bekliyor.", "warning"
        elif t["status"] == tasks.CANCELLED:
            msg, tone = f"İptal nedeni: {t['cancel_reason']}", "muted"
        elif t["due_soon"]:
            msg, tone = ("Bugün bitmeli." if t["days_left"] == 0 else f"Bitişe {t['days_left']} gün kaldı."), "warning"
        self.alert.setVisible(bool(msg))
        if msg:
            fg, bg = T.tone(tone)
            self.alert.setText(msg)
            self.alert.setStyleSheet(f"background:{bg}; color:{T.c['text']}; border-left:4px solid {fg}; "
                                     f"border-radius:6px; padding:8px 12px; font-weight:600;")

    def _fill_actions(self, can: dict):
        while self.act_row.count():
            w = self.act_row.takeAt(0).widget()
            if w:
                w.setParent(None)
        spec = [("edit", "Düzenle", "edit", "", self.edit), ("start", "Başlat", "play", "", self.start),
                ("progress", "İlerleme", "activity", "", self.set_progress),
                ("complete", "Tamamlandı", "check", "primary", self.complete),
                ("approve", "Onayla", "check-square", "primary", self.approve),
                ("return", "Geri gönder", "rotate-ccw", "", self.send_back),
                ("reopen", "Yeniden aç", "refresh", "", self.reopen), ("cancel", "İptal et", "x", "danger", self.cancel)]
        for key, text, ic, variant, fn in spec:
            if can.get(key):
                b = button(text, ic, variant=variant)
                b.clicked.connect(fn)
                self.act_row.addWidget(b)
        self.act_row.addStretch(1)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        self.act_row.addWidget(close)

    def _run(self, fn, ok: str) -> bool:
        try:
            with self.ctx.scope() as s:
                fn(s)
        except DomainError as e:
            self.ctx.fail(str(e))
            return False
        self.changed = True
        self.ctx.ok(ok)
        self.ctx.data_changed.emit()
        self.reload()
        return True

    # ---- actions ----
    def edit(self):
        dlg = TaskFormDialog(self.ctx, self.t, self)
        if dlg.exec():
            self.changed = True
            self.ctx.ok("İş güncellendi: " + (", ".join(getattr(dlg, "changed", [])) or "değişiklik yok"))
            self.ctx.data_changed.emit()
            self.reload()

    def start(self):
        d = AskDialog(self, "İşi başlat", "İşe başladığınız tarih (bugün veya önce).", ok_text="Başlat",
                      date_label="Başlangıç", default_date=date.today())
        if d.exec():
            self._run(lambda s: tasks.start_task(s, self.ctx.user, self.task_id, d.day), "İş başlatıldı")

    def set_progress(self):
        d = AskDialog(self, "İlerleme", "İşin yüzde kaçı bitti? Not eklerseniz işin notlarına yazılır.",
                      ok_text="Kaydet", progress=self.t["progress"], note="Ne yapıldı, ne kaldı (isteğe bağlı)")
        if d.exec():
            self._run(lambda s: tasks.set_progress(s, self.ctx.user, self.task_id, d.value, d.text),
                      f"İlerleme %{d.value}")

    def complete(self):
        approve = self.t["can"]["approve"] or (self.ctx.can("task_approve") and self.t["can"]["edit"])
        text = ("İş doğrudan kapanır (onay yetkiniz var)." if approve else
                "İş, departman yöneticisinin onayına gider.") + " Gerçek bitiş tarihi zorunludur."
        d = AskDialog(self, "İş tamamlandı", text, ok_text="Tamamlandı", date_label="Bitiş tarihi",
                      default_date=date.today(), min_date=self.t["actual_start"], note="Yapılan iş, sonuç (isteğe bağlı)")
        if d.exec():
            out = {}
            if self._run(lambda s: out.setdefault("st", tasks.complete_task(s, self.ctx.user, self.task_id, d.day,
                                                                            d.text)), "İş tamamlandı"):
                if out.get("st") == tasks.WAITING:
                    self.ctx.info("Yönetici onayına gönderildi")

    def approve(self):
        d = AskDialog(self, "İşi onayla", "İş kapanır, raporlara ve arşive geçer.", ok_text="Onayla",
                      note="Onay notu (isteğe bağlı)")
        if d.exec():
            self._run(lambda s: tasks.approve_task(s, self.ctx.user, self.task_id, d.text), "İş onaylandı")

    def send_back(self):
        d = AskDialog(self, "Geri gönder", "İş sorumlusuna geri döner ve yeniden 'Devam ediyor' olur.",
                      ok_text="Geri gönder", note_required=True, note="Neyin eksik olduğunu yazın")
        if d.exec():
            self._run(lambda s: tasks.return_task(s, self.ctx.user, self.task_id, d.text), "İş geri gönderildi")

    def cancel(self):
        d = AskDialog(self, "İşi iptal et", "İş silinmez; iptal nedeniyle birlikte kayıtta kalır.", ok_text="İptal et",
                      note_required=True, note="İptal nedeni", variant="danger")
        if d.exec():
            self._run(lambda s: tasks.cancel_task(s, self.ctx.user, self.task_id, d.text), "İş iptal edildi")

    def reopen(self):
        d = AskDialog(self, "Yeniden aç", "İş 'Devam ediyor' olur; bitiş tarihi ve onay temizlenir (geçmişte kalır).",
                      ok_text="Yeniden aç", note_required=True, note="Yeniden açma nedeni")
        if d.exec():
            self._run(lambda s: tasks.reopen_task(s, self.ctx.user, self.task_id, d.text), "İş yeniden açıldı")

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
            self.tabs.setCurrentIndex(2)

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
