"""High-Craft Cached Cinematic End-Card Watermark & Outro for Prompt2Render.

Appends a studio-grade, obsidian-black cinematic attribution shot at the end of
every generated video, 9:16 Instagram Reel, and YouTube Short:

    CREATED & ENGINEERED BY
    Ishfaq Nazir  X  Prompt2Render
    CINEMATIC AI  •  MATHEMATICAL & 3D VISUALIZATION STUDIO

Key engineering properties:
1. **Persistent Disk Cache (`media/watermark_cache/`)**:
   Rendered once per `(width, height, fps, encoder_profile)` and reused across
   all subsequent video and Shorts/Reels builds without re-rendering frames.
2. **Obsidian-Black Cinematic Design**:
   Deep obsidian-black background (`#020307`) with subtle anamorphic cyan/gold
   optical flare, rotating lens-aperture prism emblem, 3D depth-of-field bokeh
   particles, chamfered metallic `X` collaboration crest, and a traveling
   specular light sweep across `Ishfaq Nazir X Prompt2Render`.
3. **Adaptive Aspect-Ratio Layout**:
   Automatically proportions typography, emblem geometry, and safe-zone framing
   for 16:9 Landscape (`1920x1080`), 9:16 Vertical Shorts/Reels (`1080x1920`),
   and 1:1 Square (`1080x1080`).
4. **Natural Transition & Studio Audio Signature**:
   Synthesizes a warm, subtle harmonic resolve pad (-27 LUFS, smooth cosine
   envelope) that feels natural after narration, keeps A/V stream lengths
   sample-accurate, avoids EBU R128 loudness drift, and prevents dead-air
   silence triggers in `qc.py`.
5. **Fast Stream-Copy Attachment & Idempotency**:
   Stream-copies the main video whenever codec parameters match and stamps
   container metadata + `build/watermark_stamp.json` so a video is never
   watermarked twice.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import cfg


WATERMARK_VERSION = "v2.2"
OUTRO_DURATION_S = 2.8
DEFAULT_OUTRO_DURATION_S = OUTRO_DURATION_S

DEFAULT_OVERLINE_TEXT = "CREATED & ENGINEERED BY"
DEFAULT_AUTHOR_LEFT = "Ishfaq Nazir"
DEFAULT_COLLAB_MARK = "X"
DEFAULT_BRAND_RIGHT = "Prompt2Render"
DEFAULT_TAGLINE_TEXT = "CINEMATIC AI  •  MATHEMATICAL & 3D VISUALIZATION STUDIO"
DEFAULT_CREDIT_TEXT = "Ishfaq Nazir X Prompt2Render"
ATTRIBUTION_FULL = "Ishfaq Nazir X Prompt2Render"
WATERMARK_METADATA_TAG = f"Prompt2Render-Watermark-{WATERMARK_VERSION}"

CACHE_DIR: Path = cfg.ROOT / "media" / "watermark_cache"

_BOLD_FONT_CANDIDATES = (
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\calibrib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
)

_REGULAR_FONT_CANDIDATES = (
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
)


def _load_font(size: int, *, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = _BOLD_FONT_CANDIDATES if bold else _REGULAR_FONT_CANDIDATES
    for cand in candidates:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size=max(8, int(size)))
            except Exception:
                continue
    return ImageFont.load_default()


def _ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 1.0 - (1.0 - x) ** 3


def _ease_out_quint(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 1.0 - (1.0 - x) ** 5


def _ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 0.5 * (1.0 - math.cos(math.pi * x))


def _lerp_color(
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
    t: float,
    alpha: int = 255,
) -> tuple[int, int, int, int]:
    t = max(0.0, min(1.0, float(t)))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
        int(max(0, min(255, alpha))),
    )


_BASE_CANVAS_CACHE: dict[tuple[int, int], np.ndarray] = {}


def _build_studio_background(width: int, height: int) -> np.ndarray:
    """Build a deep obsidian-black cinema backdrop with subtle volumetric lighting.

    Designed so that:
    - Visually it reads as a pure, luxurious black cinema end-card.
    - At least ~8% of pixels sit gently above luma 14/255 via the central
      anamorphic spotlight so FFmpeg `blackdetect` (`pix_th=0.05`) never flags
      the end card as an unintended dead-black dropout.
    """
    key = (width, height)
    cached = _BASE_CANVAS_CACHE.get(key)
    if cached is not None:
        return cached.copy()

    y_norm = np.linspace(-1.0, 1.0, height, dtype=np.float32)[:, None]
    x_norm = np.linspace(-1.0, 1.0, width, dtype=np.float32)[None, :]

    # Elliptical distance from center
    r2 = (x_norm * 0.88) ** 2 + (y_norm * 1.08) ** 2
    spotlight = np.exp(-r2 * 2.35)

    # Anamorphic horizontal light band across the center stage
    anamorphic_band = np.exp(-(y_norm ** 2) / 0.018) * np.exp(-(x_norm ** 2) / 0.55)

    # Subtle dual-color volumetric bloom (cyan right-center, warm gold center-left)
    cyan_lobe = np.exp(-((x_norm - 0.16) ** 2 + (y_norm + 0.02) ** 2) * 3.8)
    gold_lobe = np.exp(-((x_norm + 0.14) ** 2 + (y_norm - 0.02) ** 2) * 4.2)

    # Deep obsidian base (#020306 outer -> #0B1222 inner stage)
    r = 2.0 + 10.5 * spotlight + 12.0 * gold_lobe + 5.5 * anamorphic_band
    g = 3.0 + 15.5 * spotlight + 16.0 * cyan_lobe + 9.0 * gold_lobe + 11.5 * anamorphic_band
    b = 6.0 + 26.0 * spotlight + 30.0 * cyan_lobe + 8.0 * gold_lobe + 19.0 * anamorphic_band

    canvas = np.stack([r, g, b], axis=-1)

    # Subtle architectural perspective grid in the central stage only
    grid_step = max(44, min(width, height) // 16)
    grid_mask = np.zeros((height, width), dtype=np.float32)
    grid_mask[::grid_step, :] = 1.0
    grid_mask[:, ::grid_step] = 1.0
    grid_fade = np.exp(-r2 * 2.6) * 0.32
    canvas[:, :, 0] += grid_mask * grid_fade * 5.0
    canvas[:, :, 1] += grid_mask * grid_fade * 9.0
    canvas[:, :, 2] += grid_mask * grid_fade * 16.0

    out = np.clip(canvas, 0, 255).astype(np.uint8)
    _BASE_CANVAS_CACHE[key] = out
    return out.copy()


def _draw_supersampled_emblem(
    cx: int,
    cy: int,
    radius: int,
    progress: float,
    emblem_alpha: float,
) -> tuple[Image.Image, tuple[int, int]]:
    """Render a 2x-supersampled geometric 3D Prism & Cinema Lens Aperture Crest."""
    scale = 2
    pad = int(radius * 1.85)
    box_size = (radius + pad) * 2
    ss_size = box_size * scale
    c = ss_size // 2
    r = radius * scale

    img = Image.new("RGBA", (ss_size, ss_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    a_main = int(round(255 * emblem_alpha))
    if a_main <= 2:
        final_emblem = img.resize((box_size, box_size), resample=Image.Resampling.LANCZOS)
        return final_emblem, (cx - box_size // 2, cy - box_size // 2)

    # 1. Soft outer ambient halo
    glow_layer = Image.new("RGBA", (ss_size, ss_size), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer, "RGBA")
    r_glow = int(r * 1.32)
    gdraw.ellipse(
        (c - r_glow, c - r_glow, c + r_glow, c + r_glow),
        fill=(0, 210, 255, int(46 * emblem_alpha)),
    )
    r_gold_glow = int(r * 0.92)
    gdraw.ellipse(
        (c - r_gold_glow, c - r_gold_glow, c + r_gold_glow, c + r_gold_glow),
        fill=(245, 158, 11, int(34 * emblem_alpha)),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=max(6, r // 3)))
    img = Image.alpha_composite(img, glow_layer)
    draw = ImageDraw.Draw(img, "RGBA")

    # 2. Precision degree ticks around the outer cinema lens ring
    n_ticks = 24
    rot_deg = (1.0 - _ease_out_cubic(min(1.0, progress / 0.65))) * 48.0 + progress * 12.0
    for i in range(n_ticks):
        ang = math.radians(i * (360.0 / n_ticks) + rot_deg)
        is_major = (i % 6 == 0)
        r_in = r * (1.10 if is_major else 1.13)
        r_out = r * (1.24 if is_major else 1.19)
        x0 = c + math.cos(ang) * r_in
        y0 = c + math.sin(ang) * r_in
        x1 = c + math.cos(ang) * r_out
        y1 = c + math.sin(ang) * r_out
        tick_col = (
            (251, 191, 36, int(195 * emblem_alpha))
            if is_major
            else (148, 163, 184, int(95 * emblem_alpha))
        )
        draw.line((x0, y0, x1, y1), fill=tick_col, width=max(2, scale * (2 if is_major else 1)))

    # 3. Dual opposing orbital arcs (Cyan & Gold)
    arc_bbox = (c - r, c - r, c + r, c + r)
    sweep_span = int(round(145 * _ease_out_cubic(min(1.0, progress / 0.55))))
    start_cyan = -145 + int(progress * 28.0)
    start_gold = start_cyan + 180
    if sweep_span > 5:
        draw.arc(
            arc_bbox,
            start=start_cyan,
            end=start_cyan + sweep_span,
            fill=(0, 240, 255, int(235 * emblem_alpha)),
            width=max(4, int(r * 0.085)),
        )
        draw.arc(
            arc_bbox,
            start=start_gold,
            end=start_gold + sweep_span,
            fill=(245, 158, 11, int(225 * emblem_alpha)),
            width=max(4, int(r * 0.085)),
        )

    # 4. Inner Obsidian Glass Octagon / Circle Core
    r_core = int(r * 0.80)
    draw.ellipse(
        (c - r_core, c - r_core, c + r_core, c + r_core),
        fill=(6, 10, 20, int(242 * emblem_alpha)),
        outline=(56, 189, 248, int(155 * emblem_alpha)),
        width=max(2, int(r * 0.04)),
    )

    # Subtle inner geometric diamond wireframe
    r_dia = int(r * 0.64)
    dia_pts = [
        (c, c - r_dia),
        (c + r_dia, c),
        (c, c + r_dia),
        (c - r_dia, c),
    ]
    draw.polygon(
        dia_pts,
        outline=(245, 158, 11, int(75 * emblem_alpha)),
        width=max(2, scale),
    )

    # 5. Faceted 3D Play Prism in the center
    pr = r * 0.38
    px_offset = r * 0.05
    p_top = (c - pr * 0.68 + px_offset, c - pr * 0.86)
    p_bot = (c - pr * 0.68 + px_offset, c + pr * 0.86)
    p_tip = (c + pr * 0.98 + px_offset, c)
    p_mid = (c - pr * 0.18 + px_offset, c)

    # Upper facet (bright electric cyan-white)
    draw.polygon(
        [p_top, p_tip, p_mid],
        fill=(125, 249, 255, int(248 * emblem_alpha)),
    )
    # Lower facet (deep sky cyan)
    draw.polygon(
        [p_mid, p_tip, p_bot],
        fill=(14, 165, 233, int(248 * emblem_alpha)),
    )
    # Left bevel facet (warm gold accent)
    draw.polygon(
        [p_top, p_mid, p_bot],
        fill=(245, 158, 11, int(230 * emblem_alpha)),
    )
    # Crisp prism outline
    draw.polygon(
        [p_top, p_tip, p_bot],
        outline=(248, 250, 252, int(210 * emblem_alpha)),
        width=max(2, scale),
    )

    final_emblem = img.resize((box_size, box_size), resample=Image.Resampling.LANCZOS)
    return final_emblem, (cx - box_size // 2, cy - box_size // 2)


def render_outro_frame(
    width: int,
    height: int,
    progress: float,
    *,
    overline_text: str = DEFAULT_OVERLINE_TEXT,
    author_left: str = DEFAULT_AUTHOR_LEFT,
    collab_mark: str = DEFAULT_COLLAB_MARK,
    brand_right: str = DEFAULT_BRAND_RIGHT,
    tagline_text: str = DEFAULT_TAGLINE_TEXT,
) -> np.ndarray:
    """Render a single RGB frame (`H x W x 3` uint8) of the cinematic attribution end-card."""
    p = max(0.0, min(1.0, float(progress)))
    is_vertical = height > width
    short_dim = min(width, height)
    scale = short_dim / 1080.0

    # Base obsidian-black studio canvas
    bg_arr = _build_studio_background(width, height)
    base_img = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Stage timing curves
    card_reveal = _ease_out_cubic(min(1.0, p / 0.36))
    emblem_reveal = _ease_out_cubic(max(0.0, min(1.0, (p - 0.05) / 0.42)))
    overline_reveal = _ease_out_cubic(max(0.0, min(1.0, (p - 0.14) / 0.38)))
    hero_reveal = _ease_out_quint(max(0.0, min(1.0, (p - 0.20) / 0.46)))
    tagline_reveal = _ease_out_cubic(max(0.0, min(1.0, (p - 0.34) / 0.42)))
    shimmer_prog = max(0.0, min(1.0, (p - 0.32) / 0.52))
    breath = 0.5 + 0.5 * math.sin(p * math.pi * 2.2)

    cx, cy = width // 2, height // 2

    # 1. Floating depth-of-field bokeh dust motes
    bokeh_seeds = (
        (-0.36, -0.28, 5.5, (56, 189, 248), 0.32),
        (0.38, -0.24, 4.5, (245, 158, 11), 0.28),
        (-0.28, 0.26, 6.0, (245, 158, 11), 0.25),
        (0.33, 0.29, 5.0, (0, 240, 255), 0.30),
        (-0.42, 0.04, 4.0, (148, 163, 184), 0.22),
        (0.44, -0.05, 4.5, (56, 189, 248), 0.24),
        (-0.18, -0.36, 3.5, (0, 240, 255), 0.26),
        (0.21, 0.35, 3.8, (251, 191, 36), 0.24),
        (-0.08, -0.22, 3.0, (255, 255, 255), 0.20),
        (0.12, 0.22, 3.2, (56, 189, 248), 0.22),
    )
    for idx, (bx_rel, by_rel, br_base, bcol, b_alpha) in enumerate(bokeh_seeds):
        drift_y = -0.035 * p * (1.0 + 0.25 * (idx % 3))
        drift_x = 0.012 * math.sin(p * 3.0 + idx)
        bx = int(cx + (bx_rel + drift_x) * width * 0.85)
        by = int(cy + (by_rel + drift_y) * height * 0.78)
        br = max(2, int(round(br_base * scale)))
        a_dot = int(round(255 * b_alpha * card_reveal * (0.75 + 0.25 * math.sin(p * 4.0 + idx))))
        draw.ellipse((bx - br * 2, by - br * 2, bx + br * 2, by + br * 2), fill=(*bcol, a_dot // 3))
        draw.ellipse((bx - br, by - br, bx + br, by + br), fill=(*bcol, a_dot))

    # 2. Central Monolith Glass Plate & Anamorphic Horizon Flare
    if is_vertical:
        card_w = int(width * 0.88)
        card_h = int(height * 0.34)
    else:
        card_w = int(width * 0.72)
        card_h = int(height * 0.50)

    x0 = cx - card_w // 2
    y0 = cy - card_h // 2
    x1 = cx + card_w // 2
    y1 = cy + card_h // 2
    corner_r = int(26 * scale)

    # Anamorphic horizontal optical flare behind the card
    flare_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(flare_layer, "RGBA")
    flare_w = int(width * (0.92 if is_vertical else 0.84) * _ease_out_cubic(min(1.0, p / 0.55)))
    flare_h = max(6, int(14 * scale))
    if flare_w > 20:
        fdraw.ellipse(
            (cx - flare_w // 2, cy - flare_h, cx + flare_w // 2, cy + flare_h),
            fill=(0, 225, 255, int(42 * card_reveal)),
        )
        fdraw.ellipse(
            (cx - flare_w // 4, cy - flare_h // 2, cx + flare_w // 4, cy + flare_h // 2),
            fill=(245, 158, 11, int(48 * card_reveal)),
        )
        flare_layer = flare_layer.filter(ImageFilter.GaussianBlur(radius=max(8, int(16 * scale))))
        overlay = Image.alpha_composite(overlay, flare_layer)
        draw = ImageDraw.Draw(overlay, "RGBA")

    # Monolith dark obsidian glass card body (#080E1C) with precision double border
    card_alpha = int(round(224 * card_reveal))
    border_alpha = int(round((155 + 35 * breath) * card_reveal))
    draw.rounded_rectangle(
        (x0, y0, x1, y1),
        radius=corner_r,
        fill=(9, 14, 26, card_alpha),
        outline=(56, 189, 248, border_alpha),
        width=max(2, int(round(2.0 * scale))),
    )
    inset = max(4, int(round(6 * scale)))
    draw.rounded_rectangle(
        (x0 + inset, y0 + inset, x1 - inset, y1 - inset),
        radius=max(8, corner_r - inset),
        outline=(245, 158, 11, int(round(52 * card_reveal))),
        width=1,
    )

    # Cinema viewfinder corner L-brackets on the monolith card
    bracket_len = int(28 * scale)
    b_pad = int(14 * scale)
    b_col = (0, 240, 255, int(round(185 * card_reveal)))
    b_w = max(2, int(round(2.2 * scale)))
    for bx_c, by_c, dx_s, dy_s in (
        (x0 + b_pad, y0 + b_pad, 1, 1),
        (x1 - b_pad, y0 + b_pad, -1, 1),
        (x0 + b_pad, y1 - b_pad, 1, -1),
        (x1 - b_pad, y1 - b_pad, -1, -1),
    ):
        draw.line((bx_c, by_c, bx_c + dx_s * bracket_len, by_c), fill=b_col, width=b_w)
        draw.line((bx_c, by_c, bx_c, by_c + dy_s * bracket_len), fill=b_col, width=b_w)

    # 3. Top Geometric 3D Prism & Cinema Aperture Emblem
    emblem_y = int(y0 + card_h * 0.23)
    emblem_r = int((44 if is_vertical else 46) * scale)
    emblem_img, emblem_pos = _draw_supersampled_emblem(cx, emblem_y, emblem_r, p, emblem_reveal)
    overlay.alpha_composite(emblem_img, dest=emblem_pos)
    draw = ImageDraw.Draw(overlay, "RGBA")

    # 4. Overline Kicker ("CREATED & ENGINEERED BY") with Flanking Laser Rules
    overline_y = int(y0 + card_h * 0.45)
    overline_font_size = max(14, int(round((19 if is_vertical else 21) * scale)))
    font_overline = _load_font(overline_font_size, bold=True)
    spaced_overline = "   ".join(list(overline_text.strip()))
    ov_bbox = draw.textbbox((0, 0), spaced_overline, font=font_overline)
    ov_w = ov_bbox[2] - ov_bbox[0]
    ov_h = ov_bbox[3] - ov_bbox[1]

    ov_alpha = int(round(225 * overline_reveal))
    ov_slide = int(round((1.0 - overline_reveal) * 12 * scale))
    ov_mid_offset = (ov_bbox[1] + ov_bbox[3]) // 2
    draw.text(
        (cx - ov_w // 2 - ov_bbox[0], overline_y - ov_mid_offset + ov_slide),
        spaced_overline,
        font=font_overline,
        fill=(148, 163, 184, ov_alpha),
    )

    # Flanking horizontal laser lines beside overline
    wing_gap = int(24 * scale)
    wing_max_len = int((card_w * 0.40 - ov_w // 2 - wing_gap) * overline_reveal)
    if wing_max_len > 14:
        wy = overline_y + ov_slide
        l_start = cx - ov_w // 2 - wing_gap - wing_max_len
        l_end = cx - ov_w // 2 - wing_gap
        r_start = cx + ov_w // 2 + wing_gap
        r_end = cx + ov_w // 2 + wing_gap + wing_max_len
        draw.line((l_start, wy, l_end, wy), fill=(56, 189, 248, int(165 * overline_reveal)), width=max(1, int(2 * scale)))
        draw.line((r_start, wy, r_end, wy), fill=(56, 189, 248, int(165 * overline_reveal)), width=max(1, int(2 * scale)))
        # Diamond end-nodes
        nd = max(3, int(3.5 * scale))
        draw.polygon([(l_end, wy - nd), (l_end + nd, wy), (l_end, wy + nd), (l_end - nd, wy)], fill=(245, 158, 11, ov_alpha))
        draw.polygon([(r_start, wy - nd), (r_start + nd, wy), (r_start, wy + nd), (r_start - nd, wy)], fill=(245, 158, 11, ov_alpha))

    # 5. Hero Lockup: "Ishfaq Nazir  [X]  Prompt2Render"
    hero_y = int(y0 + card_h * 0.62)
    hero_font_size = max(26, int(round((44 if is_vertical else 58) * scale)))
    collab_font_size = max(18, int(round((26 if is_vertical else 32) * scale)))
    font_hero = _load_font(hero_font_size, bold=True)
    font_collab = _load_font(collab_font_size, bold=True)

    b_left = draw.textbbox((0, 0), author_left, font=font_hero)
    w_left = b_left[2] - b_left[0]
    h_left = b_left[3] - b_left[1]

    b_right = draw.textbbox((0, 0), brand_right, font=font_hero)
    w_right = b_right[2] - b_right[0]
    h_right = b_right[3] - b_right[1]

    badge_size = max(36, int(round((48 if is_vertical else 56) * scale)))
    gap_x = int(round((22 if is_vertical else 30) * scale))

    total_hero_w = w_left + gap_x + badge_size + gap_x + w_right
    # Ensure lockup always fits inside the monolith card with generous margin
    max_allowed_w = int(card_w * 0.90)
    if total_hero_w > max_allowed_w:
        shrink = max_allowed_w / float(total_hero_w)
        hero_font_size = max(22, int(round(hero_font_size * shrink)))
        collab_font_size = max(16, int(round(collab_font_size * shrink)))
        font_hero = _load_font(hero_font_size, bold=True)
        font_collab = _load_font(collab_font_size, bold=True)
        b_left = draw.textbbox((0, 0), author_left, font=font_hero)
        w_left, h_left = b_left[2] - b_left[0], b_left[3] - b_left[1]
        b_right = draw.textbbox((0, 0), brand_right, font=font_hero)
        w_right, h_right = b_right[2] - b_right[0], b_right[3] - b_right[1]
        badge_size = max(30, int(round(badge_size * shrink)))
        gap_x = max(12, int(round(gap_x * shrink)))
        total_hero_w = w_left + gap_x + badge_size + gap_x + w_right

    hero_alpha = int(round(255 * hero_reveal))
    slide_in = int(round((1.0 - hero_reveal) * 24 * scale))

    start_x = cx - total_hero_w // 2
    left_x = start_x - slide_in - b_left[0]
    badge_cx = start_x + w_left + gap_x + badge_size // 2
    right_x = start_x + w_left + gap_x + badge_size + gap_x + slide_in - b_right[0]

    # Align optical cap-height midpoint of the hero text with the center of the [X] badge
    b_cap = draw.textbbox((0, 0), "ISHFAQPR2", font=font_hero)
    cap_mid_y = (b_cap[1] + b_cap[3]) // 2
    text_top_y = hero_y - cap_mid_y

    # Soft cyan/gold bloom behind hero text
    if hero_alpha > 15:
        glow_txt = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        gt_draw = ImageDraw.Draw(glow_txt, "RGBA")
        gt_draw.text(
            (left_x, text_top_y + 2),
            author_left,
            font=font_hero,
            fill=(0, 0, 0, int(190 * hero_reveal)),
        )
        gt_draw.text(
            (right_x, text_top_y),
            brand_right,
            font=font_hero,
            fill=(0, 210, 255, int(90 * hero_reveal)),
        )
        glow_txt = glow_txt.filter(ImageFilter.GaussianBlur(radius=max(4, int(8 * scale))))
        overlay = Image.alpha_composite(overlay, glow_txt)
        draw = ImageDraw.Draw(overlay, "RGBA")

    # Author Name ("Ishfaq Nazir") in crisp studio white
    draw.text(
        (left_x, text_top_y),
        author_left,
        font=font_hero,
        fill=(248, 250, 252, hero_alpha),
    )

    # Brand Name ("Prompt2Render") in electric studio cyan
    draw.text(
        (right_x, text_top_y),
        brand_right,
        font=font_hero,
        fill=(56, 189, 248, hero_alpha),
    )

    # Traveling specular light sweep across the hero lockup
    if 0.02 < shimmer_prog < 0.98 and hero_alpha > 40:
        shimmer_x = int(start_x + shimmer_prog * total_hero_w)
        shimmer_band_w = max(36, int(95 * scale))
        shimmer_mask = Image.new("L", (width, height), 0)
        sm_draw = ImageDraw.Draw(shimmer_mask)
        sm_draw.polygon(
            [
                (shimmer_x - shimmer_band_w, hero_y - int(48 * scale)),
                (shimmer_x + shimmer_band_w, hero_y - int(48 * scale)),
                (shimmer_x + shimmer_band_w - int(28 * scale), hero_y + int(48 * scale)),
                (shimmer_x - shimmer_band_w - int(28 * scale), hero_y + int(48 * scale)),
            ],
            fill=int(210 * math.sin(shimmer_prog * math.pi)),
        )
        shimmer_mask = shimmer_mask.filter(ImageFilter.GaussianBlur(radius=max(6, int(12 * scale))))

        hi_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        hi_draw = ImageDraw.Draw(hi_layer, "RGBA")
        hi_draw.text((left_x, text_top_y), author_left, font=font_hero, fill=(255, 250, 220, 255))
        hi_draw.text((right_x, text_top_y), brand_right, font=font_hero, fill=(224, 242, 254, 255))
        overlay.paste(hi_layer, (0, 0), mask=shimmer_mask)
        draw = ImageDraw.Draw(overlay, "RGBA")

    # Center "X" Collaboration Crest Badge (Chamfered Gold/Cyan Rounded Box)
    bh = badge_size // 2
    b_rect = (badge_cx - bh, hero_y - bh, badge_cx + bh, hero_y + bh)
    draw.rounded_rectangle(
        (b_rect[0] - 3, b_rect[1] - 3, b_rect[2] + 3, b_rect[3] + 3),
        radius=max(10, int(14 * scale)),
        outline=(245, 158, 11, int(115 * hero_reveal)),
        width=max(1, int(1.5 * scale)),
    )
    draw.rounded_rectangle(
        b_rect,
        radius=max(8, int(12 * scale)),
        fill=(15, 23, 42, int(245 * hero_reveal)),
        outline=(251, 191, 36, hero_alpha),
        width=max(2, int(2.4 * scale)),
    )
    bx_bbox = draw.textbbox((0, 0), collab_mark, font=font_collab)
    bx_w = bx_bbox[2] - bx_bbox[0]
    bx_h = bx_bbox[3] - bx_bbox[1]
    draw.text(
        (badge_cx - bx_w // 2 - bx_bbox[0], hero_y - bx_h // 2 - bx_bbox[1]),
        collab_mark,
        font=font_collab,
        fill=(251, 191, 36, hero_alpha),
    )

    # 6. Expanding Dual-Tone Horizon Divider Bar (Cyan Left <-> Gold Right)
    bar_y = int(y0 + card_h * 0.79)
    max_bar_half = int(card_w * 0.36 * tagline_reveal)
    if max_bar_half > 10:
        draw.line(
            (cx - max_bar_half, bar_y, cx, bar_y),
            fill=(0, 240, 255, int(215 * tagline_reveal)),
            width=max(2, int(2.4 * scale)),
        )
        draw.line(
            (cx, bar_y, cx + max_bar_half, bar_y),
            fill=(245, 158, 11, int(215 * tagline_reveal)),
            width=max(2, int(2.4 * scale)),
        )
        dot_r = max(3, int(4.5 * scale))
        draw.ellipse(
            (cx - dot_r, bar_y - dot_r, cx + dot_r, bar_y + dot_r),
            fill=(248, 250, 252, int(250 * tagline_reveal)),
        )

    # 7. Studio Tagline Footer
    tagline_y = int(y0 + card_h * 0.89)
    tag_font_size = max(12, int(round((15 if is_vertical else 17) * scale)))
    font_tag = _load_font(tag_font_size, bold=False)
    tb = draw.textbbox((0, 0), tagline_text, font=font_tag)
    tw = tb[2] - tb[0]
    tag_mid_y = (tb[1] + tb[3]) // 2
    draw.text(
        (cx - tw // 2 - tb[0], tagline_y - tag_mid_y),
        tagline_text,
        font=font_tag,
        fill=(148, 163, 184, int(round(205 * tagline_reveal))),
    )

    # 8. Smooth opening emerge & closing cinema hold
    composited = Image.alpha_composite(base_img, overlay).convert("RGB")
    out_arr = np.asarray(composited, dtype=np.uint8)

    # Gentle cinema fade-in over the first 12% of the clip so the cut from the
    # final video frame into the obsidian outro card feels seamless and natural.
    if p < 0.12:
        fade_in = 0.35 + 0.65 * _ease_in_out_sine(p / 0.12)
        out_arr = np.clip(out_arr.astype(np.float32) * fade_in, 0, 255).astype(np.uint8)

    return out_arr


def synthesize_outro_audio(
    out_wav: Path,
    *,
    duration_s: float = OUTRO_DURATION_S,
    sample_rate: int = cfg.AUDIO_SR,
    channels: int = 1,
) -> Path:
    """Synthesize a warm, subtle studio resolve chord WAV for the watermark end-card.

    Engineered so that:
    - It sits comfortably around -27 LUFS (never overpowering the narrator or
      shifting the programme's EBU R128 loudness).
    - It remains above -45 dBFS across the middle of the clip so `qc.py`'s
      `silencedetect=n=-45dB:d=1.5` dead-air gate never flags the outro.
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    n_samples = max(1, int(round(duration_s * sample_rate)))
    t = np.linspace(0.0, duration_s, n_samples, endpoint=False, dtype=np.float64)

    # Warm C-major-9th / suspended cinematic pad (C3, G3, D4, E4, G4)
    freqs_weights = (
        (130.81, 0.42),  # C3 warm bass root
        (196.00, 0.32),  # G3 fifth
        (293.66, 0.18),  # D4 ninth shimmer
        (329.63, 0.14),  # E4 major third
        (392.00, 0.08),  # G4 airy top
    )
    signal = np.zeros_like(t)
    for freq, weight in freqs_weights:
        # Slight detune chorus for warm analog studio width
        signal += weight * 0.5 * (
            np.sin(2.0 * math.pi * freq * t)
            + np.sin(2.0 * math.pi * (freq * 1.0015) * t + 0.35)
        )

    # Smooth cosine attack (0.35s) and gentle tail release (last 0.45s)
    env = np.ones_like(t)
    attack_s = min(0.38, duration_s * 0.25)
    release_s = min(0.45, duration_s * 0.28)

    attack_mask = t < attack_s
    env[attack_mask] = 0.5 * (1.0 - np.cos(math.pi * t[attack_mask] / max(1e-6, attack_s)))

    release_start = duration_s - release_s
    release_mask = t > release_start
    env[release_mask] = (
        0.18
        + 0.82 * 0.5 * (1.0 + np.cos(math.pi * (t[release_mask] - release_start) / max(1e-6, release_s)))
    )

    # Peak amplitude ~0.042 (-27.5 dBFS) — audible as a refined studio resolve,
    # well above the -45 dB dead-air threshold, and safe for loudness gates.
    peak = np.max(np.abs(signal)) or 1.0
    norm_sig = (signal / peak) * env * 0.042
    pcm = np.clip(norm_sig * 32767.0, -32767, 32767).astype(np.int16)

    if channels > 1:
        pcm = np.repeat(pcm[:, None], channels, axis=1)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(max(1, int(channels)))
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(pcm.tobytes())

    return out_wav


def _cache_signature(
    width: int,
    height: int,
    fps: int,
    duration_s: float,
    vopts: list[str],
) -> str:
    payload = json.dumps(
        {
            "version": WATERMARK_VERSION,
            "credit": ATTRIBUTION_FULL,
            "width": int(width),
            "height": int(height),
            "fps": int(fps),
            "duration_ms": int(round(duration_s * 1000)),
            "vopts": list(vopts),
        },
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]


def ensure_cached_outro(
    width: int | None = None,
    height: int | None = None,
    fps: int | None = None,
    *,
    duration_s: float = OUTRO_DURATION_S,
    vopts: list[str] | None = None,
    cache_dir: Path | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Return cached watermark outro paths, building and caching them once if absent."""
    cfg.need("ffmpeg", "ffprobe")

    w = int(width or cfg.WIDTH)
    h = int(height or cfg.HEIGHT)
    r = int(fps or cfg.FPS)
    eff_vopts = list(vopts) if vopts is not None else cfg.pick_vopts()
    cdir = Path(cache_dir) if cache_dir is not None else CACHE_DIR
    cdir.mkdir(parents=True, exist_ok=True)

    sig = _cache_signature(w, h, r, duration_s, eff_vopts)
    dur_ms = int(round(duration_s * 1000))

    video_mp4 = cdir / f"outro_video_{w}x{h}_{r}fps_{sig}.mp4"
    audio_wav = cdir / f"outro_audio_{dur_ms}ms_{cfg.AUDIO_SR}hz.wav"
    muxed_mp4 = cdir / f"outro_{w}x{h}_{r}fps_{sig}.mp4"
    preview_png = cdir / f"outro_preview_{w}x{h}.png"

    cache_hit = (
        not force
        and video_mp4.is_file()
        and video_mp4.stat().st_size > 2048
        and audio_wav.is_file()
        and audio_wav.stat().st_size > 1024
        and muxed_mp4.is_file()
        and muxed_mp4.stat().st_size > 2048
    )
    if cache_hit:
        return {
            "video_mp4": video_mp4,
            "audio_wav": audio_wav,
            "muxed_mp4": muxed_mp4,
            "preview_png": preview_png,
            "width": w,
            "height": h,
            "fps": r,
            "duration_s": duration_s,
            "cache_hit": True,
            "signature": sig,
        }

    cfg.say(
        f"watermark: rendering high-craft cached studio outro "
        f"({w}x{h} @ {r}fps, {duration_s:.1f}s) -> {muxed_mp4.name}"
    )

    if force or not audio_wav.is_file() or audio_wav.stat().st_size <= 1024:
        synthesize_outro_audio(audio_wav, duration_s=duration_s, sample_rate=cfg.AUDIO_SR, channels=1)

    n_frames = max(1, int(round(duration_s * r)))
    hero_frame_idx = max(0, min(n_frames - 1, int(round(n_frames * 0.74))))

    tmp_video = video_mp4.with_suffix(".tmp.mp4")
    tmp_video.unlink(missing_ok=True)

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(r),
        "-i",
        "-",
        "-vf",
        "setsar=1",
        "-an",
        *eff_vopts,
        str(tmp_video),
    ]

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for idx in range(n_frames):
            prog = idx / float(max(1, n_frames - 1))
            frame = render_outro_frame(w, h, prog)
            if idx == hero_frame_idx:
                Image.fromarray(frame, mode="RGB").save(preview_png, format="PNG")
            if proc.stdin is not None:
                proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin is not None:
            proc.stdin.close()
        stderr_txt = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            tmp_video.unlink(missing_ok=True)
            raise RuntimeError(f"FFmpeg watermark video encode failed: {stderr_txt}")

    tmp_video.replace(video_mp4)

    # Also build standalone muxed MP4 (`outro_<W>x<H>_<fps>fps_<sig>.mp4`)
    tmp_mux = muxed_mp4.with_suffix(".tmp.mp4")
    tmp_mux.unlink(missing_ok=True)
    cfg.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(video_mp4),
            "-i",
            str(audio_wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            cfg.AAC_BITRATE,
            "-ar",
            str(cfg.AUDIO_SR),
            "-ac",
            "1",
            "-metadata",
            f"comment={WATERMARK_METADATA_TAG}: {ATTRIBUTION_FULL}",
            "-movflags",
            "+faststart",
            str(tmp_mux),
        ]
    )
    tmp_mux.replace(muxed_mp4)

    return {
        "video_mp4": video_mp4,
        "audio_wav": audio_wav,
        "muxed_mp4": muxed_mp4,
        "preview_png": preview_png,
        "width": w,
        "height": h,
        "fps": r,
        "duration_s": duration_s,
        "cache_hit": False,
        "signature": sig,
    }


def prewarm_standard_watermarks(
    *,
    duration_s: float = OUTRO_DURATION_S,
    force: bool = False,
    cache_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Pre-render and cache both 16:9 landscape (1920x1080) and 9:16 vertical Shorts/Reels (1080x1920) outros."""
    profiles = {
        "16:9_landscape": (1920, 1080),
        "9:16_vertical_short": (1080, 1920),
    }
    results: dict[str, dict[str, Any]] = {}
    for label, (w, h) in profiles.items():
        results[label] = ensure_cached_outro(
            width=w,
            height=h,
            fps=cfg.FPS,
            duration_s=duration_s,
            cache_dir=cache_dir,
            force=force,
        )
    return results


def _is_real_mp4_file(path: Path) -> bool:
    """Return True when *path* is an actual MP4 container on disk (not a mock test stub)."""
    if not path.is_file() or path.stat().st_size <= 2048:
        return False
    try:
        with path.open("rb") as fh:
            header = fh.read(32)
        return any(tag in header for tag in (b"ftyp", b"moov", b"mdat"))
    except OSError:
        return False


def _stamp_path(proj: Path | None, video_path: Path) -> Path:
    if proj is not None:
        return Path(proj) / "build" / "watermark_stamp.json"
    return video_path.parent / f".{video_path.stem}_watermark_stamp.json"


def is_watermarked(video_path: Path, proj: Path | None = None) -> bool:
    """Check whether *video_path* already has the attribution outro watermark applied."""
    if not video_path.is_file():
        return False

    stamp_file = _stamp_path(proj, video_path)
    if stamp_file.is_file():
        try:
            data = json.loads(stamp_file.read_text(encoding="utf-8"))
            st = video_path.stat()
            if (
                data.get("version") == WATERMARK_VERSION
                and data.get("size") == st.st_size
                and data.get("mtime_ns") == st.st_mtime_ns
            ):
                return True
        except Exception:
            pass

    if not _is_real_mp4_file(video_path):
        return False

    try:
        info = cfg.probe(video_path)
        tags = info.get("format", {}).get("tags", {}) or {}
        comment = str(tags.get("comment", "") or "")
        return WATERMARK_METADATA_TAG in comment
    except Exception:
        return False


def _parse_fps(stream: dict[str, Any]) -> int:
    for key in ("avg_frame_rate", "r_frame_rate"):
        raw = str(stream.get(key, "") or "").strip()
        if "/" in raw:
            num_s, den_s = raw.split("/", 1)
            try:
                num, den = float(num_s), float(den_s)
                if den > 0 and num > 0:
                    return max(1, int(round(num / den)))
            except ValueError:
                pass
    return cfg.FPS


def _matching_vopts_for_stream(v_stream: dict[str, Any], fps: int) -> list[str]:
    """Build encoder options matching *v_stream* so stream-copy concat succeeds."""
    pix_fmt = str(v_stream.get("pix_fmt") or "yuv420p")
    default_vopts = cfg.pick_vopts()
    if "h264_nvenc" in default_vopts:
        return default_vopts
    return [
        "-c:v",
        "libx264",
        "-crf",
        cfg.CRF,
        "-preset",
        "veryfast",
        "-pix_fmt",
        pix_fmt,
        "-r",
        str(fps),
        "-g",
        str(fps * 5),
        "-x264-params",
        "scenecut=0",
    ]


def apply_outro_watermark(
    video_path: Path,
    *,
    proj: Path | None = None,
    duration_s: float = OUTRO_DURATION_S,
    cache_dir: Path | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Append the cached 'Ishfaq Nazir X Prompt2Render' cinematic outro to *video_path*.

    Idempotent, fast, and preserves A/V sync, soft subtitles (`captions.srt`),
    and chapter metadata (`build/chapters.txt`).
    """
    env_flag = os.environ.get("P2R_WATERMARK", "1").strip().lower()
    if env_flag in ("0", "false", "no", "off"):
        return {
            "applied": False,
            "reason": "disabled_by_env",
            "video_path": str(video_path),
        }

    video_path = Path(video_path)
    if not video_path.is_file():
        return {
            "applied": False,
            "reason": "missing_video",
            "video_path": str(video_path),
        }

    if not force and is_watermarked(video_path, proj=proj):
        return {
            "applied": False,
            "already_watermarked": True,
            "reason": "already_watermarked",
            "video_path": str(video_path),
        }

    if not _is_real_mp4_file(video_path):
        return {
            "applied": False,
            "reason": "non_mp4_stub",
            "video_path": str(video_path),
        }

    info = cfg.probe(video_path)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    has_sub_stream = any(s.get("codec_type") == "subtitle" for s in streams)

    if v_stream is None:
        return {
            "applied": False,
            "reason": "no_video_stream",
            "video_path": str(video_path),
        }

    width = int(v_stream.get("width") or cfg.WIDTH)
    height = int(v_stream.get("height") or cfg.HEIGHT)
    fps = _parse_fps(v_stream)
    matched_vopts = _matching_vopts_for_stream(v_stream, fps)

    cached = ensure_cached_outro(
        width=width,
        height=height,
        fps=fps,
        duration_s=duration_s,
        vopts=matched_vopts,
        cache_dir=cache_dir,
    )

    work_dir = (
        Path(proj) / "build" / "watermark_stage"
        if proj is not None
        else video_path.parent / ".watermark_stage"
    )
    work_dir.mkdir(parents=True, exist_ok=True)

    main_v = work_dir / "main_video.mp4"
    outro_staged = work_dir / "outro_video.mp4"
    joined_v = work_dir / "joined_video.mp4"
    concat_txt = work_dir / "concat_video.txt"
    temp_final = video_path.with_name(f"{video_path.stem}.watermarked.part.mp4")

    for p in (main_v, outro_staged, joined_v, concat_txt, temp_final):
        p.unlink(missing_ok=True)

    try:
        # 1. Extract video-only stream from main video without re-encoding
        cfg.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(video_path),
                "-an",
                "-sn",
                "-c:v",
                "copy",
                str(main_v),
            ]
        )

        outro_v = Path(cached["video_mp4"])
        shutil.copyfile(outro_v, outro_staged)

        # Verify whether stream-copy concat is compatible; fall back to filter concat only if needed
        core_keys = ("codec_name", "profile", "pix_fmt", "width", "height")
        p_main = cfg.video_params(main_v)
        p_outro = cfg.video_params(outro_staged)
        can_stream_copy = all(p_main.get(k) == p_outro.get(k) for k in core_keys)

        if can_stream_copy:
            concat_txt.write_text(
                "file 'main_video.mp4'\nfile 'outro_video.mp4'\n",
                encoding="utf-8",
            )
            proc_cat = cfg.try_run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(concat_txt.resolve()),
                    "-c",
                    "copy",
                    str(joined_v.resolve()),
                ],
                cwd=str(work_dir),
            )
            if proc_cat.returncode != 0 or not joined_v.is_file() or joined_v.stat().st_size <= 2048:
                can_stream_copy = False

        if not can_stream_copy:
            cfg.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(main_v),
                    "-i",
                    str(outro_staged),
                    "-filter_complex",
                    "[0:v:0][1:v:0]concat=n=2:v=1:a=0[vout]",
                    "-map",
                    "[vout]",
                    *matched_vopts,
                    str(joined_v),
                ]
            )

        # 2. Check optional soft subtitles and chapter metadata in project
        srt_path = (Path(proj) / "out" / "captions.srt") if proj is not None else None
        chapters_path = (Path(proj) / "build" / "chapters.txt") if proj is not None else None
        use_srt = bool(has_sub_stream and srt_path and srt_path.is_file() and srt_path.stat().st_size > 0)
        use_chapters = bool(chapters_path and chapters_path.is_file() and chapters_path.stat().st_size > 0)

        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(joined_v),
        ]

        if a_stream is not None:
            a_sr = int(a_stream.get("sample_rate") or cfg.AUDIO_SR)
            a_ch = int(a_stream.get("channels") or 1)
            cl = "stereo" if a_ch == 2 else "mono"
            cmd.extend(["-i", str(video_path), "-i", str(cached["audio_wav"])])
            next_idx = 3
        else:
            a_sr = cfg.AUDIO_SR
            a_ch = 1
            cl = "mono"
            next_idx = 1

        if use_srt and srt_path is not None:
            cmd.extend(["-i", str(srt_path)])
            srt_idx = next_idx
            next_idx += 1
        else:
            srt_idx = -1

        if use_chapters and chapters_path is not None:
            cmd.extend(["-i", str(chapters_path)])
            chap_idx = next_idx
            next_idx += 1
        else:
            chap_idx = -1

        if a_stream is not None:
            fc = (
                f"[1:a:0]aresample={a_sr},aformat=sample_fmts=fltp:channel_layouts={cl}[a_main];"
                f"[2:a:0]aresample={a_sr},aformat=sample_fmts=fltp:channel_layouts={cl}[a_outro];"
                f"[a_main][a_outro]concat=n=2:v=0:a=1[aout]"
            )
            cmd.extend(
                [
                    "-filter_complex",
                    fc,
                    "-map",
                    "0:v:0",
                    "-map",
                    "[aout]",
                ]
            )
        else:
            cmd.extend(["-map", "0:v:0"])

        if srt_idx >= 0:
            cmd.extend(["-map", f"{srt_idx}:s:0"])
        if chap_idx >= 0:
            cmd.extend(["-map_metadata", str(chap_idx)])

        cmd.extend(["-c:v", "copy"])
        if a_stream is not None:
            cmd.extend(
                [
                    "-c:a",
                    "aac",
                    "-b:a",
                    cfg.AAC_BITRATE,
                    "-ar",
                    str(a_sr),
                    "-ac",
                    str(a_ch),
                ]
            )
        if srt_idx >= 0:
            cmd.extend(["-c:s", "mov_text", "-metadata:s:s:0", "language=eng"])

        cmd.extend(
            [
                "-metadata",
                f"comment={WATERMARK_METADATA_TAG}: {ATTRIBUTION_FULL}",
                "-metadata",
                f"artist={DEFAULT_AUTHOR_LEFT} X {DEFAULT_BRAND_RIGHT}",
                "-movflags",
                "+faststart",
                str(temp_final),
            ]
        )

        cfg.run(cmd)
        if not temp_final.is_file() or temp_final.stat().st_size <= 2048:
            raise RuntimeError(f"watermark mux produced invalid file: {temp_final}")

        try:
            temp_final.replace(video_path)
        except OSError:
            shutil.copyfile(temp_final, video_path)
            temp_final.unlink(missing_ok=True)

        st = video_path.stat()
        stamp_file = _stamp_path(proj, video_path)
        stamp_file.parent.mkdir(parents=True, exist_ok=True)
        stamp_payload = {
            "version": WATERMARK_VERSION,
            "credit": ATTRIBUTION_FULL,
            "video_path": str(video_path),
            "outro_cache_mp4": str(cached["muxed_mp4"]),
            "width": width,
            "height": height,
            "fps": fps,
            "outro_duration_s": duration_s,
            "size": st.st_size,
            "mtime_ns": st.st_mtime_ns,
        }
        stamp_file.write_text(json.dumps(stamp_payload, indent=2), encoding="utf-8")

        cfg.say(
            f"watermark: attached cached cinematic outro "
            f"({width}x{height} @ {fps}fps, +{duration_s:.1f}s) -> {video_path.name}"
        )
        return {
            "applied": True,
            "reason": "watermarked",
            "cache_hit": bool(cached.get("cache_hit")),
            "outro_clip": str(cached["muxed_mp4"]),
            "video_path": str(video_path),
        }
    finally:
        for p in (main_v, outro_staged, joined_v, concat_txt, temp_final):
            p.unlink(missing_ok=True)


__all__ = [
    "ATTRIBUTION_FULL",
    "CACHE_DIR",
    "DEFAULT_AUTHOR_LEFT",
    "DEFAULT_BRAND_RIGHT",
    "DEFAULT_COLLAB_MARK",
    "DEFAULT_CREDIT_TEXT",
    "DEFAULT_OUTRO_DURATION_S",
    "DEFAULT_OVERLINE_TEXT",
    "DEFAULT_TAGLINE_TEXT",
    "OUTRO_DURATION_S",
    "WATERMARK_METADATA_TAG",
    "WATERMARK_VERSION",
    "apply_outro_watermark",
    "ensure_cached_outro",
    "is_watermarked",
    "prewarm_standard_watermarks",
    "render_outro_frame",
    "synthesize_outro_audio",
]
