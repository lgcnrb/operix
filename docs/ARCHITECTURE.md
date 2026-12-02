# OPERIX — Architecture

## Layers

```
operix/ui/  (PyQt6 pages, dialogs, background, tray)     operix/web/  (HTTPS server + static JS pages)
        │                                                       │
        └────────────── operix/services/  (business rules, no Qt) ──────────────┘
                                   │
          operix/db.py · models.py · seal.py · config.py · paths.py · authz.py
                                   │
                         SQLite (WAL; rollback journal on a network folder)
```

- The core and the services never import Qt or the UI (`tests/test_code_quality.py`). The desktop and the web call
  the **same** service functions, so the same rules and messages apply everywhere.
- Every write runs in `session_scope` (one transaction, `BEGIN IMMEDIATE`: two computers on one database cannot
  interleave a check and a write).

## Data model

| Table | What |
|---|---|
| `department` | unit of the company, optional manager (approves its completed tasks); taken out of use, never deleted while tasks refer to it |
| `app_user` | account, role, department, email, chosen pages, web access |
| `task` | title, description, category, department, owner, priority, status, progress, planned start / end, actual start / end, approval, cancel reason |
| `task_log` | the task's history: who changed which field from what to what — append-only, sealed |
| `task_comment` | notes on a task — append-only |
| `task_file` | attachments (photos, documents) — the file lives in `<data>/files`, a removed one is only marked |
| `notification` | a message for one user (assigned, due soon, overdue, waiting for approval, approved, returned, cancelled); `dedup` keeps a reminder from repeating |
| `audit_log` | sign-ins, users, departments, lists, settings — append-only, sealed |
| `pick_value` | shared lists (task categories) |
| `user_session`, `web_access_log`, `setting` | sessions (one platform per user), web access log (90 days), settings |

## Task rules (services/tasks.py)

```
PLANNED ──start──▶ IN_PROGRESS ──complete──▶ WAITING_APPROVAL ──approve──▶ DONE
   │                    ▲                          │
   │                    └───────── return ─────────┘
   └──── cancel (any open status, with a reason) ──▶ CANCELLED      DONE / CANCELLED ──reopen──▶ IN_PROGRESS
```
- A manager of the task completes it straight to DONE (approved by themselves); staff send it for approval.
- Computed, never stored: overdue (open and planned end < today), days late, planned / actual duration (inclusive
  days), variance, display status, due soon (`due_soon_days` setting). Rates return `None` when there is nothing to
  divide by.
- Who: role permissions in `config.PERMISSIONS`, row level in `tasks.sees / manages / works`. Every service call reads
  the acting user from the database (`tasks.actor`): a forged or stale user dict gains nothing.

## Guards (db.GUARDS)

SQLite triggers, so the rules hold even with a bug or an edit from outside: valid status / priority; DONE and
WAITING_APPROVAL need the actual end; DONE needs the approver; CANCELLED needs a reason; date order; progress 0–100;
a task is never deleted; a closed task's plan cannot change; history, notes and audit log are append-only; an
attachment record is never deleted or rewritten; a department with tasks is never deleted. `health_check` reports
missing guards / columns at start-up and they are rebuilt.

## Seal (seal.py)

`task_log` and `audit_log` are two HMAC-SHA256 chains (`seal[n] = HMAC(K, seal[n-1] | fields)`). A record changed,
deleted or inserted from outside breaks the chain at that point; the background check (hourly), Settings → Task rules
and the restore check find it. The keys are never in the source: `operix._seal_keys` in a package, the key file
`..\operix_vendor\seal.key` in development, otherwise development-only keys.

## Background (ui/background.py)

Every 15 minutes, also with the window closed (tray): daily backup and backup copy (database + attachments), task
reminders, daily management email, each person's notification emails, weekly Excel report, consistency check.

## Web (web/server.py, services/web_pages.py, web/static)

Standard-library HTTPS server inside the desktop app; local CA per installation (`web/tls.py`). Sign-in with the app's
users that have web access; the account is re-checked on every request. CSRF: every POST is JSON with the `X-OPERIX`
header. Pages are plain JS (`pages.js`), data through named read / write actions (`/api/r/…`, `/api/w/…`,
`/api/x/…` for Excel), attachments through `/api/file`. `tools/web_meta.py` copies icons, page titles, help texts and
palettes from the desktop.
