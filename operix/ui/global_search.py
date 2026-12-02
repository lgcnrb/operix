# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Global search in the top bar: menus, actions, settings commands, tasks, people and departments in one box.

- Ctrl+K focuses it; when empty it shows recently used items + quick actions.
- ↑/↓ select, Enter opens, Esc closes. Turkish characters / case do not matter (bakim = BAKIM with i-dotless).
- Task results show their status and owner; only tasks the user may see are searched; the matching part is
  highlighted."""
import json
import re
from html import escape

from PyQt6.QtCore import QRectF, QSettings, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QKeySequence, QPainter, QPainterPath, QShortcut, QStandardItem, \
    QStandardItemModel, QTextDocument
from PyQt6.QtWidgets import QApplication, QLineEdit, QListView, QStyle, QStyledItemDelegate

from ..config import APP_ORG
from ..i18n import t
from . import icons
from .theme import T, scale_font

_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def norm(text: str) -> str:
    t = (text or "").replace("I", "ı").replace("İ", "i").lower()
    return t.translate(_FOLD)


# Result kinds: (label, tone) — this order is also used for sorting
KINDS = {0: ("Menü", "muted"), 1: ("İşlem", "primary"), 2: ("Rapor", "success"), 3: ("İş", "warning"),
         4: ("Kişi", "muted"), 5: ("Ayar", "muted"), 6: ("Departman", "muted")}

# (title, description, icon, permission, target page, parameters, extra search words, kind)
ACTIONS = [
    ("Yeni iş", "İş aç, sorumlu ata, tarih ve öncelik belirle", "plus", "task_create", "tasks", {"new": True},
     "yeni is gorev olustur ata planla proje", 1),
    ("Bana atanan işler", "Sorumlusu olduğum açık işler", "user", None, "tasks", {"view": "mine"},
     "benim islerim bana atanan gorevlerim", 1),
    ("Geciken işler", "Plan bitiş tarihi geçmiş açık işler", "alert", None, "tasks", {"view": "overdue"},
     "geciken geciken isler gecikme suresi asildi", 1),
    ("Yaklaşan işler", "Bitiş tarihi yaklaşan işler", "clock", None, "tasks", {"view": "due_soon"},
     "yaklasan bitis tarihi hatirlatma", 1),
    ("Onay bekleyenler", "Tamamlanmış, onayınızı bekleyen işler", "check", "task_approve", "tasks",
     {"view": "waiting"}, "onay bekleyen kontrol yonetici onayi", 1),
    ("Arşiv", "Tamamlanan işler", "archive", None, "tasks", {"view": "done"}, "arsiv tamamlanan biten gecmis", 1),
    ("Zaman çizelgesi", "İşlerin plan ve gerçek süreleri", "calendar", None, "calendar", {},
     "gantt takvim zaman cizelgesi plan", 1),
    ("Departman raporu", "Departman bazlı iş performansı", "trend", "reports", "reports", {"report": "department"},
     "rapor departman performans oran", 2),
    ("Personel raporu", "Kişi bazlı iş performansı", "trend", "reports", "reports", {"report": "owner"},
     "rapor personel kisi performans", 2),
    ("Plan / gerçek süre", "Biten işlerin planlanan ve gerçekleşen süreleri", "trend", "reports", "reports",
     {"report": "variance"}, "sapma sure plan gercek rapor", 2),
    ("Denetim kaydı", "Kim neyi değiştirdi", "shield", "audit", "audit_log", {},
     "denetim log kayit degisiklik ayar kullanici", 1),
    ("Veritabanı yedeği", "Yedek al", "database", "settings", "settings", {"section": "data"}, "yedek backup", 5),
    ("Parolamı değiştir", "Hesabım", "lock", None, "settings", {}, "sifre parola", 5),
]
QUICK = ["Yeni iş", "Bana atanan işler", "Geciken işler", "Onay bekleyenler"]
PAGE_WORDS = {
    "dashboard": "ana sayfa ozet panel gosterge yonetim", "tasks": "is gorev proje liste takip",
    "calendar": "takvim gantt zaman cizelgesi", "reports": "rapor performans excel",
    "departments": "departman birim bolum", "picklists": "liste kategori",
    "users": "kullanici yetki rol personel", "settings": "ayar tema yedek",
}
R_TITLE, R_DESC, R_ICON, R_KIND, R_EXTRA, R_HEADER = (Qt.ItemDataRole.UserRole + i for i in range(6))


def _highlight(text: str, words: list[str]) -> str:
    """Matching parts in bold + accent colour (same positions as with Turkish folding)."""
    if not words:
        return escape(text)
    folded = norm(text)
    marks = [False] * len(text)
    for w in words:
        for m in re.finditer(re.escape(w), folded):
            for i in range(m.start(), min(m.end(), len(text))):
                marks[i] = True
    out, on = [], False
    for ch, mk in zip(text, marks):
        if mk != on:
            out.append(f"<b style='color:{T.c['primary']}'>" if mk else "</b>")
            on = mk
        out.append(escape(ch))
    if on:
        out.append("</b>")
    return "".join(out)


class _Delegate(QStyledItemDelegate):
    """Two-line result: icon tile · title (highlighted) / description · kind label and stock info on the right."""
    H, HH = 54, 28

    def sizeHint(self, opt, idx):
        return QSize(opt.rect.width(), self.HH if idx.data(R_HEADER) else self.H)

    def paint(self, p: QPainter, opt, idx):
        c = T.c
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(opt.rect).adjusted(4, 2, -4, -2)
        header = idx.data(R_HEADER)
        if header:
            f = scale_font(opt.font, 0.85)
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(c["faint"]))
            p.drawText(r.adjusted(10, 0, 0, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom, header.upper())
            p.restore()
            return
        sel = bool(opt.state & QStyle.StateFlag.State_Selected)
        hov = bool(opt.state & QStyle.StateFlag.State_MouseOver)
        if sel or hov:
            path = QPainterPath()
            path.addRoundedRect(r, 9, 9)
            p.fillPath(path, QColor(c["primary_soft"] if sel else c["surface2"]))
        kind_lbl, tone = KINDS.get(idx.data(R_KIND), ("", "muted"))
        fg, bg = T.tone(tone)
        tile = QRectF(r.left() + 8, r.center().y() - 17, 34, 34)
        path = QPainterPath()
        path.addRoundedRect(tile, 9, 9)
        p.fillPath(path, QColor(bg))
        icons.icon(idx.data(R_ICON) or "search", fg, 18).paint(p, tile.toRect().adjusted(8, 8, -8, -8))
        # right: kind label + extra info (stock)
        f = scale_font(opt.font, 0.82)
        f.setBold(True)
        p.setFont(f)
        fm = p.fontMetrics()
        chip_w = fm.horizontalAdvance(kind_lbl) + 16
        chip = QRectF(r.right() - chip_w - 8, r.top() + 8, chip_w, 20)
        path = QPainterPath()
        path.addRoundedRect(chip, 10, 10)
        p.fillPath(path, QColor(bg))
        p.setPen(QColor(fg))
        p.drawText(chip, Qt.AlignmentFlag.AlignCenter, kind_lbl)
        extra = idx.data(R_EXTRA) or ""
        right_w = chip_w + 16
        if extra:
            f.setBold(False)
            p.setFont(f)
            p.setPen(QColor(c["muted"]))
            ew = p.fontMetrics().horizontalAdvance(extra)
            p.drawText(QRectF(r.right() - ew - 10, r.bottom() - 22, ew + 2, 18),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, extra)
            right_w = max(right_w, ew + 18)
        # middle: title (rich text) + description
        x = tile.right() + 12
        width = r.right() - right_w - x
        doc = QTextDocument()
        doc.setDefaultFont(opt.font)
        doc.setDocumentMargin(0)
        doc.setHtml(f"<span style='color:{c['text']}; font-weight:600'>{idx.data(R_TITLE)}</span>")
        doc.setTextWidth(10000)
        p.save()
        p.setClipRect(QRectF(x, r.top(), width, r.height()))
        p.translate(x, r.top() + 7)
        doc.drawContents(p)
        p.restore()
        p.setFont(scale_font(opt.font, 0.88))
        p.setPen(QColor(c["muted"]))
        desc = p.fontMetrics().elidedText(idx.data(R_DESC) or "", Qt.TextElideMode.ElideRight, int(width))
        p.drawText(QRectF(x, r.bottom() - 22, width, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, desc)
        p.restore()


class _Popup(QListView):
    """Result list: a frameless top-level window that does not take focus. Keyboard focus always stays in the search box
    (typing continues); ↑/↓/Enter/Esc are handled from the box. The height follows the real row heights."""
    MAX_H, MIN_W = 520, 600

    def __init__(self, owner):
        super().__init__(owner)          # separate window owned by the box: deleted together with the box (never left half-alive)
        self.owner = owner
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMouseTracking(True)
        self.setUniformItemSizes(False)
        self.setVerticalScrollMode(QListView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setEditTriggers(QListView.EditTrigger.NoEditTriggers)
        self.clicked.connect(lambda i: owner._pick_row(i.row()))

    def place(self):
        """Under the search box, fitted to the screen / window; as tall as the content."""
        model = self.model()
        h = sum(self.sizeHintForRow(r) for r in range(model.rowCount())) + 2 * self.frameWidth() + 14
        h = min(self.MAX_H, max(60, h))
        w = max(self.MIN_W, self.owner.width())
        g = self.owner.mapToGlobal(self.owner.rect().bottomLeft())
        x = g.x() - (w - self.owner.width()) // 2                      # centred on the box
        win = self.owner.window()
        right = win.mapToGlobal(win.rect().topRight()).x() - 12
        left = win.mapToGlobal(win.rect().topLeft()).x() + 12
        x = max(left, min(x, right - w))
        self.setGeometry(x, g.y() + 6, w, h)

    def mouseMoveEvent(self, e):                       # the hovered row is selected (except headers)
        idx = self.indexAt(e.position().toPoint())
        if idx.isValid() and self.owner._hits[idx.row()] is not None:
            self.setCurrentIndex(idx)
        super().mouseMoveEvent(e)


class GlobalSearch(QLineEdit):
    """Emits `chosen(page, parameters)` when selected."""
    chosen = pyqtSignal(str, dict)
    LIMIT = 12
    RECENT_KEY = "search/recent"

    def __init__(self, ctx, nav: list, parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.setPlaceholderText("Ara: menü, iş, kişi, departman…")
        self.setClearButtonEnabled(True)
        self._pages = {n[0] for n in nav}              # the pages of this user's menu
        self._static = self._build_static(nav)
        self._data: list[tuple] | None = None          # product + location; reloaded when data changes
        self._hits: list[tuple | None] = []            # None = header row
        self.popup = _Popup(self)
        self.model = QStandardItemModel(self.popup)      # the model lives as long as the list
        self.popup.setModel(self.model)
        self._delegate = _Delegate(self.popup)          # must keep a reference: otherwise the Python side is deleted
        self.popup.setItemDelegate(self._delegate)
        self._style_popup()
        T.changed.connect(self._style_popup)
        self.textEdited.connect(self._update)
        self.returnPressed.connect(self._enter)
        ctx.data_changed.connect(self._invalidate)
        QShortcut(QKeySequence("Ctrl+K"), self.window() or self, activated=self._focus)
        self._hint = "Ctrl+K"
        QApplication.instance().applicationStateChanged.connect(self._app_state)
        if self.window() is not None and self.window() is not self:
            self.window().installEventFilter(self)          # close the list when the window moves / is resized

    def _app_state(self, st):
        if st != Qt.ApplicationState.ApplicationActive:      # switched to another application
            self.popup.hide()

    def eventFilter(self, obj, ev):
        from PyQt6.QtCore import QEvent
        if ev.type() in (QEvent.Type.Move, QEvent.Type.Resize, QEvent.Type.WindowStateChange, QEvent.Type.Hide):
            self.popup.hide()
        return False

    # ---- view ----
    def _style_popup(self, *_):
        c = T.c
        self.popup.setStyleSheet(
            f"QListView {{ background:{c['surface']}; color:{c['text']}; border:1px solid {c['border2']};"
            f" border-radius:8px; padding:4px; outline:0; }}"
            f"QListView::item {{ background:transparent; }}")
        self.popup.viewport().update()

    def paintEvent(self, e):
        super().paintEvent(e)
        if not self.text() and not self.hasFocus():       # shortcut hint on the right
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setFont(scale_font(self.font(), 0.8))
            w = p.fontMetrics().horizontalAdvance(self._hint) + 12
            box = QRectF(self.width() - w - 10, (self.height() - 20) / 2, w, 20)
            path = QPainterPath()
            path.addRoundedRect(box, 5, 5)
            p.fillPath(path, QColor(T.c["surface2"]))
            p.setPen(QColor(T.c["faint"]))
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, self._hint)
    # ---- sources ----
    def _build_static(self, nav):
        out = []
        for key, title, ic, perm, _, _ in nav:
            if perm is None or self.ctx.can(perm):
                out.append((title, "Sayfayı aç", ic, key, {}, norm(f"{title} {t(title)} {PAGE_WORDS.get(key, '')}"), 0, ""))
        for title, desc, ic, perm, page, params, words, kind in ACTIONS:
            if perm is None or self.ctx.can(perm):
                out.append((title, desc, ic, page, params, norm(f"{title} {desc} {words} {t(title)} {t(desc)}"), kind, ""))
        return out

    def _invalidate(self, *_):
        self._data = None

    def _load(self):
        from ..services import departments, tasks
        with self.ctx.scope() as s:
            rows = tasks.list_tasks(s, self.ctx.user, view="all", limit=3000)
            users = tasks.assignable_users(s, self.ctx.user)
            depts = departments.names(s) if "departments" in self._pages or self.ctx.can("task_all") else []
        data = [(f"#{r['id']} · {r['title']}", " · ".join(x for x in (r["department"], r["owner"], r["category"]) if x),
                 "check-square", "tasks", {"task_id": r["id"]},
                 norm(f"{r['id']} {r['title']} {r['category']} {r['owner']} {r['department']} is gorev"), 3,
                 r["status_label"]) for r in rows]
        data += [(u["name"], "Bu kişinin açık işleri", "user", "tasks", {"view": "open", "owner_id": u["id"]},
                  norm(f"{u['name']} kisi personel sorumlu"), 4, "") for u in users]
        data += [(name, "Bu departmanın açık işleri", "layers", "tasks", {"view": "open", "department_id": i},
                  norm(f"{name} departman birim"), 6, "") for i, name in depts]
        self._data = data

    # ---- arama ----
    def search(self, text: str) -> list[tuple]:
        words = norm(text).split()
        if not words:
            return []
        if self._data is None:
            self._load()
        hits = []
        for item in self._static + self._data:
            hay = item[5]
            if all(w in hay for w in words):
                title = norm(item[0])
                score = (0 if title.startswith(words[0]) else 1 if words[0] in title else 2, item[6])
                hits.append((score, item))
        hits.sort(key=lambda x: x[0])
        return [h[1] for h in hits[:self.LIMIT]]

    def _recent(self) -> list[str]:
        try:
            return json.loads(QSettings(APP_ORG, "OPERIX").value(self.RECENT_KEY, "[]") or "[]")
        except (ValueError, TypeError):
            return []

    def _remember(self, title: str):
        rec = [t for t in self._recent() if t != title]
        QSettings(APP_ORG, "OPERIX").setValue(self.RECENT_KEY, json.dumps([title] + rec[:5], ensure_ascii=False))

    def _suggestions(self) -> list[tuple]:
        """Empty box: recently used + quick actions (with header rows)."""
        if self._data is None:
            self._load()
        by_title = {it[0]: it for it in self._static + self._data}
        rec = [by_title[t] for t in self._recent() if t in by_title][:4]
        quick = [by_title[t] for t in QUICK if t in by_title and by_title[t] not in rec]
        out: list = []
        if rec:
            out += [("Son kullanılanlar",)] + rec
        if quick:
            out += [("Hızlı işlemler",)] + quick
        return out

    def _fill(self, rows: list, words: list[str]):
        self._hits = []
        self.model.clear()
        for row in rows:
            if len(row) == 1:
                it = QStandardItem()
                it.setData(t(row[0]), R_HEADER)
                it.setFlags(Qt.ItemFlag.NoItemFlags)
                self.model.appendRow(it)
                self._hits.append(None)
                continue
            title, desc, ic, page, params, hay, kind, extra = row
            title, desc = t(title), t(desc)
            it = QStandardItem(title)
            it.setData(_highlight(title, words), R_TITLE)
            it.setData(desc, R_DESC)
            it.setData(ic, R_ICON)
            it.setData(kind, R_KIND)
            it.setData(extra, R_EXTRA)
            it.setToolTip(f"{title}\n{desc}" + (f"\n{extra}" if extra else ""))
            self.model.appendRow(it)
            self._hits.append(row)
        if self.model.rowCount():
            first = next((i for i, h in enumerate(self._hits) if h is not None), -1)
            if first >= 0:
                self.popup.setCurrentIndex(self.model.index(first, 0))
            self.popup.place()
            self.popup.show()
            self.popup.scrollToTop()
        else:
            self.popup.hide()

    def _update(self, text: str):
        if not text.strip():
            return self._fill(self._suggestions(), [])
        hits = self.search(text)
        self._fill(hits or [(f"“{text.strip()}” için sonuç yok — Stok kodu, üretici kodu veya ad deneyin",)],
                   norm(text).split())

    def _move(self, step: int):
        """↑/↓: moves the selection skipping header rows (wraps at the ends)."""
        rows = [i for i, h in enumerate(self._hits) if h is not None]
        if not rows:
            return
        cur = self.popup.currentIndex().row()
        pos = rows.index(cur) if cur in rows else (-1 if step > 0 else 0)
        nxt = rows[(pos + step) % len(rows)]
        self.popup.setCurrentIndex(self.model.index(nxt, 0))
        self.popup.scrollTo(self.model.index(nxt, 0))

    def _pick_row(self, row: int):
        if 0 <= row < len(self._hits) and self._hits[row] is not None:
            title, _, _, page, params, *_ = self._hits[row]
            self.popup.hide()
            self._hits = []
            self._remember(title)
            QTimer.singleShot(0, self.clear)          # also clear the text written by the completer
            self.clearFocus()
            self.chosen.emit(page, dict(params))

    def _enter(self):
        if not any(self._hits) and self.text().strip():
            self._update(self.text())
        if any(self._hits):
            row = self.popup.currentIndex().row() if self.popup.isVisible() else -1
            if row < 0 or self._hits[row] is None:
                row = next(i for i, h in enumerate(self._hits) if h is not None)
            self._pick_row(row)

    def focusInEvent(self, e):
        super().focusInEvent(e)
        if not self.text().strip():
            QTimer.singleShot(0, lambda: self._update(""))

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key.Key_Escape:
            self.popup.hide()
            self.clear()
            self.clearFocus()
            return
        if self.popup.isVisible() and k in (Qt.Key.Key_Down, Qt.Key.Key_Up, Qt.Key.Key_PageDown, Qt.Key.Key_PageUp):
            self._move({Qt.Key.Key_Down: 1, Qt.Key.Key_Up: -1, Qt.Key.Key_PageDown: 5, Qt.Key.Key_PageUp: -5}[k])
            return
        if k == Qt.Key.Key_Down and not self.popup.isVisible():
            self._update(self.text())
            return
        super().keyPressEvent(e)

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        # short delay so a click on the list is handled; then close if focus is not in the box
        QTimer.singleShot(150, lambda: None if self.hasFocus() else self.popup.hide())

    def hideEvent(self, e):
        self.popup.hide()
        super().hideEvent(e)

    def _focus(self):
        self.setFocus()
        self.selectAll()
        self._update(self.text())
