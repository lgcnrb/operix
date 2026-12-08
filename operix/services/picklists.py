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

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import authz, clock
from ..errors import DomainError
from ..models import PickValue

CATEGORY, PLACE, MACHINE = "category", "place", "machine"
KIND_LABELS = {CATEGORY: "İş kategorisi", PLACE: "Hat / bölge", MACHINE: "Makine / ekipman"}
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
    return {CATEGORY: Task.category, PLACE: Task.place, MACHINE: Task.machine}.get(kind)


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
def canonical(s: Session, kind: str, text: str, department_id: int | None = None) -> str:
    """The stored spelling: the list's spelling if the value is already known (any letter case / punctuation), else the
    tidied text, registered in the list (so the next person picks it) — a new unit / line in the task's department.
    Empty stays empty."""
    t = tidy(text)
    if not t:
        return ""
    hit = find(s, kind, t)
    if hit:
        return hit
    _insert(s, kind, t, "")
    if kind == PLACE and department_id:
        _link(s, t, department_id, True)
    return t


def _insert(s: Session, kind: str, name: str, actor: str):
    s.add(PickValue(kind=kind, value=name, created_by=actor, created_at=clock.now()))
    s.flush()


# ---------------------------------------------------------------- managing the lists (lists permission)
@authz.needs("lists", PickListError)
def add(s: Session, kind: str, text: str, actor: str = "", confirm_similar: bool = False,
        department_id: int | None = None) -> str:
    """Adds a new name. The same name in another spelling → error (pick that one); a look-alike → SimilarExists
    unless confirmed. A unit / line added with a department (or by a department manager) belongs to that department."""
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
    if kind == PLACE:
        dept = department_id or _own_department(s, actor)
        if dept:
            link_place(s, t, dept, True, actor)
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
        row = PickValue(kind=kind, value=name, created_by=actor, created_at=clock.now())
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
    if not s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == keep)) \
            and keep not in _builtin(kind):
        _insert(s, kind, keep, actor)
    kept = s.scalar(select(PickValue.id).where(PickValue.kind == kind, PickValue.value == keep))
    for o in others:
        n += _apply(s, kind, o, keep)
        pv = s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == o))
        if pv:
            _move_links(s, pv.id, kept)          # a unit's departments follow the kept spelling
            if kind in (PLACE, MACHINE):
                from ..models import EngineerArea
                col = EngineerArea.place_id if kind == PLACE else EngineerArea.machine_id
                for area in s.scalars(select(EngineerArea).where(col == pv.id, EngineerArea.active)).all():
                    pid = kept if kind == PLACE else area.place_id
                    mid = kept if kind == MACHINE else area.machine_id
                    existing = s.scalar(select(EngineerArea).where(EngineerArea.user_id == area.user_id,
                                        EngineerArea.place_id == pid, EngineerArea.machine_id == mid))
                    if existing:
                        existing.active = True
                    else:
                        s.add(EngineerArea(user_id=area.user_id, place_id=pid, machine_id=mid))
                    area.active = False
            pv.active = False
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


# ---------------------------------------------------------------- units / lines of a department
def place_links(s: Session) -> dict[str, list[int]]:
    """Unit / line name → the departments working in it ([] = shared by every department)."""
    from ..models import PlaceDepartment
    out = {v: [] for v in s.scalars(select(PickValue.value).where(PickValue.kind == PLACE, PickValue.active))}
    for name, did in s.execute(select(PickValue.value, PlaceDepartment.department_id)
                               .join(PlaceDepartment, PlaceDepartment.place_id == PickValue.id)
                               .where(PickValue.active)
                               .order_by(PlaceDepartment.department_id)):
        out.setdefault(name, []).append(did)
    return out


def places_for(s: Session, department_id: int | None) -> list[str]:
    """Units / lines offered for a task of the department: its own and the shared ones (every one when no department)."""
    names = values(s, PLACE)
    if not department_id:
        return names
    links = place_links(s)
    return [n for n in names if not links.get(n) or department_id in links[n]]


def department_places(s: Session, department_id: int) -> list[dict]:
    """The units / lines linked to one department, with how many of its open tasks use each."""
    from ..models import Task
    from .tasks import OPEN
    use = dict(s.execute(select(Task.place, func.count()).where(Task.department_id == department_id,
                                                                Task.status.in_(OPEN), Task.place != "")
                         .group_by(Task.place)).all())
    from ..models import Department
    links = place_links(s)
    active = set(values(s, PLACE))
    names = dict(s.execute(select(Department.id, Department.name)).all())
    return sorted(({"name": n, "open": use.get(n, 0), "active": n in active,
                    "others": [names.get(x, "?") for x in d if x != department_id]}
                   for n, d in links.items() if department_id in d), key=lambda r: key(r["name"]))


def _own_department(s: Session, username: str) -> int | None:
    """A department manager's department: what they add belongs there. The signed-in user (authz) wins over the
    name passed in."""
    from ..models import User
    who = authz.actor()
    username = who[1] if who and who[1] else username
    u = s.scalar(select(User).where(User.username == username)) if username else None
    return u.department_id if u is not None and u.role == "DEPT_MANAGER" else None


def _link(s: Session, name: str, department_id: int, on: bool) -> bool:
    from ..models import PlaceDepartment
    pv = s.scalar(select(PickValue).where(PickValue.kind == PLACE, PickValue.value == name))
    if pv is None:
        raise PickListError("Hat / bölge bulunamadı")
    row = s.get(PlaceDepartment, (pv.id, department_id))
    if on and row is None:
        s.add(PlaceDepartment(place_id=pv.id, department_id=department_id))
    elif not on and row is not None:
        s.delete(row)
    else:
        return False
    s.flush()
    return True


@authz.needs("lists", PickListError)
def link_place(s: Session, name: str, department_id: int, on: bool, actor: str = "") -> bool:
    """Adds (on) or removes a unit / line from a department. A department manager only for their own department.
    Removing never touches the tasks: those using it keep it."""
    from ..models import Department
    d = s.get(Department, department_id)
    if d is None:
        raise PickListError("Birim bulunamadı")
    own = _own_department(s, actor)
    if own is not None and own != department_id:
        raise PickListError("Yalnız kendi biriminizin hatlarını / bölgelerini değiştirebilirsiniz")
    if _link(s, name, department_id, on):
        _audit(s, actor, f"Hat / bölge {d.name} birimine eklendi: {name}" if on else
               f"Hat / bölge {d.name} biriminden çıkarıldı: {name}")
        return True
    return False


def _move_links(s: Session, old_id: int, new_id: int | None):
    from ..models import PlaceDepartment
    for row in s.scalars(select(PlaceDepartment).where(PlaceDepartment.place_id == old_id)):
        if new_id and s.get(PlaceDepartment, (new_id, row.department_id)) is None:
            s.add(PlaceDepartment(place_id=new_id, department_id=row.department_id))
        s.delete(row)
    s.flush()


def _label(kind: str) -> str:
    return KIND_LABELS.get(kind, kind)


def _audit(s: Session, actor: str, text: str):
    from . import auth
    auth.audit(s, actor, "PICKLIST", text)
