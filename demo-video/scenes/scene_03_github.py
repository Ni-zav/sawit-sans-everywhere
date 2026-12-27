"""Scene 3 (11.0 - 17.5s): Real GitHub repository live smooth scroll."""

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

DURATION = 6.5


def build(captures_dir: Path) -> Composition:
    scroll_clip = VideoClip(
        source=captures_dir / "github_scroll.mp4",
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
                content="REAL WEBSITE  ·  GITHUB REPOSITORY",
                font_family="Inter",
                font_size=20,
                font_weight=700,
                letter_spacing=2.0,
                fill="#94a3b8",
                anchor="baseline",
                position=Position(x=340, y=68),
            ),
            StatusPill(
                label="SAWIT SANS ON",
                bg_color="#e61a1a",
                text_color="#ffffff",
                dot_color="#ffe838",
                border_color="#ffffff40",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ),
            BrowserWindow(
                url="github.com/Ni-zav/sawit-sans-everywhere",
                content=scroll_clip,
                extension_on=True,
                position=Position(x=240, y=68),
                scale=0.85,
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, easing="ease_out"),
            ),
            # Two floating feature cards aligned flush with browser edges (left 348, right 1572).
            InfoCard(
                title="4 Real Font Styles",
                subtitle="Regular · Bold · Italic · Bold Italic (Inter 4.1)",
                accent="#3b82f6",
                width=590,
                height=92,
                position=Position(
                    x=348,
                    y=Tween(from_value=996, to_value=940, duration=0.55, start_at=1.0, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=1.0, easing="ease_out"),
            ),
            InfoCard(
                title="Icons & Code Untouched",
                subtitle="Skips Octicons, Material Icons, KaTeX & code blocks",
                accent="#22c55e",
                width=590,
                height=92,
                position=Position(
                    x=982,
                    y=Tween(from_value=996, to_value=940, duration=0.55, start_at=2.4, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=2.4, easing="ease_out"),
            ),
        ),
    )
