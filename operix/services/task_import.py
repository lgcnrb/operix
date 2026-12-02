# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Tasks from an Excel plan: read → preview (nothing written) → import (after the user's confirmation).

- The columns are recognised by their headers (Turkish letters / case / punctuation do not matter): task description,
  start, planned end, actual end, criticality / priority, status, owner, notes, category, unit / line. OPERIX's own
  task export reads back too. The sheet and the header row with the most known columns are used.
- Every row gets a decision before anything is written: the target status, warnings and a suggested fix — shown on the
  preview, where the user can change the planned end, untick a row and map each owner code to a user.
- The spreadsheet's known errors are repaired, never copied: "Completed" without an actual end date stays In progress
  (the owner closes it with the real date); a missing planned end gets a suggestion; a start after the planned end is
  dropped; a row repeated in the file or already imported is skipped (import_ref = file + description).
- Writing goes through services/tasks.py (history, seals, rules); every row in its own savepoint: a row that a rule
  refuses is reported, the others are imported."""
import json
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import can
from ..db import get_setting, set_setting
from ..errors import DomainError
from ..models import Task, User
from . import tasks
from .picklists import key

PLAN_DAYS = 14                     # suggested planned end: start (or today) + this many days
OWNER_MAP = "import_owner_map"     # setting: the last owner-code → user mapping (JSON)
FIELDS = {"title": "İş tanımı", "plan_start": "Başlangıç", "plan_end": "Planlanan bitiş",
          "actual_end": "Gerçekleşen bitiş", "priority": "Öncelik", "status": "Durum", "owner": "Sorumlu",
          "notes": "Notlar", "category": "Kategori", "place": "Hat / bölge"}
TARGET_LABELS = {tasks.PLANNED: "Planlandı", tasks.IN_PROGRESS: "Devam ediyor", tasks.DONE: "Tamamlandı",
                 tasks.CANCELLED: "İptal"}


class ImportError_(DomainError):
    pass


def field_of(header) -> str | None:
    """The task field a column header means, or None (e.g. the old 'duration' column: computed, not read)."""
    if header is None:
        return None
    raw = str(header).strip()
    k = key(raw)
    if not k:
        return None
    if "sure" in k or "oran" in k:                                  # durations / rates: computed by OPERIX
        return None
    if "gercek" in k and ("bitis" in k or "tamam" in k):
        return "actual_end"
    if "gercek" in k:                                               # actual start / duration: OPERIX records them
        return None
    if "bitis" in k or "termin" in k:
        return "plan_end"
    if "baslangic" in k or "baslama" in k:
        return "plan_start"
    if "kritik" in k or "oncelik" in k:
        return "priority"
    if "durum" in k:
        return "status"
    if "sorumlu" in k or "atanan" in k:
        return "owner"
    if k.startswith("not") or "aciklama" in k:
        return "notes"
    if "kategori" in k or k in ("tur", "isturu"):
        return "category"
    if k.startswith("hat") or "bolge" in k or k in ("yer", "lokasyon", "konum", "alan"):
        return "place"                       # line / area ('Birim' is the unit itself: chosen once for the file)
    if "tanim" in k or "proje" in k or "baslik" in k or k in ("is", "gorev", "isadi"):
        return "title"
    return None


def _date(v) -> date | None:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    if isinstance(v, str) and v.strip():
        for f in ("%d.%m.%Y", "%d/%m/%Y", "%Y-%m-%d", "%d.%m.%y"):
            try:
                return datetime.strptime(v.strip(), f).date()
            except ValueError:
                pass
    return None


def _text(v) -> str:
    return " ".join(str(v).split()) if v is not None else ""


def _priority(v) -> str:
    k = key(_text(v))
    if "kritik" in k or "acil" in k:
        return "CRITICAL"
    if "oncelik" in k or "yuksek" in k or k == "high":
        return "HIGH"
    return "NORMAL"


@dataclass
class Row:
    line: int                                   # Excel row number
    title: str
    plan_start: date | None
    plan_end: date | None
    actual_end: date | None
    priority: str
    status_text: str
    owner_code: str
    notes: str
    category: str
    place: str
    target: str = tasks.PLANNED
    include: bool = True
    notes_out: list[tuple[str, str]] = field(default_factory=list)   # (level ok|warn|skip, text)
    ref: str = ""

    @property
    def level(self) -> str:
        if not self.include:
            return "skip"
        return "warn" if any(lv == "warn" for lv, _ in self.notes_out) else "ok"


@dataclass
class Preview:
    file: str
    sheet: str
    columns: dict[str, str]                     # field → header text found
    rows: list[Row]
    owners: dict[str, int | None]               # owner code → suggested user id (None = not mapped)

    def counts(self) -> dict:
        inc = [r for r in self.rows if r.include]
        return {"rows": len(self.rows), "import": len(inc), "skip": len(self.rows) - len(inc),
                "warn": sum(1 for r in inc if r.level == "warn"),
                "by_target": {t: sum(1 for r in inc if r.target == t) for t in TARGET_LABELS}}


def _load(path: str | Path):
    from openpyxl import load_workbook
    try:
        return load_workbook(path, data_only=True, read_only=True)
    except Exception as e:  # noqa: BLE001 — a damaged / not-Excel file
        raise ImportError_(f"Excel dosyası açılamadı: {e}") from e


def _find_header(wb):
    """(sheet, header row number, {column index: field}) with the most known fields; ImportError_ if none."""
    best = None
    for ws in wb.worksheets:
        for i, row in enumerate(ws.iter_rows(min_row=1, max_row=12, values_only=True), start=1):
            found = {}
            for c, v in enumerate(row):
                f = field_of(v)
                if f and f not in found.values():
                    found[c] = f
            if "title" in found.values() and (best is None or len(found) > len(best[2])):
                best = (ws, i, found)
    if best is None or len(best[2]) < 2:
        raise ImportError_("Dosyada iş listesi bulunamadı: 'İş tanımı' (veya 'Projenin Tanımı') başlıklı bir sütun "
                           "olmalı")
    return best


def read(s: Session, who: dict, path: str | Path, name: str | None = None) -> Preview:
    """Reads the file and decides every row. Writes nothing."""
    u = tasks.actor(s, who)
    if not can(u.role, "task_create"):
        raise ImportError_("İş aktarma yetkiniz yok")
    name = name or Path(path).name
    wb = _load(path)
    try:
        ws, head, cols = _find_header(wb)
        headers = next(ws.iter_rows(min_row=head, max_row=head, values_only=True))
        rows = []
        for n, values in enumerate(ws.iter_rows(min_row=head + 1, values_only=True), start=head + 1):
            v = {f: values[c] if c < len(values) else None for c, f in cols.items()}
            title = _text(v.get("title"))
            if not title:
                continue
            rows.append(Row(line=n, title=title[:tasks.TITLE_MAX], plan_start=_date(v.get("plan_start")),
                            plan_end=_date(v.get("plan_end")), actual_end=_date(v.get("actual_end")),
                            priority=_priority(v.get("priority")), status_text=_text(v.get("status")),
                            owner_code=_text(v.get("owner")), notes=str(v.get("notes") or "").strip(),
                            category=_text(v.get("category")), place=_text(v.get("place"))))
        columns = {f: _text(headers[c]) for c, f in cols.items()}
        sheet = ws.title
    finally:
        wb.close()
    if not rows:
        raise ImportError_("Dosyada aktarılacak iş satırı yok")
    stem = Path(name).stem
    seen: dict[str, int] = {}
    done_refs = set(s.scalars(select(Task.import_ref).where(Task.import_ref.like(f"{stem}|%"))))
    existing = {key(title): tid for tid, title in s.execute(select(Task.id, Task.title)).all()}
    for r in rows:
        r.ref = f"{stem}|{key(r.title)[:100]}"
        _decide(r)
        k = key(r.title)
        if r.ref in done_refs:
            r.include = False
            r.notes_out.insert(0, ("skip", "Bu satır daha önce aktarıldı"))
        elif k in seen:
            r.include = False
            r.notes_out.insert(0, ("skip", f"Aynı tanım {seen[k]}. satırda da var — tekrar sayıldı, atlandı "
                                           "(farklı bir işse işaretleyin)"))
        elif k in existing:
            r.include = False
            r.notes_out.insert(0, ("skip", f"Aynı adla bir iş zaten var (#{existing[k]}) — atlandı"))
        seen.setdefault(k, r.line)
    return Preview(file=name, sheet=sheet, columns=columns, rows=rows, owners=_suggest_owners(s, rows))


def _decide(r: Row, today: date | None = None):
    """Target status and the fixes of one row (pure: no database)."""
    today = today or tasks.today()
    st = key(r.status_text)
    if r.plan_start and r.plan_end and r.plan_end < r.plan_start:
        r.notes_out.append(("warn", f"Başlangıç ({r.plan_start:%d.%m.%Y}) plan bitişinden ({r.plan_end:%d.%m.%Y}) "
                                    "sonra; başlangıç boş bırakıldı"))
        r.plan_start = None
    if "iptal" in st:
        r.target = tasks.CANCELLED
    elif r.actual_end and r.actual_end <= today:
        r.target = tasks.DONE
        if r.plan_end and r.actual_end > r.plan_end:
            r.notes_out.append(("ok", f"Plandan {(r.actual_end - r.plan_end).days} gün geç bitmiş"))
    elif r.actual_end:
        r.target = tasks.IN_PROGRESS
        r.notes_out.append(("warn", "Gerçek bitiş ileri bir tarih; Devam ediyor olarak aktarılır"))
    elif "tamam" in st:
        r.target = tasks.IN_PROGRESS
        r.notes_out.append(("warn", "'Tamamlandı' ama bitiş tarihi yok → Devam ediyor; sorumlusu gerçek tarihle "
                                    "kapatır"))
    elif "devam" in st or "gecik" in st:
        r.target = tasks.IN_PROGRESS
    else:
        r.target = tasks.PLANNED
    if r.plan_end is None:
        base = r.actual_end or (r.plan_start + timedelta(days=PLAN_DAYS) if r.plan_start else
                                today + timedelta(days=PLAN_DAYS))
        r.plan_end = max(base, r.plan_start) if r.plan_start else base
        r.notes_out.append(("warn", f"Plan bitişi yoktu: {r.plan_end:%d.%m.%Y} önerildi, değiştirebilirsiniz"))
    elif r.target in (tasks.PLANNED, tasks.IN_PROGRESS) and r.plan_end < today:
        r.notes_out.append(("ok", f"{(today - r.plan_end).days} gün gecikmiş"))
    if r.target == tasks.DONE and r.plan_start and r.actual_end < r.plan_start:
        r.notes_out.append(("warn", "Gerçek bitiş başlangıçtan önce; başlangıç bitiş günü sayıldı"))
    if not r.owner_code:
        r.notes_out.append(("warn", "Sorumlu yok"))


def _suggest_owners(s: Session, rows: list[Row]) -> dict[str, int | None]:
    """Owner code → user: the last import's choice, else a user whose name / username is the same, else None."""
    try:
        saved = json.loads(get_setting(s, OWNER_MAP, "{}") or "{}")
    except ValueError:
        saved = {}
    users = list(s.scalars(select(User).where(User.active.is_(True))))
    ids = {u.id for u in users}
    by_key = {}
    for u in users:
        by_key.setdefault(key(u.username), u.id)
        by_key.setdefault(key(u.full_name or ""), u.id)
    out = {}
    for code in sorted({r.owner_code for r in rows if r.owner_code}, key=key):
        uid = saved.get(code)
        out[code] = uid if uid in ids else by_key.get(key(code))
    return out


def apply(s: Session, who: dict, preview: Preview, owners: dict[str, int | None],
          department_id: int | None = None, place: str = "") -> dict:
    """Imports the included rows (preview rows as the user left them). Returns {imported, by_target, errors}."""
    u = tasks.actor(s, who)
    if not can(u.role, "task_create"):
        raise ImportError_("İş aktarma yetkiniz yok")
    for r in preview.rows:
        if r.include and r.plan_start and r.plan_end < r.plan_start:
            raise ImportError_(f"{r.line}. satır: plan bitişi başlangıçtan önce olamaz")
    today = tasks.today()
    done, by_target, errors = 0, {t: 0 for t in TARGET_LABELS}, []
    for r in preview.rows:
        if not r.include:
            continue
        sp = s.begin_nested()
        try:
            open_ = r.target in (tasks.PLANNED, tasks.IN_PROGRESS)
            tid = tasks.create_task(s, who, title=r.title, category=r.category, place=r.place or place,
                                    department_id=department_id, owner_id=owners.get(r.owner_code),
                                    priority=r.priority, plan_start=r.plan_start, plan_end=r.plan_end,
                                    import_ref=r.ref, notify_owner=open_)
            t = s.get(Task, tid)
            t.created_at = datetime.combine(min(r.plan_start or today, today), datetime.min.time())
            tasks._log_change(s, t, u, "imported", "", f"{preview.file} · {r.line}. satır")
            if r.notes:
                tasks.add_comment(s, who, tid, f"Excel notu: {r.notes}")
            if r.target == tasks.IN_PROGRESS:
                tasks.start_task(s, who, tid, min(r.plan_start or today, today))
            elif r.target == tasks.DONE:
                tasks.start_task(s, who, tid, min(r.plan_start or r.actual_end, r.actual_end))
                tasks.complete_task(s, who, tid, r.actual_end)
            elif r.target == tasks.CANCELLED:
                tasks.cancel_task(s, who, tid, "Excel'de iptal edilmiş", notify_owner=False)
            sp.commit()
            done += 1
            by_target[r.target] += 1
        except DomainError as e:
            sp.rollback()
            errors.append(f"{r.line}. satır ({r.title[:40]}): {e}")
    set_setting(s, OWNER_MAP, json.dumps({c: uid for c, uid in owners.items() if uid}, ensure_ascii=False))
    from . import auth
    auth.audit(s, u.username, "IMPORT", f"{preview.file}: {done} iş aktarıldı" + (f", {len(errors)} hata" if errors else ""))
    return {"imported": done, "by_target": by_target, "errors": errors}


TEMPLATE_HEADERS = ["No", "İş tanımı", "Hat / bölge", "Kategori", "Sorumlu", "Öncelik", "Başlangıç", "Planlanan bitiş",
                    "Gerçekleşen bitiş", "Durum", "Notlar"]


def template(path: str | Path) -> str:
    """An empty plan to fill in: the headers the import recognises, drop-down lists for priority and status."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "İş planı"
    ws.append(TEMPLATE_HEADERS)
    for c in ws[1]:
        c.font, c.fill = Font(name="Arial", bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F6B52")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for i, w in enumerate((6, 48, 22, 20, 20, 12, 13, 15, 17, 15, 40), start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for col, values in (("F", "Normal,Öncelikli,Kritik"), ("J", "Planlandı,Devam ediyor,Tamamlandı,İptal")):
        dv = DataValidation(type="list", formula1=f'"{values}"', allow_blank=True)
        dv.add(f"{col}2:{col}1000")
        ws.add_data_validation(dv)
    for col in ("G", "H", "I"):
        for r in range(2, 1001):
            ws[f"{col}{r}"].number_format = "DD.MM.YYYY"
    ws.freeze_panes = "A2"
    wb.save(path)
    return str(path)
