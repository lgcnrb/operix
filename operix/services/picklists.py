# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Shared lists: task categories (Bakım, Kurulum / montaj, Eğitim…) and units / lines (Fabrika 1 · Hat 2…). Nobody
types these names freely in a task — they are picked from one list, so "Bakım / bakim / BAKIM" never become three
groups in the reports.

- `canonical()` turns any spelling into the one in the list (letter case, Turkish letters, spaces, dots and dashes do
  not count), so every way in (task form, Excel import, web) stores the same spelling.
- New values are added only with the lists permission and are checked for look-alikes first.
- Similar names already in the data can be merged into one spelling (`similar_groups` / `merge`)."""
import difflib
import re
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import authz
from ..errors import DomainError
from ..models import PickValue

CATEGORY, PLACE = "category", "place"
KIND_LABELS = {CATEGORY: "İş kategorisi", PLACE: "Birim / hat"}
KINDS = tuple(KIND_LABELS)
# offered from the start; more can be added on the Lists page
CATEGORIES = ("Arıza / onarım", "Periyodik bakım", "Kurulum / montaj", "Proje", "İyileştirme", "İş güvenliği",
              "Eğitim", "Satın alma", "İdari iş", "Denetim / kontrol", "Temizlik / düzen")
SIMILAR = 0.86                       # look-alike ratio (e.g. "Bakım" / "Bakkım"); identical keys are always duplicates


class PickListError(DomainError):
    pass


class SimilarExists(PickListError):
    """A look-alike value exists; `similar` lists them (the user may confirm and add anyway)."""

    def __init__(self, msg: str, similar: list[str]):
        super().__init__(msg)
        self.similar = similar


def key(text: str) -> str:
    """Comparison key: lower case, Turkish letters as plain letters, only letters and digits ("İş Güv." → "isguv")."""
    t = (text or "").translate(str.maketrans("ıİşŞğĞüÜöÖçÇâÂîÎûÛ", "iissgguuoocciaiiuu")).lower()
    return re.sub(r"[^0-9a-z]+", "", t)


def tidy(text: str) -> str:
    """Display spelling of a new value: single spaces, no spaces at the ends."""
    return " ".join((text or "").split())


def _builtin(kind: str) -> tuple:
    return CATEGORIES if kind == CATEGORY else ()


def _check_kind(kind: str):
    if kind not in KIND_LABELS:
        raise PickListError("Bilinmeyen liste")


# ---------------------------------------------------------------- reading
def values(s: Session, kind: str, with_inactive: bool = False) -> list[str]:
    """The list's names: built-in choices first (their logical order), then the added ones A→Z."""
    q = select(PickValue.value).where(PickValue.kind == kind)
    if not with_inactive:
        q = q.where(PickValue.active.is_(True))
    names = list(s.scalars(q))
    inactive = set() if with_inactive else set(s.scalars(select(PickValue.value).where(
        PickValue.kind == kind, PickValue.active.is_(False))))
    builtin = [b for b in _builtin(kind) if b not in inactive]
    keys = {key(b) for b in builtin}
    return list(dict.fromkeys([*builtin, *sorted((n for n in names if key(n) not in keys), key=key)]))


def _column(kind: str):
    from ..models import Task
    return {CATEGORY: Task.category, PLACE: Task.place}.get(kind)


def usage(s: Session, kind: str) -> dict[str, int]:
    """{name: task count}."""
    col = _column(kind)
    if col is None:
        return {}
    return {c: n for c, n in s.execute(select(col, func.count()).where(col != "").group_by(col)).all()}


def rows(s: Session, kind: str) -> list[dict]:
    """List page rows: id, name, active, how many tasks use it, built-in or added."""
    use = usage(s, kind)
    items = [(x.id, x.value, x.active) for x in s.scalars(select(PickValue).where(PickValue.kind == kind))]
    have = {key(v) for _, v, _ in items}
    items += [(None, c, True) for c in _builtin(kind) if key(c) not in have]
    return sorted(({"id": i, "name": n, "active": bool(a), "uses": use.get(n, 0), "builtin": i is None}
                   for i, n, a in items), key=lambda r: key(r["name"]))


def tasks_using(s: Session, kind: str, name: str, limit: int = 200) -> list[dict]:
    from ..models import Task
    col = _column(kind)
    if col is None:
        return []
    return [{"id": t.id, "title": t.title, "status": t.status}
            for t in s.scalars(select(Task).where(col == name).order_by(Task.id.desc()).limit(limit))]


def find(s: Session, kind: str, text: str) -> str | None:
    """The list's spelling of `text` (same key), or None."""
    k = key(text)
    if not k:
        return None
    return next((n for n in values(s, kind, with_inactive=True) if key(n) == k), None)


def similar(s: Session, kind: str, text: str) -> list[str]:
    """Look-alike names in the list (not the identical key)."""
    k = key(text)
    out = []
    for n in values(s, kind, with_inactive=True):
        nk = key(n)
        if nk and nk != k and (difflib.SequenceMatcher(None, k, nk).ratio() >= SIMILAR
                               or (len(k) >= 3 and len(nk) >= 3 and (k.startswith(nk) or nk.startswith(k)))):
            out.append(n)
    return out


# ---------------------------------------------------------------- the guard used by every save
def canonical(s: Session, kind: str, text: str) -> str:
    """The stored spelling: the list's spelling if the value is already known (any letter case / punctuation), else the
    tidied text, registered in the list (so the next person picks it). Empty stays empty."""
    t = tidy(text)
    if not t:
        return ""
    hit = find(s, kind, t)
    if hit:
        return hit
    _insert(s, kind, t, "")
    return t


def _insert(s: Session, kind: str, name: str, actor: str):
    s.add(PickValue(kind=kind, value=name, created_by=actor, created_at=datetime.now()))
    s.flush()


# ---------------------------------------------------------------- managing the lists (lists permission)
@authz.needs("lists", PickListError)
def add(s: Session, kind: str, text: str, actor: str = "", confirm_similar: bool = False) -> str:
    """Adds a new name. The same name in another spelling → error (pick that one); a look-alike → SimilarExists
    unless confirmed."""
    _check_kind(kind)
    t = tidy(text)
    if not key(t):
        raise PickListError("Ad boş olamaz")
    hit = find(s, kind, t)
    if hit:
        raise PickListError(f"'{hit}' zaten listede — onu seçin")
    sim = similar(s, kind, t)
    if sim and not confirm_similar:
        raise SimilarExists(f"Benzer kayıt var: {', '.join(sim)}. Aynı şeyse onu seçin.", sim)
    _insert(s, kind, t, actor)
    _audit(s, actor, f"{_label(kind)} eklendi: {t}")
    return t


@authz.needs("lists", PickListError)
def rename(s: Session, kind: str, old: str, new: str, actor: str = "") -> str:
    """Corrects a name; every task using it shows the new spelling."""
    _check_kind(kind)
    new = tidy(new)
    if not key(new):
        raise PickListError("Ad boş olamaz")
    other = find(s, kind, new)
    if other and other != old and key(other) != key(old):
        raise PickListError(f"'{other}' zaten listede — ikisini birleştirmek için Benzer adlar bölümünü kullanın")
    pv = s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == old))
    if pv is None:
        raise PickListError("Hazır seçenekler değiştirilemez")
    _apply(s, kind, old, new)
    pv.value = new
    s.flush()
    _audit(s, actor, f"{_label(kind)} düzeltildi: {old} → {new}")
    return new


@authz.needs("lists", PickListError)
def set_active(s: Session, kind: str, name: str, active: bool, actor: str = ""):
    """Inactive: no longer offered for new tasks; tasks already using it keep it. A built-in choice is stored as a row
    the first time it is taken out of use."""
    _check_kind(kind)
    row = s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == name))
    if row is None:
        if name not in _builtin(kind):
            raise PickListError("Kayıt bulunamadı")
        row = PickValue(kind=kind, value=name, created_by=actor, created_at=datetime.now())
        s.add(row)
    row.active = bool(active)
    _audit(s, actor, f"{_label(kind)} {'aktif' if active else 'pasif'}: {name}")


def similar_groups(s: Session, kind: str) -> list[list[dict]]:
    """Groups of look-alike names (same key or close spelling) with their task counts, the most used first."""
    rs = rows(s, kind)
    seen, groups = set(), []
    for i, r in enumerate(rs):
        if r["name"] in seen:
            continue
        g = [r]
        for o in rs[i + 1:]:
            if o["name"] in seen:
                continue
            a, b = key(r["name"]), key(o["name"])
            if a == b or difflib.SequenceMatcher(None, a, b).ratio() >= SIMILAR or \
                    (len(a) >= 3 and len(b) >= 3 and (a.startswith(b) or b.startswith(a))):
                g.append(o)
        if len(g) > 1:
            seen |= {x["name"] for x in g}
            groups.append(sorted(g, key=lambda x: -x["uses"]))
    return groups


@authz.needs("lists", PickListError)
def merge(s: Session, kind: str, keep: str, others: list[str], actor: str = "") -> int:
    """Tasks using `others` get `keep`; the other names leave the list. Returns the number of tasks changed."""
    _check_kind(kind)
    others = [o for o in others if o != keep]
    if not others:
        raise PickListError("Birleştirilecek başka ad seçin")
    n = 0
    for o in others:
        n += _apply(s, kind, o, keep)
        pv = s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == o))
        if pv:
            s.delete(pv)
    if not s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == keep)) \
            and keep not in _builtin(kind):
        _insert(s, kind, keep, actor)
    s.flush()
    _audit(s, actor, f"{_label(kind)} birleştirildi: {', '.join(others)} → {keep} ({n} iş)")
    return n


def _apply(s: Session, kind: str, old: str, new: str) -> int:
    """Writes `new` into every open task using `old`; returns the count. Closed tasks are locked by a DB guard only for
    their plan fields, the category may follow the list."""
    from ..models import Task
    col = _column(kind)
    n = 0
    if col is not None:
        for t in s.scalars(select(Task).where(col == old)):
            setattr(t, col.key, new)
            n += 1
    s.flush()
    return n


def _label(kind: str) -> str:
    return KIND_LABELS.get(kind, kind)


def _audit(s: Session, actor: str, text: str):
    from . import auth
    auth.audit(s, actor, "PICKLIST", text)
