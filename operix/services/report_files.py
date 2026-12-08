# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Report outputs and saved versions (the standard's §21.2):
  - CSV: UTF-8 (with BOM, so Excel reads Turkish letters), semicolon separated, a text cell that starts like a formula
    (= + - @) is written as text (formula injection);
  - PDF: title, the report's facts (generated at, formula version, work days, rows), the table with its header
    repeated on every page, page numbers 'Sayfa i / n' — written by hand (no Qt, no extra package: the web server
    runs without Qt);
  - versions: a report can be saved as a version (JSON, with the formula and data version); a saved version never
    changes, a new computation is a new version. Everyone sees their own versions, administrators and managers
    all of them."""
import csv
import io
import json
from datetime import date, datetime
from datetime import timedelta as _td

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import authz, fmt
from ..config import can
from ..errors import DomainError
from ..models import ReportSnapshot
from . import reports, tasks


class ReportFileError(DomainError):
    pass


def _meta_lines(rep: dict) -> list[str]:
    m = rep.get("meta", {})
    lines = [f"Oluşturulma: {m.get('generated_at', '')}", f"Formül sürümü: {m.get('formula_version', '')}",
             "Süreler: iş günü", f"Satır: {len(rep.get('rows', []))} · kapsamdaki iş: {m.get('tasks', '')}"]
    if reports.scope(rep):
        lines.insert(0, f"Kapsam: {reports.scope(rep)}")
    return lines


def _safe(v):
    if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v                                    # never a formula in a spreadsheet
    return v


def csv_bytes(rep: dict) -> bytes:
    heads, values = reports.excel_rows(rep)
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow([_safe(h) for h in heads])
    for row in values:
        w.writerow([_safe(v.isoformat() if isinstance(v, (date, datetime)) else v) for v in row])
    return ("﻿" + buf.getvalue()).encode("utf-8")


# PDF without any extra package: the standard Helvetica fonts with a Turkish encoding (the base-14 fonts carry
# Ğ ğ İ ı Ş ş; the codes 128…133 are mapped to them), A4 portrait, the header row repeated on every page.
_TR_CODES = {"Ğ": 128, "ğ": 129, "İ": 130, "ı": 131, "Ş": 132, "ş": 133}
_PLAIN = {"→": "->", "−": "-", "–": "-", "✓": "v", "✕": "x", "⛔": "!", "▲": "^", "▼": "v", "…": "...", "\u00a0": " "}
_W, _H, _M = 595.0, 842.0, 34.0                         # A4 portrait, points; margin


def _pdf_text(s: str) -> bytes:
    out = bytearray()
    for ch in str(s):
        ch = _PLAIN.get(ch, ch)
        for c in ch:
            if c in _TR_CODES:
                out.append(_TR_CODES[c])
                continue
            try:
                b = c.encode("cp1252")
            except UnicodeEncodeError:
                b = b"?"
            if b in (b"(", b")", b"\\"):
                out += b"\\" + b
            else:
                out += b
    return bytes(out)


def _width(s: str, size: float) -> float:
    """Approximate Helvetica width: narrow letters, wide capitals and digits."""
    w = 0.0
    for c in str(s):
        w += (0.28 if c in "iılIjtf.,:;'|!" else 0.75 if c in "mwMW@%" else 0.62 if c.isupper() or c.isdigit()
              else 0.33 if c == " " else 0.52)
    return w * size


def _wrap(s: str, width: float, size: float) -> list[str]:
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if _width(test, size) <= width or not cur:
            while _width(test, size) > width and len(test) > 1:      # one very long word: cut it
                k = max(1, int(len(test) * width / _width(test, size)) - 1)
                lines.append(test[:k])
                test = test[k:]
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur or not lines:
        lines.append(cur)
    return lines


def _day(d) -> date:
    """A week end of the flow: a date, or its ISO text in a saved version."""
    return date.fromisoformat(d) if isinstance(d, str) else d


def _rgb(hex_: str) -> str:
    h = hex_.lstrip("#")
    return " ".join(f"{int(h[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4))


def pdf_bytes(rep: dict) -> bytes:
    """The report as a PDF, sized to A4, in the look of the printed preview: on the first page what it answers, its
    scope and the four figures; the table with its header on every page and zebra rows (the flow report also its
    weekly arrivals / finishes); the report's name at the top and 'Sayfa i / n' at the bottom of every page."""
    m = rep.get("meta", {})
    width, height = _W, _H
    avail = width - 2 * _M
    top_y, foot_y = height - _M, _M                            # the text runs between the running header and the footer
    pages: list[list[bytes]] = []
    ops: list[bytes] = []
    ink, muted, accent = "#1A1A1A", "#5F6B7A", "#005FB8"

    def text(x, y, s, font="F1", fs=8.0, color=ink):
        ops.append(f"{_rgb(color)} rg BT /{font} {fs} Tf {x:.1f} {y:.1f} Td (".encode() + _pdf_text(s) + b") Tj ET")

    def rect(x, y, w, h, color):
        ops.append(f"{_rgb(color)} rg {x:.1f} {y:.1f} {w:.1f} {h:.1f} re f".encode())

    def hline(y, color="#DDE3EA", wd=0.5):
        ops.append(f"{_rgb(color)} RG {wd} w {_M:.1f} {y:.1f} m {_M + avail:.1f} {y:.1f} l S".encode())

    def new_page() -> float:
        nonlocal ops
        ops = []
        pages.append(ops)
        text(_M, top_y - 9, "OPERIX", "F2", 7.5, accent)
        text(_M + _width("OPERIX  ", 7.5), top_y - 9, rep.get("title", ""), "F1", 7.5, muted)
        sc = reports.scope(rep)
        if sc:
            text(_M + avail - _width(sc, 7.5), top_y - 9, sc, "F1", 7.5, muted)
        hline(top_y - 14)
        return top_y - 26

    def room(y, need) -> float:
        return new_page() if y - need < foot_y + 22 else y

    def table(y, heads, numeric, rows, bold, tones) -> float:
        size = 8.0 if len(heads) > 9 else 8.5
        lead = size + 2.2
        date_heads = {"İlk termin", "Güncel termin", "Takip", "Plan başlangıç", "Gerçek başlangıç",
                      "Gerçek bitiş", "Termin", "Tarih"}
        short_heads = {"No", "Öncelik", "Durum"} | date_heads
        minimum, want = [], []
        for k, h in enumerate(heads):
            header = max(_width(w, size) for w in h.split() or [""])
            data = max((_width(r[k], size) for r in rows), default=0)
            floor = max(header, min(data, 76)) if h in short_heads else max(header, 20)
            minimum.append(floor + 9)
            want.append(max(floor, min(data, 190)) + 9)
        extra_width = sum(want) - sum(minimum)
        fraction = max(0, min(1, (avail - sum(minimum)) / extra_width)) if extra_width else 0
        cols = [low + fraction * (high - low) for low, high in zip(minimum, want)]
        if sum(cols) > avail:
            cols = [c * avail / sum(cols) for c in cols]
        if sum(cols) < avail and cols:
            extra = (avail - sum(cols)) / len(cols)
            cols = [c + extra for c in cols]

        def head(y):
            hl = [_wrap(h, c - 6, size) for h, c in zip(heads, cols)]
            hh = max(len(x) for x in hl) * lead + 6
            rect(_M, y - hh, avail, hh, "#17385C")
            x = _M
            for k, (lines, c) in enumerate(zip(hl, cols)):
                for n, line in enumerate(lines):
                    tx = x + c - 3 - _width(line, size) if numeric[k] else x + 3
                    text(tx, y - 3 - (n + 1) * lead + 2, line, "F2", size, "#FFFFFF")
                x += c
            return y - hh
        y = head(room(y, 40))
        for i, (r, b, tn) in enumerate(zip(rows, bold, tones)):
            cells = [_wrap(v, c - 6, size) for v, c in zip(r, cols)]
            hgt = max(len(x) for x in cells) * lead + 5
            if y - hgt < foot_y + 22:
                y = head(new_page())
            if i % 2:
                rect(_M, y - hgt, avail, hgt, "#F8FAFC")
            x = _M
            for k, (lines, c) in enumerate(zip(cells, cols)):
                for n, line in enumerate(lines):
                    tx = x + c - 3 - _width(line, size) if numeric[k] else x + 3
                    text(tx, y - 1 - (n + 1) * lead, line, "F2" if b[k] else "F1", size, _INK.get(tn[k], ink))
                x += c
            hline(y - hgt)
            y -= hgt
        if not rows:
            text(_M + 3, y - 12, "Kayıt yok", "F1", size, muted)
            y -= 18
        return y

    def section(y, title, sub="") -> float:
        y = room(y, 60)
        text(_M, y - 16, title, "F2", 11)
        if sub:
            text(_M, y - 27, sub, "F1", 7.5, muted)
        return y - (32 if sub else 22)

    # ---- the first page: what, scope, figures
    y = new_page()
    text(_M, y - 8, "OPERIX · RAPOR", "F2", 7, accent)
    text(_M, y - 28, rep.get("title", ""), "F2", 18)
    y -= 34
    if rep.get("about"):
        text(_M, y - 10, rep["about"], "F1", 9, muted)
        y -= 16
    rect(_M, y - 4, avail, 1.6, accent)
    y -= 8
    for line in _wrap(" · ".join(_meta_lines(rep)), avail, 7.5):
        text(_M, y - 10, line, "F1", 7.5, muted)
        y -= 10
    y -= 6
    if rep.get("kpis"):
        tiles = reports.kpi_tiles(rep)
        gap = 6.0
        bw = (avail - gap * (len(tiles) - 1)) / len(tiles)
        for i, x in enumerate(tiles):
            bx = _M + i * (bw + gap)
            rect(bx, y - 52, bw, 52, "#F3F6FA")
            rect(bx, y - 2, bw, 2, _INK.get(x["tone"], accent))
            text(bx + 8, y - 13, x["label"], "F2", 6.5, muted)
            val = x["value"]
            fs = 14.0 if _width(val, 14) < bw - 16 else max(8.0, 14 * (bw - 16) / _width(val, 14))
            text(bx + 8, y - 31, val, "F2", fs, _INK.get(x["tone"], ink))
            sub = _wrap(x["sub"], bw - 16, 6.5)[:2]
            for n, line in enumerate(sub):
                text(bx + 8, y - 41 - n * 7.5, line, "F1", 6.5,
                     _INK[x["sub_tone"]] if x["sub_tone"] in ("danger", "success") else muted)
        y -= 62
    # ---- the flow's answer and stages, the table, the flow's weeks, the note
    f = rep.get("flow")
    if f and f.get("verdict"):
        bad = bool(f.get("bottleneck"))
        rect(_M, y - 20, avail, 20, "#FDECEA" if bad else "#E8F4E8")
        text(_M + 8, y - 13, f["verdict"], "F2", 8, "#8E1F14" if bad else "#0B5A0B")
        y -= 26
    if f:
        y = section(y, "Aşamalar", "Şu an bekleyen işler ve bekleme süreleri (iş günü)")
        for lane, label in (("main", "Ana akış"), ("side", "Engeller ve kararlar")):
            items = [x for x in f["stages"] if x["lane"] == lane]
            y = room(y, 60)
            text(_M, y - 8, label, "F2", 6.5, muted)
            y -= 12
            gap = 14.0 if lane == "main" else 6.0
            bw = (avail - gap * (len(items) - 1)) / len(items)
            for i, x in enumerate(items):
                bx = _M + i * (bw + gap)
                bad = x["bottleneck"]
                rect(bx, y - 44, bw, 44, "#FDECEA" if bad else "#F3F6FA")
                text(bx + 7, y - 11, x["key"] + ("  DARBOĞAZ" if bad else ""), "F2", 7,
                     _INK["danger"] if bad else muted)
                text(bx + 7, y - 27, str(x["now"]), "F2", 13, _INK["danger"] if bad else ink)
                text(bx + 9 + _width(str(x["now"]), 13), y - 27, "iş bekliyor" if x["now"] else "bekleyen yok",
                     "F1", 7, muted)
                dd = lambda v: "—" if v is None else f"{fmt.num(v)} iş günü"
                sub = (f"ort. {dd(x['now_avg'])} · en uzun {dd(x['now_max'])}" if x["now"] else
                       f"biten: {x['done']} · ort. {dd(x['avg'])}" if x["done"] else "kayıt yok")
                text(bx + 7, y - 38, _wrap(sub, bw - 12, 6.5)[0], "F1", 6.5, muted)
                if lane == "main" and i < len(items) - 1:
                    text(bx + bw + 3, y - 24, "->", "F1", 8, "#9AA5B1")
            y -= 52
    details = _detail_tables(rep)
    for i, (heads, rows) in enumerate(details, start=1):
        if i > 1:
            y = new_page()
        title = "Aşama ayrıntısı" if f else "Ayrıntı"
        if len(details) > 1:
            title += f" {i} / {len(details)}"
        y = section(y, title, f"{len(rows)} satır")
        y = table(y, [h["t"] for h in heads], [h["n"] for h in heads],
                  [[c["t"] for c in r["cells"]] for r in rows],
                  [[bool(c.get("bold")) for c in r["cells"]] for r in rows],
                  [[c.get("tone") for c in r["cells"]] for r in rows])
    if f:
        w = f["weeks"]
        cfd = dict((k, v) for k, v in rep["cfd"]["bands"])
        rows, tones = [], []
        for i, d in enumerate(map(_day, w["labels"])):
            wip = sum(cfd.get(k, [0] * 12)[i] for k in ("Başlanmamış", "Devam / bekleme", "Onay bekliyor"))
            diff = w["arrived"][i] - w["finished"][i]
            rows.append([f"{d - _td(days=6):%d.%m} – {d:%d.%m.%Y}", str(w["arrived"][i]), str(w["finished"][i]),
                         f"{diff:+d}" if diff else "0", str(wip)])
            tones.append([None, None, None, "danger" if diff > 0 else "success" if diff < 0 else None, None])
        y = section(y, "Haftalık akış", "Açılan ve biten işler, hafta sonunda süreçteki iş (son 12 hafta)")
        y = table(y, ["Hafta", "Gelen", "Biten", "Fark", "Süreçte"], [False, True, True, True, True], rows,
                  [[False] * 5 for _ in rows], tones)
    note = rep.get("note", "")
    if note:
        lines = _wrap(note, avail - 16, 7.5)
        hgt = len(lines) * 10 + 22
        y = room(y - 10, hgt)
        rect(_M, y - hgt, avail, hgt, "#F3F6FA")
        text(_M + 8, y - 11, "NOT", "F2", 6.5, accent)
        for n, line in enumerate(lines):
            text(_M + 8, y - 23 - n * 10, line, "F1", 7.5, "#3D4752")
    total = len(pages)
    for k, pg in enumerate(pages, start=1):
        ops = pg
        hline(foot_y + 10)
        text(_M, foot_y, f"Oluşturulma: {m.get('generated_at', '')} · Formül sürümü {m.get('formula_version', '')}"
                         " · Süreler: iş günü", "F1", 7, muted)
        label = f"Sayfa {k} / {total}"
        text(width - _M - _width(label, 7), foot_y, label, "F1", 7, muted)
    # ---- the file
    objs: list[bytes] = []

    def add(b: bytes) -> int:
        objs.append(b)
        return len(objs)

    enc = add(b"<< /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences [128 /Gbreve /gbreve /Idotaccent "
              b"/dotlessi /Scedilla /scedilla] >>")
    f1 = add(f"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding {enc} 0 R >>".encode())
    f2 = add(f"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding {enc} 0 R >>".encode())
    pages_id = len(objs) + 1 + 2 * total                  # the page tree comes after the pages and their contents
    kids = []
    for pg in pages:
        stream = b"\n".join(pg)
        c = add(f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream")
        kids.append(add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {width:.0f} {height:.0f}] "
                        f"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R >> >> /Contents {c} 0 R >>".encode()))
    assert add(f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {total} >>".encode()) == pages_id
    title = _pdf_text(f"OPERIX - {rep.get('title', '')}")
    info = add(b"<< /Title (" + title + b") /Producer (OPERIX) >>")
    root = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for n, b in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{n} 0 obj\n".encode() + b + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root {root} 0 R /Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


# ---------------------------------------------------------------- saved versions
# ---------------------------------------------------------------- printable document (preview / print)
# A4 portrait. Written for Qt's rich text (the desktop preview: tables with attributes, background colours, no
# flexbox, no border-radius) and for browsers (the web preview, which also gets rounded corners and page margin boxes
# with the page numbers). The desktop paints the running header and the page numbers itself (ui/pages/reports.py).
_INK = {"success": "#107C10", "warning": "#8A5A00", "danger": "#C42B1C", "primary": "#005FB8", "muted": "#5F6B7A"}
_ACCENT, _SOFT, _LINE, _ZEBRA = "#005FB8", "#F3F6FA", "#DDE3EA", "#F8FAFC"
_DOC_CSS = f"""
body {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 9pt; color: #1A1A1A; margin: 0; }}
p {{ margin: 0; }}
.eyebrow {{ color: {_ACCENT}; font-size: 7.5pt; font-weight: bold; }}
p.h1 {{ font-size: 19pt; font-weight: bold; margin: 2px 0 2px 0; }}
.about {{ color: #5F6B7A; font-size: 9.5pt; margin: 0 0 10px 0; }}
td.line, table.data td.line {{ font-size: 1.5pt; }}
table.data td.bars {{ font-size: 1.5pt; padding-top: 5px; }} table.data td.bl {{ font-size: 2.5pt; }}
table.facts td {{ background: {_SOFT}; padding: 5px 9px; }}
.fl {{ color: #5F6B7A; font-size: 6.5pt; font-weight: bold; }}
.fv {{ font-size: 8.5pt; font-weight: bold; }}
table.kpi td.card {{ background: {_SOFT}; padding: 8px 11px 9px 11px; }}
.kl {{ color: #5F6B7A; font-size: 7pt; font-weight: bold; }}
.kv {{ font-size: 15pt; font-weight: bold; margin: 1px 0; }}
.ks {{ color: #5F6B7A; font-size: 7.5pt; }}
p.h2 {{ font-size: 11pt; font-weight: bold; margin: 14px 0 1px 0; }}
.h2s {{ color: #5F6B7A; font-size: 8pt; margin: 0 0 5px 0; }}
table.data {{ border-collapse: collapse; border-color: {_LINE}; }}
table.data th {{ background: #17385C; color: #FFFFFF; text-align: left; font-size: 7.5pt; font-weight: bold; }}
table.data td {{ vertical-align: top; font-size: 8pt; }}
table.data.wide th {{ font-size: 7.5pt; }} table.data.wide td {{ font-size: 8pt; }}
tr.z td {{ background: {_ZEBRA}; }}
td.nw {{ white-space: nowrap; }} td.n, th.n {{ text-align: right; }}
table.stages td.st {{ background: {_SOFT}; padding: 7px 10px; }}
table.stages td.bad {{ background: #FDECEA; padding: 7px 10px; }}
.sn {{ font-size: 7.5pt; font-weight: bold; color: #5F6B7A; }} .bad .sn {{ color: #C42B1C; }}
.sv {{ font-size: 15pt; font-weight: bold; }} .bad .sv {{ color: #C42B1C; }}
.ss {{ font-size: 7pt; color: #5F6B7A; }}
.tag {{ color: #C42B1C; font-size: 6.5pt; font-weight: bold; }}
.lane {{ color: #5F6B7A; font-size: 7pt; font-weight: bold; margin: 6px 0 3px 0; }}
.arrow {{ color: #9AA5B1; font-size: 12pt; }}
table.note td {{ background: {_SOFT}; padding: 7px 10px; color: #3D4752; font-size: 8pt; }}
.nl {{ color: {_ACCENT}; font-size: 6.5pt; font-weight: bold; }}
.bar {{ position: sticky; top: 0; z-index: 2; background: #F3F3F3; border-bottom: 1px solid #D6D6D6; padding: 8px 16px; }}
.bar button {{ font: inherit; padding: 6px 14px; border: 1px solid #005FB8; background: #005FB8; color: #FFF;
  border-radius: 4px; cursor: pointer; }}
@media screen {{
  html.web {{ background: #E9ECEF; }}
  html.web .page {{ background: #FFF; width: 186mm; margin: 18px auto; padding: 14mm 12mm; box-shadow: 0 2px 12px rgba(0,0,0,.12); }}
  html.web .eyebrow, html.web .fl, html.web .kl, html.web .lane, html.web .nl, html.web .tag {{ letter-spacing: .6px; }}
  html.web table.kpi td.card, html.web table.facts td, html.web table.note td, html.web table.stages td {{ border-radius: 6px; }}
}}
@media print {{
  .bar {{ display: none; }} .page {{ padding: 0; }}
  tr {{ break-inside: avoid; }} thead {{ display: table-header-group; }}
  * {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
}}
"""


def _page_css(rep: dict, t) -> str:
    """The browser's page: A4, the report's name at the top, 'Sayfa i / n' at the bottom."""
    q = lambda s: '"' + str(s).replace("\\", "").replace('"', "'") + '"'
    m = rep.get("meta", {})
    return (f"@page {{ size: A4 portrait; margin: 16mm 12mm 16mm 12mm;"
            f" @top-left {{ content: {q('OPERIX · ' + t(rep['title']))}; font: 7.5pt 'Segoe UI', Arial; color: #5F6B7A; }}"
            f" @bottom-left {{ content: {q(t('Oluşturulma') + ': ' + str(m.get('generated_at', '')))};"
            f" font: 7.5pt 'Segoe UI', Arial; color: #5F6B7A; }}"
            f" @bottom-right {{ content: {q(t('Sayfa') + ' ')} counter(page) \" / \" counter(pages);"
            f" font: 7.5pt 'Segoe UI', Arial; color: #5F6B7A; }} }}")


def _line(color: str) -> str:
    """A thin coloured rule across the page."""
    return (f"<table width='100%' cellspacing='0' cellpadding='0' style='margin: 2px 0 8px 0'><tr><td class='line' bgcolor='{color}'>&nbsp;</td>"
            "</tr></table>")


def _up(s: str, t) -> str:
    """Capitals for the small labels: Turkish 'i' becomes 'İ' (str.upper() would make it 'I')."""
    return (s.replace("i", "İ") if t("Birim") == "Birim" else s).upper()    # 'Birim' is 'Unit' in English


def _facts(rep: dict, t) -> list[tuple[str, str]]:
    m = rep.get("meta", {})
    period = (t(m.get("period_label", "")) + (f" ({m['range']})" if m.get("range") else "")) \
        if m.get("period", "all") != "all" else t("Tüm zamanlar")
    out = [(t("Dönem"), period), (t("Birim"), m.get("department") or t("Tüm birimler")),
           (t("Kapsamdaki iş"), str(m.get("tasks", ""))), (t("Süreler"), t("iş günü")),
           (t("Formül sürümü"), str(m.get("formula_version", "")))]
    saved = rep.get("saved")
    if saved:
        out.insert(0, (t("Kayıtlı sürüm"), f"#{saved['id']} · {saved.get('username', '')}"))
    return out


_VOWELS = set("aeıioöuüAEIİOÖUÜ")
SHY = chr(0xAD)                                           # soft hyphen: shown only where the word breaks


def _hyph(text: str) -> str:
    """Soft hyphens in the long words of a column header, between syllables (Turkish: a syllable starts with the
    consonant before a vowel), so a narrow column breaks 'Tamam-lanan', never 'Tamaml-anan'."""
    def word(w: str) -> str:
        if len(w) < 8:
            return w
        vs = [i for i, ch in enumerate(w) if ch in _VOWELS]
        cuts = [j - 1 if j - i > 1 else j for i, j in zip(vs, vs[1:])]
        cuts = [c for c in cuts if 3 <= c <= len(w) - 3]
        out, last = [], 0
        for c in cuts:
            out.append(w[last:c])
            last = c
        out.append(w[last:])
        return SHY.join(out)
    return " ".join(word(w) for w in text.split(" "))


def _detail_tables(rep: dict) -> list[tuple[list[dict], list[dict]]]:
    """Split wide detail across portrait tables and repeat the identifying columns."""
    heads, rows = rep["heads"], rep["rows"]
    if not reports.wide_for_print(rep):
        return [(heads, rows)]
    identity = 2 if heads[0]["t"] == "No" else 1
    rest = len(heads) - identity
    per_table = (rest + 1) // 2
    groups = [list(range(identity)) + list(range(start, min(start + per_table, len(heads))))
              for start in range(identity, len(heads), per_table)]
    return [([heads[j] for j in cols], [{"cells": [row["cells"][j] for j in cols]} for row in rows])
            for cols in groups]


def _table(heads: list[dict], rows: list[dict], t, e, wide_cols: dict | None = None) -> str:
    """A data table: the header repeated on every page, zebra rows, numbers on the right, the tones in colour."""
    wide_cols = wide_cols or {}
    many = len(heads) > 9

    def th(h: dict) -> str:
        attrs = (' class="n"' if h["n"] else "") + (f' width="{wide_cols[h["t"]]}"' if h["t"] in wide_cols else "")
        return f"<th{attrs}>{_hyph(e(t(h['t'])))}</th>"
    body = []
    for k, r in enumerate(rows):
        tds = []
        for h, c in zip(heads, r["cells"]):
            style = f" style='color:{_INK[c['tone']]}'" if c.get("tone") in _INK else ""
            txt = e(t(c["t"]))
            cls = " ".join(x for x in ("n" if h["n"] else "", "nw" if len(c["t"]) <= 12 else "") if x)
            klass = f" class='{cls}'" if cls else ""
            tds.append(f"<td{klass}{style}>"
                       f"{'<b>' + txt + '</b>' if c.get('bold') else txt}</td>")
        body.append(("<tr class='z'>" if k % 2 else "<tr>") + "".join(tds) + "</tr>")
    if not body:
        body.append(f"<tr><td colspan='{len(heads)}'>{e(t('Kayıt yok'))}</td></tr>")
    return (f"<table class='data{' wide' if many else ''}' width='100%' border='1' cellspacing='0' "
            f"cellpadding='{3 if many else 4}'><thead><tr>{''.join(th(h) for h in heads)}</tr></thead>"
            f"<tbody>{''.join(body)}</tbody></table>")


def _verdict(rep: dict, t, e) -> str:
    """The flow report's one-line answer (the bottleneck), in a box under the figures."""
    f = rep.get("flow") or {}
    if not f.get("verdict"):
        return ""
    bg, ink = ("#FDECEA", "#8E1F14") if f.get("bottleneck") else ("#E8F4E8", "#0B5A0B")
    return (f"<table class='note' width='100%' cellspacing='0' cellpadding='0' style='margin-top:6px'><tr>"
            f"<td style='background:{bg}; color:{ink}'><b>{e(t(f['verdict']))}</b></td></tr></table>")


def _flow_html(rep: dict, t, e) -> tuple[str, str]:
    """The flow report's own parts: the stages as cards (the main line with arrows, the stops below) and the weekly
    arrivals / finishes with the work in progress."""
    f = rep["flow"]
    days = lambda v: "—" if v is None else e(t("{} iş günü").replace("{}", fmt.num(v)))

    def card(x: dict) -> str:
        bad = x["bottleneck"]
        sub = (f"{e(t('ort.'))} {days(x['now_avg'])} · {e(t('en uzun'))} {days(x['now_max'])}" if x["now"] else
               f"{e(t('biten'))}: {x['done']} · {e(t('ort.'))} {days(x['avg'])}" if x["done"] else e(t("kayıt yok")))
        tag = f"<span class='tag'>  {e(t('DARBOĞAZ'))}</span>" if bad else ""
        return (f"<td class='{'bad' if bad else 'st'}' width='{{w}}'><p class='sn'>{e(t(x['key']))}{tag}</p>"
                f"<p class='sv'>{x['now']} <span class='ss'>{e(t('iş bekliyor') if x['now'] else t('bekleyen yok'))}"
                f"</span></p><p class='ss'>{sub}</p></td>")
    main = [x for x in f["stages"] if x["lane"] == "main"]
    side = [x for x in f["stages"] if x["lane"] == "side"]
    arrow = "<td width='14' align='center' valign='middle' class='arrow'>→</td>"
    main_row = arrow.join(card(x).replace("{w}", "31%") for x in main)
    side_row = "<td width='8'></td>".join(card(x).replace("{w}", "24%") for x in side)
    w = f["weeks"]
    cfd = dict((k, v) for k, v in rep["cfd"]["bands"])
    top = max([1, *w["arrived"], *w["finished"]])
    bar = lambda v, col: (f"<table cellspacing='0' cellpadding='0'><tr><td class='bl' bgcolor='{col}' "
                          f"style='background:{col}' width='{max(1, round(70 * v / top))}'>&nbsp;</td></tr></table>"
                          ) if v else ""
    rows = []
    for i, d in enumerate(map(_day, w["labels"])):
        wip = sum(cfd.get(k, [0] * 12)[i] for k in ("Başlanmamış", "Devam / bekleme", "Onay bekliyor"))
        diff = w["arrived"][i] - w["finished"][i]
        rows.append({"cells": [
            {"t": f"{d - _td(days=6):%d.%m} – {d:%d.%m.%Y}"}, {"t": str(w["arrived"][i])}, {"t": str(w["finished"][i])},
            {"t": f"{diff:+d}" if diff else "0", "tone": "danger" if diff > 0 else "success" if diff < 0 else None},
            {"t": str(wip)}, {"bar": bar(w["arrived"][i], _ACCENT) + bar(w["finished"][i], _INK["success"])}]})
    heads = [{"t": "Hafta", "n": False}, {"t": "Gelen", "n": True}, {"t": "Biten", "n": True}, {"t": "Fark", "n": True},
             {"t": "Süreçte", "n": True}, {"t": "Gelen / biten", "n": False}]
    trs = []
    for k, r in enumerate(rows):
        tds = []
        for h, c in zip(heads, r["cells"]):
            if "bar" in c:
                tds.append(f"<td class='bars' width='90'>{c['bar']}</td>")
                continue
            style = f" style='color:{_INK[c['tone']]}'" if c.get("tone") in _INK else ""
            tds.append(f"<td class='{'n ' if h['n'] else ''}nw'{style}>{e(c['t'])}</td>")
        trs.append(("<tr class='z'>" if k % 2 else "<tr>") + "".join(tds) + "</tr>")
    head = "".join(("<th class='n'>" if h["n"] else "<th>") + f"{e(t(h['t']))}</th>" for h in heads)
    stages = (f"<p class='h2'>{e(t('Aşamalar'))}</p><p class='h2s'>{e(t('Şu an bekleyen işler ve bekleme süreleri (iş günü)'))}</p>"
              f"<p class='lane'>{e(t('Ana akış'))}</p>"
              f"<table class='stages' width='100%' cellspacing='0' cellpadding='0'><tr>{main_row}</tr></table>"
              f"<p class='lane'>{e(t('Engeller ve kararlar'))}</p>"
              f"<table class='stages' width='100%' cellspacing='0' cellpadding='0'><tr>{side_row}</tr></table>")
    weeks = (f"<p class='h2'>{e(t('Haftalık akış'))}</p><p class='h2s'>{e(t('Açılan ve biten işler, hafta sonunda süreçteki iş (son 12 hafta)'))}</p>"
             f"<table class='data' width='100%' border='1' cellspacing='0' cellpadding='4'><thead><tr>{head}</tr></thead>"
             f"<tbody>{''.join(trs)}</tbody></table>")
    return stages, weeks


def html_doc(rep: dict, t=lambda x: x, web: bool = False) -> str:
    """The report as one printable HTML document (A4) — the preview on the desktop (paged, with a running
    header and page numbers painted around it) and on the web (the browser's print, also to PDF): what it answers,
    its scope, the four figures, the report's own parts (the flow's stages and weeks), the table, the note.
    t translates the fixed texts (the UI language); the data stays as it is."""
    from html import escape as e
    facts = _facts(rep, t)
    fw = f"{100 // len(facts)}%"
    facts_html = ("<table class='facts' width='100%' cellspacing='3' cellpadding='0'><tr>"
                  + "".join(f"<td width='{fw}'><p class='fl'>{e(_up(k, t))}</p><p class='fv'>{e(v)}</p></td>"
                            for k, v in facts) + "</tr></table>")
    tiles = ""
    if rep.get("kpis"):
        cells = []
        for x in reports.kpi_tiles(rep):
            ink = _INK.get(x["tone"], "#1A1A1A")
            sub_ink = _INK.get(x["sub_tone"], "#5F6B7A") if x["sub_tone"] in ("danger", "success") else "#5F6B7A"
            cells.append(f"<td class='card' width='25%'><table width='100%' cellspacing='0' cellpadding='0'>"
                         f"<tr><td class='line' bgcolor='{ink}'>&nbsp;</td></tr></table>"
                         f"<p class='kl'>{e(_up(t(x['label']), t))}</p>"
                         f"<p class='kv' style='color:{ink}'>{e(t(x['value']))}</p>"
                         f"<p class='ks' style='color:{sub_ink}'>{e(t(x['sub']))}</p></td>")
        tiles = ("<table class='kpi' width='100%' cellspacing='3' cellpadding='0'><tr>" + "".join(cells)
                 + "</tr></table>")
    widths = {"İş tanımı": 130, "Ne yapılmalı": 125, "Ayrıntı": 100, "Açıklama": 105}
    before, after = _flow_html(rep, t, e) if rep.get("flow") else ("", "")
    table_title = t("Aşama ayrıntısı") if rep.get("flow") else t("Ayrıntı")
    details = _detail_tables(rep)
    nrows = e(t("{} satır").replace("{}", str(len(rep["rows"]))))
    sections = []
    for i, (heads, rows) in enumerate(details, start=1):
        suffix = f" {i} / {len(details)}" if len(details) > 1 else ""
        sections.append(f"<p class='h2'>{e(table_title)}{suffix}</p><p class='h2s'>{nrows}</p>"
                        + _table(heads, rows, t, e, widths))
    note = rep.get("note", "")
    bar = (f"<div class='bar'><button id='print' type='button'>{e(t('Yazdır / PDF olarak kaydet'))}</button></div>"
           "<script src='/print.js'></script>") if web else ""
    return (f"<!DOCTYPE html><html lang='tr'{' class=web' if web else ''}><head><meta charset='utf-8'>"
            f"<title>{e(t(rep['title']))}</title><style>{_DOC_CSS}{_page_css(rep, t) if web else ''}</style></head>"
            f"<body>{bar}<div class='page'>"
            f"<p class='eyebrow'>OPERIX · {e(t('RAPOR'))}</p>"
            f"<p class='h1'>{e(t(rep['title']))}</p>"
            + (f"<p class='about'>{e(t(rep['about']))}</p>" if rep.get("about") else "")
            + _line(_ACCENT)
            + facts_html + tiles + _verdict(rep, t, e) + before
            + "".join(sections) + after
            + (f"<table class='note' width='100%' cellspacing='0' cellpadding='0' style='margin-top:10px'><tr><td>"
               f"<p class='nl'>{e(t('NOT'))}</p><p>{e(t(note))}</p></td></tr></table>" if note else "")
            + "</div></body></html>")


def _jsonable(o):
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    raise TypeError(type(o))


@authz.needs("reports", ReportFileError)
def save_version(s: Session, who: dict, key: str, period: str = "all", department_id: int | None = None) -> int:
    from ..db import DATA_REV, get_setting
    u = tasks.actor(s, who)
    if not can(u.role, "reports"):
        raise ReportFileError("Rapor yetkiniz yok")
    rep = reports.build(s, who, key, period, department_id)
    title = rep["title"] + (f" · {reports.scope(rep)}" if reports.scope(rep) else "")   # the scope stays visible
    snap = ReportSnapshot(username=u.username, key=key, title=title[:80],
                          formula_version=reports.FORMULA_VERSION, data_version=str(get_setting(s, DATA_REV, "0")),
                          rows=len(rep["rows"]), content=json.dumps(rep, default=_jsonable, ensure_ascii=False))
    s.add(snap)
    s.flush()
    from . import auth
    auth.audit(s, u.username, "REPORT_SAVE", f"{title} · sürüm #{snap.id} · {snap.rows} satır")
    return snap.id


def _may_see(u, snap: ReportSnapshot) -> bool:
    return snap.username == u.username or u.role in ("ADMIN", "DEPT_MANAGER")


def versions(s: Session, who: dict, key: str | None = None) -> list[dict]:
    u = tasks.actor(s, who)
    q = select(ReportSnapshot).order_by(ReportSnapshot.id.desc())
    if key:
        q = q.where(ReportSnapshot.key == key)
    return [{"id": x.id, "ts": x.ts, "username": x.username, "key": x.key, "title": x.title, "rows": x.rows,
             "formula_version": x.formula_version, "data_version": x.data_version}
            for x in s.scalars(q.limit(500)) if _may_see(u, x)]


def version(s: Session, who: dict, snap_id: int) -> dict:
    u = tasks.actor(s, who)
    x = s.get(ReportSnapshot, snap_id)
    if x is None or not _may_see(u, x):
        raise ReportFileError("Rapor sürümü bulunamadı")
    rep = json.loads(x.content)
    rep["saved"] = {"id": x.id, "ts": x.ts.isoformat(), "username": x.username, "data_version": x.data_version}
    return rep
