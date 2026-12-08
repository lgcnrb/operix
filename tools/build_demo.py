# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Builds the demo package: dist/OPERIX_Demo/ (OPERIX_Demo.exe, the app, BENIOKU.txt) and a zip of it.
The demo starts with invented sample data and keeps everything in its own folder (tools/demo_entry.py); it carries
no seal key (operix/_seal_keys.py must not exist — refused if it does) and no data, settings or files of this
computer: only the program, the web pages, the user guide and the licence texts.

Usage (Git Bash, the build environment .venv-build with PyInstaller):
    .venv-build/Scripts/python.exe tools/build_demo.py [--dist-dir DIR] [--zip PATH]
"""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "OPERIX_Demo"
README = """OPERIX — Demo
=============

Bu klasör OPERIX'in tanıtım sürümüdür. Kurulum gerekmez; Python gerekmez.

Başlatmak
  OPERIX_Demo.exe dosyasına çift tıklayın. İlk açılışta örnek veriler hazırlanır (birkaç saniye).

Giriş (bütün hesapların parolası: Demo1234)
  admin          Sistem yöneticisi
  bakim.mudur    Müdür — bütün birimler
  wet.lider      WET sorumlu ekip liderini / ekip lideri (diğerleri: dif.lider, poly.lider, ald.lider, pecvd.lider,
                 screen.lider, agv.lider)
  ali.k          WET birimi ekip liderini

Ekip lideri sorumlulukları
  Admin olarak Kullanıcılar sayfasında ekip liderini seçip Ekip lideri sorumlulukları düğmesini açın.
  Hat ve makineyi seçerek sorumluluk atayın. Yeni işte birim, seçilen mühendisten gelir.

Örnek veriler
  Bir güneş hücresi fabrikasının bakımı: WET, DIFFUSION, POLY, ALD, PECVD, SCREEN ve AGV birimleri,
  yaklaşık 100 iş, riskler, talepler, dosyalar ve fotoğraflar. Hepsi uydurmadır; gerçek kişi, firma
  ya da ölçüm değildir. Tarihler ilk açılış gününe göre oluşturulur.

Veriler nerede
  Bu klasördeki "veri" klasöründe (veritabanı, dosyalar, yedekler, günlükler). Bilgisayardaki başka bir
  OPERIX kurulumuna dokunmaz; onunla yan yana çalışabilir.
  Baştan başlamak için: uygulamayı kapatın, "veri" klasörünü silin, yeniden açın.

Web ve telefon
  Ayarlar → Web sunucusu → Başlat. Gerçek bir OPERIX aynı bilgisayarda çalışıyorsa portu değiştirin
  (ör. 8444).

Not: Pencereyi kapatınca uygulama kapanır. Arka planda çalışma (yedek, hatırlatma, e-posta) Ayarlar →
Bildirim ve arka plan bölümünden açılabilir.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dist-dir", type=Path, default=ROOT / "dist")
    ap.add_argument("--zip", type=Path)
    a = ap.parse_args()
    if (ROOT / "operix" / "_seal_keys.py").exists():
        sys.exit("operix/_seal_keys.py var: demo paketine mühür anahtarı girmez. Dosyayı taşıyıp tekrar deneyin.")
    import importlib.util
    if importlib.util.find_spec("PyInstaller") is None:
        sys.exit("PyInstaller yok: .venv-build/Scripts/python.exe ile çalıştırın")
    dist, work = a.dist_dir.resolve(), ROOT / "build"
    out = dist / NAME
    if (out / "veri").exists():
        sys.exit("Hedefte demo verileri var. Yeni paket için --dist-dir ile başka bir klasör seçin.")
    sep = ";" if sys.platform == "win32" else ":"
    data = [("operix/web/static", "operix/web/static"), ("docs/legal", "docs/legal"), ("docs/guide", "docs/guide")]
    data += [(f"docs/USER_GUIDE.{lang}.{ext}", "docs") for lang in ("tr", "en") for ext in ("md", "html")]
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--onedir",
           "--name", NAME, "--icon", str(ROOT / "assets" / "operix.ico"),
           "--distpath", str(dist), "--workpath", str(work), "--specpath", str(work),
           "--paths", str(ROOT), "--collect-submodules", "operix",
           "--exclude-module", "tkinter", "--exclude-module", "pytest", "--exclude-module", "numpy"]
    for src, dst in data:
        cmd += ["--add-data", f"{ROOT / src}{sep}{dst}"]
    cmd.append(str(ROOT / "tools" / "demo_entry.py"))
    env = dict(os.environ)
    lib = Path(sys.base_prefix) / "Library" / "bin"           # a conda-based Python keeps sqlite3.dll, ffi.dll there
    if lib.is_dir():
        env["PATH"] = f"{lib}{os.pathsep}{env.get('PATH', '')}"
    print("PyInstaller…", flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT, env=env)
    if any(out.rglob("_seal_keys*")):
        sys.exit("pakette mühür anahtarı bulundu — paket kullanılmamalı")
    # the packaged exe itself must load every page and the modules loaded by name (a folder without __init__.py
    # is left out by PyInstaller and fails only when the main window opens)
    check = subprocess.run([str(out / f"{NAME}.exe")], timeout=180,
                           env=dict(env, OPERIX_DEMO_CHECK="1", QT_QPA_PLATFORM="offscreen"))
    report = out / "veri" / "paket_denetimi.txt"
    text = report.read_text(encoding="utf-8") if report.is_file() else "denetim sonucu yazılmadı"
    if check.returncode != 0 or text != "ok":
        sys.exit(f"paket denetimi başarısız:\n{text}")
    print("paket denetimi: bütün sayfalar yükleniyor", flush=True)
    (out / "BENIOKU.txt").write_text(README.replace("\n", "\r\n"), encoding="utf-8-sig")
    shutil.rmtree(out / "veri", ignore_errors=True)        # never ship a started demo's data
    z = a.zip or dist / f"{NAME}.zip"
    z.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                zf.write(f, Path(NAME) / f.relative_to(out))
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{out} · {size / 1e6:.0f} MB\n{z} · {z.stat().st_size / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
