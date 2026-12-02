"""UI language: in Turkish the texts stay as they are; in English the dictionary, templates and composite texts are
translated; data (task title, person, department) is not translated; no untranslated text is left in the English
UI."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from operix import i18n

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def en():
    i18n.LANG = "en"
    i18n._load()
    yield i18n.t
    i18n.LANG = "tr"
    i18n._CACHE.clear()


def test_turkish_is_untouched():
    assert i18n.LANG == "tr"
    assert i18n.t("Kaydet") == "Kaydet" and i18n.tc("Açık") == "Açık"


def test_dictionary_entries_are_well_formed():
    from operix import i18n_en, i18n_en_ui
    seen = {}
    for data in (i18n_en.DATA, i18n_en_ui.DATA):
        for line in data.splitlines():
            if " || " not in line:
                continue
            src, dst = (x.strip() for x in line.split(" || ", 1))
            assert src and dst, line
            n_src = src.count("{}")
            idx = [int(x) for x in __import__("re").findall(r"\{(\d+)\}", dst)]
            assert all(i < n_src for i in idx), f"şablon sırası taşıyor: {line}"
            if not idx:
                assert dst.count("{}") == n_src, f"yer tutucu sayısı farklı: {line}"
            assert seen.setdefault(src, dst) == dst, f"aynı metne iki farklı çeviri: {src}"


def test_exact_patterns_and_composites(en):
    t = en
    assert t("Kaydet") == "Save"
    assert t("Parola en az 8 karakter olmalı") == "Password must be at least 8 characters"
    # templates: the values stay as they are (department name = data), the order may change
    assert t("Bakım departmanında 3 açık iş var; önce başka departmana aktarın veya kapatın") ==         "The Bakım department has 3 open tasks; move them to another department or close them first"
    assert t("#12: tamamlandı ama gerçek bitiş tarihi yok") == "#12: completed but no actual end date"
    assert t("4 gün gecikti (plan 01.12.2026)") == "4 days overdue (planned 01.12.2026)"
    assert t("Yaklaşan (3)") == "Due soon (3)" and t("Açık (13)") == "Open (13)"
    assert t("13 iş") == "13 tasks"                                   # number + word
    assert t("Yönetim paneli  (Ctrl+1)") == "Management dashboard  (Ctrl+1)"
    assert t("admin · Sistem yöneticisi") == "admin · System administrator"
    assert t("Gerçekleşen bitiş tarihi girilmeden iş tamamlandı sayılamaz") ==         "A task cannot count as completed without its actual end date"
    assert t("Plan bitiş") == "Planned end" and t("Plan bitiş:") == "Planned end:"


def test_data_is_not_translated(en):
    t, tc = en, i18n.tc
    for data in ("#12", "1-02-03-00000-00001", "Pres 3 hidrolik ünite bakımı", "Sistem Yöneticisi"):
        assert t(data) == data
    assert tc("Açık") == "Open"                        # status cell: exact match is translated
    assert tc("Kompresör 3 iş") == "Kompresör 3 iş"      # no pattern / partial translation in cells
    assert i18n.tx("tema", "Açık") == "Light"            # contextual: theme name


@pytest.mark.skipif(not os.environ.get("QT_QPA_PLATFORM") and sys.platform != "win32", reason="ekran yok")
def test_english_ui_has_no_untranslated_text():
    """All pages and operation types open in English (in a separate process: Qt wrappers must not leak into other tests)."""
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONIOENCODING="utf-8")
    out = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "i18n_check.py"), "--json"],
                         capture_output=True, text=True, encoding="utf-8", env=env, timeout=600)
    assert out.returncode == 0, out.stderr[-3000:]
    left = json.loads(out.stdout.strip().splitlines()[-1])
    assert left == {}, f"çevrilmemiş metinler: {left}"
