# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""OPERIX (task, job and project tracking) — launcher.

    python run.py                 # normal start (the administrator account is created on first start)
    python run.py --demo          # load invented sample data into an empty database and start
    python run.py --db sqlite:///path/operix.db
    python run.py --selftest [--report path.txt]   # installation check (does not touch real data)
    python run.py --version
    python run.py --tray          # Windows start-up: background tasks in the notification area, no window
"""
import argparse
import os
import sys
import tempfile

if __name__ == "__main__":
    # Output sent to a file or another program may use a code page without the Turkish letters (cp1252): a letter it
    # cannot write becomes "?" instead of stopping the program. A windowed app has no streams at all (None).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description="OPERIX")
    ap.add_argument("--db", help="örn. sqlite:///operix.db (varsayılan: ~/.operix/operix.db)")
    ap.add_argument("--demo", action="store_true", help="veritabanı boşsa örnek veri yükle")
    ap.add_argument("--selftest", action="store_true", help="kurulumu doğrula; sonuç selftest.txt")
    ap.add_argument("--report", help="--selftest sonuç dosyası")
    ap.add_argument("--version", action="store_true")
    ap.add_argument("--tray", action="store_true", help="Windows açılışı: pencere açmadan arka planda başla")
    a = ap.parse_args()
    if a.version:
        from operix.config import VERSION
        if sys.stdout is not None:
            print(VERSION)
        sys.exit(0)
    if a.selftest:
        # log / backup folder goes to a temp folder before config is imported: real data is not touched
        os.environ["OPERIX_HOME"] = tempfile.mkdtemp(prefix="operix_home_")
        os.environ.setdefault("OPERIX_NO_ANIM", "1")
        from operix.selftest import run as selftest
        sys.exit(selftest(a.report))
    from operix.app import run
    sys.exit(run(a.db, a.demo, tray=a.tray))
