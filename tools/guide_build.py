# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Builds the illustrated user guide: docs/USER_GUIDE.<lang>.md → docs/USER_GUIDE.<lang>.html, one self-contained
file (pictures inside, no network) with a sidebar, section search, a cover, grouped contents, print / PDF and a light /
dark switch. The desktop opens it in the browser, the web serves it at /api/guide.

    python tools/guide_screens.py      # the pictures (docs/guide/<lang>/*.png), when the screens change
    python tools/guide_build.py        # the HTML of both languages (a test checks that it matches its source)

The Markdown is a small, fixed subset:
    # Title                       the document title (first line)
    <!-- subtitle: text -->       the line under the title          <!-- note: text -->   the cover's note
    <!-- group: Name -->          starts a group of chapters in the sidebar and the contents
    ## 3. Chapter                 a numbered chapter                ### Part             a part of a chapter
    paragraphs, - lists, 1. lists, | tables |, --- (a rule)
    > **İpucu:** / **Dikkat:** / **Kural:** / **Not:** …          a coloured box (Tip / Caution / Rule / Note)
    ![Caption](guide/tr/05_tasks.png)                           a picture with its caption
    **bold**, *italic*, `code`, [[Ctrl+K]] (a key), [text](#3) (a chapter) or [text](https://…)"""
import base64
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))

TEXT = {
    "tr": {"lang": "Türkçe", "search": "Bölüm ara…", "print": "Yazdır / PDF", "theme": "Açık / koyu tema",
           "contents": "İçindekiler", "chapters": "{n} bölüm", "pictures": "{n} ekran görüntüsü",
           "version": "Sürüm {v}", "intro": "{c} bölüm, {p} ekran görüntüsü. Bir başlığa tıklayarak o bölüme "
                                              "gidebilirsiniz.", "top": "Başa dön", "none": "Bölüm bulunamadı"},
    "en": {"lang": "English", "search": "Search sections…", "print": "Print / PDF", "theme": "Light / dark theme",
           "contents": "Contents", "chapters": "{n} chapters", "pictures": "{n} screenshots",
           "version": "Version {v}", "intro": "{c} chapters, {p} screenshots. Click a heading to go to that chapter.",
           "top": "Back to top", "none": "No section found"},
}
BOXES = {"ipucu": "tip", "tip": "tip", "dikkat": "warn", "caution": "warn", "kural": "rule", "rule": "rule",
         "not": "note", "note": "note", "örnek": "example", "example": "example"}


# ---------------------------------------------------------------- inline text
def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\[\[([^\]]+)\]\]", lambda m: "".join(f"<kbd>{k}</kbd>" if k not in ("+", " ") else k
                                                         for k in re.split(r"(\+| )", m.group(1)) if k), out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", out)

    def link(m):
        label, href = m.group(1), m.group(2)
        if re.fullmatch(r"#\d+", href):
            return f"<a href='#ch-{href[1:]}'>{label}</a>"
        if href.startswith("#"):
            return f"<a href='{href}'>{label}</a>"
        return f"<a href='{href}' target='_blank' rel='noopener'>{label}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)


# ---------------------------------------------------------------- blocks
def _picture(src: str, caption: str, stats: dict) -> str:
    path = (DOCS / src).resolve()
    if not path.is_file():
        raise SystemExit(f"resim yok: {src}")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    stats["pictures"] += 1
    return (f"<figure><img src='data:image/png;base64,{data}' alt='{html.escape(caption, quote=True)}' "
            f"loading='lazy'><figcaption>{inline(caption)}</figcaption></figure>")


def _table(lines: list[str]) -> str:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
    head, body = rows[0], [r for r in rows[2:]]
    return ("<div class='tbl'><table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>"
            "<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            + "</tbody></table></div>")


def _box(lines: list[str]) -> str:
    text = " ".join(ln.lstrip(">").strip() for ln in lines).strip()
    m = re.match(r"\*\*([^*:]+):\*\*\s*", text)
    kind = BOXES.get(m.group(1).strip().lower(), "note") if m else "note"
    return f"<div class='box {kind}'><p>{inline(text)}</p></div>"


def parse(source: str) -> dict:
    """The document: title, subtitle, note and the chapters with their groups and parts."""
    lines = source.replace("\r\n", "\n").split("\n")
    doc = {"title": "", "subtitle": "", "note": "", "chapters": []}
    group = ""
    cur = None
    buf: list[str] = []

    def flush():
        if cur is not None and buf:
            cur["md"].extend(buf)
        buf.clear()

    for ln in lines:
        if ln.startswith("# ") and not doc["title"]:
            doc["title"] = ln[2:].strip()
            continue
        m = re.match(r"<!--\s*(subtitle|note|group):\s*(.*?)\s*-->$", ln.strip())
        if m:
            if m.group(1) == "group":
                flush()
                group = m.group(2)
            else:
                doc[m.group(1)] = m.group(2)
            continue
        m = re.match(r"## (\d+)\.\s+(.*)$", ln)
        if m:
            flush()
            cur = {"num": int(m.group(1)), "title": m.group(2).strip(), "group": group, "md": [], "parts": []}
            doc["chapters"].append(cur)
            continue
        if cur is not None:
            buf.append(ln)
    flush()
    return doc


def render_body(ch: dict, stats: dict) -> str:
    out = []
    lines = ch["md"]
    i = 0
    part = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s.startswith("### "):
            part += 1
            pid = f"ch-{ch['num']}-{part}"
            ch["parts"].append((pid, s[4:].strip()))
            out.append(f"<h3 id='{pid}'>{inline(s[4:].strip())}</h3>")
            i += 1
        elif s == "---":
            out.append("<hr>")
            i += 1
        elif re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s):
            m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s)
            out.append(_picture(m.group(2), m.group(1), stats))
            i += 1
        elif s.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip())
                i += 1
            out.append(_box(block))
        elif s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(_table(block))
        elif re.match(r"(\d+)\.\s", s) or s.startswith("- "):
            ordered = bool(re.match(r"\d+\.\s", s))
            items = []
            while i < len(lines) and lines[i].strip():
                t = lines[i].strip()
                if (ordered and re.match(r"\d+\.\s", t)) or (not ordered and t.startswith("- ")):
                    items.append(re.sub(r"^(\d+\.|-)\s+", "", t))
                elif items and lines[i].startswith("  "):
                    items[-1] += " " + t                          # the item goes on on the next line
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(
                    r"(#{3} |>|\||!\[|---$|\d+\.\s|- )", lines[i].strip()):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "".join(out)


# ---------------------------------------------------------------- the page
def build(lang: str) -> str:
    from operix.config import VERSION
    tx = TEXT[lang]
    doc = parse((DOCS / f"USER_GUIDE.{lang}.md").read_text(encoding="utf-8"))
    stats = {"pictures": 0}
    bodies = {ch["num"]: render_body(ch, stats) for ch in doc["chapters"]}
    groups: list[tuple[str, list[dict]]] = []
    for ch in doc["chapters"]:
        if not groups or groups[-1][0] != ch["group"]:
            groups.append((ch["group"], []))
        groups[-1][1].append(ch)
    n, p = len(doc["chapters"]), stats["pictures"]
    num = lambda ch: f"{ch['num']:02d}"
    side = "".join(
        f"<div class='sg'><div class='sgt'>{html.escape(g)}</div>"
        + "".join(f"<a class='sl' href='#ch-{c['num']}' data-n='{c['num']}'><span>{num(c)}</span>{inline(c['title'])}</a>"
                  for c in chs) + "</div>" for g, chs in groups)
    toc = "".join(
        f"<div class='tg'><div class='tgh'><span>{html.escape(g)}</span><b>{len(chs)}</b></div><ol>"
        + "".join(f"<li><a href='#ch-{c['num']}'><span>{num(c)}</span>{inline(c['title'])}</a>"
                  + ("<div class='tp'>" + " · ".join(f"<a href='#{pid}'>{inline(t)}</a>" for pid, t in c["parts"])
                     + "</div>" if c["parts"] else "") + "</li>" for c in chs) + "</ol></div>"
        for g, chs in groups)
    chapters = "".join(
        f"<section class='ch' id='ch-{c['num']}' data-title='{html.escape(c['title'].lower(), quote=True)}'>"
        f"<div class='chn'>{num(c)} · {html.escape(c['group'])}</div><h2>{inline(c['title'])}</h2>{bodies[c['num']]}"
        f"<a class='totop' href='#top'>↑ {tx['top']}</a></section>" for c in doc["chapters"])
    chips = [tx["version"].format(v=VERSION), tx["chapters"].format(n=n), tx["pictures"].format(n=p), tx["lang"]]
    css = (Path(__file__).with_name("guide_build.css")).read_text(encoding="utf-8")
    js = (Path(__file__).with_name("guide_build.js")).read_text(encoding="utf-8")
    logo = ("<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M20 12a8 8 0 1 1-4.7-7.3' fill='none' "
            "stroke='currentColor' stroke-width='2.4' stroke-linecap='round'/><path d='M8.5 12.5l3 3 8-8.5' "
            "fill='none' stroke='currentColor' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/></svg>")
    return (f"<!doctype html><html lang='{lang}' data-theme='light'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(doc['title'])}</title><style>{css}</style></head><body id='top'>"
            f"<header class='bar'><a class='brand' href='#top'><span class='mark'>{logo}</span><span><b>OPERIX</b>"
            f"<small>{html.escape(doc['title'].split('—')[-1].strip())}</small></span></a><div class='bar-r'>"
            f"<span class='chip'>{html.escape(chips[0])}</span>"
            f"<button type='button' id='print' class='btn'>⎙ {tx['print']}</button>"
            f"<button type='button' id='theme' class='btn icon' title='{tx['theme']}' aria-label='{tx['theme']}'>◐</button>"
            f"</div></header><div class='layout'><aside class='side'><label class='find'><input id='q' type='search' "
            f"placeholder='{tx['search']}' autocomplete='off'><kbd>/</kbd></label><nav id='nav'>{side}</nav>"
            f"<div id='none' class='none' hidden>{tx['none']}</div><div class='foot'>"
            f"{html.escape(' · '.join(chips[1:3] + chips[:1]))}</div></aside><main>"
            f"<div class='hero'><div class='eyebrow'>OPERIX</div><h1>{inline(doc['title'].split('—')[-1].strip())}</h1>"
            f"<p class='sub'>{inline(doc['subtitle'])}</p><div class='chips'>"
            + "".join(f"<span class='chip'>{html.escape(c)}</span>" for c in chips) + "</div>"
            + (f"<div class='box note hero-note'><p>{inline(doc['note'])}</p></div>" if doc["note"] else "")
            + f"</div><section class='toc'><h2>{tx['contents']}</h2><p>{tx['intro'].format(c=n, p=p)}</p>"
            f"<div class='tgs'>{toc}</div></section>{chapters}</main></div><script>{js}</script></body></html>")


def main() -> int:
    for lang in ("tr", "en"):
        out = DOCS / f"USER_GUIDE.{lang}.html"
        out.write_text(build(lang), encoding="utf-8", newline="\n")
        print(f"{out.name}: {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
