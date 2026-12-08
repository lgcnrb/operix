# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Builds the production Windows release:
  1. dist/OPERIX/OPERIX.exe (PyInstaller, zero data, verified with --selftest)
  2. release/OPERIX-Setup-<VERSION>.exe (Inno Setup 6 installer)
  3. release/OPERIX-Portable-<VERSION>.zip (portable archive, zero data)

Usage:
    .venv-build/Scripts/python.exe tools/build_release.py
"""
import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from operix.config import APP_NAME, VERSION  # noqa: E402

ISCC_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
    Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
    Path.home() / r"AppData\Local\Programs\Inno Setup 6\ISCC.exe",
]


def _find_iscc() -> Path | None:
    which = shutil.which("ISCC") or shutil.which("iscc")
    if which:
        return Path(which)
    return next((p for p in ISCC_CANDIDATES if p.is_file()), None)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build OPERIX Windows release")
    ap.add_argument("--skip-pyinstaller", action="store_true", help="Reuse existing dist/OPERIX build")
    ap.add_argument("--allow-dev-keys", action="store_true", help="Allow build without ../operix_vendor/seal.key")
    args = ap.parse_args()

    if not args.skip_pyinstaller and importlib.util.find_spec("PyInstaller") is None:
        sys.exit("PyInstaller is required: run with .venv-build/Scripts/python.exe")

    dist = ROOT / "dist"
    work = ROOT / "build" / "release_pyinstaller"
    rel = ROOT / "release"
    out = dist / APP_NAME
    rel.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    lib = Path(sys.base_prefix) / "Library" / "bin"
    if lib.is_dir():
        env["PATH"] = f"{lib}{os.pathsep}{env.get('PATH', '')}"

    if not args.skip_pyinstaller:
        if out.exists():
            shutil.rmtree(out)
        sep = ";" if sys.platform == "win32" else ":"
        data = [
            ("operix/web/static", "operix/web/static"),
            ("docs/legal", "docs/legal"),
            ("docs/guide", "docs/guide"),
        ]
        data += [(f"docs/USER_GUIDE.{lang}.{ext}", "docs") for lang in ("tr", "en") for ext in ("md", "html")]
        cmd = [
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--onedir",
            "--name", APP_NAME, "--icon", str(ROOT / "assets" / "operix.ico"),
            "--distpath", str(dist), "--workpath", str(work), "--specpath", str(work),
            "--paths", str(ROOT), "--collect-submodules", "operix",
            "--exclude-module", "tkinter", "--exclude-module", "pytest", "--exclude-module", "numpy",
        ]
        for src, dst in data:
            cmd += ["--add-data", f"{ROOT / src}{sep}{dst}"]
        cmd.append(str(ROOT / "run.py"))

        print(f"Building {APP_NAME} {VERSION} with PyInstaller…", flush=True)
        subprocess.run(cmd, check=True, cwd=ROOT, env=env)

    exe = out / f"{APP_NAME}.exe"
    if not exe.is_file():
        sys.exit(f"Expected executable not found: {exe}")

    # Verify zero local database / key leakage in dist/OPERIX
    leaked = [p for p in out.rglob("*") if p.suffix.lower() in (".db", ".sqlite", ".key", ".pfx", ".p12")]
    if leaked:
        sys.exit(f"Unexpected data/key files in build output: {leaked}")

    print("Running packaged --selftest…", flush=True)
    report = work / "selftest_release.txt"
    check = subprocess.run([str(exe), "--selftest", "--report", str(report)],
                           timeout=180, env=dict(env, QT_QPA_PLATFORM="offscreen"))
    detail = report.read_text(encoding="utf-8", errors="replace") if report.is_file() else ""
    only_dev_key = (
        args.allow_dev_keys
        and "mühür anahtarları pakette değil (dev)" in detail
        and detail.count("[HATA]") == 1
    )
    if check.returncode != 0 and not only_dev_key:
        sys.exit(f"Packaged --selftest failed (code {check.returncode}):\n{detail}")
    print("Self-test passed" + (" (dev seal keys)." if only_dev_key else "."), flush=True)

    # Portable ZIP
    zip_path = rel / f"{APP_NAME}-Portable-{VERSION}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                zf.write(f, Path(APP_NAME) / f.relative_to(out))
    print(f"Portable archive: {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)", flush=True)

    # Windows Setup Installer via Inno Setup 6
    iscc = _find_iscc()
    if iscc is None:
        print("Inno Setup 6 (ISCC.exe) not found; skipping Setup .exe.", flush=True)
        return 0
    iss = ROOT / "installer" / "OPERIX.iss"
    print(f"Compiling Windows Setup with {iscc}…", flush=True)
    subprocess.run([str(iscc), f"/DMyAppVersion={VERSION}", str(iss)], check=True, cwd=ROOT)
    setup_exe = rel / f"{APP_NAME}-Setup-{VERSION}.exe"
    if not setup_exe.is_file():
        sys.exit(f"Expected setup installer not found: {setup_exe}")
    print(f"Setup installer: {setup_exe} ({setup_exe.stat().st_size / 1e6:.1f} MB)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
