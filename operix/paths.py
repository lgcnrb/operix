# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Data folder layout.

    <app folder>\\data\\                    (falls back to %LOCALAPPDATA%\\OPERIX\\data if read-only;
                                             OPERIX_HOME overrides it, tests use a temporary folder)
        db\\operix.db                       hidden database subfolder (SQLite + WAL)
        error.log
        logs\\operix.log
        files\\                              task attachments (photos, documents)
        backups\\
            auto\\  pre_migration\\  pre_restore\\  pre_update_<ver>\\
            operix_backup_<date>_<time>.db

OPERIX never reads or writes another application's data folder.
"""
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

DB_SUBDIR = "db"
DB_NAME = "operix.db"
SAMPLE_DB_NAME = "sample_company.db"
ERROR_LOG = "error.log"
BACKUPS = "backups"
FILES = "files"
AUTO, PRE_MIGRATION, PRE_RESTORE, PRE_UPDATE = "auto", "pre_migration", "pre_restore", "pre_update_"
BACKUP_PREFIX = "operix_backup_"
MIRROR_FOLDER = "OPERIX_backups"
ORG = "OPERIX"                              # HKCU\Software\OPERIX: per-user preferences (theme, language, window)

migration_notes: list[str] = []          # written to the log once logging is up (app.run)


def app_root() -> Path:
    """Application installation directory (frozen exe folder or repository root)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def fallback_home() -> Path:
    """Per-user protected OS data directory when the application folder is read-only (e.g. Program Files)."""
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA")
        if local:
            return Path(local) / "OPERIX" / "data"
    return Path.home() / ".local" / "share" / "operix" / "data"


def _is_writable_dir(folder: Path) -> bool:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, prefix=".operix-probe-"):
            pass
        return True
    except OSError:
        return False


def _hide_windows_dir(folder: Path):
    if sys.platform != "win32":
        return
    try:
        import ctypes
        FILE_ATTRIBUTE_HIDDEN = 0x02
        attrs = ctypes.windll.kernel32.GetFileAttributesW(str(folder))
        if attrs != -1 and not (attrs & FILE_ATTRIBUTE_HIDDEN):
            ctypes.windll.kernel32.SetFileAttributesW(str(folder), attrs | FILE_ATTRIBUTE_HIDDEN)
    except Exception:  # noqa: BLE001 — best-effort attribute hardening
        pass


def harden_data_dir(home: Path) -> Path:
    """Ensures the data directory and its protected db/ subfolder exist; hides db/ on Windows against accidental deletion."""
    db_dir = home / DB_SUBDIR
    for sub in (home, db_dir, home / FILES, home / BACKUPS, home / "logs"):
        sub.mkdir(parents=True, exist_ok=True)
    _hide_windows_dir(db_dir)
    return home


@contextmanager
def staged_output(path: str | Path):
    """Publish a finished export in one rename. A failed writer leaves the previous file intact."""
    dest = Path(path)
    with tempfile.NamedTemporaryFile(dir=dest.parent, prefix=".operix-", suffix=dest.suffix, delete=False) as f:
        staged = Path(f.name)
    try:
        yield staged
        if staged.stat().st_size == 0:
            raise OSError("Dosya boş oluşturuldu")
        staged.replace(dest)
    finally:
        staged.unlink(missing_ok=True)


def data_home(filename: str = DB_NAME) -> Path:
    """Keep an existing database with its files, backups and local settings."""
    env = os.environ.get("OPERIX_HOME")
    if env:
        return Path(env)
    candidate = app_root() / "data"
    fallback = fallback_home()
    for folder in (candidate, fallback, Path.home() / ".operix"):
        if default_db(folder, filename).is_file():
            return folder
    return candidate if _is_writable_dir(candidate) else fallback


def default_db(home: Path, filename: str = DB_NAME) -> Path:
    """Use the current layout, or open an existing flat database in place."""
    current = home / DB_SUBDIR / filename
    previous = home / filename
    if not current.is_file() and previous.is_file():
        return previous
    return current


def backup_files(folder: Path, recursive: bool = False) -> list[Path]:
    """Backups in a folder, oldest first (sorted by the date in the name)."""
    pat = "**/" if recursive else ""
    return sorted(folder.glob(f"{pat}{BACKUP_PREFIX}*.db"), key=lambda f: (_stamp(f), f.name))


def _stamp(f: Path) -> str:
    return f.name[len(BACKUP_PREFIX):] if f.name.startswith(BACKUP_PREFIX) else f.name
