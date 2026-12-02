# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""What the About pages show (desktop and web: the same texts): the open-source components, the copyright line and
the legal texts shown during setup."""
from .config import AUTHOR

# (name, what it is used for, license)
COMPONENTS = [("Python", "Çalışma ortamı", "PSF"), ("PyQt6 / Qt 6", "Arayüz, yazdırma, SVG", "GPL v3 / LGPL"),
              ("SQLAlchemy", "Veritabanı erişimi", "MIT"), ("SQLite", "Veritabanı", "Kamu malı"),
              ("openpyxl", "Excel içe / dışa aktarma", "MIT"), ("qrcode", "QR kod (web adresi)", "BSD"),
              ("Feather Icons", "Simgeler", "MIT")]

TAGLINE = "Dijital iş, görev ve proje takip platformu"

# (key, title): the same files the installer shows (docs/legal); never edited or shortened here
LEGAL = [("terms", "Lisans ve Kullanım Bilgileri"), ("privacy", "Kişisel Veriler (KVKK)")]
LEGAL_MISSING = "Metin bulunamadı. Uygulamayı yeniden kurun."


def legal_text(key: str, lang: str = "tr") -> str:
    """The legal text in the given language ("tr", otherwise English); "" if the file is missing."""
    from .help import app_base
    name = {"terms": ("LISANS.tr.txt", "LICENCE.en.txt"),
            "privacy": ("ACIK_RIZA.tr.txt", "CONSENT.en.txt")}[key][0 if lang == "tr" else 1]
    path = app_base() / "docs" / "legal" / name
    return path.read_text(encoding="utf-8-sig").strip() if path.is_file() else ""


def copyright_line() -> str:
    return f"© 2026 {AUTHOR}. MIT lisansı ile sunulur."
