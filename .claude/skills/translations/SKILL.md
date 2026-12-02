---
name: translations
description: Add English translations for new Turkish UI texts (desktop and web) and fix i18n test failures. Use after adding or changing any user-visible Turkish string.
---

# Translations (Turkish UI → English)

- Turkish is the source language in the code. English lives in `operix/i18n_en_ui.py` (UI) and `operix/i18n_en.py`
  (core messages); both are loaded. One line per text: `Türkçe metin || English text`, appended at the end of `DATA`.
- `python tools/i18n_extract.py` lists Turkish texts without an English entry (it also lists docstrings, demo data
  and names: skip those). `--unused` / `--prune` find and remove entries no source text uses any more.
- Patterns: `{}` placeholders (`{} departmanında {} açık iş var… || The {} department has {} open tasks…`);
  `{1}{0}` when the order changes. A pattern needs at least 3 letters of literal text: write `{} iş bitti`, not
  `{} iş`. Multi-line and " · "-joined texts are translated part by part.
- Data is **not** translated: task titles, people, department names, notes. Never add an entry for a demo department
  or person name.
- Web texts: `L.key = "Türkçe"` in `operix/web/static/pages.js` (also app.js / settings.js), shown with `t("key")`;
  translated through the same dictionary. `{n}` style placeholders of `fill()` stay in the entry as they are.
- The log file is English via `i18n.en()` (same dictionary).

Check:
```bash
QT_QPA_PLATFORM=offscreen PYTHONIOENCODING=utf-8 /c/Users/selim/miniconda3/envs/cv/python.exe -m pytest -q -p no:cacheprovider tests/test_i18n.py tests/test_guide.py
```
`çevrilmemiş metinler: {...}` lists what is missing on screen (tools/i18n_check.py opens every page, the task form
and the task card in English).
