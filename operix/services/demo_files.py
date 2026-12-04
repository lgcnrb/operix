# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Invented attachments for the sample data (services/demo.py): pictures drawn here pixel by pixel (no Qt, no extra
package — the services run without Qt) and Excel sheets with charts. Nothing is a real measurement or photo:
  - el_image: an electroluminescence picture of six cells — busbars, fingers, a crack and a dark area; `blur` draws
    the same picture out of focus (before a camera focus adjustment);
  - thermal_image: a furnace seen through a thermal camera, four heater zones, one of them cold (a failed heater),
    with its colour scale;
  - aoi_image: a cell under the optical inspection camera, a broken finger marked with a red frame;
  - route_map: the AGV routes between the stations, a blocked section marked;
  - temperature_log / iv_curve / calibration: Excel sheets with their table and a native chart;
  - checklist (CSV) and permit (text)."""
import io
import math
import random
import struct
import zlib
from functools import lru_cache


# ---------------------------------------------------------------- PNG
def _png(w: int, h: int, px: list[list[tuple[int, int, int]]]) -> bytes:
    raw = b"".join(b"\x00" + bytes(c for p in row for c in p) for row in px)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _clip(v: float) -> int:
    return 0 if v < 0 else 255 if v > 255 else int(v)


def _box_blur(g: list[list[float]], r: int) -> list[list[float]]:
    """A box blur (rows, then columns) with running sums."""
    def line(a: list[float]) -> list[float]:
        n, acc, out = len(a), 0.0, []
        pre = [0.0]
        for v in a:
            acc += v
            pre.append(acc)
        for i in range(n):
            lo, hi = max(0, i - r), min(n, i + r + 1)
            out.append((pre[hi] - pre[lo]) / (hi - lo))
        return out
    rows = [line(row) for row in g]
    cols = [line(list(c)) for c in zip(*rows)]
    return [list(r_) for r_ in zip(*cols)]


# ---------------------------------------------------------------- pictures
@lru_cache(maxsize=4)
def el_image(blur: bool = False) -> bytes:
    """Six cells (3 × 2) in electroluminescence: bright silicon, dark busbars and faint fingers, a crack in one cell,
    a dark (inactive) corner in another."""
    cw, gap, cols, rows_ = 170, 6, 3, 2
    w, h = cols * cw + (cols + 1) * gap, rows_ * cw + (rows_ + 1) * gap
    rnd = random.Random(11)
    g = [[18.0] * w for _ in range(h)]
    for cy in range(rows_):
        for cx in range(cols):
            x0, y0 = gap + cx * (cw + gap), gap + cy * (cw + gap)
            k = cy * cols + cx
            for y in range(cw):
                for x in range(cw):
                    dx, dy = (x - cw / 2) / cw, (y - cw / 2) / cw
                    v = 205 - 70 * (dx * dx + dy * dy) + rnd.gauss(0, 7)
                    if y % 7 == 0:
                        v -= 18                              # fingers
                    if any(abs(x - b) < 2 for b in (42, 85, 128)):
                        v = 55                               # busbars
                    if k == 1 and abs((y - 20) - 0.9 * (x - 30)) < 1.6 and 30 < x < 150:
                        v *= 0.25                            # a crack
                    if k == 4 and x + y > 2 * cw - 70:
                        v *= 0.35                            # a dark, inactive corner
                    g[y0 + y][x0 + x] = v
    if blur:
        g = _box_blur(g, 4)
    return _png(w, h, [[(_clip(v),) * 3 for v in row] for row in g])


_IRON = [(0.0, (0, 0, 10)), (0.2, (45, 0, 95)), (0.42, (160, 0, 135)), (0.6, (225, 60, 30)), (0.8, (255, 175, 0)),
         (1.0, (255, 250, 215))]


def _ironbow(t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    for (a, ca), (b, cb) in zip(_IRON, _IRON[1:]):
        if t <= b:
            f = (t - a) / (b - a)
            return tuple(_clip(ca[i] + (cb[i] - ca[i]) * f) for i in range(3))
    return _IRON[-1][1]


@lru_cache(maxsize=2)
def thermal_image(cold_zone: int = 2) -> bytes:
    """A diffusion furnace through a thermal camera: the tube with four heater zones, zone `cold_zone` (0-3) cold;
    a colour scale on the right."""
    w, h, bar = 460, 300, 30
    rnd = random.Random(5)
    px = []
    for y in range(h):
        row = []
        for x in range(w - bar - 10):
            t = 0.12 + rnd.gauss(0, 0.012)
            if 70 < y < 230:                                     # the tube
                zone = min(3, (x - 20) // 100) if x > 20 else -1
                edge = 1 - abs(y - 150) / 80
                if 0 <= zone and x < 420:
                    t = 0.35 + 0.55 * edge ** 0.6
                    if zone == cold_zone:
                        t = 0.22 + 0.2 * edge ** 0.6             # the failed heater
                    t += 0.05 * math.sin(x / 9) + rnd.gauss(0, 0.015)
            row.append(_ironbow(t))
        row += [(30, 30, 30)] * 10
        row += [_ironbow(1 - y / h)] * bar                       # the scale
        px.append(row)
    return _png(w, h, px)


@lru_cache(maxsize=1)
def aoi_image() -> bytes:
    """A cell under the optical inspection camera: blue nitride, silver fingers and busbars, one finger broken for
    a stretch; the defect framed in red."""
    w, h = 420, 300
    rnd = random.Random(3)
    px = []
    fx0, fx1, fy = 200, 255, 135
    for y in range(h):
        row = []
        for x in range(w):
            n = rnd.gauss(0, 6)
            c = (24 + n, 46 + n, 108 + n)
            if y % 9 == 0 and not (y == fy and fx0 <= x <= fx1):
                c = (186 + n, 188 + n, 196 + n)                  # fingers (one broken)
            if any(abs(x - b) < 4 for b in (70, 210, 350)):
                c = (205 + n, 205 + n, 210 + n)                  # busbars
            if (abs(x - (fx0 - 8)) < 2 or abs(x - (fx1 + 8)) < 2) and fy - 14 <= y <= fy + 14 \
                    or (abs(y - (fy - 14)) < 2 or abs(y - (fy + 14)) < 2) and fx0 - 8 <= x <= fx1 + 8:
                c = (235, 40, 40)                                # the mark
            row.append(tuple(_clip(v) for v in c))
        px.append(row)
    return _png(w, h, px)


@lru_cache(maxsize=1)
def route_map() -> bytes:
    """The AGV routes: the floor grid, the stations, the routes in blue, the vehicles in orange and a blocked
    section in red."""
    w, h = 520, 320
    stations = [(30, 30, 110, 80), (400, 30, 490, 80), (30, 240, 110, 290), (400, 240, 490, 290), (220, 130, 300, 190)]
    routes = [((110, 55), (400, 55)), ((110, 265), (400, 265)), ((70, 80), (70, 240)), ((445, 80), (445, 240)),
              ((260, 55), (260, 130)), ((260, 190), (260, 265))]
    agvs = [(180, 55), (445, 150), (260, 230)]
    px = [[(236, 238, 240)] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if x % 40 == 0 or y % 40 == 0:
                px[y][x] = (222, 225, 228)
    for x0, y0, x1, y1 in stations:
        for y in range(y0, y1):
            for x in range(x0, x1):
                px[y][x] = (120, 128, 138) if x in (x0, x1 - 1) or y in (y0, y1 - 1) else (176, 184, 194)
    for (x0, y0), (x1, y1) in routes:
        for y in range(min(y0, y1) - 2, max(y0, y1) + 3):
            for x in range(min(x0, x1) - 2, max(x0, x1) + 3):
                px[y][x] = (0, 95, 184)
    for y in range(255, 276):                                     # a blocked section
        for x in range(300, 360):
            if abs((x - 300) - (y - 255) * 3) < 4 or abs((x - 300) - (275 - y) * 3) < 4 or y in (255, 275):
                px[y][x] = (196, 43, 28)
    for cx, cy in agvs:
        for y in range(cy - 9, cy + 10):
            for x in range(cx - 9, cx + 10):
                if (x - cx) ** 2 + (y - cy) ** 2 <= 81:
                    px[y][x] = (230, 120, 0)
    return _png(w, h, px)


# ---------------------------------------------------------------- Excel sheets with a chart
def _book(title: str, where: str, head: list[str], rows: list[list], chart: str, x_title: str, y_title: str) -> bytes:
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, Reference, ScatterChart, Series
    wb = Workbook()
    ws = wb.active
    ws.title = "Ölçümler"
    ws.append([title])
    ws.append([f"Yer / ekipman: {where}"])
    ws.append([])
    ws.append(head)
    for r in rows:
        ws.append(r)
    first, last = 5, 4 + len(rows)
    if chart == "scatter":
        ch = ScatterChart()
        for col in range(2, len(head) + 1):
            s = Series(Reference(ws, min_col=col, min_row=first - 1, max_row=last),
                       Reference(ws, min_col=1, min_row=first, max_row=last), title_from_data=True)
            ch.series.append(s)
    else:
        ch = LineChart()
        ch.add_data(Reference(ws, min_col=2, max_col=len(head), min_row=first - 1, max_row=last), titles_from_data=True)
        ch.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    ch.title, ch.x_axis.title, ch.y_axis.title = title, x_title, y_title
    ch.width, ch.height = 20, 10
    ws.add_chart(ch, f"{chr(ord('A') + len(head) + 1)}4")
    for col in "ABCD":
        ws.column_dimensions[col].width = 16
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def temperature_log(title: str, where: str) -> bytes:
    """A bath's temperature over 24 hours against its set point: it falls away after the controller fault."""
    rows = []
    for hour in range(24):
        v = 80 + 0.4 * math.sin(hour) if hour < 14 else 80 - 1.8 * (hour - 13) + 0.3 * math.sin(hour)
        rows.append([f"{hour:02d}:00", round(v, 1), 80])
    return _book(title, where, ["Saat", "Ölçülen (°C)", "Ayar (°C)"], rows, "line", "Saat", "°C")


def iv_curve(title: str, where: str) -> bytes:
    """The reference cell's I-V curve, measured and the reference value."""
    isc, voc = 13.6, 0.715
    rows = []
    for i in range(0, 37):
        v = round(voc * i / 36, 3)
        cur = max(0.0, isc * (1 - math.exp((v - voc) / 0.032)))
        rows.append([v, round(cur, 2), round(cur * 1.004, 2)])
    return _book(title, where, ["Gerilim (V)", "Ölçülen (A)", "Referans (A)"], rows, "scatter", "V", "A")


def calibration(title: str, where: str) -> bytes:
    """A gauge's error at five pressures, before and after the calibration, with its tolerance."""
    rows = [[p, e1, e2, 0.5] for p, e1, e2 in ((10, 0.4, 0.1), (25, 0.7, 0.2), (50, 0.9, 0.1), (75, 1.2, -0.1),
                                               (100, 1.4, 0.2))]
    return _book(title, where, ["Basınç (mbar)", "Hata önce (%)", "Hata sonra (%)", "Tolerans (%)"], rows, "line",
                 "mbar", "%")


def measurements(title: str, where: str) -> bytes:
    """Five measuring points against their limit."""
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Ölçümler"
    ws.append([title])
    ws.append([f"Yer / ekipman: {where}"])
    ws.append([])
    ws.append(["Nokta", "Ölçülen", "Sınır", "Sonuç"])
    for i, (v, lim) in enumerate(((42.5, 60), (47.1, 60), (58.9, 60), (39.8, 60), (61.2, 60)), start=1):
        ws.append([f"N{i}", v, lim, "Uygun" if v <= lim else "Sınır üstü"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def checklist() -> bytes:
    return ("﻿Madde;Durum;Not\r\nErişim yolu açık;Uygun;\r\nEtiket / işaret;Uygun;\r\n"
            "Kalibrasyon / test tarihi;Uygun;Son test geçen ay\r\nHasar / korozyon;Eksik;Bir bağlantı "
            "değişecek\r\n").encode("utf-8")


def permit(title: str, place: str) -> bytes:
    return (f"KİMYASAL HAT İŞ İZNİ\r\nİş: {title}\r\nYer: {place}\r\nÖnlemler: hat kapatıldı ve kilitlendi, gaz ölçümü "
            "yapıldı, gözcü atandı, alan kapatıldı.\r\nGeçerlilik: tek vardiya.\r\n").encode("utf-8")
