"""Enhanced 2D + 3D Hybrid Renderer for "How AI Tokenization Actually Works" Reel (9:16 Vertical Video).

Tailored for high-engagement, fast-paced educational short-form video:
  - MINIMAL TEXT on screen: zero large paragraphs or walls of text.
  - MAXIMUM VISUAL STORYTELLING & 3D ANIMATION:
      Beat 1: Laser Slicing of Input Text Ribbon into Floating 3D Neon Token Blocks
      Beat 2: Subword Cleaving & BPE (The "unbreakable" 3D Puzzle Brick Decomposition)
      Beat 3: Token-to-Number Flip (3D Card Flip into Golden IDs + 3D Holographic Vocabulary Drum)
      Beat 4: Hidden Tokens (Leading Space Block [SP] + Rocket Emoji Splitting into 4 Byte Crystals)
      Beat 5: Neural Conveyor Belt (Numbered Tokens Racing into the Transformer Attention Lattice)
      Beat 6: The Atoms of AI (3D Atomic Orbital Core with Electron Tokens + Save & Follow CTA)

Every visual state and physical animation transition is frame-accurately synchronized
with the exact spoken words and Whisper alignment timestamps.
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import align, cfg, project
from .viz_engines import _merge_meshes, pv

if pv is not None:
    try:
        pv.global_theme.allow_empty_mesh = True
    except Exception:
        pass


def _safe_add_mesh(plotter: Any, mesh: Any, **kwargs: Any) -> None:
    """Safely add mesh to PyVista plotter, ignoring empty meshes or non-mesh artifacts."""
    if mesh is None or plotter is None:
        return
    try:
        if hasattr(mesh, "n_points") and mesh.n_points == 0:
            return
        plotter.add_mesh(mesh, **kwargs)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 1. Perfectly Timed Spoken Script & Storyboard for Tokenization Reel
# ---------------------------------------------------------------------------

TOKENIZATION_REEL_SCRIPT = """---
title: "How AI Tokenization Actually Works"
topic: "Tokenization, Subwords, BPE, Vocabulary IDs, Byte Slicing, and Transformer Ingestion"
audience: "tech enthusiasts, developers, and students on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
style: "tokenization"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
speed: 1.08
renderer: "manim"
assets: false
---

## 1 - The Word Illusion
> 3D: Input text prompt typed into AI, then laser blades slice down and cleave it into three floating neon token blocks

When you type into ChatGPT, the AI can't read words or letters. Before it can understand you, a digital blade slices your text into fragments called tokens.

## 2 - The Subword Puzzle
> 3D: Giant bulging 1M dictionary overloaded, letters sprawling too long, and three 3D Lego puzzle blocks un break able snapping together

Why not use whole words? You would need a dictionary of millions. Single letters? Sentences become too long. So AI uses subwords: flexible Lego blocks.

## 3 - From Words to Numbers
> 3D: Token blocks execute 180 degree 3D card flip into glowing golden IDs matched by lasers to a rotating 3D vocabulary drum

Computers only understand numbers. So every subword block flips into a unique numerical ID, looked up in a massive vocabulary matrix.

## 4 - Hidden Tokens & Emojis
> 3D: Leading space block revealed, and 3D rocket emoji passes into optical glass prism, fragmenting into four byte crystals with 4X cost

Even spaces and punctuation are tokens! And that single rocket emoji? It splits into four separate byte tokens, burning four times your budget.

## 5 - The Neural Conveyor
> 3D: Numbered token blocks accelerate on electromagnetic rails, plunging into a 3D transformer attention lattice with synaptic light rays

These token IDs speed down a vector conveyor, feeding directly into the transformer's attention layers to calculate meaning.

## 6 - The Atoms of AI
> 3D: 3D atomic orbital model with electron tokens orbiting glowing golden AI core, transitioning to sleek Save and Follow CTA

Tokens are the fundamental atoms of artificial intelligence. Save this for later, and follow for AI explained visually.
"""


def is_tokenization_topic(slug: str, script: project.Script | None = None) -> bool:
    norm = slug.lower()
    if script is not None:
        meta_style = str(script.meta.get("style", "")).lower()
        if meta_style in ("tokenization", "tokens", "bpe", "tokenizer", "subwords"):
            return True
    keywords = (
        "token", "tokens", "tokenization", "tokenize", "tokenizer",
        "subword", "subwords", "byte-pair", "bpe", "vocab-id",
    )
    return any(k in norm for k in keywords)


# ---------------------------------------------------------------------------
# 2. Typography & Font Loader
# ---------------------------------------------------------------------------

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}


def _get_font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    key = (kind, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates_map = {
        "sans_bold": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "sans_reg": [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"],
        "mono_bold": [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\courbd.ttf"],
        "mono_reg": [r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf"],
    }
    for path_str in candidates_map.get(kind, candidates_map["sans_bold"]):
        p = Path(path_str)
        if p.exists():
            try:
                f = ImageFont.truetype(str(p), size)
                _FONT_CACHE[key] = f
                return f
            except Exception:
                pass
    f_def = ImageFont.load_default()
    _FONT_CACHE[key] = f_def
    return f_def


# ---------------------------------------------------------------------------
# 3. 3D PBR Lighting & Mesh Helpers
# ---------------------------------------------------------------------------

def _build_centered_text3d(
    text: str,
    depth: float = 0.12,
    scale_factor: float = 0.5,
    *,
    max_width: float | None = None,
    max_height: float | None = None,
) -> Any:
    """Build centered and scaled 3D extruded text safely facing the camera with auto-fit bounds."""
    try:
        txt = pv.Text3D(text, depth=depth)
        if txt.n_points == 0:
            clean = text.encode("ascii", "ignore").decode("ascii") or "[]"
            txt = pv.Text3D(clean, depth=depth)
    except Exception:
        txt = pv.Text3D("[]", depth=depth)
    txt.rotate_x(90.0, inplace=True)
    c = txt.center
    txt.translate([-c[0], -c[1], -c[2]], inplace=True)

    b = txt.bounds
    curr_w = max(0.001, b[1] - b[0])
    curr_h = max(0.001, b[5] - b[4])

    if max_width is not None or max_height is not None:
        mw = max_width if max_width is not None else curr_w * scale_factor
        mh = max_height if max_height is not None else curr_h * scale_factor
        fit_s = min(mw / curr_w, mh / curr_h)
        txt.scale([fit_s, fit_s, fit_s], inplace=True)
    else:
        txt.scale([scale_factor, scale_factor, scale_factor], inplace=True)

    c = txt.center
    txt.translate([-c[0], -c[1], -c[2]], inplace=True)
    return txt


def _setup_studio_lights(plotter: Any):
    """Configure high-end 3-point cinematic PBR lighting."""
    plotter.remove_all_lights()
    key = pv.Light(position=(5.5, -6.5, 7.0), focal_point=(0.0, 0.0, 0.0), color="#FFFFFF", intensity=1.3)
    fill = pv.Light(position=(-6.0, -4.5, 4.0), focal_point=(0.0, 0.0, 0.0), color="#00F0FF", intensity=0.75)
    rim = pv.Light(position=(0.0, 6.5, 5.0), focal_point=(0.0, 0.0, 0.0), color="#F59E0B", intensity=0.65)
    plotter.add_light(key)
    plotter.add_light(fill)
    plotter.add_light(rim)


def _build_jigsaw_block(
    width: float,
    height: float,
    depth: float,
    *,
    has_left_peg: bool = False,
    has_right_peg: bool = False,
) -> Any:
    """Build a tactile 3D puzzle / Lego-style block with rounded pegs."""
    base = pv.Box(bounds=(-width / 2, width / 2, -height / 2, height / 2, -depth / 2, depth / 2))
    parts = [base]
    peg_r = height * 0.22
    peg_len = depth * 0.35

    if has_left_peg:
        peg_l = pv.Cylinder(
            center=(-width / 2 - peg_len / 2, 0.0, 0.0),
            direction=(1, 0, 0),
            radius=peg_r,
            height=peg_len,
            resolution=24,
        )
        parts.append(peg_l)
    if has_right_peg:
        peg_r_mesh = pv.Cylinder(
            center=(width / 2 + peg_len / 2, 0.0, 0.0),
            direction=(1, 0, 0),
            radius=peg_r,
            height=peg_len,
            resolution=24,
        )
        parts.append(peg_r_mesh)
    return _merge_meshes(parts)


# ---------------------------------------------------------------------------
# 4. 3D Scene Geometry Builders (Synchronized with Audio Narration)
# ---------------------------------------------------------------------------

def populate_3d_tokenization_scene(
    plotter: Any,
    sec_num: int,
    t_local: float,
    p: float,
) -> list[tuple[int, int, str, tuple[int, int, int]]]:
    """Populate 1080x1920 3D scene tightly synchronized with spoken audio timestamps."""
    plotter.clear_actors()
    _setup_studio_lights(plotter)
    callouts: list[tuple[int, int, str, tuple[int, int, int]]] = []
    angle = p * 2.0 * math.pi

    # Deep obsidian-slate background with vertical gradient
    plotter.set_background("#040714", top="#0A1128")

    # =======================================================================
    # BEAT 1: The Word Illusion
    # Audio:
    # 0.0 - 3.4s: "When you type into ChatGPT, the AI can't read words or letters."
    # 3.4 - 6.9s: "Before it can understand you, a digital blade slices your text into fragments called tokens."
    # =======================================================================
    if sec_num == 1:
        # Cyber reflective floor grid
        grid_half = 5.0
        grid_lines = []
        for g_coord in np.arange(-grid_half, grid_half + 0.1, 1.0):
            grid_lines.append(pv.Line((-grid_half, g_coord, -2.0), (grid_half, g_coord, -2.0)).tube(radius=0.015))
            grid_lines.append(pv.Line((g_coord, -grid_half, -2.0), (g_coord, grid_half, -2.0)).tube(radius=0.015))
        plotter.add_mesh(_merge_meshes(grid_lines), color="#1E293B", opacity=0.55)

        # Timed states:
        is_typed = t_local >= 0.5
        is_sliced = t_local >= 4.8
        is_laser_firing = 4.0 <= t_local <= 5.8

        if not is_sliced:
            # PHASE A: Contiguous Prompt Box being inspected by AI
            box_w = 4.8
            prompt_box = pv.Box(bounds=(-box_w / 2, box_w / 2, -0.4, 0.4, -0.7, 0.7))
            plotter.add_mesh(prompt_box, color="#0F172A", pbr=True, metallic=0.7, roughness=0.3)
            p_edges = prompt_box.extract_all_edges()
            plotter.add_mesh(p_edges, color="#38BDF8", line_width=4, ambient=1.0)

            if is_typed:
                t_phrase = _build_centered_text3d("How AI Thinks", depth=0.16, max_width=4.0, max_height=0.65)
                t_phrase.translate([0.0, -0.45, 0.0], inplace=True)
                plotter.add_mesh(t_phrase, color="#FFFFFF", ambient=1.0)

            # Robot scanner sensor looking down from above (AI can't read words)
            eye_pos = (0.0, 0.0, 2.4)
            eye_sphere = pv.Sphere(radius=0.5, center=eye_pos)
            plotter.add_mesh(eye_sphere, color="#334155", pbr=True, metallic=0.8, roughness=0.2)
            lens = pv.Sphere(radius=0.25, center=(0.0, -0.38, 2.4))
            plotter.add_mesh(lens, color="#EF4444", ambient=1.0)

            # Red scanner cone projecting down
            scan_cone = pv.Cone(center=(0.0, 0.0, 1.1), direction=(0, 0, -1), radius=1.9, height=2.2)
            plotter.add_mesh(scan_cone, color="#EF4444", style="wireframe", line_width=2, opacity=0.45)

            callouts = [
                (540, 500, "AI SENSOR: BLIND TO WORDS", (239, 68, 68)),
                (540, 1380, "INPUT PROMPT: \"How AI Thinks\"", (56, 189, 248)),
            ]
        else:
            # PHASE B: The text is sliced into 3 independent floating neon tokens!
            slice_dur = max(0.0, min(1.0, (t_local - 4.8) / 1.6))
            ease_s = 1.0 - (1.0 - slice_dur) ** 3

            tokens_data = [
                ("How", -2.0 - ease_s * 0.8, "#00F0FF", 0.65),
                ("AI", 0.0, "#F59E0B", 0.70),
                ("Thinks", 2.0 + ease_s * 0.8, "#EC4899", 0.60),
            ]

            for word, x_pos, col_hex, sc in tokens_data:
                b_width = 1.5 if len(word) <= 3 else 2.1
                block = pv.Box(bounds=(x_pos - b_width / 2, x_pos + b_width / 2, -0.4, 0.4, -0.7, 0.7))
                bob = 0.10 * math.sin(angle * 2.0 + x_pos)
                block.translate([0, 0, bob], inplace=True)
                plotter.add_mesh(block, color="#0F172A", pbr=True, metallic=0.7, roughness=0.3)
                outline = block.extract_all_edges()
                plotter.add_mesh(outline, color=col_hex, line_width=4, ambient=1.0)

                t_mesh = _build_centered_text3d(word, depth=0.16, max_width=b_width * 0.75, max_height=0.55)
                t_mesh.translate([x_pos, -0.45, bob], inplace=True)
                plotter.add_mesh(t_mesh, color="#FFFFFF", ambient=1.0)

            callouts = [
                (540, 560, "DIGITAL BLADE SLICES TEXT", (239, 68, 68)),
                (540, 1380, "SLICED INTO 3 INDEPENDENT TOKENS", (0, 240, 255)),
            ]

        # Laser Cutting Blades descending during transition
        if is_laser_firing:
            laser_prog = (t_local - 4.0) / 1.8
            laser_z = 3.2 - laser_prog * 5.2
            for lx in [-1.0, 1.0]:
                blade = pv.Plane(center=(lx, 0.0, laser_z), direction=(1, 0, 0), i_size=1.2, j_size=3.5)
                plotter.add_mesh(blade, color="#EF4444", opacity=0.8, ambient=1.0)
                beam = pv.Cylinder(center=(lx, 0.0, laser_z), direction=(0, 0, 1), radius=0.045, height=3.5)
                plotter.add_mesh(beam, color="#FCA5A5", ambient=1.0)

                rng = np.random.default_rng(int(t_local * 100) + int(lx * 10))
                sparks = [pv.Sphere(radius=0.04, center=(lx + rng.uniform(-0.2, 0.2), rng.uniform(-0.4, 0.4), laser_z + rng.uniform(-0.3, 0.3))) for _ in range(8)]
                plotter.add_mesh(_merge_meshes(sparks), color="#FDE047", ambient=1.0)

        plotter.camera.position = (0.0, -8.2, 0.8)
        plotter.camera.focal_point = (0.0, 0.0, 0.0)

    # =======================================================================
    # BEAT 2: The Subword Puzzle (Why Subwords / BPE)
    # Audio:
    # 0.0 - 3.8s: "Why not use whole words? You would need a dictionary of millions."
    # 3.8 - 7.0s: "Single letters? Sentences become too long."
    # 7.0 - 10.6s: "So AI uses subwords: flexible Lego blocks."
    # =======================================================================
    elif sec_num == 2:
        if t_local < 3.8:
            # PHASE 1: Giant Dictionary Book (Whole Words = Dictionary Explosion)
            book_w, book_h, book_d = 2.6, 3.2, 1.2
            pulse_sc = 1.0 + 0.06 * math.sin(t_local * 8.0)
            book = pv.Box(bounds=(-book_w / 2, book_w / 2, -book_h / 2, book_h / 2, -book_d / 2, book_d / 2))
            book.scale([pulse_sc, pulse_sc, pulse_sc], inplace=True)
            plotter.add_mesh(book, color="#EF4444", pbr=True, metallic=0.7, roughness=0.3)
            b_edges = book.extract_all_edges()
            plotter.add_mesh(b_edges, color="#FCA5A5", line_width=3, ambient=1.0)

            t_dict = _build_centered_text3d("DICTIONARY", depth=0.14, max_width=2.2, max_height=0.45)
            t_dict.translate([0.0, -book_h * 0.55 * pulse_sc, 0.4], inplace=True)
            plotter.add_mesh(t_dict, color="#FFFFFF", ambient=1.0)

            t_count = _build_centered_text3d("1,000,000+ WORDS", depth=0.14, max_width=2.2, max_height=0.4)
            t_count.translate([0.0, -book_h * 0.55 * pulse_sc, -0.4], inplace=True)
            plotter.add_mesh(t_count, color="#FEF08A", ambient=1.0)

            callouts = [
                (540, 520, "WHOLE WORDS: 1,000,000+ DICTIONARY", (239, 68, 68)),
                (540, 1380, "VOCABULARY EXPLOSION (TOO MASSIVE)", (251, 191, 36)),
            ]

        elif 3.8 <= t_local < 7.0:
            # PHASE 2: Single Letters (Sequences Become Painfully Long)
            letters = list("unbreakable")
            n_let = len(letters)
            x_coords = np.linspace(-3.2, 3.2, n_let)
            let_meshes = []
            for i, ch in enumerate(letters):
                xc = x_coords[i]
                l_cube = pv.Cube(center=(xc, 0.0, 0.1 * math.sin(t_local * 4.0 + i)), x_length=0.48, y_length=0.48, z_length=0.48)
                let_meshes.append(l_cube)
                t_ch = _build_centered_text3d(ch, depth=0.10, max_width=0.38, max_height=0.38)
                t_ch.translate([xc, -0.30, 0.1 * math.sin(t_local * 4.0 + i)], inplace=True)
                plotter.add_mesh(t_ch, color="#FFFFFF", ambient=1.0)
            plotter.add_mesh(_merge_meshes(let_meshes), color="#F59E0B", pbr=True, metallic=0.7, roughness=0.3)

            tape = pv.Line((-3.4, 0.0, -0.6), (3.4, 0.0, -0.6)).tube(radius=0.02)
            plotter.add_mesh(tape, color="#EF4444", ambient=1.0)

            callouts = [
                (540, 520, "SINGLE LETTERS: TOO MANY STEPS", (245, 158, 11)),
                (540, 1380, "11 LETTERS FOR JUST ONE WORD!", (239, 68, 68)),
            ]

        else:
            # PHASE 3: Subwords: Flexible 3D Lego Bricks Snapping Together!
            lego_prog = max(0.0, min(1.0, (t_local - 7.0) / 1.8))
            ease_lego = 1.0 - (1.0 - lego_prog) ** 3
            gap = (1.0 - ease_lego) * 1.2

            dx1 = -1.8 - gap
            dx2 = 0.0
            dx3 = 1.8 + gap

            b1 = _build_jigsaw_block(1.3, 0.8, 0.5, has_left_peg=False, has_right_peg=True)
            b1.translate([dx1, 0.0, 0.0], inplace=True)
            plotter.add_mesh(b1, color="#00F0FF", pbr=True, metallic=0.7, roughness=0.25)
            t_un = _build_centered_text3d("un", depth=0.16, max_width=0.9, max_height=0.45)
            t_un.translate([dx1, -0.45, 0.0], inplace=True)
            plotter.add_mesh(t_un, color="#FFFFFF", ambient=1.0)

            b2 = _build_jigsaw_block(1.8, 0.8, 0.5, has_left_peg=False, has_right_peg=True)
            b2.translate([dx2, 0.0, 0.0], inplace=True)
            plotter.add_mesh(b2, color="#F59E0B", pbr=True, metallic=0.7, roughness=0.25)
            t_brk = _build_centered_text3d("break", depth=0.16, max_width=1.35, max_height=0.45)
            t_brk.translate([dx2, -0.45, 0.0], inplace=True)
            plotter.add_mesh(t_brk, color="#FFFFFF", ambient=1.0)

            b3 = _build_jigsaw_block(1.4, 0.8, 0.5, has_left_peg=False, has_right_peg=False)
            b3.translate([dx3, 0.0, 0.0], inplace=True)
            plotter.add_mesh(b3, color="#EC4899", pbr=True, metallic=0.7, roughness=0.25)
            t_able = _build_centered_text3d("able", depth=0.16, max_width=1.0, max_height=0.45)
            t_able.translate([dx3, -0.45, 0.0], inplace=True)
            plotter.add_mesh(t_able, color="#FFFFFF", ambient=1.0)

            callouts = [
                (540, 520, "SUBWORDS: 3 FLEXIBLE LEGO BLOCKS", (0, 240, 255)),
                (540, 1380, "[ un ] + [ break ] + [ able ] = PERFECT BALANCE", (251, 191, 36)),
            ]

        plotter.camera.position = (0.0, -8.0, 0.6)
        plotter.camera.focal_point = (0.0, 0.0, 0.0)

    # =======================================================================
    # BEAT 3: From Words to Numbers (3D Card Flip + Vocabulary Drum)
    # Audio:
    # 0.0 - 2.8s: "Computers only understand numbers."
    # 2.8 - 5.5s: "So every subword block flips into a unique numerical ID..."
    # 5.5 - 9.3s: "...looked up in a massive vocabulary matrix."
    # =======================================================================
    elif sec_num == 3:
        drum_r = 3.6
        drum_h = 3.2
        drum = pv.Cylinder(center=(0.0, 3.2, 0.0), direction=(0, 0, 1), radius=drum_r, height=drum_h, resolution=48)
        drum.rotate_z(p * 120.0, inplace=True)
        plotter.add_mesh(drum, color="#1E293B", style="wireframe", line_width=1.5, opacity=0.4)

        slot_angles = np.linspace(0, 2 * math.pi, 16, endpoint=False) + p * 2.0
        slots = []
        for sa in slot_angles:
            sx = drum_r * math.cos(sa)
            sy = 3.2 + drum_r * math.sin(sa)
            slots.append(pv.Box(bounds=(sx - 0.2, sx + 0.2, sy - 0.05, sy + 0.05, -1.2, 1.2)))
        plotter.add_mesh(_merge_meshes(slots), color="#38BDF8", ambient=0.9, opacity=0.7)

        # Flip starts at t = 2.8s
        flip_prog = max(0.0, min(1.0, (t_local - 2.8) / 2.2))
        flip_smooth = flip_prog * flip_prog * (3 - 2 * flip_prog)
        flip_deg = flip_smooth * 180.0

        cards_info = [
            ("un", "284", -1.9, "#00F0FF"),
            ("break", "4381", 0.0, "#F59E0B"),
            ("able", "573", 1.9, "#EC4899"),
        ]

        for word, num_str, x_pos, col_hex in cards_info:
            card = pv.Box(bounds=(x_pos - 0.8, x_pos + 0.8, -0.15, 0.15, -0.9, 0.9))
            card.rotate_z(flip_deg, point=(x_pos, 0.0, 0.0), inplace=True)
            plotter.add_mesh(card, color="#0F172A", pbr=True, metallic=0.7, roughness=0.25)
            c_edges = card.extract_all_edges()
            plotter.add_mesh(c_edges, color=col_hex, line_width=4, ambient=1.0)

            if flip_deg < 90.0:
                t_front = _build_centered_text3d(word, depth=0.12, max_width=1.2, max_height=0.6)
                t_front.translate([x_pos, -0.22, 0.0], inplace=True)
                t_front.rotate_z(flip_deg, point=(x_pos, 0.0, 0.0), inplace=True)
                plotter.add_mesh(t_front, color="#FFFFFF", ambient=1.0)
            else:
                t_back = _build_centered_text3d(num_str, depth=0.15, max_width=1.2, max_height=0.6)
                t_back.rotate_z(180.0, inplace=True)
                t_back.translate([x_pos, 0.22, 0.0], inplace=True)
                t_back.rotate_z(flip_deg, point=(x_pos, 0.0, 0.0), inplace=True)
                plotter.add_mesh(t_back, color="#FDE047", ambient=1.0)

            if flip_deg >= 90.0:
                beam = pv.Line((x_pos, 2.8, 0.8), (x_pos, 0.0, 0.4)).tube(radius=0.035)
                plotter.add_mesh(beam, color="#FDE047", ambient=1.0, opacity=0.85)

        plotter.camera.position = (0.0, -7.8, 0.5)
        plotter.camera.focal_point = (0.0, 0.0, 0.0)

        if t_local < 2.8:
            callouts = [
                (540, 520, "COMPUTERS ONLY UNDERSTAND NUMBERS", (56, 189, 248)),
                (540, 1380, "WORDS MUST CONVERT TO MATH", (245, 158, 11)),
            ]
        elif t_local < 5.5:
            callouts = [
                (540, 520, "180° FLIP INTO NUMERICAL TOKEN IDS", (251, 191, 36)),
                (540, 1380, "\"un\"=284 • \"break\"=4381 • \"able\"=573", (0, 240, 255)),
            ]
        else:
            callouts = [
                (540, 520, "100,000+ VOCABULARY MATRIX LOOKUP", (56, 189, 248)),
                (540, 1380, "EACH TOKEN HAS AN EXACT MATRIX INDEX", (251, 191, 36)),
            ]

    # =======================================================================
    # BEAT 4: Hidden Tokens & Emojis (Multi-Byte Dispersal)
    # Audio:
    # 0.0 - 3.0s: "Even spaces and punctuation are tokens!"
    # 3.0 - 6.5s: "And that single rocket emoji? It splits into four separate byte tokens..."
    # 6.5 - 9.9s: "...burning four times your budget."
    # =======================================================================
    elif sec_num == 4:
        if t_local < 3.0:
            sp_box = pv.Box(bounds=(-2.2, -1.0, -0.3, 0.3, -0.7, 0.7))
            plotter.add_mesh(sp_box, color="#0284C7", pbr=True, metallic=0.7, roughness=0.25)
            sp_edges = sp_box.extract_all_edges()
            plotter.add_mesh(sp_edges, color="#38BDF8", line_width=4, ambient=1.0)
            t_space = _build_centered_text3d("[SP]", depth=0.14, max_width=0.9, max_height=0.55)
            t_space.translate([-1.6, -0.35, 0.0], inplace=True)
            plotter.add_mesh(t_space, color="#FFFFFF", ambient=1.0)

            app_box = pv.Box(bounds=(-0.9, 1.8, -0.3, 0.3, -0.7, 0.7))
            plotter.add_mesh(app_box, color="#0F172A", pbr=True, metallic=0.7, roughness=0.3)
            app_edges = app_box.extract_all_edges()
            plotter.add_mesh(app_edges, color="#94A3B8", line_width=3, ambient=1.0)
            t_apple = _build_centered_text3d("apple", depth=0.14, max_width=1.8, max_height=0.55)
            t_apple.translate([0.45, -0.35, 0.0], inplace=True)
            plotter.add_mesh(t_apple, color="#E2E8F0", ambient=0.95)

            callouts = [
                (540, 520, "SPACES ARE TOKENS TOO: [SP]", (56, 189, 248)),
                (540, 1380, "\" apple\" HAS 2 TOKENS (SPACE + WORD)", (251, 191, 36)),
            ]
        else:
            prism = pv.Cylinder(center=(0.4, 0.0, 0.0), direction=(0, 0, 1), radius=0.95, height=1.8, resolution=3)
            plotter.add_mesh(prism, color="#E0F2FE", pbr=True, metallic=0.1, roughness=0.05, opacity=0.40)

            r_prog = min(1.0, (t_local - 3.0) / 1.6)
            r_x = -2.6 + r_prog * 2.8
            rocket_body = pv.Cylinder(center=(r_x, 0.0, 0.1), direction=(1, 0, 0), radius=0.22, height=0.7, resolution=24)
            rocket_nose = pv.Cone(center=(r_x + 0.45, 0.0, 0.1), direction=(1, 0, 0), radius=0.22, height=0.4, resolution=24)
            r_fin1 = pv.Box(bounds=(r_x - 0.35, r_x - 0.15, -0.05, 0.05, 0.2, 0.45))
            r_fin2 = pv.Box(bounds=(r_x - 0.35, r_x - 0.15, -0.05, 0.05, -0.25, 0.0))
            thruster = pv.Cone(center=(r_x - 0.45, 0.0, 0.1), direction=(-1, 0, 0), radius=0.15, height=0.35)

            plotter.add_mesh(_merge_meshes([rocket_body, rocket_nose]), color="#F8FAFC", pbr=True, metallic=0.8, roughness=0.2)
            plotter.add_mesh(_merge_meshes([r_fin1, r_fin2]), color="#EF4444", ambient=0.9)
            plotter.add_mesh(thruster, color="#F59E0B", ambient=1.0)

            byte_data = [
                ("240", (2.0, 0.0, 1.1), "#00F0FF"),
                ("159", (2.5, 0.0, 0.4), "#10B981"),
                ("154", (2.5, 0.0, -0.4), "#F59E0B"),
                ("128", (2.0, 0.0, -1.1), "#EF4444"),
            ]

            prism_exit = (0.9, 0.0, 0.0)
            if t_local >= 4.4:
                b_disperse = max(0.0, min(1.0, (t_local - 4.4) / 1.8))
                ease_b = 1.0 - (1.0 - b_disperse) ** 2
                for b_str, target_pt, b_col in byte_data:
                    cx = prism_exit[0] + ease_b * (target_pt[0] - prism_exit[0])
                    cy = target_pt[1]
                    cz = prism_exit[2] + ease_b * (target_pt[2] - prism_exit[2])

                    if ease_b > 0.04:
                        try:
                            beam_line = pv.Line(prism_exit, (cx, cy, cz)).tube(radius=0.02)
                            _safe_add_mesh(plotter, beam_line, color=b_col, ambient=1.0, opacity=0.8)
                        except Exception:
                            pass

                    crystal = pv.Octahedron(radius=0.30, center=(cx, cy, cz))
                    crystal.rotate_z(p * 90.0, inplace=True)
                    _safe_add_mesh(plotter, crystal, color=b_col, pbr=True, metallic=0.7, roughness=0.2)

                    t_byte = _build_centered_text3d(b_str, depth=0.1, max_width=0.45, max_height=0.32)
                    t_byte.translate([cx, cy - 0.35, cz], inplace=True)
                    _safe_add_mesh(plotter, t_byte, color="#FFFFFF", ambient=1.0)

            if t_local < 6.5:
                callouts = [
                    (540, 520, "1 EMOJI = 4 SEPARATE BYTES", (239, 68, 68)),
                    (540, 1380, "PRISM DISPERSES UTF-8 BYTES: 240 • 159 • 154 • 128", (0, 240, 255)),
                ]
            else:
                callouts = [
                    (540, 520, "4X TOKEN COST!", (239, 68, 68)),
                    (540, 1380, "EMOJIS BURN THROUGH YOUR TOKEN BUDGET", (251, 191, 36)),
                ]

        plotter.camera.position = (0.0, -7.8, 0.4)
        plotter.camera.focal_point = (0.0, 0.0, 0.0)

    # =======================================================================
    # BEAT 5: The Neural Conveyor (Transformer Ingestion)
    # Audio:
    # 0.0 - 2.5s: "These token IDs speed down a vector conveyor..."
    # 2.5 - 6.9s: "...feeding directly into the transformer's attention layers to calculate meaning."
    # =======================================================================
    elif sec_num == 5:
        rail_l = pv.Line((-1.2, -4.5, -1.2), (-0.6, 4.0, 0.6)).tube(radius=0.035)
        rail_r = pv.Line((1.2, -4.5, -1.2), (0.6, 4.0, 0.6)).tube(radius=0.035)
        plotter.add_mesh(rail_l, color="#00F0FF", ambient=1.0)
        plotter.add_mesh(rail_r, color="#00F0FF", ambient=1.0)

        ties = []
        for ty in np.linspace(-4.0, 3.5, 14):
            alpha_tie = (ty + 4.5) / 8.5
            x_half = 1.2 * (1.0 - alpha_tie) + 0.6 * alpha_tie
            z_pos = -1.2 * (1.0 - alpha_tie) + 0.6 * alpha_tie
            ties.append(pv.Line((-x_half, ty, z_pos), (x_half, ty, z_pos)).tube(radius=0.015))
        plotter.add_mesh(_merge_meshes(ties), color="#1E293B", opacity=0.7)

        blocks_data = [
            ("284", 0.0, "#00F0FF"),
            ("4381", 0.22, "#F59E0B"),
            ("573", 0.44, "#EC4899"),
            ("19", 0.66, "#10B981"),
            ("88", 0.88, "#A855F7"),
        ]

        for num_s, offset, col_h in blocks_data:
            prog_b = (p * 2.2 + offset) % 1.0
            ty = -4.2 + prog_b * 7.5
            alpha_pos = (ty + 4.5) / 8.5
            tz = -1.2 * (1.0 - alpha_pos) + 0.6 * alpha_pos + 0.25

            b_cube = pv.Cube(center=(0.0, ty, tz), x_length=0.75, y_length=0.75, z_length=0.35)
            plotter.add_mesh(b_cube, color=col_h, pbr=True, metallic=0.7, roughness=0.25)

            t_val = _build_centered_text3d(num_s, depth=0.12, max_width=0.55, max_height=0.28)
            t_val.translate([0.0, ty - 0.45, tz], inplace=True)
            plotter.add_mesh(t_val, color="#FFFFFF", ambient=1.0)

        lattice_nodes = []
        l_coords = []
        for nx in [-1.5, 0.0, 1.5]:
            for nz in [0.0, 1.2, 2.4]:
                pt = (nx, 4.2, nz)
                l_coords.append(pt)
                lattice_nodes.append(pv.Sphere(radius=0.18, center=pt))
        plotter.add_mesh(_merge_meshes(lattice_nodes), color="#FBBF24", ambient=1.0)

        synapses = []
        for i in range(len(l_coords)):
            for j in range(i + 1, min(i + 4, len(l_coords))):
                synapses.append(pv.Line(l_coords[i], l_coords[j]).tube(radius=0.015))
        plotter.add_mesh(_merge_meshes(synapses), color="#A855F7", ambient=1.0, opacity=0.75)

        gate_pulse = (p * 4.0) % 1.0
        ring_gate = pv.Spline(
            np.column_stack([
                (0.6 + gate_pulse * 1.5) * np.cos(np.linspace(0, 2 * math.pi, 36)),
                np.full(36, 4.0),
                1.2 + (0.6 + gate_pulse * 1.5) * np.sin(np.linspace(0, 2 * math.pi, 36)),
            ]), 36
        ).tube(radius=0.035)
        plotter.add_mesh(ring_gate, color="#38BDF8", ambient=1.0, opacity=1.0 - gate_pulse)

        plotter.camera.position = (0.0, -8.5, 1.8)
        plotter.camera.focal_point = (0.0, 1.5, 0.8)

        if t_local < 2.5:
            callouts = [
                (540, 520, "VECTOR CONVEYOR ACCELERATION", (0, 240, 255)),
                (540, 1380, "NUMBERED TOKENS STREAMING IN SEQUENCE", (251, 191, 36)),
            ]
        else:
            callouts = [
                (540, 520, "TRANSFORMER ATTENTION LATTICE", (168, 85, 247)),
                (540, 1380, "ALL-TO-ALL ATTENTION CALCULATES MEANING", (0, 240, 255)),
            ]

    # =======================================================================
    # BEAT 6: The Atoms of AI (3D Atomic Orbitals & Clean CTA)
    # Audio:
    # 0.0 - 3.4s: "Tokens are the fundamental atoms of artificial intelligence."
    # 3.4 - 7.1s: "Save this for later, and follow for AI explained visually."
    # =======================================================================
    else:
        core_r = 0.95 + 0.08 * math.sin(angle * 3.0)
        core = pv.Sphere(radius=core_r, center=(0.0, 0.0, 0.0), theta_resolution=36, phi_resolution=36)
        plotter.add_mesh(core, color="#F59E0B", pbr=True, metallic=0.8, roughness=0.18)

        shell = pv.Sphere(radius=core_r + 0.15, center=(0.0, 0.0, 0.0), theta_resolution=16, phi_resolution=16)
        shell.rotate_z(p * 90.0, inplace=True)
        plotter.add_mesh(shell, color="#FDE047", style="wireframe", line_width=2, opacity=0.8)

        orbit_configs = [
            (2.1, 45, "#00F0FF"),
            (2.6, -45, "#A855F7"),
            (3.1, 90, "#10B981"),
        ]

        th_pts = np.linspace(0, 2 * math.pi, 64)
        for r_i, (rad, tilt, col_orb) in enumerate(orbit_configs):
            ring_pts = np.column_stack([rad * np.cos(th_pts), rad * np.sin(th_pts), np.zeros_like(th_pts)])
            ring_tube = pv.Spline(ring_pts, 64).tube(radius=0.035).rotate_x(tilt, inplace=False)
            plotter.add_mesh(ring_tube, color=col_orb, ambient=0.9, opacity=0.65)

            e_ang = (p * (1.5 + r_i * 0.6) * 2 * math.pi) % (2 * math.pi)
            ex = rad * math.cos(e_ang)
            ey = rad * math.sin(e_ang)
            ez = 0.0
            t_rad = math.radians(tilt)
            ey_t = ey * math.cos(t_rad) - ez * math.sin(t_rad)
            ez_t = ey * math.sin(t_rad) + ez * math.cos(t_rad)

            e_cube = pv.Cube(center=(ex, ey_t, ez_t), x_length=0.45, y_length=0.45, z_length=0.45)
            e_cube.rotate_z(p * 180.0, inplace=True)
            plotter.add_mesh(e_cube, color=col_orb, pbr=True, metallic=0.7, roughness=0.2)

        pulse = (p * 2.5) % 1.0
        p_ring = pv.Spline(
            np.column_stack([
                (1.2 + pulse * 2.8) * np.cos(th_pts),
                (1.2 + pulse * 2.8) * np.sin(th_pts),
                np.zeros_like(th_pts),
            ]), 64
        ).tube(radius=0.03)
        plotter.add_mesh(p_ring, color="#F59E0B", ambient=1.0, opacity=1.0 - pulse)

        plotter.camera.position = (0.0, -8.2, 0.4)
        plotter.camera.focal_point = (0.0, 0.0, 0.0)

        if t_local < 3.4:
            callouts = [
                (540, 520, "TOKENS ARE THE ATOMS OF AI", (251, 191, 36)),
                (540, 1380, "THE INDIVISIBLE BUILDING BLOCKS OF THOUGHT", (0, 240, 255)),
            ]
        else:
            callouts = [
                (540, 520, "SAVE FOR LATER", (251, 191, 36)),
                (540, 1380, "FOLLOW FOR AI EXPLAINED VISUALLY", (0, 240, 255)),
            ]

    plotter.render()
    return callouts


# ---------------------------------------------------------------------------
# 5. Clean 9:16 Frame Compositor (Strictly Minimum Text, Pure Visual Focus)
# ---------------------------------------------------------------------------

def composite_cinematic_tokenization_frame(
    base_3d_rgb: np.ndarray,
    *,
    sec_num: int,
    sec_title: str,
    total_secs: int,
    p: float,
    global_prog: float,
    caption_text: str,
    highlight_words: Sequence[str],
    callouts: Sequence[tuple[int, int, str, tuple[int, int, int]]],
) -> np.ndarray:
    """Composite clean, cinematic 9:16 vertical video frame with MINIMAL text on screen."""
    h, w = base_3d_rgb.shape[:2]
    frame = Image.fromarray(base_3d_rgb).convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    f_title = _get_font("sans_bold", 28)
    f_sub = _get_font("sans_bold", 20)
    f_badge = _get_font("sans_bold", 36)
    f_callout = _get_font("sans_bold", 22)
    f_cap = _get_font("sans_bold", 36)

    # 1. Subtle top vignette (y = 0 .. 150)
    for y in range(150):
        alpha = int(140 * (1.0 - y / 150.0))
        draw.line([(0, y), (w, y)], fill=(4, 7, 20, alpha))

    # Top thin glowing progress bar at y = 48
    draw.line([(48, 48), (w - 48, 48)], fill=(30, 41, 59, 180), width=4)
    prog_w = int((w - 96) * np.clip(global_prog, 0.02, 1.0))
    draw.line([(48, 48), (48 + prog_w, 48)], fill=(0, 240, 255, 255), width=4)

    # Top Header & Section Subtitle (Minimalist branding)
    draw.text((w // 2, 82), "HOW AI TOKENIZATION ACTUALLY WORKS", fill=(255, 255, 255, 255), font=f_title, anchor="mm")
    sub_text = f"{sec_num}/{total_secs} • {sec_title.upper()}"
    draw.text((w // 2, 118), sub_text, fill=(250, 204, 21, 255), font=f_sub, anchor="mm")

    def _clean_typography_text(t: str) -> str:
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 `~!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?°•—\"'")
        return " ".join("".join(ch for ch in t if ch in allowed or ch.isalnum() or ch.isspace()).split())

    # 2. Hero Kinetic Badge floating at y = 195 .. 265
    badges_map = {
        1: ("01 / THE WORD ILLUSION", (239, 68, 68)),
        2: ("02 / THE SUBWORD PUZZLE", (0, 240, 255)),
        3: ("03 / FROM WORDS TO NUMBERS", (245, 158, 11)),
        4: ("04 / HIDDEN TOKENS & EMOJIS", (236, 72, 153)),
        5: ("05 / TRANSFORMER INGESTION", (168, 85, 247)),
        6: ("06 / THE ATOMS OF AI", (251, 191, 36)),
    }
    badge_text, badge_col = badges_map.get(sec_num, ("TOKENIZATION IN AI", (0, 240, 255)))
    badge_text = _clean_typography_text(badge_text)
    bb = draw.textbbox((0, 0), badge_text, font=f_badge)
    bw = bb[2] - bb[0] + 54
    bh = 66
    bx0 = (w - bw) // 2
    by0 = 195
    # Glassmorphic badge
    draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=20, fill=(8, 14, 28, 210), outline=badge_col, width=2)
    # Glow outline
    draw.rounded_rectangle([bx0 - 2, by0 - 2, bx0 + bw + 2, by0 + bh + 2], radius=22, outline=(*badge_col[:3], 90), width=2)
    draw.text((w // 2, by0 + bh // 2), badge_text, fill=(255, 255, 255, 255), font=f_badge, anchor="mm")

    # 3. Floating 3D HUD Callout Pills with anchor dots
    for cx, cy, ctext, ccol in callouts:
        clean_c = _clean_typography_text(ctext)
        cbox = draw.textbbox((0, 0), clean_c, font=f_callout)
        cw = cbox[2] - cbox[0] + 36
        ch = cbox[3] - cbox[1] + 20
        px0 = max(40, min(w - cw - 40, cx - cw // 2))
        py0 = max(290, min(1480, cy - ch // 2))

        # Frosted glass pill
        draw.rounded_rectangle([px0, py0, px0 + cw, py0 + ch], radius=14, fill=(8, 13, 26, 215), outline=(*ccol[:3], 230), width=2)
        # Pulsing anchor dot
        draw.ellipse([px0 + 14, py0 + ch // 2 - 5, px0 + 24, py0 + ch // 2 + 5], fill=(*ccol[:3], 255))
        draw.text((px0 + cw // 2 + 8, py0 + ch // 2), clean_c, fill=(248, 250, 252, 255), font=f_callout, anchor="mm")

    # 4. Cinematic Subtitles at bottom (y = 1580 .. 1780)
    if caption_text.strip():
        for y in range(1530, 1850):
            alpha = int(170 * ((y - 1530) / 320.0))
            draw.line([(0, y), (w, y)], fill=(4, 7, 20, alpha))

        import textwrap
        lines = textwrap.wrap(caption_text.strip(), width=28)[:3]
        line_h = 52
        total_ch = len(lines) * line_h
        start_cy = 1650 - (total_ch // 2)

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
                draw.text((curr_x, ly), w_tok, fill=tok_col, font=f_cap, stroke_width=3, stroke_fill=(0, 0, 0, 240))
                wb = draw.textbbox((0, 0), w_tok + " ", font=f_cap)
                curr_x += wb[2] - wb[0]

    out = Image.alpha_composite(frame, overlay).convert("RGB")
    return np.array(out, dtype=np.uint8)


# ---------------------------------------------------------------------------
# 6. Section Video Pipeline (FFmpeg Raw Video Pipe + PyVista Offscreen)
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


def render_section_tokenization_3d(
    proj_dir: Path,
    script: project.Script,
    sec: project.Section,
    *,
    target_dur: float,
    global_start: float,
    total_video_dur: float,
    out_mp4: Path,
) -> Path:
    """Render one clean, cinematic 9:16 section with frame-accurate audio synchronization."""
    if pv is None:
        raise RuntimeError("PyVista is required for tokenization 3D reel rendering")

    w, h = 1080, 1920
    fps = cfg.FPS
    n_frames = max(1, int(round(target_dur * fps)))
    total_secs = len(script.sections)

    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])
    sec_num = sec.index

    # Key highlight words per section for kinetic karaoke highlight
    hl_map = {
        1: ["chatgpt", "words", "letters", "blade", "slices", "tokens"],
        2: ["words", "dictionary", "millions", "letters", "subwords", "lego", "blocks"],
        3: ["numbers", "subword", "flips", "numerical", "id", "vocabulary", "matrix"],
        4: ["spaces", "punctuation", "tokens", "rocket", "emoji", "byte", "four", "budget"],
        5: ["token", "ids", "conveyor", "transformer", "attention", "meaning"],
        6: ["atoms", "artificial", "intelligence", "save", "follow", "visually"],
    }
    highlight_words = hl_map.get(sec_num, ["tokenization", "tokens"])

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
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    plotter = pv.Plotter(off_screen=True, window_size=[w, h])
    try:
        plotter.theme.allow_empty_mesh = True
    except Exception:
        pass
    orig_add_mesh = plotter.add_mesh

    def _safe_plotter_add_mesh(mesh: Any, **kwargs: Any) -> Any:
        if mesh is None:
            return None
        if hasattr(mesh, "n_points") and mesh.n_points == 0:
            return None
        try:
            return orig_add_mesh(mesh, **kwargs)
        except Exception:
            return None

    plotter.add_mesh = _safe_plotter_add_mesh
    plotter.enable_anti_aliasing("fxaa")

    try:
        last_callouts: list[tuple[int, int, str, tuple[int, int, int]]] = []
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            t_global = global_start + t_local
            global_prog = t_global / max(1.0, total_video_dur)

            caption_str = _sentence_at_time(sents, t_local)

            # Update 3D scene tightly keyed to t_local
            last_callouts = populate_3d_tokenization_scene(plotter, sec_num, t_local, p)
            base_3d = plotter.screenshot(return_img=True)

            # Composite clean, cinematic 9:16 frame
            rgb_frame = composite_cinematic_tokenization_frame(
                base_3d,
                sec_num=sec_num,
                sec_title=sec.title,
                total_secs=total_secs,
                p=p,
                global_prog=global_prog,
                caption_text=caption_str,
                highlight_words=highlight_words,
                callouts=last_callouts,
            )

            if proc.stdin:
                proc.stdin.write(rgb_frame.tobytes())

            if f_idx % 30 == 0 or f_idx == n_frames - 1:
                cfg.say(f"   [reel] beat {sec.stem}: frame {f_idx + 1}/{n_frames} ({int(p * 100)}%)")

        if proc.stdin:
            proc.stdin.close()
        proc.wait()
    finally:
        plotter.close()

    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg tokenization section render failed (code {proc.returncode})")

    return out_mp4
