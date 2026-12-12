"""Data folder layout: OPERIX keeps everything under its own folder (~/.operix or OPERIX_HOME) and never looks at
another application's data folder; backups are listed and rotated by the date in their name."""
import os
from pathlib import Path

from operix import config, paths


def test_data_folder_is_operix_own(tmp_path, monkeypatch):
    monkeypatch.delenv("OPERIX_HOME", raising=False)
    monkeypatch.setattr(paths, "app_root", lambda: tmp_path / "app")
    assert paths.data_home() == tmp_path / "app" / "data"
    monkeypatch.setattr(paths, "_is_writable_dir", lambda _p: False)
    assert paths.data_home() == paths.fallback_home()
    monkeypatch.setenv("OPERIX_HOME", str(tmp_path))
    assert paths.data_home() == tmp_path
    assert paths.default_db(tmp_path) == tmp_path / "db" / "operix.db"
    paths.harden_data_dir(tmp_path)
    assert (tmp_path / "db").is_dir() and (tmp_path / "files").is_dir() and (tmp_path / "backups").is_dir()
    src = Path(paths.__file__).read_text(encoding="utf-8")
    assert ".wms" not in src and "depo_yonetimi" not in src and "WarehouseManagement" not in src
    assert config.FILES_DIR == config.DATA_DIR / "files"


def test_tests_never_use_the_real_folder():
    assert os.environ["OPERIX_HOME"] and Path(os.environ["OPERIX_HOME"]) != Path.home() / ".operix"
    assert config.DATA_DIR == Path(os.environ["OPERIX_HOME"])


def test_backup_list_sorts_by_date(tmp_path):
    names = ["operix_backup_20261130_090000_000001_a.db", "operix_backup_20261201_080000_000001_b.db",
             "operix_backup_20261129_230000_000001_c.db", "other_file.db"]
    for n in names:
        (tmp_path / n).write_bytes(b"x")
    assert [f.name[14:22] for f in paths.backup_files(tmp_path)] == ["20261129", "20261130", "20261201"]


def test_rotation_keeps_the_newest(tmp_path, monkeypatch):
    from operix import db
    from operix.db import init_db, make_engine
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    eng = make_engine(f"sqlite:///{tmp_path / 'r.db'}")
    init_db(eng)
    for _ in range(7):
        db._kept_backup(eng, "pre_migration", keep=5)
    assert len(paths.backup_files(tmp_path / "backups" / "pre_migration")) == 5
    eng.dispose()
