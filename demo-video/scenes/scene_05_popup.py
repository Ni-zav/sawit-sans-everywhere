"""Adegan 5 (24.0 - 28.5s): Popup toolbar asli berbahasa Indonesia mati -> nyala."""

from __future__ import annotations

from pathlib import Path

from fframes.compose import (
    Circle,
    Composition,
    Image,
    Position,
    Rectangle,
    Spring,
    Stroke,
    Text,
    Tween,
)

from components import EditorialBrowser, INK, MUTED_DARK, PAPER, RED, RULE, tight_shadow

DURATION = 4.5
TOGGLE_OFF_AT = 1.5
TOGGLE_ON_AT = 3.0


def build(captures_dir: Path) -> Composition:
    wiki_on = captures_dir / "wiki_on.png"
    wiki_off = captures_dir / "wiki_off.png"
    popup_on = captures_dir / "popup_on.png"
    popup_site_off = captures_dir / "popup_site_off.png"

    # Popup 2x HiDPI (292x187 CSS) ditampilkan selebar 364x233 tepat di bawah ikon toolbar kanan.
    popup_w, popup_h = 364, 233
    popup_x = 1790 - popup_w - 8
    popup_y = 86 + 38 + 6

    cx_box = popup_x + 332
    cy_box = popup_y + 82

    click_off = Circle(
        radius=Tween(from_value=6, to_value=32, duration=0.34, easing="ease_out"),
        fill="#e61a1a20",
        stroke=Stroke(color=RED, width=2.5),
        opacity=Tween(from_value=1.0, to_value=0.0, duration=0.34, easing="ease_out"),
        position=Position(
            x=Tween(from_value=cx_box - 6, to_value=cx_box - 32, duration=0.34, easing="ease_out"),
            y=Tween(from_value=cy_box - 6, to_value=cy_box - 32, duration=0.34, easing="ease_out"),
        ),
    ).at(TOGGLE_OFF_AT, duration=0.36)

    click_on = Circle(
        radius=Tween(from_value=6, to_value=32, duration=0.34, easing="ease_out"),
        fill="#e61a1a20",
        stroke=Stroke(color=RED, width=2.5),
        opacity=Tween(from_value=1.0, to_value=0.0, duration=0.34, easing="ease_out"),
        position=Position(
            x=Tween(from_value=cx_box - 6, to_value=cx_box - 32, duration=0.34, easing="ease_out"),
            y=Tween(from_value=cy_box - 6, to_value=cy_box - 32, duration=0.34, easing="ease_out"),
        ),
    ).at(TOGGLE_ON_AT, duration=0.36)

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            Rectangle(size=(1920, 1080), fill=INK),
            Text(
                content="Matikan kapan saja.",
                font_family="Inter",
                font_size=34,
                font_weight=700,
                letter_spacing=-0.8,
                fill=PAPER,
                anchor="baseline",
                position=Position(x=130, y=58),
            ),
            Text(
                content="Aktif di situs ini",
                font_family="Inter",
                font_size=24,
                font_weight=700,
                fill=RED,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ).at(0.0, duration=TOGGLE_OFF_AT),
            Text(
                content="Dijeda di situs ini",
                font_family="Inter",
                font_size=24,
                font_weight=400,
                fill=MUTED_DARK,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
            Text(
                content="Aktif di situs ini",
                font_family="Inter",
                font_size=24,
                font_weight=700,
                fill=RED,
                anchor="baseline",
                text_anchor="end",
                position=Position(x=1790, y=56),
            ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
            EditorialBrowser(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_on, size=(1660, 862)),
                extension_on=True,
                dark_bg=True,
                position=Position(x=130, y=86),
            ).at(0.0, duration=TOGGLE_OFF_AT),
            EditorialBrowser(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_off, size=(1660, 862)),
                extension_on=False,
                dark_bg=True,
                position=Position(x=130, y=86),
            ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
            EditorialBrowser(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_on, size=(1660, 862)),
                extension_on=True,
                dark_bg=True,
                position=Position(x=130, y=86),
            ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
            Composition(
                size=(popup_w, popup_h),
                position=Position(x=popup_x, y=popup_y),
                filter=tight_shadow(dy=10, sigma=14, color="#00000048"),
                scale=Tween(
                    from_value=0.92,
                    to_value=1.0,
                    duration=0.35,
                    start_at=0.25,
                    easing=Spring(mass=1.0, stiffness=260, damping=22),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.2, start_at=0.25),
                children=(
                    Rectangle(
                        size=(popup_w, popup_h),
                        fill=PAPER,
                        stroke=Stroke(color=RULE, width=1.5),
                    ),
                    Image(
                        source=popup_on,
                        size=(popup_w - 4, popup_h - 4),
                        fit="contain",
                        position=Position(x=2, y=2),
                    ).at(0.0, duration=TOGGLE_OFF_AT),
                    Image(
                        source=popup_site_off,
                        size=(popup_w - 4, popup_h - 4),
                        fit="contain",
                        position=Position(x=2, y=2),
                    ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
                    Image(
                        source=popup_on,
                        size=(popup_w - 4, popup_h - 4),
                        fit="contain",
                        position=Position(x=2, y=2),
                    ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
                ),
            ),
            click_off,
            click_on,
            Text(
                content="100% lokal. Tanpa server, tanpa pelacakan, langsung berubah tanpa muat ulang.",
                font_family="Inter",
                font_size=22,
                font_weight=400,
                fill=MUTED_DARK,
                anchor="baseline",
                position=Position(x=130, y=1036),
            ),
        ),
    )
