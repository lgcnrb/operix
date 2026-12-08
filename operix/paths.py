# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Data folder layout.

    %USERPROFILE%\\.operix\\                 (OPERIX_HOME overrides it, tests use a temporary folder)
        operix.db
        error.log
        logs\\operix.log
        files\\                              task attachments (photos, documents)
        backups\\
            auto\\  pre_migration\\  pre_restore\\  pre_update_<ver>\\
            operix_backup_<date>_<time>.db

OPERIX never reads or writes another application's data folder.
"""
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

DEFAULT_HOME = Path.home() / ".operix"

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


def data_home() -> Path:
    env = os.environ.get("OPERIX_HOME")
    return Path(env) if env else DEFAULT_HOME


def resolve_db(url: str) -> str:
    return url


def default_db(home: Path) -> Path:
    return home / DB_NAME


def backup_files(folder: Path, recursive: bool = False) -> list[Path]:
    """Backups in a folder, oldest first (sorted by the date in the name)."""
    pat = "**/" if recursive else ""
    return sorted(folder.glob(f"{pat}{BACKUP_PREFIX}*.db"), key=lambda f: (_stamp(f), f.name))


def _stamp(f: Path) -> str:
    return f.name[len(BACKUP_PREFIX):] if f.name.startswith(BACKUP_PREFIX) else f.name
