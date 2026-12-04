"""Architecture rules that must stay true.

Layers (an arrow = may import):
    ui (operix/ui, help, selftest, app)  →  services  →  db / models / seal / paths / config
The core never imports Qt or the UI: business rules (tasks, departments, lists…) work and are tested without a screen,
and a UI change cannot break the task history. Lint must stay clean: an unused import / variable hides real
mistakes."""
import ast
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "operix"
CORE = ["models.py", "db.py", "config.py", "paths.py", "seal.py", "errors.py", "authz.py", "fmt.py", "security.py",
        "setup_config.py", "log.py", "about.py"]


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for n in ast.walk(tree):                         # also imports inside functions
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            out.add(("." * n.level) + (n.module or ""))
    return out


# documented exceptions (file → allowed import, why)
ALLOWED = {
    "support.py": {"PyQt6.QtCore"},            # only reads the Qt version number for the support pack's system info
}
DATA_MIGRATIONS: dict[str, set] = {}   # a data migration may reuse a business rule: name it here with the reason


@pytest.mark.parametrize("path", [PKG / f for f in CORE] + sorted((PKG / "services").glob("*.py"))
                         + sorted((PKG / "web").glob("*.py")),                 # the web server runs without Qt too
                         ids=lambda p: p.relative_to(PKG).as_posix())
def test_core_and_services_never_import_qt_or_ui(path):
    bad = {m for m in _imports(path) if m.startswith("PyQt6") or m.lstrip(".").startswith("ui") or ".ui" in m}
    bad -= ALLOWED.get(path.name, set())
    assert not bad, f"{path.name} imports {bad}: business logic must not depend on the screen"


def test_models_and_db_do_not_import_services():
    for f in ("models.py", "db.py", "seal.py", "paths.py"):
        bad = {m for m in _imports(PKG / f) if "services" in m} - DATA_MIGRATIONS.get(f, set())
        assert not bad, f"{f} imports {bad}: the lower layer must not depend on the business layer"


def test_lint_is_clean():
    import importlib.util
    if importlib.util.find_spec("pyflakes"):
        py = sys.executable
    else:
        py = str(ROOT / ".venv-build" / "Scripts" / "python.exe")
        if not Path(py).exists():
            pytest.skip("pyflakes not installed")
    out = subprocess.run([py, "-m", "pyflakes", "operix", "tools", "tests", "run.py"], cwd=ROOT,
                         capture_output=True, text=True, timeout=300)
    assert out.returncode == 0 and out.stdout.strip() == "", (out.stdout + out.stderr)[-3000:]


def test_ruff_is_clean():
    """Ruff with the rules of ruff.toml (likely bugs, a forgotten comma between two texts…), when it is installed."""
    import importlib.util
    if not importlib.util.find_spec("ruff"):
        pytest.skip("ruff not installed (pip install -r requirements-dev.txt)")
    out = subprocess.run([sys.executable, "-m", "ruff", "check", "--no-cache", "--output-format", "concise", "."],
                         cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, (out.stdout + out.stderr)[-3000:]


def test_every_program_file_carries_the_copyright_notice():
    """The copyright / licence notice heads every source file of the program."""
    files = [p for p in PKG.rglob("*.py") if "__pycache__" not in p.parts]
    files += list((ROOT / "tools").glob("*.py")) + [ROOT / "run.py"]
    missing = [str(p.relative_to(ROOT)) for p in files
               if not p.read_text(encoding="utf-8").startswith("# Copyright (c) 2026 Selim Birincioğlu")]
    assert not missing, f"copyright header missing: {missing}"
    lic = (ROOT / "LICENSE").read_text(encoding="utf-8-sig")
    assert lic.startswith("MIT License\n\nCopyright (c) 2026 Selim Birincioğlu\n\nPermission is hereby granted, free of charge")
    old = [p.name for p in files for x in ("All rights " + "reserved", "proprietary " + "software", "kopyalanamaz ve " + "dağıtılamaz")
           if x in p.read_text(encoding="utf-8")]
    assert not old, f"notice of the previous licence: {old}"      # would contradict the MIT licence
