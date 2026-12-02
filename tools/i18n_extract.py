# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Turkish texts of the program and their English entries.

    python tools/i18n_extract.py            lists the Turkish texts that have no English entry yet
    python tools/i18n_extract.py --unused   lists dictionary entries no source text uses any more
    python tools/i18n_extract.py --prune    removes those unused entries from operix/i18n_en*.py

Sources: every string literal and f-string of operix/*.py (an f-string becomes a "{}" template), the web texts
(L = {...} in operix/web/static/*.js). Log messages (English) and data are not UI texts and are skipped."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TR = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
DICTS = [ROOT / "operix" / "i18n_en.py", ROOT / "operix" / "i18n_en_ui.py"]
SKIP_FILES = {"i18n_en.py", "i18n_en_ui.py"}


def _template(node: ast.JoinedStr) -> str:
    out = []
    for v in node.values:
        if isinstance(v, ast.Constant):
            out.append(str(v.value))
        else:
            out.append("{}")
    return "".join(out)


def source_texts() -> set[str]:
    texts: set[str] = set()
    for p in (ROOT / "operix").rglob("*.py"):
        if p.name in SKIP_FILES or "__pycache__" in p.parts:
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        fstring_parts = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.JoinedStr):
                texts.add(_template(n))
                fstring_parts |= {id(v) for v in n.values}
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in fstring_parts:
                texts.add(n.value)
    for js in (ROOT / "operix" / "web" / "static").glob("*.js"):
        src = js.read_text(encoding="utf-8")
        texts |= {m.group(2) for m in re.finditer(r'\b(\w+):\s*"((?:[^"\\]|\\.)*)"', src)}
        texts |= {m.group(1) for m in re.finditer(r'tr\("((?:[^"\\]|\\.)*)"\)', src)}
    out = set()
    for t in texts:                        # a text with several lines / sentences: each line is looked up too
        for line in [t, *t.split("\n")]:
            line = line.strip()
            if line:
                out.add(line)
    return out


def entries(path: Path) -> list[tuple[str, str, str]]:
    """(turkish, english, raw line) of a dictionary file."""
    src = path.read_text(encoding="utf-8")
    body = src[src.index('DATA = r"""') + 11:src.rindex('"""')]
    out = []
    for line in body.split("\n"):
        if " || " in line:
            tr_, en_ = line.split(" || ", 1)
            out.append((tr_.strip(), en_.strip(), line))
    return out


def _matches(entry: str, texts: set[str], joined: str) -> bool:
    if entry in texts:
        return True
    if "|" in entry:                       # contextual entry (i18n.tx("tema", "Açık")): kept while the word is used
        return entry.split("|", 1)[1] in texts
    if "{" in entry:                       # a template: its fixed parts must appear together in one source text
        parts = [x for x in re.split(r"\{\d*\}", entry) if x.strip()]
        return any(all(p in t for p in parts) for t in texts) if parts else True
    return entry in joined                 # a word used inside a longer text (composite translation)


def unused() -> list[tuple[Path, str]]:
    texts = source_texts()
    joined = "\n".join(texts)
    out = []
    for d in DICTS:
        for tr_, _en, line in entries(d):
            if not _matches(tr_, texts, joined):
                out.append((d, line))
    return out


def missing() -> list[str]:
    from operix import i18n
    i18n.install("en")
    out = []
    for t in sorted(source_texts()):
        if not TR.search(t) or "\x1f" in t or t.startswith(("SELECT", "CREATE", "UPDATE", "INSERT")):
            continue
        if TR.search(i18n.t(t)):
            out.append(t)
    return out


def prune():
    drop = {}
    for d, line in unused():
        drop.setdefault(d, set()).add(line)
    for d, lines in drop.items():
        src = d.read_text(encoding="utf-8")
        head, rest = src.split('DATA = r"""', 1)
        body, tail = rest.rsplit('"""', 1)
        kept = [x for x in body.split("\n") if x not in lines]
        d.write_text(head + 'DATA = r"""' + "\n".join(kept) + '"""' + tail, encoding="utf-8")
        print(f"{d.name}: {len(lines)} unused entries removed")


if __name__ == "__main__":
    if "--prune" in sys.argv:
        prune()
    elif "--unused" in sys.argv:
        for d, line in unused():
            print(f"{d.name}\t{line}")
    else:
        for t in missing():
            print(t)
