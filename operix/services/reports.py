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
from . import quality, tasks

REPORTS = [("department", "Birim"), ("place", "Hat / bölge"), ("machine", "Makine / ekipman"), ("owner", "Personel"),
           ("category", "Kategori"), ("variance", "Plan / gerçek süre"), ("delays", "Gecikmeler"),
           ("pareto", "Gecikme nedenleri"), ("quality", "Veri kalitesi")]
GROUPS = ("department", "place", "machine", "owner", "category")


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


def build(s: Session, who: dict, key: str) -> dict:
    if key not in dict(REPORTS):
        raise tasks.TaskError("Bilinmeyen rapor")
    rows = tasks.list_tasks(s, who, view="all", limit=10 ** 9)
    sm = tasks.summary(s, who, rows=rows)
    out = {"key": key, "title": dict(REPORTS)[key], "kpis": kpis(rows, sm)}
    if key in GROUPS:
        out.update(_groups(s, who, key, rows))
    elif key == "variance":
        out.update(_variance(rows))
    elif key == "delays":
        out.update(_delays(s, rows))
    elif key == "pareto":
        out.update(_pareto(s, rows))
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
    out = {}
    for d in s.scalars(select(TaskDelay).order_by(TaskDelay.id)):
        out[d.task_id] = d
    return out


def _delays(s, rows) -> dict:
    """The delay and action report (§13): every open task past a deadline and every task finished after its first
    deadline, with the first / current overrun, reason, source, action and follow-up. Missing reasons are shown."""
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
        reason = (cell(f"{d.reason} · {tasks.DELAY_REASONS.get(d.reason, '')}", d.reason) if d else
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
    latest = _latest_delays(s)
    late = [r for r in rows if r["status"] != tasks.CANCELLED and (r["late_first"] or 0) > 0]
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
        name = "Neden girilmedi" if code == "—" else f"{code} · {tasks.DELAY_REASONS.get(code, code)}"
        out.append({"key": code, "task": None, "cells": [
            cell(name, bold=True, tone="danger" if code == "—" else None), _num(n), _rate_plain(100 * cn / total_n),
            _num(days), _rate_plain(100 * cd / total_d if total_d else None)]})
    return {"heads": [{"t": "Neden", "n": False}, {"t": "Geciken iş", "n": True}, {"t": "Kümülatif %", "n": True},
                      {"t": "Gecikme (iş günü)", "n": True}, {"t": "Kümülatif % (gün)", "n": True}],
            "rows": out, "pareto": [[row["cells"][0]["t"], row["cells"][1]["v"]] for row in out],
            "note": "Gecikmeli işler en son girilen nedenlerine göre; her iş bir kez sayılır. Kümülatif yüzde, en çok "
                    "görülen nedenlerin gecikmelerin ne kadarını açıkladığını gösterir."}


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


def excel_rows(rep: dict) -> tuple[list[str], list[list]]:
    """Headers and raw values for Excel: numbers stay numbers (the sort value), texts stay texts."""
    heads = [h["t"] for h in rep["heads"]]
    data = []
    for r in rep["rows"]:
        line = []
        for h, c in zip(rep["heads"], r["cells"]):
            v = c["v"]
            line.append(v if h["n"] and isinstance(v, (int, float)) and v != -1 else c["t"])
        data.append(line)
    return heads, data
