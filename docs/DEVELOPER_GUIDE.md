# OPERIX — Developer Guide

How the app is coded and how to extend it. The layers and rules are summarised in [ARCHITECTURE.md](ARCHITECTURE.md).

## In short

| Topic | Choice |
|---|---|
| Language | Python 3.11–3.13 |
| UI | PyQt6 desktop + a built-in web UI (plain JS, no framework, no build step) |
| Database | SQLite + SQLAlchemy 2 (new databases use `db/operix.db` inside the data folder; a network folder works with the rollback journal) |
| Tests | pytest, offscreen Qt; pyflakes + ruff (`ruff.toml`: likely bugs only) inside the tests; GitHub Actions on every push |

## Folder map

```
run.py                     launcher (--demo, --db, --selftest, --tray)
operix/
  app.py                   start-up: data folder, schema, theme, sign-in, background controller
  config.py                constants, roles, permissions
  navigation.py            menu: NAV, SECTIONS, pages inside other pages, per-user pages
  db.py                    engine, guards, migrations, health check, backups, restore
  models.py                tables
  seal.py                  history / audit-log seal
  clock.py                 the time work records are written with (now; the sample data sets the day)
  fmt.py                   Turkish number / date / rate formats
  help.py                  page help (ⓘ); serves docs/USER_GUIDE.<lang>.html (the short guide as fallback)
  guide.py                 reader of docs/USER_GUIDE.<lang>.md (guide window + tools/guide_build.py)
  i18n.py, i18n_en*.py     Turkish UI, English dictionary
  services/
    tasks.py               THE task rules: flow, who, facts, history, notifications, attachments, summaries
    departments.py, picklists.py, auth.py, sessions.py
    mailer.py              daily summary, personal notification emails, weekly Excel
    excel.py               Excel export
    web_pages.py           the web UI's read / write actions
    demo.py                invented sample data
  ui/
    main_window.py         sidebar, top bar, banners, bell, page stack
    task_dialogs.py        task form, task card, action dialogs
    guide_window.py        the user guide in a window: chapters, search, pictures
    pages/                 dashboard, tasks, calendar, reports, departments, picklists, users, settings, …
    background.py          background jobs, tray, single instance, app controller
  web/                     server.py, tls.py, static/ (app.js shell, pages.js, settings.js, meta.js generated)
tools/                     web_meta.py, web_screens.py, desktop_screens.py, i18n_check.py, i18n_extract.py,
                           guide_screens.py + guide_build.py (the illustrated user guide)
tests/
```

## Conventions

- Code, comments, logs: English. UI texts: Turkish, English in `i18n_en_ui.py` (`tests/test_i18n.py`).
- Business rules only in `services/`; the UI calls them inside `ctx.scope()` (the signed-in role is checked by
  `authz`) and shows `DomainError` messages as they are.
- A writing task function starts with `u = actor(s, who)` and writes the history with `_log_change`
  (`tests/test_authz.py` checks that every public writing function reads the actor).
- Dates: `date` objects in services; `fmt.day` / `fmt.stamp` for display; ISO strings on the web.
- No real company, person or task names anywhere in the repository.

## Recipes

**A new task field** — model + `_NEW_COLUMNS` + `MIGRATIONS` step (see `.claude/skills/schema-migration`); accept it
in `tasks.create_task` / `update_task` (`EDITABLE`), add it to `to_dict`, the form (`TaskFormDialog`, `taskForm` in
pages.js), the card and the Excel export; a test in `tests/test_tasks.py`.

**A new page** — a `Page` subclass in `operix/ui/pages/`, a row in `navigation.NAV` (+ `SECTIONS`), help in
`help.HELP`, a `ROUTES.<key>` in pages.js, read actions in `web_pages.py`, `tools/web_meta.py`, translations, a test in
`tests/test_ui_smoke.py` / `tests/test_web.py`.

**A new web action** — `@read("name", perm)` / `@write("name", perm)` in `services/web_pages.py`; call the service,
return JSON-ready data (`text` for the notification of a write). `tests/test_web.py::test_every_web_action_is_permission_checked`
lists the actions that rely on the service's own row-level check.

**A new notification kind** — `NOTIFY_LABELS` in `tasks.py`, `tasks.notify(...)` with a `dedup` key at the event; the
desktop bell, the web bell and the personal email pick it up.

## Screens

`tools/desktop_screens.py` and `tools/web_screens.py` take screenshots with invented sample data (offscreen Qt /
headless Edge) — look at both themes and the phone size after a UI change.

## User guide

Edit `docs/USER_GUIDE.tr.md` and `docs/USER_GUIDE.en.md` together (same chapters, same pictures), then run
`python tools/guide_build.py`. When the screens change, run `python tools/guide_screens.py` first (invented sample
data in a temporary folder, light theme). `tests/test_guide.py` fails while the HTML is out of date.

## Packaging

Not set up yet. When it is: a separate installer with its own AppId, executable name and signing / seal keys — never
the warehouse app's. Ship `docs/USER_GUIDE.*.md`, `docs/guide/` (the desktop's guide window) and `docs/USER_GUIDE.*.html` (web, printing).
