"""Reusable fframes.compose components for the Sawit Sans Everywhere demo video."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import Field
from fframes.compose import (
    Blur,
    Circle,
    Component,
    Composite,
    Composition,
    Filter,
    Flood,
    Image,
    LinearGradient,
    Mask,
    Merge,
    Offset,
    Position,
    RadialGradient,
    Rectangle,
    Samples,
    Stop,
    Stroke,
    Text,
    Tween,
    VectorPath,
)

DEMO_DIR = Path(__file__).resolve().parent
ROOT_DIR = DEMO_DIR.parent
ICON_48 = ROOT_DIR / "icons" / "48.png"
ICON_128 = ROOT_DIR / "icons" / "128.png"

Scalar = float | Tween | Samples


def drop_shadow(dy: float = 22, sigma: float = 24, color: str = "#00000088") -> Filter:
    return Filter(
        region=(-0.08, -0.08, 1.16, 1.20),
        steps=(
            Blur(result="blur", source="SourceAlpha", sigma=(sigma, sigma)),
            Offset(result="shifted", source="blur", dx=0, dy=dy),
            Flood(result="tint", color=color),
            Composite(result="shadow", source="tint", destination="shifted", operator="in"),
            Merge(result="out", sources=("shadow", "SourceGraphic")),
        ),
    )


class PlacedComponent(Component):
    """Base Component that forwards standard placement & animation fields to its root Composition."""

    position: Position = Field(default_factory=Position)
    opacity: Scalar = 1.0
    scale: Scalar = 1.0


class NotebookBackground(PlacedComponent):
    """Sawit Sans demo paper texture: crisp off-white, faint blue rules, rose margin."""

    size: tuple[int, int] = (1920, 1080)

    def compose(self) -> Composition:
        w, h = self.size
        rules = tuple(
            Rectangle(
                size=(w, 2),
                fill="#dbe6fa",
                position=Position(x=0, y=y),
            )
            for y in range(120, h, 64)
        )
        return Composition(
            size=self.size,
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            children=(
                Rectangle(size=(w, h), fill="#fafcff"),
                *rules,
                Rectangle(size=(3, h), fill="#f2a0a8", position=Position(x=168, y=0)),
                Rectangle(size=(w, 46), fill="#ffe838", position=Position(x=0, y=0)),
                Text(
                    content="PARODY  ·  Not affiliated with any government, state institution, or palm oil company.",
                    font_family="Inter",
                    font_size=20,
                    font_weight=600,
                    fill="#1a1a1a",
                    position=Position(x=198, y=12),
                ),
            ),
        )


class StudioBackground(PlacedComponent):
    """Deep navy studio canvas with subtle warm-red & cobalt ambient radial glow."""

    size: tuple[int, int] = (1920, 1080)

    def compose(self) -> Composition:
        w, h = self.size
        glow_navy = RadialGradient(
            center=(0.22, 0.25),
            radius=0.58,
            stops=(Stop(offset=0.0, color="#1e3a8a55"), Stop(offset=1.0, color="#0d142400")),
        )
        glow_red = RadialGradient(
            center=(0.82, 0.80),
            radius=0.52,
            stops=(Stop(offset=0.0, color="#e61a1a38"), Stop(offset=1.0, color="#0d142400")),
        )
        base_grad = LinearGradient(
            start=(0, 0),
            end=(1, 1),
            stops=(Stop(offset=0.0, color="#0b1222"), Stop(offset=1.0, color="#131c31")),
        )
        return Composition(
            size=self.size,
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            children=(
                Rectangle(size=(w, h), fill=base_grad),
                Rectangle(size=(w, h), fill=glow_navy),
                Rectangle(size=(w, h), fill=glow_red),
            ),
        )


class StatusPill(PlacedComponent):
    """Compact status badge used in scene headers and intro chips."""

    label: str
    bg_color: str = "#1e293b"
    text_color: str = "#f8fafc"
    dot_color: str = "#22c55e"
    width: int = 260
    height: int = 44
    border_color: str = "#ffffff26"
    font_size: int = 18

    def compose(self) -> Composition:
        return Composition(
            size=(self.width, self.height),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            children=(
                Rectangle(
                    size=(self.width, self.height),
                    radius=self.height // 2,
                    fill=self.bg_color,
                    stroke=Stroke(color=self.border_color, width=1.5),
                ),
                Circle(
                    radius=6,
                    fill=self.dot_color,
                    position=Position(x=18, y=self.height / 2 - 6),
                ),
                Text(
                    content=self.label,
                    font_family="Inter",
                    font_size=self.font_size,
                    font_weight=700,
                    fill=self.text_color,
                    anchor="baseline",
                    baseline="central",
                    position=Position(x=40, y=self.height / 2),
                ),
            ),
        )


class PalmDivider(PlacedComponent):
    """Vector palm-tree divider mirroring Sawit Sans's signature red underline."""

    width: int = 620
    palm_count: int = 9
    color: str = "#e61a1a"
    reveal_duration: float = 0.7
    start_at: float = 0.35

    def _palm_svg_path(self, cx: float, ground_y: float, h: float) -> str:
        # Simplified crisp palm silhouette matching Sawit Sans's short trunk & arching fronds.
        def p(dx: float, dy: float) -> str:
            return f"{cx + dx * h:.1f},{ground_y - dy * h:.1f}"

        parts = [f"M{p(-0.10, 0)} L{p(-0.08, 0.52)} L{p(0.08, 0.52)} L{p(0.10, 0)} Z"]
        fronds = (
            ((0, 0.46), (0.35, 0.68), (0.52, 0.18)),
            ((0, 0.49), (0.48, 0.88), (0.66, 0.44)),
            ((0, 0.50), (0.40, 1.04), (0.62, 0.78)),
            ((0, 0.50), (0.14, 1.06), (0.36, 1.02)),
        )
        for side in (1, -1):
            for (x0, y0), (qx, qy), (x1, y1) in fronds:
                parts.append(
                    f"M{p(side * x0, y0 - 0.04)} Q{p(side * qx, qy + 0.05)} {p(side * x1, y1)} "
                    f"Q{p(side * qx, qy - 0.06)} {p(side * x0, y0 + 0.05)} Z"
                )
        return " ".join(parts)

    def compose(self) -> Composition:
        h = 56
        ground_y = 46.0
        paths = " ".join(
            self._palm_svg_path(self.width * (i + 0.5) / self.palm_count, ground_y, 38.0)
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
                    radius=3,
                    fill=self.color,
                    position=Position(x=0, y=ground_y - 2),
                ),
                VectorPath(
                    size=(self.width, h),
                    segments=paths,
                    fill=self.color,
                ),
            ),
        )


class BrowserWindow(PlacedComponent):
    """Framed browser window shell hosting real 1440x860 Edge screenshots or MP4 clips."""

    url: str
    content: Any
    extension_on: bool = True
    content_width: int = 1440
    content_height: int = 860
    chrome_height: int = 48

    def compose(self) -> Composition:
        w = self.content_width
        h = self.content_height + self.chrome_height
        dot_color = "#22c55e" if self.extension_on else "#94a3b8"
        pill_x = 180
        pill_w = w - 360

        return Composition(
            size=(w, h),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            filter=drop_shadow(dy=26, sigma=26, color="#00000090"),
            children=(
                Rectangle(
                    size=(w, h),
                    radius=16,
                    fill="#ffffff",
                    stroke=Stroke(color="#ffffff30", width=1.5),
                ),
                Rectangle(
                    size=(w, self.chrome_height),
                    radius=16,
                    fill="#f1f5f9",
                ),
                Rectangle(
                    size=(w, 16),
                    fill="#f1f5f9",
                    position=Position(x=0, y=self.chrome_height - 16),
                ),
                Rectangle(
                    size=(w, 1),
                    fill="#cbd5e1",
                    position=Position(x=0, y=self.chrome_height - 1),
                ),
                Circle(radius=6.5, fill="#ff5f56", position=Position(x=20, y=17.5)),
                Circle(radius=6.5, fill="#ffbd2e", position=Position(x=42, y=17.5)),
                Circle(radius=6.5, fill="#27c93f", position=Position(x=64, y=17.5)),
                Rectangle(
                    size=(pill_w, 30),
                    radius=8,
                    fill="#ffffff",
                    stroke=Stroke(color="#cbd5e1", width=1),
                    position=Position(x=pill_x, y=9),
                ),
                Text(
                    content=self.url,
                    font_family="Inter",
                    font_size=15,
                    font_weight=600,
                    fill="#334155",
                    anchor="baseline",
                    baseline="central",
                    text_anchor="middle",
                    position=Position(x=w / 2, y=24),
                ),
                Image(
                    source=ICON_48,
                    size=(26, 26),
                    position=Position(x=w - 50, y=11),
                ),
                Circle(
                    radius=5,
                    fill=dot_color,
                    stroke=Stroke(color="#f1f5f9", width=1.5),
                    position=Position(x=w - 30, y=28),
                ),
                Composition(
                    size=(w, self.content_height),
                    position=Position(x=0, y=self.chrome_height),
                    mask=Mask(size=(w, self.content_height), radius=0),
                    children=(self.content,),
                ),
            ),
        )


class InfoCard(PlacedComponent):
    """Floating dark translucent callout card for feature annotations."""

    title: str
    subtitle: str
    accent: str = "#e61a1a"
    width: int = 440
    height: int = 92

    def compose(self) -> Composition:
        return Composition(
            size=(self.width, self.height),
            position=self.position,
            opacity=self.opacity,
            scale=self.scale,
            filter=drop_shadow(dy=12, sigma=16, color="#00000070"),
            children=(
                Rectangle(
                    size=(self.width, self.height),
                    radius=14,
                    fill="#0f172aee",
                    stroke=Stroke(color="#ffffff2e", width=1.5),
                ),
                Rectangle(
                    size=(6, self.height - 28),
                    radius=3,
                    fill=self.accent,
                    position=Position(x=18, y=14),
                ),
                Text(
                    content=self.title,
                    font_family="Inter",
                    font_size=22,
                    font_weight=700,
                    fill="#f8fafc",
                    anchor="baseline",
                    position=Position(x=38, y=40),
                ),
                Text(
                    content=self.subtitle,
                    font_family="Inter",
                    font_size=16,
                    font_weight=400,
                    fill="#cbd5e1",
                    anchor="baseline",
                    position=Position(x=38, y=68),
                ),
            ),
        )
