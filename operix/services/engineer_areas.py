# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Engineer responsibility assignments. Stored by catalog ID so renaming an item preserves its assignments."""
from sqlalchemy import select
from sqlalchemy.orm import aliased

from ..errors import DomainError
from ..models import EngineerArea, PickValue, Task, User
from . import auth, picklists


def available(s, user_id=None):
    """Active line → machine names for each engineer. A line without machines is a valid assignment."""
    machine = aliased(PickValue)
    q = (select(EngineerArea.user_id, PickValue.value, machine.value)
         .join(PickValue, PickValue.id == EngineerArea.place_id)
         .outerjoin(machine, machine.id == EngineerArea.machine_id)
         .join(User, User.id == EngineerArea.user_id)
         .where(EngineerArea.active, User.active, User.role == "STAFF", PickValue.active,
                (EngineerArea.machine_id.is_(None)) | machine.active)
         .order_by(PickValue.value, machine.value))
    if user_id is not None:
        q = q.where(EngineerArea.user_id == user_id)
    out = {}
    for uid, place, name in s.execute(q):
        machines = out.setdefault(uid, {}).setdefault(place, [])
        if name:
            machines.append(name)
    return out


def task_areas(s, user_id=None):
    """Combine the lead's unit catalog, its recorded machines and explicit assignments."""
    leads = select(User.id, User.department_id).where(User.active, User.role == "STAFF")
    if user_id is not None:
        leads = leads.where(User.id == user_id)
    people = dict(s.execute(leads).all())
    links = picklists.place_links(s)
    machines = set(picklists.values(s, picklists.MACHINE))
    recorded = {}
    for dept, line, machine in s.execute(
        select(Task.department_id, Task.place, Task.machine)
        .where(Task.department_id.in_({dept for dept in people.values() if dept is not None}),
               Task.place != "", Task.machine != "").distinct()
    ):
        if machine in machines:
            recorded.setdefault((dept, line), set()).add(machine)
    explicit = available(s, user_id)
    removed = {}
    machine_item = aliased(PickValue)
    for lead, line, machine in s.execute(
        select(EngineerArea.user_id, PickValue.value, machine_item.value)
        .join(PickValue, PickValue.id == EngineerArea.place_id)
        .join(machine_item, machine_item.id == EngineerArea.machine_id)
        .where(EngineerArea.user_id.in_(people), ~EngineerArea.active)
    ):
        removed.setdefault((lead, line), set()).add(machine)
    result = {}
    for lead, dept in people.items():
        inherited = {line: recorded.get((dept, line), set()) - removed.get((lead, line), set())
                     for line, units in links.items() if dept is not None and (not units or dept in units)}
        for line, assigned in explicit.get(lead, {}).items():
            inherited.setdefault(line, set()).update(assigned)
        if inherited:
            result[lead] = {line: sorted(inherited[line], key=str.casefold)
                            for line in sorted(inherited, key=str.casefold)}
    return result


def change(s, who, uid, place, machine="", *, active=True):
    from .tasks import actor
    admin = actor(s, who)
    if admin.role != "ADMIN":
        raise DomainError("Sorumluluk atamasını yalnız admin değiştirebilir")
    engineer = s.get(User, uid)
    if not engineer or engineer.role != "STAFF" or not engineer.active:
        raise DomainError("Aktif bir ekip lideri seçin")
    def item(kind, name):
        obj = s.scalar(select(PickValue).where(PickValue.kind == kind, PickValue.value == name))
        if not obj or (active and not obj.active):
            raise DomainError("Listelerden geçerli bir hat ve makine seçin")
        return obj.id
    pid = item(picklists.PLACE, place)
    mid = item(picklists.MACHINE, machine) if machine else None
    row = s.scalar(select(EngineerArea).where(EngineerArea.user_id == uid, EngineerArea.place_id == pid,
                                              EngineerArea.machine_id == mid))
    if row is None:
        if not active:
            return
        s.add(EngineerArea(user_id=uid, place_id=pid, machine_id=mid))
    elif row.active == active:
        return
    else:
        row.active = active
    auth.audit(s, admin.username, "RESPONSIBILITY", f"{engineer.username} · {place} · {machine or '—'} · "
               + ("atandı" if active else "kaldırıldı"))
    s.flush()


def assignments(s, uid):
    machine = aliased(PickValue)
    rows = s.execute(select(PickValue.value, machine.value)
                     .join_from(EngineerArea, PickValue, PickValue.id == EngineerArea.place_id)
                     .outerjoin(machine, machine.id == EngineerArea.machine_id)
                     .where(EngineerArea.user_id == uid, EngineerArea.active)
                     .order_by(PickValue.value, machine.value))
    return [{"place": p, "machine": m or ""} for p, m in rows]


def check(s, uid, place, machine):
    person = s.get(User, uid) if uid else None
    if not person or not person.active or person.role != "STAFF":
        raise DomainError("Sorumlu ekip lideri seçin")
    lines = task_areas(s, uid).get(uid, {})
    if place and place not in lines:
        raise DomainError("Bu hat ekip liderinin sorumluluk alanında değil")
    if machine and machine not in lines.get(place, []):
        raise DomainError("Makine seçilen ekip liderine bu hatta atanmamış")
    return person.department_id
