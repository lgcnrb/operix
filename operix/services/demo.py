# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Invented sample data (`run.py --demo` into an EMPTY database): departments, users of every role and tasks in every
state, dated around today, written through the real services (so the history, the seals and the notifications are
exactly what real use would produce). Nothing here is real: names, tasks and places are made up."""
import random
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Task
from . import auth, departments, picklists, tasks

PASSWORD = "Demo1234"
USERS = [  # username, name, role, unit
    ("admin", "Sistem Yöneticisi", "ADMIN", None),
    ("yonetim", "Deniz Aksoy", "MANAGEMENT", None),
    ("bakim.mudur", "Ayşe Yılmaz", "DEPT_MANAGER", "Mekanik"),
    ("uretim.mudur", "Murat Demir", "DEPT_MANAGER", "Elektrik"),
    ("idari.mudur", "Elif Kaya", "DEPT_MANAGER", "Otomasyon"),
    ("isg.uzman", "Can Öztürk", "DEPT_MANAGER", "Yardımcı tesisler"),
    ("ali.k", "Ali Koç", "STAFF", "Mekanik"),
    ("zeynep.a", "Zeynep Arslan", "STAFF", "Mekanik"),
    ("emre.s", "Emre Şahin", "STAFF", "Elektrik"),
    ("selin.c", "Selin Çelik", "STAFF", "Elektrik"),
    ("burak.y", "Burak Yıldız", "STAFF", "Otomasyon"),
    ("merve.t", "Merve Tekin", "STAFF", "Yardımcı tesisler"),
]
TASKS = {  # unit of the maintenance team → [(title, category)]
    "Mekanik": [("Pres 2 hidrolik ünite periyodik bakımı", "Periyodik bakım"),
                ("Konveyör 3 rulman değişimi", "Arıza / onarım"),
                ("Kompresör hava kaçağı kontrolü", "Denetim / kontrol"),
                ("Fan motoru kaplin değişimi", "Arıza / onarım"),
                ("Kaynak robotu kalibrasyonu", "Periyodik bakım"),
                ("Pompa salmastra kontrolü", "Denetim / kontrol"),
                ("Yedek motor stok sayımı", "Denetim / kontrol"),
                ("Hat 1 yağlama planının güncellenmesi", "Proje")],
    "Elektrik": [("Pano termal kamera ölçümü", "Denetim / kontrol"),
                 ("Hat 2 aydınlatma armatürlerinin değişimi", "İyileştirme"),
                 ("Trafo bakım kontrolü", "Periyodik bakım"),
                 ("Motor koruma rölelerinin testi", "Denetim / kontrol"),
                 ("Kablo kanalı düzenleme", "Temizlik / düzen"),
                 ("Elektrikçi çapraz eğitim planı", "Eğitim")],
    "Otomasyon": [("PLC yedeklerinin alınması", "Periyodik bakım"),
                  ("Sensör değişimi — Hat 1 giriş", "Arıza / onarım"),
                  ("Operatör paneli yazılım güncellemesi", "İyileştirme"),
                  ("Kamera montajı — Hat 2 çıkış", "Kurulum / montaj"),
                  ("Enerji izleme sistemi kurulumu", "Proje")],
    "Yardımcı tesisler": [("Soğutma kulesi temizliği", "Temizlik / düzen"),
                          ("Yangın pompası testi", "İş güvenliği"),
                          ("Kazan dairesi periyodik kontrolü", "Periyodik bakım"),
                          ("Basınçlı hava hattı kaçak taraması", "Denetim / kontrol"),
                          ("Jeneratör yük testi", "Denetim / kontrol")],
}
# unit → its lines / areas (invented); a line in two units is shared by them
PLACES = {"Mekanik": ["Hat 1", "Hat 2", "Pres hattı", "Mekanik atölye"],
          "Elektrik": ["Hat 1", "Hat 2", "Trafo merkezi"],
          "Otomasyon": ["Hat 1", "Hat 2"],
          "Yardımcı tesisler": ["Kazan dairesi", "Pompa istasyonu"]}
# unit → its machines / equipment (invented codes)
MACHINES = {"Mekanik": ["Pres 2", "Konveyör 3", "Kompresör K-1", "Kaynak robotu R-2"],
            "Elektrik": ["Pano P-4", "Trafo T-1", "Aydınlatma hattı"],
            "Otomasyon": ["PLC-3", "Operatör paneli OP-1", "Kamera K-2"],
            "Yardımcı tesisler": ["Soğutma kulesi", "Yangın pompası", "Jeneratör G-1"]}
LATE_REASONS = [("G01", "Yedek parça stokta yoktu, sipariş verildi."), ("G03", "Tedarikçi teslimatı bir hafta kaydı."),
                ("G07", "Arıza işleri öne alındı, bu iş bekledi.")]
NOTES = ["Malzeme bekleniyor, tedarikçiden termin alındı.", "Yarısı tamamlandı, kalan kısım hafta sonu yapılacak.",
         "Ekiple görüşüldü, plan uygun.", "Ek iş çıktı; süre uzayabilir.", "Fotoğraflar eklendi."]


def seed_demo(s: Session, seed: int = 7) -> dict:
    """Fills an empty database. Returns {users, departments, tasks}."""
    if auth.user_count(s):
        raise ValueError("Örnek veri yalnız boş veritabanına yüklenir")
    rnd = random.Random(seed)
    today = date.today()
    users, depts = {}, {}
    admin = auth.create_user(s, "admin", "Sistem Yöneticisi", "ADMIN", PASSWORD, actor="sistem", web_access=True)
    s.flush()
    users["admin"] = admin
    for name in TASKS:
        depts[name] = departments.create(s, name, None, "sistem")
    for username, full, role, dept in USERS[1:]:
        users[username] = auth.create_user(s, username, full, role, PASSWORD, actor="sistem", web_access=True,
                                           department_id=depts.get(dept))
    s.flush()
    for username, _f, role, dept in USERS:
        if role == "DEPT_MANAGER":
            departments.update(s, depts[dept], dept, users[username].id, "sistem")
    me = {u: auth.user_dict(x) for u, x in users.items()}
    managers = {d: next(u for u, _f, r, dd in USERS if dd == d and r == "DEPT_MANAGER") for d in TASKS}
    staff = {d: [u for u, _f, r, dd in USERS if dd == d and r == "STAFF"] for d in TASKS}
    n, late = 0, []
    # (state, plan start offset, plan length) — around today, so every list has something
    plan = ["done_on_time", "done_late", "done_on_time", "overdue", "due_soon", "in_progress", "waiting", "planned",
            "cancelled", "done_on_time", "overdue_planned", "in_progress"]
    for dept, units in PLACES.items():
        for unit in units:
            picklists.canonical(s, picklists.PLACE, unit, depts[dept])
            picklists.link_place(s, unit, depts[dept], True, "sistem")
    for dept, items in TASKS.items():
        mgr = me[managers[dept]]
        people = staff[dept] or [managers[dept]]
        units = PLACES.get(dept, [])
        machines = MACHINES.get(dept, [])
        for i, (title, cat) in enumerate(items):
            state = plan[(i + len(dept)) % len(plan)]
            owner = me[people[i % len(people)]]
            length = rnd.randint(2, 12)
            if state.startswith("done"):
                start = today - timedelta(days=rnd.randint(20, 70))
            elif state in ("overdue", "overdue_planned"):
                start = today - timedelta(days=length + rnd.randint(2, 9))
            elif state == "due_soon":
                start = today - timedelta(days=length - rnd.randint(1, 2))
            elif state in ("in_progress", "waiting"):
                start = today - timedelta(days=rnd.randint(1, length))
            else:
                start = today + timedelta(days=rnd.randint(3, 20))
            end = start + timedelta(days=length)
            prio = rnd.choice(["LOW", "NORMAL", "NORMAL", "NORMAL", "HIGH", "CRITICAL"])
            tid = tasks.create_task(s, mgr, title=title, category=cat, department_id=depts[dept],
                                    place=units[i % len(units)] if units else "",
                                    machine=machines[i % len(machines)] if machines else "",
                                    needs_approval=prio != "LOW" or state == "waiting",
                                    owner_id=owner["id"], priority=prio, plan_start=start, plan_end=end,
                                    description=f"{title}. Kapsam ve yapılacaklar sorumluyla birlikte planlanmıştır.")
            n += 1
            if state in ("planned", "overdue_planned"):
                continue
            if state == "cancelled":
                tasks.cancel_task(s, mgr, tid, "Öncelik değişti, ihtiyaç kalmadı")
                continue
            began = min(today, start + timedelta(days=rnd.randint(0, 2)))
            tasks.start_task(s, owner, tid, began, late={"reason": "G07", "note": "Önceki iş uzadı, ertesi gün "
                                                                                   "başlanabildi"})
            if state == "overdue":                         # updated after its reason is recorded (see below)
                late.append((tid, owner, mgr))
            elif end >= today:                            # (a finished task was updated before its deadline)
                _progress(s, owner, tid, random.Random(tid), today)
            if state.startswith("done") or state == "waiting":
                finish = (end - timedelta(days=rnd.randint(0, 1)) if state == "done_on_time"
                          else end + timedelta(days=rnd.randint(2, 6)) if state == "done_late"
                          else min(today, end))
                finish = max(began, min(finish, today))
                code, why = rnd.choice(LATE_REASONS)
                st = tasks.complete_task(s, owner, tid, finish, "İş tamamlandı, kontrol edildi.",
                                    solution=rnd.choice(["PERMANENT", "PERMANENT", "TEMPORARY"]),
                                    delay={"reason": code, "note": why, "source_kind": "OUT" if code != "G07" else "IN"})
                if state.startswith("done") and st == tasks.WAITING:
                    tasks.approve_task(s, mgr, tid)
    _the_rest_of_the_flow(s, me, late, today)
    _spread_times(s, today)
    auth.audit(s, "sistem", "DEMO_SEED", f"{len(users)} kullanıcı · {len(depts)} birim · {n} iş")
    return {"users": len(users), "departments": len(depts), "tasks": n}


def _progress(s: Session, owner: dict, tid: int, rnd, today: date):
    tasks.set_progress(s, owner, tid, rnd.choice([20, 40, 50, 60, 80]), rnd.choice(NOTES),
                       next_action=rnd.choice(["Parça montajı ve test", "Servis firmasıyla görüşme",
                                               "Son kontrol ve temizlik"]),
                       follow_up=today + timedelta(days=rnd.randint(1, 4)))


def _the_rest_of_the_flow(s: Session, me: dict, late: list, today: date):
    """What a real week also has: delay records (one overdue task is left without a reason, as it happens), a task on
    hold, a staff member's own proposal waiting for plan approval and a deadline request."""
    for i, (tid, owner, _mgr) in enumerate(late):
        if i % 2 == 0:
            code, why = LATE_REASONS[i % len(LATE_REASONS)]
            tasks.add_delay(s, owner, tid, code, why, action="Parça gelince montaj yapılacak",
                            follow_up=today + timedelta(days=2), source_kind="OUT", source="Tedarikçi",
                            impact="Hat 1 planlı duruşa kaydı")
            _progress(s, owner, tid, random.Random(tid), today)
        elif i == 1:
            tasks.request_change(s, owner, tid, "DUE", (today + timedelta(days=7)).isoformat(),
                                 "Servis firması gelecek hafta gelebiliyor")
    going = s.scalar(select(Task.id).where(Task.status == tasks.IN_PROGRESS, Task.owner_id == me["zeynep.a"]["id"]))
    if going:
        tasks.hold_task(s, me["zeynep.a"], going, "Yedek parça bekleniyor", "Tedarikçi",
                        today + timedelta(days=3))
    from . import risks                          # risks, actions, a decision and dependencies (all invented)
    mgr = me["bakim.mudur"]
    mek = list(s.scalars(select(Task.id).where(Task.status.in_(tasks.ACTIVE), Task.department_id == s.scalar(
        select(Task.department_id).where(Task.created_by == "bakim.mudur").limit(1))).order_by(Task.id)))
    if len(mek) >= 3:
        r = risks.add_risk(s, mgr, mek[0], "Yedek parça tedarikinde gecikme", "SUPPLY", 4, 4,
                           "Tek tedarikçi var, son iki siparişte teslim kaydı.", prevention="İkinci tedarikçiden teklif",
                           fallback="Eski parça revize edilerek kullanılır", follow_up=today + timedelta(days=3))
        risks.add_action(s, mgr, mek[0], "İkinci tedarikçiden teklif al", me["ali.k"]["id"],
                         today + timedelta(days=2), risk_id=r)
        risks.add_risk(s, mgr, mek[1], "Planlı duruşta aksama", "PRODUCTION", 3, 4, "Duruş tarihi kesinleşmedi.")
        risks.add_action(s, mgr, mek[1], "Duruş tarihini üretimle teyit et", me["bakim.mudur"]["id"],
                         today - timedelta(days=1))
        risks.ask_decision(s, mgr, mek[0], "Revizyon mu, yeni parça mı?", "Bakım müdürü",
                           today + timedelta(days=4))
        risks.link(s, mgr, mek[0], mek[1])
        risks.link(s, mgr, mek[1], mek[2], "SS", 1)
    tasks.create_task(s, me["ali.k"], title="Atölye takım dolabının düzenlenmesi", category="Temizlik / düzen",
                      plan_start=today + timedelta(days=1), plan_end=today + timedelta(days=6), priority="LOW",
                      description="Takımların yerlerinin işaretlenmesi ve eksiklerin listelenmesi.")


def _spread_times(s: Session, today: date):
    """The records were written just now; the 'last change' times are moved to the task's own dates so the dashboard's
    weekly flow and 'latest changes' look like real use. Task history is append-only and sealed: it keeps its
    real write time (only the task row is adjusted)."""
    for t in s.scalars(select(Task)):
        last = t.actual_end or t.actual_start or t.plan_start or today
        t.created_at = datetime.combine((t.plan_start or today) - timedelta(days=3), datetime.min.time()) \
            + timedelta(hours=9)
        t.updated_at = min(datetime.now(), datetime.combine(last, datetime.min.time()) + timedelta(hours=15))
        if t.approved_at and t.actual_end:           # approved a day or two after the work ended, as it happens
            t.approved_at = min(datetime.now(), datetime.combine(t.actual_end + timedelta(days=t.id % 3),
                                                                 datetime.min.time()) + timedelta(hours=16))
    s.flush()
