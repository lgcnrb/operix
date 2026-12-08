# OPERIX — Illustrated User Guide
<!-- subtitle: A step-by-step guide to planning the maintenance team's tasks, getting them done, knowing why they slip, and managing them -->
<!-- note: The screenshots use invented sample data (the maintenance of a solar cell factory: the WET, DIFFUSION, POLY, ALD, PECVD, SCREEN and AGV units, each with its team leader, and a maintenance manager who follows every unit). Your screen shows your own unit, people, line and machine names. Names and task titles are data and stay in their own language. -->

<!-- group: For everyone -->
## 1. Quick start

If you only have a few minutes, read this chapter. In OPERIX every task follows the same path: **a manager opens
it → the owner does it → the manager approves it.** The **Your to-do** list at the top of **My panel**, the page
the app opens on, tells you everything that waits for you, first things first; just click a row.

| Step | Who | Where | Result |
|---|---|---|---|
| **1 · The task is opened** | Unit manager | Tasks → **New task** | Owner, priority, planned start and deadline are set; the **first deadline** is fixed and the owner is notified. |
| **2 · It is started** | Owner | Task card → **Start** | The task is *In progress*. If the planned start has passed, the reason for the late start is asked. |
| **3 · It is updated** | Owner | Task card → **Update** | Progress, the next step and the **follow-up date**. Blocked: **Put on hold**; a decision is needed: **Request**. |
| **4 · It is completed** | Owner | Task card → **Completed** | The actual end date and the work done. If closing approval was asked for, the task goes to the manager. |
| **5 · It is approved** | Unit manager | My panel → **Waiting for my decision** | The task closes and goes into the reports; if something is missing it is returned with a reason. |

**Five golden rules**

1. **The person doing the work fills it in.** Starting, progress, the next step, the follow-up date, holds and
   completion belong only to the task's owner. The manager plans, decides and approves.
2. **Every slip gets its reason when it happens.** A late start, a missed follow-up date, a passed deadline or a
   late finish: the app asks why and does not save without a reason.
3. **The first deadline never changes.** The deadline can be changed with a reason, but the first deadline stays;
   the on-time rate is counted against it.
4. **Nothing is deleted.** A task is cancelled, returned or reopened; every change is written into the task's
   history with who, when and why.
5. **Every duration is in work days.** Weekends and public holidays do not count as delay.

> **Rule:** The app stops a wrong entry before it is saved and tells you in a red message what to do (e.g. *The
> deadline (28.11.2026) has passed: enter the reason first*). Read the message; the answer is usually in it.

### What is where? (menu map)

| You want to | Go to |
|---|---|
| See what to do today | **My panel** → *Your to-do* |
| Open a new task (manager) / propose one (staff) | **Tasks** → **New task** / **Propose a task** (also on My panel) |
| Find a task | Search at the top [[Ctrl+K]] — task no, title, machine, person |
| Start, update, hold or finish a task | Double-click the task → the buttons at the bottom of the task card |
| Ask for a deadline change, transfer, support, parts, service | Task card → **Request** |
| See what waits for approval (manager) | **My panel** → *Waiting for my decision* or **Tasks** → *Waiting for approval* |
| See how the team is doing | **Management dashboard** |
| Timeline | **Calendar** |
| Risks, actions, decisions | **Risks and actions** |
| Reports and Excel / CSV / PDF | **Reports** |
| Unit, line / area, category and machine lists | **Units** and **Lists** |
| Users, backup, email, web, task rules | **Users** and **Settings** (system administrator) |
| This guide, change password, theme | Click your name at the bottom left |

## 2. Getting started

### Signing in

![The sign-in window](guide/en/01_login.png)

1. Type your user name and password and press **Sign in**.
2. On your first sign-in, or after your password was reset, the app asks for a new password: at least 8 characters.
3. After 5 wrong passwords the account is locked for 5 minutes; try again later or tell the system administrator.

> **Tip:** You can change your password at any time: click your name at the bottom left → **Change password**.

### The screen

- **Side menu:** the pages sit in four groups — *General* (My panel, Management dashboard, Tasks, Calendar, Risks
  and actions), *Records* (Reports, Audit log), *Definitions* (Units, Lists), *System* (Users, Settings). You see
  only the pages your role may open. [[Ctrl+B]] collapses the menu.
- **Top bar:** search ([[Ctrl+K]]), today's date, the **notification bell** (with the unread count) and the light /
  dark theme.
- **Colours:** at first the app looks **Same as Windows**: light / dark and the accent colour (the app icon too) come
  from Windows' *Personalisation → Colours* and change with it. For another theme, *Settings → General → Theme*.
- **Page title:** the page's buttons on the right and **ⓘ** (a short help for that page).
- **Bottom left:** your name and role; click it for *Settings, theme, keyboard shortcuts, User guide, Change
  password, Sign out*.

### Roles — who may do what?

| | Staff | Unit manager | System administrator |
|---|---|---|---|
| Open a task | propose | ✓ | ✓ |
| Assign the owner, change the plan and deadline | — | ✓ | ✓ |
| Start, update, hold, complete | own task | own task | own task |
| Enter a delay reason, open a request | own task | own task | own task |
| Approve, return, suspend, cancel, reopen | — | ✓ | ✓ |
| Which tasks they see | assigned to them and those they support | all | all |
| Management dashboard, reports, audit log | — | ✓ | ✓ |
| Lists (category, line, machine) | — | ✓ | ✓ |
| Units, users, settings, backup | — | — | ✓ |

> **Note:** The system administrator sets each person's role and unit. A unit manager sees every task; with a unit
> chosen they manage (open, assign, approve) that unit's tasks, without a unit every unit's. The system administrator
> can also choose which pages a user may open.

## 3. Key ideas

**Unit:** a part of the maintenance team (e.g. Mechanical, Electrical). Each unit has a **unit manager** who opens,
assigns and approves its tasks. **Line / area:** where the work is done (e.g. a press line, the boiler room).
**Machine / equipment:** the machine the work is on. All three are picked from lists, never typed, so the reports
never show the same thing spelt two ways.

### The states of a task

| State | Meaning | Who moves it on |
|---|---|---|
| **Waiting for plan approval** | Proposed by staff; planned once the unit manager approves the plan. | Unit manager |
| **Planned** | Opened, the owner is known, the first deadline is fixed. | Owner: **Start** |
| **In progress** | Being done; the owner enters progress, the next step and the follow-up date. | Owner: **Update**, **Completed** |
| **On hold** | Blocked (parts, service, another unit); the deadline keeps running. | Owner: **Resume** |
| **Suspended** | Stopped by a manager's decision; the reason is recorded. | Unit manager: **Resume** |
| **Awaiting approval** | The owner finished; if closing approval was asked for, it goes to the manager. | Unit manager: **Approve** / **Return** |
| **Completed** | Closed; it goes into the reports and the archive. | — (**Reopen** if needed) |
| **Cancelled** | Never deleted; cancelled with a written reason. | — (**Reopen** if needed) |

An open task past its deadline is also marked **Overdue**; this is not a state but a computed warning.

### Dates

- **Planned start** and **deadline**: when the task should start and end.
- **First deadline**: the deadline fixed when the task is assigned; it never changes. The on-time rate is counted
  against it.
- **Current deadline**: a deadline changed with a written reason. Delay is shown against it as well.
- **Follow-up date**: the target date of the next step — the task's interim target. When it passes, the reason is
  asked.
- **Actual start / end**: the day the work really started and ended; entered by the owner, never a future day.

### Work days

All durations and delays are counted in **work days**: weekends and the public holidays entered under *Settings →
Task rules* do not count. The same day is 0. Example: a task due on Friday and finished on Monday is **1 work day**
late.

### Priority and closing approval

Priority is **Low, Normal, High** or **Critical**. When opening a task, the manager chooses with the **Send it to me
for approval when completed** box whether its closing comes to them for approval. Tasks proposed by staff always
come for approval.

### Delay reasons (codes)

Every delay gets a reason code; the reports show the most frequent reasons by these codes.

| Code | Reason | Code | Reason |
|---|---|---|---|
| G01 | Spare part shortage | G09 | No technical solution found |
| G02 | Purchasing process | G10 | Insufficient deadline planning |
| G03 | Supplier delivery | G11 | Change of priority |
| G04 | Technical service | G12 | Depends on another task / unit |
| G05 | Management / budget approval | G13 | Missing technical information / documents |
| G06 | Not enough staff | G14 | Lack of follow-up |
| G07 | Workload | G15 | Change of scope |
| G08 | Waiting for a production stop | G16 | Other |

## 4. Lesson: a task's journey, step by step

This chapter is written for newcomers. It follows one task from opening to closing. Each step says **who**,
**when**, **what to do** and **what you will see**. Go through it once from start to finish; every task works the
same way.

> **Example:** **Ayşe Yılmaz**, team leader (unit manager) of the WET unit, gives **Ali Koç** the task **TX-2 banyo
> pompası salmastra değişimi** (replacing the pump seal of bath TX-2) on line B. The task is High priority and takes
> 3 days.

### 1 · The manager opens the task

**Who:** the unit manager. **When:** as soon as the work is known.

1. Press **Tasks → New task** (**New task** on My panel does the same).
2. Write a short, clear **Task description**: what and where. Put the scope and the points to watch in
   **Description**.
3. Select the **Responsible engineer**. Their unit appears automatically. Select an assigned line and, for machine-specific work, one of the machines assigned on that line. Leave the machine empty for line-wide work.
4. Enter the **Start** and **Deadline**. To see the closing yourself, leave **Send it to me for approval when
   completed** ticked.
5. Press **Save**.

![The new task form](guide/en/06_task_form.png)

- **On screen:** the task is *Planned*; the first deadline is fixed.
- **For the owner:** the task appears on Ali's My panel marked **New**, the bell count goes up, a card pops up in
  the corner of the screen; if email is set up, an email goes out too.

### 2 · The owner sees the task

**Who:** the owner. **When:** on opening the app.

At the top of My panel there is the **Your to-do → Newly assigned task** row. Click it and read the task. Once you
open it, your manager sees under *Tasks I assigned* that you **have seen it**.

![Staff's My panel](guide/en/02_home_staff.png)

### 3 · Start

**When:** when you actually start the work.

1. Press **Start** on the task card.
2. The **start** date is today; if you started earlier, pick that day.
3. If you start after the planned start, a **reason code** and a **description** are asked at the bottom (e.g. *G07 ·
   Workload — the previous breakdown job ran long*).

![Starting a task](guide/en/08_start.png)

- **On screen:** the task is *In progress*. The late-start reason goes into the *Late starts and targets* report.

### 4 · Update

**When:** as the work goes on, at the latest when the follow-up date comes.

1. Press **Update**.
2. Move the **Progress** slider (e.g. 60%).
3. In **Note**, write what was done and what is left (optional; it goes into the task's notes).
4. Enter the next step in **Next action** and its target date in **Follow-up**.

![Update](guide/en/09_update.png)

> **Tip:** The follow-up date is the task's interim target. If it passes, the next update asks why; so give a
> realistic date.

### 5 · When something blocks the work

- **Waiting for parts, a service or another unit:** **Put on hold**. Write the reason, who you are waiting for and a
  follow-up date. Your manager is notified. When the block is gone, press **Resume** and write how it was solved.
- **A manager has to decide:** **Request** (deadline change, task transfer, support staff, priority, spare part,
  technical service, stop, cancellation). The task stays as it is until there is a decision.

![Putting a task on hold](guide/en/10_hold.png)

### 6 · When the deadline passes

When the deadline passes the task becomes **Overdue** and *Delay reason missing* shows on My panel. On the next
**Update** the app asks for the reason first: **reason code**, **description**, the **next step** to recover and a
**follow-up date**.

![Updating after the deadline](guide/en/14_update_late.png)

> **Caution:** A delay without a reason shows red on the management dashboard and in the reports; after 7 work
> days the unit manager is warned, after 15 work days every manager (changeable in Settings).

### 7 · Completed

**When:** when the work is done.

1. Press **Completed**.
2. Pick the **end date** (today or earlier).
3. **Result**: write what you did (required). **Solution**: permanent or temporary?
4. If it ends after the first deadline and no reason was entered before, the delay reason is asked too.

![Completed](guide/en/13_complete.png)

- **On screen:** if closing approval was asked for, the task is *Awaiting approval* and the manager is notified;
  otherwise it is *Completed* straight away.

### 8 · The manager approves

Ayşe's My panel shows **Your to-do → Task waiting for closing approval**. She opens the task and checks the result,
the notes and the files:

- If it is fine, **Approve**: the task is *Completed* and Ali is notified.
- If something is missing, **Return** with the reason: the task is *In progress* again and lands on Ali's list as a
  *Returned task*.

![A task waiting for approval, as the manager sees it](guide/en/16_task_card_approve.png)

### Check yourself

| Question | Answer |
|---|---|
| Can my manager start my task? | No. Only the owner starts, updates and completes a task. |
| I won't make the deadline; can I change it myself? | No. Open **Request → Deadline change**; your manager decides. The first deadline stays anyway. |
| I'm waiting for a part. What do I do? | **Put on hold**; if needed, open **Request → Spare part**. |
| The deadline passed but I'm still working; why can't I save? | Enter the reason for the delay, the next step and a follow-up date first. |
| I pressed Completed by mistake. | Tell your manager: if it awaits approval they return it; if it was approved they reopen it. |

## 5. My panel

The app opens on My panel every time. My panel shows only what
concerns you and is laid out for your role.

**Your to-do** — the list at the top. Each row has a count, what it is, and **one sentence on what to do**; click
the row to open its page. An empty list means nothing waits for you.

| Who | What appears in the list |
|---|---|
| Staff | delay reason missing, follow-up date passed, returned task, task to start, due today, newly assigned task, an action assigned to you |
| Unit manager | proposal waiting for plan approval, task waiting for closing approval, request waiting for a decision, a delay without a reason in the team, a task without an owner, an action to verify, an overdue management decision |
| System administrator | all of the above and what the setup still needs: units, unit managers, users without a unit, holidays, backup, email |

### Staff's My panel

Tiles (my open tasks, completed, overdue, due today, on hold, newly assigned), **My priority tasks** (in the order to
do them), **My notifications**, this week's workload and the tasks by state.

![Staff's My panel](guide/en/02_home_staff.png)

### The manager's My panel

A manager without tasks of their own sees no empty tiles: **Waiting for my decision** comes first on the left —
grouped under *Plan approval*, *Closing approval* and *Requests*; a request shows who asked, the requested value and
**the whole reason**. On the right **My notifications** and **Tasks I assigned** — what you gave to whom, whether the
person **has seen it** (*Not seen yet* / *Seen · 2 hours ago*), and how much time is left. On a wide screen *Your
to-do* sits in two columns.

![The unit manager's My panel](guide/en/03_home_manager.png)

### The system administrator's My panel

What the setup still needs is in the list too; once it is all done the app is ready for use.

![The system administrator's My panel](guide/en/04_home_admin.png)

<!-- group: For the people doing the work -->
## 6. The task list and the task card

### The task list

The tabs at the top: **Open, Assigned to me, Overdue, Due soon, On hold, Waiting for approval, Completed,
Cancelled, All.** Narrow down by unit, line, owner, priority and category; type a task no, machine or word in the
search box. Double-click a row to open the task card. **Export to Excel** gives the visible list as a finished
Excel report.

![The task list](guide/en/05_tasks.png)

### The task card

At the top the task's name, state and priority; below it the facts: owner, opened by, first and current deadline,
planned and actual dates, durations (work days), next action and follow-up date, closing approval, support staff,
progress. Tabs: **Description, Notes, Delays and holds, Requests, Files, Risks and actions, History.**

![The task card (as the owner sees it)](guide/en/07_task_card.png)

At the bottom **only the buttons of what you may do** are shown. For the owner: **Start, Update, Put on hold,
Resume, Report a delay, Request, Completed.**

> **Tip:** Everything written in the **Notes** tab is kept; it is the easiest way to tell your colleagues and your
> manager about the work. Photos, PDF and Excel files can be added under **Files** (up to 25 MB).

> **Note:** If someone else changed the task after you opened the card, your save is refused and the card reloads
> as it is now; nobody's change is lost silently.

## 7. Starting and updating

### Start

Press **Start** on the day you begin. The date can be today or an earlier day, never a later one. If you start after
the planned start, the reason for the late start is asked.

![Starting a task](guide/en/08_start.png)

> **Note:** If you enter progress on a task that was not started yet, the app starts it too.

### Update

The update is the task's pulse: **progress**, **what was done**, **the next step** and **the follow-up date**. Your
manager can tell where the task stands without opening it.

![Update](guide/en/09_update.png)

- If the follow-up date has passed, the reason is asked first (*Follow-up target missed*).
- If the deadline has passed, you first enter the reason, the next step and a new follow-up date (*Deadline
  passed*).

## 8. Blocks, delays and requests

### Put on hold and Resume

If the task cannot move, **Put on hold**: the reason (e.g. *Waiting for a spare part*), who you are waiting for (e.g.
*Supplier*) and a follow-up date. The deadline does not stop; the time on hold is recorded separately and shows in
the reports. When the block is gone, **Resume** and write how it was solved; your manager is notified.

![Putting a task on hold](guide/en/10_hold.png)

### Report a delay

If you know before the deadline that you will be late, record it in advance with **Report a delay**:

- **Reason** (G01–G16) and **description**,
- **Source**: internal (within the team) or external (supplier, another unit), and who,
- **Impact** (e.g. *Line 1's planned stop moved*),
- the **action** to recover, the **action owner** and a **follow-up date**,
- if needed a **Revised deadline**: you suggest a new deadline; it goes to your manager as a deadline-change request.

![Report a delay](guide/en/11_delay.png)

Once the deadline has passed, the delay reason is asked anyway on **Update**:

![Updating after the deadline](guide/en/14_update_late.png)

The **Delays and holds** tab holds all of the task's delay records (late start, missed follow-up target, passed
deadline, late finish) and its hold periods.

![The Delays and holds tab](guide/en/15_task_card_history.png)

### Request

Anything that needs your manager's decision is asked for with **Request**; the task stays as it is until there is a
decision.

| Request | When | If approved |
|---|---|---|
| Deadline change | The deadline cannot be met | The current deadline changes; the first deadline stays |
| Task transfer | Someone else should do the task | The owner changes; both people are notified |
| Support staff | A second person is needed | The person is added to the task as support |
| Priority change | The task's priority is wrong | The priority changes |
| Spare part / Technical service | A part or a service is needed | An action is opened for the manager |
| Stop | A production stop is needed | An action is opened for the manager |
| Cancellation | The task is no longer needed | The task is cancelled with the reason |

![Request](guide/en/12_request.png)

> **Note:** A second request of the same kind cannot be opened while one waits for a decision. When the task is
> completed or cancelled, its waiting requests close by themselves.

## 9. Completing a task

1. Press **Completed** and pick the **end date**.
2. **Result**: write what was done — clearly enough for the next person to read and understand.
3. **Solution**: *Permanent solution* or *Temporary solution*. Tasks closed with a temporary solution show in the
   *Closing quality* report.
4. If it ends after the first deadline and no reason was entered before, the delay reason is asked too.

![Completed](guide/en/13_complete.png)

> **Caution:** In *Settings → Task rules* the system administrator can ask for **evidence** to close a task (for
> critical and safety tasks, or for every task). Then add a photo or a document under **Files** before completing.

If approval was asked for, the task is *Awaiting approval*. If your manager returns it, the task is *In progress*
again and **Returned task** shows on My panel: fix what the manager's note says and press **Completed** again.

## 10. Proposing a task

Staff can propose work they noticed themselves: **Tasks → Propose a task** (or **Propose a task** on My panel). Enter
the description, category, place, planned start and deadline; the task is assigned to you and is **Waiting for plan
approval**.

- If the unit manager approves the plan, the task is *Planned* and the first deadline is fixed at that moment.
- If they reject it, the reason is recorded and you are notified.
- The closing of a proposed task always goes to the manager for approval.

> **Tip:** Until the plan is approved you can edit or withdraw your proposal yourself.

<!-- group: For managers -->
## 11. Opening and assigning tasks

Open the task with **Tasks → New task**. For a good task record:

- The **Task description** is clear at a glance: *what* and *where* (e.g. `Compressor K-2 oil and filter change`).
- The **Owner** is one person; if they need help, add someone later as **Support staff**.
- The **Deadline** is realistic: the first deadline is fixed once, and the on-time rate is counted against it.
- With a **Line / area** and **machine** picked, the reports can be split by machine and line too.
- **Send it to me for approval when completed**: leave it ticked for tasks whose closing you want to check.

![The new task form](guide/en/06_task_form.png)

A task you open is **Planned** at once; it needs no approval and there is no *requester* to fill in (you opened
it). The owner is notified. Watch on **My panel → Tasks I assigned** whether the person has seen it.

### Changing the plan

**Edit** on the task card: description, unit, owner, priority, place, machine, dates and closing approval. If the
**deadline** changes, a reason is required; the first deadline stays and the owner gets a *Deadline changed*
notification. If the owner changes, the task is assigned to the new owner and the previous owner is told the task
was handed over.

> **Rule:** The manager does not fill in the work itself (start, progress, next step, follow-up date, hold,
> completion). Those fields belong to the person doing the work; the manager plans, decides and approves.

## 12. Approvals and decisions

Everything that waits for your decision is under **My panel → Waiting for my decision** and is counted in **Your
to-do**.

| Waiting | What you do |
|---|---|
| **Plan approval** (staff's proposal) | Review it, edit it if needed; **Approve the plan** or **Reject** (with a reason). |
| **Closing approval** | Check the result, notes and files; **Approve** or **Return** (with a reason). |
| **Request** | Approve it in the task card's **Requests** tab, or reject it with a reason. The chosen request's reason shows in full below the table. |

![A task waiting for approval](guide/en/16_task_card_approve.png)

- **Approve:** the task is *Completed* and goes into the reports; the owner is notified.
- **Return:** the task is *In progress*, the end date is cleared (it stays in the history); the owner is notified
  with your note.
- **Approving a request:** the deadline / owner / priority changes by itself; for spare part, service and stop
  requests an **action** is opened for you (*Risks and actions* page).

## 13. Suspend, cancel, reopen, support

| Action | When | What happens |
|---|---|---|
| **Suspend** | To stop a task by a decision (e.g. the production plan changed) | The task is *Suspended*; a reason is required and the owner is notified. The first deadline does not change. |
| **Resume** (a suspended task) | When the decision is lifted | The task goes on where it stopped; the owner is notified. |
| **Cancel task** | The task is no longer needed | A reason is required. The task is not deleted; its open requests and actions close. |
| **Reopen** | A finished problem came back, or the cancellation was a mistake | A reason is required; if the deadline has passed, a new deadline is asked. The owner is notified. A task that never started returns as *Planned*. |
| **Support staff** | The owner needs help | The person sees the task and adds notes and files; the task stays with its owner. |

> **Caution:** A reopened task that ends after its first deadline still needs a delay reason; the first deadline
> never changes.

## 14. Management dashboard

The whole team on one page. At the top the **period** (this week, this month, the last 3 months…), **owner**,
**machine** and **category** filters; every tile and chart is computed for them.

![Management dashboard](guide/en/17_dashboard.png)

- **Tiles:** open tasks, completed, overdue, deadlines due soon, waiting for a decision, delay reason missing —
  with the change from the previous period below. Click a tile to list those tasks.
- **Weekly activity:** tasks opened, finished and still open at the end of each week (last 12 weeks). If the open
  line keeps rising, the team cannot keep up with incoming work.
- **Workload:** open tasks per person / unit / line / machine, coloured by state.
- **Open high and critical tasks:** a timeline against the first plan.
- **Period performance and data quality.**

> **Tip:** Completion rate = completed ÷ (completed + open). First-deadline success is the share of finished tasks
> that ended on or before their **first** deadline; revising deadlines does not improve it.

## 15. Calendar

One row per task. The **bar shows the plan**; its dark part and the percentage show the **progress**, the thin line
under it **what really happened** (up to today while the task runs).

- **The colour tells the state:** blue in progress, yellow on hold / waiting for approval, green completed, red
  overdue. Suspended and on-hold tasks are **hatched**, proposals waiting for approval have a **dashed** outline.
- **Markers:** ◆ the follow-up date (red once passed), a grey line the first deadline (if the deadline was revised),
  a red dashed line the delay, the red vertical line and the red day in the date row today. A bar running past the
  visible range shows ‹ › at its edge.
- **On the left of the row** a priority dot (yellow high, red critical) and, if late, "N work days late".
- **Grouping:** group by unit, owner or line / area; each group starts with its number of tasks and overdue tasks.
- **Any range:** the buttons at the top show *1 week, 2 weeks, a month, 3 months, 6 months* or *1 year*; or pick
  the **start and end date** to open any range. ‹ › move by half of what is shown, *Today* brings today into view.
- **With the mouse:** drag the time line to move it; **Ctrl + wheel** zooms in / out keeping the date under the
  mouse in place, **Shift + wheel** moves. On the keyboard ← → move, + / − zoom. The web works the same way.
- The date row stays on top while the list scrolls; narrow it by unit and owner. Hover over a row for a summary of the task (priority, progress, next action, follow-up date, days left or
  late). Double-click, or pick a row with the arrow keys and press Enter, to open the task card.

![Calendar](guide/en/18_calendar.png)

## 16. Risks and actions

![Risks and actions](guide/en/19_risks.png)

- **Risks:** possible events that have not happened yet. Probability and impact are picked; the level comes from a
  5 × 5 **matrix** (Low, Medium, High, Critical). A critical risk notifies the manager at once. A risk is updated
  as *under control*, *happened* or *closed*; the remaining risk is entered separately.
- **Actions:** corrective / preventive work: who does what by when. The action owner marks it **Done** and the
  task's manager **verifies** it. Overdue actions are reminded to their owner.
- **Decisions:** management decisions the task waits for, who will make them and by when.
- **Dependencies and the critical path:** a task's prerequisite is added from the task card (finish → start, start →
  start…). Tasks with zero slack are on the critical path.
- **Early warnings:** tasks past their planned start, past their follow-up, revised twice, or with an unfinished
  prerequisite, and deadlines piling up on one person.

## 17. Reports

The reports are listed on the left in three sections: **By group**, **Time and delay**, **Process and quality**.
Pick one and the right side shows what it answers, four figures, its chart if it has one, and its table.

- **Period and unit:** choose a period (*This month, Last month, Last 3 months, This year, All time*) and a unit at
  the top right. A period covers the tasks opened, worked on or finished between its dates. The chosen scope is
  written at the head of the report, in the files and in a saved version.
- **Preview:** the report as it will be printed opens as A4 portrait pages: the title and what it answers, scope
  boxes (period, unit, tasks in scope), four figure cards, the table (its header on every page, rows in alternating
  shades) and the note; the report's name at the top of every page, the time it was generated and *Page 1 / 3* at
  the bottom. **Print** it or **Save as PDF** from there. On the web the preview opens in a new tab as a sheet of
  paper; the browser's print window also saves a PDF.
- **Export:** an Excel, CSV or PDF file.
- **Save version:** keeps the report as it is now as a version that never changes; open, preview or export it from
  *Saved versions*.

| Report | What it shows |
|---|---|
| Unit / Line / Machine / Staff / Category | Total, completed, open (not started, in progress, on hold, overdue), completion, first-deadline success, average durations |
| Planned / actual duration | The planned and actual duration of every finished task, and the variance (work days) |
| Delays | Tasks past their deadline and tasks finished late: first and current overrun, reason, source, action, follow-up |
| Delay reasons | The reasons from most to least frequent, with the cumulative share (Pareto) |
| Late starts and targets | Tasks started late and follow-up targets missed, with their reasons |
| Flow and bottlenecks | The tasks waiting now and the waiting times at each stage, the bottleneck, the cumulative flow, arrived and finished tasks per week, the lead time |
| Closing quality | Reopened tasks, permanent / temporary solutions, approval time, backlog |
| Data quality | Records that need fixing, and what to do |

![Delay reasons (Pareto)](guide/en/20_reports.png)

![The Delays report](guide/en/21_reports_delays.png)

![The report preview: as it will be printed](guide/en/21_reports_preview.png)

The **Flow and bottlenecks report** shows where work waits:

- **Figures:** finished per week (the average of the last 4 weeks, beside the arrivals; red when more arrive),
  lead time (the median from opening to finish, with the working time), the bottleneck and the work in progress.
- **Stages:** the main line (*Plan approval → Start → Closing approval*) and the stops on the way (*block,
  suspension, request and management decision*) as cards: how many tasks wait there now, for how long on average
  and at most, and their share of everything waiting. The stage where most tasks wait carries a red **Bottleneck**
  tag. Hover a card to see the finished waits (average, median, 85 % limit).
- **Cumulative flow:** the tasks in each state at every week end, stacked; when the middle bands (not started, going
  on, waiting for approval) widen, work is piling up.
- **Arrived and finished tasks:** the tasks opened and finished each week side by side; if more keep arriving, the
  backlog grows.
- The table is the detail of every stage: the waits now and the finished ones, the median and the **85 % limit**
  (the time 85 of every 100 finished waits did not exceed). The *Start* wait counts from the planned start; a task
  whose start has not come yet is not waiting.

![The Flow and bottlenecks report: stages, cumulative flow, arrived and finished tasks](guide/en/21_reports_flow.png)

> **Tip:** The Excel file is a finished report: title, indicators, coloured table, a chart sheet, A4 portrait
> printing and page numbers are ready. Print it and take it to the meeting.

> **Note:** A task count is not a performance score. The reports are there to show where work gets stuck, not to
> compare people.

<!-- group: System administrator -->
## 18. First setup

On a new installation go in this order. The **Your to-do** list on My panel tells you what is still missing.

### 1 · Units and lines

Open the units on the **Units** page (e.g. Mechanical, Electrical) and pick a **unit manager** for each. Select a
unit to see its lines / areas on the right: pick one from the list and press **Add**, or open a new one with **+**. A
line can belong to several units; a line linked to no unit is shared.

![Units](guide/en/22_departments.png)

### 2 · Users

**Users → New user**: name, user name, role, **unit** and email. The unit decides which tasks the person sees. If
they will sign in from the web, give them **web access**. Deactivate accounts when people leave.

As admin, select the engineer, open **Engineer responsibilities**, select a line and machine, then press **Assign responsibility**. Repeat for additional lines or machines. Removing an assignment preserves earlier tasks. To correct a closed task, open **Edit task** as admin and record the reason.

![Users](guide/en/23_users.png)

### 3 · Lists

**Lists**: task categories, lines / areas and machines. Different spellings of the same thing (*Bakım / bakim /
BAKIM*) can be merged; the tasks using that name move to the single spelling.

![Lists](guide/en/24_picklists.png)

### 4 · Task rules

**Settings → Task rules and security**: work days, **public holidays**, the due-soon warning, after how many days
delay warnings go to the unit manager and to every manager, and the closing-evidence rule.

![Task rules](guide/en/25_settings_rules.png)

> **Caution:** Enter the holidays at the start of every year. Otherwise holidays count as work days and delays look
> larger than they are.

## 19. Importing a task plan from Excel

If you have a task plan kept in Excel: **Tasks → Import from Excel**.

1. Choose the file. What each row will become is **shown first**; nothing is saved until you press **Import**.
2. Match the **owner codes** to users (remembered for the next import).
3. Check or change the date suggested for rows without a deadline.
4. Press **Import**. The import is done completely or not at all.

- Rows that look *Completed* but have no end date come in as *In progress*.
- Importing the same file again does not duplicate tasks.
- An empty **template** (with its drop-down lists) is downloaded from the same window.

## 20. Backup, email and web

### Data and backup

Every day, on its first start, the app takes an **automatic backup** of the database and keeps the last 14.
Under **Settings → Data and backup** you can take a backup by hand, have backups copied to a second disk as well,
and restore a backup.

![Data and backup](guide/en/26_settings_data.png)

> **Rule:** A backup kept on the computer's own disk is lost when that disk fails. Make sure the second copy is on
> another disk or a network folder.

### Email notifications

**Settings → Notifications and background**: with an SMTP server entered, assignment, delay and approval
notifications go out by email too; a daily management summary and a weekly Excel report can be sent. Check the
settings with **Test email**.

### Web and phone

**Settings → Web server**: the computer running the app opens it to phones, tablets and other computers on the same
network, in the browser. The same data, the same rules. Only users given **web access** can sign in.

![Web server](guide/en/27_settings_web.png)

- If the browser says *your connection is not private* the first time, install the **certificate** on the device
  from the link on the sign-in page.
- If you press **Turn on desktop notifications** on the web, new tasks arrive as Windows notifications even while
  the tab is in the background.
- The database lives on one computer; other computers do not share the file, they connect with a browser.

## 21. Manager checklist

| When | Who | What |
|---|---|---|
| Every day | Unit manager | My panel → *Your to-do*: approvals, requests, delays without a reason |
| Every day | Unit manager | *Tasks I assigned*: who has not seen their task yet |
| Every week | Unit manager | Management dashboard: overdue tasks, weekly activity, workload |
| Every week | Unit manager | Risks and actions: overdue actions, actions to verify, decisions waiting |
| Every month | Unit manager | Reports: delay reasons (Pareto), closing quality, flow and bottlenecks; save a version |
| Every month | System administrator | Data quality report; staff who left / joined; the backup is on a second disk |
| Start of every year | System administrator | Public holidays; tidy the lists (category, line, machine) |

<!-- group: Help -->
## 22. Common situations

| Message or situation | What to do |
|---|---|
| *The task starts … work days after its planned start (…): enter the reason for the late start* | Fill in the reason code and description at the bottom of the **Start** window. |
| *The deadline (…) has passed: enter the reason first* | On **Update**, enter the reason code, description, next step and follow-up date. |
| *The follow-up date (…) has passed: enter the reason first* | Enter the reason and give a new follow-up date. |
| *The task ends after its first deadline (…): enter the delay reason* | Pick the delay reason in the **Completed** window. |
| *Only the owner starts the task* | The owner starts it. If the owner should change, the manager changes it with **Edit**, or the owner opens **Request → Task transfer**. |
| *Closing this task needs evidence: add a photo or document first* | Add a photo or document in the **Files** tab, then complete. |
| *This task already has a request of the same kind waiting for a decision* | Wait for the manager's decision; its state shows in the card's **Requests** tab. |
| *Someone else changed this task after you opened it* | The card reloaded; look at the change and save again. |
| *The deadline (…) has passed: enter a new deadline for the reopened task* | Pick a later deadline in the **Reopen** window. |
| Notifications do not arrive | Notifications on My panel always arrive. For email, your address must be on record and email set up. |
| I cannot see a page | Your role may not allow it; ask the system administrator. |
| My account is locked | Wait 5 minutes, or have the system administrator reset your password. |

## 23. Shortcuts

| Key | What it does |
|---|---|
| [[Ctrl+K]] | Search: menu, task, person, unit |
| [[Ctrl+1]] … [[Ctrl+9]] | Go to the pages in the menu |
| [[Ctrl+B]] | Collapse / expand the side menu |
| [[Ctrl+F]] | Search the open page |
| [[F5]] | Refresh the page and the warnings |
| [[F1]] | Keyboard shortcuts |
| [[Enter]] | Open the selected record, save the form |
| [[Esc]] | Close the search / a pop-up |
| [[Ctrl+C]] | Copy the selected rows of a table |
| [[/]] | Search for a section in this guide |

## 24. Glossary

| Word | Meaning |
|---|---|
| **Action** | Work to reduce a risk or recover a delay: who does what by when. |
| **Closing approval** | The manager's check of a completed task. |
| **Critical path** | Linked tasks where one delay delays the whole chain. |
| **Current deadline** | A deadline changed with a written reason. |
| **First deadline** | The deadline fixed when the task is assigned; it never changes. |
| **Follow-up date** | The target date of the next step; the task's interim target. |
| **Line / area** | Where the work is done. |
| **On hold** | A task that cannot move because of a block reported by the person doing it. |
| **Opened by** | The person who opened the task (a manager, or the staff member who proposed it). |
| **Pareto** | Reasons sorted from most to least frequent; a few reasons explain most delays. |
| **Permanent / temporary solution** | Picked when closing; temporary solutions are followed in the closing quality report. |
| **Request** | Something that needs the manager's decision (deadline, transfer, support, parts…). |
| **Seal** | The protection that shows the history, notes and audit log were not changed. |
| **Support staff** | A person helping with the task; they see it and add notes and files, the task stays with its owner. |
| **Suspended** | A task stopped by a manager's decision. |
| **Unit** | A part of the maintenance team (Mechanical, Electrical…). |
| **Work day** | A day that is not a weekend or holiday; every duration is counted in them. |
