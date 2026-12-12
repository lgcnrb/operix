# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Main window: sidebar, top bar and page stack."""
import importlib
from datetime import datetime
from PyQt6.QtCore import QPoint, QSettings, Qt, pyqtSignal
from PyQt6.QtGui import QFontMetrics, QKeySequence, QShortcut
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMenu, QPushButton,
                             QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)

from .. import i18n
from ..config import APP_NAME, APP_ORG, APP_TAGLINE
from ..navigation import NAV, SECTION_OF, SECTIONS
from . import icons
from .base import Context
from .login import ChangePasswordDialog
from .theme import T, apply_theme
from .widgets import button, label

SIDEBAR_W, SIDEBAR_MINI = 224, 68
TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
TR_DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def today_tr() -> str:
    d = datetime.now()
    if i18n.LANG != "tr":
        return f"{i18n.t(TR_DAYS[d.weekday()])}, {i18n.t(TR_MONTHS[d.month - 1])} {d.day}, {d.year}"
    return f"{d.day} {TR_MONTHS[d.month - 1]} {d.year}, {TR_DAYS[d.weekday()]}"


class MainWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, ctx: Context, app: QApplication):
        super().__init__()
        self.ctx, self.app = ctx, app
        from ..db import get_setting
        with ctx.scope() as s:                              # company name: installer wizard / Settings
            self.company = get_setting(s, "company_name", "")
        from ..i18n import t as _t
        self.setWindowTitle(" — ".join(x for x in (_t(APP_NAME), self.company, ctx.user['full_name']) if x))
        scr = (app.primaryScreen() or QApplication.primaryScreen()).availableGeometry()
        width, height = max(1, scr.width() - 40), max(1, scr.height() - 60)
        self.setMinimumSize(min(1100, width), min(700, height))
        self.resize(min(1480, width), min(920, height))
        self.move(scr.center() - self.rect().center())   # open in the middle of the screen
        self.pages: dict[str, QWidget] = {}
        self.nav_buttons: dict[str, QPushButton] = {}
        self.current = ""
        from .notify import NotificationCenter
        self.notices = NotificationCenter(self)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._sidebar())
        right = QVBoxLayout()
        right.setSpacing(0)
        root.addLayout(right, 1)              # attach to the window first: so the widgets put inside do not stay parentless
        right.addWidget(self._topbar())
        right.addWidget(self._alertbar())
        self._refresh_alerts()                # show / hide after the banner is placed: so it does not flash as a separate window
        self.stack = QStackedWidget()
        right.addWidget(self.stack, 1)

        from .notify import ToastHost
        self.toasts = ToastHost(self)
        ctx.notified.connect(self._on_notice)
        ctx.navigate.connect(self.go)
        T.changed.connect(self._restyle_icons)
        T.changed.connect(self._update_badges_layout)
        from ..navigation import start_page
        self.go(start_page(ctx.user))
        if ctx.can("settings"):                  # administrator: data consistency check at start-up
            from PyQt6.QtCore import QTimer
            self._audit_timer = QTimer(self, singleShot=True)     # tied to the window: does not run once the window is closed
            self._audit_timer.timeout.connect(self._startup_audit)
            self._audit_timer.start(1200)
        # reminders, email and backup are background tasks (ui/background.py): even without a session
        if ctx.user.get("must_change"):
            self.change_password(forced=True)

    closed = pyqtSignal()                 # window closed (the app may continue in the background)

    def closeEvent(self, e):
        super().closeEvent(e)
        if getattr(self, "_watch", None) is not None:
            self._watch_timer.stop()
            self._watch.close()
        self.closed.emit()

    # ---------- sidebar ----------
    def _sidebar(self) -> QWidget:
        from PyQt6.QtWidgets import QScrollArea
        sb = QWidget()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(SIDEBAR_W)
        self.sidebar = sb
        lay = QVBoxLayout(sb)
        lay.setContentsMargins(14, 18, 14, 14)
        lay.setSpacing(4)
        brand = QHBoxLayout()
        brand.setSpacing(10)
        logo = QLabel()
        logo.setFixedSize(40, 40)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        from .app_icon import bind_logo
        bind_logo(logo, 40)                                   # in the accent colour, follows the theme
        brand.addWidget(logo)
        self.brand_text = QWidget()
        col = QVBoxLayout(self.brand_text)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        t = QLabel(APP_NAME)
        t.setObjectName("brandTitle")
        t.setWordWrap(True)                                  # a long name or company does not fit on one line
        s = QLabel(self.company or APP_TAGLINE)
        s.setObjectName("brandSub")
        self.brand_sub = s
        col.addWidget(t)
        col.addWidget(s)
        brand.addWidget(self.brand_text, 1)
        lay.addLayout(brand)
        lay.addSpacing(10)

        # sectioned, scrollable menu (everything reachable on small screens too)
        scroll = QScrollArea()
        scroll.setObjectName("navScroll")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        body.setObjectName("navBody")
        nl = QVBoxLayout(body)
        nl.setContentsMargins(0, 0, 0, 0)
        nl.setSpacing(2)
        self.nav_titles: dict[str, str] = {}
        self.nav_badges: dict[str, QLabel] = {}
        self.section_labels: list[QLabel] = []
        meta = {n[0]: n for n in NAV}
        from ..navigation import hosted_for, pages_for
        mine = set(pages_for(self.ctx.user))               # the administrator's choice for this user / role default
        self.hosted = hosted_for(self.ctx.user)            # pages shown inside another page (e.g. Audit log in Users)
        for sec, keys in SECTIONS:
            keys = [k for k in keys if (not meta[k][3] or self.ctx.can(meta[k][3])) and k in mine
                    and k not in self.hosted]
            if not keys:
                continue
            h = QLabel(i18n.t(sec).upper())
            h.setObjectName("navSection")
            nl.addWidget(h)
            self.section_labels.append(h)
            for key in keys:
                title = meta[key][1]
                b = QPushButton(f"  {title}")
                b.setProperty("nav", True)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(lambda _=False, k=key: self.go(k))
                bl = QHBoxLayout(b)                       # counter badge on the right (e.g. overdue tasks)
                bl.setContentsMargins(0, 0, 10, 0)
                bl.addStretch(1)
                badge = QLabel()
                badge.setObjectName("navBadge")
                badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
                badge.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                badge.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
                badge.hide()
                bl.addWidget(badge, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                nl.addWidget(b)
                self.nav_buttons[key] = b
                self.nav_titles[key] = title
                self.nav_badges[key] = badge
                n = len(self.nav_buttons)
                tip = f"{title}" + (f"  (Ctrl+{n})" if n <= 9 else "")
                b.setToolTip(tip)
                b.setProperty("tip", tip)
                if n <= 9:                                # Ctrl+1…9: quick switch between pages (menu order)
                    QShortcut(QKeySequence(f"Ctrl+{n}"), self, activated=lambda k=key: self.go(k))
        nl.addStretch(1)
        scroll.setWidget(body)
        lay.addWidget(scroll, 1)
        QShortcut(QKeySequence("F5"), self, activated=self._refresh_current)
        QShortcut(QKeySequence("F1"), self, activated=self.show_shortcuts)
        QShortcut(QKeySequence("Ctrl+B"), self, activated=self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=self._focus_page_search)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self._new_task)
        self.collapse_btn = QPushButton()
        self.collapse_btn.setProperty("nav", True)
        self.collapse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.collapse_btn.setToolTip("Menüyü daralt / genişlet  (Ctrl+B)")
        self.collapse_btn.clicked.connect(self.toggle_sidebar)
        lay.addWidget(self.collapse_btn)
        chip = QWidget()
        chip.setObjectName("userChip")
        cl = QHBoxLayout(chip)
        cl.setContentsMargins(12, 10, 8, 10)
        av = QLabel(self._initials())
        av.setFixedSize(34, 34)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar = av                                  # colours follow the theme (_restyle_icons)
        cl.addWidget(av)
        info = QVBoxLayout()
        info.setSpacing(0)
        full = self.ctx.user["full_name"]
        nm = QLabel(QFontMetrics(self.font()).elidedText(full, Qt.TextElideMode.ElideRight, 118))
        nm.setToolTip(full)
        nm.setStyleSheet("font-weight:600;")
        rl = QLabel(self.ctx.user["role_label"])
        rl.setObjectName("userRole")
        info.addWidget(nm)
        info.addWidget(rl)
        self.user_info = QWidget()
        self.user_info.setLayout(info)
        cl.addWidget(self.user_info, 1)
        menu_btn = QPushButton()
        menu_btn.setProperty("variant", "ghost")
        menu_btn.setFixedSize(30, 30)
        menu_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        menu_btn.setToolTip("Hesap")
        menu_btn.clicked.connect(lambda: self._user_menu(menu_btn))
        av.mousePressEvent = lambda e: self._user_menu(av)     # also when clicking the avatar in the collapsed menu
        av.setCursor(Qt.CursorShape.PointingHandCursor)
        self.user_menu_btn = menu_btn
        cl.addWidget(menu_btn)
        self.user_chip_layout = cl
        lay.addWidget(chip)
        self.collapsed = QSettings(APP_ORG, "OPERIX").value("ui/sidebar_collapsed", "false") == "true"
        self._apply_sidebar()
        self._restyle_icons()
        return sb

    def toggle_sidebar(self):
        self.collapsed = not self.collapsed
        QSettings(APP_ORG, "OPERIX").setValue("ui/sidebar_collapsed", "true" if self.collapsed else "false")
        self._apply_sidebar()

    def _apply_sidebar(self):
        """Wide (icon + text + section titles) ↔ narrow (icons only; names in tooltips)."""
        mini = self.collapsed
        self.sidebar.setFixedWidth(SIDEBAR_MINI if mini else SIDEBAR_W)
        self.brand_text.setVisible(not mini)
        self.user_info.setVisible(not mini)
        self.user_menu_btn.setVisible(not mini)
        self.user_chip_layout.setContentsMargins(*((7, 8, 7, 8) if mini else (12, 10, 8, 10)))
        for h in self.section_labels:
            h.setVisible(not mini)
        for key, b in self.nav_buttons.items():
            b.setText("" if mini else f"  {self.nav_titles[key]}")
            b.setProperty("mini", mini)
            b.style().unpolish(b)
            b.style().polish(b)
        self.collapse_btn.setText("" if mini else "  Menüyü daralt")
        self.collapse_btn.setProperty("mini", mini)
        self.collapse_btn.style().unpolish(self.collapse_btn)
        self.collapse_btn.style().polish(self.collapse_btn)
        self.collapse_btn.setIcon(icons.icon("chevrons-right" if mini else "chevrons-left", T.c["sidebar_text"], 18))
        self._update_badges_layout()

    def _update_badges_layout(self):
        mini = getattr(self, "collapsed", False)
        for badge in self.nav_badges.values():        # a dot instead of a badge in the narrow menu
            n = badge.property("count") or 0
            if badge.property("dot") != mini:
                badge.setProperty("dot", mini)
                badge.style().unpolish(badge)
                badge.style().polish(badge)
            text = "" if mini else "999+" if n > 999 else str(n)
            badge.setText(text)
            # Measure glyphs only. QLabel.sizeHint() includes the current QSS box and can
            # keep a stale layout width when the app stylesheet is replaced.
            width = max(20, badge.fontMetrics().horizontalAdvance(text) + 10)
            badge.setFixedSize(*((8, 8) if mini else (width, 20)))
            badge.setVisible(bool(n))

    def set_nav_badge(self, key: str, count: int, tip: str = ""):
        badge = self.nav_badges.get(key)
        if badge is None:
            return
        badge.setProperty("count", count)
        badge.setToolTip(tip)
        b = self.nav_buttons[key]
        b.setToolTip(b.property("tip") + (f"\n{count}" + (f" · {tip}" if tip else "") if count else ""))
        self._update_badges_layout()

    def _initials(self) -> str:
        parts = self.ctx.user["full_name"].split()
        return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()

    def _user_menu(self, anchor: QWidget):
        m = QMenu(self)
        from PyQt6.QtWidgets import QWidgetAction
        from ..config import ROLES
        head = QWidget()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(12, 8, 16, 8)
        hl.setSpacing(10)
        av = QLabel(self._initials())
        av.setFixedSize(36, 36)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setStyleSheet(f"background:{T.c['primary']}; color:{T.c.get('on_primary', '#FFFFFF')}; border-radius:18px; font-weight:700;")
        hl.addWidget(av)
        col = QVBoxLayout()
        col.setSpacing(0)
        nm = QLabel(self.ctx.user["full_name"])
        nm.setStyleSheet(f"font-weight:700; color:{T.c['text']};")
        rl = QLabel(f"{self.ctx.user['username']} · {ROLES.get(self.ctx.user['role'], self.ctx.user['role'])}")
        rl.setStyleSheet(f"color:{T.c['muted']}; font-size:12px;")
        col.addWidget(nm)
        col.addWidget(rl)
        hl.addLayout(col, 1)
        wa = QWidgetAction(m)
        wa.setDefaultWidget(head)
        m.addAction(wa)
        m.addSeparator()
        mc = T.c["muted"]
        if self.ctx.can("settings") or "settings" in self.nav_buttons:
            m.addAction(icons.icon("sliders", mc, 16), "Ayarlar", lambda: self.go("settings", {"section": "general"}))
        m.addAction(icons.icon("sun" if T.is_dark else "moon", mc, 16),
                    "Açık temaya geç" if T.is_dark else "Koyu temaya geç", self.toggle_theme)
        m.addAction(icons.icon("list", mc, 16), "Klavye kısayolları\tF1", self.show_shortcuts)
        m.addAction(icons.icon("info", mc, 16), "Kullanım kılavuzu", self.show_manual)
        m.addAction(icons.icon("lock", mc, 16), "Parola değiştir", lambda: self.change_password())
        m.addSeparator()
        m.addAction(icons.icon("logout", T.c["danger"], 16), "Çıkış yap", self.logout_requested.emit)
        # bottom left: the menu opens ABOVE the button (so it does not go off the screen / taskbar)
        h = m.sizeHint().height()
        top_left = anchor.mapToGlobal(anchor.rect().topLeft())
        scr = anchor.screen().availableGeometry()
        y = top_left.y() - h - 6
        if y < scr.top():
            y = anchor.mapToGlobal(anchor.rect().bottomLeft()).y() + 6
        x = min(top_left.x(), scr.right() - m.sizeHint().width() - 8)
        m.exec(QPoint(x, y))

    SHORTCUTS = [("Ctrl+K", "Genel arama (menü, iş, kişi, birim)"), ("Ctrl+N", "Yeni iş aç / iş öner"),
                 ("Ctrl+1 … Ctrl+9", "Menüdeki sayfalara geç"),
                 ("Ctrl+B", "Kenar menüsünü daralt / genişlet"), ("Ctrl+F", "Açık sayfada ara"),
                 ("F5", "Sayfayı ve uyarıları yenile"),
                 ("F1", "Bu pencere"), ("Enter", "Okutulan / seçilen kaydı aç, formu kaydet"),
                 ("↑ ↓", "Arama sonuçlarında gezin"), ("Esc", "Aramayı / açılır pencereyi kapat"),
                 ("Ctrl+C", "Tabloda seçili satırları kopyala")]

    def _new_task(self):
        if self.ctx.can("task_create") or self.ctx.can("task_propose"):
            self.go("tasks", {"new": True})

    def show_manual(self):
        """The user guide in a window of the program (guide_window.py: chapters, search, pictures); the browser and
        then a plain window are the fallbacks when the guide's source is missing."""
        from .guide_window import open_guide
        if open_guide(self) is not None:
            return
        from ..help import manual_html
        from ..i18n import LANG
        from ..paths import data_home
        html = manual_html()
        try:
            from PyQt6.QtCore import QUrl
            from PyQt6.QtGui import QDesktopServices
            folder = data_home() / "guide"
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"OPERIX_Kullanim_Kilavuzu_{LANG}.html"
            path.write_text(html, encoding="utf-8")
            if QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
                return
        except OSError:
            pass
        from .base import show_html
        show_html(self, "Kullanım kılavuzu", html, export=True)

    def show_shortcuts(self):
        from PyQt6.QtWidgets import QDialog, QGridLayout
        from .widgets import Card, dialog_header, divider
        dlg = QDialog(self)
        dlg.setWindowTitle("Klavye kısayolları")
        dlg.setMinimumWidth(460)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(10)
        lay.addWidget(dialog_header("Klavye kısayolları", "Hızlı gezinme ve günlük işlemler", "list"))
        card = Card()
        g = QGridLayout()
        g.setHorizontalSpacing(18)
        g.setVerticalSpacing(8)
        for i, (k, d) in enumerate(self.SHORTCUTS):
            kl = QLabel(k)
            kl.setStyleSheet(f"background:{T.c['surface2']}; border:1px solid {T.c['border2']}; border-radius:6px;"
                             f" padding:3px 8px; font-weight:700; font-family:Consolas, monospace;")
            g.addWidget(kl, i, 0, Qt.AlignmentFlag.AlignLeft)
            g.addWidget(label(d), i, 1)
        card.body.addLayout(g)
        lay.addWidget(card)
        lay.addWidget(divider())
        ok = button("Kapat", variant="primary")
        ok.clicked.connect(dlg.accept)
        lay.addWidget(ok, 0, Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def change_password(self, forced=False):
        dlg = ChangePasswordDialog(self.ctx.engine, self.ctx.user, forced, self)
        if dlg.exec():
            self.ctx.ok("Parolanız güncellendi")
        elif forced:
            self.logout_requested.emit()

    # ---------- top bar ----------
    def _topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("topbar")
        bar.setFixedHeight(64)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(28, 0, 24, 0)
        lay.setSpacing(12)
        self.crumb = label("", h2=True)
        lay.addWidget(self.crumb)
        lay.addStretch(1)
        from .global_search import GlobalSearch
        self.search = GlobalSearch(self.ctx, [n for n in NAV if n[0] in self.nav_buttons], self)
        self.search.setMinimumWidth(200)             # gives way in a small window: it lay over the date
        self.search.setMaximumWidth(420)
        self.search.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.search.setMinimumHeight(38)
        self.search.addAction(icons.icon("search", T.c["faint"], 16), QLineEdit.ActionPosition.LeadingPosition)
        self.search.chosen.connect(self.go)
        lay.addWidget(self.search, 100)
        lay.addStretch(1)
        lay.addWidget(label(today_tr(), muted=True))
        from .notify import BellButton, NotificationPanel
        self.bell = BellButton(self.notices)
        self.notif_panel = NotificationPanel(
            self.notices, self, (lambda: self.go("settings", {"section": "notify"})) if self.ctx.can("settings") else None)
        self.bell.clicked.connect(lambda: self.notif_panel.popup_at(self.bell))
        lay.addWidget(self.bell)
        self.theme_btn = QPushButton()
        self.theme_btn.setProperty("variant", "ghost")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.setToolTip("Açık / koyu tema")
        self.theme_btn.setFixedSize(38, 38)
        self.theme_btn.clicked.connect(self.toggle_theme)
        lay.addWidget(self.theme_btn)
        return bar

    # ---------- task banner ----------
    def _alertbar(self) -> QWidget:
        """On the dashboard: the user's overdue tasks and (managers) the tasks waiting for their approval. Refreshed on
        every data change, also on changes made elsewhere (web UI, another computer on the same database)."""
        self.alert = QWidget()
        self.alert.setObjectName("alertBar")
        lay = QHBoxLayout(self.alert)
        lay.setContentsMargins(28, 6, 24, 6)
        lay.setSpacing(8)
        self.alert_rows = {}
        self.alert_boxes = {}
        for key, btn_text, icon in (("overdue", "Geciken işler", "alert"), ("waiting", "Onay bekleyenler", "check")):
            box = QWidget()                              # each alert in its own thin box (coloured left edge)
            box.setObjectName(f"alert_{key}")
            box.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            row = QHBoxLayout(box)
            row.setContentsMargins(12, 5, 6, 5)
            row.setSpacing(10)
            lb = label("")
            lb.setTextFormat(Qt.TextFormat.RichText)
            lb.setStyleSheet("background:transparent;")
            lb.setMinimumWidth(60)
            policy = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            policy.setHeightForWidth(True)               # a narrow window: the text goes on in a second line
            lb.setSizePolicy(policy)
            lb.setWordWrap(True)
            b = button(btn_text, icon, size=15)
            b.setFixedHeight(30)
            b.setStyleSheet("padding: 0px 10px;")        # do not cut off the text in the thin banner
            b.clicked.connect(lambda _=False, k=key: self.go("tasks", {"view": k}))
            row.addWidget(lb, 1)
            row.addWidget(b)
            lay.addWidget(box, 1)
            self.alert_rows[key] = (lb, b)
            self.alert_boxes[key] = box
        self.ctx.data_changed.connect(self._refresh_alerts)
        T.changed.connect(self._refresh_alerts)
        # changes made elsewhere (web UI, another computer on the same database): badges, banners and the visible
        # page are refreshed within a few seconds — pages stay in sync without pressing anything
        from PyQt6.QtCore import QTimer
        from ..services import changes
        self._watch = changes.Watcher(self.ctx.engine)
        self._seen = self._watch.poll()
        self.ctx.data_changed.connect(self._absorb_own_change)
        self._watch_timer = QTimer(self)
        self._watch_timer.timeout.connect(self._check_external_change)
        self._watch_timer.start(4000)
        return self.alert                     # first fill after it is placed in the window (inside __init__)

    def _absorb_own_change(self):
        """A change made in this window is already shown: not refreshed a second time by the watcher."""
        self._seen = self._watch.poll()

    def _check_external_change(self):
        if self._watch.poll() == self._seen:
            return
        self._seen = self._watch.counter
        self._refresh_alerts()
        cur = self.stack.currentWidget()
        for page in self.pages.values():
            if page is cur:
                live = getattr(page, "external_change", None)
                (live or page._on_change)()           # the visible page: its own light refresh if it has one
            elif hasattr(page, "_dirty"):
                page._dirty = True                    # the others refresh when they are shown

    def _show_alerts(self):
        """The banners belong to the dashboard: on other pages they would only take room and be ignored."""
        self.alert.setVisible(any(getattr(self, "_alert_on", ())) and getattr(self, "current", "dashboard") == "dashboard")

    def _refresh_alerts(self):
        from ..services import tasks
        try:
            with self.ctx.scope() as s:
                mine_late = len(tasks.list_tasks(s, self.ctx.user, view="overdue", owner_id=self.ctx.user["id"]))
                late = len(tasks.list_tasks(s, self.ctx.user, view="overdue"))
                waiting = tasks.to_decide(s, self.ctx.user)
        except Exception:  # noqa: BLE001 — a banner must never stop the window
            import logging
            logging.getLogger("operix.ui").exception("task banner could not be refreshed")
            return
        self.set_nav_badge("tasks", late, "geciken iş")
        fg_w, bg_w = T.tone("warning")
        fg_d, bg_d = T.tone("danger")
        lb, _b = self.alert_rows["overdue"]
        mine = f" · <b>{mine_late}</b> tanesi size atanmış" if mine_late else ""
        lb.setText(f"<span style='color:{fg_d}; font-weight:700'>⛔ Gecikme:</span> <b>{late}</b> iş "
                   f"termini geçti{mine}")
        lb, _b = self.alert_rows["waiting"]
        lb.setText(f"<span style='color:{fg_w}; font-weight:700'>✔ Onay:</span> <b>{len(waiting)}</b> tamamlanan iş "
                   "onayınızı bekliyor")
        self._alert_on = (bool(late), bool(waiting))
        self.alert_boxes["overdue"].setVisible(bool(late))
        self.alert_boxes["waiting"].setVisible(bool(waiting))
        self._show_alerts()
        self._notify_tasks()
        c = T.c
        self.alert.setStyleSheet(
            f"#alertBar {{ background:{c['bg']}; border-bottom:1px solid {c['border']}; }}"
            f"#alert_waiting {{ background:{bg_w}; border:1px solid {c['border']}; border-left:4px solid {fg_w};"
            f" border-radius:8px; }}"
            f"#alert_overdue {{ background:{bg_d}; border:1px solid {c['border']}; border-left:4px solid {fg_d};"
            f" border-radius:8px; }}")

    def toggle_theme(self):
        from .theme import COUNTERPART
        name = COUNTERPART.get(T.name, "light" if T.is_dark else "dark")   # light ↔ dark (VS Light ↔ VS Dark …)
        apply_theme(self.app, name)
        QSettings(APP_ORG, "OPERIX").setValue("theme", name)

    def _restyle_icons(self):
        if hasattr(self, "collapse_btn"):
            self.collapse_btn.setIcon(icons.icon("chevrons-right" if self.collapsed else "chevrons-left",
                                                 T.c["sidebar_text"], 18))
        if hasattr(self, "theme_btn"):
            self.theme_btn.setIcon(icons.icon("sun" if T.is_dark else "moon", T.c["muted"], 20))
        if hasattr(self, "avatar"):
            self.avatar.setStyleSheet(f"background:{T.c['primary']}; color:{T.c['on_primary']}; border-radius:17px; "
                                      "font-weight:700;")
        if hasattr(self, "user_menu_btn"):
            self.user_menu_btn.setIcon(icons.icon("more", T.c["sidebar_text"], 18))
        for key, b in self.nav_buttons.items():
            active = key == self.current
            ic = next(n[2] for n in NAV if n[0] == key)
            b.setIcon(icons.icon(ic, T.c["nav_active_text"] if active else T.c["sidebar_text"], 20))

    # ---------- gezinme ----------
    @staticmethod
    def _once_today(name: str) -> bool:
        """True the first time today (per computer): reminders that should not cover the screen at every start."""
        from datetime import date
        from PyQt6.QtCore import QSettings
        from ..config import APP_ORG
        st, today = QSettings(APP_ORG, "OPERIX"), date.today().isoformat()
        if st.value(f"shown/{name}", "") == today:
            return False
        st.setValue(f"shown/{name}", today)
        return True

    def go(self, key: str, params: dict | None = None):
        if key in getattr(self, "hosted", {}):            # e.g. the web server: a section of Settings
            host, extra, _web = self.hosted[key]
            key, params = host, {**extra, **(params or {})}
        if key not in self.nav_buttons:
            return
        if key not in self.pages:
            meta = next(n for n in NAV if n[0] == key)
            cls = getattr(importlib.import_module(f"operix.ui.pages.{meta[4]}"), meta[5])
            page = cls(self.ctx)
            self.pages[key] = page
            self.stack.addWidget(page)
        page = self.pages[key]
        self.current = key
        if hasattr(self, "alert"):
            self._show_alerts()
        for k, b in self.nav_buttons.items():
            b.setProperty("active", k == key)
            b.style().unpolish(b)
            b.style().polish(b)
        self._restyle_icons()
        changed = self.stack.currentWidget() is not page
        self.stack.setCurrentWidget(page)
        if changed:
            from . import motion
            motion.fade_in(page)
        self.crumb.setText(f"<span style='color:{T.c['faint']}'>{SECTION_OF.get(key, '')}&nbsp;&nbsp;›&nbsp;&nbsp;</span>"
                           f"{next(n[1] for n in NAV if n[0] == key)}")
        if params:
            page.open_with(**params)
        if page._dirty:
            page.refresh()

    def _focus_page_search(self):
        from .widgets import SearchEdit
        page = self.pages.get(getattr(self, "current", None))
        if page is None:
            return
        search = next((field for field in page.findChildren(SearchEdit)
                       if field.isVisibleTo(page) and field.isEnabled()), None)
        if search is not None:
            search.setFocus()
            search.selectAll()

    def _refresh_current(self):
        page = self.pages.get(getattr(self, "current", None))
        if page is not None:
            page.refresh()
            self._refresh_alerts()
            self.ctx.ok("Sayfa ve uyarılar güncellendi", "Yenilendi", keep=False)

    def _startup_audit(self):
        """Start-up check (administrator): task rules, history and audit-log seals. A notification only if something is
        wrong; the backup-copy reminder as well."""
        if not self.isVisible():                           # do not check if the window has closed (signed out)
            return
        from .worker import run_async                     # reads the whole history: in the background
        run_async(lambda: self._consistency(self.ctx.engine), self._startup_audit_done, self)

    @staticmethod
    def _consistency(engine) -> list[str]:
        from sqlalchemy.orm import Session
        from .. import seal
        from ..services import tasks
        with Session(engine) as s:
            problems = tasks.integrity(s)
            for chain in seal.CHAINS.values():
                r = seal.verify(s, chain)
                if not r["ok"]:
                    problems.append(f"{chain.table}: kayıt mührü geçersiz (#{r['first_bad']})")
        return problems

    def _startup_audit_done(self, problems, error):
        if error is not None:                              # the check must never block start-up
            import logging
            logging.getLogger("operix.ui").error("start-up consistency check did not run: %s", error)
            return
        if not self.isVisible():
            return
        from ..db import get_setting
        with self.ctx.scope() as s:
            mdir, merr = get_setting(s, "backup_mirror_dir", ""), get_setting(s, "backup_mirror_error", "")
        if merr:
            self.ctx.notify(merr, "error", "Yedek kopyası alınamadı", ("Ayarlar", lambda: self.go("settings", {"section": "data"})))
        elif not mdir and self._once_today("mirror_warning"):    # a reminder, not every start-up
            self.ctx.notify("Yedekler yalnız bu bilgisayarda; disk bozulursa veri kaybolur. Ağ klasörü veya USB "
                            "seçin.", "warning", "Yedek kopyası ayarlı değil", ("Ayarlar", lambda: self.go("settings", {"section": "data"})))
        if problems:
            self.ctx.notify("; ".join(problems[:3]) + (" …" if len(problems) > 3 else ""), "error",
                            "Veri tutarlılığı denetimi")

    def _on_notice(self, n):
        if n.keep:
            n = self.notices.add(n)
        self.toasts.show(n)

    def _notify_tasks(self):
        """The user's unread notifications (task assigned, due soon, overdue, waiting for approval, approved, returned)
        appear in the bell; the NEW ones since the last look also as a card. Opening the card's action opens the task
        and marks it read."""
        from .notify import Notice
        from ..services import tasks
        try:
            with self.ctx.scope() as s:
                items = tasks.notifications(s, self.ctx.user, unread_only=True, limit=30)
        except Exception:  # noqa: BLE001 — a notification must never stop the window
            return
        first = not hasattr(self, "_seen_notes")
        seen = getattr(self, "_seen_notes", set())
        kinds = {"OVERDUE": "error", "RETURNED": "warning", "DUE_SOON": "warning", "APPROVAL": "warning",
                 "CANCELLED": "warning", "APPROVED": "success", "ASSIGNED": "info"}
        for n in reversed(items):
            if n["id"] in seen:
                continue
            act = (("İşi aç", lambda nid=n["id"], tid=n["task_id"]: self._open_notice(nid, tid))
                   if n["task_id"] else None)
            notice = self.notices.add(Notice(n["text"], kinds.get(n["kind"], "info"), n["title"], act))
            if not first and hasattr(self, "toasts"):
                self.toasts.show(notice)
        self._seen_notes = seen | {n["id"] for n in items}

    def _open_notice(self, note_id: int, task_id: int):
        from ..services import tasks
        with self.ctx.scope() as s:
            tasks.mark_read(s, self.ctx.user, [note_id])
        self.go("tasks", {"task_id": task_id})
