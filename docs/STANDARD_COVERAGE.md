# Coverage of the tracking standard's 100 analysis criteria

The team's tracking standard (kept outside the repository) lists 100 analysis criteria in its §12. This table shows
where OPERIX computes each one. All durations are in **work days** (Settings → Task rules); rates show "—" when the
denominator is zero; every figure respects the user's row-level visibility (`tasks.sees`).

**Status:** ✅ implemented · 🟡 partly (the data is there, the view is a count, a flag or a filter rather than the
full analysis) · ⬜ not yet.

**Where:** `dash` = management dashboard (`services/analytics.py`) · `rep:<key>` = report engine
(`services/reports.py`; on screen, Excel, CSV, PDF, saved versions) · `quality` = data quality center
(`services/quality.py`, Q01–Q10) · `risks` = risk and action page (`services/risks.py`, warnings W1–W7) ·
`gantt` = calendar page · `facts` = per-task computed facts (`tasks.facts`).

## Volume and status (1–8)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 1 | Total tasks | ✅ | `rep:department` … `rep:category` "Toplam"; dash summary |
| 2 | Newly created | ✅ | dash tile "opened" (by creation date, with the previous period) |
| 3 | Completed | ✅ | dash tile "done" (by actual end); `rep:*` "Tamamlanan" |
| 4 | Open | ✅ | dash tile "open"; `rep:*` "Açık" |
| 5 | Waiting (on hold) | ✅ | `rep:*` "Bekleyen" (ON_HOLD / SUSPENDED) |
| 6 | Not started | ✅ | `rep:*` "Başlanmamış" (no actual start) |
| 7 | Cancelled | ✅ | `rep:*` "İptal"; the reason is mandatory (DB guard) |
| 8 | Completion rate | ✅ | `rep:*` "Tamamlanma" = done ÷ (done + open) |

## People and workload (9–24)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 9 | Tasks received per person | ✅ | `rep:owner` "Toplam" |
| 10 | New assignments in the period | 🟡 | assignment events are in the task history; no period report yet |
| 11 | Completed per person | ✅ | `rep:owner` "Tamamlanan" (owner at closing) |
| 12 | Open per person | ✅ | `rep:owner` "Açık"; dash workload chart |
| 13 | Actually in progress | ✅ | dash workload (in progress band); task list status filter |
| 14 | Waiting per person | ✅ | `rep:owner` "Bekleyen"; dash workload (hold band) |
| 15 | Not started per person | ✅ | `rep:owner` "Başlanmamış" |
| 16 | Carried over | 🟡 | dash tile "open" shows the count open at the end of the previous period |
| 17 | Workload share | 🟡 | dash workload chart shows each person's open work; the share % is not printed |
| 18 | Concurrent load | 🟡 | `risks` W7 (many deadlines for one person in the next 7 days) |
| 19 | Transfers | 🟡 | handover requests (TRANSFER) and owner changes are in the history; no report yet |
| 20 | Upcoming deadline density | ✅ | dash tile "soon"; Panelim "Yaklaşan"; `risks` W7 |
| 21–24 | Critical / high / normal / low tasks per person or machine | 🟡 | `rep:owner`, `rep:machine` "Yüksek / kritik açık"; lists filter by priority |

## Deadlines and duration (25–44)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 25 | Completion by priority | 🟡 | priority filter on every list; no per-priority report row yet |
| 26 | Delay by priority | 🟡 | `rep:delays` "Öncelik" column |
| 27 | Given-deadline distribution | 🟡 | `facts.given_days`; the average is reported, the histogram is not |
| 28 | Average given deadline (T0 − A) | ✅ | `rep:*` "Ort. verilen süre" |
| 29 | Average actual duration (B − A) | ✅ | `rep:*` "Ort. sonuçlandırma"; dash performance |
| 30 | Plan vs actual duration | ✅ | `rep:variance` (plan, actual, variance in work days) |
| 31–33 | Early / on time / late | 🟡 | `facts.on_time` and `late_first`; early and exactly-on-time are not split |
| 34 | First-deadline success | ✅ | `rep:*` "İlk termin başarısı"; dash "on time rate" |
| 35 | Revised-deadline success | 🟡 | `rep:delays` "Güncel aşım" (against T1) |
| 36 | Start delay | ✅ | a late start needs its reason; `rep:slips` (late starts and missed targets); `rep:flow` |
| 37 | Open task ageing | 🟡 | `facts.age_days`; no age-band report yet |
| 38 | Deadline revisions | 🟡 | every change is in the history with its reason; `risks` W4 counts revisions |
| 39 | Deadline extension (T1 − T0) | 🟡 | `rep:delays` shows first and current deadline side by side |
| 40 | Open overdue tasks | ✅ | `rep:delays` (first and current deadline separately); dash tile "overdue" |
| 41 | Total delay days | ✅ | `rep:*` "Gecikme (iş günü)"; `rep:pareto` days |
| 42 | Average delay | ✅ | dash performance "avg delay" |
| 43 | Maximum delay | 🟡 | `rep:delays` sorted by delay (the first row) |
| 44 | Delay rate | 🟡 | from `rep:*` "Geciken" ÷ "Açık"; not printed as a rate |

## Delays and follow-up (45–60)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 45 | Delay reasons | ✅ | `rep:pareto` (count per reason code) |
| 46 | Reason Pareto | ✅ | `rep:pareto` with the cumulative % and chart |
| 47 | Delay-day Pareto | ✅ | `rep:pareto` "Gecikme (iş günü)" and its cumulative % |
| 48 | Delay source | 🟡 | `rep:delays` "Kaynak"; not grouped |
| 49 | Internal / external delays | 🟡 | the source is recorded per delay; not grouped |
| 50 | Waiting time | ✅ | holds are recorded with start and end; `rep:flow` stages "Bekleme" / "Askı" |
| 51 | Repeated delays | 🟡 | `risks` W4 (deadline revised more than once) |
| 52 | Missing delay reason | ✅ | `quality` Q01; dash tile "missing" |
| 53 | Follow-up date passed | ✅ | `quality` Q02; `risks` W3; reminders |
| 54 | Open tasks not updated | ✅ | `quality` Q09 |
| 55 | Open corrective actions | ✅ | `risks` actions (open / late) |
| 56 | Completed actions | ✅ | actions DONE → VERIFIED |
| 57 | Activity per machine / line | ✅ | `rep:machine`, `rep:place` |
| 58 | Activity per category | ✅ | `rep:category` |
| 59 | Weekly / monthly trend | ✅ | dash trend (new, closed, open) |
| 60 | Data quality | ✅ | `quality` (completeness, validity, Q01–Q10), `rep:quality` |

## Planning (61–68)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 61 | General Gantt | ✅ | `gantt` (calendar page, web calendar) |
| 62 | Gantt per person | ✅ | `gantt` owner filter |
| 63 | Gantt per machine | 🟡 | `gantt` unit filter; no machine filter yet |
| 64 | Plan vs actual Gantt | ✅ | `gantt` light bar = plan, solid bar = actual |
| 65 | Revised-deadline Gantt | ✅ | `gantt` first-deadline marker against the current plan; dash mini Gantt |
| 66 | Task overlaps | 🟡 | visible in `gantt`; `risks` W7 |
| 67 | Deadline density calendar | 🟡 | `gantt` and `risks` W7; no day/week count view |
| 68 | Milestones | ⬜ | needs a milestone record |

## Risk (69–80)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 69 | Risk matrix | ✅ | `risks` 5 × 5 matrix (probability × impact) |
| 70 | Critical risks | ✅ | `risks` counts "critical" |
| 71 | Risks per machine | 🟡 | each risk belongs to a task with a machine; not grouped |
| 72 | Deadline risk | ✅ | `risks` warnings W1–W7 |
| 73 | Supply risk | 🟡 | risk category "Tedarik"; spare-part requests open a manager action |
| 74 | Production risk | 🟡 | risk category "Üretim"; stop requests open a manager action |
| 75 | OHS risk | 🟡 | risk category "İSG"; evidence can be required for critical / OHS tasks |
| 76 | Risk change | ✅ | every risk update is logged with the old and new level |
| 77 | Preventive actions | ✅ | `risks` actions with owner and due date |
| 78 | Risks that occurred | ✅ | risk status OCCURRED (with a note) |
| 79 | Residual risk | ✅ | residual probability / impact |
| 80 | Risks without an action | ✅ | `risks` counts "no_action" |

## Dependencies and flow (81–94)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 81 | Dependencies | ✅ | task links FS / SS / FF / SF with lag; cycles refused |
| 82 | Critical path | ✅ | `risks.critical_path` (CPM in work days) |
| 83 | Knock-on delay | 🟡 | `risks` W6 (prerequisite not finished); CPM end vs deadline |
| 84 | Float | ✅ | `risks.critical_path` "float" |
| 85 | Stage waiting | ✅ | `rep:flow` (per stage: waiting now, finished waits, average, median, longest) |
| 86 | Bottleneck | ✅ | `rep:flow` (the stage with the most waiting now is marked) |
| 87 | Dependencies between units | 🟡 | links work across units; not grouped |
| 88 | Net backlog | ✅ | `rep:closing` "net iş birikimi" (last 4 weeks) |
| 89 | Intake coverage | ✅ | `rep:closing` "iş karşılama oranı" |
| 90 | Closing capacity | ✅ | `rep:closing` "biten" per period (a count, not labour capacity) |
| 91 | Cumulative flow (CFD) | ✅ | `rep:flow` CFD chart (12 weeks) |
| 92 | Planned / unplanned | ⬜ | needs a task nature field (planned / breakdown) |
| 93 | Urgent work impact | ⬜ | needs the link between an urgent task and the changes it caused |
| 94 | Scope changes | 🟡 | every change with its reason is in the history; no report yet |

## Closing and management (95–100)

| No | Criterion | Status | Where |
|---:|---|:-:|---|
| 95 | Reopened tasks | ✅ | `rep:closing` count and rate |
| 96 | Temporary / permanent solution | ✅ | `rep:closing` (solution chosen at closing) |
| 97 | Closing verification | ✅ | closing approval per task; evidence rule (Settings → Task rules); `rep:closing` |
| 98 | Recurring problems | 🟡 | `rep:machine` counts; needs a problem code for the full analysis |
| 99 | Pending management decisions | ✅ | `risks` decisions (authority, target date, late) |
| 100 | Management action deadlines | ✅ | `risks` actions (open / late / done) |

## Summary

| Status | Count |
|---|--:|
| ✅ implemented | 62 |
| 🟡 partly | 35 |
| ⬜ not yet | 3 |

The ⬜ items and several 🟡 items need data the system does not collect yet (milestones, planned / breakdown nature,
problem codes, the cause of an urgent change). The other 🟡 items are report views over data that is already
recorded (assignments, age bands, priority rows, groupings by source or machine).
