# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Preventive management (the standard's §9–§11, stage 3): risks, corrective / preventive actions (CAPA), management
decisions, dependencies between tasks with the critical path, and early warnings.

Rules
  - Risk level comes from the qualitative matrix (§9.1, never a score): probability 1…5 × impact 1…5 → Düşük, Orta,
    Yüksek, Kritik. A risk is never deleted: controlled, occurred (it became a problem) or closed, with its history.
  - An action is done by its owner (or a manager of the task) and verified by a manager; cancelled with a reason.
  - A decision is asked by whoever works on the task and decided by its manager.
  - Dependencies: FS (default), SS, FF, SF with a lag in work days; no task depends on itself, no cycle; removing one
    is written to the history. The critical path (CPM) runs over the open tasks in work days: forward and backward
    pass, total float = late start − early start; zero float is critical, negative float means the deadline cannot
    be met as planned. A plan is never moved silently.
  - Early warnings (§9.2) are signals, not predictions of a delay.
Every change goes to the task's history (TaskLog) in the same transaction."""
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Task, TaskAction, TaskDecision, TaskLink, TaskRisk, User
from . import tasks
from .tasks import TaskError

CATEGORIES = {"ISG": "İSG", "PRODUCTION": "Üretim", "EQUIPMENT": "Ekipman", "QUALITY": "Kalite", "DEADLINE": "Termin",
              "SUPPLY": "Tedarik", "STAFF": "Personel / yetkinlik", "COST": "Maliyet", "DATA": "Veri güvenliği",
              "DEPENDENCY": "Bağımlılık"}
PROBABILITY = {1: "Çok düşük", 2: "Düşük", 3: "Orta", 4: "Yüksek", 5: "Çok yüksek"}
IMPACT = {1: "Çok az", 2: "Az", 3: "Orta", 4: "Ciddi", 5: "Çok ciddi"}
# §9.1: rows = probability 5 … 1, columns = impact 1 … 5
_MATRIX = {5: ["Orta", "Yüksek", "Kritik", "Kritik", "Kritik"],
           4: ["Düşük", "Orta", "Yüksek", "Kritik", "Kritik"],
           3: ["Düşük", "Orta", "Orta", "Yüksek", "Kritik"],
           2: ["Düşük", "Düşük", "Orta", "Orta", "Yüksek"],
           1: ["Düşük", "Düşük", "Düşük", "Orta", "Yüksek"]}
LEVEL_ORDER = {"Kritik": 0, "Yüksek": 1, "Orta": 2, "Düşük": 3}
LEVEL_TONE = {"Kritik": "danger", "Yüksek": "warning", "Orta": "primary", "Düşük": "success"}
RISK_STATUS = {"OPEN": "Açık", "CONTROLLED": "Kontrol altında", "OCCURRED": "Gerçekleşti", "CLOSED": "Kapatıldı"}
ACTION_STATUS = {"OPEN": "Açık", "DONE": "Yapıldı", "VERIFIED": "Doğrulandı", "CANCELLED": "İptal"}
LINK_KINDS = {"FS": "Bitiş → başlangıç", "SS": "Başlangıç → başlangıç", "FF": "Bitiş → bitiş",
              "SF": "Başlangıç → bitiş"}


def level(probability: int | None, impact: int | None) -> str | None:
    if not probability or not impact:
        return None
    return _MATRIX[max(1, min(5, int(probability)))][max(1, min(5, int(impact))) - 1]


def _scale(v, what: str) -> int:
    try:
        v = int(v)
    except (TypeError, ValueError):
        raise TaskError(f"{what} seçin") from None
    if not 1 <= v <= 5:
        raise TaskError(f"{what} seçin")
    return v


def _text(v, n: int) -> str:
    return " ".join(str(v or "").split())[:n]


def _task(s: Session, who: dict, task_id: int, work: bool = True):
    u = tasks.actor(s, who)
    t = tasks._get(s, u, task_id)
    if work and not tasks.works(u, t):
        raise TaskError("Bu işte değişiklik yetkiniz yok")
    return u, t


def _user_id(s: Session, uid) -> int | None:
    if uid in (None, ""):
        return None
    x = s.get(User, int(uid))
    if x is None or not x.active:
        raise TaskError("Seçilen kişi bulunamadı veya pasif")
    return x.id


# ---------------------------------------------------------------- risks
def add_risk(s: Session, who: dict, task_id: int, title: str, category: str, probability, impact,
             rationale: str = "", owner_id=None, prevention: str = "", fallback: str = "", due: date | None = None,
             follow_up: date | None = None) -> int:
    u, t = _task(s, who, task_id)
    title = _text(title, 200)
    if len(title) < 3:
        raise TaskError("Riskin tanımını yazın")
    if category not in CATEGORIES:
        raise TaskError("Risk kategorisini seçin")
    r = TaskRisk(task_id=t.id, username=u.username, title=title, category=category,
                 probability=_scale(probability, "Olasılık"), impact=_scale(impact, "Etki"),
                 rationale=(rationale or "").strip()[:4000], owner_id=_user_id(s, owner_id) or t.owner_id,
                 prevention=_text(prevention, 200), fallback=_text(fallback, 200), due=due, follow_up=follow_up,
                 updated_at=datetime.now())
    s.add(r)
    s.flush()
    tasks._log_change(s, t, u, "risk", "", f"{title} · {level(r.probability, r.impact)}")
    if level(r.probability, r.impact) == "Kritik":          # a critical risk: the manager learns it at once (§14)
        for m in tasks._managers_of(s, t):
            if m != u.id:
                tasks.notify(s, m, t, "RISK", f"#{t.id} {t.title} · kritik risk: {title}", f"risk|{r.id}")
    return r.id


def update_risk(s: Session, who: dict, risk_id: int, *, status: str | None = None, probability=None, impact=None,
                residual_probability=None, residual_impact=None, prevention: str | None = None,
                follow_up: date | None | str = "", note: str = ""):
    r = s.get(TaskRisk, risk_id)
    if r is None:
        raise TaskError("Risk bulunamadı")
    u, t = _task(s, who, r.task_id)
    old = f"{RISK_STATUS[r.status]} · {level(r.probability, r.impact)}"
    if status is not None:
        if status not in RISK_STATUS:
            raise TaskError("Geçersiz risk durumu")
        if status in ("OCCURRED", "CLOSED") and len((note or "").strip()) < 3:
            raise TaskError("Ne olduğunu kısaca yazın")
        r.status = status
    if probability is not None:
        r.probability = _scale(probability, "Olasılık")
    if impact is not None:
        r.impact = _scale(impact, "Etki")
    if residual_probability is not None and residual_impact is not None:
        r.residual_probability = _scale(residual_probability, "Kalan olasılık")
        r.residual_impact = _scale(residual_impact, "Kalan etki")
    if prevention is not None:
        r.prevention = _text(prevention, 200)
    if follow_up != "":
        r.follow_up = follow_up
    r.updated_at = datetime.now()
    tasks._log_change(s, t, u, "risk", old, f"{RISK_STATUS[r.status]} · {level(r.probability, r.impact)}"
                      + (f" · {note.strip()}" if note.strip() else ""))


def _risk_dict(r: TaskRisk, users: dict) -> dict:
    lv = level(r.probability, r.impact)
    rl = level(r.residual_probability, r.residual_impact)
    return {"id": r.id, "task_id": r.task_id, "ts": r.ts, "username": r.username, "title": r.title,
            "category": r.category, "category_label": CATEGORIES.get(r.category, r.category),
            "probability": r.probability, "impact": r.impact, "probability_label": PROBABILITY.get(r.probability, ""),
            "impact_label": IMPACT.get(r.impact, ""), "level": lv, "tone": LEVEL_TONE.get(lv, "muted"),
            "residual": rl, "rationale": r.rationale, "owner_id": r.owner_id, "owner": users.get(r.owner_id, ""),
            "prevention": r.prevention, "fallback": r.fallback, "due": r.due, "follow_up": r.follow_up,
            "status": r.status, "status_label": RISK_STATUS.get(r.status, r.status),
            "no_action": r.status in ("OPEN", "CONTROLLED") and not r.prevention}


# ---------------------------------------------------------------- actions
def add_action(s: Session, who: dict, task_id: int, text: str, owner_id=None, due: date | None = None,
               risk_id: int | None = None) -> int:
    u, t = _task(s, who, task_id)
    text = _text(text, 200)
    if len(text) < 3:
        raise TaskError("Aksiyonu yazın")
    if due is None:
        raise TaskError("Aksiyonun terminini girin")
    if risk_id:
        r = s.get(TaskRisk, int(risk_id))
        if r is None or r.task_id != t.id:
            raise TaskError("Risk bu işe ait değil")
    a = TaskAction(task_id=t.id, risk_id=int(risk_id) if risk_id else None, username=u.username, text=text,
                   owner_id=_user_id(s, owner_id) or t.owner_id, due=due)
    s.add(a)
    s.flush()
    tasks._log_change(s, t, u, "action", "", f"{text} · {tasks._txt(due)}")
    if a.owner_id and a.owner_id != u.id:
        tasks.notify(s, a.owner_id, t, "ACTION", f"#{t.id} {t.title} · aksiyon: {text} · termin {tasks._txt(due)}",
                     f"action|{a.id}")
    return a.id


def set_action(s: Session, who: dict, action_id: int, status: str, note: str = ""):
    """DONE by its owner or a manager of the task; VERIFIED only by a manager; CANCELLED by a manager with a reason."""
    a = s.get(TaskAction, action_id)
    if a is None:
        raise TaskError("Aksiyon bulunamadı")
    u, t = _task(s, who, a.task_id, work=False)
    manager = tasks.manages(u, t)
    if status == "DONE":
        if not (manager or a.owner_id == u.id or tasks.works(u, t)):
            raise TaskError("Bu aksiyonu yalnız sorumlusu veya işin yöneticisi tamamlayabilir")
        if a.status != "OPEN":
            raise TaskError("Yalnız açık aksiyon tamamlanır")
        a.status, a.done_at, a.done_note = "DONE", datetime.now(), _text(note, 200)
    elif status == "VERIFIED":
        if not manager:
            raise TaskError("Aksiyonu yalnız işin yöneticisi doğrular")
        if a.status != "DONE":
            raise TaskError("Önce aksiyonun yapıldığı bildirilmeli")
        a.status, a.verified_by, a.verified_at = "VERIFIED", u.username, datetime.now()
    elif status == "CANCELLED":
        if not manager:
            raise TaskError("Aksiyonu yalnız işin yöneticisi iptal eder")
        if len((note or "").strip()) < 3:
            raise TaskError("İptal nedenini yazın")
        a.status, a.done_note = "CANCELLED", _text(note, 200)
    else:
        raise TaskError("Geçersiz aksiyon durumu")
    tasks._log_change(s, t, u, "action", a.text, ACTION_STATUS[status] + (f" · {note.strip()}" if note.strip() else ""))


def _action_dict(a: TaskAction, users: dict, on: date) -> dict:
    return {"id": a.id, "task_id": a.task_id, "risk_id": a.risk_id, "ts": a.ts, "username": a.username,
            "text": a.text, "owner_id": a.owner_id, "owner": users.get(a.owner_id, ""), "due": a.due,
            "status": a.status, "status_label": ACTION_STATUS.get(a.status, a.status), "done_at": a.done_at,
            "done_note": a.done_note, "verified_by": a.verified_by, "verified_at": a.verified_at,
            "late": bool(a.status == "OPEN" and a.due and a.due < on)}


# ---------------------------------------------------------------- decisions
def ask_decision(s: Session, who: dict, task_id: int, question: str, authority: str = "",
                 target: date | None = None) -> int:
    u, t = _task(s, who, task_id)
    question = _text(question, 200)
    if len(question) < 3:
        raise TaskError("Beklenen kararı yazın")
    d = TaskDecision(task_id=t.id, username=u.username, question=question, authority=_text(authority, 120),
                     target=target)
    s.add(d)
    s.flush()
    tasks._log_change(s, t, u, "decision_ask", "", question)
    for m in tasks._managers_of(s, t):
        if m != u.id:
            tasks.notify(s, m, t, "DECISION", f"#{t.id} {t.title} · karar bekleniyor: {question}", f"dec|{d.id}")
    return d.id


def decide(s: Session, who: dict, decision_id: int, decision: str):
    d = s.get(TaskDecision, decision_id)
    if d is None:
        raise TaskError("Karar kaydı bulunamadı")
    u, t = _task(s, who, d.task_id, work=False)
    if not tasks.manages(u, t):
        raise TaskError("Bu kararı yalnız işin yöneticisi kaydedebilir")
    if d.status != "OPEN":
        raise TaskError("Bu karar zaten verilmiş")
    decision = (decision or "").strip()
    if len(decision) < 3:
        raise TaskError("Verilen kararı yazın")
    d.status, d.decision, d.decided_by, d.decided_at = "DECIDED", decision[:4000], u.username, datetime.now()
    tasks._log_change(s, t, u, "decision", d.question, decision[:200])


def _decision_dict(d: TaskDecision, on: date) -> dict:
    return {"id": d.id, "task_id": d.task_id, "ts": d.ts, "username": d.username, "question": d.question,
            "authority": d.authority, "target": d.target, "status": d.status, "decision": d.decision,
            "decided_by": d.decided_by, "decided_at": d.decided_at,
            "late": bool(d.status == "OPEN" and d.target and d.target < on)}


# ---------------------------------------------------------------- dependencies
def _graph(s: Session) -> dict[int, set[int]]:
    g: dict[int, set[int]] = {}
    for a, b in s.execute(select(TaskLink.before_id, TaskLink.after_id)).all():
        g.setdefault(a, set()).add(b)
    return g


def _reaches(g: dict[int, set[int]], start: int, goal: int) -> bool:
    seen, todo = set(), [start]
    while todo:
        x = todo.pop()
        if x == goal:
            return True
        if x in seen:
            continue
        seen.add(x)
        todo.extend(g.get(x, ()))
    return False


def link(s: Session, who: dict, before_id: int, after_id: int, kind: str = "FS", lag: int = 0) -> int:
    """`after` depends on `before`. Only a manager of the later task links it; a cycle is refused."""
    u = tasks.actor(s, who)
    before, after = tasks._get(s, u, int(before_id)), tasks._get(s, u, int(after_id))
    if not tasks.manages(u, after):
        raise TaskError("Bağımlılığı yalnız işin yöneticisi ekleyebilir")
    if before.id == after.id:
        raise TaskError("Bir iş kendisine bağlanamaz")
    if kind not in LINK_KINDS:
        raise TaskError("Geçersiz bağımlılık türü")
    if s.scalar(select(TaskLink.id).where(TaskLink.before_id == before.id, TaskLink.after_id == after.id)):
        raise TaskError("Bu bağımlılık zaten var")
    if _reaches(_graph(s), after.id, before.id):
        raise TaskError("Bu bağımlılık bir döngü oluşturur (işler birbirini bekler); eklenmedi")
    try:
        lag = int(lag or 0)
    except ValueError:
        raise TaskError("Gecikme / örtüşme iş günü olarak yazılmalı") from None
    x = TaskLink(before_id=before.id, after_id=after.id, kind=kind, lag=max(-60, min(120, lag)), username=u.username)
    s.add(x)
    s.flush()
    tasks._log_change(s, after, u, "link", "", f"#{before.id} {before.title} · {LINK_KINDS[kind]}"
                      + (f" · {x.lag:+d} iş günü" if x.lag else ""))
    return x.id


def unlink(s: Session, who: dict, link_id: int):
    x = s.get(TaskLink, link_id)
    if x is None:
        raise TaskError("Bağımlılık bulunamadı")
    u = tasks.actor(s, who)
    after = tasks._get(s, u, x.after_id)
    if not tasks.manages(u, after):
        raise TaskError("Bağımlılığı yalnız işin yöneticisi kaldırabilir")
    before = s.get(Task, x.before_id)
    tasks._log_change(s, after, u, "unlink", f"#{x.before_id} {before.title if before else ''}", "kaldırıldı")
    s.delete(x)


def critical_path(s: Session, who: dict) -> dict:
    """CPM over the open tasks the user may see that take part in a dependency (work days, from today).
    {rows: [{id, title, es, ef, ls, lf, float, critical, end_date, deadline, late}], end, cycle: False}"""
    rows = {r["id"]: r for r in tasks.list_tasks(s, who, view="open", limit=10 ** 9)}
    links = [x for x in s.scalars(select(TaskLink)) if x.before_id in rows and x.after_id in rows]
    ids = sorted({x.before_id for x in links} | {x.after_id for x in links})
    if not ids:
        return {"rows": [], "end": None}
    v = tasks.View(s)
    on = v.on
    dur, earliest = {}, {}
    for i in ids:                                   # what is left of each task, in work days (at least 1)
        r = rows[i]
        start = max(on, r["plan_start"] or on)
        earliest[i] = v.cal.between(on, start)      # not before its planned start
        dur[i] = max(1, (v.cal.between(start, r["plan_end"]) or 0) + 1) if r["plan_end"] else 1
    preds: dict[int, list[TaskLink]] = {i: [] for i in ids}
    succs: dict[int, list[TaskLink]] = {i: [] for i in ids}
    for x in links:
        preds[x.after_id].append(x)
        succs[x.before_id].append(x)
    order, indeg = [], {i: len(preds[i]) for i in ids}
    todo = [i for i in ids if indeg[i] == 0]
    while todo:                                     # topological order (links are kept acyclic)
        i = todo.pop()
        order.append(i)
        for x in succs[i]:
            indeg[x.after_id] -= 1
            if indeg[x.after_id] == 0:
                todo.append(x.after_id)
    es, ef = {}, {}
    for i in order:                                 # forward pass
        start = earliest[i]
        for x in preds[i]:
            if x.kind == "FS":
                start = max(start, ef[x.before_id] + x.lag)
            elif x.kind == "SS":
                start = max(start, es[x.before_id] + x.lag)
            elif x.kind == "FF":
                start = max(start, ef[x.before_id] + x.lag - dur[i])
            else:                                   # SF
                start = max(start, es[x.before_id] + x.lag - dur[i])
        es[i], ef[i] = start, start + dur[i]
    end = max(ef.values())
    ls, lf = {}, {}
    for i in reversed(order):                       # backward pass
        finish = end
        for x in succs[i]:
            j = x.after_id
            if x.kind == "FS":
                finish = min(finish, ls[j] - x.lag)
            elif x.kind == "SS":
                finish = min(finish, ls[j] - x.lag + dur[i])
            elif x.kind == "FF":
                finish = min(finish, lf[j] - x.lag)
            else:
                finish = min(finish, lf[j] - x.lag + dur[i])
        lf[i], ls[i] = finish, finish - dur[i]
    out = []
    for i in order:
        r = rows[i]
        finish_date = v.cal.add(on, max(0, ef[i] - 1)) if ef[i] else on
        out.append({"id": i, "title": r["title"], "owner": r["owner"], "es": es[i], "ef": ef[i], "ls": ls[i],
                    "lf": lf[i], "float": ls[i] - es[i], "critical": ls[i] - es[i] <= 0, "end_date": finish_date,
                    "deadline": r["plan_end"], "late": bool(r["plan_end"] and finish_date > r["plan_end"])})
    out.sort(key=lambda x: (x["es"], x["id"]))
    return {"rows": out, "end": v.cal.add(on, max(0, end - 1))}


def _links_of(s: Session, task_id: int, users_titles: dict) -> tuple[list, list]:
    pre = [x for x in s.scalars(select(TaskLink).where(TaskLink.after_id == task_id))]
    suc = [x for x in s.scalars(select(TaskLink).where(TaskLink.before_id == task_id))]
    fmt_ = lambda x, other: {"id": x.id, "task_id": other, "title": users_titles.get(other, ""), "kind": x.kind,
                             "kind_label": LINK_KINDS.get(x.kind, x.kind), "lag": x.lag}
    return [fmt_(x, x.before_id) for x in pre], [fmt_(x, x.after_id) for x in suc]


# ---------------------------------------------------------------- reading
def task_data(s: Session, who: dict, task_id: int) -> dict:
    """Risks, actions, decisions and dependencies of one task (the card's 'Risk ve aksiyon' tab)."""
    u = tasks.actor(s, who)
    t = tasks._get(s, u, task_id)
    v = tasks.View(s)
    titles = dict(s.execute(select(Task.id, Task.title)).all())
    pre, suc = _links_of(s, t.id, titles)
    done = {r.id: r.status for r in s.scalars(select(Task).where(Task.id.in_([p["task_id"] for p in pre])))} if pre else {}
    for p in pre:
        p["status"] = done.get(p["task_id"], "")
        p["blocking"] = p["status"] not in (tasks.DONE, tasks.CANCELLED) and p["kind"] in ("FS", "FF")
    return {"risks": [_risk_dict(r, v.users) for r in s.scalars(select(TaskRisk).where(TaskRisk.task_id == t.id)
                                                                 .order_by(TaskRisk.id.desc()))],
            "actions": [_action_dict(a, v.users, v.on) for a in s.scalars(select(TaskAction).where(
                TaskAction.task_id == t.id).order_by(TaskAction.id.desc()))],
            "decisions": [_decision_dict(d, v.on) for d in s.scalars(select(TaskDecision).where(
                TaskDecision.task_id == t.id).order_by(TaskDecision.id.desc()))],
            "before": pre, "after": suc, "can": {"work": tasks.works(u, t), "manage": tasks.manages(u, t)}}


def overview(s: Session, who: dict) -> dict:
    """The 'Risk ve aksiyon' page: the risk matrix of the open risks, the open risks, the open actions, the pending
    decisions, the early warnings and the critical path — over the tasks the user may see."""
    rows = {r["id"]: r for r in tasks.list_tasks(s, who, view="all", limit=10 ** 9)}
    v = tasks.View(s)
    ids = [i for i, r in rows.items() if r["status"] != tasks.CANCELLED]   # a cancelled task's risks ended with it
    risks = [_risk_dict(r, v.users) for r in s.scalars(select(TaskRisk).where(TaskRisk.task_id.in_(ids)))] if ids else []
    for r in risks:
        r["task_title"] = rows[r["task_id"]]["title"]
    live = [r for r in risks if r["status"] in ("OPEN", "CONTROLLED")]
    matrix = [[sum(1 for r in live if r["probability"] == p and r["impact"] == i) for i in range(1, 6)]
              for p in range(5, 0, -1)]
    actions = [_action_dict(a, v.users, v.on) for a in s.scalars(select(TaskAction).where(
        TaskAction.task_id.in_(ids), TaskAction.status.in_(("OPEN", "DONE"))))] if ids else []
    for a in actions:
        a["task_title"] = rows[a["task_id"]]["title"]
    decisions = [_decision_dict(d, v.on) for d in s.scalars(select(TaskDecision).where(
        TaskDecision.task_id.in_(ids), TaskDecision.status == "OPEN"))] if ids else []
    for d in decisions:
        d["task_title"] = rows[d["task_id"]]["title"]
    warn = warnings(s, who, list(rows.values()), v)
    cp = critical_path(s, who)
    live.sort(key=lambda r: (LEVEL_ORDER.get(r["level"], 9), r["follow_up"] or date.max))
    actions.sort(key=lambda a: (not a["late"], a["status"] != "OPEN", a["due"] or date.max))
    decisions.sort(key=lambda d: (not d["late"], d["target"] or date.max))
    return {"matrix": matrix, "probability": PROBABILITY, "impact": IMPACT,
            "levels": [[level(p, i) for i in range(1, 6)] for p in range(5, 0, -1)],
            "risks": live, "occurred": [r for r in risks if r["status"] == "OCCURRED"], "actions": actions,
            "decisions": decisions, "warnings": warn, "critical": cp,
            "counts": {"risks": len(live), "critical": sum(r["level"] == "Kritik" for r in live),
                       "no_action": sum(r["no_action"] for r in live),
                       "actions_late": sum(a["late"] for a in actions),
                       "decisions": len(decisions), "warnings": len(warn),
                       "critical_path": sum(r["critical"] for r in cp["rows"])}}


def warnings(s: Session, who: dict, rows: list[dict] | None = None, v=None) -> list[dict]:
    """Early warning signals (§9.2) over the open tasks: plan start passed and not started; deadline near with an
    open action; follow-up passed; deadline revised twice or more; a critical task waiting or not started; a
    predecessor not finished while the start comes; several deadlines of one person in the same few days."""
    v = v or tasks.View(s)
    rows = rows if rows is not None else tasks.list_tasks(s, who, view="all", limit=10 ** 9)
    on = v.on
    open_rows = [r for r in rows if r["status"] in tasks.ACTIVE]
    ids = [r["id"] for r in open_rows]
    open_actions = set(s.scalars(select(TaskAction.task_id).where(TaskAction.task_id.in_(ids),
                                                                  TaskAction.status == "OPEN"))) if ids else set()
    revisions: dict[int, int] = {}
    from ..models import TaskLog
    if ids:
        for tid in s.scalars(select(TaskLog.task_id).where(TaskLog.task_id.in_(ids), TaskLog.field == "plan_end")):
            revisions[tid] = revisions.get(tid, 0) + 1
    blocked = {}
    if ids:
        for x in s.scalars(select(TaskLink).where(TaskLink.after_id.in_(ids), TaskLink.kind.in_(("FS", "SS")))):
            pre = s.get(Task, x.before_id)
            if pre is not None and pre.status not in (tasks.DONE, tasks.CANCELLED):
                blocked.setdefault(x.after_id, []).append(pre.id)
    out = []

    def add(r, code, text):
        out.append({"task_id": r["id"], "title": r["title"], "owner": r["owner"], "code": code, "text": text})

    per_owner: dict[str, list] = {}
    for r in open_rows:
        if r["status"] == tasks.PLANNED and r["plan_start"] and r["plan_start"] < on:
            add(r, "W1", f"Plan başlangıcı ({r['plan_start']:%d.%m.%Y}) geçti, başlanmadı")
        if r["due_soon"] and r["id"] in open_actions:
            add(r, "W2", "Termin yaklaştı ve açık aksiyon var")
        if r["follow_up_late"]:
            add(r, "W3", f"Takip tarihi ({r['follow_up']:%d.%m.%Y}) geçti")
        if revisions.get(r["id"], 0) >= 2:
            add(r, "W4", f"Termin {revisions[r['id']]} kez revize edildi")
        if r["priority"] == "CRITICAL" and r["status"] in (tasks.PLANNED, tasks.ON_HOLD, tasks.SUSPENDED):
            add(r, "W5", "Kritik iş bekliyor veya başlamadı")
        if r["id"] in blocked and r["plan_start"] and r["plan_start"] <= on + timedelta(days=3):
            add(r, "W6", "Ön koşul işi bitmedi: " + ", ".join(f"#{x}" for x in blocked[r["id"]]))
        if r["owner"] and r["plan_end"] and on <= r["plan_end"] <= on + timedelta(days=7):
            per_owner.setdefault(r["owner"], []).append(r)
    for owner, items in per_owner.items():
        if len(items) >= 3:
            for r in items:
                add(r, "W7", f"{owner}: önümüzdeki 7 günde {len(items)} termin")
    return sorted(out, key=lambda x: (x["code"], x["task_id"]))


# ---------------------------------------------------------------- reminders (called by tasks.reminders)
def reminders(s: Session, on: date | None = None) -> int:
    """Overdue actions → their owner; a decision past its target date → the task's managers. Once per date."""
    on = on or tasks.today()
    n = 0
    for a in s.scalars(select(TaskAction).where(TaskAction.status == "OPEN", TaskAction.due < on)):
        t = s.get(Task, a.task_id)
        if t is not None and t.status not in tasks.CLOSED:
            n += tasks.notify(s, a.owner_id, t, "ACTION_LATE", f"#{t.id} {t.title} · aksiyon gecikti: {a.text}",
                              f"actlate|{a.id}|{a.due}")
    for d in s.scalars(select(TaskDecision).where(TaskDecision.status == "OPEN", TaskDecision.target < on)):
        t = s.get(Task, d.task_id)
        if t is not None and t.status != tasks.CANCELLED:
            for m in tasks._managers_of(s, t):
                n += tasks.notify(s, m, t, "DECISION", f"#{t.id} {t.title} · karar gecikti: {d.question}",
                                  f"declate|{d.id}|{d.target}")
    return n
