# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Builds the illustrated user guide: docs/USER_GUIDE.<lang>.md → docs/USER_GUIDE.<lang>.html, one self-contained
file (pictures inside, no network) with a sidebar, section search, a cover, grouped contents, print / PDF and a light /
dark switch. The web serves it at /api/guide; the desktop shows the guide in its own window and opens this file to print.

    python tools/guide_screens.py      # the pictures (docs/guide/<lang>/*.png), when the screens change
    python tools/guide_build.py        # the HTML of both languages (a test checks that it matches its source)

The Markdown subset and its reader are in operix/guide.py (the desktop's guide window reads the same source)."""
import base64
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))
from operix.guide import inline, parse, render_body  # noqa: E402  (the same reader as the in-app window)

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
def _picture(src: str, caption: str, stats: dict) -> str:
    path = (DOCS / src).resolve()
    if not path.is_file():
        raise SystemExit(f"missing picture: {src}")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    stats["pictures"] += 1
    return (f"<figure><img src='data:image/png;base64,{data}' alt='{html.escape(caption, quote=True)}' "
            f"loading='lazy'><figcaption>{inline(caption)}</figcaption></figure>")


# ---------------------------------------------------------------- the page
def build(lang: str) -> str:
    from operix.config import VERSION
    tx = TEXT[lang]
    doc = parse((DOCS / f"USER_GUIDE.{lang}.md").read_text(encoding="utf-8"))
    stats = {"pictures": 0}
    bodies = {ch["num"]: render_body(ch, lambda src, cap: _picture(src, cap, stats)) for ch in doc["chapters"]}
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
