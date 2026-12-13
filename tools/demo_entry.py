# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The start of the demo build (OPERIX_Demo.exe, made by tools/build_demo.py): the real app with invented sample data,
kept apart from any real installation —
  - its data (database, files, backups, logs) in the 'veri' folder next to the exe, never in %USERPROFILE%\\.operix;
  - its own settings key, single-instance lock, start-up entry and taskbar id (OPERIX_Demo): it runs beside a real
    OPERIX and never takes it over;
  - the development seal keys (invented data only; the real keys are never in a demo);
  - the sample data loaded at the first start, dated around that day (services/demo.py);
  - closing the window ends it (no background tasks in the notification area, unless turned on in Settings).
Delete the 'veri' folder to start again with fresh sample data."""
import os
import sys
from pathlib import Path

if __name__ == "__main__":
    frozen = getattr(sys, "frozen", False)
    root = Path(__file__).resolve().parents[1]
    base = Path(sys.executable).resolve().parent if frozen else root / "dist" / "OPERIX_Demo_kaynak"   # git ignores dist/
    home = base / "veri"
    home.mkdir(parents=True, exist_ok=True)
    os.environ["OPERIX_HOME"] = str(home)                    # before operix is imported: every path goes here
    os.environ.pop("OPERIX_DB", None)                        # never open a production database from the environment
    os.environ["OPERIX_SETTINGS_ORG"] = "OPERIX_Demo"
    os.environ["OPERIX_INSTANCE"] = "OPERIX_Demo"
    os.environ["OPERIX_SEAL_KEY_FILE"] = str(home / "anahtar_yok")   # never a real key: the development keys
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if not frozen:
        sys.path.insert(0, str(root))
    from PyQt6.QtCore import QSettings
    qs = QSettings("OPERIX_Demo", "OPERIX")
    if qs.value("bg/enabled") is None:                       # a demo: closing the window ends it (no tray)
        qs.setValue("bg/enabled", "0")
    if os.environ.get("OPERIX_DEMO_CHECK"):                 # tools/build_demo.py: can the package load every page?
        import importlib
        import traceback
        from operix.navigation import NAV
        bad = []
        for item in NAV:
            try:
                getattr(importlib.import_module(f"operix.ui.pages.{item[4]}"), item[5])
            except Exception:  # noqa: BLE001 — every failure is reported
                bad.append(f"{item[0]}: {traceback.format_exc(limit=1).strip()}")
        for mod in ("operix.ui.main_window", "operix.ui.task_dialogs", "operix.services.demo_files",
                    "operix.web.server", "operix.services.report_files", "operix.services.excel"):
            try:
                importlib.import_module(mod)
            except Exception:  # noqa: BLE001
                bad.append(f"{mod}: {traceback.format_exc(limit=1).strip()}")
        (home / "paket_denetimi.txt").write_text("\n".join(bad) or "ok", encoding="utf-8")
        sys.exit(1 if bad else 0)
    from operix.app import run
    sys.exit(run(None, demo=True))
