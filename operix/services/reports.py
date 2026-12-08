# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The report engine (the standard's §21): every report table — on the desktop, on the web and in Excel — is built
here once, from the tasks the user may see. A report is {title, heads, rows, note, kpis}:
  heads: [{t: header, n: numeric}] · rows: [{key, task (id to open or None), cells: [{t, v (sort), tone, bold}]}].
Every count of days is in work days; rates are None ("—") when there is nothing to divide by. Counts of tasks per
person are workload facts, never a score (no ranking by performance)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import fmt
from ..models import TaskDelay
from . import delay_reasons, quality, tasks

REPORTS = [("department", "Birim"), ("place", "Hat / bölge"), ("machine", "Makine / ekipman"), ("owner", "Personel"),
           ("category", "Kategori"), ("variance", "Plan / gerçek süre"), ("delays", "Gecikmeler"),
           ("pareto", "Gecikme nedenleri"), ("slips", "Geç başlama ve hedefler"), ("flow", "Akış ve darboğaz"), ("closing", "Kapanış kalitesi"),
           ("quality", "Veri kalitesi")]
GROUPS = ("department", "place", "machine", "owner", "category")
# the list on the reports page: sections of reports, each with one sentence of what it answers
SECTIONS = [("Gruplara göre", ["department", "place", "machine", "owner", "category"]),
            ("Süre ve gecikme", ["variance", "delays", "pareto", "slips"]),
            ("Süreç ve kalite", ["flow", "closing", "quality"])]
ABOUT = {
    "department": "Birimlere göre iş sayıları, tamamlanma, ilk termin başarısı ve gecikme",
    "place": "Hat / bölgelere göre iş sayıları ve süreler",
    "machine": "Makine ve ekipmanlara göre iş yükü ve gecikme",
    "owner": "Personele göre iş yükü (performans puanı değildir)",
    "category": "İş kategorilerine göre dağılım ve süreler",
    "variance": "Biten işlerde planlanan ve gerçekleşen süre farkı",
    "delays": "Geciken işler: neden, kaynak, aksiyon ve takip",
    "pareto": "En sık gecikme nedenleri, kümülatif yüzdeyle",
    "slips": "Geç başlayan işler ve kaçan takip hedefleri",
    "flow": "Durumlara göre haftalık akış ve aşamalarda bekleme",
    "closing": "Kapanış onayı, geri gönderme ve yeniden açma",
    "quality": "Eksik ya da çelişkili kayıtlar ve ne yapılmalı",
}
PERIODS = [("all", "Tüm zamanlar"), ("month", "Bu ay"), ("prev_month", "Geçen ay"), ("quarter", "Son 3 ay"),
           ("year", "Bu yıl")]
FORMULA_VERSION = "1.1"           # raise when a definition of a figure changes (saved versions keep theirs)


def cell(text, v=None, tone: str | None = None, bold: bool = False) -> dict:
    return {"t": "" if text is None else str(text), "v": text if v is None else v, "tone": tone, "bold": bold}


def _rate(v: float | None) -> dict:
    return cell(fmt.pct(v), -1 if v is None else v,
                None if v is None else "success" if v >= 80 else "warning" if v >= 50 else "danger")


def _num(v) -> dict:
    return cell("—" if v is None else fmt.num(v), -1 if v is None else v)


def kpis(rows: list[dict], sm: dict) -> dict:
    """The four tiles above every report: completion, first-deadline success, total delay, average variance."""
    finished = [r for r in rows if r["status"] in (tasks.DONE, tasks.WAITING) and r["variance_days"] is not None]
    var = round(sum(r["variance_days"] for r in finished) / len(finished), 1) if finished else None
    late = sum(r["late_first"] or 0 for r in rows if r["status"] != tasks.CANCELLED)
    return {"completion_rate": sm["completion_rate"], "done": sm["done"], "done_open": sm["done"] + sm["open"],
            "on_time_rate": sm["on_time_rate"], "late_days": late, "overdue": sm["overdue"], "avg_variance": var}


def _span(r: dict):
    """The days a task lived: from its first date (created, planned or started) to its end (today while open)."""
    from datetime import date as _date
    starts = [d for d in (r["created_at"].date() if r["created_at"] else None, r["plan_start"], r["actual_start"]) if d]
    if r["status"] in (tasks.DONE, tasks.WAITING) and r["actual_end"]:
        end = r["actual_end"]
    elif r["status"] == tasks.CANCELLED and r["updated_at"]:
        end = r["updated_at"].date()
    else:
        end = _date.max                                # still open: lives on
    return (min(starts) if starts else end), end


def in_period(r: dict, start, end) -> bool:
    """A task belongs to the period when it was alive in it: opened, worked on or finished between the two dates."""
    a, b = _span(r)
    return a <= end and b >= start


def build(s: Session, who: dict, key: str, period: str = "all", department_id: int | None = None) -> dict:
    """One report for the tasks the user sees — of one unit and one period if asked (the meta says which)."""
    if key not in dict(REPORTS):
        raise tasks.TaskError("Bilinmeyen rapor")
    if period not in dict(PERIODS):
        raise tasks.TaskError("Bilinmeyen dönem")
    rows = tasks.list_tasks(s, who, view="all", limit=10 ** 9, department_id=department_id)
    meta_range = ""
    if period != "all":
        from .analytics import period_range
        a, b = period_range(period, tasks.today())[:2]
        rows = [r for r in rows if in_period(r, a, b)]
        meta_range = f"{a:%d.%m.%Y} – {b:%d.%m.%Y}"
    sm = tasks.summary(s, who, rows=rows)
    from datetime import datetime as _dt
    dept = ""
    if department_id:
        from ..models import Department
        d = s.get(Department, department_id)
        dept = d.name if d else ""
    out = {"key": key, "title": dict(REPORTS)[key], "about": ABOUT[key], "kpis": kpis(rows, sm),
           "meta": {"generated_at": _dt.now().strftime("%d.%m.%Y %H:%M"), "formula_version": FORMULA_VERSION,
                    "tasks": len(rows), "days": "iş günü", "period": period, "period_label": dict(PERIODS)[period],
                    "range": meta_range, "department_id": department_id, "department": dept}}
    if key in GROUPS:
        out.update(_groups(s, who, key, rows))
    elif key == "variance":
        out.update(_variance(rows))
    elif key == "delays":
        out.update(_delays(s, rows))
    elif key == "pareto":
        out.update(_pareto(s, rows))
    elif key == "slips":
        out.update(_slips(s, rows))
    elif key == "flow":
        out.update(_flow(s, rows))
    elif key == "closing":
        out.update(_closing(s, rows))
    else:
        out.update(_quality(s, who, rows))
    return out


def _groups(s, who, key, rows) -> dict:
    heads = [dict(REPORTS)[key], "Toplam", "Tamamlanan", "Açık", "Başlanmamış", "Bekleyen", "Geciken",
             "Yüksek / kritik açık", "İptal", "Tamamlanma", "İlk termin başarısı", "Ort. verilen süre",
             "Ort. sonuçlandırma", "Gecikme (iş günü)"]
    out = []
    for g in tasks.group_counts(s, who, key, rows=rows):
        out.append({"key": g["name"], "task": None, "cells": [
            cell("—" if g["name"] == "—" else g["name"], bold=True), _num(g["total"]), _num(g["done"]),
            _num(g["open"]), _num(g["not_started"]), cell(fmt.num(g["hold"]), g["hold"], "warning" if g["hold"] else None),
            cell(fmt.num(g["overdue"]), g["overdue"], "danger" if g["overdue"] else None), _num(g["high_open"]),
            _num(g["cancelled"]), _rate(g["completion_rate"]), _rate(g["on_time_rate"]), _num(g["given_avg"]),
            _num(g["finish_avg"]), _num(g["late_days"])]})
    return {"heads": [{"t": h, "n": i > 0} for i, h in enumerate(heads)], "rows": out,
            "note": "Tamamlanma = tamamlanan ÷ (tamamlanan + açık); iptal ayrı. İlk termin başarısı = ilk terminde ya "
                    "da önce biten işlerin oranı (revizyon iyileştirmez). Verilen süre = ilk termin − atama; "
                    "sonuçlandırma = bitiş − atama; hepsi iş günü. İş sayısı performans puanı değildir."}


def _variance(rows) -> dict:
    fin = sorted((r for r in rows if r["status"] in (tasks.DONE, tasks.WAITING) and r["variance_days"] is not None),
                 key=lambda r: -r["variance_days"])
    heads = ["No", "İş tanımı", "Birim", "Sorumlu", "Plan (iş günü)", "Gerçek (iş günü)", "Sapma (iş günü)",
             "Gecikme (iş günü)", "Bitiş"]
    return {"heads": [{"t": h, "n": h.endswith("günü)")} for h in heads], "rows": [{"key": r["id"], "task": r["id"], "cells": [
        cell(f"#{r['id']}", r["id"]), cell(r["title"]), cell(r["department"] or "—"), cell(r["owner"] or "—"),
        _num(r["plan_days"]), _num(r["actual_days"]),
        cell(f"{r['variance_days']:+d}", r["variance_days"], "danger" if r["variance_days"] > 0 else "success"),
        cell(str(r["late_first"]), r["late_first"], "danger" if r["late_first"] else None),
        cell(fmt.day(r["actual_end"]), r["actual_end"].toordinal())]} for r in fin],
            "note": "Biten (veya onay bekleyen) ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan "
                    "süre (iş günü); artı değer işin planından uzun sürdüğünü gösterir. Çift tıklayınca iş açılır."}


def _latest_delays(s: Session) -> dict[int, TaskDelay]:
    """The latest reason of each task's missed deadline (late starts and missed targets are reported apart)."""
    out = {}
    for d in s.scalars(select(TaskDelay).where(TaskDelay.stage.in_(tasks.DEADLINE_STAGES)).order_by(TaskDelay.id)):
        out[d.task_id] = d
    return out


def _slips(s, rows) -> dict:
    """Late starts and missed follow-up targets with their reasons (the standard's §7: every slip is explained)."""
    reason_labels = delay_reasons.labels(s)
    v = tasks.View(s)
    by_id = {r["id"]: r for r in rows}
    out = []
    for d in s.scalars(select(TaskDelay).where(TaskDelay.stage.in_(("START", "TARGET")))
                       .order_by(TaskDelay.id.desc())):
        r = by_id.get(d.task_id)
        if r is None:
            continue
        days = v.cal.between(d.due_at_record, d.ts.date()) if d.due_at_record else None
        out.append({"key": d.id, "task": r["id"], "cells": [
            cell(f"#{r['id']}", r["id"]), cell(r["title"]), cell(r["owner"] or "—"),
            cell(tasks.DELAY_STAGES[d.stage], tone="warning", bold=True), cell(fmt.day(d.due_at_record), d.due_at_record),
            cell(fmt.day(d.ts.date()), d.ts.date()), _num(days),
            cell(f"{d.reason} · {reason_labels.get(d.reason, d.reason)}"), cell(d.note)]})
    missing = [r for r in rows if r.get("target_missing")]
    for r in missing:
        out.append({"key": f"m{r['id']}", "task": r["id"], "cells": [
            cell(f"#{r['id']}", r["id"]), cell(r["title"]), cell(r["owner"] or "—"),
            cell("Takip hedefi kaçtı", tone="danger", bold=True), cell(fmt.day(r["follow_up"]), r["follow_up"]),
            cell("—"), _num(v.cal.between(r["follow_up"], v.on)), cell("Neden girilmedi", tone="danger"), cell("")]})
    heads = ["No", "İş tanımı", "Sorumlu", "Ne kaçtı", "Hedef tarih", "Kayıt", "Gecikme (iş günü)", "Neden",
             "Açıklama"]
    starts = sum(1 for d in out if d["cells"][3]["t"] == "Geç başlama")
    return {"heads": [{"t": h, "n": h.startswith("Gecikme")} for h in heads], "rows": out,
            "note": f"{starts} geç başlama, {len(out) - starts - len(missing)} kaçan takip hedefi kayıtlı; "
                    f"{len(missing)} işte takip tarihi geçti ve neden henüz girilmedi. Geç başlayan iş, başlatılırken; "
                    f"takip tarihi ya da termin geçen iş, güncellenirken nedenini ister."}


def _delays(s, rows) -> dict:
    """The delay and action report (§13): every open task past a deadline and every task finished after its first
    deadline, with the first / current overrun, reason, source, action and follow-up. Missing reasons are shown."""
    reason_labels = delay_reasons.labels(s)
    latest = _latest_delays(s)
    v = tasks.View(s)
    late = [r for r in rows if r["status"] != tasks.CANCELLED and (r["overdue_first"] or r["overdue"]
                                                                    or r["on_time"] is False)]
    late.sort(key=lambda r: (r["status"] in tasks.CLOSED, -(r["late_first"] or 0)))
    heads = ["No", "İş tanımı", "Sorumlu", "Öncelik", "Durum", "İlk termin", "Güncel termin", "İlk termin aşımı",
             "Güncel aşım", "Neden", "Kaynak", "Aksiyon", "Takip"]
    out = []
    for r in late:
        d = latest.get(r["id"])
        reason = (cell(f"{d.reason} · {reason_labels.get(d.reason, '')}", d.reason) if d else
                  cell("neden girilmedi", "~", "danger", True))
        src = " · ".join(x for x in (tasks.SOURCE_KINDS.get(d.source_kind, "") if d else "", d.source if d else "") if x)
        act = " · ".join(x for x in (d.action if d else "", v.users.get(d.action_owner_id, "") if d else "") if x)
        out.append({"key": r["id"], "task": r["id"], "cells": [
            cell(f"#{r['id']}", r["id"]), cell(r["title"]), cell(r["owner"] or "—"),
            cell(r["priority_label"], tasks.PRIORITY_ORDER.get(r["priority"], 9)), cell(r["status_label"]),
            cell(fmt.day(r["first_due"]), r["first_due"].toordinal() if r["first_due"] else 0),
            cell(fmt.day(r["plan_end"]), r["plan_end"].toordinal() if r["plan_end"] else 0),
            cell(str(r["late_first"]), r["late_first"], "danger" if r["late_first"] else None),
            cell(str(r["late_days"]) if r["overdue"] else "0", r["late_days"] if r["overdue"] else 0,
                 "danger" if r["overdue"] else None),
            reason, cell(src or "—"), cell(act or "—"),
            cell(fmt.day(d.follow_up) if d and d.follow_up else "—",
                 d.follow_up.toordinal() if d and d.follow_up else 0,
                 "warning" if d and d.follow_up and d.follow_up < v.on and r["status"] in tasks.ACTIVE else None)]})
    return {"heads": [{"t": h, "n": "aşım" in h} for h in heads], "rows": out,
            "note": "Termini geçmiş açık işler ve ilk terminden sonra biten işler. İlk termin aşımı revizyonla "
                    "sıfırlanmaz; güncel aşım ayrıca gösterilir (iş günü). Nedeni girilmemiş gecikme kırmızı "
                    "görünür ve gizlenmez."}


def _pareto(s, rows) -> dict:
    """Delay reasons (§7): how many late tasks and how many work days of delay each reason explains, most first, with
    the cumulative share. A task counts once, under its latest reason (no double counting)."""
    reason_labels = delay_reasons.labels(s)
    latest = _latest_delays(s)
    late = [r for r in rows if r["overdue_first"] or r["on_time"] is False]
    acc: dict[str, list] = {}
    for r in late:
        d = latest.get(r["id"])
        code = d.reason if d else "—"
        a = acc.setdefault(code, [0, 0])
        a[0] += 1
        a[1] += r["late_first"]
    items = sorted(acc.items(), key=lambda x: (-x[1][0], -x[1][1]))
    total_n, total_d = sum(a[0] for _, a in items) or 0, sum(a[1] for _, a in items) or 0
    out, cn, cd = [], 0, 0
    for code, (n, days) in items:
        cn, cd = cn + n, cd + days
        name = "Neden girilmedi" if code == "—" else f"{code} · {reason_labels.get(code, code)}"
        out.append({"key": code, "task": None, "cells": [
            cell(name, bold=True, tone="danger" if code == "—" else None), _num(n), _rate_plain(100 * cn / total_n),
            _num(days), _rate_plain(100 * cd / total_d if total_d else None)]})
    return {"heads": [{"t": "Neden", "n": False}, {"t": "Geciken iş", "n": True}, {"t": "Kümülatif %", "n": True},
                      {"t": "Gecikme (iş günü)", "n": True}, {"t": "Kümülatif % (gün)", "n": True}],
            "rows": out, "pareto": [[row["cells"][0]["t"], row["cells"][1]["v"]] for row in out],
            "note": "Gecikmeli işler en son girilen nedenlerine göre; her iş bir kez sayılır. Kümülatif yüzde, en çok "
                    "görülen nedenlerin gecikmelerin ne kadarını açıkladığını gösterir."}


def _median(vals: list[int]) -> float | None:
    vals = sorted(vals)
    if not vals:
        return None
    m = len(vals) // 2
    return float(vals[m]) if len(vals) % 2 else (vals[m - 1] + vals[m]) / 2


# the stages a task can wait in: the main line every task passes, and the stops on the way (blocks and decisions)
FLOW_STAGES = [
    ("Plan onayı", "main", "Önerilen işin planının onaylanması"),
    ("Başlama", "main", "Planlanan başlangıçtan (ya da açılıştan) işe başlanmasına"),
    ("Kapanış onayı", "main", "İşin bitmesinden kapanışın onaylanmasına"),
    ("Bekleme (engel)", "side", "Parça, dış taraf gibi bir engel yüzünden bekleme"),
    ("Askı (karar)", "side", "Bir karar beklenirken askıya alınan işler"),
    ("Talep kararı", "side", "Süre / öncelik / devir taleplerine karar verilmesi"),
    ("Yönetim kararı", "side", "Yönetime sorulan konularda karar verilmesi"),
]
CFD_BANDS = ["Tamamlandı", "Onay bekliyor", "Devam / bekleme", "Başlanmamış"]     # bottom to top


def _p85(vals: list[int]) -> float | None:
    """The waiting time 85 of every 100 finished waits did not exceed (nearest rank)."""
    vals = sorted(vals)
    if not vals:
        return None
    import math
    return float(vals[max(0, math.ceil(0.85 * len(vals)) - 1)])


def _days(v: float | None) -> str:
    return "—" if v is None else f"{fmt.num(v)} iş günü"


def _flow(s, rows) -> dict:
    """Flow and bottlenecks (§10, §11), all in work days:
      - the cumulative flow over the last 12 weeks: how many tasks were in each state at the end of each week (from
        the dates and the history) — the bands between arrivals and departures are the work in progress;
      - per week: tasks that arrived (opened) and that finished (actual end);
      - per stage (the main line: plan approval → start → closing approval, and the stops on the way: blocks,
        suspensions, requests, management decisions): how many wait there now and for how long, and how long the
        finished waits took (average, median, the 85 % limit, longest). The stage where most tasks wait now is the
        bottleneck;
      - lead time (opened → finished) and working time (started → finished) of finished tasks, as medians."""
    from datetime import timedelta as _td
    from ..models import TaskDecision, TaskHold, TaskLog, TaskRequest
    v = tasks.View(s)
    on, cal = v.on, v.cal
    ids = {r["id"] for r in rows}
    weeks = 12
    start = on - _td(days=on.weekday() + 7 * (weeks - 1))
    labels = [start + _td(days=7 * i + 6) for i in range(weeks)]
    plan_ok = {}
    for tid, ts in s.execute(select(TaskLog.task_id, TaskLog.ts).where(TaskLog.field == "plan_ok")):
        plan_ok.setdefault(tid, ts.date())
    bands = {k: [0] * weeks for k in CFD_BANDS}
    arrived, finished = [0] * weeks, [0] * weeks

    def week_of(d) -> int | None:
        if d is None or d < start or d > labels[-1]:
            return None
        return (d - start).days // 7
    for r in rows:
        if r["status"] == tasks.PROPOSED:
            continue
        created = r["created_at"].date() if r["created_at"] else None
        cancelled = r["updated_at"].date() if r["status"] == tasks.CANCELLED and r["updated_at"] else None
        approved = r["approved_at"].date() if r["approved_at"] else None
        if (w := week_of(created)) is not None:
            arrived[w] += 1
        if r["status"] in (tasks.DONE, tasks.WAITING) and (w := week_of(r["actual_end"])) is not None:
            finished[w] += 1
        for i, d in enumerate(labels):
            if created is None or created > d or (cancelled and cancelled <= d):
                continue
            if approved and approved <= d:
                bands["Tamamlandı"][i] += 1
            elif r["actual_end"] and r["actual_end"] <= d:
                bands["Onay bekliyor"][i] += 1
            elif r["actual_start"] and r["actual_start"] <= d:
                bands["Devam / bekleme"][i] += 1
            else:
                bands["Başlanmamış"][i] += 1
    stages: dict[str, dict] = {k: {"done": [], "now_days": []} for k, _l, _h in FLOW_STAGES}

    def wait(stage: str, a, b):
        if a is None or (b is None and a > on):                 # not due yet: nobody is waiting
            return
        if b is None:
            stages[stage]["now_days"].append(max(0, cal.between(a, on)))
        else:
            stages[stage]["done"].append(max(0, cal.between(a, b)))
    for r in rows:
        created = r["created_at"].date() if r["created_at"] else None
        if r["status"] == tasks.PROPOSED:
            wait("Plan onayı", created, None)
        elif r["id"] in plan_ok:
            wait("Plan onayı", created, plan_ok[r["id"]])
        if r["status"] not in (tasks.CANCELLED, tasks.PROPOSED) and not r["import_ref"]:
            due = max(x for x in (created, r["plan_start"]) if x) if created or r["plan_start"] else None
            if r["actual_start"]:
                wait("Başlama", due, r["actual_start"])
            elif r["status"] == tasks.PLANNED:
                wait("Başlama", due, None)
        if r["actual_end"] and r["status"] in (tasks.WAITING, tasks.DONE):
            if r["status"] == tasks.WAITING:
                wait("Kapanış onayı", r["actual_end"], None)
            elif r["approved_at"]:
                wait("Kapanış onayı", r["actual_end"], r["approved_at"].date())
    for h in s.scalars(select(TaskHold).where(TaskHold.task_id.in_(ids))) if ids else []:
        wait("Bekleme (engel)" if h.kind == "HOLD" else "Askı (karar)", h.started_at.date(),
             h.ended_at.date() if h.ended_at else None)
    for q in s.scalars(select(TaskRequest).where(TaskRequest.task_id.in_(ids))) if ids else []:
        wait("Talep kararı", q.ts.date(), q.decided_at.date() if q.decided_at else None)
    for d in s.scalars(select(TaskDecision).where(TaskDecision.task_id.in_(ids))) if ids else []:
        wait("Yönetim kararı", d.ts.date(), d.decided_at.date() if d.decided_at else None)

    avg = lambda xs: round(sum(xs) / len(xs), 1) if xs else None
    waiting_now = sum(len(st["now_days"]) for st in stages.values())
    busy = [k for k, st in stages.items() if st["now_days"]]
    worst = max(busy, key=lambda k: (len(stages[k]["now_days"]), sum(stages[k]["now_days"]))) if busy else None
    summary, out = [], []
    for name, lane, hint in FLOW_STAGES:
        st = stages[name]
        nd, done = st["now_days"], st["done"]
        x = {"key": name, "lane": lane, "hint": hint, "now": len(nd), "now_avg": avg(nd),
             "now_max": max(nd) if nd else None, "done": len(done), "avg": avg(done), "median": _median(done),
             "p85": _p85(done), "max": max(done) if done else None, "bottleneck": name == worst,
             "share": round(100 * len(nd) / waiting_now) if waiting_now else 0}
        summary.append(x)
        out.append({"key": name, "task": None, "cells": [
            cell(name, bold=True, tone="danger" if x["bottleneck"] else None),
            cell(fmt.num(x["now"]), x["now"], "danger" if x["bottleneck"] else None, bold=x["bottleneck"]),
            _num(x["now_avg"]), _num(x["now_max"]), _num(x["done"]), _num(x["avg"]), _num(x["median"]),
            _num(x["p85"]), _num(x["max"])]})
    # lead time and working time of the finished tasks (imported tasks have no history: left out)
    fin = [r for r in rows if r["status"] in (tasks.DONE, tasks.WAITING) and r["actual_end"] and not r["import_ref"]]
    lead = [max(0, cal.between(r["created_at"].date(), r["actual_end"])) for r in fin if r["created_at"]]
    work = [max(0, cal.between(r["actual_start"], r["actual_end"])) for r in fin if r["actual_start"]]
    last = lambda xs: round(sum(xs[-4:]) / 4, 1)
    now_bands = {k: v[-1] for k, v in bands.items()}
    flow = {"wip": now_bands["Başlanmamış"] + now_bands["Devam / bekleme"] + now_bands["Onay bekliyor"],
            "not_started": now_bands["Başlanmamış"], "ongoing": now_bands["Devam / bekleme"],
            "approval": now_bands["Onay bekliyor"], "waiting_now": waiting_now,
            "throughput": last(finished), "arrival": last(arrived), "lead": _median(lead), "lead_n": len(lead),
            "work": _median(work), "bottleneck": worst, "stages": summary,
            "weeks": {"labels": labels, "arrived": arrived, "finished": finished}}
    bn = next((x for x in summary if x["bottleneck"]), None)
    flow["verdict"] = (f"Darboğaz: {bn['key']} — şu an {bn['now']} iş bekliyor, ortalama {_days(bn['now_avg'])}."
                       if bn else "Şu an hiçbir aşamada bekleyen iş yok.")
    return {"heads": [{"t": h, "n": i > 0} for i, h in enumerate(
        ["Aşama", "Şu an bekleyen", "Ort. (şu an)", "En uzun (şu an)", "Biten bekleme", "Ort. (biten)",
         "Medyan (biten)", "%85 sınırı", "En uzun (biten)"])], "rows": out, "flow": flow,
            "cfd": {"labels": labels, "bands": [[k, bands[k]] for k in CFD_BANDS]},
            "note": "Bekleme süreleri iş günüdür; %85 sınırı, biten beklemelerin %85'inin aşmadığı süredir. "
                    "Başlama beklemesi planlanan başlangıçtan sayılır; aktarılan işlerin geçmişi bilinmediği için "
                    "katılmaz. Kümülatif akışta orta bantların genişlemesi işlerin biriktiğini gösterir."}


def _closing(s, rows) -> dict:
    """Closing quality (§11): closed tasks, approved closings, permanent / temporary solutions, reopened tasks and
    their rate, time from the end of the work to its approval, closings without a result; the flow of the last four
    weeks (new, reopened, finished, cancelled, net backlog, intake coverage)."""
    from datetime import timedelta as _td
    from ..models import TaskLog
    v = tasks.View(s)
    on, cal = v.on, v.cal
    ids = {r["id"] for r in rows}
    reopened = {}
    for tid, ts in s.execute(select(TaskLog.task_id, TaskLog.ts).where(TaskLog.field == "reopened")):
        if tid in ids:
            reopened.setdefault(tid, []).append(ts.date())
    done = [r for r in rows if r["status"] == tasks.DONE]
    closed_ever = len({r["id"] for r in done}.union(reopened))
    approved = [r for r in done if r["approved_at"] and r["actual_end"]]
    waits = [max(0, cal.between(r["actual_end"], r["approved_at"].date())) for r in approved]
    since = on - _td(days=28)
    new = sum(1 for r in rows if r["created_at"] and r["created_at"].date() >= since and r["status"] != tasks.PROPOSED)
    re4 = sum(1 for ds in reopened.values() for d in ds if d >= since)
    fin4 = sum(1 for r in rows if r["status"] in (tasks.DONE, tasks.WAITING) and r["actual_end"]
               and r["actual_end"] >= since)
    can4 = sum(1 for r in rows if r["status"] == tasks.CANCELLED and r["updated_at"] and r["updated_at"].date() >= since)
    perm = sum(1 for r in done if r["solution"] == "PERMANENT")
    temp = sum(1 for r in done if r["solution"] == "TEMPORARY")
    items = [
        ("Kapanan iş (tamamlandı)", _num(len(done)), "Onaylanmış, kapalı işler"),
        ("Yeniden açılan iş", _num(len(reopened)), "En az bir kez yeniden açılan benzersiz işler"),
        ("Yeniden açılma oranı", _rate(tasks.rate(len(reopened), closed_ever)), "Yeniden açılan ÷ kapanmış işler"),
        ("Kalıcı çözüm", _num(perm), "Kapanışta kalıcı çözüm seçilen işler"),
        ("Geçici çözüm", cell(fmt.num(temp), temp, "warning" if temp else None),
         "Kalıcı çözüm için ayrıca iş / aksiyon açılmalı"),
        ("Çözüm türü girilmemiş", _num(len(done) - perm - temp), "Kapanışta çözüm türü seçilmemiş"),
        ("Kapanış sonucu eksik", _num(sum(1 for r in done if not r["result"])), "Sonuç yazılmadan kapanmış (eski kayıtlar)"),
        ("Ort. onay süresi", _num(round(sum(waits) / len(waits), 1) if waits else None),
         "Gerçek bitiş → onay, iş günü; termin başarısını değiştirmez"),
        ("Son 4 hafta: yeni iş", _num(new), "Açılan işler"),
        ("Son 4 hafta: yeniden açılan", _num(re4), "Yeniden açılma olayları"),
        ("Son 4 hafta: biten", _num(fin4), "Gerçek bitişi bu dönemde olan işler"),
        ("Son 4 hafta: iptal", _num(can4), "İptal edilen işler"),
        ("Son 4 hafta: net iş birikimi", cell(f"{new + re4 - fin4 - can4:+d}", new + re4 - fin4 - can4,
                                              "danger" if new + re4 - fin4 - can4 > 0 else "success"),
         "Yeni + yeniden açılan − biten − iptal; artı değer birikimin büyüdüğünü gösterir"),
        ("Son 4 hafta: iş karşılama oranı", _rate(tasks.rate(fin4, new)), "Biten ÷ yeni; yeni iş yoksa hesaplanamaz"),
    ]
    return {"heads": [{"t": "Gösterge", "n": False}, {"t": "Değer", "n": True}, {"t": "Açıklama", "n": False}],
            "rows": [{"key": name, "task": None, "cells": [cell(name, bold=True), val, cell(note)]}
                     for name, val, note in items],
            "note": "Kapanış kalitesi ve iş akışı dengesi. Oranlarda payda yoksa '—' görünür; iş sayıları puan "
                    "değildir."}


def _rate_plain(v: float | None) -> dict:
    return cell(fmt.pct(None if v is None else round(v, 1)), -1 if v is None else v)


def _quality(s, who, rows) -> dict:
    q = quality.findings(s, who, rows)
    heads = ["Bulgu", "No", "İş tanımı", "Sorumlu", "Ayrıntı", "Ne yapılmalı"]
    return {"heads": [{"t": h, "n": False} for h in heads], "quality": {k: q[k] for k in (
        "checked", "with_issue", "completeness", "validity", "by_rule", "labels")},
            "rows": [{"key": f"{x['code']}|{x['task_id']}", "task": x["task_id"], "cells": [
                cell(f"{x['code']} · {x['label']}", x["code"], "danger" if x["code"] in ("Q01", "Q04") else "warning"),
                cell(f"#{x['task_id']}", x["task_id"]), cell(x["title"]), cell(x["owner"] or "—"),
                cell(x["detail"] or "—"), cell(x["hint"])]} for x in q["items"]],
            "note": f"{q['checked']} iş denetlendi, {q['with_issue']} işte en az bir bulgu var. Eksiksizlik = dolu "
                    f"zorunlu alanlar ÷ uygulanabilir zorunlu alanlar ({fmt.pct(q['completeness'])}); geçerlilik = "
                    f"bulgusuz işler ÷ denetlenen işler ({fmt.pct(q['validity'])}). Satıra çift tıklayınca iş açılır."}


def wide_for_print(rep: dict) -> bool:
    return len(rep["heads"]) > 9


def scope(rep: dict) -> str:
    """Which tasks the report covers: the period and the unit ("" = all the tasks the user sees)."""
    m = rep.get("meta", {})
    parts = []
    if m.get("period", "all") != "all":
        parts.append(f"{m.get('period_label', '')} ({m.get('range', '')})")
    if m.get("department"):
        parts.append(f"Birim: {m['department']}")
    return " · ".join(parts)


def kpi_tiles(rep: dict) -> list[dict]:
    """The four figures above a report (desktop page and printed document): label, value, explanation, the tile's
    colour and the explanation's colour (red / green only where the figure says something is wrong / fine)."""
    k = rep["kpis"]
    tile = lambda label, value, sub, tone, sub_tone="muted": {"label": label, "value": value, "sub": sub, "tone": tone,
                                                              "sub_tone": sub_tone}
    if rep["key"] == "quality":
        q = rep["quality"]
        bad = "danger" if q["with_issue"] else "success"
        return [tile("Eksiksizlik", fmt.pct(q["completeness"]), "dolu zorunlu alanlar", "success"),
                tile("Geçerlilik", fmt.pct(q["validity"]), "bulgusuz işler", "primary"),
                tile("Bulgulu iş", fmt.num(q["with_issue"]), f"{q['checked']} iş denetlendi", "danger", bad),
                tile("Bulgu", fmt.num(sum(q["by_rule"].values())), "bir işte birden çok olabilir", "warning")]
    if rep["key"] == "flow" and rep.get("flow"):
        f = rep["flow"]
        grow = f["arrival"] > f["throughput"]
        bn = next((x for x in f["stages"] if x["bottleneck"]), None)
        return [tile("Haftalık bitiş", fmt.num(f["throughput"]), f"son 4 hafta · gelen {fmt.num(f['arrival'])} / hafta",
                     "success", "danger" if grow else "success" if f["throughput"] else "muted"),
                tile("Teslim süresi", _days(f["lead"]),
                     f"medyan · çalışma {_days(f['work'])}" if f["lead_n"] else "biten iş yok",
                     "primary"),
                tile("Darboğaz", bn["key"] if bn else "Yok",
                     f"{bn['now']} iş bekliyor · ort. {_days(bn['now_avg'])}" if bn else "bekleyen iş yok", "danger",
                     "danger" if bn else "success"),
                tile("Süreçteki iş", fmt.num(f["wip"]),
                     f"{f['not_started']} başlamadı · {f['ongoing']} sürüyor · {f['approval']} onayda", "warning")]
    var = k["avg_variance"]
    return [tile("Tamamlanma oranı", fmt.pct(k["completion_rate"]), f"{k['done']} / {k['done_open']} iş bitti", "success"),
            tile("İlk termin başarısı", fmt.pct(k["on_time_rate"]), "ilk terminde ya da önce biten", "primary"),
            tile("Toplam gecikme", f"{fmt.num(k['late_days'])} iş günü", f"{k['overdue']} iş şu an gecikmede", "danger",
                 "danger" if k["overdue"] else "muted"),
            tile("Ortalama sapma", "—" if var is None else f"{var:+.1f} iş günü".replace(".", ","),
                 "gerçek − plan (biten işler)" if var is not None else "biten ve planı olan iş yok", "warning")]


def export_value(header: dict, cell_: dict):
    value = cell_["v"]
    if header["n"] and isinstance(value, (int, float)) and cell_["t"] not in ("", "—"):
        return value
    return cell_["t"]


def excel_rows(rep: dict) -> tuple[list[str], list[list]]:
    """Headers and raw values for Excel: numbers stay numbers (the sort value), texts stay texts."""
    heads = [h["t"] for h in rep["heads"]]
    data = []
    for r in rep["rows"]:
        line = []
        for h, c in zip(rep["heads"], r["cells"]):
            line.append(export_value(h, c))
        data.append(line)
    return heads, data
