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
USERS = [  # username, name, role, department
    ("admin", "Sistem Yöneticisi", "ADMIN", None),
    ("yonetim", "Deniz Aksoy", "MANAGEMENT", None),
    ("bakim.mudur", "Ayşe Yılmaz", "DEPT_MANAGER", "Bakım"),
    ("uretim.mudur", "Murat Demir", "DEPT_MANAGER", "Üretim"),
    ("idari.mudur", "Elif Kaya", "DEPT_MANAGER", "İdari İşler"),
    ("isg.uzman", "Can Öztürk", "DEPT_MANAGER", "İş Güvenliği"),
    ("ali.k", "Ali Koç", "STAFF", "Bakım"),
    ("zeynep.a", "Zeynep Arslan", "STAFF", "Bakım"),
    ("emre.s", "Emre Şahin", "STAFF", "Üretim"),
    ("selin.c", "Selin Çelik", "STAFF", "Üretim"),
    ("burak.y", "Burak Yıldız", "STAFF", "İdari İşler"),
    ("merve.t", "Merve Tekin", "STAFF", "İş Güvenliği"),
]
TASKS = {  # department → [(title, category)]
    "Bakım": [("Pres 2 hidrolik ünite periyodik bakımı", "Periyodik bakım"),
              ("Konveyör 3 rulman değişimi", "Arıza / onarım"),
              ("Kompresör hava kaçağı kontrolü", "Denetim / kontrol"),
              ("Kamera montajı — giriş kapısı", "Kurulum / montaj"),
              ("Kaynak robotu kalibrasyonu", "Periyodik bakım"),
              ("Pano termal kamera ölçümü", "Denetim / kontrol"),
              ("Yedek motor stok sayımı", "Denetim / kontrol"),
              ("Hat 1 enerji izleme sistemi kurulumu", "Proje")],
    "Üretim": [("Hat 2 kalıp değişim süresi iyileştirme", "İyileştirme"),
               ("Yeni ürün deneme üretimi", "Proje"),
               ("Vardiya devir formunun düzenlenmesi", "İdari iş"),
               ("Hat 1 5S denetimi", "Temizlik / düzen"),
               ("Fire oranı analiz raporu", "İyileştirme"),
               ("Operatör çapraz eğitim planı", "Eğitim")],
    "İdari İşler": [("Depo düzenleme", "Temizlik / düzen"),
                    ("Servis güzergâhı güncellemesi", "İdari iş"),
                    ("Yemekhane tedarikçi değerlendirmesi", "Satın alma"),
                    ("Toplantı salonu projeksiyon değişimi", "Satın alma"),
                    ("Personel kartlarının yenilenmesi", "İdari iş")],
    "İş Güvenliği": [("KKD eğitim organizasyonu", "Eğitim"),
                     ("Yangın tüpü dolum kontrolü", "İş güvenliği"),
                     ("Acil durum tatbikatı", "İş güvenliği"),
                     ("Risk analizi güncellemesi", "İş güvenliği"),
                     ("Forklift operatör belgeleri kontrolü", "Denetim / kontrol")],
}
# department → its units / lines (invented); a unit in two departments is shared by them (maintenance and production
# both work on the lines)
PLACES = {"Bakım": ["Hat 1", "Hat 2", "Pres hattı", "Mekanik atölye", "Elektrik atölye", "Yardımcı tesisler"],
          "Üretim": ["Hat 1", "Hat 2", "Pres hattı", "Montaj"],
          "İdari İşler": ["Ofis binası", "Yemekhane"]}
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
    n = 0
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
            prio = rnd.choice(["NORMAL", "NORMAL", "NORMAL", "HIGH", "CRITICAL"])
            tid = tasks.create_task(s, mgr, title=title, category=cat, department_id=depts[dept],
                                    place=units[i % len(units)] if units else "",
                                    owner_id=owner["id"], priority=prio, plan_start=start, plan_end=end,
                                    description=f"{title}. Kapsam ve yapılacaklar sorumluyla birlikte planlanmıştır.")
            n += 1
            if state in ("planned", "overdue_planned"):
                continue
            if state == "cancelled":
                tasks.cancel_task(s, mgr, tid, "Öncelik değişti, ihtiyaç kalmadı")
                continue
            began = min(today, start + timedelta(days=rnd.randint(0, 2)))
            tasks.start_task(s, owner, tid, began)
            tasks.set_progress(s, owner, tid, rnd.choice([20, 40, 50, 60, 80]), rnd.choice(NOTES))
            if state.startswith("done") or state == "waiting":
                finish = (end - timedelta(days=rnd.randint(0, 1)) if state == "done_on_time"
                          else end + timedelta(days=rnd.randint(2, 6)) if state == "done_late"
                          else min(today, end))
                finish = max(began, min(finish, today))
                tasks.complete_task(s, owner, tid, finish, "İş tamamlandı, kontrol edildi.")
                if state.startswith("done"):
                    tasks.approve_task(s, mgr, tid)
    _spread_times(s, today)
    auth.audit(s, "sistem", "DEMO_SEED", f"{len(users)} kullanıcı · {len(depts)} departman · {n} iş")
    return {"users": len(users), "departments": len(depts), "tasks": n}


def _spread_times(s: Session, today: date):
    """The records were written just now; the 'last change' times are moved to the task's own dates so the dashboard's
    weekly flow and 'latest changes' look like real use. Task history is append-only and sealed: it keeps its
    real write time (only the task row is adjusted)."""
    for t in s.scalars(select(Task)):
        last = t.actual_end or t.actual_start or t.plan_start or today
        t.created_at = datetime.combine((t.plan_start or today) - timedelta(days=3), datetime.min.time()) \
            + timedelta(hours=9)
        t.updated_at = min(datetime.now(), datetime.combine(last, datetime.min.time()) + timedelta(hours=15))
    s.flush()
