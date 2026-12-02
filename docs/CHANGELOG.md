# Release notes

Newest first. "Schema N" means the database is upgraded to version N automatically on the first start, after a backup.

## 0.1.0 (not released yet)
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
- **Words for a maintenance team:** departments are called units (Birim) on screen, the department manager role
  is the unit manager, and the place list is called lines / areas (Hat / bölge). Only the wording changed; the data
  stays as it was. The sample data is a maintenance team with four invented units.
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
