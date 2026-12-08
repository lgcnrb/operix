# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The web UI's data: named read / write actions on the same services as the desktop.

    @read("tasks")                    → GET  /api/r/tasks?view=open…   (page permission checked first)
    @write("task_create", "task_create") → POST /api/w/task_create {…}

Each handler is (s, user, p) → JSON-ready data. The permission in the registry is the first gate; the services check
the role again (authz) and every row-level rule (who sees / manages / works on a task) — the web cannot do anything the
desktop would refuse. Write answers carry a short "text" (shown as a notification, translated by the server)."""
import base64
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

from ..config import PERMISSION_LABELS, PERMISSIONS, ROLE_INFO, ROLES, can
from . import auth, delay_reasons, departments, picklists, tasks

REG: dict[str, tuple] = {}          # name → (function, "r" | "w", permission | None)
EXPORT_NAMES = ("access_log", "tasks", "report")


class PageError(Exception):
    pass


def read(name: str, perm: str | None = None):
    def deco(fn):
        REG[name] = (fn, "r", perm)
        return fn
    return deco


def write(name: str, perm: str | None = None):
    def deco(fn):
        REG[name] = (fn, "w", perm)
        return fn
    return deco


def call(s, user: dict, name: str, mode: str, p: dict):
    """Runs a registered action after the page permission check (the services check again)."""
    if name not in REG:
        raise KeyError(name)
    fn, m, perm = REG[name]
    if m != mode:
        raise KeyError(name)
    if perm and not can(user["role"], perm):
        raise PageError(f"Yetkiniz yok: {PERMISSION_LABELS.get(perm, perm)}")
    return fn(s, user, p)


def _i(p: dict, k: str) -> int:
    try:
        return int(p[k])
    except (KeyError, TypeError, ValueError):
        raise PageError("Geçersiz istek") from None


def _oi(p: dict, k: str) -> int | None:
    """An optional id ("" / None / missing = none)."""
    v = p.get(k)
    if v in (None, "", "null"):
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        raise PageError("Geçersiz istek") from None


def _d(p: dict, k: str) -> date | None:
    v = p.get(k)
    if not v:
        return None
    try:
        return date.fromisoformat(str(v)[:10])
    except ValueError:
        raise PageError("Tarih geçersiz") from None


# ================================================================ shell: menu, badges, notifications
def nav(user: dict) -> list[dict]:
    """The user's menu (the administrator's page choice applies); pages shown inside another page are left out."""
    from ..navigation import NAV, SECTION_OF, hosted_for, pages_for
    mine, inside = set(pages_for(user)), hosted_for(user)
    return [{"key": k, "title": t, "icon": ic, "group": SECTION_OF.get(k, "")} for k, t, ic, perm, _m, _c in NAV
            if (perm is None or can(user["role"], perm)) and k in mine and k not in inside]


def start_page(user: dict) -> str:
    from ..navigation import start_page as sp
    return sp(user)


def hosted(user: dict) -> dict[str, str]:
    """Pages this user finds inside another page: page → its web address."""
    from ..navigation import hosted_for
    return {k: v[2] for k, v in hosted_for(user).items()}


@read("shell")
def shell(s, user, p):
    late = tasks.list_tasks(s, user, view="overdue")
    waiting = tasks.to_decide(s, user)
    return {"badges": {"tasks": len(late)}, "overdue": len(late),
            "overdue_mine": sum(1 for r in late if r["owner_id"] == user["id"]), "waiting": len(waiting),
            "unread": tasks.unread_count(s, user),
            "notifications": tasks.notifications(s, user, unread_only=True, limit=20)}


@read("notifications")
def notification_list(s, user, p):
    return tasks.notifications(s, user, unread_only=p.get("unread") == "1", limit=100)


@write("notifications_read")
def notifications_read(s, user, p):
    ids = p.get("ids")
    n = tasks.mark_read(s, user, [int(x) for x in ids] if isinstance(ids, list) else None)
    return {"count": n, "text": f"{n} bildirim okundu"}


# ================================================================ dashboard / calendar / reports
@read("home")
def home(s, user, p):
    """The user's own panel (same data as the desktop's Panelim)."""
    from . import todo
    from sqlalchemy import func, select
    from ..models import Task
    d = tasks.my_panel(s, user)
    works = user["role"] == "STAFF" or bool(s.scalar(select(func.count()).select_from(Task)
                                                    .where(Task.owner_id == user["id"])))
    from .. import i18n                              # the to-do texts in the app's language (not in the page's texts)
    items = [{k: x[k] for k in ("key", "count", "late", "tone", "web")} | {"title": i18n.t(x["title"]),
                                                                          "hint": i18n.t(x["hint"])}
             for x in todo.todo(s, user, d)]
    return {"todo": items, "works": works, "notices": d["notices"], "counts": d["counts"], "week_end": d["week_end"],
            "week_start": d["week_start"], "week": d["week"], "status": d["status"], "requests": d["requests"],
            "mine": [_row(r) | {"new": r["new"]} for r in d["mine"]],
            "approve": [_row(r) for r in d["approve"]],
            "assigned": [_row(r) | {"seen": r["seen"], "seen_at": r["seen_at"]} for r in d["assigned"]]}


@read("dashboard", "reports")
def dashboard(s, user, p):
    """The management dashboard (services/analytics.py): the same numbers as the desktop."""
    from . import analytics
    d = analytics.dashboard(s, user, str(p.get("period") or "month"), owner_id=_oi(p, "owner_id"),
                            machine=str(p.get("machine") or ""), category=str(p.get("category") or ""),
                            group_by=str(p.get("group_by") or "owner"))
    tr = d["trend"]
    return {"summary": d["summary"], "tiles": d["tiles"], "range": d["range"], "group_by": d["group_by"],
            "periods": analytics.PERIODS, "groups_by": analytics.GROUP_BY,
            "trend": {"labels": [x.isoformat() for x in tr["labels"]], "created": tr["created"],
                      "finished": tr["finished"], "late": tr["late"], "open": tr["open"]},
            "workload": d["workload"], "gantt": d["gantt"], "gantt_range": d["gantt_range"],
            "performance": d["performance"], "quality": d["quality"],
            "attention": {k: [_row(r) for r in v[:20]] for k, v in d["attention"].items()},
            "counts": {k: len(v) for k, v in d["attention"].items()},
            "recent": [_row(r) for r in d["recent"]],
            "options": {"users": tasks.assignable_users(s, user),
                        "machines": picklists.values(s, picklists.MACHINE, with_inactive=True),
                        "categories": picklists.values(s, picklists.CATEGORY, with_inactive=True)}}


@read("calendar")
def calendar(s, user, p):
    start = _d(p, "start") or date.today() - timedelta(days=date.today().weekday())
    days = min(max(int(p.get("days", 35)), 7), 731)              # a week … two years (= desktop)
    f = {"view": p.get("view") or "open"}
    if f["view"] not in ("open", "all", "mine"):
        raise PageError("Geçersiz görünüm")
    if _oi(p, "department_id"):
        f["department_id"] = _oi(p, "department_id")
    if _oi(p, "owner_id"):
        f["owner_id"] = _oi(p, "owner_id")
    group = p.get("group") or ""
    if group and group not in tasks.TIMELINE_GROUPS:
        raise PageError("Geçersiz gruplama")
    rows = tasks.timeline(s, user, start, start + timedelta(days=days - 1), group=group, **f)
    return {"start": start, "days": days, "today": tasks.today(),
            "rows": [{**_row(r), "bar": r["bar"], "group": r["group"]} for r in rows]}


@read("report", "reports")
def report(s, user, p):
    """Every report table comes from the report engine (services/reports.py): the same numbers as the desktop."""
    from . import reports
    try:
        rep = reports.build(s, user, p.get("key", "department"), p.get("period") or "all", _oi(p, "department_id"))
    except tasks.TaskError as e:
        raise PageError(str(e)) from None
    names = dict(reports.REPORTS)                         # the list on the left, the same as the desktop
    return rep | {"sections": [[title, [[k, names[k], reports.ABOUT[k]] for k in keys]] for title, keys in reports.SECTIONS],
                  "periods": reports.PERIODS, "tiles": reports.kpi_tiles(rep)}


# ================================================================ tasks
ROW_KEYS = ("id", "title", "category", "place", "department_id", "department", "owner_id", "owner", "priority",
            "priority_label", "status", "status_label", "tone", "progress", "plan_start", "plan_end", "actual_start",
            "actual_end", "overdue", "due_soon", "due_today", "days_left", "late_days", "plan_days", "actual_days",
            "variance_days", "updated_at", "machine", "first_due", "late_first", "on_time", "delay_missing",
            "follow_up", "follow_up_late", "next_action", "status_name", "created_at")


def _row(r: dict) -> dict:
    return {k: r[k] for k in ROW_KEYS}


@read("tasks")
def task_list(s, user, p):
    view = p.get("view", "open")
    if view not in ("open", "mine", "overdue", "due_soon", "hold", "waiting", "done", "cancelled", "all"):
        raise PageError("Geçersiz görünüm")
    rows = tasks.list_tasks(s, user, view=view, department_id=_oi(p, "department_id"), owner_id=_oi(p, "owner_id"),
                            priority=p.get("priority", "") if p.get("priority") in tasks.PRIORITY_LABELS else "",
                            category=p.get("category", ""), place=p.get("place", ""), text=p.get("q", ""))
    if p.get("priority") == "HIGH+":
        rows = [r for r in rows if r["priority"] in ("HIGH", "CRITICAL")]
    counts = tasks.view_counts(s, user)
    return {"rows": [_row(r) for r in rows], "counts": counts}


@read("task_options")
def task_options(s, user, p):
    """What the task form and the filters offer."""
    me = tasks.actor(s, user)
    depts = departments.names(s)
    if me.role != "ADMIN" and me.department_id is not None:              # a manager without a unit: every unit
        own = [d for d in depts if d[0] == me.department_id]
    else:
        own = depts
    from . import engineer_areas
    return {"areas": engineer_areas.task_areas(s, me.id if me.role == "STAFF" else None),
            "departments": [{"id": i, "name": n} for i, n in depts],
            "form_departments": [{"id": i, "name": n} for i, n in (depts if me.role == "ADMIN" else own)],
            "users": tasks.assignable_users(s, user), "categories": picklists.values(s, picklists.CATEGORY),
            "places": picklists.values(s, picklists.PLACE),
            "place_links": picklists.place_links(s),           # unit → its departments ([] = shared by all)
            "machines": picklists.values(s, picklists.MACHINE),
            "priorities": [{"key": k, "label": v} for k, v in tasks.PRIORITY_LABELS.items()],
            "reasons": [{"key": k, "label": v} for k, v in delay_reasons.labels(s, active_only=True).items()],
            "sources": [{"key": k, "label": v} for k, v in tasks.SOURCE_KINDS.items()],
            "solutions": [{"key": k, "label": v} for k, v in tasks.SOLUTION_LABELS.items()],
            "requests": [{"key": k, "label": v} for k, v in tasks.REQUEST_LABELS.items()],
            "priorities_all": [{"key": k, "label": v} for k, v in tasks.PRIORITY_LABELS.items()],
            "my_department": me.department_id, "admin": me.role == "ADMIN", "me": me.id,
            "manager": can(me.role, "task_create")}


@read("task")
def task_get(s, user, p):
    t = tasks.get_task(s, user, _i(p, "id"))
    for f in t["files"]:
        f.pop("path", None)                       # never send a server path
    tasks.mark_read(s, user, [n["id"] for n in tasks.notifications(s, user, True, 500) if n["task_id"] == t["id"]])
    return t


def _fields(p: dict, manager: bool = True) -> dict:
    f = {"title": p.get("title", ""), "description": p.get("description", ""), "category": p.get("category", ""),
         "place": p.get("place", ""), "machine": p.get("machine", ""),
         "priority": p.get("priority") or "NORMAL", "plan_start": _d(p, "plan_start"), "plan_end": _d(p, "plan_end")}
    if manager:
        f.update(department_id=_oi(p, "department_id"), owner_id=_oi(p, "owner_id"),
                 needs_approval=p.get("needs_approval") not in (False, 0, "0", ""))
    return f


def _v(p: dict) -> int | None:
    """The version the page showed: a save made on an older one is refused (someone else changed the task)."""
    return _oi(p, "version")


@write("task_create")
def task_create(s, user, p):
    """A manager opens a task; staff propose their own (the service decides which, from the user's role)."""
    manager = can(user["role"], "task_create")
    if not manager and not can(user["role"], "task_propose"):
        raise PageError(f"Yetkiniz yok: {PERMISSION_LABELS['task_create']}")
    tid = tasks.create_task(s, user, engineer_form=True, **_fields(p, manager))
    return {"id": tid, "text": f"İş açıldı: #{tid}" if manager else f"İş önerildi: #{tid} · yönetici onayına gitti"}


@write("task_update")
def task_update(s, user, p):
    changed = tasks.update_task(s, user, _i(p, "id"), reason=str(p.get("reason", "")), version=_v(p),
                                engineer_form=True, **{k: v for k, v in _fields(p, can(user["role"], "task_create")).items()
                                                       if k in p})
    return {"text": "İş güncellendi" + (f": {', '.join(changed)}" if changed else " (değişiklik yok)")}


@write("task_plan_ok")
def task_plan_ok(s, user, p):
    tasks.approve_plan(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "Plan onaylandı"}


def _late(p: dict) -> dict | None:
    """The reason of a slip (late start, missed target or deadline) as the form sent it."""
    if not p.get("late_reason"):
        return None
    return {"reason": str(p.get("late_reason")), "note": str(p.get("late_note", ""))}


@write("task_start")
def task_start(s, user, p):
    tasks.start_task(s, user, _i(p, "id"), _d(p, "date"), version=_v(p), late=_late(p))
    return {"text": "İş başlatıldı"}


@write("task_progress")
def task_progress(s, user, p):
    follow = _d(p, "follow_up") if "follow_up" in p else ""
    tasks.set_progress(s, user, _i(p, "id"), _i(p, "progress"), str(p.get("note", "")),
                       next_action=p.get("next_action") if "next_action" in p else None, follow_up=follow,
                       version=_v(p), late=_late(p))
    return {"text": f"Güncellendi · %{_i(p, 'progress')}"}


@write("task_hold")
def task_hold(s, user, p):
    tasks.hold_task(s, user, _i(p, "id"), str(p.get("note", "")), str(p.get("party", "")), _d(p, "follow_up"),
                    version=_v(p))
    return {"text": "İş beklemeye alındı"}


@write("task_resume")
def task_resume(s, user, p):
    tasks.resume_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "İş devam ediyor"}


@write("task_suspend")
def task_suspend(s, user, p):
    tasks.suspend_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "İş askıya alındı"}


@write("task_delay")
def task_delay(s, user, p):
    tasks.add_delay(s, user, _i(p, "id"), str(p.get("reason", "")), str(p.get("note", "")),
                    str(p.get("action", "")), _d(p, "follow_up"), str(p.get("source_kind", "")),
                    str(p.get("source", "")), str(p.get("impact", "")), _oi(p, "action_owner_id"),
                    _d(p, "revised_due"), version=_v(p))
    return {"text": "Gecikme kaydedildi"}


@write("task_request")
def task_request(s, user, p):
    tasks.request_change(s, user, _i(p, "id"), str(p.get("kind", "")), str(p.get("value", "")),
                         str(p.get("note", "")), version=_v(p))
    return {"text": "Talep yöneticiye gönderildi"}


@write("task_support")
def task_support(s, user, p):
    if p.get("remove"):
        tasks.remove_supporter(s, user, _i(p, "id"), _i(p, "user_id"))
        return {"text": "Destek personeli çıkarıldı"}
    tasks.add_supporter(s, user, _i(p, "id"), _i(p, "user_id"))
    return {"text": "Destek personeli eklendi"}


@write("task_decide")
def task_decide(s, user, p):
    ok = bool(p.get("approve"))
    tasks.decide_request(s, user, _i(p, "request_id"), ok, str(p.get("note", "")))
    return {"text": "Talep onaylandı" if ok else "Talep reddedildi"}


# ---------------------------------------------------------------- risks, actions, decisions, dependencies
@write("report_save", "reports")
def report_save(s, user, p):
    from . import report_files
    try:
        sid = report_files.save_version(s, user, str(p.get("key", "department")), str(p.get("period") or "all"),
                                        _oi(p, "department_id"))
    except tasks.TaskError as e:
        raise PageError(str(e)) from None
    return {"id": sid, "text": f"Rapor sürümü kaydedildi: #{sid}"}


@read("report_versions", "reports")
def report_versions(s, user, p):
    from . import report_files
    return report_files.versions(s, user, p.get("key") or None)


@read("report_version", "reports")
def report_version(s, user, p):
    from . import report_files
    return report_files.version(s, user, _i(p, "id"))


@read("risks")
def risks_overview(s, user, p):
    from . import risks
    d = risks.overview(s, user)
    d["critical"] = {"rows": d["critical"]["rows"], "end": d["critical"]["end"]}
    return d


@read("task_risks")
def task_risks(s, user, p):
    from . import risks
    d = risks.task_data(s, user, _i(p, "id"))
    d.update(categories=list(risks.CATEGORIES.items()), probability=list(risks.PROBABILITY.items()),
             impact=list(risks.IMPACT.items()), statuses=list(risks.RISK_STATUS.items()),
             kinds=list(risks.LINK_KINDS.items()))
    return d


@write("risk_add")
def risk_add(s, user, p):
    from . import risks
    risks.add_risk(s, user, _i(p, "id"), str(p.get("title", "")), str(p.get("category", "")), p.get("probability"),
                   p.get("impact"), str(p.get("rationale", "")), _oi(p, "owner_id"), str(p.get("prevention", "")),
                   str(p.get("fallback", "")), follow_up=_d(p, "follow_up"))
    return {"text": "Risk kaydedildi"}


@write("risk_update")
def risk_update(s, user, p):
    from . import risks
    rp, ri = p.get("residual_probability") or None, p.get("residual_impact") or None
    risks.update_risk(s, user, _i(p, "risk_id"), status=p.get("status") or None, residual_probability=rp,
                      residual_impact=ri, note=str(p.get("note", "")))
    return {"text": "Risk güncellendi"}


@write("action_add")
def action_add(s, user, p):
    from . import risks
    risks.add_action(s, user, _i(p, "id"), str(p.get("text", "")), _oi(p, "owner_id"), _d(p, "due"),
                     _oi(p, "risk_id"))
    return {"text": "Aksiyon kaydedildi"}


@write("action_set")
def action_set(s, user, p):
    from . import risks
    risks.set_action(s, user, _i(p, "action_id"), str(p.get("status", "")), str(p.get("note", "")))
    return {"text": risks.ACTION_STATUS.get(str(p.get("status", "")), "")}


@write("decision_ask")
def decision_ask(s, user, p):
    from . import risks
    risks.ask_decision(s, user, _i(p, "id"), str(p.get("question", "")), str(p.get("authority", "")),
                       _d(p, "target"))
    return {"text": "Karar talebi gönderildi"}


@write("decision_set")
def decision_set(s, user, p):
    from . import risks
    risks.decide(s, user, _i(p, "decision_id"), str(p.get("decision", "")))
    return {"text": "Karar kaydedildi"}


@write("link_add")
def link_add(s, user, p):
    from . import risks
    risks.link(s, user, _i(p, "before_id"), _i(p, "id"), str(p.get("kind") or "FS"), p.get("lag") or 0)
    return {"text": "Bağımlılık eklendi"}


@write("link_remove")
def link_remove(s, user, p):
    from . import risks
    risks.unlink(s, user, _i(p, "link_id"))
    return {"text": "Bağımlılık kaldırıldı"}


@write("task_complete")
def task_complete(s, user, p):
    delay = None
    if p.get("reason"):
        delay = {"reason": str(p.get("reason")), "note": str(p.get("why", ""))}
    st = tasks.complete_task(s, user, _i(p, "id"), _d(p, "date"), result=str(p.get("note", "")),
                             solution=str(p.get("solution", "")), delay=delay, version=_v(p))
    return {"status": st, "text": "İş tamamlandı" if st == tasks.DONE else "İş tamamlandı, yönetici onayına gönderildi"}


@write("task_approve")
def task_approve(s, user, p):
    tasks.approve_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "İş onaylandı"}


@write("task_return")
def task_return(s, user, p):
    tasks.return_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "İş geri gönderildi"}


@write("task_cancel")
def task_cancel(s, user, p):
    tasks.cancel_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p))
    return {"text": "İş iptal edildi"}


@write("task_reopen")
def task_reopen(s, user, p):
    tasks.reopen_task(s, user, _i(p, "id"), str(p.get("note", "")), version=_v(p), plan_end=_d(p, "plan_end"))
    return {"text": "İş yeniden açıldı"}


@write("task_comment")
def task_comment(s, user, p):
    tasks.add_comment(s, user, _i(p, "id"), str(p.get("text", "")))
    return {"text": "Not eklendi"}


@write("task_file")
def task_file(s, user, p):
    """A photo / document from the phone: {id, name, data: base64}."""
    try:
        data = base64.b64decode(str(p.get("data", "")).split(",")[-1], validate=True)
    except ValueError:
        raise PageError("Dosya okunamadı") from None
    tasks.add_file(s, user, _i(p, "id"), str(p.get("name", "dosya"))[:160], data=data)
    return {"text": f"Dosya eklendi: {p.get('name', '')}"}


@write("task_file_remove")
def task_file_remove(s, user, p):
    tasks.remove_file(s, user, _i(p, "file_id"))
    return {"text": "Dosya kaldırıldı"}


# ================================================================ departments / lists
@read("departments", "departments")
def department_list(s, user, p):
    from sqlalchemy import select
    from ..models import User
    managers = [{"id": u.id, "name": u.full_name or u.username}
                for u in s.scalars(select(User).where(User.active.is_(True),
                                                      User.role.in_(("ADMIN", "DEPT_MANAGER"))))]
    return {"rows": departments.list_departments(s), "managers": managers,
            "places": picklists.values(s, picklists.PLACE)}


@read("department_places", "departments")
def department_places(s, user, p):
    return picklists.department_places(s, _i(p, "id"))


@write("place_link", "lists")
def place_link(s, user, p):
    on = bool(p.get("on"))
    name = str(p.get("name", ""))
    if p.get("new"):                                  # a new unit / line, straight into this department
        name = picklists.add(s, picklists.PLACE, name, user["username"], bool(p.get("confirm")),
                             department_id=_i(p, "id"))
        return {"text": f"Eklendi: {name}"}
    done = picklists.link_place(s, name, _i(p, "id"), on, user["username"])
    return {"text": (f"Eklendi: {name}" if on else f"Çıkarıldı: {name}") if done else f"Değişiklik yok: {name}"}


@write("department_save", "departments")
def department_save(s, user, p):
    if _oi(p, "id"):
        departments.update(s, _i(p, "id"), str(p.get("name", "")), _oi(p, "manager_id"), user["username"])
    else:
        departments.create(s, str(p.get("name", "")), _oi(p, "manager_id"), user["username"])
    return {"text": "Birim kaydedildi"}


@write("department_active", "departments")
def department_active(s, user, p):
    departments.set_active(s, _i(p, "id"), bool(p.get("active")), user["username"])
    return {"text": "Birim " + ("kullanıma alındı" if p.get("active") else "kullanımdan kaldırıldı")}


def _kind(p: dict) -> str:
    kind = p.get("kind") or picklists.CATEGORY
    if kind not in picklists.KINDS:
        raise PageError("Bilinmeyen liste")
    return kind


@read("delay_reason_catalog", "settings")
def delay_reason_catalog(s, user, p):
    return {"rows": [{"code": code, **row} for code, row in delay_reasons.catalog(s).items()]}


@write("delay_reason_edit", "settings")
def delay_reason_edit(s, user, p):
    code, name, active = p.get("code"), p.get("label"), p.get("active")
    if ((code is not None and not isinstance(code, str)) or (name is not None and not isinstance(name, str))
            or (active is not None and not isinstance(active, bool))):
        raise PageError("Geçersiz istek")
    delay_reasons.change(s, user, code=code, label=name, active=active)
    return {"text": "Gecikme nedenleri güncellendi"}


@read("picklists", "lists")
def picklist_rows(s, user, p):
    kind = _kind(p)
    rows = picklists.rows(s, kind)
    if kind == picklists.PLACE:
        links, names = picklists.place_links(s), dict(departments.names(s, active_only=False))
        for r in rows:
            r["departments"] = [names.get(d, "?") for d in links.get(r["name"], [])]
    return {"rows": rows, "similar": picklists.similar_groups(s, kind)}


@write("picklist_edit", "lists")
def picklist_edit(s, user, p):
    act, kind = p.get("action"), _kind(p)
    if act == "add":
        name = picklists.add(s, kind, str(p.get("name", "")), user["username"], bool(p.get("confirm")))
        return {"text": f"Eklendi: {name}"}
    if act == "rename":
        picklists.rename(s, kind, str(p.get("old", "")), str(p.get("name", "")), user["username"])
        return {"text": "Düzeltildi"}
    if act == "active":
        picklists.set_active(s, kind, str(p.get("name", "")), bool(p.get("active")), user["username"])
        return {"text": "Kaydedildi"}
    if act == "merge":
        n = picklists.merge(s, kind, str(p.get("name", "")), [str(x) for x in p.get("others", [])], user["username"])
        return {"text": f"Birleştirildi ({n} iş)"}
    raise PageError("Geçersiz istek")


# ================================================================ settings, logs, audit
SETTING_BOUNDS = {"due_soon_days": (0, 30), "session_idle_min": (0, 480), "report_weekly": (0, 1),
                  "report_weekday": (0, 6), "escalate_days": (0, 60), "escalate_top_days": (0, 120)}


@read("settings", "settings")
def settings(s, user, p):
    from ..config import VERSION
    from ..db import get_setting
    from ..config import IDLE_DEFAULT_MIN
    from .. import workdays
    return {"company_name": get_setting(s, "company_name", ""), "due_soon_days": str(tasks.due_soon_days(s)),
            "escalate_days": get_setting(s, "escalate_days", "7"), "escalate_top_days": get_setting(s, "escalate_top_days", "15"),
            "work_week": get_setting(s, "work_week", workdays.DEFAULT_WEEK),
            "evidence_rule": get_setting(s, "evidence_rule", "none"),
            "evidence_rules": [[k, v] for k, v in tasks.EVIDENCE_RULES.items()],
            "production_schedule": workdays.PRODUCTION_SCHEDULE,
            "work_weeks": [[k, v] for k, v in workdays.WEEKS.items()],
            "holidays": "\n".join(d.strftime("%d.%m.%Y") for d in workdays.parse_holidays(get_setting(s, "holidays", ""))),
            "session_idle_min": get_setting(s, "session_idle_min", str(IDLE_DEFAULT_MIN)),
            "report_weekly": get_setting(s, "report_weekly", "0"),
            "report_weekday": get_setting(s, "report_weekday", "0"), "version": VERSION}


@write("setting_save", "settings")
def setting_save(s, user, p):
    from ..db import set_setting
    from ..setup_config import clean_company
    key, value = p.get("key"), p.get("value")
    if key == "company_name" and isinstance(value, str):
        value = clean_company(value)
    elif key == "evidence_rule":
        if value not in tasks.EVIDENCE_RULES:
            raise PageError("Geçersiz ayar")
    elif key == "work_week":
        from .. import workdays
        if value not in workdays.WEEKS:
            raise PageError("Geçersiz ayar")
    elif key == "holidays":
        from .. import workdays
        try:
            value = workdays.clean_holidays(str(value or ""))
        except ValueError as e:
            raise PageError(str(e)) from None
    else:
        if key not in SETTING_BOUNDS:
            raise PageError("Geçersiz ayar")
        lo, hi = SETTING_BOUNDS[key]
        number = int(str(value))
        if not lo <= number <= hi:
            raise PageError("Geçersiz ayar")
        value = str(number)
    set_setting(s, key, value)
    auth.audit(s, user["username"], "SETTING", f"{key}={value}")
    return {"value": value, "text": "Kaydedildi"}


@read("access_log", "settings")
def access_log(s, user, p):
    from . import web_log
    days = min(max(int(p.get("days", 1)), 1), web_log.RETENTION_DAYS)
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    rows = web_log.query(s, since=today - timedelta(days=days - 1), user=p.get("user", ""),
                         kind=p.get("kind", "important"), text=p.get("q", ""))
    return {"rows": rows, "users": web_log.users(s), "summary": web_log.summary(s, today)}


@read("endpoint_stats", "settings")
def endpoint_stats(s, user, p):
    from . import web_log
    from ..web.server import endpoint_catalog
    days = int(p.get("days", 1))
    if days not in (1, 7, 30, 90):
        raise PageError("Geçersiz tarih aralığı")
    result = web_log.endpoint_stats(s, days)
    result["catalog"] = endpoint_catalog()
    return result


@read("audit", "audit")
def audit_list(s, user, p):
    days = int(p.get("days", 30))
    since = datetime.now() - timedelta(days=days) if days else None
    rows = auth.list_audit(s, 2000, p.get("user", ""), p.get("q", ""))
    return [r for r in rows if since is None or r["ts"] >= since]


# ================================================================ users
@read("users", "users")
def user_list(s, user, p):
    perms = list(PERMISSIONS)
    return {"rows": auth.list_users(s),
            "roles": [{"key": k, "label": v, "info": ROLE_INFO.get(k, "")} for k, v in ROLES.items()],
            "departments": [{"id": i, "name": n} for i, n in departments.names(s)],
            "matrix": [{"perm": PERMISSION_LABELS.get(x, x), "roles": {r: can(r, x) for r in ROLES}} for x in perms]}


@read("user_activity", "users")
def user_activity(s, user, p):
    return auth.user_activity(s, p["username"])


@write("user_create", "users")
def user_create(s, user, p):
    pw = p.get("password") or auth.generate_password()
    u = auth.create_user(s, p.get("username", ""), p.get("full_name", ""), p.get("role", ""), pw,
                         actor=user["username"], must_change=True, web_access=bool(p.get("web_access")),
                         department_id=_oi(p, "department_id"), email=str(p.get("email", "")))
    return {"id": u.id, "password": pw, "text": f"Kullanıcı oluşturuldu · {u.username}"}


@write("user_update", "users")
def user_update(s, user, p):
    auth.update_user(s, _i(p, "id"), p.get("full_name", ""), p.get("role", ""), bool(p.get("active", True)),
                     user["username"], must_change=bool(p.get("must_change")), web_access=bool(p.get("web_access")),
                     department_id=_oi(p, "department_id"), email=str(p.get("email", "")))
    return {"text": "Kullanıcı kaydedildi"}


@write("user_reset", "users")
def user_reset(s, user, p):
    pw = p.get("password") or auth.generate_password()
    auth.reset_password(s, _i(p, "id"), pw, user["username"])
    return {"password": pw, "text": "Geçici parola verildi; kullanıcı ilk girişte değiştirir"}


@write("user_unlock", "users")
def user_unlock(s, user, p):
    auth.unlock_user(s, _i(p, "id"), user["username"])
    return {"text": "Hesabın kilidi açıldı"}


@read("engineer_assignments", "users")
def engineer_assignments(s, user, p):
    from . import engineer_areas
    return {"rows": engineer_areas.assignments(s, _i(p, "id")), "places": picklists.values(s, picklists.PLACE),
            "machines": picklists.values(s, picklists.MACHINE)}


@write("engineer_assignment", "users")
def engineer_assignment(s, user, p):
    from . import engineer_areas
    if not isinstance(p.get("active"), bool):
        raise PageError("Geçerli bir atama işlemi seçin")
    engineer_areas.change(s, user, _i(p, "id"), p.get("place", ""), p.get("machine", ""),
                          active=p.get("active") is True)
    return {"text": "Sorumluluklar güncellendi"}


# ================================================================ exports (Excel files)
def export_file(s, name: str, p: dict, user: dict | None = None) -> tuple[str, bytes]:
    """(file name, xlsx bytes) of a page's table — the same exporters as the desktop."""
    from . import excel
    user = user or {"role": "", "id": None}
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "x.xlsx"
        if name == "access_log":
            rows = call(s, user, "access_log", "r", p)["rows"]
            columns = ("ts", "username", "ip", "device", "action_label", "status", "ms", "detail")
            # Keep log values as literal text, including values that begin with an equals sign.
            data = [[("'" + v if isinstance(v, str) and v.startswith("=") else v)
                     for v in (row[key] for key in columns)] for row in rows]
            excel.write(str(f), "Erişim kaydı", ["Zaman", "Kullanıcı", "IP adresi", "Cihaz", "İşlem", "Sonuç",
                                                 "Süre (ms)", "Ayrıntı"], data, [22, 22, 24, 24, 24, 12, 12, 56])
            fname = "erisim_kaydi.xlsx"
        elif name == "tasks":
            view = p.get("view", "all")
            rows = tasks.list_tasks(s, user, view=view if view in ("open", "mine", "overdue", "due_soon", "waiting",
                                                                   "done", "cancelled", "all") else "all",
                                    department_id=_oi(p, "department_id"), owner_id=_oi(p, "owner_id"),
                                    text=p.get("q", ""))
            excel.export_tasks(rows, str(f), tasks.summary(s, user))
            fname = f"isler_{datetime.now():%Y%m%d}.xlsx"
        elif name == "report":
            if not can(user.get("role", ""), "reports"):
                raise PageError(f"Yetkiniz yok: {PERMISSION_LABELS['reports']}")
            key = p.get("key", "department")
            data = call(s, user, "report", "r", {"key": key, "period": p.get("period", ""),
                                                 "department_id": p.get("department_id", "")})
            from . import report_files
            if p.get("snap"):                                     # a saved version, as it was
                data = report_files.version(s, user, _i(p, "snap"))
            fmt_ = p.get("fmt", "xlsx")
            stem = f"rapor_{key}_{datetime.now():%Y%m%d}"
            if fmt_ == "csv":
                return f"{stem}.csv", report_files.csv_bytes(data)
            if fmt_ == "pdf":
                return f"{stem}.pdf", report_files.pdf_bytes(data)
            if fmt_ == "html":                                    # the preview: printed by the browser
                return f"{stem}.html", report_files.html_doc(data, web=True).encode("utf-8")
            excel.report_book(data, str(f))
            fname = f"{stem}.xlsx"
        else:
            raise KeyError(name)
        return fname, f.read_bytes()
