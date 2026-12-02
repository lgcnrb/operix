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
