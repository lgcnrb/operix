# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Data quality (the standard's §20.1): which tasks lack what a reliable report needs. Computed from the tasks the
user may see, never stored; every finding points at its task.

Two rates, never mixed up (each "—" when there is nothing to check):
  - completeness = filled and valid required fields / applicable required fields;
  - validity     = tasks without any finding / tasks checked.
A finding is not a score of a person: it says which record to fix."""
from datetime import timedelta

from sqlalchemy.orm import Session

from ..services import picklists, tasks

# code → (label, what to do)
RULES = {
    "Q01": ("Gecikme nedeni eksik", "Gecikme bildir ile neden, aksiyon ve takip tarihi girin"),
    "Q02": ("Takip tarihi geçti", "Güncelle ile yeni takip tarihini ve sıradaki adımı girin"),
    "Q03": ("Sonraki aksiyon / takip tarihi yok", "Güncelle ile sıradaki adımı ve takip tarihini girin"),
    "Q04": ("Sorumlu yok", "İşi bir kişiye atayın"),
    "Q05": ("Plan başlangıcı geçti, başlanmadı", "İşi başlatın ya da planı güncelleyin"),
    "Q06": ("Aktarım bulgusu", "İş kartındaki veri kalitesi notuna göre düzeltin"),
    "Q07": ("Olası mükerrer iş", "Aynı tanımlı işlerden fazla olanı iptal edin"),
    "Q08": ("Kapanış sonucu eksik", "Sonucu iş notlarına yazın"),
    "Q09": ("Uzun süredir güncellenmedi", "İşin durumunu güncelleyin"),
    "Q10": ("Kategori / makine eksik", "İşin kategorisini ve makinesini seçin"),
}
STALE_DAYS = 14                         # an open task not touched for this many calendar days


def findings(s: Session, who: dict, rows: list[dict] | None = None, *, details: bool = True) -> dict:
    """{checked, with_issue, completeness, validity, by_rule: {code: n}, items: [{code, label, hint, task_id, title,
    owner, department}]} over the tasks the user may see (proposals and cancelled tasks are not checked)."""
    if rows is None:
        rows = tasks.list_tasks(s, who, view="all", limit=10 ** 9)
    on = tasks.today()
    checked = [r for r in rows if r["status"] not in (tasks.PROPOSED, tasks.CANCELLED)]
    keys: dict[str, list[int]] = {}
    titles = [picklists.key(r["title"]) for r in checked]
    for r, title in zip(checked, titles):
        keys.setdefault(title, []).append(r["id"])
    bad = set()
    by_rule = dict.fromkeys(RULES, 0)
    items, filled, applicable = [], 0, 0

    def add(code: str, r: dict, detail: str = ""):
        bad.add(r["id"])
        by_rule[code] += 1
        if not details:
            return
        label, hint = RULES[code]
        items.append({"code": code, "label": label, "hint": hint, "detail": detail, "task_id": r["id"],
                      "title": r["title"], "owner": r["owner"], "department": r["department"]})

    for r, title in zip(checked, titles):
        is_open = r["status"] in tasks.OPEN
        working = r["status"] in (tasks.IN_PROGRESS, tasks.ON_HOLD, tasks.SUSPENDED)
        # required fields of the standard (§2): owner, deadline, category; for open work next action + follow-up;
        # for a closed task its result
        req = [bool(r["owner"]), bool(r["plan_end"]), bool(r["category"])]
        if working:
            req += [bool(r["next_action"]), bool(r["follow_up"])]
        if r["status"] in (tasks.DONE, tasks.WAITING):
            req.append(bool(r["result"]))
        applicable += len(req)
        filled += sum(req)
        if r["delay_missing"]:
            add("Q01", r, f"{r['late_days']} iş günü gecikme")
        if r["follow_up_late"]:
            add("Q02", r, f"takip {r['follow_up']:%d.%m.%Y}")
        elif working and (not r["next_action"] or not r["follow_up"]):
            add("Q03", r)
        if is_open and not r["owner"]:
            add("Q04", r)
        if r["status"] == tasks.PLANNED and r["plan_start"] and r["plan_start"] < on:
            add("Q05", r, f"plan başlangıcı {r['plan_start']:%d.%m.%Y}")
        if r["quality_note"]:
            add("Q06", r, r["quality_note"])
        twins = keys[title]
        if len(twins) > 1:
            add("Q07", r, ", ".join(f"#{x}" for x in twins if x != r["id"]) if details else "")
        if r["status"] in (tasks.DONE, tasks.WAITING) and not r["result"]:
            add("Q08", r)
        if is_open and r["updated_at"] and r["updated_at"].date() < on - timedelta(days=STALE_DAYS):
            add("Q09", r, f"son değişiklik {r['updated_at']:%d.%m.%Y}")
        if not r["category"]:
            add("Q10", r)
    return {"checked": len(checked), "with_issue": len(bad), "by_rule": by_rule,
            "labels": {k: v[0] for k, v in RULES.items()},
            "completeness": tasks.rate(filled, applicable), "validity": tasks.rate(len(checked) - len(bad),
                                                                                   len(checked)),
            "items": sorted(items, key=lambda x: (x["code"], x["task_id"])), "on": on}


def summary_line(q: dict) -> str:
    return f"{q['checked']} iş · {q['with_issue']} işte bulgu"
