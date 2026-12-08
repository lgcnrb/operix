# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Restore a database backup (administrator, password asked again). Refused while someone else is signed in (their
work would be lost or written into the replaced database). The current state is backed up first (db.restore_database);
the backup is verified (integrity, schema, seals) on a copy before anything is replaced."""
from pathlib import Path

from sqlalchemy.orm import Session

from .. import authz
from ..db import inspect_backup, restore_database, session_scope
from ..errors import DomainError
from . import auth, sessions


class RestoreError(DomainError):
    pass


def _refuse_if_others(s: Session, own_session: int | None):
    others = [x for x in sessions.open_sessions(s) if x["id"] != own_session]
    if others:
        who = ", ".join(sorted({f"{x['username']} ({x['platform_text']})" for x in others}))
        raise RestoreError(f"Başka açık oturum var: {who}. Önce o oturumlar kapanmalı (Web sunucusu sayfasından "
                           "kapatılabilir).")


def restore(engine, username: str, password: str, path: str | Path, own_session: int | None = None,
            *, allowed_missing=frozenset()) -> Path:
    """Restores a backup; returns the safety backup of the state before it."""
    with session_scope(engine) as s:
        user = auth.confirm_admin(s, username, password)
    with authz.acting(user["role"], user["username"]):
        authz.require("settings", RestoreError)
        try:
            inspect_backup(path)
        except ValueError as e:
            raise RestoreError(f"Yedek kullanılamaz: {e}") from e
        text = f"yedekten geri yükleme: {Path(path).name}"
        with session_scope(engine) as s:
            _refuse_if_others(s, own_session)
            auth.audit(s, user["username"], "RESTORE", text)
        safety = restore_database(engine, path, allowed_missing=allowed_missing)
        with session_scope(engine) as s:                     # also in the database that is used from now on
            auth.audit(s, user["username"], "RESTORE", text)
    return safety
