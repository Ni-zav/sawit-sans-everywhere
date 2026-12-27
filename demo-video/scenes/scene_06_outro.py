"""Scene 6 (29.5 - 34.0s): Outro card with GitHub repo & install CTA."""

from __future__ import annotations

from fframes.compose import (
    Composition,
    Image,
    Position,
    Rectangle,
    Spring,
    Stroke,
    Text,
    Tween,
)

from components import ICON_128, NotebookBackground, PalmDivider, drop_shadow

DURATION = 4.5


def build() -> Composition:
    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            NotebookBackground(),
            Image(
                source=ICON_128,
                size=(136, 136),
                position=Position(x=892, y=166),
                scale=Tween(
                    from_value=0.7,
                    to_value=1.0,
                    duration=0.65,
                    easing=Spring(mass=1.0, stiffness=210, damping=18),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35),
            ),
            Text(
                content="Sawit Sans Everywhere",
                font_family="Inter",
                font_size=84,
                font_weight=700,
                fill="#1c2f8c",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=424),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.45, start_at=0.1),
            ),
            PalmDivider(
                width=740,
                palm_count=11,
                reveal_duration=0.75,
                start_at=0.25,
                position=Position(x=590, y=450),
            ),
            # Prominent GitHub repo CTA pill.
            Composition(
                size=(780, 92),
                position=Position(
                    x=570,
                    y=Tween(from_value=622, to_value=586, duration=0.55, start_at=0.45, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=0.45),
                filter=drop_shadow(dy=10, sigma=14, color="#1c2f8c33"),
                children=(
                    Rectangle(
                        size=(780, 92),
                        radius=18,
                        fill="#1c2f8c",
                        stroke=Stroke(color="#12206a", width=2),
                    ),
                    Text(
                        content="github.com/Ni-zav/sawit-sans-everywhere",
                        font_family="Inter",
                        font_size=34,
                        font_weight=700,
                        fill="#fafcff",
                        anchor="baseline",
                        baseline="central",
                        text_anchor="middle",
                        position=Position(x=390, y=46),
                    ),
                ),
            ),
            # Compact metadata badge.
            Text(
                content="Chrome 119+  ·  Firefox 140+  ·  143 KB zip  ·  MIT + SIL OFL 1.1",
                font_family="Inter",
                font_size=26,
                font_weight=600,
                fill="#e61a1a",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=752),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.45, start_at=0.75),
            ),
            # Attribution credits.
            Text(
                content="Font: Sawit Sans by Fikri Aulyanor (@nairkivm)  ·  Shapes from Inter 4.1",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill="#4a5aa6",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=892),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.5, start_at=0.95),
            ),
            Text(
                content="Extension derived from NousResearch/slop-sans-extension  ·  Demo rendered with fframes-py",
                font_family="Inter",
                font_size=20,
                font_weight=400,
                fill="#64748b",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=932),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.5, start_at=1.05),
            ),
        ),
    )
