# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Shared lists: task categories. The task form only picks from this list, so the same category is never written two
ways (reports group by it). Similar spellings already in the data can be merged."""
from PyQt6.QtWidgets import QHBoxLayout, QInputDialog, QMessageBox

from ...errors import DomainError
from ...services import picklists, tasks
from ..base import Cell, Page, make_table, selected_key, set_rows
from ..widgets import Card, Segmented, button, label, search_edit


class PickListsPage(Page):
    title = "Listeler"
    subtitle = "İş kategorileri: iş formunda bu listeden seçilir, raporlar buna göre gruplanır"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.kind = picklists.CATEGORY
        self.items: dict[str, dict] = {}
        self.seg = Segmented([("values", "Kategoriler"), ("similar", "Benzer yazımlar")], "values")
        self.seg.changed.connect(lambda _: self.refresh())
        self.body.addWidget(self.seg)
        row = QHBoxLayout()
        row.setSpacing(14)
        left = Card()
        self.search = search_edit("Kategori ara…")
        self.search.changed.connect(self.refresh)
        left.body.addWidget(self.search)
        self.table = make_table(["Kategori", "İş sayısı", "Durum"], stretch=[0])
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
        right = Card("Bu kategorideki işler", "Seçili kategoriyi kullanan son işler")
        self.tasks = make_table(["No", "İş tanımı", "Durum"], stretch=[1])
        self.tasks.doubleClicked.connect(lambda _: self.ctx.navigate.emit(
            "tasks", {"task_id": selected_key(self.tasks)}) if selected_key(self.tasks) else None)
        right.body.addWidget(self.tasks, 1)
        row.addWidget(right, 2)
        self.body.addLayout(row, 1)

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
        rows = [r for r in rows if not q or q in picklists.key(r["name"])]
        self.items = {r["name"]: r for r in rows}
        set_rows(self.table, [[Cell(r["name"], bold=not r["builtin"]), r["uses"],
                               Cell((f"Grup {r['group'] + 1}" if similar else
                                     "Hazır" if r["builtin"] else "Kullanımda" if r["active"] else "Pasif"),
                                    "muted" if not r["active"] else None)] for r in rows],
                 [r["name"] for r in rows], preserve_selection=True)
        self.hint.setText("Aynı şeyin farklı yazımları. Kalacak yazımı seçip Birleştir deyin: o kategoriyi "
                          "kullanan işler de güncellenir." if similar else
                          "Hazır kategoriler değiştirilemez, pasif yapılabilir. Pasif kategori yeni işlerde "
                          "çıkmaz; kullanan işlerde kalır.")
        if similar and not rows:
            self.hint.setText("Benzer yazım bulunmadı. ✓")
        can = self.ctx.can("lists")
        self.b_add.setVisible(can and not similar)
        self.b_rename.setVisible(can and not similar)
        self.b_toggle.setVisible(can and not similar)
        self.b_merge.setVisible(can and similar)
        self._show_tasks()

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
        text, ok = QInputDialog.getText(self, "Yeni kategori", "Kategori adı:")
        if not ok or not text.strip():
            return
        try:
            with self.ctx.scope() as s:
                name = picklists.add(s, self.kind, text, self.ctx.username)
        except picklists.SimilarExists as e:
            if QMessageBox.question(self, "Benzer kategori var", f"{e}\n\nYine de yeni kategori olarak eklensin mi?") \
                    != QMessageBox.StandardButton.Yes:
                return
            return self._run(lambda s: picklists.add(s, self.kind, text, self.ctx.username, confirm_similar=True),
                             "Kategori eklendi")
        except DomainError as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"Kategori eklendi: {name}")
        self.ctx.data_changed.emit()

    def rename(self):
        r = self._sel()
        if not r:
            return
        text, ok = QInputDialog.getText(self, "Kategoriyi düzelt", "Yeni yazım:", text=r["name"])
        if ok and text.strip() and text.strip() != r["name"]:
            self._run(lambda s: picklists.rename(s, self.kind, r["name"], text, self.ctx.username),
                      "Kategori düzeltildi")

    def toggle(self):
        r = self._sel()
        if r:
            self._run(lambda s: picklists.set_active(s, self.kind, r["name"], not r["active"], self.ctx.username),
                      "Kategori " + ("aktif" if not r["active"] else "pasif") + " yapıldı")

    def merge(self):
        r = self._sel()
        if not r:
            return self.ctx.fail("Önce kalacak yazımı seçin")
        others = [n for n, x in self.items.items() if x.get("group") == r.get("group") and n != r["name"]]
        if not others:
            return
        if QMessageBox.question(self, "Birleştir", f"{', '.join(others)} → {r['name']}\n\nBu kategorileri kullanan "
                                                   "işler de güncellenir. Devam edilsin mi?") \
                != QMessageBox.StandardButton.Yes:
            return
        self._run(lambda s: picklists.merge(s, self.kind, r["name"], others, self.ctx.username), "Birleştirildi")
