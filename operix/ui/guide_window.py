# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The user guide in a window of the program: the chapters on the left (with search), the chapter with its pictures
on the right, previous / next, and the same guide in the browser for printing. Reads docs/USER_GUIDE.<lang>.md —
the same source as the one-file HTML of the web."""
from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices, QImageReader, QKeySequence, QShortcut
from PyQt6.QtWidgets import (QDialog, QHBoxLayout, QLineEdit, QSplitter, QTextBrowser, QTreeWidget, QTreeWidgetItem,
                             QVBoxLayout, QWidget)

from .. import guide, i18n
from ..help import app_base, guide_file
from ..i18n import t
from .theme import T
from .widgets import button, label

COVER = 0                                       # the page with the contents


class GuideWindow(QDialog):
    def __init__(self, parent, doc: dict, lang: str | None = None):
        super().__init__(parent)
        self.doc, self.lang = doc, lang or i18n.LANG
        self.chapters = {c["num"]: c for c in doc["chapters"]}
        self.order = [COVER] + [c["num"] for c in doc["chapters"]]
        self.words = {c["num"]: guide.plain(c) for c in doc["chapters"]}
        self.current = COVER
        self.setWindowTitle(f"OPERIX — {t('Kullanım kılavuzu')}")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowMinMaxButtonsHint
                            | Qt.WindowType.WindowCloseButtonHint)
        self.resize(1280, 860)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)
        split = QSplitter(Qt.Orientation.Horizontal)
        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 6, 0)
        sl.setSpacing(8)
        sl.addWidget(label(doc["title"].split("—")[-1].strip(), h2=True))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Bölüm ara…")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._open_first)
        sl.addWidget(self.search)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(10)
        self.tree.itemClicked.connect(self._picked)
        self.tree.currentItemChanged.connect(lambda cur, _prev: self._picked(cur))
        sl.addWidget(self.tree, 1)
        self.none = label("Bölüm bulunamadı", muted=True)
        self.none.hide()
        sl.addWidget(self.none)
        split.addWidget(side)
        self.view = QTextBrowser()
        self.view.setOpenLinks(False)
        self.view.anchorClicked.connect(self._link)
        split.addWidget(self.view)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([300, 980])
        lay.addWidget(split, 1)
        row = QHBoxLayout()
        self.prev = button("Önceki", "chevron-left")
        self.prev.clicked.connect(lambda: self._step(-1))
        self.next = button("Sonraki", "chevron-right")
        self.next.clicked.connect(lambda: self._step(1))
        row.addWidget(self.prev)
        row.addWidget(self.next)
        row.addStretch(1)
        web = button("Tarayıcıda aç / yazdır", "printer")
        web.clicked.connect(self.open_in_browser)
        web.setVisible(guide_file(self.lang).is_file())
        row.addWidget(web)
        close = button("Kapat", variant="primary")
        close.clicked.connect(self.close)
        row.addWidget(close)
        lay.addLayout(row)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: (self.search.setFocus(), self.search.selectAll()))
        QShortcut(QKeySequence("Alt+Left"), self, activated=lambda: self._step(-1))
        QShortcut(QKeySequence("Alt+Right"), self, activated=lambda: self._step(1))
        self._items = {}
        self._fill_tree()
        self._style()
        self._relayout = QTimer(self, singleShot=True, interval=150, timeout=lambda: self.show_page(self.current))
        self.show_page(COVER)

    # ------------------------------------------------------------ the chapter list
    def _fill_tree(self):
        bold = self.tree.font()
        bold.setBold(True)
        top = QTreeWidgetItem([t("İçindekiler")])
        top.setData(0, Qt.ItemDataRole.UserRole, COVER)
        top.setFont(0, bold)
        self.tree.addTopLevelItem(top)
        self._items[COVER] = top
        group = None
        for c in self.doc["chapters"]:
            if group is None or group.text(0) != c["group"]:
                group = QTreeWidgetItem([c["group"]])
                group.setFlags(Qt.ItemFlag.ItemIsEnabled)
                group.setFont(0, bold)
                group.setForeground(0, self.palette().placeholderText())
                self.tree.addTopLevelItem(group)
            it = QTreeWidgetItem([f"{c['num']:02d}   {c['title']}"])
            it.setData(0, Qt.ItemDataRole.UserRole, c["num"])
            it.setToolTip(0, c["title"])
            group.addChild(it)
            self._items[c["num"]] = it
        self.tree.expandAll()

    def _filter(self, text: str):
        q = text.strip().lower()
        shown = 0
        for i in range(self.tree.topLevelItemCount()):
            top = self.tree.topLevelItem(i)
            if top.childCount() == 0:                      # the contents
                top.setHidden(bool(q))
                continue
            visible = 0
            for k in range(top.childCount()):
                it = top.child(k)
                hit = not q or q in self.words[it.data(0, Qt.ItemDataRole.UserRole)]
                it.setHidden(not hit)
                visible += hit
            top.setHidden(visible == 0)
            shown += visible
        self.none.setVisible(shown == 0)

    def _open_first(self):
        for num in self.order[1:]:
            if not self._items[num].isHidden():
                self.show_page(num)
                return

    def _picked(self, item):
        if item is None:
            return
        num = item.data(0, Qt.ItemDataRole.UserRole)
        if num is not None and num != self.current:
            self.show_page(num)

    def _step(self, d: int):
        i = self.order.index(self.current) + d
        if 0 <= i < len(self.order):
            self.show_page(self.order[i])

    # ------------------------------------------------------------ the page
    def _width(self) -> int:
        return max(420, self.view.viewport().width() - 70)

    def _picture(self, src: str, caption: str) -> str:
        path = (app_base() / "docs" / src).resolve()
        size = QImageReader(str(path)).size()
        if not size.isValid():
            return f"<p class='cap'>{guide.inline(caption)}</p>"
        w = min(size.width(), self._width())
        return (f"<table class='pic' align='center' cellspacing='0' cellpadding='0' border='1'><tr><td>"
                f"<img src='{QUrl.fromLocalFile(str(path)).toString()}' width='{w}' "
                f"height='{int(size.height() * w / size.width())}'></td></tr></table>"
                f"<p align='center' class='cap'>{guide.inline(caption)}</p>")

    def _cover(self) -> str:
        d = self.doc
        n = len(d["chapters"])
        pics = sum(1 for c in d["chapters"] for ln in c["md"] if ln.strip().startswith("!["))
        out = [f"<h1>{guide.inline(d['title'].split('—')[-1].strip())}</h1>",
               f"<p class='sub'>{guide.inline(d['subtitle'])}</p>",
               f"<p class='cap'>{t('{} bölüm · {} ekran görüntüsü').replace('{}', str(n), 1).replace('{}', str(pics), 1)}</p>"]
        if d["note"]:
            out.append(guide._box([f"> {d['note']}"], "qt"))
        group = None
        for c in d["chapters"]:
            if c["group"] != group:
                if group is not None:
                    out.append("</table>")
                group = c["group"]
                out.append(f"<h3>{guide.inline(group)}</h3><table cellspacing='0' cellpadding='3'>")
            parts = " · ".join(f"<a href='#{pid}'>{guide.inline(x)}</a>" for pid, x in c["parts"])
            out.append(f"<tr><td class='num'>{c['num']:02d}</td><td><a class='ch' href='#ch-{c['num']}'><b>"
                       f"{guide.inline(c['title'])}</b></a>" + (f"<br><span class='parts'>{parts}</span>" if parts else "")
                       + "</td></tr>")
        out.append("</table>")
        return "".join(out)

    def show_page(self, num: int, anchor: str = ""):
        self.current = num
        if num == COVER:
            body = self._cover()
        else:
            c = self.chapters[num]
            body = (f"<p class='eyebrow'>{c['num']:02d} · {guide.inline(c['group'])}</p><h1>{guide.inline(c['title'])}</h1>"
                    + guide.render_body(c, self._picture, "qt"))
        self.view.setHtml(body)
        item = self._items.get(num)
        if item is not None and self.tree.currentItem() is not item:
            self.tree.blockSignals(True)
            self.tree.setCurrentItem(item)
            self.tree.blockSignals(False)
        i = self.order.index(num)
        self.prev.setEnabled(i > 0)
        self.next.setEnabled(i < len(self.order) - 1)
        q = self.search.text().strip()
        if anchor:
            self.view.scrollToAnchor(anchor)
        elif q and num != COVER:
            self.view.find(q)                               # the first place the searched word appears
        else:
            self.view.verticalScrollBar().setValue(0)

    def _link(self, url: QUrl):
        frag = url.fragment() if url.scheme() == "" and url.path() == "" else ""
        if frag.startswith("ch-"):
            bits = frag.split("-")
            if len(bits) >= 2 and bits[1].isdigit() and int(bits[1]) in self.chapters:
                self.show_page(int(bits[1]), frag if len(bits) > 2 else "")
            return
        if url.scheme() in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)

    def open_in_browser(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(guide_file(self.lang))))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "_relayout"):
            self._relayout.start()                         # the pictures fit the new width

    # ------------------------------------------------------------ the look
    def _style(self):
        c = T.c
        accent = {"tip": (c["success"], c["success_soft"]), "warn": (c["warning"], c["warning_soft"]),
                  "rule": (c["primary"], c["primary_soft"]), "note": (c["faint"], c["surface2"]),
                  "example": (c["chart"][4], c["surface2"])}
        css = [f"body {{ color:{c['text']}; font-size:14px; }}",
               f"h1 {{ font-size:24px; margin:2px 0 10px 0; color:{c['text']}; }}",
               f"h3 {{ font-size:17px; margin:22px 0 6px 0; color:{c['text']}; }}",
               "p { margin:0 0 9px 0; line-height:150%; } li { margin:3px 0; line-height:145%; }",
               f"p.eyebrow {{ color:{c['primary']}; font-size:12px; font-weight:600; margin:0; }}",
               f"p.sub {{ color:{c['muted']}; font-size:15px; }} p.cap, span.parts, td.num {{ color:{c['muted']}; font-size:12px; }}",
               f"a {{ color:{c['primary']}; text-decoration:none; }}",
               f"code, kbd {{ background:{c['surface2']}; font-family:Consolas; font-size:13px; }}",
               f"table.t {{ border-collapse:collapse; margin:6px 0 14px 0; border:1px solid {c['border']}; }}",
               f"table.t th {{ background:{c['primary']}; color:{c['on_primary']}; text-align:left; font-weight:600; }}",
               f"table.t td {{ border-top:1px solid {c['border']}; }} tr.odd td {{ background:{c['surface2']}; }}",
               "table.box { margin:8px 0 12px 0; }",
               f"table.pic {{ margin:14px 0 4px 0; border-style:solid; border-color:{c['border2']}; }}"]
        for kind, (bar, bg) in accent.items():
            css.append(f"td.bar-{kind} {{ background:{bar}; }} td.bg-{kind} {{ background:{bg}; }}")
        self.view.document().setDefaultStyleSheet("".join(css))
        self.view.setStyleSheet(f"QTextBrowser {{ background:{c['surface']}; border:1px solid {c['border']};"
                                " border-radius:8px; padding:16px 22px; }")


def open_guide(parent, lang: str | None = None) -> GuideWindow | None:
    """The guide window (one per main window: shown again when already open); None when the source is missing."""
    lang = lang or i18n.LANG
    win = getattr(parent, "_guide_window", None)
    if win is not None and win.lang == lang:
        win.showNormal()
        win.raise_()
        win.activateWindow()
        return win
    doc = guide.load(lang)
    if not doc or not doc["chapters"]:
        return None
    win = GuideWindow(parent, doc, lang)
    win.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    win.destroyed.connect(lambda *_: setattr(parent, "_guide_window", None))
    parent._guide_window = win
    win.show()
    return win
