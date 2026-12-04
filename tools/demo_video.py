# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""A short promotional video of OPERIX (MP4, 1920×1080, 30 fps) made from the real screens with the invented sample
data (services/demo.py): an opening card, the main screens one by one — each shown as a screen on a dark stage,
slowly zooming in, with a Turkish title and a sentence under it — the phone view of the web interface and a closing
card. Nothing real is shown.

Usage:  python tools/demo_video.py [--out OPERIX_tanitim.mp4] [--seconds-per-scene 5] [--no-web]
Needs OpenCV (cv2) for the MP4 file and, for the phone scene, Microsoft Edge (tools/web_screens.py)."""
import argparse
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
W, H, FPS = 1920, 1080, 30
SHOT_W, SHOT_H = 1600, 900                      # the window as it is drawn on the stage
FADE = 0.6                                      # seconds of cross-fade between scenes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(Path.home() / "Desktop" / "OPERIX_tanitim.mp4"))
    ap.add_argument("--seconds-per-scene", type=float, default=5.0)
    ap.add_argument("--no-web", action="store_true", help="without the phone scene (no Edge needed)")
    a = ap.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("OPERIX_NO_ANIM", "1")
    if os.environ["QT_QPA_PLATFORM"] == "offscreen":
        os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
    home = Path(tempfile.mkdtemp(prefix="operix_video_"))
    os.environ["OPERIX_HOME"] = str(home)
    os.environ["OPERIX_SETTINGS_ORG"] = "OPERIX_Video"     # never the user's own settings (menu, theme, reminders)
    import cv2
    import numpy as np
    from PyQt6.QtCore import QPointF, QRectF, Qt
    from PyQt6.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath, QPen
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from PyQt6.QtCore import QSettings
    QSettings("OPERIX_Video", "OPERIX").clear()           # the menu open, the default look
    from sqlalchemy import select
    from operix.db import init_db, make_engine, session_scope
    from operix.models import Task, User
    from operix.services import auth, demo
    from operix.ui import app_icon, task_dialogs
    from operix.ui.base import Context
    from operix.ui.main_window import MainWindow
    from operix.ui.pages.reports import PreviewDialog
    from operix.ui.theme import apply_theme

    eng = make_engine(f"sqlite:///{(home / 'video.db').as_posix()}")
    init_db(eng)
    with session_scope(eng) as s:
        demo.seed_demo(s)

    def user(name):
        with session_scope(eng) as s:
            return auth.user_dict(s.scalar(select(User).where(User.username == name)))

    def task_id(title):
        with session_scope(eng) as s:
            return s.scalar(select(Task.id).where(Task.title == title))

    def settle(sec=0.6):
        end = time.time() + sec
        while time.time() < end:
            app.processEvents()
            time.sleep(0.02)

    def grab(widget) -> QImage:
        settle()
        return widget.grab().toImage().convertToFormat(QImage.Format.Format_RGB32)

    # ---------------------------------------------------------------- the shots
    apply_theme(app, "light")
    windows = {}

    def window(name):
        if name not in windows:
            w = MainWindow(Context(eng, user(name)), app)
            w.resize(SHOT_W, SHOT_H)
            w.show()
            windows[name] = w
        return windows[name]

    def page(who, key, params=None):
        w = window(who)
        w.go(key, params or {})
        settle(1.0)
        return grab(w)

    def card(who, title, tab):
        w = window(who)
        d = task_dialogs.TaskDialog(w.ctx, task_id(title), w)
        d.resize(1240, 820)
        d.tabs.setCurrentIndex(tab)
        d.show()
        img = _on_window(grab(w), grab(d))
        d.close()
        return img

    def _on_window(back: QImage, front: QImage) -> QImage:
        """A dialog over its dimmed window, as the user sees it."""
        out = QImage(back)
        p = QPainter(out)
        p.fillRect(out.rect(), QColor(0, 0, 0, 90))
        p.drawImage(QPointF((out.width() - front.width()) / 2, (out.height() - front.height()) / 2), front)
        p.end()
        return out

    def preview(who):
        w = window(who)
        w.go("reports", {"report": "flow"})
        settle(1.0)
        pv = PreviewDialog(w.ctx, w.pages["reports"].rep, w)
        pv.resize(1000, 860)
        pv.show()
        img = _on_window(grab(w), grab(pv))
        pv.close()
        return img

    print("ekranlar çekiliyor…", flush=True)
    boss, lead = "bakim.mudur", "wet.lider"
    scenes = [
        ("Panelim", "Herkes güne kendi listesiyle başlar: onay bekleyenler, kararlar, yaklaşan terminler.",
         [page(boss, "home")]),
        ("Yönetim paneli", "Bütün birimler tek bakışta: açık, geciken, yaklaşan işler ve haftalık akış.",
         [page(boss, "dashboard")]),
        ("İşler", "Kim, neyi, ne zamana kadar yapıyor: süre durumu iş günüyle hesaplanır.",
         [page(lead, "tasks", {"view": "open"})]),
        ("İş kartı", "Tarihler, süreler, gecikme nedeni, talepler ve değişmeyen geçmiş tek kartta.",
         [card(boss, "Texturing banyosu TX-2 sıcaklık kontrol arızası", 0),
          card(boss, "Texturing banyosu TX-2 sıcaklık kontrol arızası", 2)]),
        ("Dosya ve fotoğraflar", "Ölçüm tabloları, termal görüntüler, iş izinleri: işin içinde, kaybolmadan.",
         [card(boss, "Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası", 4),
          card(boss, "EL test ünitesi EL-1 kamera odağı ayarı", 4)]),
        ("Takvim", "Planlanan ve gerçekleşen süreler, gecikmeler ve takip tarihleri aynı çizelgede.",
         [page(boss, "calendar")]),
        ("Risk ve aksiyon", "Gerçekleşmeden önce: risk matrisi, aksiyonlar, bekleyen kararlar, kritik yol.",
         [page(boss, "risks")]),
        ("Raporlar", "Akış ve darboğaz: işin nerede beklediği, haftalık gelen ve biten iş.",
         [page(boss, "reports", {"report": "flow"})]),
        ("Yazdırılabilir rapor", "Her rapor A4 belgesi olarak: ön izleme, yazdırma, PDF ve Excel.",
         [preview(boss)]),
    ]
    apply_theme(app, "dark")
    scenes.append(("Karanlık tema", "Göz yormayan karanlık tema; Windows görünümüyle uyumlu.",
                   [page(boss, "dashboard")]))
    for w in windows.values():
        w.close()

    phone = None
    if not a.no_web:
        print("telefon görünümü çekiliyor…", flush=True)
        shots = home / "web"
        card_id = task_id("Texturing banyosu TX-2 sıcaklık kontrol arızası")   # the same sample: the same numbers
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "web_screens.py"), "home", f"tasks/id/{card_id}",
                            "--user", "bakim.mudur", "--phone", "--out", str(shots)],
                           capture_output=True, text=True, timeout=600, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        pics = sorted(shots.glob("*_phone.png"))
        if pics:                                           # what was taken (a page's own warning is no failure)
            phone = [QImage(str(p)) for p in pics]
        else:
            print("telefon görünümü atlandı (Edge?)", r.stdout[-300:], r.stderr[-300:], flush=True)

    # ---------------------------------------------------------------- drawing
    NAVY0, NAVY1 = QColor("#0B1526"), QColor("#13284A")
    logo = app_icon.image(160)

    def stage(p: QPainter):
        g = QLinearGradient(0, 0, W, H)
        g.setColorAt(0, NAVY0)
        g.setColorAt(1, NAVY1)
        p.fillRect(0, 0, W, H, g)

    def font(px, bold=False):
        f = QFont("Segoe UI")
        f.setPixelSize(px)
        f.setBold(bold)
        return f

    def text(p, rect, s, px, bold=False, color=QColor("#FFFFFF"), align=Qt.AlignmentFlag.AlignCenter):
        p.setFont(font(px, bold))
        p.setPen(color)
        p.drawText(rect, int(align) | int(Qt.TextFlag.TextWordWrap), s)

    def screen(p: QPainter, img: QImage, t: float):
        """The window on the stage: rounded, with a shadow, zooming in slowly (t: 0 → 1)."""
        x, y = (W - SHOT_W) / 2, 40
        box = QRectF(x, y, SHOT_W, SHOT_H)
        for i in range(14, 0, -2):                                 # a soft shadow
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 0, 0, 10))
            p.drawRoundedRect(box.adjusted(-i, -i + 8, i, i + 8), 14 + i, 14 + i)
        clip = QPainterPath()
        clip.addRoundedRect(box, 12, 12)
        p.save()
        p.setClipPath(clip)
        z = 1.0 + 0.05 * t
        sw, sh = img.width() / z, img.height() / z
        sx, sy = (img.width() - sw) * 0.5, (img.height() - sh) * 0.35
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.drawImage(box, img, QRectF(sx, sy, sw, sh))
        p.restore()
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(box, 12, 12)

    def caption(p: QPainter, title: str, sub: str, alpha: float):
        a_ = int(255 * alpha)
        top = 40 + SHOT_H + 22
        text(p, QRectF(0, top, W, 50), title, 38, True, QColor(255, 255, 255, a_))
        text(p, QRectF(0, top + 50, W, 40), sub, 24, False, QColor(190, 205, 230, a_))

    def phones(p: QPainter, imgs, t: float):
        n = len(imgs)
        ph_h = 860
        for i, img in enumerate(imgs):
            ph_w = ph_h * img.width() / max(1, img.height())
            cx = W / 2 + (i - (n - 1) / 2) * (ph_w + 120)
            body = QRectF(cx - ph_w / 2 - 14, 30 + 10 * (1 - t), ph_w + 28, ph_h + 28)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#05080F"))
            p.drawRoundedRect(body, 42, 42)
            scr = body.adjusted(14, 14, -14, -14)
            clip = QPainterPath()
            clip.addRoundedRect(scr, 30, 30)
            p.save()
            p.setClipPath(clip)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            p.drawImage(scr, img, QRectF(0, 0, img.width(), min(img.height(), img.width() * ph_h / ph_w)))
            p.restore()

    def card_frame(lines, t: float, end=False):
        def draw(p: QPainter):
            stage(p)
            a_ = min(1.0, t * 2.5)
            p.setOpacity(a_)
            size = 150
            p.drawImage(QRectF((W - size) / 2, 250 if not end else 170, size, size), logo)
            y = 430 if not end else 350
            text(p, QRectF(0, y, W, 90), "OPERIX", 84, True)
            text(p, QRectF(0, y + 95, W, 50), lines[0], 34, False, QColor(190, 205, 230))
            for k, line in enumerate(lines[1:]):
                text(p, QRectF(0, y + 175 + k * 52, W, 46), line, 28, False, QColor(150, 175, 215))
            p.setOpacity(1.0)
        return draw

    # ---------------------------------------------------------------- the timeline: (draw(t), seconds)
    per = a.seconds_per_scene
    timeline = [(lambda t: card_frame(["Dijital iş, görev ve proje takip platformu",
                                       "Bakım işlerini planlayın, takip edin, gecikmeyi nedeniyle görün."], t), 4.5)]
    for title, sub, imgs in scenes:
        for k, img in enumerate(imgs):
            def draw(t, img=img, title=title, sub=sub, first=k == 0):
                def f(p):
                    stage(p)
                    screen(p, img, t)
                    caption(p, title, sub, min(1.0, t * 4) if first else 1.0)
                return f
            timeline.append((draw, per if len(imgs) == 1 else per * 0.75))
    if phone:
        def draw_phone(t):
            def f(p):
                stage(p)
                phones(p, phone, t)
                caption(p, "Telefondan da", "Aynı işler web arayüzünde: sahada telefondan başlatın, "
                                            "güncelleyin, fotoğraf ekleyin.", min(1.0, t * 4))
            return f
        timeline.append((draw_phone, per))
    timeline.append((lambda t: card_frame(["Masaüstü · Web · Telefon",
                                           "Planla · Ata · Takip et · Onayla · Raporla",
                                           "Her değişiklik geçmişe yazılır; hiçbir iş kaybolmaz."], t, end=True),
                     5.5))

    # ---------------------------------------------------------------- render
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    vw = None
    # H.264 when OpenH264 is there; else MPEG-4 (Windows, PowerPoint, VLC play it; ~1.5 MB / s); Windows' own H.264
    # encoder last: it writes a fixed ~60 Mbit/s (≈ 450 MB a minute)
    for api, codec in ((cv2.CAP_FFMPEG, "avc1"), (cv2.CAP_FFMPEG, "mp4v"), (cv2.CAP_MSMF, "H264")):
        vw = cv2.VideoWriter(str(out), api, cv2.VideoWriter_fourcc(*codec), FPS, (W, H))
        if vw.isOpened():
            print(f"kodlayıcı: {codec}", flush=True)
            break
    if vw is None or not vw.isOpened():
        sys.exit("MP4 yazılamadı (OpenCV / ffmpeg)")
    frame = QImage(W, H, QImage.Format.Format_RGB888)
    prev = QImage(W, H, QImage.Format.Format_RGB888)

    def paint(draw_fn, t) -> QImage:
        frame.fill(0)
        p = QPainter(frame)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        draw_fn(t)(p)
        p.end()
        return frame

    def write(img: QImage):
        ptr = img.constBits()
        ptr.setsize(img.sizeInBytes())
        arr = np.frombuffer(ptr, np.uint8).reshape(H, img.bytesPerLine())[:, :W * 3].reshape(H, W, 3)
        vw.write(cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))

    total = 0
    print("video yazılıyor…", flush=True)
    for i, (draw_fn, secs) in enumerate(timeline):
        n = max(1, int(secs * FPS))
        fade = int(FADE * FPS) if i else 0
        for k in range(n):
            img = paint(draw_fn, k / max(1, n - 1))
            if k < fade:                                   # cross-fade from the last frame of the scene before
                mix = QImage(prev)
                p = QPainter(mix)
                p.setOpacity(k / fade)
                p.drawImage(0, 0, img)
                p.end()
                img = mix
            write(img)
            total += 1
        prev = paint(draw_fn, 1.0).copy()                  # where the next scene fades in from
    vw.release()
    print(f"{out} · {total / FPS:.0f} sn · {total} kare")
    return 0


if __name__ == "__main__":
    sys.exit(main())
