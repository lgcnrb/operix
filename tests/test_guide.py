"""In-app help: every page has real help text (also in English), the help window follows the theme, the short
guide covers every page; app code reads __file__ only in development branches."""
from pathlib import Path


def test_short_guide_covers_every_page():
    from operix import help as hp
    from operix.navigation import NAV
    html = hp.builtin_html()
    for _key, _title, _icon, _perm, _mod, cls in NAV:
        assert cls in hp.HELP, cls
        assert hp.HELP[cls][0] in html
    assert "Gecikme" in html and "Hiçbir şey silinmez" in html


def test_app_code_never_reads_module_file_unguarded():
    """__file__ may only be used in development-only branches (see operix/help.py, operix/autostart.py)."""
    root = Path(__file__).resolve().parents[1] / "operix"
    allowed = {"help.py", "autostart.py", "seal.py",       # seal.py: the key file of development / build only
               "paths.py",                                 # paths.app_root uses the executable in a frozen build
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
    for name, (_title, items) in hp.HELP.items():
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


def test_the_short_guide_is_one_finished_page_in_both_languages():
    """The short guide (the fallback when the illustrated one is missing): contents, quick start for every role, the life of a task, who does what, slips, words, every page
    and questions; a search box and print; every text also in English."""
    import re
    from operix import help as hp, i18n
    from operix.config import ROLES
    html = hp.builtin_html()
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
        en = hp.builtin_html()
        assert "The life of a task" in en and "Who does what" in en and "lang='en'" in en
    finally:
        i18n.install("tr")


def test_the_illustrated_guide_is_built_from_its_source_in_both_languages(monkeypatch):
    """docs/USER_GUIDE.<lang>.html is what tools/guide_build.py makes of the Markdown and the screenshots (rebuild it
    after changing either); both languages have the same chapters, groups and pictures, each language its own
    screenshots; the program serves the guide of its language and falls back to the short guide."""
    import re
    from operix import help as hp, i18n
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / "tools"))
    import guide_build as gb
    shape = {}
    for lang in ("tr", "en"):
        built = gb.build(lang)
        assert (root / "docs" / f"USER_GUIDE.{lang}.html").read_text(encoding="utf-8") == built, \
            f"USER_GUIDE.{lang}.html is out of date: run python tools/guide_build.py"
        assert "id='q'" in built and "window.print" in built and "@media print" in built
        assert "src='http" not in built and "<link" not in built           # one file: nothing from the network
        source = (root / "docs" / f"USER_GUIDE.{lang}.md").read_text(encoding="utf-8")
        pictures = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", source)
        assert pictures and all(p.startswith(f"guide/{lang}/") for p in pictures)
        chapters = gb.parse(source)["chapters"]
        assert [c["num"] for c in chapters] == list(range(1, len(chapters) + 1))   # numbered with no gap
        groups = [c["group"] for c in chapters]
        breaks = [i for i in range(len(groups)) if i == 0 or groups[i] != groups[i - 1]]
        shape[lang] = (len(chapters), breaks, [Path(p).name for p in pictures])
    assert shape["tr"] == shape["en"]
    assert hp.manual_html() == (root / "docs" / "USER_GUIDE.tr.html").read_text(encoding="utf-8")
    i18n.install("en")
    try:
        assert "lang='en'" in hp.manual_html()
    finally:
        i18n.install("tr")
    monkeypatch.setattr(hp, "guide_file", lambda lang=None: root / "docs" / "missing" / "USER_GUIDE.tr.html")
    assert hp.manual_html() == hp.builtin_html()


def test_the_guide_opens_in_a_window_of_the_program(monkeypatch):
    """Kullanım kılavuzu opens in the program (not the browser): every chapter in the list, pictures from the files,
    chapter links and previous / next, search narrows the list; the same window is raised when opened again, and
    without the guide's source the browser takes over."""
    from PyQt6.QtCore import QUrl
    from PyQt6.QtWidgets import QApplication, QWidget
    from operix import guide
    from operix.ui import guide_window as gw
    app = QApplication.instance() or QApplication([])
    host = QWidget()
    win = gw.open_guide(host, "tr")
    try:
        doc = guide.load("tr")
        assert win is not None and win.isVisible() and gw.open_guide(host, "tr") is win
        assert set(win._items) == {0} | {c["num"] for c in doc["chapters"]}
        win.show_page(4)
        html = win.view.toHtml()
        assert "file:///" in html and "02_home_staff.png" in html and doc["chapters"][3]["title"] in html
        win._step(1)
        assert win.current == 5
        win._link(QUrl("#ch-8-3"))
        assert win.current == 8
        win.search.setText("kanıt")
        shown = [n for n, it in win._items.items() if n and not it.isHidden()]
        assert shown and all("kanıt" in win.words[n] for n in shown) and len(shown) < len(doc["chapters"])
        win.search.setText("zzzz yok")
        assert win.none.isVisibleTo(win)
    finally:
        win.close()
        app.processEvents()
    opened = []
    monkeypatch.setattr(guide, "load", lambda lang: None)
    assert gw.open_guide(QWidget(), "tr") is None
    from operix.ui import main_window
    monkeypatch.setattr("PyQt6.QtGui.QDesktopServices.openUrl", lambda url: opened.append(url) or True)
    fake = type("W", (QWidget,), {"show_manual": main_window.MainWindow.show_manual})()
    fake.show_manual()
    assert opened and opened[0].toLocalFile().endswith(".html")
