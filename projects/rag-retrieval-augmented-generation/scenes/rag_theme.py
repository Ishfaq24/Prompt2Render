"""Shared visual theme, typography, and safe-zone layout helpers for RAG Manim scenes."""
from __future__ import annotations

import numpy as np
from manim import *

BG_COLOR = "#0A0F1D"
FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

COLOR_CYAN = "#00F0FF"
COLOR_AMBER = "#F59E0B"
COLOR_GREEN = "#10B981"
COLOR_RED = "#EF4444"
COLOR_BLUE = "#38BDF8"
COLOR_PURPLE = "#A855F7"
COLOR_PINK = "#EC4899"
COLOR_DARK = "#0D182E"
COLOR_CARD = "#111C33"
COLOR_BORDER = "#1E2E4A"
COLOR_TEXT_MUTED = "#94A3B8"


def make_label(
    text: str,
    font_size: float = 18,
    color=WHITE,
    weight=BOLD,
    font: str = FONT_MAIN,
    **kwargs,
) -> Text:
    """Create crisp scaled Text mobject without Cairo small-font hinting blur."""
    mob = Text(text, font=font, font_size=40, color=color, weight=weight, **kwargs)
    mob.scale(float(font_size) / 40.0)
    return mob


def make_header(part_text: str, title_text: str, accent_color=COLOR_CYAN) -> VGroup:
    """Universal top-left section badge + title + subtle divider line."""
    badge_txt = make_label(part_text, font_size=13, color=accent_color)
    badge_w = max(3.3, badge_txt.width + 0.5)
    badge_box = RoundedRectangle(
        corner_radius=0.08,
        width=badge_w,
        height=0.46,
        color=accent_color,
        fill_color=accent_color,
        fill_opacity=0.14,
        stroke_width=1.5,
    )
    badge_txt.move_to(badge_box)
    badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.38)

    title = make_label(title_text, font_size=22, color=WHITE)
    title.next_to(badge, RIGHT, buff=0.35)
    if title.get_right()[0] > 6.5:
        title.scale_to_fit_width(6.5 - title.get_left()[0])

    div_line = Line(
        np.array([-6.7, 2.96, 0.0]),
        np.array([6.7, 2.96, 0.0]),
        stroke_color="#1E293B",
        stroke_width=1.5,
    )
    return VGroup(badge, title, div_line)


def make_pill(
    text: str,
    width: float = 11.4,
    height: float = 0.54,
    color=COLOR_CYAN,
    font_size: float = 14,
    pos=None,
) -> VGroup:
    """Create a centered callout pill with auto-fitted text."""
    box = RoundedRectangle(
        corner_radius=0.08,
        width=width,
        height=height,
        color=color,
        fill_color=COLOR_DARK,
        fill_opacity=0.95,
        stroke_width=1.6,
    )
    lbl = make_label(text, font_size=font_size, color=color)
    if lbl.width > width - 0.45:
        lbl.scale_to_fit_width(width - 0.45)
    lbl.move_to(box)
    grp = VGroup(box, lbl)
    if pos is not None:
        grp.move_to(pos)
    return grp


def make_card(
    width: float,
    height: float,
    accent_color=COLOR_BORDER,
    fill_color=COLOR_CARD,
    fill_opacity: float = 0.94,
    stroke_width: float = 1.8,
    corner_radius: float = 0.12,
) -> RoundedRectangle:
    return RoundedRectangle(
        corner_radius=corner_radius,
        width=width,
        height=height,
        color=accent_color,
        fill_color=fill_color,
        fill_opacity=fill_opacity,
        stroke_width=stroke_width,
    )
