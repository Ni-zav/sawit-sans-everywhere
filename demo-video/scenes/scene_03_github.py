"""Adegan 3 (11.0 - 17.0s): Repositori GitHub asli digulir halus dengan ekstensi aktif."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import Composition, Position, Rectangle, Text, Tween, VideoClip

from components import EditorialBrowser, INK, MUTED_DARK, PAPER

DURATION = 6.0


def build(captures_dir: Path) -> Composition:
    scroll_clip = VideoClip(
        source=captures_dir / "github_scroll.mp4",
        size=(1660, 862),
        offset=0.0,
        loop=False,
    )

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle(size=(1920, 1080), fill=INK),
            Text(
                content="Di GitHub.",
                font_family="Inter",
                font_size=34,
                font_weight=700,
                letter_spacing=-0.8,
                fill=PAPER,
                anchor="baseline",
                position=Position(x=130, y=58),
            ),
            Text(
                content="Ikon dan blok kode tetap utuh.",
                font_family="Inter",
                font_size=24,
                font_weight=400,
                fill=MUTED_DARK,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ),
            EditorialBrowser(
                url="github.com/Ni-zav/sawit-sans-everywhere",
                content=scroll_clip,
                extension_on=True,
                dark_bg=True,
                position=Position(x=130, y=86),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.3, easing="ease_out"),
            ),
            Text(
                content="Empat gaya huruf asli (Regular, Bold, Italic, Bold Italic) dari Inter 4.1.",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill=MUTED_DARK,
                anchor="baseline",
                position=Position(x=130, y=1036),
            ),
        ),
    )
