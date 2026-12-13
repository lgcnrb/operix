# OPERIX — Digital Operations Management Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/lgcnrb/operix)](https://github.com/lgcnrb/operix/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20(x64)-0078D4)](https://github.com/lgcnrb/operix/releases/latest)

*All operations, one centre.* Job, task, maintenance and project tracking for a business: every task is planned,
assigned to an owner, followed up until it is finished on time and approved — and management sees the state of
everything at a glance. A native Windows 11 Fluent desktop app (PyQt6) with a built-in HTTPS web UI for phones,
tablets and other computers. The user interface is available in **Turkish and English** (Settings → General → Language).

> Released under the **MIT License** — Copyright (c) 2026 Selim Birincioğlu (see [LICENSE](LICENSE)). It covers this
> project's own code; third-party components keep their own licences (PyQt6: GPL v3).

## Download & Install (Windows)

Grab the latest zero-data build from [GitHub Releases](https://github.com/lgcnrb/operix/releases/latest):

- **`OPERIX-Setup-0.1.1.exe`** — Windows 10/11 installer (x64), Turkish & English wizard.
- **`OPERIX-Portable-0.1.1.zip`** — portable archive, no installation required.

Both packages ship with **zero data**. New installations prompt you to create an administrator account.
The public builds use shared development keys for the history and audit seals. Anyone with the source can
recompute those seals. Deployments with private seal keys need a build using their original keys.

## Highlights

- **Nothing is forgotten, nothing is deleted.** A task is never deleted (it is cancelled with a reason); every change —
  who changed what, from what to what and when — is written to the task's history, which is append-only and protected
  by an HMAC seal chain. Database guards hold the rules even if the database is opened from outside.
- **Overdue is computed, never typed.** An open task past its planned end date is overdue by itself; tasks due soon
  and overdue tasks notify their owner and the department manager (in the app, in the web UI and by email).
- **Correct numbers.** A task counts as completed only with its actual end date; planned and actual durations are kept
  apart and compared (variance); rates never fail on zero.
- **Approval flow.** Planned → In progress → Waiting for approval → Completed; the department manager approves or
  returns it with a reason; a closed task can be reopened (the history keeps everything).
- **Management dashboard.** Total / completed / ongoing / overdue / cancelled / priority tasks, completion and on-time
  rates, weekly flow, departments and people, the tasks that need attention.
- **Calendar.** A Gantt time line of the planned and actual spans and the delays.
- **Reports.** Per department, person and category; plan versus actual duration; Excel export.
- **Roles.** System administrator; unit manager (sees every task, the dashboard, reports and the audit log; manages
  their unit, or every unit when they have none); staff (own tasks). The services check every rule again — the screen only hides buttons.
- **Attachments and notes.** Photos and documents as proof of work, notes on every task.
- **Web UI.** A built-in HTTPS server (standard library, a local certificate authority installed once per device)
  serves the same pages to phones and browsers on the LAN, with a per-user web permission and an access log.
- **Windows 11 Fluent UI & scaling.** Follows Windows 11 light/dark mode, accent colour, system font, Accessibility text
  scale and high-DPI display scaling (`PassThrough`) cleanly, with a compact layout and structured task card.
- **Password recovery.** Administrator-verified *Forgot password?* recovery and account unlock directly from the sign-in screen.
- **Risk & action tracking.** Qualitative 5×5 risk matrix, corrective/preventive actions, management decisions, early
  warnings and critical path across dependent tasks.
- **Operations.** Single instance, background tasks in the notification area (daily backup + backup copy, reminders,
  daily summary, personal notification emails, weekly Excel report, hourly consistency check).

## Run from source

```powershell
python -m pip install -r requirements.txt
python run.py --demo --db sqlite:///C:/temp/operix-demo.db   # invented sample data (password Demo1234)
python run.py               # empty database; the administrator account is created on first start
python run.py --selftest    # installation check (does not touch real data)
```

New installations store data in `data` beside the app, or in `%LOCALAPPDATA%\OPERIX\data` when the app folder is
read-only. The app checks those folders and then `%USERPROFILE%\.operix` for an existing database and opens it in
place. `OPERIX_HOME` selects a specific data folder. New database files go in its `db` subfolder. Sample accounts: `admin`,
`bakim.mudur` (maintenance manager), `wet.lider` … (team leaders), `ali.k` … (see `operix/services/demo.py`).

## Tests

```powershell
$env:QT_QPA_PLATFORM = "offscreen"; python -m pytest -q
```

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — layers, data model, task rules, security
- [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) — conventions, adding a page / field / web action
- [docs/CHANGELOG.md](docs/CHANGELOG.md) — what changed
