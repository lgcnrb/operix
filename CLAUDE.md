# OPERIX — Dijital Operasyon Yönetim Platformu

Windows job / task / project tracking: PyQt6 desktop app + built-in HTTPS web UI (stdlib server, `operix/web/`),
SQLite (SQLAlchemy). Built from the shell of the warehouse app (Desktop/wms), which stays a separate product.
Private repository; owner: Selim Birincioğlu.

## Commands (Git Bash)
```bash
PY=/c/Users/selim/miniconda3/envs/cv/python.exe
QT_QPA_PLATFORM=offscreen PYTHONIOENCODING=utf-8 $PY -m pytest -q -p no:cacheprovider        # all tests (~1.5 min)
QT_QPA_PLATFORM=offscreen PYTHONIOENCODING=utf-8 $PY -m pytest -q -p no:cacheprovider tests/test_x.py
$PY run.py --demo --db sqlite:///C:/Users/selim/.operix/demo.db   # invented sample data into an EMPTY database
$PY tools/web_meta.py                         # regenerate operix/web/static/meta.js + theme.css (a test checks freshness)
$PY tools/web_screens.py [pages] [--phone]    # web UI screenshots (headless Edge, invented sample data)
$PY tools/desktop_screens.py [pages] [--theme dark] # desktop page screenshots (offscreen Qt, invented sample data)
$PY tools/demo_video.py [--out file.mp4]   # promo video (1080p MP4) of the real screens with invented sample data
.venv-build/Scripts/python.exe tools/build_demo.py  # demo package dist/OPERIX_Demo(.zip): sample data, own folder, no seal keys
$PY -m ruff check .                           # likely bugs (rules in ruff.toml; a test runs it too)
$PY tools/i18n_extract.py [--unused|--prune]  # Turkish texts without English / dictionary entries nobody uses
$PY tools/guide_screens.py && $PY tools/guide_build.py  # user guide pictures, then docs/USER_GUIDE.{tr,en}.html (a test checks freshness)
"/c/Program Files/Git/cmd/git.exe" ...        # git (not on PATH)
```
No installer yet (planned: own AppId, own signing keys — never the warehouse app's).

## Rules that matter
- **Separate from the warehouse app.** Data folder `~/.operix` (OPERIX_HOME), mutex `OPERIX_Running`, settings key
  `OPERIX`, web port 8443 by default (change it when both run on one PC), seal keys `..\operix_vendor\seal.key`.
  Never read, write or copy anything of `~/.wms`, `..\wms_vendor\`, `~/.depo_lisans/` or the Desktop/wms repository.
- **Task history first.** A task is never deleted (cancelled with a reason); every change goes through
  `services/tasks.py`, which writes `TaskLog` (append-only, sealed) in the same transaction. DB guards
  (`db.GUARDS`) enforce: DONE / WAITING_APPROVAL need `actual_end`, DONE needs `approved_by`, CANCELLED needs a reason,
  valid status / priority / dates / progress, history / comments / audit log append-only. Keep them; add a test for
  every new rule (`tests/test_tasks.py`, `tests/test_architecture.py`).
- **Computed, never stored:** overdue, days late, durations, variance, rates (`tasks.facts`, `tasks.rate` → None, not
  a division error). Planned and actual durations are separate.
- **Who may do what:** role permissions in `config.PERMISSIONS` + row-level rules in `tasks.py` (`sees` / `manages` /
  `works`). Services re-read the user from the database (`tasks.actor`); the UI only hides buttons.
- **Words on screen:** the app serves one maintenance department, so a `Department` in code is a **Birim** (unit:
  Mekanik, Elektrik…) on screen, `DEPT_MANAGER` is "Birim yöneticisi", and the place list is **Hat / bölge** (line /
  area, linked to units in `place_department`). Never show "Departman" in the UI.
- **Lists, not free text, for names:** categories (`services/picklists.py`, `PickCombo`, `picklists.canonical`),
  departments and people are picked. Task title, description, notes and reasons are free text.
- **Code, comments, file names, log messages: English. UI strings: Turkish** with the English in
  `operix/i18n_en_ui.py` (`"TR || EN"`, `{}` patterns allowed). `tests/test_i18n.py` fails on untranslated UI text.
  Data (task titles, names, department names) is never translated.
- **Schema change** = model + `_NEW_COLUMNS` row in `operix/db.py` + `MIGRATIONS.append((N, "English description",
  fn))` + test. Data migrations must handle old databases. Never renumber existing steps.
- **Desktop ↔ web stay in sync**: same services, same texts; web strings live in `L.*` in
  `operix/web/static/pages.js`; web actions in `services/web_pages.py`.
- **No real data in the repository:** no company name, person, task or plant detail in code, tests, docs, pictures or
  commit messages. Examples are invented and general (Örnek Makina, Pres 2, Ali Koç).
- Keep the current visual style (no redesigns / new themes).
- **Never** create, regenerate or copy signing / seal keys without the user; never commit secrets (`.gitignore`).
- Git: commit when asked or after finished work; **push only when the user says "gönder"** (no remote yet). Commit
  messages in **English**, with **no Co-Authored-By / AI attribution line** — every commit is the owner's own.
- **Everything on GitHub is English:** commit messages, README, docs, release notes.
- Python / JS / Markdown files use LF (`.gitattributes`).
- Ask before closing the user's running app; back up before touching data.

## Layout
`operix/models.py` · `operix/db.py` (guards, migrations, backups) · `operix/services/` (business rules, no Qt:
`tasks.py`, `departments.py`, `picklists.py`, `auth.py`, `mailer.py`, `web_pages.py`) · `operix/ui/` (desktop pages,
`task_dialogs.py`) · `operix/web/` (server.py, static/*.js) · `tools/` · `docs/` · `tests/`.
