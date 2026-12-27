"""Adegan 1 (0.0 - 4.5s): Pembuka kertas hangat editorial dengan bukit sawit merah."""

from __future__ import annotations

from fframes.compose import Composition, Position, Text, Tween

from components import INK, MUTED, PAPER, PalmUnderline, PlantationHills

DURATION = 4.5


def build() -> Composition:
    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle_bg(),
            PlantationHills(
                variant="light",
                width=1920,
                height=330,
                rows=5,
                start_at=0.25,
                position=Position(x=0, y=750),
            ),
            Text(
                content="Sawit Sans,",
                font_family="Inter",
                font_size=128,
                font_weight=700,
                letter_spacing=-4.2,
                fill=INK,
                anchor="baseline",
                position=Position(
                    x=180,
                    y=Tween(from_value=368, to_value=342, duration=0.55, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, easing="ease_out"),
            ),
            Text(
                content="di seluruh web.",
                font_family="Inter",
                font_size=128,
                font_weight=700,
                letter_spacing=-4.2,
                fill=INK,
                anchor="baseline",
                position=Position(
                    x=180,
                    y=Tween(from_value=512, to_value=486, duration=0.55, start_at=0.45, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=0.45, easing="ease_out"),
            ),
            PalmUnderline(
                width=720,
                palm_count=11,
                reveal_duration=0.78,
                start_at=0.95,
                position=Position(x=322, y=506),
            ),
            Text(
                content="Ekstensi Chrome & Firefox. 413 frasa kritik, murni aturan OpenType.",
                font_family="Inter",
                font_size=34,
                font_weight=400,
                fill=MUTED,
                anchor="baseline",
                position=Position(x=184, y=636),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.45, start_at=1.25, easing="ease_out"),
            ),
        ),
    )


def Rectangle_bg():
    from fframes.compose import Rectangle

    return Rectangle(size=(1920, 1080), fill=PAPER)
