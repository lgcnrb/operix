"""Seal of the task history and the audit log: every write path is sealed; changing / deleting / inserting a record
from outside (DB Browser, guards removed) is detected; the keys are never in the source and never the Depo app's."""
import json
import sqlite3
from datetime import date, timedelta

from operix import seal
from operix.db import init_db, make_engine, session_scope
from operix.services import auth, tasks


def _db(tmp_path, n=3):
    path = tmp_path / "m.db"
    e = make_engine(f"sqlite:///{path}")
    init_db(e)
    with session_scope(e) as s:
        u = auth.create_user(s, "admin", "Yönetici", "ADMIN", "Parola1234")
        s.flush()
        me = auth.user_dict(u)
        for i in range(n):
            tid = tasks.create_task(s, me, title=f"Deneme işi {i}", owner_id=u.id,
                                    plan_start=date.today() - timedelta(days=3), plan_end=date.today())
            tasks.start_task(s, me, tid, date.today() - timedelta(days=3))
            tasks.add_comment(s, me, tid, "ilerliyor")
        tasks.complete_task(s, me, tid, result="Yapıldı, kontrol edildi")
    return e, path


def _raw(path):
    c = sqlite3.connect(path)
    for t in ("trg_task_log_no_update", "trg_task_log_no_delete"):      # the attacker removes the guards
        c.execute(f"DROP TRIGGER IF EXISTS {t}")
    return c


def test_chain_is_valid_after_normal_use(tmp_path):
    e, _ = _db(tmp_path)
    with session_scope(e) as s:
        r = seal.verify(s, seal.HISTORY)
        assert r["ok"] and r["checked"] >= 10 and r["first_bad"] is None
        assert seal.verify(s, seal.AUDIT)["ok"]
    e.dispose()


def test_external_edit_delete_insert_detected(tmp_path):
    e, path = _db(tmp_path)
    e.dispose()
    c = _raw(path)
    c.execute("UPDATE task_log SET new = 'sahte' WHERE id = 4")             # a change of the history
    c.commit()
    e2 = make_engine(f"sqlite:///{path}")
    with session_scope(e2) as s:
        r = seal.verify(s, seal.HISTORY)
        assert not r["ok"] and r["first_bad"] == 4
    e2.dispose()
    original = c.execute("SELECT new FROM task_log WHERE id = 5").fetchone()[0]
    c.execute("DELETE FROM task_log WHERE id = 3")                          # a deleted record
    c.commit()
    e3 = make_engine(f"sqlite:///{path}")
    with session_scope(e3) as s:
        assert seal.verify(s, seal.HISTORY)["first_bad"] == 4               # what precedes 4 does not match any more
    e3.dispose()
    c.close()
    del original


def test_forged_row_with_copied_seal_detected(tmp_path):
    e, path = _db(tmp_path, 1)
    e.dispose()
    c = _raw(path)
    last = c.execute("SELECT * FROM task_log ORDER BY id DESC LIMIT 1").fetchone()
    cols = [d[0] for d in c.execute("SELECT * FROM task_log LIMIT 1").description]
    row = dict(zip(cols, last))
    row.update(id=None, new="onaylandı")                                    # a fake record copying the last seal
    c.execute(f"INSERT INTO task_log ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
              [row[k] for k in cols])
    c.commit()
    c.close()
    e2 = make_engine(f"sqlite:///{path}")
    with session_scope(e2) as s:
        r = seal.verify(s, seal.HISTORY)
        assert not r["ok"] and r["first_bad"] == last[0] + 1
    e2.dispose()


def test_audit_log_chain_valid_and_tamper_detected(tmp_path):
    e, path = _db(tmp_path, 1)
    with session_scope(e) as s:
        for _ in range(3):
            try:
                auth.authenticate(s, "admin", "yanlis-parola")
            except auth.AuthError:
                pass
        auth.authenticate(s, "admin", "Parola1234")
    with session_scope(e) as s:
        r = seal.verify(s, seal.AUDIT)
        assert r["ok"] and r["checked"] >= 2
    e.dispose()
    c = sqlite3.connect(path)
    c.execute("DROP TRIGGER IF EXISTS trg_audit_log_no_update")
    first = c.execute("SELECT id FROM audit_log ORDER BY id LIMIT 1").fetchone()[0]
    c.execute("UPDATE audit_log SET username = 'baskasi' WHERE id = ?", (first,))
    c.commit()
    c.close()
    e2 = make_engine(f"sqlite:///{path}")
    with session_scope(e2) as s:
        r = seal.verify(s, seal.AUDIT)
        assert not r["ok"] and r["first_bad"] == first
        assert seal.verify(s, seal.HISTORY)["ok"]                           # a separate chain: intact
    e2.dispose()


def test_chain_survives_savepoint_rollback(tmp_path):
    """A savepoint rolled back inside a transaction (a failed sub-step) does not break the chain."""
    e, _ = _db(tmp_path, 1)
    with session_scope(e) as s:
        me = auth.user_dict(s.scalar(auth.select(auth.User)))
        tid = tasks.create_task(s, me, title="Kalıcı iş", plan_end=date.today())
        sp = s.begin_nested()
        tasks.add_comment(s, me, tid, "geri alınacak")
        sp.rollback()
        tasks.add_comment(s, me, tid, "zincire bağlanmalı")
    with session_scope(e) as s:
        assert seal.verify(s, seal.HISTORY)["ok"]
    e.dispose()


def test_seal_keys_are_not_in_source_and_never_the_depo_apps(tmp_path, monkeypatch):
    """The keys are not in the source (the repository can be shared). OPERIX has its own key file and key names: it can
    never pick up the warehouse app's seal keys."""
    from pathlib import Path
    src = Path(seal.__file__).read_text(encoding="utf-8")
    assert "wms_vendor" not in src and "WMS_SEAL" not in src and "bytes(range(" not in src
    assert seal.KEY_FILE.parent.name == "operix_vendor" or "OPERIX_SEAL_KEY_FILE" in __import__("os").environ
    keys = {"history": "11" * 32, "audit": "22" * 32}
    f = tmp_path / "seal.key"
    f.write_text(json.dumps(keys), encoding="ascii")
    assert seal.read_key_file(f) == (bytes.fromhex(keys["history"]), bytes.fromhex(keys["audit"]))
    f.write_text(json.dumps({"movement": "11" * 32, "audit": "22" * 32}), encoding="ascii")   # a Depo key file
    import pytest
    with pytest.raises(KeyError):
        seal.read_key_file(f)
