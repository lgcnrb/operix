# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Application icon: the OPERIX mark — a radar / target sign on a rounded dark-green tile ("all operations, one
centre"). Generated from vector (SVG); multi-size QIcon for window / taskbar, .ico for shortcuts / packaging."""
from pathlib import Path

from PyQt6.QtGui import QIcon, QImage, QPixmap

from .icons import render_svg

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
<defs>
 <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#2E8A68"/><stop offset="1" stop-color="#16533F"/>
 </linearGradient>
</defs>
<rect x="8" y="8" width="240" height="240" rx="58" fill="url(#g)"/>
<g fill="none" stroke="#FFFFFF" stroke-linecap="round">
 <path d="M128 52 A76 76 0 1 0 204 128" stroke-width="16"/>
 <path d="M128 90 A38 38 0 1 0 166 128" stroke-width="14" stroke-opacity=".85"/>
 <path d="M128 128 L186 70" stroke-width="12"/>
</g>
<circle cx="128" cy="128" r="14" fill="#FFFFFF"/>
<circle cx="192" cy="64" r="16" fill="#7FE0B6"/>
</svg>"""

SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
_icon: QIcon | None = None


def image(size: int) -> QImage:
    return render_svg(SVG, size, size)            # without the QtSvg binding (see icons.render_svg)


def pixmap(size: int, ratio: float = 2.0) -> QPixmap:
    pm = QPixmap.fromImage(image(round(size * ratio)))
    pm.setDevicePixelRatio(ratio)
    return pm


def app_icon() -> QIcon:
    global _icon
    if _icon is None:
        _icon = QIcon()
        for s in SIZES:
            _icon.addPixmap(QPixmap.fromImage(image(s)))
    return _icon


def write_ico(path: str | Path) -> bool:
    """Windows .ico file (256 px); for shortcuts or PyInstaller --icon."""
    return image(256).save(str(path), "ICO")


def set_windows_app_id(app_id: str = "lgcnrb.OPERIX"):
    """Make the Windows taskbar show the app's own icon instead of python.exe."""
    import sys
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
        except (AttributeError, OSError):
            pass
