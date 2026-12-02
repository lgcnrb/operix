# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Email: the daily management summary (overdue, due soon, waiting for approval, rates), each person's own task
notifications (assigned, due soon, overdue, approved, returned…) and the weekly Excel report. Sent while the app (or its
background task) is running.

The SMTP password is never stored as plain text: on Windows it is encrypted with DPAPI (only the same Windows user
can decrypt it).
"""
import base64
import smtplib
import ssl
import sys
from datetime import datetime
from email.message import EmailMessage
from html import escape

from sqlalchemy.orm import Session

from .. import log as applog
from ..config import APP_NAME
from ..db import get_setting, set_setting
from ..errors import DomainError

_log = applog.get("eposta")
KEYS = ("mail_enabled", "mail_host", "mail_port", "mail_security", "mail_user", "mail_pass", "mail_from", "mail_to",
        "mail_hour", "mail_personal")
SECURITY = {"starttls": "STARTTLS (587)", "ssl": "SSL/TLS (465)", "none": "Şifresiz (25)"}


class MailError(DomainError):
    pass


# ---------------- parola saklama (DPAPI) ----------------
def _dpapi(data: bytes, encrypt: bool) -> bytes:
    import ctypes
    from ctypes import wintypes

    class BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]
    buf = ctypes.create_string_buffer(data, len(data))
    inp, out = BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), BLOB()
    fn = ctypes.windll.crypt32.CryptProtectData if encrypt else ctypes.windll.crypt32.CryptUnprotectData
    if not fn(ctypes.byref(inp), None, None, None, None, 0, ctypes.byref(out)):
        raise MailError("Parola şifrelenemedi / çözülemedi (başka Windows kullanıcısında kaydedilmiş olabilir)")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)


def protect(secret: str) -> str:
    if not secret:
        return ""
    raw = secret.encode("utf-8")
    if sys.platform == "win32":
        return "dpapi:" + base64.b64encode(_dpapi(raw, True)).decode()
    return "b64:" + base64.b64encode(raw).decode()


def unprotect(stored: str) -> str:
    if not stored:
        return ""
    kind, _, body = stored.partition(":")
    raw = base64.b64decode(body)
    return (_dpapi(raw, False) if kind == "dpapi" else raw).decode("utf-8")


# ---------------- settings ----------------
def load_config(s: Session) -> dict:
    c = {k: get_setting(s, k, "") for k in KEYS}
    c["mail_port"] = int(c["mail_port"] or 587)
    c["mail_hour"] = int(c["mail_hour"] or 8)
    c["mail_security"] = c["mail_security"] or "starttls"
    c["mail_enabled"] = c["mail_enabled"] == "1"
    c["mail_personal"] = c["mail_personal"] == "1"
    c["recipients"] = [x.strip() for x in c["mail_to"].replace(";", ",").split(",") if x.strip()]
    return c


def save_config(s: Session, cfg: dict, password: str | None = None):
    """password None = leave unchanged; "" = delete."""
    for k in KEYS:
        if k == "mail_pass":
            continue
        v = cfg.get(k, "")
        set_setting(s, k, "1" if v is True else "0" if v is False else str(v))
    if password is not None:
        set_setting(s, "mail_pass", protect(password))


def validate(cfg: dict, need_recipients: bool = True):
    if not cfg.get("mail_host"):
        raise MailError("SMTP sunucusu boş")
    if need_recipients and not cfg.get("recipients"):
        raise MailError("Alıcı e-posta adresi yok")
    for a in cfg["recipients"] + ([cfg["mail_from"]] if cfg.get("mail_from") else []):
        if "@" not in a or "." not in a.split("@")[-1]:
            raise MailError(f"Geçersiz e-posta adresi: {a}")


# ---------------- summary ----------------
def _html(title: str, sub: str, body: str) -> str:
    return (f"<div style='font-family:Segoe UI,Arial,sans-serif;font-size:14px;color:#182230'>"
            f"<h2 style='margin:0 0 4px'>{escape(APP_NAME)} — {escape(title)}</h2>"
            f"<div style='color:#667085'>{escape(sub)}</div>{body}</div>")


def _sections(sections: list[tuple[str, list[str]]]) -> tuple[str, str]:
    body_h = "".join(f"<h3 style='margin:16px 0 6px'>{escape(t)} ({len(i)})</h3><ul>"
                     + "".join(f"<li>{escape(x)}</li>" for x in i[:30])
                     + (f"<li>… +{len(i) - 30}</li>" if len(i) > 30 else "") + "</ul>" for t, i in sections)
    body_t = "\n\n".join(f"{t} ({len(i)})\n" + "\n".join(f"  - {x}" for x in i[:30]) for t, i in sections)
    return body_h, body_t


def _all_tasks(s: Session, view: str) -> list[dict]:
    """Every task (the summary goes to management): read without a user's visibility limits."""
    from . import tasks
    from ..models import Task, User
    from sqlalchemy import select
    users = {u.id: (u.full_name or u.username) for u in s.scalars(select(User))}
    from ..models import Department
    depts = {d.id: d.name for d in s.scalars(select(Department))}
    soon = tasks.due_soon_days(s)
    rows = [tasks.to_dict(t, users, depts, None, soon) for t in s.scalars(select(Task))]
    if view == "overdue":
        return sorted((r for r in rows if r["overdue"]), key=lambda r: -r["late_days"])
    if view == "due_soon":
        return sorted((r for r in rows if r["due_soon"]), key=lambda r: r["days_left"])
    if view == "waiting":
        return [r for r in rows if r["status"] == tasks.WAITING]
    return rows


def build_summary(s: Session) -> tuple[str, str, str, int]:
    """Management summary: (subject, html, plain text, number of items needing attention)."""
    from .. import fmt
    from . import tasks
    today = datetime.now().date()
    overdue, soon, waiting = _all_tasks(s, "overdue"), _all_tasks(s, "due_soon"), _all_tasks(s, "waiting")
    rows = _all_tasks(s, "all")
    done = sum(1 for r in rows if r["status"] == tasks.DONE)
    cancelled = sum(1 for r in rows if r["status"] == tasks.CANCELLED)
    mirror_err = get_setting(s, "backup_mirror_error", "")

    def line(r, extra):
        return f"#{r['id']} {r['title']} · {r['department'] or '—'} · {r['owner'] or 'sorumlu yok'} — {extra}"
    sections = []
    if overdue:
        sections.append(("Geciken işler", [line(r, f"{r['late_days']} gün gecikti (plan {fmt.day(r['plan_end'])})")
                                           for r in overdue]))
    if soon:
        sections.append(("Bitişi yaklaşan işler", [line(r, "bugün" if r["days_left"] == 0 else
                                                        f"{r['days_left']} gün kaldı") for r in soon]))
    if waiting:
        sections.append(("Onay bekleyen işler", [line(r, f"bitti {fmt.day(r['actual_end'])}") for r in waiting]))
    if mirror_err:
        sections.append(("Yedek kopyası alınamadı", [mirror_err]))
    n = len(overdue) + len(waiting) + bool(mirror_err)
    subject = f"{APP_NAME} günlük özet · {today:%d.%m.%Y}" + (f" · {len(overdue)} geciken iş" if overdue else "")
    rate = fmt.pct(tasks.rate(done, len(rows) - cancelled))
    head = (f"<p>Toplam <b>{len(rows)}</b> iş · tamamlanan <b>{done}</b> · geciken <b>{len(overdue)}</b> · "
            f"tamamlanma oranı <b>{rate}</b></p>")
    if not sections:
        body_h, body_t = head + "<p>Bugün dikkat gerektiren bir durum yok.</p>", "Bugün dikkat gerektiren bir durum yok."
    else:
        body_h, body_t = _sections(sections)
        body_h = head + body_h
    return subject, _html("günlük özet", f"{today:%d.%m.%Y} · otomatik e-posta", body_h), body_t, n


# ---------------- sending ----------------
def send(cfg: dict, subject: str, html: str, text: str, timeout: int = 20,
         attachments: list[tuple[str, bytes]] | None = None, to: list[str] | None = None):
    """Network operation: must not be called on the UI thread (MainWindow calls it on a separate thread).
    attachments: [(file name, content)] — e.g. the weekly Excel report. to: other recipients than the configured ones
    (a person's own notifications)."""
    validate(cfg, need_recipients=not to)
    msg = EmailMessage()
    msg["Subject"] = subject
    recipients = to or cfg["recipients"]
    msg["From"] = cfg.get("mail_from") or cfg.get("mail_user") or f"operix@{cfg['mail_host']}"
    msg["To"] = ", ".join(recipients)
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    for name, data in attachments or []:
        msg.add_attachment(data, maintype="application",
                           subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=name)
    password = unprotect(cfg.get("mail_pass", ""))
    try:
        if cfg["mail_security"] == "ssl":
            server = smtplib.SMTP_SSL(cfg["mail_host"], cfg["mail_port"], timeout=timeout,
                                      context=ssl.create_default_context())
        else:
            server = smtplib.SMTP(cfg["mail_host"], cfg["mail_port"], timeout=timeout)
        with server:
            if cfg["mail_security"] == "starttls":
                server.starttls(context=ssl.create_default_context())
            if cfg.get("mail_user"):
                server.login(cfg["mail_user"], password)
            server.send_message(msg)
    except (OSError, smtplib.SMTPException) as e:
        _log.error("EMAIL NOT SENT | %s", e)
        raise MailError(f"E-posta gönderilemedi: {e}") from e
    _log.info("EMAIL SENT | %s | %s", ", ".join(recipients), subject)


def due(s: Session, now: datetime | None = None) -> bool:
    now = now or datetime.now()
    c = load_config(s)
    return (c["mail_enabled"] and bool(c["mail_host"]) and bool(c["recipients"]) and now.hour >= c["mail_hour"]
            and get_setting(s, "mail_last_sent", "") != now.strftime("%Y-%m-%d"))


def mark_sent(s: Session, now: datetime | None = None):
    set_setting(s, "mail_last_sent", (now or datetime.now()).strftime("%Y-%m-%d"))


# ---------------- each person's own notifications ----------------
def pending_personal(s: Session) -> list[dict]:
    """People with an email address and notifications not emailed yet: [{user_id, email, name, ids, subject, html,
    text}]. Nothing when personal emails are turned off."""
    from sqlalchemy import select
    from ..models import Notification, User
    from .tasks import NOTIFY_LABELS
    c = load_config(s)
    if not (c["mail_enabled"] and c["mail_personal"] and c["mail_host"]):
        return []
    out = []
    for u in s.scalars(select(User).where(User.active.is_(True), User.email != "")):
        notes = list(s.scalars(select(Notification).where(Notification.user_id == u.id,
                                                          Notification.emailed.is_(False),
                                                          Notification.read_at.is_(None))
                               .order_by(Notification.id)))
        if not notes:
            continue
        groups: dict[str, list[str]] = {}
        for n in notes:
            groups.setdefault(NOTIFY_LABELS.get(n.kind, n.kind), []).append(n.text)
        body_h, body_t = _sections(list(groups.items()))
        subject = f"{APP_NAME} · {len(notes)} yeni iş bildirimi"
        out.append({"user_id": u.id, "email": u.email, "name": u.full_name or u.username,
                    "ids": [n.id for n in notes], "subject": subject,
                    "html": _html("iş bildirimleri", u.full_name or u.username, body_h), "text": body_t})
    return out


def mark_personal_sent(s: Session, ids: list[int]):
    from sqlalchemy import select
    from ..models import Notification
    for n in s.scalars(select(Notification).where(Notification.id.in_(ids))):
        n.emailed = True


# ---------------- weekly Excel report ----------------
WEEKDAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def weekly_due(s: Session, now: datetime | None = None) -> bool:
    now = now or datetime.now()
    c = load_config(s)
    if not (get_setting(s, "report_weekly", "0") == "1" and c["mail_host"] and c["recipients"]):
        return False
    day = int(get_setting(s, "report_weekday", "0") or 0)
    week = now.strftime("%G-%V")
    return now.weekday() == day and now.hour >= c["mail_hour"] and get_setting(s, "report_last_week", "") != week


def mark_weekly_sent(s: Session, now: datetime | None = None):
    set_setting(s, "report_last_week", (now or datetime.now()).strftime("%G-%V"))


def build_weekly(s: Session, now: datetime | None = None) -> tuple[str, str, str, list[tuple[str, bytes]]]:
    """Every task (with the summary sheet) and the department report in one Excel file."""
    import os
    import tempfile
    from . import excel, tasks
    now = now or datetime.now()
    rows = _all_tasks(s, "all")
    done = sum(1 for r in rows if r["status"] == tasks.DONE)
    cancelled = sum(1 for r in rows if r["status"] == tasks.CANCELLED)
    overdue = sum(1 for r in rows if r["overdue"])
    summary = {"total": len(rows), "done": done, "cancelled": cancelled, "overdue": overdue,
               "ongoing": sum(1 for r in rows if r["status"] in tasks.OPEN and not r["overdue"]),
               "waiting": sum(1 for r in rows if r["status"] == tasks.WAITING),
               "priority": sum(1 for r in rows if r["status"] in tasks.OPEN and r["priority"] != "NORMAL"),
               "completion_rate": tasks.rate(done, len(rows) - cancelled),
               "on_time_rate": tasks.rate(sum(1 for r in rows if r["status"] in (tasks.DONE, tasks.WAITING)
                                              and not r["late_days"]),
                                          sum(1 for r in rows if r["status"] in (tasks.DONE, tasks.WAITING)))}
    fd, path = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        excel.export_tasks(sorted(rows, key=lambda r: -r["id"]), path, summary)
        with open(path, "rb") as f:
            data = f.read()
    finally:
        os.remove(path)
    name = f"operix_haftalik_{now:%Y%m%d}.xlsx"
    subject = f"{APP_NAME} haftalık rapor · {now:%d.%m.%Y}"
    html = _html("haftalık rapor", f"{now:%d.%m.%Y} · ekteki Excel dosyasında",
                 f"<p>Toplam <b>{len(rows)}</b> iş · tamamlanan <b>{done}</b> · geciken <b>{overdue}</b> · "
                 f"iptal <b>{cancelled}</b></p>")
    text = f"Haftalık rapor ekte. Toplam {len(rows)} iş, tamamlanan {done}, geciken {overdue}, iptal {cancelled}."
    return subject, html, text, [(name, data)]
