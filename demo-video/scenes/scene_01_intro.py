"""Scene 1 (0.0 - 4.5s): Notebook title card with animated palm-tree divider."""

from __future__ import annotations

from fframes.compose import (
    Composition,
    Image,
    Position,
    Spring,
    Text,
    Tween,
)

from components import ICON_128, NotebookBackground, PalmDivider, StatusPill

DURATION = 4.5


def build() -> Composition:
    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            NotebookBackground(),
            # Extension icon springs in above the title.
            Image(
                source=ICON_128,
                size=(148, 148),
                position=Position(
                    x=886,
                    y=Tween(
                        from_value=145,
                        to_value=182,
                        duration=0.75,
                        easing=Spring(mass=1.0, stiffness=210, damping=18),
                    ),
                ),
                scale=Tween(
                    from_value=0.65,
                    to_value=1.0,
                    duration=0.75,
                    easing=Spring(mass=1.0, stiffness=210, damping=18),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, easing="ease_out"),
            ),
            # Hero headline.
            Text(
                content="Sawit Sans Everywhere",
                font_family="Inter",
                font_size=90,
                font_weight=700,
                fill="#1c2f8c",
                anchor="baseline",
                text_anchor="middle",
                position=Position(
                    x=960,
                    y=Tween(from_value=486, to_value=452, duration=0.6, start_at=0.12, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.45, start_at=0.12, easing="ease_out"),
            ),
            # Signature red palm-tree underline wiping left -> right.
            PalmDivider(
                width=780,
                palm_count=11,
                reveal_duration=0.85,
                start_at=0.42,
                position=Position(x=570, y=476),
            ).at(0.0),
            # Two crisp single-line subtitles.
            Text(
                content="413 Indonesian government-criticism phrases detected inside the font,",
                font_family="Inter",
                font_size=34,
                font_weight=400,
                fill="#293d8a",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=612),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.5, start_at=0.72, easing="ease_out"),
            ),
            Text(
                content="sprouting red palm trees on every website you visit.",
                font_family="Inter",
                font_size=34,
                font_weight=600,
                fill="#1c2f8c",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=662),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.5, start_at=0.92, easing="ease_out"),
            ),
            # Three staggered feature chips.
            StatusPill(
                label="Chrome 119+",
                width=220,
                height=50,
                bg_color="#ffffff",
                text_color="#1c2f8c",
                border_color="#1c2f8c44",
                dot_color="#22c55e",
                font_size=20,
                position=Position(
                    x=532,
                    y=Tween(from_value=790, to_value=752, duration=0.5, start_at=1.25, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=1.25, easing="ease_out"),
            ),
            StatusPill(
                label="Firefox 140+",
                width=220,
                height=50,
                bg_color="#ffffff",
                text_color="#1c2f8c",
                border_color="#1c2f8c44",
                dot_color="#f97316",
                font_size=20,
                position=Position(
                    x=774,
                    y=Tween(from_value=790, to_value=752, duration=0.5, start_at=1.42, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=1.42, easing="ease_out"),
            ),
            StatusPill(
                label="Pure OpenType · Zero JS",
                width=352,
                height=50,
                bg_color="#1c2f8c",
                text_color="#fafcff",
                border_color="#1c2f8c",
                dot_color="#ffe838",
                font_size=20,
                position=Position(
                    x=1016,
                    y=Tween(from_value=790, to_value=752, duration=0.5, start_at=1.59, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=1.59, easing="ease_out"),
            ),
            # Bottom attribution whisper.
            Text(
                content="Font: Sawit Sans by Fikri Aulyanor (@nairkivm)  ·  Inspired by NousResearch/slop-sans-extension",
                font_family="Inter",
                font_size=21,
                font_weight=400,
                fill="#4a5aa6",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=948),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.5, start_at=1.8, easing="ease_out"),
            ),
        ),
    )
