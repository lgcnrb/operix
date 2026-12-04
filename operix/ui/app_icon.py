# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Application icon: the OPERIX mark — a radar / target sign on a rounded tile ("all operations, one centre") in the
accent colour: Windows' own accent under "Windows ile aynı", otherwise the chosen accent; redrawn when it changes.
Generated from vector (SVG); multi-size QIcon for window / taskbar, .ico for shortcuts / packaging."""
from pathlib import Path

from PyQt6.QtGui import QColor, QIcon, QImage, QPixmap

from .icons import render_svg

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
<defs>
 <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/>
 </linearGradient>
</defs>
<rect x="8" y="8" width="240" height="240" rx="58" fill="url(#g)"/>
<g fill="none" stroke="#FFFFFF" stroke-linecap="round">
 <path d="M128 52 A76 76 0 1 0 204 128" stroke-width="16"/>
 <path d="M128 90 A38 38 0 1 0 166 128" stroke-width="14" stroke-opacity=".85"/>
 <path d="M128 128 L186 70" stroke-width="12"/>
</g>
<circle cx="128" cy="128" r="14" fill="#FFFFFF"/>
<circle cx="192" cy="64" r="16" fill="{dot}"/>
</svg>"""

SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
DEFAULT_TONE = ("#0078D4", "#003E92", "#99EBFF")     # Windows' default blue: the web icon and the packaged files
_icons: dict[tuple, QIcon] = {}


def _shade(hex_: str, to: str, share: float) -> str:
    a, b = QColor(hex_), QColor(to)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * share) for x, y in
                                   ((a.red(), b.red()), (a.green(), b.green()), (a.blue(), b.blue())))


def colors() -> tuple[str, str, str]:
    """(tile top, tile bottom, dot) of the current theme: Windows' accent palette (Accent → Dark2, Light3), or the
    chosen accent's light-theme colour (Windows' default blue before any theme is set)."""
    from .theme import ACCENTS, T
    pal = T.c.get("windows_palette")
    if pal:
        return pal[3], pal[5], pal[0]
    if T.c.get("fixed_accent") or T.c.get("accent") in (None, "mavi"):
        return DEFAULT_TONE
    main = ACCENTS[T.c["accent"]][1][0]
    return _shade(main, "#FFFFFF", .12), _shade(main, "#000000", .38), _shade(main, "#FFFFFF", .6)


def svg(tone: tuple[str, str, str] | None = None) -> str:
    top, bottom, dot = tone or colors()
    return SVG.replace("{top}", top).replace("{bottom}", bottom).replace("{dot}", dot)


def image(size: int, tone: tuple[str, str, str] | None = None) -> QImage:
    return render_svg(svg(tone), size, size)      # without the QtSvg binding (see icons.render_svg)


def pixmap(size: int, ratio: float = 2.0) -> QPixmap:
    pm = QPixmap.fromImage(image(round(size * ratio)))
    pm.setDevicePixelRatio(ratio)
    return pm


def app_icon() -> QIcon:
    tone = colors()
    if tone not in _icons:
        icon = QIcon()
        for s in SIZES:
            icon.addPixmap(QPixmap.fromImage(image(s, tone)))
        _icons[tone] = icon
    return _icons[tone]


def follow_theme(app):
    """The window / taskbar icon takes the new accent colour when the theme changes."""
    from .theme import T
    T.changed.connect(lambda: app.setWindowIcon(app_icon()))


def bind_logo(label, size: int):
    """A QLabel showing the mark, redrawn in the new colour when the theme changes."""
    from .theme import T

    def paint():
        try:
            label.setPixmap(pixmap(size))
        except RuntimeError:                       # the label is gone
            T.changed.disconnect(paint)
    paint()
    T.changed.connect(paint)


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
