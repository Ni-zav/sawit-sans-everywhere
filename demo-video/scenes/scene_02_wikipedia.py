"""Adegan 2 (4.5 - 11.0s): Wikipedia Indonesia asli dengan sapuan sebelum/sesudah."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import Composition, Image, Mask, Position, Rectangle, Text, Tween

from components import EditorialBrowser, INK, MUTED, PAPER, RED

DURATION = 6.5


def build(captures_dir: Path) -> Composition:
    wiki_off = captures_dir / "wiki_off.png"
    wiki_on = captures_dir / "wiki_on.png"

    wipe_width = Tween(
        from_value=1,
        to_value=1660,
        duration=1.4,
        start_at=1.1,
        easing="ease_in_out",
    )

    content = Composition(
        size=(1660, 862),
        children=(
            Image(source=wiki_off, size=(1660, 862)),
            Composition(
                size=(1660, 862),
                mask=Mask(size=(wipe_width, 862), radius=0, position=(0, 0)),
                children=(Image(source=wiki_on, size=(1660, 862)),),
            ),
            # Garis tipis merah 3px mengikuti batas sapuan tanpa glow buatan.
            Rectangle(
                size=(3, 862),
                fill=RED,
                position=Position(
                    x=Tween(from_value=0, to_value=1657, duration=1.4, start_at=0.0, easing="ease_in_out"),
                    y=0,
                ),
                opacity=Tween(from_value=1.0, to_value=0.0, duration=0.22, start_at=1.4),
            ).at(1.1, duration=1.65),
        ),
    )

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle(size=(1920, 1080), fill=PAPER),
            Text(
                content="Di Wikipedia.",
                font_family="Inter",
                font_size=34,
                font_weight=700,
                letter_spacing=-0.8,
                fill=INK,
                anchor="baseline",
                position=Position(x=130, y=58),
            ),
            Text(
                content="Ekstensi mati",
                font_family="Inter",
                font_size=24,
                font_weight=400,
                fill=MUTED,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ).at(0.0, duration=2.4),
            Text(
                content="Ekstensi nyala",
                font_family="Inter",
                font_size=24,
                font_weight=700,
                fill=RED,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ).at(2.4, duration=DURATION - 2.4),
            EditorialBrowser(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=content,
                extension_on=True,
                dark_bg=False,
                position=Position(x=130, y=86),
                scale=Tween(
                    from_value=1.0,
                    to_value=1.022,
                    duration=3.2,
                    start_at=2.8,
                    easing="ease_in_out",
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.3, easing="ease_out"),
            ),
            Text(
                content="Teks halaman tidak diubah. Tanpa JavaScript pemindai kalimat.",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill=MUTED,
                anchor="baseline",
                position=Position(x=130, y=1036),
            ),
        ),
    )
