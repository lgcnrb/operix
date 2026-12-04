# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Immutability seal: task history and audit log.

When a record is added, the previous record's seal + all fields of this record are sealed with HMAC-SHA256:
    seal[n] = HMAC(K, seal[n-1] | field1 | field2 | ...)
If the database is opened from outside (DB Browser etc., with the guards removed) and a record is changed, deleted or
inserted, the chain breaks at that point; verify() finds the first broken record.

The keys are NOT in the source code (so the repository can be shared). They live on the build computer in
<project>\\..\\operix_vendor\\seal.key (JSON: history / audit, hex) — or OPERIX_SEAL_KEY_FILE — and are compiled into
the packaged app as operix._seal_keys. Lookup order: operix._seal_keys (packaged app) → key file (running from source)
→ development keys (KEY_SOURCE = "dev"; a database sealed with the real keys then does NOT verify — only for
development on machines without real data). The key values must never change: every installed database is sealed
with them.

Two separate chains (each with its own key):
  task_log   — task history (who changed what on which task)
  audit_log  — audit log (sign-in, permission / user changes, settings…)

The seal is added by SQLAlchemy's 'before_insert' event: every write path in the app is covered. For records added
one after another in the same transaction the last seal is kept on the connection; it is forgotten when the
transaction ends (commit / rollback) — records added by another computer are read from the database in the next
transaction (writes are serialised by BEGIN IMMEDIATE)."""
import hashlib
import hmac
import json
import os
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import event, text
from sqlalchemy.engine import Engine


def _key_file() -> Path:
    """Vendor folder next to the project (operix_vendor/seal.key). Development / build only: the packaged app carries
    the keys inside and has no source file."""
    if os.environ.get("OPERIX_SEAL_KEY_FILE"):
        return Path(os.environ["OPERIX_SEAL_KEY_FILE"])
    vendor = os.environ.get("OPERIX_VENDOR_DIR") or Path(__file__).resolve().parents[2] / "operix_vendor"
    return Path(vendor) / "seal.key"


KEY_FILE = _key_file()


def read_key_file(path: Path | None = None) -> tuple[bytes, bytes]:
    """(history key, audit key) from the key file (default KEY_FILE). OSError / ValueError if missing or malformed."""
    d = json.loads(Path(path or KEY_FILE).read_text(encoding="ascii"))
    keys = bytes.fromhex(d["history"]), bytes.fromhex(d["audit"])
    if any(len(k) != 32 for k in keys):
        raise ValueError("seal keys must be 32 bytes")
    return keys


def _load_keys() -> tuple[bytes, bytes, str]:
    try:
        from . import _seal_keys                    # only inside the packaged app (added at build time)
        return bytes.fromhex(_seal_keys.HISTORY), bytes.fromhex(_seal_keys.AUDIT), "build"
    except ImportError:
        pass
    try:
        return (*read_key_file(), "file")
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return (hashlib.sha256(b"operix-dev-only|history").digest(), hashlib.sha256(b"operix-dev-only|audit").digest(),
            "dev")


_HISTORY_KEY, _AUDIT_KEY, KEY_SOURCE = _load_keys()


@dataclass(frozen=True)
class Chain:
    table: str
    fields: tuple[str, ...]
    key: bytes

    @property
    def tail_key(self) -> str:
        return f"operix_seal_tail_{self.table}"


HISTORY = Chain("task_log", ("ts", "task_id", "username", "field", "old", "new"), _HISTORY_KEY)
AUDIT = Chain("audit_log", ("ts", "username", "action", "detail"), _AUDIT_KEY)
CHAINS = {c.table: c for c in (HISTORY, AUDIT)}


def _fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S.%f")
    if isinstance(v, date):
        return v.isoformat()
    return str(v)


def compute(prev: str, row, chain: Chain) -> str:
    """row: model object or a row with fields of the same names."""
    msg = "\x1f".join([prev or ""] + [_fmt(getattr(row, f, None)) for f in chain.fields])
    return hmac.new(chain.key, msg.encode("utf-8"), hashlib.sha256).hexdigest()


def _tail(conn, chain: Chain) -> str:
    if chain.tail_key in conn.info:
        return conn.info[chain.tail_key]
    return conn.execute(text(f"SELECT seal FROM {chain.table} ORDER BY id DESC LIMIT 1")).scalar() or ""


_FORGET_INSTALLED = False


def install(model_cls, chain: Chain | None = None):
    """Attaches the event that computes the seal when a model is inserted (once)."""
    global _FORGET_INSTALLED
    chain = chain or CHAINS[model_cls.__tablename__]
    if getattr(model_cls, "_seal_installed", False):
        return
    model_cls._seal_installed = True

    @event.listens_for(model_cls, "before_insert")
    def _before_insert(_mapper, conn, target):
        if target.ts is None:
            from . import clock
            target.ts = clock.now()
        target.ts = target.ts.replace(tzinfo=None)
        target.seal = compute(_tail(conn, chain), target, chain)
        conn.info[chain.tail_key] = target.seal

    if not _FORGET_INSTALLED:
        _FORGET_INSTALLED = True

        def _forget(conn, *_):
            for c in CHAINS.values():
                conn.info.pop(c.tail_key, None)
        event.listen(Engine, "commit", _forget)
        event.listen(Engine, "rollback", _forget)
        # when a savepoint is rolled back the records added inside it vanish: the kept last seal is no longer the chain
        # tip. It is forgotten; the next record reads the tip from the database within the transaction.
        event.listen(Engine, "rollback_savepoint", _forget)


def _raw_msg(prev: str, vals, chain: Chain) -> bytes:
    """The exact same message as compute(), from raw values read from the database (SQLite text / number)."""
    out = [prev or ""]
    for f, v in zip(chain.fields, vals):
        if v is None:
            out.append("")
        elif f == "ts":
            v = str(v).replace("T", " ")
            out.append(v if len(v) > 19 else v + ".000000")
        else:
            out.append(str(v))
    return "\x1f".join(out).encode("utf-8")


def verify(s, chain: Chain) -> dict:
    """Recomputes the whole chain (with raw SQLite rows, fast). {ok, checked, first_bad (id | None), unsealed}"""
    sql = "SELECT id, seal, " + ", ".join(f'"{f}"' for f in chain.fields) + f" FROM {chain.table} ORDER BY id"
    prev, n = "", 0
    key, new, cmp = chain.key, hmac.new, hmac.compare_digest
    for row in s.connection().exec_driver_sql(sql):
        n += 1
        mid, seal = row[0], row[1]
        expected = new(key, _raw_msg(prev, row[2:], chain), hashlib.sha256).hexdigest()
        if not seal or not cmp(seal, expected):
            return {"ok": False, "checked": n, "first_bad": mid, "unsealed": int(not seal)}
        prev = seal
    return {"ok": True, "checked": n, "first_bad": None, "unsealed": 0}
