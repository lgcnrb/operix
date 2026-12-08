# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Settings: section list on the left + section page on the right.

General (account, appearance) · Task rules and security (company, due-soon warning, session, consistency) · Data and
backup (backup, restore, backup copy) · Notifications and background (email) · Web server · Support · About.
"""
import platform
import sys
from pathlib import Path

from PyQt6.QtCore import QSettings, QSize, Qt
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout, QGridLayout,
                             QHBoxLayout, QLabel, QLineEdit, QListWidget, QScrollArea, QSpinBox, QStackedWidget,
                             QVBoxLayout, QWidget)

from ... import paths
from ...about import COMPONENTS, LEGAL, LEGAL_MISSING, TAGLINE, copyright_line, legal_text
from ...config import APP_NAME, APP_ORG, APP_TAGLINE, AUTHOR, AUTHOR_URL, DATA_DIR, ROLES, VERSION
from ...db import backup_database, get_setting, set_setting
from ...services import auth
from ..base import Page
from ..login import ChangePasswordDialog
from ..theme import ACCENTS, DESKTOP_THEMES, SYSTEM, T, apply_theme
from ..widgets import Badge, Card, Segmented, button, flow_host, label

SECTIONS = [("general", "Genel", "user"), ("rules", "İş kuralları ve güvenlik", "shield"),
            ("data", "Veri ve yedek", "database"),
            ("notify", "Bildirim ve arka plan", "bell"), ("web", "Web sunucusu", "database"), ("support", "Destek", "activity"),
            ("about", "Hakkında", "info")]


class SettingsPage(Page):
    title = "Ayarlar"
    subtitle = "Görünüm, iş kuralları, yedekleme, bildirimler ve destek"

    def external_change(self):
        """Data changed elsewhere: not refreshed under the user's unsaved edits; refreshed when shown again."""
        self._dirty = True

    def __init__(self, ctx):
        super().__init__(ctx)
        self.section_picker = QComboBox()
        self.section_picker.setAccessibleName("Ayar bölümü")
        self.section_picker.setMinimumHeight(36)
        self.section_picker.hide()
        self.body.addWidget(self.section_picker)
        row = QHBoxLayout()
        row.setSpacing(18)
        self.body.addLayout(row, 1)
        self.nav_host = QWidget()
        self.nav_host.setFixedWidth(228)
        nav_col = QVBoxLayout(self.nav_host)
        nav_col.setContentsMargins(0, 0, 0, 0)
        nav_col.setSpacing(10)
        self.nav = QListWidget()
        self.nav.setObjectName("settingsNav")
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.setFixedHeight(len(SECTIONS) * 40 + 18)
        self.nav.setCursor(Qt.CursorShape.PointingHandCursor)
        nav_col.addWidget(self.nav)
        meta_card = Card()
        meta_card.layout().setContentsMargins(14, 12, 14, 12)
        meta_card.layout().setSpacing(6)
        mrow = QHBoxLayout()
        mrow.setSpacing(6)
        mrow.addWidget(Badge(f"v{VERSION}", "primary"))
        mrow.addWidget(Badge(ROLES.get(ctx.user["role"], ctx.user["role"]), "muted"))
        mrow.addStretch(1)
        meta_card.body.addLayout(mrow)
        meta_card.body.addWidget(label("Ayarlar bu bilgisayar ve OPERIX veritabanı için yönetilir.", muted=True, wrap=True))
        nav_col.addWidget(meta_card)
        nav_col.addStretch(1)
        self.stack = QStackedWidget()
        row.addWidget(self.nav_host)
        row.addWidget(self.stack, 1)
        self.pages: dict[str, QVBoxLayout] = {}
        for key, title, _ in SECTIONS:
            self.nav.addItem(title)
            self.nav.item(self.nav.count() - 1).setSizeHint(QSize(0, 38))
            self.section_picker.addItem(title, key)
            if key == "web":                             # the web server page, embedded (its own tables scroll)
                from .web_admin import WebAdminPage
                self.web_page = WebAdminPage(ctx)
                self.web_page.embed()
                scroll = QScrollArea()                   # a low window scrolls instead of squeezing the boxes
                scroll.setWidgetResizable(True)
                scroll.setWidget(self.web_page)
                self.stack.addWidget(scroll)
                continue
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            host = QWidget()                             # scrolls sideways too if something is wider: all can be reached
            host.setObjectName("scrollBody")
            lay = QVBoxLayout(host)
            lay.setContentsMargins(0, 0, 10, 10)
            lay.setSpacing(14)
            scroll.setWidget(host)
            self.stack.addWidget(scroll)
            self.pages[key] = lay
        self.nav.currentRowChanged.connect(self._section)
        self.section_picker.currentIndexChanged.connect(self.nav.setCurrentRow)
        admin = ctx.can("settings")
        self._build_general(ctx)
        self._build_rules(ctx, admin)
        self._build_data(ctx, admin)
        self._build_notify(ctx, admin)
        self._build_support(ctx)
        self._build_about()
        T.changed.connect(self._style_about)
        self._style_about()
        for lay in self.pages.values():
            lay.addStretch(1)
        last = str(QSettings(APP_ORG, "OPERIX").value("settings/section", "general"))
        self.nav.setCurrentRow(next((i for i, s in enumerate(SECTIONS) if s[0] == last), 0))

    def _section(self, i: int):
        self.stack.setCurrentIndex(i)
        if self.section_picker.currentIndex() != i:
            self.section_picker.blockSignals(True)
            self.section_picker.setCurrentIndex(i)
            self.section_picker.blockSignals(False)
        if 0 <= i < len(SECTIONS):
            QSettings(APP_ORG, "OPERIX").setValue("settings/section", SECTIONS[i][0])

    def resizeEvent(self, e):                        # noqa: N802 (Qt name)
        super().resizeEvent(e)
        narrow = e.size().width() < 860
        self.nav_host.setVisible(not narrow)
        self.section_picker.setVisible(narrow)

    def open_with(self, section: str | None = None, **kw):
        super().open_with(**kw)
        if section:
            self.nav.setCurrentRow(next((i for i, s in enumerate(SECTIONS) if s[0] == section), 0))

    # ------------------------------------------------------------------ Genel
    def _build_general(self, ctx):
        lay = self.pages["general"]
        acc = Card("Hesabım")
        top = QHBoxLayout()
        initials = "".join(p[0] for p in ctx.user["full_name"].split()[:2]).upper()
        av = self.account_avatar = QLabel(initials)
        av.setFixedSize(46, 46)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top.addWidget(av)
        who = QVBoxLayout()
        who.setSpacing(0)
        n = label(ctx.user["full_name"])
        n.setStyleSheet("font-weight:700; font-size:15px;")
        who.addWidget(n)
        who.addWidget(label(f"{ctx.user['username']} · {ROLES.get(ctx.user['role'], ctx.user['role'])}", muted=True))
        top.addLayout(who, 1)
        b = button("Parolamı değiştir", "lock")
        b.clicked.connect(self.change_password)
        top.addWidget(b)
        acc.body.addLayout(top)
        lay.addWidget(acc)

        look = Card("Görünüm", "Tema ve vurgu rengi bu bilgisayarda hatırlanır")
        g = QFormLayout()
        g.setVerticalSpacing(12)
        from ... import i18n
        self.theme = Segmented([(k, i18n.tx("tema", v)) for k, v in DESKTOP_THEMES], T.name)
        self.theme.changed.connect(self.set_theme)
        g.addRow("Tema", self.theme)
        self.lang = Segmented(list(i18n.LANGS.items()), i18n.LANG)
        self.lang.changed.connect(self.set_lang)
        g.addRow("Dil", self.lang)
        self.accent_row = QHBoxLayout()
        self.accent_btns = {}
        from PyQt6.QtWidgets import QPushButton
        for key, (name, _, _) in ACCENTS.items():
            sw = QPushButton()
            sw.setFixedSize(34, 34)
            sw.setCheckable(True)
            sw.setAccessibleName(i18n.t(name))
            sw.setToolTip(i18n.t(name))
            sw.setCursor(Qt.CursorShape.PointingHandCursor)
            sw.clicked.connect(lambda _=False, k=key: self.set_accent(k))
            self.accent_row.addWidget(sw)
            self.accent_btns[key] = sw
        self.accent_row.addStretch(1)
        self.accent_note = label("", muted=True, wrap=True)
        self.accent_row.insertSpacing(self.accent_row.count() - 1, 10)
        self.accent_row.insertWidget(self.accent_row.count() - 1, self.accent_note)    # right next to the circles
        aw = QWidget()
        aw.setLayout(self.accent_row)
        self.accent_row.setContentsMargins(0, 0, 0, 0)
        g.addRow("Vurgu rengi", aw)
        self.theme_hint = label("Windows ile aynı: açık / koyu ve vurgu rengi Windows'un Kişiselleştirme → Renkler "
                                "ayarından gelir ve değişince program da değişir · Office: Word'ün mavi düzeni · VS Açık "
                                "/ Koyu: Visual Studio'nun renk düzeni. Üst çubuktaki ay / güneş düğmesi açık ↔ koyu "
                                "karşılığına geçer.", muted=True, wrap=True)
        g.addRow("", self.theme_hint)
        from .. import motion
        self.anim = QCheckBox("Animasyonlar (sayfa geçişi, grafik ve sayaçlar)")
        self.anim.setChecked(str(motion.QSettings(motion.APP_ORG, "OPERIX").value(motion.KEY, "1")) == "1")
        self.anim.toggled.connect(motion.set_enabled)
        g.addRow("", self.anim)
        look.body.addLayout(g)
        lay.addWidget(look)
        self._paint_accents()
        T.changed.connect(self._paint_accents)                  # also stay in sync with the moon / sun button in the top bar

    def _paint_accents(self):
        from PyQt6.QtGui import QIcon
        from ...i18n import t
        from .. import icons
        from ..theme import contrast

        cur = T.c.get("accent", "mavi")
        fixed = bool(T.c.get("fixed_accent"))                 # preset theme (Office / VS): no accent choice
        for key, sw in self.accent_btns.items():
            col = ACCENTS[key][2 if T.is_dark else 1][0]
            selected = key == cur and not fixed
            ring = T.c["text"] if selected else "transparent"
            foreground = max(("#000000", "#FFFFFF"), key=lambda ink: contrast(ink, col))
            sw.setChecked(selected)
            sw.setIcon(icons.icon("check", foreground, 15) if selected else QIcon())
            sw.setEnabled(not fixed)
            sw.setStyleSheet(f"QPushButton {{ background:{col}; border:3px solid {ring}; border-radius:17px; padding:0; }}"
                             f"QPushButton:hover, QPushButton:focus {{ border:3px solid {T.c.get('focus', T.c['primary'])}; }}"
                             f"QPushButton:disabled {{ background:{col}; border:3px solid transparent; }}")
            sw.setGraphicsEffect(None)
            if fixed:
                from PyQt6.QtWidgets import QGraphicsOpacityEffect
                eff = QGraphicsOpacityEffect(sw)
                eff.setOpacity(0.3)
                sw.setGraphicsEffect(eff)
        self.accent_note.setText(t("Vurgu rengi Windows'un renk ayarından gelir") if T.name == SYSTEM else
                                 t("Bu tema kendi vurgu rengini kullanır") if fixed else t(ACCENTS[cur][0]))
        if self.theme.current != T.name:                      # may have been changed from the top bar
            self.theme.set_current(T.name, emit=False)

    def set_lang(self, lang: str):
        from ... import i18n
        i18n.save_lang(lang)
        self.ctx.info("Language changed — restart the application" if lang == "en"
                      else "Dil değişti — uygulamayı yeniden başlatın")

    def set_accent(self, key: str):
        from PyQt6.QtWidgets import QApplication
        QSettings(APP_ORG, "OPERIX").setValue("accent", key)
        apply_theme(QApplication.instance(), T.name, key)
        self._paint_accents()

    # ------------------------------------------------------------------ Stock and audit
    def _build_rules(self, ctx, admin):
        lay = self.pages["rules"]
        comp = Card("Firma", "Kenar çubuğunda ve pencere başlığında görünür (kurulumda girilen ad)")
        cr = QHBoxLayout()
        from PyQt6.QtWidgets import QLineEdit
        self.company = QLineEdit()
        self.company.setMaxLength(60)
        self.company.setMinimumHeight(36)
        self.company.setPlaceholderText("örn. Örnek Makina A.Ş.")
        self.company.setEnabled(admin)
        cr.addWidget(label("Firma adı", muted=True))
        cr.addWidget(self.company, 1)
        csv0 = button("Kaydet", "check", variant="primary")
        csv0.clicked.connect(self.save_company)
        csv0.setEnabled(admin)
        cr.addWidget(csv0)
        comp.body.addLayout(cr)
        lay.addWidget(comp)

        due = Card("İş kuralları", "Süreler ve gecikmeler iş günüyle sayılır. Termine bu kadar iş günü kalan açık "
                                   "işler 'Yaklaşan' sayılır; geciken iş belirtilen iş günü sayısında birim "
                                   "yöneticisine, sonra bütün yöneticilere bildirilir (0 = kapalı).")
        from ..widgets import flow_host
        dr_host = flow_host(8)              # a narrow window: the fields go on in the next line
        dr = dr_host.layout()
        self.due_days = QSpinBox()
        self.due_days.setRange(0, 30)
        self.due_days.setSuffix(" iş günü önce")
        self.due_days.setSpecialValueText("Yalnız bitiş günü")
        self.due_days.setMinimumHeight(36)
        self.due_days.setEnabled(admin)
        dr.addWidget(label("Yaklaşan", muted=True))
        dr.addWidget(self.due_days)
        from PyQt6.QtWidgets import QComboBox, QPlainTextEdit
        from ... import workdays
        self.esc, self.esc_top = QSpinBox(), QSpinBox()
        for box, hi in ((self.esc, 60), (self.esc_top, 120)):
            box.setRange(0, hi)
            box.setSuffix(" iş günü")
            box.setSpecialValueText("kapalı")
            box.setMinimumHeight(36)
            box.setEnabled(admin)
        dr.addWidget(label("Yöneticiye", muted=True))
        dr.addWidget(self.esc)
        dr.addWidget(label("Bütün yöneticilere", muted=True))
        dr.addWidget(self.esc_top)
        due.body.addWidget(dr_host)
        wr = QHBoxLayout()
        self.week = QComboBox()
        for k, v in workdays.WEEKS.items():
            self.week.addItem(v, k)
        self.week.setMinimumHeight(36)
        self.week.setEnabled(admin)
        self.holidays = QPlainTextEdit()
        self.holidays.setPlaceholderText("Tatil günleri — her satıra bir tarih: 01.01.2027")
        self.holidays.setFixedHeight(84)
        self.holidays.setEnabled(admin)
        self.evidence = QComboBox()
        from ...services import tasks as _t
        for k, v in _t.EVIDENCE_RULES.items():
            self.evidence.addItem(v, k)
        self.evidence.setMinimumHeight(36)
        self.evidence.setEnabled(admin)
        self.evidence.setToolTip("Kapanışta fotoğraf / belge (kanıt) hangi işlerde zorunlu")
        dr.addWidget(label("Kapanış kanıtı", muted=True))
        dr.addWidget(self.evidence)
        due.body.addWidget(label(workdays.PRODUCTION_SCHEDULE, muted=True, wrap=True))
        wr.addWidget(label("Personel çalışma günleri", muted=True))
        wr.addWidget(self.week)
        wr.addStretch(1)
        dsv = button("Kaydet", "check", variant="primary")
        dsv.clicked.connect(self.save_rules)
        dsv.setEnabled(admin)
        wr.addWidget(dsv, 0, Qt.AlignmentFlag.AlignTop)
        due.body.addLayout(wr)
        due.body.addWidget(self.holidays)
        lay.addWidget(due)

        sec = Card("Oturum güvenliği", "Bilgisayar bu süre kullanılmazsa (klavye, fare) oturum kendiliğinden "
                                       "kapanır; açık bırakılan ekranda başkası işlem yapamaz")
        sr = QHBoxLayout()
        self.idle_min = QSpinBox()
        self.idle_min.setRange(0, 480)
        self.idle_min.setSuffix(" dk")
        self.idle_min.setSpecialValueText("Kapalı")
        self.idle_min.setEnabled(admin)
        sr.addWidget(label("Oturum zaman aşımı", muted=True))
        sr.addWidget(self.idle_min)
        isv = button("Kaydet", "check", variant="primary")
        isv.clicked.connect(self.save_idle)
        isv.setEnabled(admin)
        sr.addWidget(isv)
        sr.addStretch(1)
        sec.body.addLayout(sr)
        lay.addWidget(sec)

        health = Card("Veri tutarlılığı", "İş kuralları (tamamlanan işin bitiş tarihi, onayı), değişmez iş geçmişinin "
                                          "ve denetim kaydının mührü, veritabanı korumaları. Arka planda saatte bir "
                                          "kendiliğinden de denetlenir.")
        hr = QHBoxLayout()
        chk = button("Tutarlılığı kontrol et", "shield", variant="primary")
        chk.clicked.connect(self.check_consistency)
        chk.setEnabled(admin)
        hr.addWidget(chk)
        hr.addStretch(1)
        health.body.addLayout(hr)
        self.health_lbl = label("Tamamlanan iş bitiş tarihsiz kalamaz, iş silinemez, geçmiş değiştirilemez: bunları "
                                "uygulama dışından bile veritabanı korumaları engeller.", muted=True, wrap=True)
        health.body.addWidget(self.health_lbl)
        lay.addWidget(health)

    # ------------------------------------------------------------------ Data and backup
    def _build_data(self, ctx, admin):
        lay = self.pages["data"]
        bk = Card("Yedekleme", "Her gün ilk açılışta (ve arka planda) otomatik yedek alınır, son 14 gün saklanır")
        br_host = flow_host(8)
        br = br_host.layout()
        bak = button("Şimdi yedek al…", "database")
        bak.clicked.connect(self.backup)
        bak.setEnabled(admin)
        rst = button("Yedekten geri yükle…", "refresh",
                     tip="Seçilen yedeği doğrular; mevcut durumun güvenlik yedeğini alıp yerine koyar")
        rst.clicked.connect(self.restore)
        rst.setEnabled(admin)
        od = button("Veri klasörünü aç", "archive", variant="ghost")
        od.clicked.connect(self.open_data_dir)
        self.verify_btn = button("Yedeği sına…", "check")
        self.verify_btn.setEnabled(admin)
        self.verify_btn.clicked.connect(self.verify_backup)
        for w in (bak, self.verify_btn, rst, od):
            br.addWidget(w)
        bk.body.addWidget(br_host)
        self.path_lbl = label(f"Veri klasörü: {DATA_DIR}", muted=True, wrap=True)
        self.path_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bk.body.addWidget(self.path_lbl)
        self.auto_lbl = label("", muted=True, wrap=True)
        bk.body.addWidget(self.auto_lbl)
        self.verify_lbl = label("", muted=True, wrap=True)
        bk.body.addWidget(self.verify_lbl)
        lay.addWidget(bk)

        mir = Card("Yedek kopyası (ikinci konum)", "Günlük yedek ve işlere eklenen dosyalar ağ klasörüne / USB'ye "
                                                   "de kopyalanır. Son 30 yedek ve son 12 ayın birer yedeği tutulur; "
                                                   "kopyalanan dosyalar silinmez.")
        self.mirror_lbl = label("", wrap=True)
        mir.body.addWidget(self.mirror_lbl)
        mr_host = flow_host(8)
        mr = mr_host.layout()
        for text, ic, fn in (("Klasör seç…", "archive", self.pick_mirror), ("Şimdi kopyala", "database", self.mirror_now),
                             ("Kapat", "x", self.clear_mirror)):
            b = button(text, ic, variant="ghost" if text == "Kapat" else "")
            b.clicked.connect(fn)
            b.setEnabled(admin)
            mr.addWidget(b)
        mir.body.addWidget(mr_host)
        lay.addWidget(mir)

    # ------------------------------------------------------------------ Notifications and background
    def _build_notify(self, ctx, admin):
        lay = self.pages["notify"]
        from ...services import mailer
        mail = Card("E-posta", "Yöneticilere günlük özet (geciken, yaklaşan, onay bekleyen işler) ve herkese kendi iş "
                               "bildirimleri")
        self.m_enabled = QCheckBox("Etkin (ayarlanan saatten sonra gönderilir; pencere kapalıyken arka planda da)")
        self.m_host, self.m_user, self.m_from, self.m_to = QLineEdit(), QLineEdit(), QLineEdit(), QLineEdit()
        self.m_pass = QLineEdit()
        self.m_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.m_port = QSpinBox()
        self.m_port.setRange(1, 65535)
        self.m_sec = QComboBox()
        for k, v in mailer.SECURITY.items():
            self.m_sec.addItem(v, k)
        self.m_sec.currentIndexChanged.connect(
            lambda _: self.m_port.setValue({"starttls": 587, "ssl": 465, "none": 25}[self.m_sec.currentData()]))
        self.m_hour = QSpinBox()
        self.m_hour.setRange(0, 23)
        self.m_hour.setSuffix(":00")
        self.m_host.setPlaceholderText("örn. smtp.office365.com, smtp.gmail.com")
        self.m_user.setPlaceholderText("Kullanıcı (genelde e-posta adresi)")
        self.m_pass.setPlaceholderText("Parola / uygulama parolası")
        self.m_from.setPlaceholderText("Gönderen (boşsa kullanıcı)")
        self.m_to.setPlaceholderText("Günlük özetin alıcıları, virgülle: mudur@ornek.com, sef@ornek.com")
        mail.body.addWidget(self.m_enabled)
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        cells = [("Sunucu", self.m_host), ("Güvenlik", self.m_sec), ("Port", self.m_port), ("Saat", self.m_hour),
                 ("Kullanıcı", self.m_user), ("Parola", self.m_pass), ("Gönderen", self.m_from), ("Alıcılar", self.m_to)]
        for i, (t, w) in enumerate(cells):
            r, c = divmod(i, 2)
            grid.addWidget(label(t, muted=True), r, c * 2)
            grid.addWidget(w, r, c * 2 + 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        mail.body.addLayout(grid)
        self.m_personal = QCheckBox("Herkese kendi iş bildirimlerini de gönder")
        self.m_personal.setToolTip("İş atandı, yaklaşıyor, gecikti, onaylandı, geri gönderildi… — kullanıcının "
                                   "Kullanıcılar ekranındaki e-posta adresine")
        mail.body.addWidget(self.m_personal)
        wk_host = flow_host(8)
        wk = wk_host.layout()
        self.w_on = QCheckBox("Haftalık Excel raporu da gönder (tüm işler ve özet)")
        self.w_day = QComboBox()
        self.w_day.addItems(mailer.WEEKDAYS)
        wk.addWidget(self.w_on)
        wk.addWidget(self.w_day)
        mail.body.addWidget(wk_host)
        self.mail_lbl = label("", muted=True, wrap=True)
        mail.body.addWidget(self.mail_lbl)
        mb = QHBoxLayout()
        sv2 = button("Kaydet", "check", variant="primary")
        sv2.clicked.connect(self.save_mail)
        ts = button("Deneme gönder", "upload", tip="Şimdiki özet ayarlanan alıcılara hemen gönderilir")
        ts.clicked.connect(self.test_mail)
        for b in (sv2, ts):
            b.setEnabled(admin)
            mb.addWidget(b)
        mb.addStretch(1)
        mail.body.addLayout(mb)

        from ... import autostart
        from .. import background
        bgc = Card("Arka planda çalışma", "Bu bilgisayar için · yedek, yedek kopyası, iş hatırlatmaları, e-posta ve "
                                         "tutarlılık nöbeti pencere kapalıyken de sürer")
        self.bg_on = QCheckBox("Pencere kapatılınca bildirim alanında çalışmaya devam et (oturum kapanır)")
        self.bg_on.setChecked(background.bg_enabled())
        self.bg_on.toggled.connect(background.set_bg_enabled)
        self.bg_auto = QCheckBox("Windows açılınca arka planda başlat (giriş penceresi açılmaz)")
        self.bg_auto.setEnabled(autostart.supported())
        self.bg_auto.toggled.connect(self.set_autostart)
        self.bg_lbl = label("", muted=True, wrap=True)
        for w in (self.bg_on, self.bg_auto, self.bg_lbl):
            bgc.body.addWidget(w)
        lay.addWidget(bgc)                  # background first (email and reminders depend on it), then email
        lay.addWidget(mail)

    # ------------------------------------------------------------------ Destek
    def _build_support(self, ctx):
        lay = self.pages["support"]
        sup = Card("Destek", "Sorun bildirirken sistem bilgisini veya destek paketini gönderin")
        srow_host = flow_host(8)
        srow = srow_host.layout()
        cp = button("Sistem bilgisini kopyala", "copy", tip="Sürümler, veritabanı durumu — panoya")
        cp.clicked.connect(self.copy_info)
        pk = button("Destek paketi oluştur…", "archive", variant="primary",
                    tip="Sistem bilgisi + işlem günlükleri + hata kayıtları (.zip)")
        pk.clicked.connect(self.support_bundle)
        logs = button("İşlem günlüğünü aç", "list", tip="Tüm işlemler, uyarılar ve hatalar: logs/operix.log")
        logs.clicked.connect(self.open_logs)
        for w in (pk, cp, logs):
            srow.addWidget(w)
        sup.body.addWidget(srow_host)
        sup.body.addWidget(label("Destek paketi: sistem bilgisi, işlem günlükleri ve hata kayıtları. "
                                 "Veritabanı kopyası isteğe bağlıdır; kopyada parola özetleri silinir.", muted=True,
                                 wrap=True))
        lay.addWidget(sup)
        tips = Card("Sık karşılaşılanlar")
        for q, a in (("Bir iş geciktiği hâlde listede görünmüyor", ("Gecikme plan bitiş tarihinden hesaplanır; işin "
                                                                    "plan bitiş tarihini ve durumunu kontrol edin.")),
                     ("Yanlış işlem girdim", ("İş silinmez. Yanlış kapatılan iş 'Yeniden aç' ile, yanlış açılan iş "
                                             "nedeni yazılarak 'İptal et' ile düzeltilir; geçmişte ikisi de görünür.")),
                     ("Bildirim e-postası gelmiyor", ("Ayarlar → Bildirim ve arka plan: e-posta etkin mi, 'herkese kendi "
                                                     "bildirimleri' işaretli mi, kullanıcının e-posta adresi girili mi?")),
                     ("Uygulama açılmıyor", ("OPERIX.exe --selftest ile kurulumu doğrulayın; error.log ve "
                                            "logs/operix.log dosyalarını destek paketiyle gönderin."))):
            tips.body.addWidget(label(f"<b>{q}</b><br><span style='color:{T.c['muted']}'>{a}</span>", wrap=True))
        lay.addWidget(tips)

    # ------------------------------------------------------------------ About
    def _build_about(self):
        lay = self.pages["about"]
        from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR
        from PyQt6.QtWidgets import QFrame
        from ...db import SCHEMA_VERSION
        hero = self.about_hero = QFrame()
        hero.setObjectName("aboutHero")
        h = QHBoxLayout(hero)
        h.setContentsMargins(24, 22, 24, 22)
        h.setSpacing(20)
        logo = QLabel()
        from ..app_icon import bind_logo
        bind_logo(logo, 84)
        logo.setFixedSize(84, 84)
        h.addWidget(logo, 0, Qt.AlignmentFlag.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(4)
        self.about_title = label(APP_NAME, h1=True)
        col.addWidget(self.about_title)
        col.addWidget(label(TAGLINE, muted=True))
        chips = QHBoxLayout()
        chips.setSpacing(6)
        self.version_badge = Badge(f"Sürüm {VERSION}", "primary")
        chips.addWidget(self.version_badge)
        chips.addWidget(Badge("Windows paketi" if getattr(sys, "frozen", False) else "Geliştirme sürümü"))
        chips.addStretch(1)
        col.addLayout(chips)
        ar_host = flow_host(8)
        ar = ar_host.layout()
        guide = button("Kullanım kılavuzunu aç", "list", variant="primary")
        guide.clicked.connect(self._open_about_guide)
        cp = button("Sistem bilgisini kopyala", "copy")
        cp.clicked.connect(self.copy_info)
        for w in (guide, cp):
            ar.addWidget(w)
        col.addSpacing(6)
        col.addWidget(ar_host)
        h.addLayout(col, 1)
        lay.addWidget(hero)

        support = Card("Destek")
        sr = QHBoxLayout()
        for title, icon, callback in [
            ("Destek araçları", "activity", lambda: self.open_with(section="support")),
            ("Veri klasörü", "archive", self.open_data_dir),
            ("GitHub sayfası", "upload", self.open_github),
        ]:
            action = button(title, icon)
            action.clicked.connect(callback)
            sr.addWidget(action)
        sr.addStretch(1)
        support.body.addLayout(sr)
        lay.addWidget(support)

        tech = Card("Teknik bilgi")
        tg = QFormLayout()
        tg.setVerticalSpacing(6)
        from ... import i18n
        for k, v in (("Uygulama", f"{i18n.t(APP_NAME)} {VERSION}"),
                     ("Veritabanı şeması", str(SCHEMA_VERSION)), ("Geliştirici", AUTHOR),
                     ("Çalışma ortamı", f"Python {platform.python_version()} · PyQt {PYQT_VERSION_STR} · Qt {QT_VERSION_STR}"),
                     ("İşletim sistemi", f"{platform.system()} {platform.release()} ({platform.machine()})")):
            tg.addRow(label(k, muted=True), self._about_value(v))
        location = QLineEdit(str(DATA_DIR))
        location.setReadOnly(True)
        location.setToolTip(str(DATA_DIR))
        location.setCursorPosition(0)
        tg.addRow(label("Veri klasörü", muted=True), location)
        tech.body.addLayout(tg)
        lay.addWidget(tech)

        lic = Card("Açık kaynak bileşenler", "Bu uygulama aşağıdaki açık kaynak yazılımlarla geliştirilmiştir")
        lg = QGridLayout()
        lg.setHorizontalSpacing(18)
        lg.setVerticalSpacing(4)
        for i, (n, use, l) in enumerate(COMPONENTS):
            lg.addWidget(label(f"<b>{n}</b>"), i, 0)
            lg.addWidget(label(use, muted=True), i, 1)
            lg.addWidget(label(l, muted=True), i, 2)
        lg.setColumnStretch(1, 1)
        lic.body.addLayout(lg)
        lay.addWidget(lic)
        legal = Card("Lisans ve sözleşmeler", "Kurulumda gösterilen metinler")
        lr = QHBoxLayout()
        for key, title in LEGAL:
            b = button(title, "shield" if key == "privacy" else "list")
            b.clicked.connect(lambda _=False, k=key, t=title: self.show_legal(k, t))
            lr.addWidget(b)
        lr.addStretch(1)
        legal.body.addLayout(lr)
        lay.addWidget(legal)
        lay.addWidget(label(copyright_line(), muted=True, wrap=True))

    @staticmethod
    def _about_value(value=""):
        item = label(value, wrap=True)
        item.setTextFormat(Qt.TextFormat.PlainText)
        item.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse |
                                     Qt.TextInteractionFlag.TextSelectableByKeyboard)
        return item

    def _style_about(self):
        from .. import icons
        c = T.c
        self.account_avatar.setStyleSheet(f"background:{c['primary']}; color:{c['on_primary']}; border-radius:23px; "
                                          "font-weight:700; font-size:16px;")
        for i, (_, _, icon) in enumerate(SECTIONS):
            self.nav.item(i).setIcon(icons.icon(icon, c["muted"], 18))
        self.nav.setStyleSheet(
            f"QListWidget#settingsNav {{ background:{c['surface']}; color:{c['text']}; "
            f"border:1px solid {c['border']}; border-radius:8px; padding:5px; }}"
            f"QListWidget#settingsNav::item:selected {{ background:{c['primary_soft']}; "
            f"color:{c['text']}; border-left:3px solid {c['primary']}; }}"
        )
        self.about_hero.setStyleSheet(
            f"QFrame#aboutHero {{ background:{c['surface']}; border:1px solid {c['border']}; border-radius:8px; }}"
        )
        self.about_title.setStyleSheet("font-size:24px; font-weight:700;")

    def _open_about_guide(self):
        window = self.window()
        if hasattr(window, "show_manual"):
            window.show_manual()

    def open_github(self):
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        QDesktopServices.openUrl(QUrl(AUTHOR_URL))

    def open_data_dir(self):
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(DATA_DIR)))

    def open_logs(self):
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        from ... import log as applog
        applog.LOG_DIR.mkdir(parents=True, exist_ok=True)
        target = applog.LOG_FILE if applog.LOG_FILE.exists() else applog.LOG_DIR
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def check_consistency(self):
        from ...db import health_check, install_guards
        from ... import seal
        from ...services import tasks
        problems = health_check(self.ctx.engine)
        if any("korumaları eksik" in p for p in problems):
            install_guards(self.ctx.engine)                    # deleted guards are rebuilt
            problems = health_check(self.ctx.engine)
        with self.ctx.scope() as s:
            problems = list(problems) + tasks.integrity(s)
            checked = {}
            for chain in seal.CHAINS.values():
                r = seal.verify(s, chain)
                checked[chain.table] = r["checked"]
                if not r["ok"]:                      # changed from outside: not repaired, restore a backup
                    problems.append(f"{chain.table}: kayıt mührü #{r['first_bad']} numaralı kayıtta bozuk "
                                    "(uygulama dışından değiştirilmiş)")
        if problems:
            self.health_lbl.setText("✕ " + " · ".join(problems[:8]))
            return self.ctx.fail("Veri tutarlılığında sorun var")
        self.health_lbl.setText(f"✓ Tutarlı: dosya sağlam, korumalar etkin, iş kuralları sağlanıyor, "
                                f"{checked.get('task_log', 0)} iş geçmişi ve {checked.get('audit_log', 0)} denetim "
                                "kaydının mührü doğru.")
        self.ctx.ok("Veriler tutarlı")

    def change_password(self):
        if ChangePasswordDialog(self.ctx.engine, self.ctx.user, False, self).exec():
            self.ctx.ok("Parolanız güncellendi")

    def set_theme(self, name):
        from PyQt6.QtCore import QSettings
        from PyQt6.QtWidgets import QApplication
        from ...config import APP_ORG
        apply_theme(QApplication.instance(), name)
        QSettings(APP_ORG, "OPERIX").setValue("theme", name)
        self._paint_accents()

    def refresh(self, *_):
        super().refresh()
        autos = paths.backup_files(DATA_DIR / paths.BACKUPS / paths.AUTO)
        self.auto_lbl.setText(f"Otomatik yedek: her gün ilk açılışta alınır, son 14 gün saklanır. "
                              f"Son: {autos[-1].name if autos else 'henüz yok'}")
        from ...services import mailer
        with self.ctx.scope() as s:
            from ...services import tasks as _tasks
            self.due_days.setValue(_tasks.due_soon_days(s))
            from ... import workdays as _wd
            self.esc.setValue(_tasks._int_setting(s, "escalate_days", 7))
            self.esc_top.setValue(_tasks._int_setting(s, "escalate_top_days", 15))
            self.week.setCurrentIndex(max(0, self.week.findData(get_setting(s, "work_week", _wd.DEFAULT_WEEK))))
            self.evidence.setCurrentIndex(max(0, self.evidence.findData(get_setting(s, "evidence_rule", "none"))))
            self.holidays.setPlainText("\n".join(d.strftime("%d.%m.%Y")
                                                  for d in _wd.parse_holidays(get_setting(s, "holidays", ""))))
            mdir, mlast = get_setting(s, "backup_mirror_dir", ""), get_setting(s, "backup_mirror_last", "")
            last_trial = get_setting(s, "backup_verified", "—")
            self.verify_lbl.setText(f"Son başarılı geri yükleme provası: {last_trial}")
            merr = get_setting(s, "backup_mirror_error", "")
            cfg = mailer.load_config(s)
            has_pass, sent = bool(get_setting(s, "mail_pass", "")), get_setting(s, "mail_last_sent", "")
        from ..theme import T as _T
        if not mdir:
            self.mirror_lbl.setText(f"<span style='color:{_T.c['warning']}'>⚠ Ayarlı değil</span> — yedekler yalnız bu "
                                    "bilgisayarda. Ağ klasörü veya USB seçin.")
        else:
            st = (f"<span style='color:{_T.c['danger']}'>✕ Son deneme başarısız: {merr}</span>" if merr else
                  f"<span style='color:{_T.c['success']}'>✓ Son kopya: {mlast or 'henüz yok'}</span>")
            self.mirror_lbl.setText(f"Klasör: <b>{mdir}</b><br>{st}")
        self.m_enabled.setChecked(cfg["mail_enabled"])
        self.m_personal.setChecked(cfg["mail_personal"])
        self.m_host.setText(cfg["mail_host"])
        self.m_sec.blockSignals(True)
        self.m_sec.setCurrentIndex(max(0, self.m_sec.findData(cfg["mail_security"])))
        self.m_sec.blockSignals(False)
        self.m_port.setValue(cfg["mail_port"])
        self.m_user.setText(cfg["mail_user"])
        self.m_pass.clear()
        self.m_pass.setPlaceholderText("Kayıtlı (değiştirmek için yazın)" if has_pass else "Parola / uygulama parolası")
        self.m_from.setText(cfg["mail_from"])
        self.m_to.setText(cfg["mail_to"])
        self.m_hour.setValue(cfg["mail_hour"])
        with self.ctx.scope() as s:
            self.w_on.setChecked(get_setting(s, "report_weekly", "0") == "1")
            self.w_day.setCurrentIndex(int(get_setting(s, "report_weekday", "0") or 0))
            from ..background import IDLE_DEFAULT_MIN
            self.idle_min.setValue(int(float(get_setting(s, "session_idle_min", str(IDLE_DEFAULT_MIN)) or 0)))
            self.company.setText(get_setting(s, "company_name", ""))
        self.mail_lbl.setText(f"Son gönderim: {sent or 'henüz yok'}. Parola Windows kullanıcınıza özel şifreli saklanır.")
        from PyQt6.QtCore import QSettings as _QS
        from ... import autostart
        from ...config import APP_ORG as _ORG
        self.bg_auto.blockSignals(True)
        self.bg_auto.setChecked(autostart.is_enabled())
        self.bg_auto.blockSignals(False)
        last = _QS(_ORG, "OPERIX").value("bg/last", "")
        self.bg_lbl.setText(f"Son kontrol: {last or 'henüz yok'} · 15 dakikada bir. Hemen çalıştırmak: simge → "
                            "Şimdi kontrol et · kapatmak: simge → Çıkış.")
        self.bg_lbl.adjustSize()

    def set_autostart(self, on: bool):
        from ... import autostart
        try:
            ok = autostart.set_enabled(on)
        except OSError as e:
            self.ctx.fail(f"Windows başlangıç ayarı değiştirilemedi: {e}")
            ok = autostart.is_enabled()
        self.bg_auto.blockSignals(True)
        self.bg_auto.setChecked(ok)
        self.bg_auto.blockSignals(False)
        if ok == on:
            self.ctx.ok("Windows açılınca arka planda başlayacak" if on else "Windows açılışında başlatma kapatıldı",
                        keep=False)

    # ---- backup copy ----
    def pick_mirror(self):
        d = QFileDialog.getExistingDirectory(self, "Yedek kopyası klasörü (ağ klasörü / USB)", str(Path.home()))
        if not d:
            return
        with self.ctx.scope() as s:
            set_setting(s, "backup_mirror_dir", d)
            auth.audit(s, self.ctx.username, "SETTING", f"yedek kopyası klasörü: {d}")
        self.mirror_now()

    def mirror_now(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        from ...db import auto_mirror
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            ok, msg = auto_mirror(self.ctx.engine, force=True)
        finally:
            QApplication.restoreOverrideCursor()
        if ok is None:
            self.ctx.warn("Önce yedek kopyası klasörü seçin")
        elif ok:
            self.ctx.ok(f"Yedek kopyalandı: {Path(msg).name}", "Yedek kopyası")
        else:
            self.ctx.fail(msg, "Yedek kopyalanamadı")
        self.refresh()

    def clear_mirror(self):
        with self.ctx.scope() as s:
            set_setting(s, "backup_mirror_dir", "")
            set_setting(s, "backup_mirror_error", "")
        self.refresh()

    # ---- e-posta ----
    def _mail_form(self) -> dict:
        return {"mail_enabled": self.m_enabled.isChecked(), "mail_host": self.m_host.text().strip(),
                "mail_port": self.m_port.value(), "mail_security": self.m_sec.currentData(),
                "mail_user": self.m_user.text().strip(), "mail_from": self.m_from.text().strip(),
                "mail_to": self.m_to.text().strip(), "mail_hour": self.m_hour.value(),
                "mail_personal": self.m_personal.isChecked()}

    def save_mail(self) -> bool:
        from ...services import mailer
        form = self._mail_form()
        if form["mail_enabled"]:
            try:
                mailer.validate({**form, "recipients": [x.strip() for x in form["mail_to"].replace(";", ",").split(",")
                                                         if x.strip()]}, need_recipients=not form["mail_personal"])
            except mailer.MailError as e:
                self.ctx.fail(str(e), "E-posta ayarı")
                return False
        with self.ctx.scope() as s:
            mailer.save_config(s, form, self.m_pass.text() if self.m_pass.text() else None)
            set_setting(s, "report_weekly", "1" if self.w_on.isChecked() else "0")
            set_setting(s, "report_weekday", str(self.w_day.currentIndex()))
            auth.audit(s, self.ctx.username, "SETTING", f"e-posta: {'açık' if form['mail_enabled'] else 'kapalı'}"
                       + (" · kişisel bildirimler" if form["mail_personal"] else ""))
        self.ctx.ok("E-posta ayarları kaydedildi", keep=False)
        self.refresh()
        return True

    def test_mail(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        from ...services import mailer
        if not self.save_mail():
            return
        with self.ctx.scope() as s:
            cfg = mailer.load_config(s)
            subject, html, text, n = mailer.build_summary(s)
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            mailer.send(cfg, "[Deneme] " + subject, html, text, timeout=15)
        except mailer.MailError as e:
            return self.ctx.fail(str(e), "Deneme e-postası")
        finally:
            QApplication.restoreOverrideCursor()
        self.ctx.ok(f"Deneme e-postası gönderildi: {', '.join(cfg['recipients'])}", "E-posta")

    def save_company(self):
        from ...setup_config import clean_company
        name = clean_company(self.company.text())
        with self.ctx.scope() as s:
            set_setting(s, "company_name", name)
            auth.audit(s, self.ctx.username, "SETTING", f"firma adı: {name}")
        self.company.setText(name)
        win = self.window()                                 # shown at once in the sidebar and the window title
        if hasattr(win, "brand_sub"):
            from ...config import APP_NAME as _APP
            win.company = name
            win.brand_sub.setText(name or APP_TAGLINE)
            from ...i18n import t as _t
            win.setWindowTitle(" — ".join(x for x in (_t(_APP), name, self.ctx.user["full_name"]) if x))
        self.ctx.ok("Firma adı kaydedildi")

    def save_rules(self):
        from ... import workdays
        try:
            holidays = workdays.clean_holidays(self.holidays.toPlainText())
        except ValueError as e:
            return self.ctx.fail(str(e))
        with self.ctx.scope() as s:
            set_setting(s, "due_soon_days", str(self.due_days.value()))
            set_setting(s, "escalate_days", str(self.esc.value()))
            set_setting(s, "escalate_top_days", str(self.esc_top.value()))
            set_setting(s, "work_week", self.week.currentData())
            set_setting(s, "holidays", holidays)
            set_setting(s, "evidence_rule", self.evidence.currentData())
            auth.audit(s, self.ctx.username, "SETTING",
                       f"iş kuralları: yaklaşan {self.due_days.value()} iş günü, uyarı {self.esc.value()}/"
                       f"{self.esc_top.value()} iş günü, çalışma günleri {self.week.currentText()}, "
                       f"{len(workdays.parse_holidays(holidays))} tatil günü")
        self.ctx.ok("İş kuralları kaydedildi")
        self.ctx.data_changed.emit()

    def save_idle(self):
        with self.ctx.scope() as s:
            set_setting(s, "session_idle_min", str(self.idle_min.value()))
            auth.audit(s, self.ctx.username, "SETTING", f"oturum zaman aşımı: {self.idle_min.value()} dk")
        self.ctx.ok("Oturum zaman aşımı kaydedildi")

    def show_legal(self, key: str, title: str):
        from PyQt6.QtWidgets import QDialog, QPlainTextEdit

        from ... import i18n
        dlg = QDialog(self)
        dlg.setWindowTitle(title)
        dlg.resize(820, 640)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(22, 20, 22, 18)
        lay.setSpacing(12)
        lay.addWidget(label(title, h2=True))
        text = QPlainTextEdit(legal_text(key, i18n.LANG) or i18n.t(LEGAL_MISSING))
        text.setReadOnly(True)
        lay.addWidget(text, 1)
        close = button("Kapat")
        close.clicked.connect(dlg.accept)
        lay.addWidget(close, 0, Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def verify_backup(self):
        from datetime import datetime
        from ...db import verified_backup
        from ..worker import run_async
        path, _ = QFileDialog.getOpenFileName(self, "Sınanacak yedek", str(DATA_DIR / paths.BACKUPS), "SQLite (*.db)")
        if not path:
            return
        self.verify_btn.setEnabled(False)

        def check():
            with verified_backup(path):
                return f"{datetime.now():%d.%m.%Y %H:%M} · {Path(path).name}"

        def done(result, error):
            self.verify_btn.setEnabled(True)
            if error:
                self.ctx.fail(str(error))
                return
            with self.ctx.scope() as s:
                set_setting(s, "backup_verified", result)
            self.verify_lbl.setText(f"Son başarılı geri yükleme provası: {result}")
            self.ctx.ok("Yedek doğrulandı")

        run_async(check, done, self)

    def backup(self):
        d = QFileDialog.getExistingDirectory(self, "Yedek klasörü", str(Path.home()))
        if not d:
            return
        try:
            p = backup_database(self.ctx.engine, d)
        except Exception as e:
            return self.ctx.fail(str(e))
        self.ctx.ok(f"Yedek alındı: {p.name}")

    def copy_info(self):
        from PyQt6.QtWidgets import QApplication
        from ...services import support
        QApplication.clipboard().setText(support.info_text(support.system_info(self.ctx.engine)))
        self.ctx.ok("Sistem bilgisi panoya kopyalandı", keep=False)

    def support_bundle(self):
        from PyQt6.QtWidgets import QMessageBox
        from ...services import support
        q = QMessageBox(QMessageBox.Icon.Question, "Destek paketi",
                        "Pakete sistem bilgisi, işlem günlükleri ve hata kayıtları eklenecek.\n\n"
                        "Veritabanının bir kopyası da eklensin mi? (Sorunun aynısını görmek için gerekebilir; iş "
                        "kayıtlarını içerir. Parola özetleri kopyadan silinir.)", parent=self)
        with_db = q.addButton("Veritabanıyla", QMessageBox.ButtonRole.YesRole)
        q.addButton("Veritabanı olmadan", QMessageBox.ButtonRole.NoRole)
        cancel = q.addButton("Vazgeç", QMessageBox.ButtonRole.RejectRole)
        q.exec()
        if q.clickedButton() is cancel:
            return
        from datetime import datetime
        path, _ = QFileDialog.getSaveFileName(self, "Destek paketi", str(Path.home() / "Desktop" /
                                              f"support_pack_{datetime.now():%Y%m%d_%H%M}.zip"), "Zip (*.zip)")
        if not path:
            return
        res = {}
        if self.ctx.save_file(lambda: res.update(p=support.make_bundle(self.ctx.engine, path,
                                                                      q.clickedButton() is with_db)),
                              "Destek paketi oluşturuldu"):
            from PyQt6.QtCore import QUrl
            from PyQt6.QtGui import QDesktopServices
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(res["p"]).parent)))

    def restore(self):
        from ...db import inspect_backup
        path, _ = QFileDialog.getOpenFileName(self, "Geri yüklenecek yedek", str(DATA_DIR / paths.BACKUPS),
                                              "Veritabanı (*.db)")
        if not path:
            return
        try:
            info = inspect_backup(path)
        except ValueError as e:
            return self.ctx.fail(f"Yedek kullanılamaz: {e}")
        last = str(info["last"])[:16].replace("T", " ") or "—"
        from ..restore_dialog import run_restore
        run_restore(self, self.ctx, path,
                    f"{Path(path).name}\n\n{info['tasks']} iş · {info['history']} geçmiş kaydı · {info['users']} "
                    f"kullanıcı\nSon değişiklik: {last}\n\nBu yedekten sonraki tüm kayıtlar geri alınır. Mevcut "
                    "durumun güvenlik yedeği önce otomatik alınır.\nGeri yüklemeden sonra uygulama kapanır; yeniden "
                    "açıp giriş yapın.")
