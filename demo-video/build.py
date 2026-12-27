"""Kompilasi, pratinjau, dan render video demo Sawit Sans Everywhere (1080p, 30 fps).

Pakai:
  python demo-video/build.py --preview   # contact sheet + frame kunci PNG
  python demo-video/build.py --render    # render MP4 penuh H.264 + AAC faststart
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
if str(DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(DEMO_DIR))

from PIL import Image as PILImage, ImageDraw, ImageFont
from fframes.compose import Audio, Composition, RenderOptions, Video

from scenes import (
    scene_01_intro,
    scene_02_wikipedia,
    scene_03_github,
    scene_04_typing,
    scene_05_popup,
    scene_06_outro,
)

CAPTURES_DIR = DEMO_DIR / "captures"
OUT_DIR = DEMO_DIR / "out"
FONTS_DIR = DEMO_DIR / "assets" / "fonts"
OUTPUT_MP4 = OUT_DIR / "sawit-sans-everywhere-demo.mp4"

FPS = 30
WIDTH = 1920
HEIGHT = 1080


def build_video(backend: str = "skia") -> Video:
    fonts = (
        FONTS_DIR / "Inter-Regular.ttf",
        FONTS_DIR / "Inter-Bold.ttf",
        FONTS_DIR / "Inter-Italic.ttf",
        FONTS_DIR / "Inter-BoldItalic.ttf",
    )
    missing = [str(p) for p in fonts if not p.is_file()]
    if missing:
        raise SystemExit(f"File font belum ada: {missing}. Jalankan `python demo-video/capture.py` dulu.")

    s1 = scene_01_intro.build()
    s2 = scene_02_wikipedia.build(CAPTURES_DIR)
    s3 = scene_03_github.build(CAPTURES_DIR)
    s4 = scene_04_typing.build(CAPTURES_DIR)
    s5 = scene_05_popup.build(CAPTURES_DIR)
    s6 = scene_06_outro.build()

    t1 = 0.0
    t2 = t1 + scene_01_intro.DURATION
    t3 = t2 + scene_02_wikipedia.DURATION
    t4 = t3 + scene_03_github.DURATION
    t5 = t4 + scene_04_typing.DURATION
    t6 = t5 + scene_05_popup.DURATION
    total = t6 + scene_06_outro.DURATION

    soundtrack = CAPTURES_DIR / "soundtrack.wav"
    children = [
        s1.at(t1, duration=scene_01_intro.DURATION),
        s2.at(t2, duration=scene_02_wikipedia.DURATION),
        s3.at(t3, duration=scene_03_github.DURATION),
        s4.at(t4, duration=scene_04_typing.DURATION),
        s5.at(t5, duration=scene_05_popup.DURATION),
        s6.at(t6, duration=scene_06_outro.DURATION),
    ]
    if soundtrack.is_file():
        children.append(Audio(source=soundtrack).at(0.0, duration=total))
    else:
        print(f"Peringatan: {soundtrack} belum ada — pratinjau dirender tanpa suara.")

    return Video(
        resolution=(WIDTH, HEIGHT),
        fps=FPS,
        backend=backend,
        fonts=fonts,
        load_system_fonts=False,
        composition=Composition(
            size=(WIDTH, HEIGHT),
            duration=total,
            children=tuple(children),
        ),
    )


def make_contact_sheet(frames: list[tuple[float, Path]], out_path: Path, cols: int = 4) -> None:
    tw, th = 480, 270
    pad = 16
    label_h = 28
    rows = (len(frames) + cols - 1) // cols
    canvas = PILImage.new(
        "RGB",
        (cols * tw + (cols + 1) * pad, rows * (th + label_h) + (rows + 1) * pad),
        (14, 14, 12),
    )
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(FONTS_DIR / "Inter-Bold.ttf"), 16)
    for idx, (t, img_path) in enumerate(frames):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + label_h + pad)
        im = PILImage.open(img_path).convert("RGB").resize((tw, th), PILImage.Resampling.LANCZOS)
        canvas.paste(im, (x, y + label_h))
        draw.text((x + 6, y + 5), f"t = {t:05.2f}s  (frame {round(t * FPS)})", font=font, fill=(246, 245, 236))
    canvas.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bangun video demo Sawit Sans Everywhere.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--preview", action="store_true", help="Render contact sheet dan frame kunci PNG.")
    group.add_argument("--render", action="store_true", help="Render MP4 penuh 1080p.")
    parser.add_argument("--backend", default="skia", choices=("skia", "cpu", "vulkan"))
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    video = build_video(backend=args.backend)
    total = video.composition.duration
    total_frames = round(total * FPS)
    print(f"Kompilasi {WIDTH}x{HEIGHT} @ {FPS}fps ({total:.1f}s, {total_frames} frame) di backend={args.backend}...")
    compiled = video.compile()

    if args.preview:
        sheet_times = (1.6, 3.6, 5.2, 6.3, 8.8, 12.2, 16.0, 18.8, 22.8, 26.0, 27.6, 30.8)
        sheet_entries: list[tuple[float, Path]] = []
        preview_dir = OUT_DIR / "previews"
        preview_dir.mkdir(parents=True, exist_ok=True)
        for old in preview_dir.glob("*.png"):
            old.unlink()
        for t in sheet_times:
            idx = min(total_frames - 1, round(t * FPS))
            out_png = preview_dir / f"frame_{t:05.2f}s.png"
            compiled.save_png(out_png, index=idx)
            sheet_entries.append((t, out_png))
            print(f"Wrote {out_png.relative_to(OUT_DIR)} (frame {idx})")
        make_contact_sheet(sheet_entries, OUT_DIR / "contact_sheet.png", cols=4)
    else:
        options = RenderOptions(
            encoder="libopenh264",
            bitrate=12_000_000,
            concurrency=6,
        )
        raw_mp4 = OUT_DIR / "_raw_render.mp4"
        print(f"Merender {OUTPUT_MP4} (H.264 / libopenh264)...")
        compiled.render(raw_mp4, options=options)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", str(raw_mp4),
                "-c", "copy",
                "-movflags", "+faststart",
                str(OUTPUT_MP4),
            ],
            check=True,
        )
        raw_mp4.unlink(missing_ok=True)
        print(f"Wrote {OUTPUT_MP4} ({OUTPUT_MP4.stat().st_size / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()
