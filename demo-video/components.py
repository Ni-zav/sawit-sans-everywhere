"""Komponen editorial fframes.compose untuk video demo Sawit Sans Everywhere.

Mengadopsi sistem visual asli nairkivm/sawit-sans:
  - kertas hangat  #f6f5ec
  - tinta arang    #0e0e0c
  - merah sawit    #e61a1a
  - abu editorial  #6e6c63 / #a8a59a
  - garis rambut   #d8d5c8 / #2a2926
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from pydantic import Field
from fframes.compose import (
    Blur,
    Component,
    Composite,
    Composition,
    Filter,
    Flood,
    Image,
    Mask,
    Merge,
    Offset,
    Position,
    Rectangle,
    Samples,
    Stroke,
    Text,
    Tween,
    VectorPath,
)

DEMO_DIR = Path(__file__).resolve().parent
ROOT_DIR = DEMO_DIR.parent
ICON_48 = ROOT_DIR / "icons" / "48.png"

PAPER = "#f6f5ec"
INK = "#0e0e0c"
RED = "#e61a1a"
MUTED = "#6e6c63"
MUTED_DARK = "#a8a59a"
RULE = "#d8d5c8"
RULE_DARK = "#2a2926"
CHROME = "#eeece0"

Scalar = float | Tween | Samples

# Proporsi pohon sawit sesuai nairkivm/sawit-sans (src/sawit_sans/glyphs.py).
_FRONDS = (
    ((0.0, 0.46), (0.34, 0.66), (0.50, 0.20), 0.044),
    ((0.0, 0.48), (0.46, 0.86), (0.64, 0.42), 0.044),
    ((0.0, 0.50), (0.38, 1.02), (0.62, 0.74), 0.044),
    ((0.0, 0.50), (0.14, 1.04), (0.36, 1.00), 0.044),
)


def _mix_hex(a: str, b: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    ra, ga, ba = int(a[1:3], 16), int(a[3:5], 16), int(a[5:7], 16)
    rb, gb, bb = int(b[1:3], 16), int(b[3:5], 16), int(b[5:7], 16)
    r = round(ra + (rb - ra) * t)
    g = round(ga + (gb - ga) * t)
    bl = round(ba + (bb - ba) * t)
    return f"#{r:02x}{g:02x}{bl:02x}"


def _palm_path(cx: float, ground_y: float, size: float) -> str:
    def p(dx: float, dy: float) -> str:
        return f"{cx + dx * size:.1f},{ground_y - dy * size:.1f}"

    parts = [f"M{p(-0.11, 0)} L{p(-0.085, 0.50)} L{p(0.085, 0.50)} L{p(0.11, 0)} Z"]
    for side in (1, -1):
        for (x0, y0), (qx, qy), (x1, y1), half in _FRONDS:
            length = math.hypot(qx - x0, qy - y0)
            nx, ny = -(qy - y0) / length * half, (qx - x0) / length * half
            ax0, ay0 = side * (x0 + nx), y0 + ny
            acx, acy = side * (qx + nx), qy + ny
            bx0, by0 = side * (x0 - nx), y0 - ny
            bcx, bcy = side * (qx - nx), qy - ny
            parts.append(
                f"M{p(ax0, ay0)} Q{p(acx, acy)} {p(side * x1, y1)} "
                f"Q{p(bcx, bcy)} {p(bx0, by0)} Z"
            )
    return " ".join(parts)


def tight_shadow(dy: float = 10, sigma: float = 14, color: str = "#00000028") -> Filter:
    return Filter(
        region=(-0.04, -0.04, 1.08, 1.10),
        steps=(
            Blur(result="blur", source="SourceAlpha", sigma=(sigma, sigma)),
            Offset(result="shifted", source="blur", dx=0, dy=dy),
            Flood(result="tint", color=color),
            Composite(result="shadow", source="tint", destination="shifted", operator="in"),
            Merge(result="out", sources=("shadow", "SourceGraphic")),
        ),
    )


class PlacedComponent(Component):
    """Component dasar yang meneruskan posisi, opasitas, dan skala ke Composition akar."""

    position: Position = Field(default_factory=Position)
    opacity: Scalar = 1.0
    scale: Scalar = 1.0


class PalmUnderline(PlacedComponent):
    """Garis tanah merah dan barisan pohon sawit yang tumbuh dari kiri ke kanan."""

    width: int = 720
    palm_count: int = 12
    color: str = RED
    reveal_duration: float = 0.72
    start_at: float = 0.0

    def compose(self) -> Composition:
        h = 56
        ground_y = 46.0
        paths = " ".join(
            _palm_path(self.width * (i + 0.5) / self.palm_count, ground_y, 38.0)
            for i in range(self.palm_count)
        )
        mask = Mask(
            size=(
                Tween(
                    from_value=1,
                    to_value=self.width,
                    duration=self.reveal_duration,
                    start_at=self.start_at,
                    easing="ease_in_out",
                ),
                h,
            ),
            position=(0, 0),
        )
        return Composition(
            size=(self.width, h),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            mask=mask,
            children=(
                Rectangle(
                    size=(self.width, 6),
                    fill=self.color,
                    position=Position(x=0, y=ground_y - 2),
                ),
                VectorPath(size=(self.width, h), segments=paths, fill=self.color),
            ),
        )


class PlantationHills(PlacedComponent):
    """Lima lapisan bukit perkebunan sawit bergaya poster asli Sawit Sans."""

    variant: str = "light"  # "light" di atas kertas #f6f5ec, "dark" di atas tinta #0e0e0c
    width: int = 1920
    height: int = 340
    rows: int = 5
    start_at: float = 0.0

    def compose(self) -> Composition:
        w, h = self.width, self.height
        layers = []
        for i in range(self.rows):
            d = i / max(1, self.rows - 1)
            size = 42.0 + (112.0 - 42.0) * (d ** 1.35)
            gap = size * 1.18
            base_y = 86.0 + (h - 24.0 - 86.0) * (d ** 1.2)
            amp = 26.0 - 12.0 * d

            def ridge(x: float, _base: float = base_y, _amp: float = amp, _i: int = i) -> float:
                return (
                    _base
                    + math.sin(x * 0.0031 + _i * 1.9) * _amp
                    + math.sin(x * 0.0067 + _i * 4.1) * _amp * 0.38
                )

            if self.variant == "dark":
                ground_color = _mix_hex("#1c0d0b", INK, d)
                palm_color = _mix_hex("#4a1210", RED, d)
            else:
                ground_color = _mix_hex("#f8dcd3", RED, d)
                palm_color = _mix_hex("#f0a09a", "#b80f0f", d)

            pts = [f"M0,{h}"]
            for x in range(0, w + 1, 24):
                pts.append(f"L{x},{ridge(x):.1f}")
            pts.append(f"L{w},{h} Z")
            hill_d = " ".join(pts)

            palm_parts = []
            offset_x = (i * gap * 0.48) % gap
            x = -gap * 0.5 + offset_x
            while x < w + gap * 0.5:
                palm_parts.append(_palm_path(x, ridge(max(0.0, min(float(w), x))) + 3.0, size))
                x += gap
            palms_d = " ".join(palm_parts)

            rise_offset = Tween(
                from_value=140.0 + i * 28.0,
                to_value=0.0,
                duration=0.75 + i * 0.08,
                start_at=self.start_at + i * 0.05,
                easing="ease_out",
            )
            layers.append(
                Composition(
                    size=(w, h),
                    position=Position(x=0, y=rise_offset),
                    children=(
                        VectorPath(size=(w, h), segments=hill_d, fill=ground_color),
                        VectorPath(size=(w, h), segments=palms_d, fill=palm_color),
                    ),
                )
            )

        return Composition(
            size=(w, h),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            children=tuple(layers),
        )


class EditorialBrowser(PlacedComponent):
    """Bingkai browser tipis dan jujur: tanpa lampu lalu lintas palsu, tanpa glow."""

    url: str
    content: Any
    extension_on: bool = True
    dark_bg: bool = False
    content_width: int = 1660
    content_height: int = 862
    chrome_height: int = 38

    def compose(self) -> Composition:
        w = self.content_width
        h = self.content_height + self.chrome_height
        border = RULE_DARK if self.dark_bg else RULE
        bar_bg = "#1c1b18" if self.dark_bg else CHROME
        url_color = "#d6d3c8" if self.dark_bg else "#3f3e38"
        indicator = RED if self.extension_on else "#8a877d"
        shadow_color = "#00000058" if self.dark_bg else "#00000020"

        return Composition(
            size=(w, h),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            filter=tight_shadow(dy=10, sigma=14, color=shadow_color),
            children=(
                Rectangle(
                    size=(w, h),
                    fill="#ffffff",
                    stroke=Stroke(color=border, width=1.5),
                ),
                Rectangle(
                    size=(w, self.chrome_height),
                    fill=bar_bg,
                ),
                Rectangle(
                    size=(w, 1),
                    fill=border,
                    position=Position(x=0, y=self.chrome_height - 1),
                ),
                Text(
                    content=self.url,
                    font_family="Inter",
                    font_size=15,
                    font_weight=600,
                    fill=url_color,
                    anchor="baseline",
                    baseline="central",
                    position=Position(x=20, y=self.chrome_height / 2),
                ),
                Image(
                    source=ICON_48,
                    size=(22, 22),
                    position=Position(x=w - 38, y=7),
                ),
                Rectangle(
                    size=(22, 3),
                    fill=indicator,
                    position=Position(x=w - 38, y=31),
                ),
                Composition(
                    size=(w, self.content_height),
                    position=Position(x=0, y=self.chrome_height),
                    mask=Mask(size=(w, self.content_height), radius=0),
                    children=(self.content,),
                ),
            ),
        )
