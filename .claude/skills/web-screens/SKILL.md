---
name: web-screens
description: Look at the real web UI - screenshots of web pages on desktop (1440×900) and phone (390×844) size via headless Edge, with JS-error and login checks. Use after any web UI change, when the user reports a web problem, or asks to improve the web part.
---

# Web UI screenshots

```bash
PY=/c/Users/selim/miniconda3/envs/cv/python.exe
$PY tools/web_screens.py --out <scratchpad>/web                 # every menu page, desktop + phone (~1 min)
$PY tools/web_screens.py tasks calendar --phone --out <dir>     # a few pages, one size
$PY tools/web_screens.py --user ali.k --out <dir>               # another role (users of services/demo.py)
```
- Without `--db` it seeds an invented sample database (services/demo.py) in a temp folder; with `--db` it works on a
  **copy**. The real data is never touched.
- Page keys = menu keys (`operix/navigation.NAV`): dashboard, tasks, calendar, reports, audit_log, departments,
  picklists, users, settings, web_admin. Sub-routes work too (`tasks/overdue`, `tasks/id/3`, `reports/variance`).
  Server pages outside the app start with / (`/ca` = certificate install page); in Git Bash prefix the command
  with `MSYS_NO_PATHCONV=1` or the path is turned into a Windows path.
- Each line ends with `!` problems: JS exceptions, console errors, failed requests, `.msg.err` texts on the page, or
  the login screen. Exit code 1 if any page has a problem. A stalled capture is retried once automatically.
- Then **Read the PNGs** (save tokens: view the pages you changed + their `_phone` version). Look for: cut-off
  columns, wrapping buttons, empty areas, broken images, overlapping elements, phone layouts that need sideways
  scrolling.
- Output into the scratchpad, not the repo (`web_screens/` would be untracked clutter).
- Keep the existing visual style: fix layout problems, don't redesign.

## Desktop app too
`$PY tools/desktop_screens.py [pages] [--theme dark|light|both] [--size 1440x900] --out <dir>` — every desktop page
(offscreen Qt with the real Windows fonts, invented sample data). Use it for theme / layout work: check both themes,
cut-off values, cramped buttons, boxes whose text touches the border, columns that hide codes.
