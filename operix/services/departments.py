# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Departments: the units tasks belong to, each with an optional manager (who approves its completed tasks).
A department with tasks is never deleted (DB guard): it is taken out of use and keeps its history."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import authz
from ..errors import DomainError
from ..models import Department, Task, User
from . import auth, picklists


class DepartmentError(DomainError):
    pass


def _clean_name(name: str) -> str:
    name = " ".join((name or "").split())
    if len(name) < 2:
        raise DepartmentError("Departman adı en az 2 karakter olmalı")
    return name[:80]


def _same_name(s: Session, name: str, except_id: int | None = None) -> Department | None:
    k = picklists.key(name)
    return next((d for d in s.scalars(select(Department))
                 if picklists.key(d.name) == k and d.id != except_id), None)


def _check_manager(s: Session, manager_id: int | None) -> int | None:
    if manager_id is None:
        return None
    u = s.get(User, manager_id)
    if u is None or not u.active:
        raise DepartmentError("Yönetici olarak seçilen kullanıcı bulunamadı veya pasif")
    if u.role not in ("ADMIN", "DEPT_MANAGER"):
        raise DepartmentError("Departman yöneticisi, rolü 'Departman yöneticisi' veya 'Sistem yöneticisi' olan "
                              "biri olmalı")
    return u.id


def list_departments(s: Session, with_inactive: bool = True) -> list[dict]:
    """Departments with their manager, number of people and open / overdue task counts."""
    from datetime import date
    from .tasks import OPEN
    q = select(Department).order_by(Department.name)
    if not with_inactive:
        q = q.where(Department.active.is_(True))
    users = {u.id: u.full_name or u.username for u in s.scalars(select(User))}
    people = dict(s.execute(select(User.department_id, func.count()).where(User.active.is_(True))
                            .group_by(User.department_id)).all())
    open_ = dict(s.execute(select(Task.department_id, func.count()).where(Task.status.in_(OPEN))
                           .group_by(Task.department_id)).all())
    late = dict(s.execute(select(Task.department_id, func.count())
                          .where(Task.status.in_(("PLANNED", "IN_PROGRESS")), Task.plan_end < date.today())
                          .group_by(Task.department_id)).all())
    total = dict(s.execute(select(Task.department_id, func.count()).group_by(Task.department_id)).all())
    from ..models import PlaceDepartment
    places = dict(s.execute(select(PlaceDepartment.department_id, func.count())
                            .group_by(PlaceDepartment.department_id)).all())
    return [{"id": d.id, "name": d.name, "manager_id": d.manager_id, "manager": users.get(d.manager_id, ""),
             "active": d.active, "people": people.get(d.id, 0), "open": open_.get(d.id, 0),
             "overdue": late.get(d.id, 0), "total": total.get(d.id, 0), "places": places.get(d.id, 0)}
            for d in s.scalars(q)]


def names(s: Session, active_only: bool = True) -> list[tuple[int, str]]:
    q = select(Department.id, Department.name).order_by(Department.name)
    if active_only:
        q = q.where(Department.active.is_(True))
    return [(i, n) for i, n in s.execute(q).all()]


@authz.needs("departments", DepartmentError)
def create(s: Session, name: str, manager_id: int | None = None, actor: str = "") -> int:
    name = _clean_name(name)
    other = _same_name(s, name)
    if other:
        raise DepartmentError(f"'{other.name}' adında bir departman zaten var")
    d = Department(name=name, manager_id=_check_manager(s, manager_id))
    s.add(d)
    s.flush()
    auth.audit(s, actor, "DEPARTMENT_SAVE", f"eklendi: {name}")
    return d.id


@authz.needs("departments", DepartmentError)
def update(s: Session, dept_id: int, name: str, manager_id: int | None, actor: str = ""):
    d = s.get(Department, dept_id)
    if d is None:
        raise DepartmentError("Departman bulunamadı")
    name = _clean_name(name)
    other = _same_name(s, name, d.id)
    if other:
        raise DepartmentError(f"'{other.name}' adında bir departman zaten var")
    changes = []
    if d.name != name:
        changes.append(f"ad {d.name} → {name}")
        d.name = name
    mid = _check_manager(s, manager_id)
    if d.manager_id != mid:
        changes.append("yönetici değişti")
        d.manager_id = mid
    if changes:
        auth.audit(s, actor, "DEPARTMENT_SAVE", f"{d.name}: " + ", ".join(changes))


@authz.needs("departments", DepartmentError)
def set_active(s: Session, dept_id: int, active: bool, actor: str = ""):
    """Out of use: no new tasks or people go to it; its tasks and history stay. Open tasks must be moved first."""
    from .tasks import OPEN
    d = s.get(Department, dept_id)
    if d is None:
        raise DepartmentError("Departman bulunamadı")
    if not active:
        n = s.scalar(select(func.count()).select_from(Task).where(Task.department_id == d.id,
                                                                    Task.status.in_(OPEN))) or 0
        if n:
            raise DepartmentError(f"{d.name} departmanında {n} açık iş var; önce başka departmana aktarın veya kapatın")
    d.active = bool(active)
    auth.audit(s, actor, "DEPARTMENT_SAVE", f"{d.name}: {'kullanıma alındı' if active else 'kullanımdan kaldırıldı'}")
