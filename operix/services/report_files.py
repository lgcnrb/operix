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

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import authz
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
# Ğ ğ İ ı Ş ş; the codes 128…133 are mapped to them), A4 landscape, the header row repeated on every page.
_TR_CODES = {"Ğ": 128, "ğ": 129, "İ": 130, "ı": 131, "Ş": 132, "ş": 133}
_PLAIN = {"→": "->", "−": "-", "–": "-", "✓": "v", "✕": "x", "⛔": "!", "▲": "^", "▼": "v", "…": "...", "\u00a0": " "}
_W, _H, _M = 842.0, 595.0, 30.0                         # A4 landscape, points; margin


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


def pdf_bytes(rep: dict) -> bytes:
    """The report as a PDF: title, its facts, the table (header on every page), 'Sayfa i / n' at the bottom."""
    size, lead = 7.5, 9.5
    heads = [h["t"] for h in rep["heads"]]
    numeric = [h["n"] for h in rep["heads"]]
    rows = [[c["t"] for c in r["cells"]] for r in rep["rows"]]
    bold = [[bool(c.get("bold")) for c in r["cells"]] for r in rep["rows"]]
    avail = _W - 2 * _M
    want = [max(_width(h, size) + 8, min(220.0, max([_width(r[k], size) + 8 for r in rows] or [30.0])))
            for k, h in enumerate(heads)]
    scale = min(1.0, avail / sum(want)) if want else 1.0
    cols = [w * scale for w in want]
    if sum(cols) < avail and cols:                         # spread the free room
        extra = (avail - sum(cols)) / len(cols)
        cols = [c + extra for c in cols]
    pages: list[list[bytes]] = []
    ops: list[bytes] = []

    def text(x, y, s, font="F1", fs=size, gray=0.0):
        ops.append(f"{gray:.2f} g BT /{font} {fs} Tf {x:.1f} {y:.1f} Td (".encode() + _pdf_text(s) + b") Tj ET")

    def table_head(y):
        hl = [_wrap(h, c - 6, size) for h, c in zip(heads, cols)]
        hh = max(len(x) for x in hl) * lead + 6
        ops.append(f"0.90 0.93 0.96 rg {_M:.1f} {y - hh:.1f} {avail:.1f} {hh:.1f} re f".encode())
        x = _M
        for lines, c in zip(hl, cols):
            for n, line in enumerate(lines):
                text(x + 3, y - 3 - (n + 1) * lead + 2, line, "F2")
            x += c
        return y - hh

    def new_page(first: bool):
        nonlocal ops
        ops = []
        pages.append(ops)
        y = _H - _M
        if first:
            text(_M, y - 14, f"OPERIX · {rep.get('title', '')}", "F2", 14)
            y -= 24
            text(_M, y - 9, " · ".join(_meta_lines(rep)), "F1", 8, 0.35)
            y -= 18
        return table_head(y)

    y = new_page(True)
    for r, b in zip(rows, bold):
        cells = [_wrap(v, c - 6, size) for v, c in zip(r, cols)]
        hgt = max(len(x) for x in cells) * lead + 4
        if y - hgt < _M + 20:
            y = new_page(False)
        x = _M
        for k, (lines, c) in enumerate(zip(cells, cols)):
            for n, line in enumerate(lines):
                tx = x + c - 3 - _width(line, size) if numeric[k] else x + 3
                text(tx, y - (n + 1) * lead, line, "F2" if b[k] else "F1")
            x += c
        ops.append(f"0.85 G 0.4 w {_M:.1f} {y - hgt:.1f} m {_M + avail:.1f} {y - hgt:.1f} l S".encode())
        y -= hgt
    note = rep.get("note", "")
    if note:
        lines = _wrap(note, avail, 7.5)
        if y - len(lines) * lead - 10 < _M + 20:
            y = new_page(False)
        for n, line in enumerate(lines):
            text(_M, y - 12 - n * lead, line, "F1", 7.5, 0.35)
    total = len(pages)
    for k, pg in enumerate(pages, start=1):
        label = f"Sayfa {k} / {total}"
        pg.append(f"0.35 g BT /F1 8 Tf {_W - _M - _width(label, 8):.1f} {_M - 14:.1f} Td (".encode()
                  + _pdf_text(label) + b") Tj ET")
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
        kids.append(add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {_W:.0f} {_H:.0f}] "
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
_INK = {"success": "#107C10", "warning": "#8A5A00", "danger": "#C42B1C", "primary": "#005FB8", "muted": "#616161"}
_DOC_CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 8pt; color: #1A1A1A; margin: 0; }
p.h1 { font-size: 16pt; font-weight: bold; margin: 0 0 2px 0; } .about { color: #555; margin: 0 0 6px 0; }
.meta { color: #555; font-size: 8pt; margin-bottom: 10px; }
table.kpi { margin-bottom: 12px; } table.kpi td { border: 1px solid #D6D6D6; padding: 6px 12px; }
.kl { color: #555; font-size: 8pt; } .kv { font-size: 13pt; font-weight: bold; } .ks { color: #777; font-size: 7.5pt; }
table.data { border-collapse: collapse; border-color: #CCCCCC; }
table.data th { background: #E8EEF5; text-align: left; font-size: 7pt; }
table.data td { vertical-align: top; font-size: 7pt; } td.nw { white-space: nowrap; }
td.n, th.n { text-align: right; }
.note { color: #555; font-size: 8pt; margin-top: 10px; }
.bar { position: sticky; top: 0; background: #F3F3F3; border-bottom: 1px solid #D6D6D6; padding: 8px 16px; }
.bar button { font: inherit; padding: 6px 14px; border: 1px solid #005FB8; background: #005FB8; color: #FFF; border-radius: 4px; cursor: pointer; }
.page { padding: 16px; }
@media print { .bar { display: none; } .page { padding: 0; } @page { size: A4 landscape; margin: 12mm; } }
"""


def html_doc(rep: dict, t=lambda x: x, web: bool = False) -> str:
    """The report as one printable HTML document — the preview on the desktop (paged A4 landscape) and on the web
    (the browser's print, also to PDF): title, what it answers, scope, the four figures, the table, the note.
    t translates the fixed texts (the UI language); the data stays as it is."""
    from html import escape as e
    m = rep.get("meta", {})
    facts = [f"{t('Oluşturulma')}: {m.get('generated_at', '')}", f"{t('Formül sürümü')}: {m.get('formula_version', '')}",
             t("Süreler: iş günü"), f"{t('Satır')}: {len(rep.get('rows', []))}"]
    if reports.scope(rep):
        facts.insert(0, f"{t('Kapsam')}: {reports.scope(rep)}")
    saved = rep.get("saved")
    if saved:
        facts.insert(0, f"{t('Kayıtlı sürüm')} #{saved['id']} ({saved.get('username', '')})")
    tiles = "".join(
        f"<td><div class='kl'>{e(t(x['label']))}</div><div class='kv' style='color:{_INK.get(x['tone'], '#1A1A1A')}'>"
        f"{e(t(x['value']))}</div><div class='ks'>{e(t(x['sub']))}</div></td>" for x in reports.kpi_tiles(rep)) \
        if rep.get("kpis") else ""
    heads = rep["heads"]
    wide = {"İş tanımı": 150, "Ne yapılmalı": 150, "Ayrıntı": 120}      # points: the long texts get room
    def th(h: dict) -> str:
        attrs = (' class="n"' if h["n"] else "") + (f' width="{wide[h["t"]]}"' if h["t"] in wide else "")
        return f"<th{attrs}>{e(t(h['t']))}</th>"
    head = "".join(th(h) for h in heads)
    body = []
    for r in rep["rows"]:
        tds = []
        for h, c in zip(heads, r["cells"]):
            style = f" style='color:{_INK[c['tone']]}'" if c.get("tone") in _INK else ""
            txt = e(t(c["t"]))
            cls = " ".join(x for x in ("n" if h["n"] else "", "nw" if len(c["t"]) <= 12 else "") if x)
            attrs = (f' class="{cls}"' if cls else "") + style
            tds.append(f"<td{attrs}>{'<b>' + txt + '</b>' if c.get('bold') else txt}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    if not body:
        body.append(f"<tr><td colspan='{len(heads)}'>{e(t('Kayıt yok'))}</td></tr>")
    bar = (f"<div class='bar'><button id='print' type='button'>{e(t('Yazdır / PDF olarak kaydet'))}</button></div>"
           "<script src='/print.js'></script>") if web else ""
    return (f"<!DOCTYPE html><html lang='tr'><head><meta charset='utf-8'><title>{e(t(rep['title']))}</title>"
            f"<style>{_DOC_CSS}</style></head><body>{bar}<div class='page'>"
            f"<p class='h1'>{e(t(rep['title']))}</p>"
            + (f"<p class='about'>{e(t(rep['about']))}</p>" if rep.get("about") else "")
            + f"<div class='meta'>{e(' · '.join(facts))}</div>"
            + (f"<table class='kpi' cellspacing='6' cellpadding='0'><tr>{tiles}</tr></table>" if tiles else "")
            + f"<table class='data' width='100%' border='1' cellspacing='0' cellpadding='4'><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"
            + f"<p class='note'>{e(t(rep.get('note', '')))}</p></div></body></html>")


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
