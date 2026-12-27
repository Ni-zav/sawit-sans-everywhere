"""Generate crisp 16, 48, and 128 px icons for Sawit Sans Everywhere.

Draws a bold Inter 'S' above Sawit Sans's signature red ground line and palm-tree silhouettes
on a rounded paper-white badge, supersampled for clean antialiasing at every toolbar size.

Usage: python tools/make_icons.py <path-to-Inter-Bold.ttf>
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RED = (230, 26, 26, 255)  # Matches Sawit Sans CPAL red (0.9, 0.1, 0.1)
INK = (28, 47, 140, 255)  # Matches Sawit Sans demo notebook ink (#1c2f8c)
PAPER = (250, 252, 255, 255)  # Matches Sawit Sans demo paper (#fafcff)
BORDER = (183, 202, 240, 255)  # Matches Sawit Sans demo rule (#b7caf0)

# Fronds & trunk proportions from nairkivm/sawit-sans (src/sawit_sans/glyphs.py).
FRONDS = [
    ((0, 0.46), (0.34, 0.66), (0.50, 0.20), 0.052),
    ((0, 0.48), (0.46, 0.86), (0.64, 0.42), 0.052),
    ((0, 0.50), (0.38, 1.02), (0.62, 0.74), 0.052),
    ((0, 0.50), (0.14, 1.04), (0.36, 1.00), 0.052),
]
TRUNK = [(-0.12, 0.0), (-0.09, 0.52), (0.09, 0.52), (0.12, 0.0)]


def _quad_pts(p0, p1, p2, steps=12):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def draw_palm(draw, cx, ground_y, height, fill):
    def place(x, y):
        return (cx + x * height, ground_y - y * height)

    draw.polygon([place(x, y) for x, y in TRUNK], fill=fill)
    for side in (1, -1):
        for (x0, y0), (qx, qy), (x1, y1), half in FRONDS:
            length = math.hypot(qx - x0, qy - y0)
            nx, ny = -(qy - y0) / length * half, (qx - x0) / length * half
            top = _quad_pts(
                place(side * (x0 + nx), y0 + ny),
                place(side * (qx + nx), qy + ny),
                place(side * x1, y1),
            )
            bot = _quad_pts(
                place(side * x1, y1),
                place(side * (qx - nx), qy - ny),
                place(side * (x0 - nx), y0 - ny),
            )
            draw.polygon(top + bot[1:], fill=fill)


def render_icon(size, font_path):
    scale = 8 if size <= 48 else 4
    w = size * scale
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = round(w * 0.04)
    radius = round(w * 0.22)
    border_w = max(scale, round(w * 0.03))
    draw.rounded_rectangle(
        [pad, pad, w - pad, w - pad],
        radius=radius,
        fill=PAPER,
        outline=BORDER,
        width=border_w,
    )

    # Letter "S" in Inter Bold, positioned cleanly above the red palm underline.
    font_size = round(w * (0.64 if size >= 48 else 0.68))
    font = ImageFont.truetype(str(font_path), font_size)
    bbox = draw.textbbox((0, 0), "S", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (w - tw) / 2 - bbox[0]
    ty = w * (0.11 if size >= 48 else 0.08) - bbox[1]
    draw.text((tx, ty), "S", font=font, fill=INK)

    # Red ground line + row of palm trees (3 at 48/128 px, 2 bolder palms at 16 px).
    ground_y = w * 0.855
    line_h = max(scale, round(w * (0.045 if size >= 48 else 0.075)))
    x_left = w * 0.16
    x_right = w * 0.84
    draw.rounded_rectangle(
        [x_left, ground_y - line_h / 2, x_right, ground_y + line_h / 2],
        radius=line_h / 2,
        fill=RED,
    )

    palm_count = 3 if size >= 48 else 2
    palm_h = w * (0.175 if size >= 48 else 0.21)
    span = x_right - x_left
    for i in range(palm_count):
        px = x_left + span * (i + 0.5) / palm_count
        draw_palm(draw, px, ground_y, palm_h, RED)

    return img.resize((size, size), Image.Resampling.LANCZOS)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/make_icons.py <path-to-Inter-Bold.ttf>")
    font_path = Path(sys.argv[1])
    out_dir = Path(__file__).resolve().parents[1] / "icons"
    out_dir.mkdir(parents=True, exist_ok=True)
    for size in (16, 48, 128):
        out = out_dir / f"{size}.png"
        render_icon(size, font_path).save(out, optimize=True)
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
