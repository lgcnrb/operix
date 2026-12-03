"""In-app help: every page has real help text (also in English), the help window follows the theme, the short
guide covers every page; app code reads __file__ only in development branches."""
from pathlib import Path


def test_short_guide_covers_every_page():
    from operix import help as hp
    from operix.navigation import NAV
    html = hp.manual_html()
    for _key, _title, _icon, _perm, _mod, cls in NAV:
        assert cls in hp.HELP, cls
        assert hp.HELP[cls][0] in html
    assert "Gecikme" in html and "Hiçbir şey silinmez" in html


def test_app_code_never_reads_module_file_unguarded():
    """__file__ may only be used in development-only branches (see operix/help.py, operix/autostart.py)."""
    root = Path(__file__).resolve().parents[1] / "operix"
    allowed = {"help.py", "autostart.py", "seal.py",       # seal.py: the key file of development / build only
               "server.py"}                                # web/server.py static_dir: only when there is no _MEIPASS
    hits = [p.name for p in root.rglob("*.py") if "__file__" in p.read_text(encoding="utf-8") and p.name not in allowed]
    assert hits == []

def test_page_help_is_themed_and_every_page_has_real_content(monkeypatch):
    """The (i) button: text in the theme colours (was a white box in the dark theme) and more than one line of help."""
    from PyQt6.QtWidgets import QApplication, QDialog, QWidget
    from operix import help as hp, i18n
    from operix.ui import base
    from operix.ui.theme import T, apply_theme
    app = QApplication.instance() or QApplication([])
    for name, (title, items) in hp.HELP.items():
        assert items and all(t.strip() and x.strip() for t, x in items), name
    assert len(hp.HELP["TasksPage"][1]) >= 4 and "CalendarPage" in hp.HELP and "DepartmentsPage" in hp.HELP
    i18n.install("en")
    try:
        for _name, (title, items) in hp.HELP.items():          # every help text has an English version
            for text in [title] + [p for it in items for p in it]:
                if any(ch in text for ch in "çğıöşüÇĞİÖŞÜ"):
                    assert i18n.t(text) != text, text
    finally:
        i18n.install("tr")
    apply_theme(app, "dark")
    try:
        seen = {}

        class Page(QWidget):
            title = "Ayarlar"
        Page.__name__ = "SettingsPage"
        monkeypatch.setattr(QDialog, "exec", lambda self: seen.update(css=self.page_help_browser.styleSheet(),
                                                                        text=self.page_help_browser.toPlainText()))
        base.show_page_help(Page())
        assert f"background:{T.c['surface']}" in seen["css"] and "background:#FFFFFF" not in seen["css"]
        assert "yedekleme" in seen["text"]
    finally:
        apply_theme(app, "light")


def test_the_guide_is_one_finished_page_in_both_languages():
    """The guide: contents, quick start for every role, the life of a task, who does what, slips, words, every page
    and questions; a search box and print; every text also in English."""
    import re
    from operix import help as hp, i18n
    from operix.config import ROLES
    html = hp.manual_html()
    for anchor in ("start", "roles", "flow", "who", "slips", "words", "pages", "faq"):
        assert f"id='{anchor}'" in html and f"href='#{anchor}'" in html
    assert {r for r, _w, _s in hp.ROLES_GUIDE} == set(ROLES.values())
    assert "id='q'" in html and "window.print" in html and "@media print" in html
    texts = [x for r in hp.ROLES_GUIDE for x in (r[0], r[1], *r[2])]
    texts += [x for rows in (hp.FLOW_GUIDE, hp.MATRIX_GUIDE, hp.SLIPS_GUIDE, hp.GLOSSARY, hp.FAQ) for r in rows
              for x in r]
    texts += re.findall(r"e\('([^']+)'\)", (Path(hp.__file__)).read_text(encoding="utf-8"))
    i18n.install("en")
    try:
        missing = [x for x in texts if re.search(r"[çğıöşüÇĞİÖŞÜ]", x) and i18n.t(x) == x]
        assert missing == []
        en = hp.manual_html()
        assert "The life of a task" in en and "Who does what" in en and "lang='en'" in en
    finally:
        i18n.install("tr")
