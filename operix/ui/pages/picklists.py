# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Shared lists: task categories and units / lines. The task form only picks from these lists, so the same name is
never written two ways (reports group by them). Similar spellings already in the data can be merged."""
from PyQt6.QtWidgets import QDialog, QHBoxLayout, QInputDialog, QMessageBox, QVBoxLayout

from ...errors import DomainError
from ...services import delay_reasons, picklists, tasks
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..widgets import Card, Segmented, button, label, search_edit


class PickListsPage(Page):
    title = "Listeler"
    subtitle = "İş kategorileri ve hatlar / bölgeler: iş formunda listeden seçilir, raporlar buna göre gruplanır"

    def __init__(self, ctx):
        super().__init__(ctx)
        if ctx.user["role"] == "ADMIN":
            reasons = button("Gecikme nedenleri", "clock")
            reasons.clicked.connect(lambda: DelayReasonsDialog(ctx, self).exec())
            self.actions.addWidget(reasons)
        self.kind = picklists.CATEGORY
        self.items: dict[str, dict] = {}
        self.kinds = Segmented([(picklists.CATEGORY, "İş kategorileri"), (picklists.PLACE, "Hatlar / bölgeler")],
                               picklists.CATEGORY)
        self.kinds.changed.connect(self._set_kind)
        self.seg = Segmented([("values", "Değerler"), ("similar", "Benzer yazımlar")], "values")
        self.seg.changed.connect(lambda _: self.refresh())
        top = QHBoxLayout()
        top.addWidget(self.kinds)
        top.addStretch(1)
        top.addWidget(self.seg)
        self.body.addLayout(top)
        row = QHBoxLayout()
        row.setSpacing(14)
        left = Card()
        self.search = search_edit("Kategori ara…")
        self.search.changed.connect(self.refresh)
        left.body.addWidget(self.search)
        self.table = make_table(["Kategori", "İş sayısı", "Durum", "Birim"], stretch=[0])
        self.table.setColumnHidden(3, True)
        self.table.itemSelectionChanged.connect(self._show_tasks)
        left.body.addWidget(self.table, 1)
        self.hint = label("", muted=True, wrap=True)
        left.body.addWidget(self.hint)
        bar = QHBoxLayout()
        self.b_add = button("Yeni kategori", "plus", variant="primary")
        self.b_add.clicked.connect(self.add)
        self.b_rename = button("Düzelt", "edit")
        self.b_rename.clicked.connect(self.rename)
        self.b_toggle = button("Pasif yap", "archive")
        self.b_toggle.clicked.connect(self.toggle)
        self.b_merge = button("Birleştir", "copy", variant="primary")
        self.b_merge.clicked.connect(self.merge)
        for b in (self.b_add, self.b_rename, self.b_toggle, self.b_merge):
            bar.addWidget(b)
        bar.addStretch(1)
        left.body.addLayout(bar)
        row.addWidget(left, 3)
        right = Card("Bu kategorideki işler", "Seçilen değeri kullanan son işler")
        self.right = right
        self.tasks = make_table(["No", "İş tanımı", "Durum"], stretch=[1])
        self.tasks.doubleClicked.connect(lambda _: self._card(selected_key(self.tasks)))
        right.body.addWidget(self.tasks, 1)
        row.addWidget(right, 2)
        self.body.addLayout(row, 1)

    def _set_kind(self, kind: str):
        self.kind = kind
        place = kind == picklists.PLACE
        self.b_add.setText("Yeni hat / bölge" if place else "Yeni kategori")
        self.search.setPlaceholderText("Hat / bölge ara…" if place else "Kategori ara…")
        from ...i18n import t as _t
        self.table.horizontalHeaderItem(0).setText(_t("Hat / bölge" if place else "Kategori"))
        self.right.title.setText("Bu hattaki işler" if place else "Bu kategorideki işler")
        self.table.setColumnHidden(3, not place)
        self.refresh()

    def open_with(self, kind: str | None = None, **kw):
        super().open_with(**kw)
        if kind in self.kinds.buttons:
            self.kinds.set_current(kind)

    def refresh(self, *_):
        super().refresh()
        q = picklists.key(self.search.text())
        similar = self.seg.current == "similar"
        with self.ctx.scope() as s:
            if similar:
                groups = picklists.similar_groups(s, self.kind)
                rows = [dict(r, group=i) for i, g in enumerate(groups) for r in g]
            else:
                rows = picklists.rows(s, self.kind)
            links, depts = {}, {}
            if self.kind == picklists.PLACE:
                from ...services import departments
                links, depts = picklists.place_links(s), dict(departments.names(s, active_only=False))
        rows = [r for r in rows if not q or q in picklists.key(r["name"])]
        where = lambda n: ", ".join(depts.get(d, "?") for d in links.get(n, [])) or "Ortak (tüm birimler)"
        self.items = {r["name"]: r for r in rows}
        set_rows(self.table, [[Cell(r["name"], bold=not r["builtin"]), r["uses"],
                               Cell((f"Grup {r['group'] + 1}" if similar else
                                     "Hazır" if r["builtin"] else "Kullanımda" if r["active"] else "Pasif"),
                                    "muted" if not r["active"] else None),
                               Cell(where(r["name"]), None if links.get(r["name"]) else "muted")] for r in rows],
                 [r["name"] for r in rows], preserve_selection=True)
        self.hint.setText("Aynı şeyin farklı yazımları. Kalacak yazımı seçip Birleştir deyin: o değeri kullanan "
                          "işler de güncellenir." if similar else
                          "Hazır değerler değiştirilemez, pasif yapılabilir. Pasif değer yeni işlerde çıkmaz; "
                          "kullanan işlerde kalır. Hatları / bölgeleri tek tip adlandırın (örn. Hat 2 · Pres). "
                          "Bir hattı birime Birimler sayfasından bağlayın; bağlı olmayan hat tüm "
                          "birimlerde çıkar.")
        if similar and not rows:
            self.hint.setText("Benzer yazım bulunmadı. ✓")
        can = self.ctx.can("lists")
        self.b_add.setVisible(can and not similar)
        self.b_rename.setVisible(can and not similar)
        self.b_toggle.setVisible(can and not similar)
        self.b_merge.setVisible(can and similar)
        if rows and not self.table.selectedItems():
            self.table.selectRow(0)                      # the right side shows its tasks at once, never empty
        self._show_tasks()

    def _card(self, task_id):
        from ..task_dialogs import open_card
        open_card(self, task_id)                        # over the list, as on the web

    def _sel(self) -> dict | None:
        return self.items.get(selected_key(self.table))

    def _show_tasks(self):
        r = self._sel()
        rows = []
        if r:
            with self.ctx.scope() as s:
                rows = picklists.tasks_using(s, self.kind, r["name"])
        set_rows(self.tasks, [[Cell(f"#{t['id']}", num=t["id"], align="left"), t["title"],
                               tasks.STATUS_LABELS.get(t["status"], t["status"])] for t in rows],
                 [t["id"] for t in rows])
        self.tasks.empty_text = ("Bu değeri kullanan iş yok" if r else "Soldan bir değer seçin")
        self.b_rename.setEnabled(bool(r) and not r["builtin"])
        self.b_toggle.setEnabled(bool(r))
        self.b_toggle.setText("Aktif yap" if r and not r["active"] else "Pasif yap")

    def _run(self, fn, ok: str) -> bool:
        try:
            with self.ctx.scope() as s:
                fn(s)
        except DomainError as e:
            self.ctx.fail(str(e))
            return False
        self.ctx.ok(ok)
        self.ctx.data_changed.emit()
        return True

    def add(self):
        title = "Yeni hat / bölge" if self.kind == picklists.PLACE else "Yeni kategori"
        text, ok = QInputDialog.getText(self, title, "Ad:")
        if not ok or not text.strip():
            return
        try:
            with self.ctx.scope() as s:
                name = picklists.add(s, self.kind, text, self.ctx.username)
        except picklists.SimilarExists as e:
            if QMessageBox.question(self, "Benzer kayıt var", f"{e}\n\nYine de yeni olarak eklensin mi?") \
                    != QMessageBox.StandardButton.Yes:
                return
            return self._run(lambda s: picklists.add(s, self.kind, text, self.ctx.username, confirm_similar=True),
                             "Eklendi")
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"Eklendi: {name}")
        self.ctx.data_changed.emit()

    def rename(self):
        r = self._sel()
        if not r:
            return
        text, ok = QInputDialog.getText(self, "Yazımı düzelt", "Yeni yazım:", text=r["name"])
        if ok and text.strip() and text.strip() != r["name"]:
            self._run(lambda s: picklists.rename(s, self.kind, r["name"], text, self.ctx.username),
                      "Düzeltildi")

    def toggle(self):
        r = self._sel()
        if r:
            self._run(lambda s: picklists.set_active(s, self.kind, r["name"], not r["active"], self.ctx.username),
                      ("Aktif" if not r["active"] else "Pasif") + " yapıldı")

    def merge(self):
        r = self._sel()
        if not r:
            return self.ctx.fail("Önce kalacak yazımı seçin")
        others = [n for n, x in self.items.items() if x.get("group") == r.get("group") and n != r["name"]]
        if not others:
            return
        if QMessageBox.question(self, "Birleştir", f"{', '.join(others)} → {r['name']}\n\nBunları kullanan işler de "
                                                   "güncellenir. Devam edilsin mi?") \
                != QMessageBox.StandardButton.Yes:
            return
        self._run(lambda s: picklists.merge(s, self.kind, r["name"], others, self.ctx.username), "Birleştirildi")


class DelayReasonsDialog(QDialog):
    def __init__(self, ctx, parent):
        super().__init__(parent)
        self.ctx = ctx
        self.setWindowTitle("Gecikme nedenleri")
        self.resize(660, 510)
        layout = QVBoxLayout(self)
        layout.addWidget(label("Gecikme nedenleri", h2=True))
        layout.addWidget(label("Pasif nedenler önceki kayıtlarda görünür. Yeni kayıtlarda etkin nedenler seçilir.",
                               muted=True, wrap=True))
        self.table = make_table(["Kod", "Gecikme nedeni", "Durum"], stretch=[1])
        layout.addWidget(self.table, 1)
        self.table.itemSelectionChanged.connect(self._selection_changed)
        bar = QHBoxLayout()
        add = button("Yeni neden", "plus", variant="primary")
        add.clicked.connect(lambda: self.edit())
        self.rename = button("Düzelt", "edit")
        self.rename.clicked.connect(lambda: self.edit(selected_key(self.table)))
        self.toggle = button("Pasif yap", "archive")
        self.toggle.clicked.connect(self._toggle)
        close = button("Kapat")
        close.clicked.connect(self.accept)
        for btn in (add, self.rename, self.toggle):
            bar.addWidget(btn)
        bar.addStretch(1)
        bar.addWidget(close)
        layout.addLayout(bar)
        self.reload()

    def reload(self):
        with self.ctx.scope() as s:
            self.rows = delay_reasons.catalog(s)
        set_rows(self.table, [[code, row["label"], "Etkin" if row["active"] else "Pasif"]
                              for code, row in self.rows.items()], list(self.rows), preserve_selection=True)
        self._selection_changed()

    def _selection_changed(self):
        code = selected_key(self.table)
        row = self.rows.get(code)
        self.rename.setEnabled(row is not None)
        self.toggle.setEnabled(row is not None and code != delay_reasons.FALLBACK)
        self.toggle.setText("Etkinleştir" if row and not row["active"] else "Pasif yap")

    def edit(self, code=None):
        title = "Yeni neden" if code is None else "Gecikme nedenini düzelt"
        name, ok = QInputDialog.getText(self, title, "Gecikme nedeni",
                                        text=self.rows[code]["label"] if code else "")
        if ok:
            self._save(code=code, label=name)

    def _toggle(self):
        code = selected_key(self.table)
        if code in self.rows:
            self._save(code=code, active=not self.rows[code]["active"])

    def _save(self, **data):
        try:
            with self.ctx.scope() as s:
                delay_reasons.change(s, self.ctx.user, **data)
        except DomainError as error:
            self.ctx.fail(str(error))
            return
        self.reload()
        self.ctx.data_changed.emit()
