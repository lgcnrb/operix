# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The management dashboard (the standard's M01 'Genel durum' and §21.4): one computation for the desktop and the web.

Filters: period (this month, last month, last 3 months, this year, all), owner, machine, category, unit, line.
  - tiles: open tasks, tasks finished in the period, overdue, deadlines in the next 7 days, waiting for a decision,
    delay reason missing — each with the previous period's value where it can be computed honestly;
  - weekly flow: opened, finished, open at the end of each week;
  - workload per person (or unit / line / machine): finished in the period, going on, on hold, overdue;
  - Gantt summary of the open high / critical tasks (first plan, current plan, overdue part);
  - period performance: first-deadline success, average time to finish and average delay (work days), data
    completeness; data quality summary; the lists of tasks needing attention.
Counts are facts, never scores."""
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import TaskRequest
from . import quality, tasks

PERIODS = [("month", "Bu ay"), ("prev_month", "Geçen ay"), ("quarter", "Son 3 ay"), ("year", "Bu yıl"),
           ("all", "Tümü")]
GROUP_BY = [("owner", "Personel"), ("department", "Birim"), ("place", "Hat / bölge"), ("machine", "Makine")]


def period_range(key: str, on: date) -> tuple[date, date, date, date]:
    """[start, end] of the period and of the one before it (same length)."""
    first = on.replace(day=1)
    if key == "prev_month":
        end = first - timedelta(days=1)
        start = end.replace(day=1)
    elif key == "quarter":
        start, end = on - timedelta(days=90), on
    elif key == "year":
        start, end = on.replace(month=1, day=1), on
    elif key == "all":
        start, end = date(2000, 1, 1), on
    else:
        start, end = first, on
    span = (end - start).days + 1
    return start, end, start - timedelta(days=span), start - timedelta(days=1)


def _closed_on(r: dict) -> date | None:
    if r["status"] in (tasks.DONE, tasks.WAITING):
        return r["actual_end"]
    if r["status"] == tasks.CANCELLED and r["updated_at"]:
        return r["updated_at"].date()
    return None


def _open_at(r: dict, d: date) -> bool:
    c = r["created_at"].date() if r["created_at"] else None
    shut = _closed_on(r)
    return r["status"] != tasks.PROPOSED and c is not None and c <= d and (shut is None or shut > d)


def _avg(vals: list) -> float | None:
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def dashboard(s: Session, who: dict, period: str = "month", owner_id: int | None = None, machine: str = "",
              category: str = "", department_id: int | None = None, place: str = "",
              group_by: str = "owner") -> dict:
    if period not in dict(PERIODS):
        period = "month"
    if group_by not in dict(GROUP_BY):
        group_by = "owner"
    on = tasks.today()
    a, b, pa, pb = period_range(period, on)
    rows = tasks.list_tasks(s, who, view="all", owner_id=owner_id, category=category, department_id=department_id,
                            place=place, limit=10 ** 9)
    if machine:
        rows = [r for r in rows if r["machine"] == machine]
    live = [r for r in rows if r["status"] != tasks.PROPOSED]
    in_period = lambda r, x, y: r["actual_end"] is not None and x <= r["actual_end"] <= y and r["status"] in (
        tasks.DONE, tasks.WAITING)
    done = [r for r in live if in_period(r, a, b)]
    prev_done = [r for r in live if in_period(r, pa, pb)]
    open_now = [r for r in live if r["status"] in tasks.OPEN]
    overdue = [r for r in live if r["overdue"]]
    soon = [r for r in live if r["status"] in tasks.ACTIVE and r["plan_end"] and on < r["plan_end"]
            <= on + timedelta(days=7)]
    opened = [r for r in live if r["created_at"] and a <= r["created_at"].date() <= b]
    prev_opened = [r for r in live if r["created_at"] and pa <= r["created_at"].date() <= pb]
    ids = {r["id"] for r in rows}
    requests = s.scalar(select(TaskRequest.id).where(TaskRequest.status == "OPEN").limit(1)) and sum(
        1 for x in s.scalars(select(TaskRequest).where(TaskRequest.status == "OPEN")) if x.task_id in ids) or 0
    decisions = sum(1 for r in rows if r["status"] in (tasks.WAITING, tasks.PROPOSED)) + requests
    tiles = {
        "open": {"n": len(open_now), "prev": sum(_open_at(r, pb) for r in live) if period != "all" else None},
        "done": {"n": len(done), "prev": len(prev_done) if period != "all" else None},
        "overdue": {"n": len(overdue), "prev": sum(1 for r in live if _open_at(r, pb) and r["plan_end"]
                                                    and r["plan_end"] < pb) if period != "all" else None},
        "soon": {"n": len(soon)},
        "decide": {"n": decisions},
        "missing": {"n": sum(r["delay_missing"] for r in live)},
        "opened": {"n": len(opened), "prev": len(prev_opened) if period != "all" else None},
    }
    tr = tasks.trend(s, who, rows=rows)
    # workload: finished in the period + today's open work by state
    key = group_by
    load: dict[str, list[int]] = {}
    for r in live:
        name = r[key] or "—"
        v = load.setdefault(name, [0, 0, 0, 0])
        if r in done:
            v[0] += 1
        elif r["status"] in tasks.OPEN:
            if r["overdue"]:
                v[3] += 1
            elif r["status"] in (tasks.ON_HOLD, tasks.SUSPENDED):
                v[2] += 1
            else:
                v[1] += 1
    workload = sorted(([n, v] for n, v in load.items() if sum(v)), key=lambda x: -sum(x[1]))[:10]
    gantt_rows = sorted((r for r in open_now if r["priority"] in ("HIGH", "CRITICAL")),
                        key=lambda r: (not r["overdue"], tasks.PRIORITY_ORDER.get(r["priority"], 9),
                                       r["plan_end"] or date.max))[:8]
    g_start, g_end = on - timedelta(days=10), on + timedelta(days=14)
    gantt = [{k: r[k] for k in ("id", "title", "owner", "priority", "status", "plan_start", "plan_end", "first_due",
                                "actual_start", "overdue")} for r in gantt_rows]
    late_done = [r["late_first"] for r in done if r["late_first"]]
    judged = [r for r in done if r["on_time"] is not None]
    q = quality.findings(s, who, rows)
    sm = tasks.summary(s, who, rows=rows)
    att = {"overdue": sorted(overdue, key=lambda r: -r["late_days"]),
           "due_soon": sorted((r for r in live if r["due_soon"]), key=lambda r: r["plan_end"]),
           "waiting": [r for r in rows if r["status"] in (tasks.WAITING, tasks.PROPOSED)]
           if tasks.can(tasks.actor(s, who).role, "task_approve") else []}
    return {
        "period": period, "range": [a, b], "prev_range": [pa, pb], "tiles": tiles, "summary": sm,
        "trend": tr, "workload": workload, "group_by": group_by,
        "gantt": gantt, "gantt_range": [g_start, g_end],
        "performance": {"on_time_rate": tasks.rate(sum(1 for r in judged if r["on_time"]), len(judged)),
                        "finished": len(done), "avg_finish": _avg([r["actual_days"] for r in done]),
                        "avg_delay": _avg(late_done + [r["late_days"] for r in overdue]),
                        "completeness": q["completeness"], "validity": q["validity"]},
        "quality": {"checked": q["checked"], "with_issue": q["with_issue"], "completeness": q["completeness"],
                    "by_rule": q["by_rule"], "labels": q["labels"]},
        "attention": att,
        "recent": sorted(live, key=lambda r: r["updated_at"] or date.min, reverse=True)[:8],
    }
