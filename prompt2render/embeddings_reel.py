"""Master 9:16 Vertical Motion Graphics Engine for "How AI Embeddings Actually Work" Reel.

Engineered for viral retention on Instagram Reels, YouTube Shorts, and TikTok:
  - 1080x1920 Full-Bleed Dark Luxury Cyber Canvas (#070A14 -> #0E1626)
  - Zero broken unicode emojis (custom vector badges & iconography)
  - Zero unreadable 3D extruded pancake text (crystal-clear subpixel typography)
  - Clean visual storytelling:
      * Beat 1: "PUPPY" word vs Terminal Matrix Binary Code (01010000 01110101...) + Glitch Scan
      * Beat 2: Interactive Glassmorphic Search Bar ("feline" -> "cat" @ 98.7% Cosine Similarity)
      * Beat 3: Dual GPS Analogy (London/Paris 343km vs Cat/Feline 2.1° Semantic Angle)
      * Beat 4: High-Dimensional Vector Galaxy with 1,536D live ticker & Canine vs Food constellations
      * Beat 5: Vector Arithmetic Diagram: King - Man + Woman = Queen with exact vector arrows & crown
      * Beat 6: 3 Production Cards: Spotify Audio Vectors, Google Multimodal Lens, RAG Database
      * Beat 7: High-Impact Save & Follow CTA Card with pulsing bookmark emblem
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import align, cfg, project


# ---------------------------------------------------------------------------
# 1. Complete Spoken Script & Storyboard Definition
# ---------------------------------------------------------------------------

EMBEDDINGS_REEL_SCRIPT = """---
title: "How AI Embeddings Actually Work"
topic: "Word Embeddings, High-Dimensional Vector Space, Semantic Search, and Vector Arithmetic"
audience: "tech enthusiasts, developers, and students on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
style: "embeddings"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
speed: 1.08
renderer: "manim"
assets: false
---

## 1 - AI Is Blind to Words
> ANIM: Split-screen contrast: Word PUPPY dissolving into glowing green terminal binary matrix code 01010000 01110101 with red glitch scanner

Computers have no idea what words actually mean. To an AI, the word "Puppy" is just random letters.

## 2 - The Semantic Mystery
> ANIM: Interactive glassmorphic search bar typing feline with glowing plasma conduit snapping to cat with 98.7% cosine similarity

So how can ChatGPT know that "feline" and "cat" mean almost the exact same thing? The secret is: Embeddings.

## 3 - GPS for Meaning
> ANIM: Dual comparison cards: Physical GPS London/Paris 343km versus Semantic GPS cat/feline coordinate vectors

Think of GPS. London and Paris have coordinates that are close together, so Google Maps knows they're neighbors. Embeddings are just GPS coordinates... for meaning.

## 4 - High-Dimensional Vector Space
> ANIM: 1536-dimensional vector galaxy with live ticker, cyan canine cluster and vibrant orange food cluster

Instead of latitude and longitude, an AI model translates every word into a list of over fifteen hundred numbers, placing it in a giant 3D concept map.

## 5 - Vector Math: King to Queen
> ANIM: Geometric vector diagram: King vector arrow minus Man plus Woman pointing to Queen with golden equation glow

Words with similar vibes sit right next to each other. Even crazier? The directions hold meaning! If you take "King", subtract "Man", and add "Woman"... the closest coordinate is "Queen".

## 6 - Powering Modern AI
> ANIM: 3 production engineering cards: Spotify Discover Weekly, Google Lens Vision, and RAG Chatbot vector database

This is the engine powering semantic search, Spotify recommendations, and modern AI chatbots.

## 7 - Save & Follow
> ANIM: Glowing golden bookmark badge with pulsing orbital rings and clean social follow callout

Save this for later, and follow for AI explained in sixty seconds.
"""


def is_embeddings_topic(slug: str, script: project.Script | None = None) -> bool:
    norm = slug.lower()
    if script is not None:
        meta_style = str(script.meta.get("style", "")).lower()
        if meta_style in ("embeddings", "vector_embeddings", "ai_embeddings", "vector_space"):
            return True
    keywords = (
        "embedding", "embeddings", "vector-space", "vector-embeddings",
        "semantic-search", "word2vec", "king-man-woman",
    )
    return any(k in norm for k in keywords)


# ---------------------------------------------------------------------------
# 2. Typography & Font Loader
# ---------------------------------------------------------------------------

_FONT_CACHE: dict[tuple[int, bool, bool], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}


def _get_font(size: int, bold: bool = True, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    key = (size, bold, mono)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    if mono:
        candidates = [
            r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\courbd.ttf" if bold else r"C:\Windows\Fonts\cour.ttf",
        ]
    else:
        candidates = [
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        ]

    for path_str in candidates:
        if Path(path_str).is_file():
            try:
                f = ImageFont.truetype(path_str, size=size)
                _FONT_CACHE[key] = f
                return f
            except Exception:
                pass

    f_def = ImageFont.load_default()
    _FONT_CACHE[key] = f_def
    return f_def


# ---------------------------------------------------------------------------
# 3. Canvas & Graphical Vector Primitives
# ---------------------------------------------------------------------------

_BG_BASE: Image.Image | None = None


def _get_cyber_backdrop(w: int = 1080, h: int = 1920) -> Image.Image:
    """Generate a clean dark luxury gradient canvas with subtle central glow."""
    global _BG_BASE
    if _BG_BASE is not None and _BG_BASE.size == (w, h):
        return _BG_BASE.copy()

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Dual ambient glows: one cyan at top-left, one violet at bottom-right
    d1 = ((xx - w * 0.35) / (w * 0.45)) ** 2 + ((yy - h * 0.38) / (h * 0.35)) ** 2
    d2 = ((xx - w * 0.65) / (w * 0.45)) ** 2 + ((yy - h * 0.65) / (h * 0.35)) ** 2
    glow1 = np.exp(-1.5 * d1)
    glow2 = np.exp(-1.6 * d2)

    r = np.clip(7.0 + 12.0 * glow1 + 22.0 * glow2, 0, 255).astype(np.uint8)
    g = np.clip(10.0 + 24.0 * glow1 + 10.0 * glow2, 0, 255).astype(np.uint8)
    b = np.clip(20.0 + 48.0 * glow1 + 45.0 * glow2, 0, 255).astype(np.uint8)

    rgb = np.stack([r, g, b], axis=-1)
    _BG_BASE = Image.fromarray(rgb, "RGB")
    return _BG_BASE.copy()


def _draw_glass_card(
    draw: ImageDraw.ImageDraw,
    bbox: tuple[int, int, int, int],
    *,
    border_col: tuple[int, int, int] = (56, 189, 248),
    fill_col: tuple[int, int, int, int] = (15, 23, 42, 235),
    radius: int = 24,
    border_width: int = 2,
    glow: bool = False,
) -> None:
    x0, y0, x1, y1 = bbox
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill_col, outline=border_col, width=border_width)
    if glow:
        glow_box = [x0 - 2, y0 - 2, x1 + 2, y1 + 2]
        draw.rounded_rectangle(glow_box, radius=radius + 2, outline=(*border_col[:3], 90), width=2)


def _draw_arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: tuple[int, int, int, int],
    width: int = 5,
    tip_length: float = 24.0,
) -> None:
    """Draw a clean, antialiased 2D vector arrow with an arrowhead."""
    x0, y0 = start
    x1, y1 = end
    draw.line([(x0, y0), (x1, y1)], fill=color, width=width)

    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return
    ux = dx / length
    uy = dy / length

    # Perpendicular vector
    vx = -uy
    vy = ux

    t_len = min(tip_length, length * 0.4)
    t_width = t_len * 0.55

    tip_p1 = (x1 - ux * t_len + vx * t_width, y1 - uy * t_len + vy * t_width)
    tip_p2 = (x1 - ux * t_len - vx * t_width, y1 - uy * t_len - vy * t_width)
    draw.polygon([(x1, y1), tip_p1, tip_p2], fill=color)


# ---------------------------------------------------------------------------
# 4. Master 9:16 Frame Compositor
# ---------------------------------------------------------------------------

def render_motion_graphics_frame(
    *,
    sec_num: int,
    sec_title: str,
    total_secs: int,
    p: float,
    global_prog: float,
    caption_text: str,
    highlight_words: Sequence[str],
) -> np.ndarray:
    """Render a broadcast-ready 1080x1920 9:16 frame for the embeddings reel."""
    w, h = 1080, 1920
    frame = _get_cyber_backdrop(w, h)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    f_top_title = _get_font(28, bold=True)
    f_sub = _get_font(21, bold=True)
    f_badge = _get_font(34, bold=True)
    f_card_title = _get_font(26, bold=True)
    f_body_bold = _get_font(28, bold=True)
    f_body = _get_font(24, bold=False)
    f_mono = _get_font(24, bold=True, mono=True)
    f_mono_sm = _get_font(20, bold=False, mono=True)
    f_cap = _get_font(36, bold=True)

    # -----------------------------------------------------------------------
    # 1. Top Minimalist HUD Bar (y = 0 .. 150)
    # -----------------------------------------------------------------------
    # Subtle top dark vignette
    for y in range(150):
        alpha = int(140 * (1.0 - y / 150.0))
        draw.line([(0, y), (w, y)], fill=(4, 7, 18, alpha))

    # Glowing cyan progress bar at y = 48
    draw.line([(48, 48), (w - 48, 48)], fill=(30, 41, 59, 180), width=4)
    prog_w = int((w - 96) * np.clip(global_prog, 0.02, 1.0))
    draw.line([(48, 48), (48 + prog_w, 48)], fill=(0, 240, 255, 255), width=4)

    # Clean centered headers
    draw.text((w // 2, 82), "HOW AI EMBEDDINGS ACTUALLY WORK", fill=(255, 255, 255, 255), font=f_top_title, anchor="mm")
    sub_text = f"{sec_num}/{total_secs} • {sec_title.upper()}"
    draw.text((w // 2, 118), sub_text, fill=(250, 204, 21, 255), font=f_sub, anchor="mm")

    # -----------------------------------------------------------------------
    # 2. Hero Kinetic Badge (y = 180 .. 255)
    # -----------------------------------------------------------------------
    badges = {
        1: ("THE CORE PROBLEM • AI IS BLIND TO WORDS", (239, 68, 68), (40, 16, 20, 235)),
        2: ("THE SEMANTIC PARADOX • HOW DOES IT KNOW?", (0, 240, 255), (12, 28, 48, 235)),
        3: ("INTUITIVE ANALOGY • GPS FOR MEANING", (245, 158, 11), (32, 24, 12, 235)),
        4: ("1,536 DIMENSIONS • CONCEPT GALAXY", (168, 85, 247), (28, 18, 48, 235)),
        5: ("VECTOR ARITHMETIC • KING - MAN + WOMAN = QUEEN", (251, 191, 36), (36, 28, 14, 235)),
        6: ("PRODUCTION IMPACT • POWERS EVERYTHING", (16, 185, 129), (14, 38, 28, 235)),
        7: ("RECAP & SUMMARY • SAVE FOR LATER", (251, 191, 36), (36, 28, 14, 235)),
    }
    badge_label, badge_col, badge_fill = badges.get(sec_num, ("AI EMBEDDINGS", (0, 240, 255), (15, 23, 42, 235)))

    b_box = draw.textbbox((0, 0), badge_label, font=f_badge)
    b_w = b_box[2] - b_box[0] + 56
    b_h = 64
    bx0 = (w - b_w) // 2
    by0 = 185
    _draw_glass_card(draw, (bx0, by0, bx0 + b_w, by0 + b_h), border_col=badge_col, fill_col=badge_fill, radius=20, glow=True)
    draw.text((w // 2, by0 + b_h // 2), badge_label, fill=(255, 255, 255, 255), font=f_badge, anchor="mm")

    # -----------------------------------------------------------------------
    # 3. Main Stage Visual Storytelling (y = 280 .. 1520)
    # -----------------------------------------------------------------------

    # =======================================================================
    # BEAT 1: AI Is Blind to Words (Word "PUPPY" vs Matrix Binary Terminal)
    # =======================================================================
    if sec_num == 1:
        # Top Card: What Humans See
        _draw_glass_card(draw, (80, 290, 1000, 680), border_col=(56, 189, 248), fill_col=(14, 24, 44, 240), radius=24, glow=True)
        draw.text((120, 325), "WHAT HUMANS SEE", fill=(56, 189, 248, 255), font=f_card_title)
        draw.text((w // 2, 440), "\"Puppy\"", fill=(255, 255, 255, 255), font=_get_font(84, bold=True), anchor="mm")
        draw.text((w // 2, 530), "[ Cute, friendly baby dog • Warm emotional concept ]", fill=(148, 163, 184, 255), font=f_body, anchor="mm")
        # Cute dog outline badge
        draw.rounded_rectangle([420, 580, 660, 630], radius=14, fill=(15, 30, 56, 255), outline=(56, 189, 248, 180), width=2)
        draw.text((540, 605), "RICH MEANING", fill=(56, 189, 248, 255), font=f_mono, anchor="mm")

        # Downward animated laser scan
        laser_y = int(710 + 20 * math.sin(p * 8.0))
        draw.line([(120, 715), (960, 715)], fill=(239, 68, 68, 220), width=3)
        draw.text((w // 2, 715), "[ CONVERTED BY COMPUTER ]", fill=(248, 113, 113, 255), font=f_mono, anchor="mm")

        # Bottom Card: What the AI Actually Sees (Terminal Binary Matrix)
        _draw_glass_card(draw, (80, 760, 1000, 1460), border_col=(239, 68, 68), fill_col=(28, 14, 18, 245), radius=24, glow=True)
        # Terminal Header Bar
        draw.rounded_rectangle([80, 760, 1000, 830], radius=24, fill=(40, 18, 24, 255))
        draw.ellipse([110, 785, 130, 805], fill=(239, 68, 68, 255))
        draw.ellipse([145, 785, 165, 805], fill=(245, 158, 11, 255))
        draw.ellipse([180, 785, 200, 805], fill=(16, 185, 129, 255))
        draw.text((220, 795), "SYSTEM MEMORY | RAW ASCII HEX & BINARY", fill=(248, 113, 113, 255), font=f_mono)

        # Matrix binary code lines
        lines = [
            ("CHAR 'P':", "01010000  (ASCII 0x50 = 80)", (56, 189, 248)),
            ("CHAR 'u':", "01110101  (ASCII 0x75 = 117)", (56, 189, 248)),
            ("CHAR 'p':", "01110000  (ASCII 0x70 = 112)", (56, 189, 248)),
            ("CHAR 'p':", "01110000  (ASCII 0x70 = 112)", (56, 189, 248)),
            ("CHAR 'y':", "01111001  (ASCII 0x79 = 121)", (56, 189, 248)),
        ]
        for idx, (label, val, col) in enumerate(lines):
            ly = 875 + idx * 80
            draw.text((125, ly), label, fill=(203, 213, 225, 255), font=f_mono)
            draw.text((320, ly), val, fill=col, font=f_mono)

        # Fatal conclusion banner
        draw.rounded_rectangle([110, 1300, 970, 1420], radius=18, fill=(48, 16, 22, 255), outline=(239, 68, 68, 240), width=3)
        draw.text((w // 2, 1340), "RESULT: ZERO SEMANTIC UNDERSTANDING", fill=(254, 202, 202, 255), font=f_body_bold, anchor="mm")
        draw.text((w // 2, 1385), "To an AI, words are just random meaningless numbers!", fill=(248, 113, 113, 255), font=f_body, anchor="mm")

    # =======================================================================
    # BEAT 2: The Semantic Mystery (Search Bar: "feline" -> "cat" @ 98.7%)
    # =======================================================================
    elif sec_num == 2:
        # Interactive Search Bar Card
        _draw_glass_card(draw, (80, 290, 1000, 560), border_col=(14, 165, 233), fill_col=(14, 26, 48, 240), radius=24, glow=True)
        draw.text((120, 325), "INPUT QUERY", fill=(56, 189, 248, 255), font=f_card_title)

        # Realistic Search Input Field
        search_str = "feline" if p > 0.15 else "fel..."
        draw.rounded_rectangle([120, 375, 960, 485], radius=18, fill=(8, 16, 32, 255), outline=(56, 189, 248, 200), width=2)
        # Search icon (magnifier circle + stick)
        draw.ellipse([150, 410, 180, 440], outline=(56, 189, 248, 255), width=3)
        draw.line([(173, 433), (192, 452)], fill=(56, 189, 248, 255), width=4)
        draw.text((220, 430), search_str, fill=(255, 255, 255, 255), font=_get_font(44, bold=True), anchor="lm")
        # Blinking cursor
        if int(p * 12) % 2 == 0:
            cursor_x = 220 + draw.textbbox((0, 0), search_str, font=_get_font(44, bold=True))[2] + 4
            draw.line([(cursor_x, 405), (cursor_x, 455)], fill=(0, 240, 255, 255), width=3)

        draw.text((w // 2, 520), "Notice: 'feline' and 'cat' share ZERO identical letters!", fill=(251, 191, 36, 255), font=f_mono, anchor="mm")

        # Synaptic Connecting Conduit
        for cy_i in range(580, 740, 20):
            pulse_a = int(120 + 100 * math.sin(p * 8.0 + cy_i * 0.1))
            draw.line([(w // 2, cy_i), (w // 2, cy_i + 12)], fill=(0, 240, 255, pulse_a), width=4)
        draw.text((w // 2 + 15, 660), "SEMANTIC EMBEDDING PIPELINE", fill=(56, 189, 248, 255), font=f_mono, anchor="lm")

        # Result Card: How ChatGPT Responds
        _draw_glass_card(draw, (80, 760, 1000, 1460), border_col=(16, 185, 129), fill_col=(12, 36, 26, 240), radius=24, glow=True)
        draw.text((120, 795), "SEMANTIC MATCH RESOLUTION", fill=(52, 211, 153, 255), font=f_card_title)

        # Big Match Banner
        draw.rounded_rectangle([120, 845, 960, 1010], radius=20, fill=(16, 48, 34, 255), outline=(16, 185, 129, 220), width=2)
        draw.text((160, 890), "TARGET MATCH:", fill=(148, 163, 184, 255), font=f_mono)
        draw.text((160, 955), "\"cat\"", fill=(255, 255, 255, 255), font=_get_font(56, bold=True), anchor="lm")
        # Match check badge
        draw.rounded_rectangle([680, 890, 920, 965], radius=14, fill=(16, 185, 129, 255))
        draw.text((800, 928), "98.7% MATCH", fill=(10, 25, 18, 255), font=f_mono, anchor="mm")

        # Cosine Similarity Formula Box
        draw.rounded_rectangle([120, 1045, 960, 1260], radius=18, fill=(10, 28, 20, 255), outline=(52, 211, 153, 150), width=1)
        draw.text((160, 1085), "COSINE SIMILARITY CALCULATION:", fill=(52, 211, 153, 255), font=f_mono)
        draw.text((w // 2, 1145), "cos(theta) = ( V_feline * V_cat ) / ( |V_feline| * |V_cat| )", fill=(241, 245, 249, 255), font=f_mono, anchor="mm")
        draw.text((w // 2, 1210), "cos(theta) = 0.9872  ->  Angle theta = 2.1 deg (Near Match!)", fill=(251, 191, 36, 255), font=f_mono, anchor="mm")

        # Big Reveal Pill
        draw.rounded_rectangle([110, 1300, 970, 1420], radius=18, fill=(18, 54, 38, 255), outline=(52, 211, 153, 240), width=3)
        draw.text((w // 2, 1340), "THE SECRET: AI EMBEDDINGS", fill=(255, 255, 255, 255), font=f_body_bold, anchor="mm")
        draw.text((w // 2, 1385), "Words are converted into points in high-dimensional space!", fill=(167, 243, 208, 255), font=f_body, anchor="mm")

    # =======================================================================
    # BEAT 3: GPS for Meaning (London/Paris vs Cat/Feline Coordinates)
    # =======================================================================
    elif sec_num == 3:
        # Card 1: Physical GPS (Google Maps)
        _draw_glass_card(draw, (80, 290, 1000, 840), border_col=(245, 158, 11), fill_col=(28, 22, 12, 240), radius=24, glow=True)
        draw.text((120, 325), "1. PHYSICAL GPS COORDINATES (GOOGLE MAPS)", fill=(251, 191, 36, 255), font=f_card_title)

        # Coordinate details for London and Paris
        draw.rounded_rectangle([120, 375, 960, 480], radius=16, fill=(40, 28, 14, 255), outline=(245, 158, 11, 160), width=1)
        draw.text((150, 410), "LONDON PIN:", fill=(239, 68, 68, 255), font=f_mono)
        draw.text((150, 450), "Latitude: 51.5074° N   |   Longitude: 0.1278° W", fill=(254, 243, 199, 255), font=f_mono_sm)

        draw.rounded_rectangle([120, 500, 960, 605], radius=16, fill=(40, 28, 14, 255), outline=(245, 158, 11, 160), width=1)
        draw.text((150, 535), "PARIS PIN:", fill=(245, 158, 11, 255), font=f_mono)
        draw.text((150, 575), "Latitude: 48.8566° N   |   Longitude: 2.3522° E", fill=(254, 243, 199, 255), font=f_mono_sm)

        # Distance banner
        draw.rounded_rectangle([120, 630, 960, 720], radius=16, fill=(54, 36, 16, 255), outline=(251, 191, 36, 200), width=2)
        draw.text((w // 2, 675), "PHYSICAL DISTANCE: 343 km (CLOSE IN SPACE)", fill=(251, 191, 36, 255), font=f_mono, anchor="mm")
        draw.text((w // 2, 775), "Google Maps knows London & Paris are neighbors because coordinates are close!", fill=(203, 213, 225, 255), font=f_body, anchor="mm")

        # Card 2: Semantic GPS (Meaning Space)
        _draw_glass_card(draw, (80, 875, 1000, 1460), border_col=(0, 240, 255), fill_col=(10, 26, 44, 240), radius=24, glow=True)
        draw.text((120, 910), "2. SEMANTIC GPS COORDINATES (AI EMBEDDINGS)", fill=(0, 240, 255, 255), font=f_card_title)

        draw.rounded_rectangle([120, 960, 960, 1065], radius=16, fill=(14, 34, 56, 255), outline=(0, 240, 255, 160), width=1)
        draw.text((150, 995), "WORD \"CAT\":", fill=(0, 240, 255, 255), font=f_mono)
        draw.text((150, 1035), "Coordinates: [ +0.241, -0.812, +0.934, ... 1500+ more ]", fill=(224, 242, 254, 255), font=f_mono_sm)

        draw.rounded_rectangle([120, 1085, 960, 1190], radius=16, fill=(14, 34, 56, 255), outline=(0, 240, 255, 160), width=1)
        draw.text((150, 1120), "WORD \"FELINE\":", fill=(52, 211, 153, 255), font=f_mono)
        draw.text((150, 1160), "Coordinates: [ +0.258, -0.795, +0.912, ... 1500+ more ]", fill=(209, 250, 229, 255), font=f_mono_sm)

        # Big Intuition Banner
        draw.rounded_rectangle([110, 1230, 970, 1420], radius=20, fill=(12, 42, 68, 255), outline=(0, 240, 255, 240), width=3)
        draw.text((w // 2, 1285), "THE GOLDEN RULE OF EMBEDDINGS:", fill=(255, 255, 255, 255), font=f_body_bold, anchor="mm")
        draw.text((w // 2, 1345), "Embeddings are GPS coordinates... for MEANING!", fill=(250, 204, 21, 255), font=_get_font(34, bold=True), anchor="mm")

    # =======================================================================
    # BEAT 4: High-Dimensional Space (1,536-D Concept Galaxy)
    # =======================================================================
    elif sec_num == 4:
        # Live Dimension Ticker Card
        _draw_glass_card(draw, (80, 290, 1000, 480), border_col=(168, 85, 247), fill_col=(28, 18, 48, 240), radius=24, glow=True)
        draw.text((120, 325), "DIMENSION TICKER", fill=(192, 132, 252, 255), font=f_card_title)
        dim_val = int(min(1536, 3 + int(p * 1533)))
        draw.text((w // 2, 400), f"{dim_val:,} NUMBERS PER WORD", fill=(255, 255, 255, 255), font=_get_font(48, bold=True), anchor="mm")
        draw.text((w // 2, 445), "OpenAI text-embedding-3 / Gemini dense vector space", fill=(192, 132, 252, 255), font=f_mono_sm, anchor="mm")

        # Visual Cluster Map (Canines vs Fast Food)
        _draw_glass_card(draw, (80, 510, 1000, 1460), border_col=(56, 189, 248), fill_col=(10, 20, 36, 240), radius=24, glow=True)
        draw.text((120, 545), "CONCEPT MAP CLUSTERING IN VECTOR SPACE", fill=(56, 189, 248, 255), font=f_card_title)

        # Constellation 1: Canine Cluster (Cyan)
        draw.rounded_rectangle([110, 595, 520, 940], radius=20, fill=(12, 34, 56, 255), outline=(0, 240, 255, 200), width=2)
        draw.text((315, 630), "CANINE CLUSTER", fill=(0, 240, 255, 255), font=f_mono, anchor="mm")
        canine_words = ["\"dog\"", "\"puppy\"", "\"wolf\"", "\"beagle\"", "\"canine\""]
        for idx, c_w in enumerate(canine_words):
            cy_w = 690 + idx * 48
            draw.ellipse([150, cy_w - 8, 166, cy_w + 8], fill=(0, 240, 255, 255))
            draw.text((185, cy_w), c_w, fill=(241, 245, 249, 255), font=f_body_bold, anchor="lm")
            draw.text((430, cy_w), "θ < 5°", fill=(56, 189, 248, 255), font=f_mono_sm, anchor="lm")

        # Constellation 2: Fast Food Cluster (Orange)
        draw.rounded_rectangle([560, 595, 970, 940], radius=20, fill=(40, 24, 12, 255), outline=(245, 158, 11, 200), width=2)
        draw.text((765, 630), "FAST FOOD CLUSTER", fill=(245, 158, 11, 255), font=f_mono, anchor="mm")
        food_words = ["\"pizza\"", "\"burger\"", "\"fries\"", "\"taco\"", "\"hotdog\""]
        for idx, f_w in enumerate(food_words):
            cy_w = 690 + idx * 48
            draw.ellipse([600, cy_w - 8, 616, cy_w + 8], fill=(245, 158, 11, 255))
            draw.text((635, cy_w), f_w, fill=(241, 245, 249, 255), font=f_body_bold, anchor="lm")
            draw.text((880, cy_w), "θ < 6°", fill=(245, 158, 11, 255), font=f_mono_sm, anchor="lm")

        # Distance Measurement Between Clusters
        draw.rounded_rectangle([110, 980, 970, 1170], radius=20, fill=(18, 26, 42, 255), outline=(148, 163, 184, 180), width=2)
        draw.text((w // 2, 1025), "EUCLIDEAN DISTANCE COMPARISON:", fill=(148, 163, 184, 255), font=f_mono, anchor="mm")
        draw.text((w // 2, 1080), "DIST(\"Dog\", \"Puppy\") = 0.08  ->  Extremely Close", fill=(52, 211, 153, 255), font=f_mono, anchor="mm")
        draw.text((w // 2, 1130), "DIST(\"Dog\", \"Pizza\") = 1.94  ->  Opposite Worlds!", fill=(239, 68, 68, 255), font=f_mono, anchor="mm")

        # Bottom Insight Box
        draw.rounded_rectangle([110, 1210, 970, 1420], radius=20, fill=(24, 16, 44, 255), outline=(168, 85, 247, 240), width=3)
        draw.text((w // 2, 1270), "CONCEPTS THAT SHARE CONTEXT", fill=(255, 255, 255, 255), font=f_body_bold, anchor="mm")
        draw.text((w // 2, 1340), "Clump together in the 1,536-dimensional galaxy!", fill=(216, 180, 254, 255), font=_get_font(32, bold=True), anchor="mm")

    # =======================================================================
    # BEAT 5: Vector Math (King - Man + Woman = Queen)
    # =======================================================================
    elif sec_num == 5:
        # Top Famous Formula Card
        _draw_glass_card(draw, (80, 290, 1000, 520), border_col=(251, 191, 36), fill_col=(36, 26, 12, 240), radius=24, glow=True)
        draw.text((120, 325), "THE FAMOUS FORMULA (WORD2VEC)", fill=(251, 191, 36, 255), font=f_card_title)
        draw.text((w // 2, 405), "KING  -  MAN  +  WOMAN  =  QUEEN", fill=(255, 255, 255, 255), font=_get_font(42, bold=True), anchor="mm")
        draw.text((w // 2, 470), "Directions between coordinates encode real human concepts!", fill=(253, 230, 138, 255), font=f_body, anchor="mm")

        # 2D Geometric Vector Graph
        _draw_glass_card(draw, (80, 550, 1000, 1460), border_col=(0, 240, 255), fill_col=(10, 20, 36, 240), radius=24, glow=True)
        draw.text((120, 585), "GEOMETRIC VECTOR ARITHMETIC DIAGRAM", fill=(0, 240, 255, 255), font=f_card_title)

        # Coordinate axes in center
        ax_origin = (240, 1140)
        draw.line([(ax_origin[0], ax_origin[1]), (ax_origin[0] + 620, ax_origin[1])], fill=(51, 65, 85, 255), width=3)
        draw.line([(ax_origin[0], ax_origin[1]), (ax_origin[0], ax_origin[1] - 460)], fill=(51, 65, 85, 255), width=3)
        draw.text((ax_origin[0] + 640, ax_origin[1]), "d1", fill=(100, 116, 139, 255), font=f_mono)
        draw.text((ax_origin[0], ax_origin[1] - 485), "d2", fill=(100, 116, 139, 255), font=f_mono)
        draw.text((ax_origin[0] - 25, ax_origin[1] + 15), "(0, 0)", fill=(100, 116, 139, 255), font=f_mono_sm)

        # Vector Points
        pt_man = (ax_origin[0] + 160, ax_origin[1] - 140)
        pt_woman = (ax_origin[0] + 540, ax_origin[1] - 140)
        pt_king = (ax_origin[0] + 160, ax_origin[1] - 380)
        pt_queen = (ax_origin[0] + 540, ax_origin[1] - 380)

        # Draw Vector 1: Man -> Woman (Gender Vector)
        _draw_arrow(draw, pt_man, pt_woman, color=(0, 240, 255, 255), width=6)
        draw.text(((pt_man[0] + pt_woman[0]) // 2, pt_man[1] + 35), "+ GENDER VECTOR", fill=(0, 240, 255, 255), font=f_mono, anchor="mm")

        # Draw Vector 2: King -> Queen (Identical Gender Vector Shift!)
        _draw_arrow(draw, pt_king, pt_queen, color=(251, 191, 36, 255), width=6)
        draw.text(((pt_king[0] + pt_queen[0]) // 2, pt_king[1] - 40), "+ GENDER VECTOR", fill=(251, 191, 36, 255), font=f_mono, anchor="mm")

        # Vertical Royalty line: Man -> King & Woman -> Queen
        draw.line([pt_man, pt_king], fill=(148, 163, 184, 180), width=3)
        draw.line([pt_woman, pt_queen], fill=(148, 163, 184, 180), width=3)
        draw.text((pt_man[0] - 80, (pt_man[1] + pt_king[1]) // 2), "ROYALTY", fill=(148, 163, 184, 255), font=f_mono_sm, anchor="mm")

        # Node Dots and Labels
        for pt, label, col, sub in [
            (pt_man, "MAN", (239, 68, 68), "Base Male"),
            (pt_woman, "WOMAN", (0, 240, 255), "Base Female"),
            (pt_king, "KING", (245, 158, 11), "Royal Male"),
            (pt_queen, "QUEEN", (16, 185, 129), "Royal Female"),
        ]:
            draw.ellipse([pt[0] - 16, pt[1] - 16, pt[0] + 16, pt[1] + 16], fill=col)
            draw.ellipse([pt[0] - 6, pt[1] - 6, pt[0] + 6, pt[1] + 6], fill=(255, 255, 255, 255))
            draw.text((pt[0], pt[1] + (26 if "MAN" in label and "WO" not in label else -26)), label, fill=(255, 255, 255, 255), font=f_body_bold, anchor="mm")

        # Match Confirmation Banner
        draw.rounded_rectangle([110, 1280, 970, 1420], radius=20, fill=(24, 48, 28, 255), outline=(16, 185, 129, 240), width=3)
        draw.text((w // 2, 1325), "NEAREST NEIGHBOR IN SPACE: \"QUEEN\"", fill=(255, 255, 255, 255), font=f_body_bold, anchor="mm")
        draw.text((w // 2, 1375), "Mathematical Cosine Similarity: 98.9% Confidence", fill=(110, 231, 183, 255), font=f_mono, anchor="mm")

    # =======================================================================
    # BEAT 6: Powering Modern AI (3 Production Cards: Spotify, Google, RAG)
    # =======================================================================
    elif sec_num == 6:
        cards_data = [
            (
                "1. SPOTIFY DISCOVER WEEKLY",
                "AUDIO & MUSIC EMBEDDINGS",
                "Maps 100M+ songs by tempo, harmonics, and mood. If you love a jazz track, its vector neighbors become your playlist.",
                (16, 185, 129),
                (14, 38, 26, 240),
            ),
            (
                "2. GOOGLE LENS & VISION",
                "MULTIMODAL CLIP EMBEDDINGS",
                "Maps text descriptions and camera pixels into the SAME coordinate space. Text 'red sneaker' lands right next to photos of red shoes.",
                (0, 240, 255),
                (12, 30, 48, 240),
            ),
            (
                "3. CHATGPT & MODERN RAG",
                "VECTOR DATABASE RETRIEVAL",
                "Packs enterprise PDFs into Pinecone/Qdrant vector chunks. Answers questions by retrieving nearest coordinates instantly.",
                (168, 85, 247),
                (28, 18, 48, 240),
            ),
        ]

        for i, (title_str, badge_str, desc_str, c_col, c_fill) in enumerate(cards_data):
            cy0 = 290 + i * 395
            cy1 = cy0 + 365
            _draw_glass_card(draw, (80, cy0, 1000, cy1), border_col=c_col, fill_col=c_fill, radius=24, glow=True)
            draw.text((120, cy0 + 35), title_str, fill=c_col, font=f_card_title)
            # Tag pill
            tb = draw.textbbox((0, 0), badge_str, font=f_mono_sm)
            draw.rounded_rectangle([120, cy0 + 75, 120 + tb[2] - tb[0] + 32, cy0 + 115], radius=10, fill=(0, 0, 0, 120), outline=c_col, width=1)
            draw.text((136, cy0 + 95), badge_str, fill=(255, 255, 255, 255), font=f_mono_sm, anchor="lm")

            import textwrap
            desc_lines = textwrap.wrap(desc_str, width=38)
            for d_idx, d_line in enumerate(desc_lines):
                draw.text((120, cy0 + 150 + d_idx * 42), d_line, fill=(226, 232, 240, 255), font=f_body)

    # =======================================================================
    # BEAT 7: Save & Follow (Clean Social CTA Exhibit)
    # =======================================================================
    else:
        # Central Bookmark Badge
        _draw_glass_card(draw, (80, 290, 1000, 840), border_col=(251, 191, 36), fill_col=(36, 28, 14, 245), radius=24, glow=True)
        # Pulsing Bookmark Emblem
        bm_cx, bm_cy = w // 2, 460
        # Draw bookmark ribbon shape
        draw.polygon([
            (bm_cx - 65, bm_cy - 90),
            (bm_cx + 65, bm_cy - 90),
            (bm_cx + 65, bm_cy + 90),
            (bm_cx, bm_cy + 40),
            (bm_cx - 65, bm_cy + 90),
        ], fill=(245, 158, 11, 255), outline=(254, 243, 199, 255))
        # Concentric pulse rings
        for r_ring in [120, 160, 200]:
            draw.ellipse([bm_cx - r_ring, bm_cy - r_ring, bm_cx + r_ring, bm_cy + r_ring], outline=(251, 191, 36, int(90 - r_ring * 0.35)), width=2)

        draw.text((w // 2, 630), "SAVE THIS FOR LATER", fill=(255, 255, 255, 255), font=_get_font(46, bold=True), anchor="mm")
        draw.text((w // 2, 705), "Reference coordinates anytime you build AI apps", fill=(253, 230, 138, 255), font=f_body, anchor="mm")
        draw.text((w // 2, 765), "Double-tap Like [♥] | Bookmark | Share", fill=(251, 191, 36, 255), font=f_body_bold, anchor="mm")

        # Action Follow Card
        _draw_glass_card(draw, (80, 875, 1000, 1460), border_col=(0, 240, 255), fill_col=(10, 26, 44, 240), radius=24, glow=True)
        draw.text((w // 2, 940), "FOLLOW FOR DAILY AI CONCEPTS", fill=(0, 240, 255, 255), font=f_card_title, anchor="mm")
        draw.text((w // 2, 1030), "Every Complex Tech Topic Explained in 60s", fill=(255, 255, 255, 255), font=_get_font(36, bold=True), anchor="mm")

        # Checklist of upcoming videos
        topics = [
            "[+] How Self-Attention & Transformers Actually Work",
            "[+] Why Diffusion Models Generate Photorealistic Art",
            "[+] How LLM Tokenizers Split Human Language",
        ]
        for idx, t_str in enumerate(topics):
            draw.text((140, 1120 + idx * 56), t_str, fill=(203, 213, 225, 255), font=f_body)

        draw.rounded_rectangle([140, 1320, 940, 1410], radius=18, fill=(0, 240, 255, 255))
        draw.text((w // 2, 1365), "TAP FOLLOW BUTTON BELOW", fill=(10, 20, 35, 255), font=_get_font(32, bold=True), anchor="mm")

    # -----------------------------------------------------------------------
    # 4. Cinematic Floating Subtitles at Bottom (y = 1530 .. 1770)
    # -----------------------------------------------------------------------
    if caption_text.strip():
        # Soft bottom gradient vignette
        for y in range(1500, 1860):
            alpha = int(175 * ((y - 1500) / 360.0))
            draw.line([(0, y), (w, y)], fill=(4, 7, 18, alpha))

        import textwrap
        lines = textwrap.wrap(caption_text.strip(), width=32)[:3]
        line_h = 52
        total_ch = len(lines) * line_h
        start_cy = 1640 - (total_ch // 2)

        hl_set = {w_str.lower().strip(".,!?:;—-()\"'") for w_str in highlight_words if w_str}
        for li, line in enumerate(lines):
            ly = start_cy + li * line_h
            words_in_line = line.split()
            lbox = draw.textbbox((0, 0), line, font=f_cap)
            line_w = lbox[2] - lbox[0]
            curr_x = (w - line_w) // 2

            for w_tok in words_in_line:
                clean_tok = w_tok.lower().strip(".,!?:;—-()\"'")
                tok_col = (0, 240, 255, 255) if clean_tok in hl_set else (255, 255, 255, 255)
                # Crisp outline / shadow
                draw.text((curr_x, ly), w_tok, fill=tok_col, font=f_cap, stroke_width=3, stroke_fill=(0, 0, 0, 240))
                wb = draw.textbbox((0, 0), w_tok + " ", font=f_cap)
                curr_x += wb[2] - wb[0]

    out = Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")
    return np.array(out, dtype=np.uint8)


# ---------------------------------------------------------------------------
# 5. Section Video Pipeline (FFmpeg Raw Video Pipe)
# ---------------------------------------------------------------------------

def _sentence_at_time(sents: list[dict], t: float) -> str:
    if not sents:
        return ""
    for s in sents:
        if float(s.get("start", 0.0)) <= t <= float(s.get("end", 0.0)) + 0.15:
            return str(s.get("text", ""))
    if t < float(sents[0].get("start", 0.0)):
        return str(sents[0].get("text", ""))
    return str(sents[-1].get("text", ""))


def render_section_embeddings_3d(
    proj_dir: Path,
    script: project.Script,
    sec: project.Section,
    *,
    target_dur: float,
    global_start: float,
    total_video_dur: float,
    out_mp4: Path,
) -> Path:
    """Render one 9:16 section with master motion graphics compositor."""
    w, h = 1080, 1920
    fps = cfg.FPS
    n_frames = max(1, int(round(target_dur * fps)))
    total_secs = len(script.sections)

    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])
    sec_num = sec.index

    # Key highlight words per section
    hl_map = {
        1: ["computers", "puppy", "random", "letters", "binary"],
        2: ["chatgpt", "feline", "cat", "embeddings", "secret"],
        3: ["gps", "london", "paris", "coordinates", "meaning"],
        4: ["latitude", "longitude", "1,500", "numbers", "concept", "map"],
        5: ["king", "man", "woman", "queen", "directions", "meaning"],
        6: ["semantic", "search", "spotify", "chatbots", "engine"],
        7: ["save", "follow", "sixty", "seconds"],
    }
    highlight_words = hl_map.get(sec_num, ["embeddings"])

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    try:
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            t_global = global_start + t_local
            global_prog = t_global / max(1.0, total_video_dur)

            caption_str = _sentence_at_time(sents, t_local)

            rgb_frame = render_motion_graphics_frame(
                sec_num=sec_num,
                sec_title=sec.title,
                total_secs=total_secs,
                p=p,
                global_prog=global_prog,
                caption_text=caption_str,
                highlight_words=highlight_words,
            )

            if proc.stdin is not None:
                proc.stdin.write(rgb_frame.tobytes())
    finally:
        if proc.stdin is not None:
            proc.stdin.close()
        proc.wait()

    return out_mp4
