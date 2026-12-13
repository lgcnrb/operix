# Release notes

Newest first. "Schema N" means the database is upgraded to version N automatically on the first start, after a backup.

## 0.1.1 (2026-12-14)

- Upgrades reopen existing databases in place, including custom installer names and older flat layouts.
  Attachments and backups stay with the selected data folder.
- New databases use the hidden `data/db` folder on Windows. SQLite queries use additional indexes,
  and backups check foreign-key integrity before publication.
- Desktop and web task cards show progress through the approval workflow.
- The demo ignores the host's `OPERIX_DB` setting to keep its sample data separate.
- Public Windows packages use shared development seal keys, as in 0.1.0. Installations with private
  keys require a build with the original keys to verify existing history.

## 0.1.0 (2026-12-08)

- **Windows 11 Fluent UI & DPI scaling:** follows Windows 11 system font, Accessibility text size and fractional high-DPI scaling (`PassThrough`), with a compact layout across desktop and web UI.
- **Redesigned Task Card & forms:** structured hero header with compact status/priority badges, 4 summary tiles with progress bar, grouped fact panel with dividers and icons, cleaner description view, and unified card-based task/user/unit dialogs.
- **Password recovery:** administrator-verified *Forgot password?* recovery and lockout unlock directly from the sign-in screen.
- **Actionable reports & panels:** clickable KPI cards with alert accent borders, clear empty states, and plain-language guidance with quick-jump actions on all 12 reports.
- **Windows Setup installer (`installer/OPERIX.iss`, `tools/build_release.py`):** Inno Setup 6 installer (`OPERIX-Setup-0.1.0.exe`) and portable archive (`OPERIX-Portable-0.1.0.zip`), verified with `--selftest` and shipped with zero data.
- Task lists, cards and reminders use the calendar date to identify work due today. If a deadline falls on an upcoming non-working day and there are zero working days left, they show the deadline date.
- Excel import asks for an owner choice when a name matches multiple accounts. Assignment lists show usernames beside duplicate display names.
- Excel exports preserve literal text, signed numbers and percentages in mixed indicator columns. Report exports replace the destination file only after writing succeeds.
- The Windows demo builder accepts a separate output folder with `--dist-dir` and preserves existing demo data when rebuilding.

- **Calendar, free to move** (desktop and web): widths of 1 week, 2 weeks, a month, 3 / 6 months and a year, or any
  range by its start and end date; the arrows move by half of what is shown, *Today* brings today into view; drag
  the time line to move it, Ctrl + wheel zooms around the date under the mouse, Shift + wheel / ← → move, + / −
  zoom. On six months and a year the date row shows the months (shortened when they do not fit).
- **Fixed (demo package):** the main window failed after sign-in ("No module named 'operix.ui.pages'") — operix/ui
  had no `__init__.py`, so the packager left the pages out. The build now runs the packaged exe once to load every
  page and stops if one is missing; a test keeps every code folder a package.
- **Demo package** (`tools/build_demo.py`): a folder / zip with OPERIX_Demo.exe that needs no Python and no
  installation; it loads the invented sample data at its first start (dated around that day, with a short
  "preparing" card) and keeps its database, files, backups, logs and settings in its own `veri` folder. It runs
  beside a real installation without touching it (its own single-instance lock, start-up entry and taskbar id —
  `OPERIX_INSTANCE`), carries no seal keys, and closing its window ends it.
- **Fixed (web):** Settings → Statistics failed with "tasks is not iterable" — its to-do card read a list of
  another product; it now shows the user's own to-do list (as on Panelim). Three web buttons showed their text
  key instead of their text ("toList", "excelOut", "noTodo"); a test now checks every key has its text.
- **Fixed:** wording left from another product: the statistics subtitle, the global search's "no results" hint
  and the user-delete question now speak of tasks, not stock.
- **The task card opens where you are** (desktop, as on the web): from the calendar, the dashboard, the panel,
  reports, risks and lists the card opens over the page instead of jumping to the Tasks page.
- **Pictures in the task card:** the Files tab shows the chosen picture (desktop) / thumbnails of the pictures
  (web); double-click / click opens it full size.
- **Sample data with files:** invented EL images (before / after a focus adjustment), a furnace's thermal picture
  with a cold heater zone, an AOI defect record, an AGV route map, Excel sheets with charts (temperature log, I-V
  curve, calibration), checklists and permits — attached on the day the work went on.
- **Sample data: a solar cell factory's maintenance.** Seven process units (WET, DIFFUSION, POLY, ALD, PECVD,
  SCREEN, AGV), each with a team leader (unit manager) and technicians, and a maintenance manager who follows every
  unit; lines A / B shared by the units plus each unit's own areas; the units' equipment (texturing baths, diffusion
  furnaces, LPCVD, ALD reactors, PECVD, printers, sintering and test equipment, AGVs) and about 100 tasks with the
  same variety of stories. All invented.
- **Sample data (`--demo`), richer and believable:** every event is written on the day it happened, so the
  history, holds, requests, decisions and approvals carry real-looking dates and the flow report shows real waits;
  finished holds and suspensions, an approved deadline revision, more notes between owners and managers, attached
  measurement sheets / checklists / a work permit, two saved report versions, the fixed public holidays and task
  descriptions written per category. A small clock (`operix/clock.py`) gives the work records their time; only
  the sample data sets it.
- **Fixed:** a warning flood ("Negative sizes") in the console from wrapped labels without text.
- **Easier to read everywhere** (desktop and web): the web task card got the same side panel as the desktop one
  (tabs first on a phone); in the task card's risk tab an empty list is one line, the tables fit their rows and the
  chosen risk / action / decision shows in full; the Risks page shows the chosen row in full below its table and
  the matrix takes only its own width; saved report versions open the newest at once with readable columns;
  wrapped notes and figure-card notes are never cut (a second line instead); figure cards in a row are equally
  tall; the Lists page shows the first value's tasks at once; the Units page gives the table the room; the user
  dialog shows the whole role description; the web overdue message says work days like the desktop.
- **Fixed:** the web server's *Operations today* counted actions of another product and always showed 0; it now
  counts the records and files saved from the web.
- **Task card, easier to read:** the facts stand in a side panel grouped as people, dates, durations and follow-up,
  so the tabs get the full height of the card; the card opens larger on a big screen; an empty delay list is one
  line instead of an empty table, short tables are as tall as their rows, and the chosen hold / suspension shows
  in full below its table (start, end, work days, reason, who is awaited).
- **Flow and bottlenecks, reworked** (desktop, web and the printed report): the stages as cards — the main line
  (plan approval → start → closing approval) with arrows and the stops on the way (blocks, suspensions, requests,
  management decisions) — each with the tasks waiting now, how long, and its share, the bottleneck marked; a
  stacked cumulative flow and a weekly chart of arrived and finished tasks; figures for finished per week (against
  arrivals), lead time (median, with the working time), the bottleneck and the work in progress; the stage table
  in the order of the flow with the median and the 85 % limit of the finished waits. The start wait now counts
  from the planned start (a task whose start has not come is not waiting) — formula version 1.1.
- **Printed reports in A4 portrait** (preview, browser print, PDF file, Excel print setup): the report's name at the
  top and *Page i / n* at the bottom of every page, scope boxes, figure cards, rows in alternating shades, headers
  hyphenated between syllables in narrow columns, the note in a box; the web preview is shown as a sheet of paper.
- **Reports, restructured** (desktop and web): the reports listed on the left in three sections with what each one
  answers; a **period** (this month … all time: the tasks alive in it) and a **unit** filter whose scope is written
  in the report, its files and saved versions; **Preview** shows the printed document page by page (A4,
  header row on every page) to print or save as PDF — on the web in a new tab printed by the browser; Excel / CSV /
  PDF under one **Export** menu. The four figures come from the report engine for every output.
- **Panelim, tidier** (desktop and web): the to-do list in two columns on a wide screen; *Waiting for my decision*
  grouped into plan approvals, closing approvals and requests, a request with the person's name and its whole
  reason (no longer cut after 60 characters), no repeated finish date; for a manager the notifications and the
  assigned tasks stand on the right instead of an empty card below.
- **Task card:** the chosen request and delay record show in full below their table (the reason, the decision,
  source and action); requests show the person's name instead of the login.
- **Calendar, clearer** (desktop and web): the date row stays on top while the list scrolls and marks today; bars
  are coloured by state (on hold / suspended hatched, proposals dashed), carry the progress and its percentage, with
  the actual span as a thin line below; follow-up date ◆, first deadline, ‹ › when a bar runs past the range;
  priority dot and "N work days late" in the row; grouping by unit, owner or line / area with counts per group;
  a richer tooltip, a legend with colour samples and arrow keys + Enter on the desktop.
- **New application** built on the shell of the warehouse app (desktop UI, web UI, users, sessions, audit log,
  backups, email, background jobs); all stock features removed.
- **Tasks** (schema 1): departments, tasks with owner, priority, category, planned / actual dates and progress;
  flow Planned → In progress → Waiting for approval → Completed, return with a reason, cancel with a reason, reopen.
- **Rules held by the database:** a task counts as completed only with its actual end date and approver; a task is
  never deleted; the task history, notes and audit log cannot be changed (sealed).
- **Computed, never typed:** overdue, days late, planned and actual durations, variance, completion and on-time rates
  (no division errors without tasks).
- **Management dashboard, task list, task card** (notes, attachments, history), **calendar** (time line), **reports**
  (department, person, category, plan versus actual) with Excel export — on the desktop and on the web.
- **Notifications:** assigned, due soon, overdue, waiting for approval, approved, returned, cancelled — in the app,
  in the web UI and by email; daily management summary and weekly Excel report.
- Roles: system administrator, top management, department manager, staff.
- **Excel import** (schema 2): bring an existing task plan in from Excel on the desktop (Tasks → Import from Excel).
  Every row is previewed first with what it will become; owner codes are mapped to users (remembered for next
  time), missing planned ends get an editable suggestion, "Completed" rows without an end date come in as In
  progress, repeated rows are skipped, and importing the same file again creates no duplicates. An empty template
  with drop-down lists can be downloaded.
- **Panelim says what to do:** a "Yapmanız gerekenler" list on top, in the order to do it, one plain sentence per
  item and a click to the page that does it — missing delay reasons, passed follow-up dates, returned tasks, tasks to
  start, due today, new tasks and actions for the person doing the work; plans and closings to approve, requests,
  team delays without a reason, tasks without an owner, actions to verify and late decisions for managers; and for
  the system administrator what the setup still needs (units, unit managers, users without a unit, holidays, an old
  backup, email). A manager without tasks of their own no longer sees empty personal tiles and charts: the decisions
  and notifications come first. On the desktop and the web.
- **New user guide:** one page with a cover, contents, first steps for every role, the life of a task (states and who
  moves them on), who does what, every slip and its reason, a glossary, every page's help and frequent questions,
  with a search box and print / PDF; in English when the program is. The desktop opens it in the browser, the web at
  the same address as before. The page help of Panelim, the dashboard and the task list is up to date.
- **Illustrated user guide** for staff, managers and the system administrator, in Turkish and English: 24 chapters
  in five groups (for everyone, for the people doing the work, for managers, for the system administrator, help)
  with 35 screenshots — a quick start with five golden rules and a menu map, a lesson that follows one task from
  opening to approval, the states, dates, work days and delay codes, every dialog of the task card, approvals,
  reports, first setup, Excel import, backup / email / web, a manager checklist, common messages, shortcuts and a
  glossary. On the desktop it opens in a window of the program (chapters with search on the left, the chapter with
  its pictures on the right, previous / next); the web and "Open in the browser / print" show one self-contained
  file with a sidebar, section search, light / dark theme and print / PDF. The short guide stays as a fallback.
- **One manager role** (schema 8): top management and the unit manager are one role, "Birim yöneticisi". Every
  manager sees every task, the management dashboard, the reports and the audit log; a manager with a unit opens,
  assigns and approves that unit's tasks, a manager without a unit every unit's. Top management accounts become
  managers without a unit on the first start. The second delay alert (15 work days) goes to every manager.
- **Same as Windows** ("Windows ile aynı", the new default theme on the desktop): light / dark and the accent colour
  come from Windows' Personalisation → Colours and follow it while the program runs. The app icon is drawn in the
  accent colour (Windows' default blue in the files and on the web); the user guide, Excel reports and the web tab
  colour moved from green to the Windows 11 blue.
- Fixed: the request dialog of the task card could not be saved. English UI: "Cancel task" (was "Cancel order"),
  "— no owner —", "— no category —", weekday names on My panel, "1 work day" in the singular.
- **No loose ends in the workflow:**
  - reopening a task whose deadline passed asks for a new deadline (the reopening reason is its reason; the first
    deadline stays), the owner is notified, and a task cancelled before it started comes back as planned;
  - lifting a suspension notifies the owner, ending a hold notifies the unit managers;
  - a deadline the manager changes notifies the owner; a handover notifies the previous owner too, and a support
    person who becomes the owner is no longer listed as support;
  - requests still waiting when a task is completed are closed; a cancelled task's open actions are cancelled and its
    risks, actions and decisions leave the risk page and the reminders;
  - a hold's follow-up date cannot be in the past.
- **Richer sample data** (`run.py --demo`): six invented units with their managers and staff and about 90 tasks over
  the last twelve weeks and the next two — every state, late starts and finishes with their reasons, missed targets,
  overdue tasks with and without a reason, holds, a suspension, a returned and a reopened task, temporary solutions,
  proposals, requests of every kind, support staff, risks across the matrix with actions and decisions, and linked
  tasks for the critical path. Everything is written through the services, so the history and the seals are real.
- **English UI:** the remaining Turkish words (dashboard tiles, calendar, units, workload legend, "Opened (24)" style
  counts) are translated; the translation check now also finds Turkish words written without Turkish letters.
- **Every slip has its reason** (schema 7): a task started after its planned start asks for the reason when it is
  started; a task whose follow-up date or deadline passed asks for it at the next update (a passed deadline also
  for the next step and the follow-up date); finishing after the first deadline still needs a deadline reason — a late
  start never explains it. Each record keeps what was missed (start, target, deadline, finish); the new report "Geç
  başlama ve hedefler" lists late starts and missed targets, the delay reports count deadline reasons only. A
  suspension keeps its written reason.
- **The person doing the work fills in the work:** only a task's owner starts it, enters progress, the next step
  and the follow-up date, puts it on hold, reports a delay, makes a request and completes it. A manager plans,
  assigns, suspends, decides, approves, returns, cancels and reopens. A task a manager opens is planned at once (no
  approval, no "requested by" question: the person signed in opens it); a task staff propose waits for the plan
  approval. The Excel import still records what owners already did.
- **Excel files as finished reports:** title and what the file holds, the report's indicators, coloured header,
  striped rows, real numbers and percentages, colours as on screen, the report's note, landscape print on one page
  wide with the header on every page and page numbers; a chart sheet for delay reasons (Pareto), the cumulative flow
  and the unit / line / machine / person / category reports. The task list gets the same look (the import still
  reads it back).
- **Support staff, more requests, closing evidence, CSV / PDF and saved report versions** (schema 6):
  - a task can have support staff: they see it and add notes and files; the task stays its owner's;
  - staff can ask for a deadline change, handover, support, priority change, spare part, technical service, a stop
    or a cancellation; the unit manager decides, and an approved part / service / stop request opens an action for
    the manager;
  - Settings → Task rules: a photo or document can be required to close a task (never / critical and OHS tasks /
    every task);
  - every report can be downloaded as CSV (Excel reads the Turkish letters; a cell is never a formula) and PDF
    (header on every page, page numbers; no extra package), and saved as a version that never changes later;
  - [docs/STANDARD_COVERAGE.md](STANDARD_COVERAGE.md): where each of the standard's 100 analysis criteria is
    computed.
- **Flow, bottlenecks and closing quality** (the standard's stage 4): cumulative flow per week, the wait in every
  stage (plan approval, start, hold, suspension, closing approval, requests, decisions) with the stage waiting most,
  and closing quality (reopened tasks and rate, permanent / temporary solutions, approval time, the last four weeks'
  net backlog and intake coverage) — in the report engine, so the same on the desktop, the web and in Excel.
- **Risks, actions, decisions and dependencies** (schema 5; the standard's stage 3):
  - risk register on every task: category, probability and impact on the qualitative matrix (never a score),
    prevention, fallback, follow-up, remaining risk, status (open, under control, occurred, closed); a critical risk
    reaches the manager at once;
  - corrective / preventive actions with owner and deadline, done by the owner and verified by a manager; overdue
    actions are reminded;
  - management decisions a task waits for, decided by its manager;
  - dependencies (finish → start, start → start, finish → finish, start → finish, with a lag); cycles are refused,
    dates never move by themselves; critical path with floats in work days;
  - early warnings (plan start passed, deadline near with an open action, follow-up passed, revised twice, critical
    task waiting, prerequisite not finished, deadlines piling up on one person);
  - "Risk ve aksiyon" page (risk matrix, risks, actions, decisions, warnings, critical path) and a task-card tab,
    on the desktop and on the web.
- **Reports, dashboard and data quality** (the standard's stage 2):
  - one report engine for the desktop, the web and Excel: per unit / line / machine / person / category (open by
    state, completion, first-deadline success, given time, time to finish), plan versus actual, the delay and action
    report (first and current overrun, reason, source, action, follow-up; missing reasons in red) and delay reasons
    as a Pareto (each task counted once, cumulative share);
  - data quality center: ten rules with what to do, completeness (fields) and validity (records) kept apart;
  - management dashboard after the 'Genel durum' design: period / owner / machine / category filters, tiles with the
    previous period, weekly flow with open tasks, workload by state per person / unit / line / machine, a Gantt
    summary of the open high / critical tasks with the first plan, period performance and data quality;
  - the calendar marks the first deadline of a revised task.
- **Deadlines, delays and holds** (schema 4; the equipment team's tracking standard, stage 1):
  - first deadline fixed at assignment and never changed (DB guard); the current deadline changes only with a reason;
    on-time rates use the first deadline, so a revision never makes a late task on time;
  - every duration and delay in work days (Settings → Task rules: work week, holidays); the same day is 0;
  - delay records with the 16 standard reason codes, source, impact, action, action owner, follow-up and revised
    deadline; an overdue task without a record shows "reason missing"; finishing after the first deadline needs one;
  - new states: proposed (a staff member's own task, plan approved by the manager), on hold (an obstacle, with the
    waiting party), suspended (a manager's decision); hold periods are kept;
  - the manager chooses per task whether closing needs approval; staff proposals always do;
  - requests: the person doing a task asks for a new deadline or a transfer, the manager decides;
  - four priorities (low, normal, high, critical; the old "Öncelikli" is shown as "Yüksek"), requester, machine /
    equipment list, next action and follow-up date, closing result and permanent / temporary solution;
  - a save made on an older version of a task is refused (two people editing the same task);
  - escalation: unit manager after 7 work days late, management after 15 (settings), reason-missing and
    follow-up-passed reminders;
  - Excel import is all or nothing, never takes an old start date as the real start, keeps data-quality notes;
  - Panelim follows the standard's personal panel: open, done, overdue, due today, on hold, new; tasks in the order
    to do them; this week's deadlines; my tasks by state; plan / closing approvals and requests for managers.
- **Words for a maintenance team:** departments are called units (Birim) on screen, the department manager role
  is the unit manager, and the place list is called lines / areas (Hat / bölge). Only the wording changed; the data
  stays as it was. The sample data is a maintenance team with six invented units.
- **Lines / areas of a unit** (schema 3): a unit / line can be linked to the departments that work in it (one or
  several; none = shared by all). Departments page: the selected department's units, add / new / remove. The task
  form and the Excel import offer a department only its own and the shared units; a unit a department manager adds
  or a task brings in belongs to that department.
- **My panel (Panelim)**: the page the app opens on, for each user: newly assigned tasks (marked New), their
  overdue tasks and those due this week, unread notifications; for managers also the tasks waiting for their approval
  and the tasks they gave to others with whether the owner has seen them yet. On the desktop and on the web. Top
  management still opens on the management dashboard, which staff no longer see.
- **Notifications:** the "task assigned" notification names who gave the task; a notification counts as read once its
  owner opens or works on the task; an approval request closes for every approver once the task is decided. The web UI
  shows a card for each new notification and, if the user turns it on, a Windows notification while the tab is in
  the background.
- **Unit / line** (schema 2): the plant, unit or line within a department, picked from a list (Lists → Units /
  lines); tasks, reports and the dashboard can be filtered and grouped by it, on the desktop and on the web.
