---
name: sample-data
description: Create a sample database (invented company: departments, users of every role, tasks in every state) for testing or a demo, and explain how to open it. Use when the user says "örnek veri", "veriler yok", or a sample DB looks empty.
---

# Sample data

`operix/services/demo.py` — 4 departments, 12 users (every role), about 24 tasks: overdue, due soon, in progress,
waiting for approval, completed (on time and late), cancelled; dates around today. Everything goes through the real
services, so the history, seals and notifications are real.

Seed into a NEW / empty database (refused when users exist — keep it that way, never delete the user's file):
```bash
/c/Users/selim/miniconda3/envs/cv/python.exe run.py --demo --db sqlite:///C:/Users/selim/.operix/demo.db
```
Users (password `Demo1234`): `admin`, `yonetim` (management), `bakim.mudur` / `uretim.mudur` / `idari.mudur` /
`isg.uzman` (department managers), `ali.k`, `zeynep.a`, `emre.s`, `selin.c`, `burak.y`, `merve.t` (staff).
All names and tasks are invented.
