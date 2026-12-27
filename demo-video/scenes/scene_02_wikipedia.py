"""Scene 2 (4.5 - 11.0s): Real Wikipedia Indonesia before/after wipe reveal."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import (
    Composition,
    Image,
    Mask,
    Position,
    Rectangle,
    Spring,
    Text,
    Tween,
)

from components import BrowserWindow, InfoCard, StatusPill, StudioBackground

DURATION = 6.5


def build(captures_dir: Path) -> Composition:
    wiki_off = captures_dir / "wiki_off.png"
    wiki_on = captures_dir / "wiki_on.png"

    wipe_width = Tween(
        from_value=1,
        to_value=1440,
        duration=1.4,
        start_at=1.2,
        easing="ease_in_out",
    )

    content = Composition(
        size=(1440, 860),
        children=(
            Image(source=wiki_off, size=(1440, 860)),
            Composition(
                size=(1440, 860),
                mask=Mask(size=(wipe_width, 860), radius=0, position=(0, 0)),
                children=(Image(source=wiki_on, size=(1440, 860)),),
            ),
            # Red scanner line tracking the exact wipe edge (starts at 1.2s, fades out 2.6-2.85s).
            Rectangle(
                size=(28, 860),
                fill="#e61a1a40",
                position=Position(
                    x=Tween(from_value=0, to_value=1436, duration=1.4, start_at=0.0, easing="ease_in_out"),
                    y=0,
                ),
                opacity=Tween(from_value=1.0, to_value=0.0, duration=0.25, start_at=1.4),
            ).at(1.2, duration=1.65),
            Rectangle(
                size=(5, 860),
                fill="#e61a1a",
                position=Position(
                    x=Tween(from_value=0, to_value=1436, duration=1.4, start_at=0.0, easing="ease_in_out"),
                    y=0,
                ),
                opacity=Tween(from_value=1.0, to_value=0.0, duration=0.25, start_at=1.4),
            ).at(1.2, duration=1.65),
        ),
    )

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            StudioBackground(),
            # Scene header.
            Text(
                content="REAL WEBSITE  ·  WIKIPEDIA INDONESIA",
                font_family="Inter",
                font_size=20,
                font_weight=700,
                letter_spacing=2.0,
                fill="#94a3b8",
                anchor="baseline",
                position=Position(x=340, y=68),
            ),
            # Status badge flips from OFF -> ON right as the wipe completes.
            StatusPill(
                label="EXTENSION OFF",
                bg_color="#1e293b",
                text_color="#cbd5e1",
                dot_color="#94a3b8",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ).at(0.0, duration=2.45),
            StatusPill(
                label="SAWIT SANS ON",
                bg_color="#e61a1a",
                text_color="#ffffff",
                dot_color="#ffe838",
                border_color="#ffffff40",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ).at(2.45, duration=DURATION - 2.45),
            # Real framed Wikipedia window springs up, then gently zooms in after reveal.
            BrowserWindow(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=content,
                extension_on=True,
                position=Position(
                    x=240,
                    y=Tween(
                        from_value=148,
                        to_value=72,
                        duration=0.75,
                        easing=Spring(mass=1.0, stiffness=180, damping=20),
                    ),
                ),
                scale=Tween(
                    from_value=0.85,
                    to_value=0.875,
                    duration=3.2,
                    start_at=2.9,
                    easing="ease_in_out",
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, easing="ease_out"),
            ),
            # Bottom-right floating explanatory card aligned flush with browser right edge.
            InfoCard(
                title="Pure OpenType calt + COLR",
                subtitle="Page text is untouched — zero JS text scanning.",
                accent="#e61a1a",
                width=490,
                height=92,
                position=Position(
                    x=1090,
                    y=Tween(from_value=996, to_value=944, duration=0.55, start_at=2.85, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=2.85, easing="ease_out"),
            ),
        ),
    )
