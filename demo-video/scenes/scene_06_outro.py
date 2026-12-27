"""Adegan 6 (28.5 - 32.0s): Kartu penutup gelap khas Sawit Sans dengan kebun merah."""

from __future__ import annotations

from fframes.compose import Composition, Position, Rectangle, Text, Tween

from components import INK, MUTED_DARK, PAPER, PlantationHills, RED

DURATION = 3.5


def build() -> Composition:
    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle(size=(1920, 1080), fill=INK),
            PlantationHills(
                variant="dark",
                width=1920,
                height=360,
                rows=5,
                start_at=0.05,
                position=Position(x=0, y=720),
            ),
            Text(
                content="Sawit Sans Everywhere",
                font_family="Inter",
                font_size=118,
                font_weight=700,
                letter_spacing=-4.2,
                fill=PAPER,
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=354),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, easing="ease_out"),
            ),
            Text(
                content="Kritik dianggap typo — di seluruh web.",
                font_family="Inter",
                font_size=38,
                font_weight=400,
                fill=PAPER,
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=432),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=0.2, easing="ease_out"),
            ),
            Text(
                content="github.com/Ni-zav/sawit-sans-everywhere",
                font_family="Inter",
                font_size=36,
                font_weight=700,
                letter_spacing=-0.6,
                fill=RED,
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=540),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=0.45, easing="ease_out"),
            ),
            Rectangle(
                size=(740, 3),
                fill=RED,
                position=Position(x=590, y=556),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=0.45, easing="ease_out"),
            ),
            Text(
                content="Chrome 119+ & Firefox 140+  ·  Font oleh @nairkivm  ·  Terinspirasi dari Slop Sans Everywhere",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill=MUTED_DARK,
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=632),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=0.65, easing="ease_out"),
            ),
            Text(
                content="Parodi. Tidak berafiliasi dengan pemerintah, lembaga negara, atau perusahaan sawit mana pun.",
                font_family="Inter",
                font_size=20,
                font_weight=400,
                fill="#807d73",
                anchor="baseline",
                text_anchor="middle",
                position=Position(x=960, y=668),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.4, start_at=0.75, easing="ease_out"),
            ),
        ),
    )
