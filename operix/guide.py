# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The illustrated user guide's reader: docs/USER_GUIDE.<lang>.md → chapters (no Qt). tools/guide_build.py makes the
one-file HTML of it (browser, web), the desktop's guide window shows it chapter by chapter.

The Markdown is a small, fixed subset:
    # Title                       the document title (first line)
    <!-- subtitle: text -->       the line under the title          <!-- note: text -->   the cover's note
    <!-- group: Name -->          starts a group of chapters
    ## 3. Chapter                 a numbered chapter                ### Part             a part of a chapter
    paragraphs, - lists, 1. lists, | tables |, --- (a rule)
    > **İpucu:** / **Dikkat:** / **Kural:** / **Not:** / **Örnek:**   a coloured box (Tip / Caution / Rule / Note)
    ![Caption](guide/tr/05_tasks.png)                               a picture with its caption
    **bold**, *italic*, `code`, [[Ctrl+K]] (a key), [text](#3) (a chapter) or [text](https://…)"""
import html
import re

BOXES = {"ipucu": "tip", "tip": "tip", "dikkat": "warn", "caution": "warn", "kural": "rule", "rule": "rule",
         "not": "note", "note": "note", "örnek": "example", "example": "example"}


def source_file(lang: str):
    from .help import app_base
    return app_base() / "docs" / f"USER_GUIDE.{'en' if lang == 'en' else 'tr'}.md"


def load(lang: str) -> dict | None:
    """The guide of a language, or None when its source is not there."""
    try:
        return parse(source_file(lang).read_text(encoding="utf-8"))
    except OSError:
        return None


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
def _table(lines: list[str], style: str) -> str:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
    head, body = rows[0], rows[2:]
    if style == "qt":                     # Qt's rich text: a plain table, the colours come from the window
        return ("<table class='t' width='100%' cellspacing='0' cellpadding='7'><tr>"
                + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"
                + "".join(f"<tr class='{'odd' if i % 2 else 'even'}'>" + "".join(f"<td>{inline(c)}</td>" for c in r)
                          + "</tr>" for i, r in enumerate(body)) + "</table>")
    return ("<div class='tbl'><table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>"
            "<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            + "</tbody></table></div>")


def box_kind(text: str) -> str:
    m = re.match(r"\*\*([^*:]+):\*\*\s*", text)
    return BOXES.get(m.group(1).strip().lower(), "note") if m else "note"


def _box(lines: list[str], style: str) -> str:
    text = " ".join(ln.lstrip(">").strip() for ln in lines).strip()
    kind = box_kind(text)
    if style == "qt":                     # no border-left in Qt: a thin coloured cell beside the text
        return (f"<table class='box' width='100%' cellspacing='0' cellpadding='9'><tr><td class='bar-{kind}' width='4'>"
                f"</td><td class='bg-{kind}'>{inline(text)}</td></tr></table>")
    return f"<div class='box {kind}'><p>{inline(text)}</p></div>"


def parse(source: str) -> dict:
    """The document: title, subtitle, note and the chapters (num, title, group, the Markdown lines, parts)."""
    lines = source.replace("\r\n", "\n").split("\n")
    doc = {"title": "", "subtitle": "", "note": "", "chapters": []}
    group = ""
    cur = None
    for ln in lines:
        if ln.startswith("# ") and not doc["title"]:
            doc["title"] = ln[2:].strip()
            continue
        m = re.match(r"<!--\s*(subtitle|note|group):\s*(.*?)\s*-->$", ln.strip())
        if m:
            if m.group(1) == "group":
                group = m.group(2)
            else:
                doc[m.group(1)] = m.group(2)
            continue
        m = re.match(r"## (\d+)\.\s+(.*)$", ln)
        if m:
            cur = {"num": int(m.group(1)), "title": m.group(2).strip(), "group": group, "md": [], "parts": []}
            doc["chapters"].append(cur)
            continue
        if cur is not None:
            cur["md"].append(ln)
    for ch in doc["chapters"]:
        ch["parts"] = [(f"ch-{ch['num']}-{k}", ln.strip()[4:].strip())
                       for k, ln in enumerate((x for x in ch["md"] if x.strip().startswith("### ")), 1)]
    return doc


def plain(ch: dict) -> str:
    """The chapter's words, for search."""
    text = " ".join([ch["title"]] + ch["md"])
    return re.sub(r"[*`>|#\[\]]+", " ", re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)).lower()


def render_body(ch: dict, picture, style: str = "web") -> str:
    """The chapter's HTML; picture(src, caption) makes a picture's HTML. style: "web" (the HTML file) or "qt"."""
    out = []
    lines = ch["md"]
    i = 0
    part = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith("### "):
            part += 1
            pid = f"ch-{ch['num']}-{part}"
            out.append(f"<a name='{pid}'></a><h3>{inline(s[4:].strip())}</h3>" if style == "qt"
                       else f"<h3 id='{pid}'>{inline(s[4:].strip())}</h3>")
            i += 1
        elif s == "---":
            out.append("<hr>")
            i += 1
        elif re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s):
            m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s)
            out.append(picture(m.group(2), m.group(1)))
            i += 1
        elif s.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip())
                i += 1
            out.append(_box(block, style))
        elif s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(_table(block, style))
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
