"""Scene 4 (17.5 - 24.5s): Live typing across all 4 styles, Shadow DOM & code exclusion."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import (
    Composition,
    Position,
    Text,
    Tween,
    VideoClip,
)

from components import BrowserWindow, InfoCard, StatusPill, StudioBackground

DURATION = 7.0


def build(captures_dir: Path) -> Composition:
    typing_clip = VideoClip(
        source=captures_dir / "live_typing.mp4",
        size=(1440, 860),
        offset=0.0,
        loop=False,
    )

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            StudioBackground(),
            Text(
                content="LIVE TYPING  ·  SHADOW DOM  ·  4 STYLES",
                font_family="Inter",
                font_size=20,
                font_weight=700,
                letter_spacing=2.0,
                fill="#94a3b8",
                anchor="baseline",
                position=Position(x=340, y=68),
            ),
            StatusPill(
                label="REAL-TIME OPENTYPE",
                bg_color="#1c2f8c",
                text_color="#f8fafc",
                dot_color="#ffe838",
                border_color="#60a5fa66",
                width=292,
                height=44,
                position=Position(x=1288, y=38),
            ),
            BrowserWindow(
                url="localhost/live-composer  (zero page CSS)",
                content=typing_clip,
                extension_on=True,
                position=Position(x=240, y=68),
                scale=0.85,
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, easing="ease_out"),
            ),
            InfoCard(
                title="Sprouts as you type — everywhere",
                subtitle="Works in text boxes, Shadow DOM components & Google Docs / Sheets.",
                accent="#ffe838",
                width=680,
                height=90,
                position=Position(
                    x=620,
                    y=Tween(from_value=996, to_value=940, duration=0.5, start_at=0.6, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=0.6, easing="ease_out"),
            ),
        ),
    )
