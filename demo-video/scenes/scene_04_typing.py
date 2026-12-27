"""Adegan 4 (17.0 - 24.0s): Mengetik langsung di lembar polos dengan 4 bobot Inter."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import Composition, Position, Rectangle, Text, Tween, VideoClip

from components import EditorialBrowser, INK, MUTED, PAPER

DURATION = 7.0


def build(captures_dir: Path) -> Composition:
    typing_clip = VideoClip(
        source=captures_dir / "live_typing.mp4",
        size=(1660, 862),
        offset=0.0,
        loop=False,
    )

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle(size=(1920, 1080), fill=PAPER),
            Text(
                content="Saat kamu mengetik.",
                font_family="Inter",
                font_size=34,
                font_weight=700,
                letter_spacing=-0.8,
                fill=INK,
                anchor="baseline",
                position=Position(x=130, y=58),
            ),
            Text(
                content="Regular · Bold · Italic · Bold Italic",
                font_family="Inter",
                font_size=24,
                font_weight=400,
                fill=MUTED,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ),
            EditorialBrowser(
                url="localhost/lembar-ketik",
                content=typing_clip,
                extension_on=True,
                dark_bg=False,
                position=Position(x=130, y=86),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.3, easing="ease_out"),
            ),
            Text(
                content="Berjalan di kotak ketik, Shadow DOM, hingga Google Docs dan Sheets.",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill=MUTED,
                anchor="baseline",
                position=Position(x=130, y=1036),
            ),
        ),
    )
