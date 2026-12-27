"""Scene 5 (24.5 - 29.5s): Real extension popup toggling OFF -> ON with zero reload."""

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

from components import BrowserWindow, InfoCard, StatusPill, StudioBackground, drop_shadow

DURATION = 5.0
TOGGLE_OFF_AT = 1.7
TOGGLE_ON_AT = 3.3


def build(captures_dir: Path) -> Composition:
    wiki_on = captures_dir / "wiki_on.png"
    wiki_off = captures_dir / "wiki_off.png"
    popup_on = captures_dir / "popup_on.png"
    popup_site_off = captures_dir / "popup_site_off.png"

    popup_w, popup_h = 372, 226
    popup_x = 1196
    popup_y = 184

    click_ring_off = Circle(
        radius=Tween(from_value=6, to_value=36, duration=0.38, easing="ease_out"),
        fill="#e61a1a22",
        stroke=Stroke(color="#e61a1a", width=3),
        opacity=Tween(from_value=1.0, to_value=0.0, duration=0.38, easing="ease_out"),
        position=Position(
            x=Tween(from_value=popup_x + 332 - 6, to_value=popup_x + 332 - 36, duration=0.38, easing="ease_out"),
            y=Tween(from_value=popup_y + 78 - 6, to_value=popup_y + 78 - 36, duration=0.38, easing="ease_out"),
        ),
    ).at(TOGGLE_OFF_AT, duration=0.4)

    click_ring_on = Circle(
        radius=Tween(from_value=6, to_value=36, duration=0.38, easing="ease_out"),
        fill="#22c55e22",
        stroke=Stroke(color="#22c55e", width=3),
        opacity=Tween(from_value=1.0, to_value=0.0, duration=0.38, easing="ease_out"),
        position=Position(
            x=Tween(from_value=popup_x + 332 - 6, to_value=popup_x + 332 - 36, duration=0.38, easing="ease_out"),
            y=Tween(from_value=popup_y + 78 - 6, to_value=popup_y + 78 - 36, duration=0.38, easing="ease_out"),
        ),
    ).at(TOGGLE_ON_AT, duration=0.4)

    return Composition(
        size=(1920, 1080),
        duration=DURATION,
        children=(
            StudioBackground(),
            Text(
                content="INSTANT TOOLBAR CONTROL",
                font_family="Inter",
                font_size=20,
                font_weight=700,
                letter_spacing=2.0,
                fill="#94a3b8",
                anchor="baseline",
                position=Position(x=340, y=68),
            ),
            # Header status pills synchronized with toggles.
            StatusPill(
                label="SAWIT SANS ON",
                bg_color="#e61a1a",
                text_color="#ffffff",
                dot_color="#ffe838",
                border_color="#ffffff40",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ).at(0.0, duration=TOGGLE_OFF_AT),
            StatusPill(
                label="PAUSED ON SITE",
                bg_color="#334155",
                text_color="#e2e8f0",
                dot_color="#94a3b8",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
            StatusPill(
                label="SAWIT SANS ON",
                bg_color="#e61a1a",
                text_color="#ffffff",
                dot_color="#ffe838",
                border_color="#ffffff40",
                width=238,
                height=44,
                position=Position(x=1342, y=38),
            ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
            # Browser window switching wiki_on -> wiki_off -> wiki_on with zero reload!
            BrowserWindow(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_on, size=(1440, 860)),
                extension_on=True,
                position=Position(x=240, y=68),
                scale=0.86,
            ).at(0.0, duration=TOGGLE_OFF_AT),
            BrowserWindow(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_off, size=(1440, 860)),
                extension_on=False,
                position=Position(x=240, y=68),
                scale=0.86,
            ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
            BrowserWindow(
                url="id.wikipedia.org/wiki/Dirty_Vote",
                content=Image(source=wiki_on, size=(1440, 860)),
                extension_on=True,
                position=Position(x=240, y=68),
                scale=0.86,
            ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
            # Floating real extension popup card.
            Composition(
                size=(popup_w, popup_h),
                position=Position(x=popup_x, y=popup_y),
                filter=drop_shadow(dy=16, sigma=18, color="#00000088"),
                scale=Tween(
                    from_value=0.82,
                    to_value=1.0,
                    duration=0.45,
                    start_at=0.3,
                    easing=Spring(mass=1.0, stiffness=240, damping=19),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.25, start_at=0.3),
                children=(
                    Rectangle(
                        size=(popup_w, popup_h),
                        radius=14,
                        fill="#ffffff",
                        stroke=Stroke(color="#cbd5e1", width=2),
                    ),
                    Image(
                        source=popup_on,
                        size=(popup_w - 8, popup_h - 8),
                        fit="contain",
                        position=Position(x=4, y=4),
                    ).at(0.0, duration=TOGGLE_OFF_AT),
                    Image(
                        source=popup_site_off,
                        size=(popup_w - 8, popup_h - 8),
                        fit="contain",
                        position=Position(x=4, y=4),
                    ).at(TOGGLE_OFF_AT, duration=TOGGLE_ON_AT - TOGGLE_OFF_AT),
                    Image(
                        source=popup_on,
                        size=(popup_w - 8, popup_h - 8),
                        fit="contain",
                        position=Position(x=4, y=4),
                    ).at(TOGGLE_ON_AT, duration=DURATION - TOGGLE_ON_AT),
                ),
            ),
            click_ring_off,
            click_ring_on,
            InfoCard(
                title="100% Local · Instant Toggle",
                subtitle="No reload required. Zero network requests. Saves only your toggles.",
                accent="#22c55e",
                width=650,
                height=90,
                position=Position(
                    x=635,
                    y=Tween(from_value=996, to_value=940, duration=0.5, start_at=0.5, easing="ease_out"),
                ),
                opacity=Tween(from_value=0.0, to_value=1.0, duration=0.35, start_at=0.5, easing="ease_out"),
            ),
        ),
    )
