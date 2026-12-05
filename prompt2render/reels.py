"""9:16 Vertical Reels & YouTube Shorts Pipeline for Prompt2Render.

Builds concise, high-impact 30-to-60-second 9:16 vertical videos (1080x1920 @ 30fps)
for Instagram Reels and YouTube Shorts using the Multi-Library 3D & 2D Motion Graphics stack:
  - PyVista + VTK (Offscreen 3D PBR & Finite Element Stress/Strain Heatmaps)
  - Trimesh + SciPy + SymPy (3D Procedural Geometry, glTF/STL Export & Symbolic Mechanics)
  - 2D Motion Canvas HUD (Pillow + Matplotlib + PyCairo live telemetry plots & kinetic captions)
  - Blender 4.x Bridge (`bpy` scene script & 3D mesh export + optional headless render)
  - Three.js WebGL + HTML5 Motion Canvas (`out/interactive_3d.html`)
  - Manim 3D (`ThreeDScene` 9:16 portrait mode)
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

from . import align, captions, cfg, finish, llm, outline, draft, project, publish, qc, voice
from .company_ai_reel import (
    COMPANY_AI_REEL_SCRIPT,
    is_company_ai_topic,
    render_section_company_ai_3d,
)
from .dam_reel import (
    DAM_REEL_SCRIPT,
    is_dam_topic,
    render_section_dam_3d,
)
from .embeddings_reel import (
    EMBEDDINGS_REEL_SCRIPT,
    is_embeddings_topic,
    render_section_embeddings_3d,
)
from .tokenization_reel import (
    TOKENIZATION_REEL_SCRIPT,
    is_tokenization_topic,
    render_section_tokenization_3d,
)
from .viz_engines import (
    _merge_meshes,
    available_engines,
    build_bill_document_meshes,
    build_capsule_character_meshes,
    build_diorama_city_meshes,
    build_hemicycle_meshes,
    build_oval_office_and_jets_meshes,
    build_padlock_and_chains_meshes,
    build_pyvista_beam_fea_mesh,
    build_pyvista_column_fea_mesh,
    build_us_capitol_meshes,
    build_white_house_meshes,
    composite_9x16_reel_frame,
    composite_clean_reel_frame,
    composite_diorama_reel_frame,
    generate_blender_project_bridge,
    generate_threejs_motion_canvas_html,
    pv,
)


# ---------------------------------------------------------------------------
# 1. Concise 30-60s 9:16 Reel Script Templates & AI Outliner
# ---------------------------------------------------------------------------

BEAM_VS_COLUMN_REEL_SCRIPT = """---
title: "Beam vs. Column in 60s: 3D FEA Stress & Rebar Mechanics"
topic: "3D Finite Element Flexural Stress, Euler Buckling, Rebar Cages, and Seismic Design"
audience: "engineers, architects, students, and science enthusiasts on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
renderer: "manim"
assets: false
---

## 1 - The 3D Gravity Load Chain
> 3D: A 9:16 3D PBR structural portal frame showing floor slab, cyan beams, amber columns, and green footings with animated 3D load pulses

Why do beams and columns look alike in concrete, yet fight opposite forces to keep a skyscraper standing? Every building relies on one unbroken chain: gravity pushes down on the floor slab, spreads sideways through horizontal beams, and funnels down vertical columns into the earth.

## 2 - Beam Flexure: 3D Finite Element Stress
> 3D: A 3D finite-element beam bending downward under vertical loads, mapping top compression in blue, neutral axis in yellow, and bottom tension in red

A beam resists loads perpendicular to its span, bending in flexure. In our three-dimensional finite-element stress map, top fibers squeeze into blue compression, bottom fibers stretch into red tension, and a zero-stress neutral axis divides them down the center.

## 3 - Column Compression vs. Euler Buckling
> 3D: Side-by-side 3D finite-element columns under axial load P, comparing a short stocky column crushing versus a slender column snapping sideways in Euler buckling

A column carries load straight down its vertical axis in compression. A short stocky column only fails by crushing, whereas a tall slender column suddenly bows sideways and snaps in Euler buckling.

## 4 - 3D Rebar Cages & The Golden Seismic Rule
> 3D: Translucent 3D concrete cutaways revealing beam bottom tension bars and shear stirrups versus column perimeter bars and seismic ties

That is why their steel cages differ: beams concentrate heavy tension bars along the bottom with shear stirrups, while columns place steel around all four faces locked by ties. In earthquakes, columns must outlast beams so the frame never collapses.
"""

GPS_REEL_SCRIPT = """---
title: "How GPS Works: 3D Trilateration & Einstein's Relativity"
topic: "3D GPS Constellation, Time-of-Flight Spheres, Trilateration Intersection, and General Relativity"
audience: "science enthusiasts, students, and curious minds on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
renderer: "manim"
assets: false
---

## 1 - Your Phone Only Listens
> 3D: 3D Earth with inclined GPS constellation orbits; phone receives signals without transmitting

Your phone never sends signals to space. It is a completely silent receiver, listening to a constellation of thirty-one GPS satellites orbiting twenty thousand kilometers above Earth.

## 2 - Distance Becomes a Sphere
> 3D: Two expanding radio spheres intersecting into a golden 3D circle

Each satellite broadcasts its exact timestamp. Because radio waves travel at the speed of light, the signal delay reveals your distance, creating an expanding sphere. Two satellite spheres intersect into a glowing ring.

## 3 - Pinpointing the Surface
> 3D: Third satellite sphere slices the ring at two points: deep space and Earth surface

Add a third satellite, and its sphere slices that ring at two points: one out in deep space, and one right here on Earth's surface, pinpointing your exact latitude and longitude.

## 4 - The Fourth Satellite & Einstein
> 3D: Four convergent laser beams resolve clock drift and compensate for 38 microseconds of Einstein relativity

A fourth satellite eliminates receiver clock drift. Because satellite clocks run thirty-eight microseconds faster daily from Einstein's relativity, this fourth signal locks your position down to the meter.
"""

CONGRESS_DIORAMA_REEL_SCRIPT = """---
title: "Divided Government: Guardrail or Gridlock?"
topic: "US Congress vs. White House Checks and Balances, Vetoes, Executive Orders, and Two-Thirds Supermajorities"
audience: "general audience, students, and civic enthusiasts on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
style: "diorama"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
renderer: "manim"
assets: false
---

## 1 - Divided Congress & The White House
> 3D: 3D isometric nighttime Capitol Building with Senate red and House blue light beacons connected via glowing Pennsylvania Avenue to the White House

Democrats just won the House and the Senate. For the first time ever, the President faces a Congress fully run by the other side. So what can they actually stop?

## 2 - Bills, Nominations & House Subpoenas
> 3D: Floating 3D Congress Bill document, empty White House Inbox tray, and 3D official walking along a glowing road toward the House Committee bench

Every bill has to pass both chambers, so from January, nothing reaches his desk unless Democrats send it. Same with funding: no budget passes without their votes. His judges and cabinet picks? Democrats decide if they even get a vote, and House committees can now subpoena his officials and their records.

## 3 - Vetoes, Executive Orders & 67 Senators
> 3D: White House with US Flag, dual 2/3 hemicycle chambers, Oval Office Executive Order desk with banking fighter jets, and 67-senator impeachment threshold

So is he powerless? Not even close. He keeps the veto, and overriding it takes two-thirds of both chambers. Executive orders, pardons, and commanding the military still need no vote at all, and removing him takes sixty-seven senators. Democrats don't have that.

## 4 - Guardrail vs. Gridlock
> 3D: 3D Congress Bill locked with a heavy brass bipartisan padlock and chains across the glowing avenue, followed by Guardrail vs Gridlock road barriers

So for the next two years, nothing big passes unless both sides make a deal. Is that a guardrail, or gridlock? Tell me below.
"""


def _is_diorama_topic(slug: str, script: project.Script | None = None) -> bool:
    norm = slug.lower()
    if script is not None:
        meta_style = str(script.meta.get("style", "")).lower()
        if meta_style in ("diorama", "vox", "isometric", "lowpoly"):
            return True
    diorama_keywords = (
        "congress", "senate", "house", "president", "gridlock", "guardrail",
        "capitol", "veto", "bill", "diorama", "vox", "isometric", "politics",
        "government", "checks", "balances", "election", "law",
    )
    return any(k in norm for k in diorama_keywords)


def scaffold_reel_project(
    slug: str,
    title: str | None = None,
    seconds: float = 48.0,
    sections: int = 4,
    voice_name: str = "am_eric",
    force: bool = False,
) -> Path:
    """Create or update a 9:16 Reel project (30-60 seconds target duration)."""
    cfg.set_dimensions("9:16")
    proj_dir = cfg.PROJECTS / slug
    proj_dir.mkdir(parents=True, exist_ok=True)
    script_path = proj_dir / "script.md"

    if script_path.exists() and not force:
        return proj_dir

    norm_slug = slug.lower()
    if is_company_ai_topic(norm_slug):
        script_path.write_text(COMPANY_AI_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if is_embeddings_topic(norm_slug):
        script_path.write_text(EMBEDDINGS_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if is_tokenization_topic(norm_slug):
        script_path.write_text(TOKENIZATION_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if is_dam_topic(norm_slug):
        script_path.write_text(DAM_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if _is_diorama_topic(norm_slug):
        script_path.write_text(CONGRESS_DIORAMA_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if any(k in norm_slug for k in ("gps", "satellite", "trilateration", "navigation", "orbit")):
        script_path.write_text(GPS_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir
    if any(k in norm_slug for k in ("beam", "column", "structural", "civil")):
        script_path.write_text(BEAM_VS_COLUMN_REEL_SCRIPT.strip() + "\n", encoding="utf-8")
        return proj_dir

    # For any other topic: generate a concise 30-60s (0.65-0.85 min) 3-4 section Reel script
    target_minutes = max(0.55, min(0.95, seconds / 60.0))
    eff_title = title or slug.replace("-", " ").strip().title()
    try:
        out = outline.generate(
            eff_title,
            eff_title,
            "general technical & science audience on Instagram Reels and YouTube Shorts",
            minutes=target_minutes,
            sections=sections,
            fixed_title=bool(title),
        )
        d = project.new_project_from_sections(
            slug,
            title or out["title"],
            out["sections"],
            minutes=target_minutes,
            topic=out["topic"],
            aspect="9:16",
        )
        draft.draft(d, force=True)
        return d
    except Exception:
        # Deterministic fallback if offline
        d = project.new_project(
            slug,
            eff_title,
            minutes=target_minutes,
            sections=max(3, min(4, sections)),
            aspect="9:16",
        )
        return d


# ---------------------------------------------------------------------------
# 2. PyVista / VTK PBR + Trimesh + 2D Motion Canvas Section Renderer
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


def _add_studio_lights(plotter: Any) -> None:
    """Configure 3-point PBR studio lighting on a PyVista Plotter."""
    if pv is None:
        return
    plotter.remove_all_lights()
    key = pv.Light(position=(5.5, -6.0, 6.5), focal_point=(0, 0, 0), color="white", intensity=1.15)
    fill = pv.Light(position=(-6.0, -4.0, 3.5), focal_point=(0, 0, 0), color="#bae6fd", intensity=0.55)
    rim = pv.Light(position=(0.0, 6.0, 5.0), focal_point=(0, 0, 0), color="#fef08a", intensity=0.45)
    plotter.add_light(key)
    plotter.add_light(fill)
    plotter.add_light(rim)


def _add_3d_floor_grid(plotter: Any, z_level: float = -1.45, size: float = 5.6, step: float = 0.7) -> None:
    """Add a sleek dark-theme 3D reference grid plane to the PyVista scene."""
    if pv is None:
        return
    half = size / 2.0
    coords = np.arange(-half, half + 0.01, step)
    lines = []
    pts = []
    idx = 0
    for c in coords:
        pts.append([-half, c, z_level])
        pts.append([half, c, z_level])
        lines.extend([2, idx, idx + 1])
        idx += 2
        pts.append([c, -half, z_level])
        pts.append([c, half, z_level])
        lines.extend([2, idx, idx + 1])
        idx += 2
    mesh = pv.PolyData(np.array(pts, dtype=float), lines=np.array(lines, dtype=int))
    plotter.add_mesh(mesh, color="#1E293B", line_width=1.5, opacity=0.75)


def render_section_pyvista_motion_canvas(
    proj_dir: Path,
    script: project.Script,
    sec: project.Section,
    target_dur: float,
    global_start: float,
    total_video_dur: float,
    out_mp4: Path,
) -> Path:
    """Render one 9:16 section clip using PyVista/VTK 3D PBR+FEA + 2D Motion Canvas HUD."""
    if pv is None:
        raise RuntimeError("PyVista is required for the hybrid 3D FEA renderer")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])

    fps = cfg.FPS
    w, h = 1080, 1920
    n_frames = max(1, round(target_dur * fps))
    total_secs = len(script.sections)

    # Open FFmpeg rawvideo pipe for zero-disk-bottleneck H.264 encoding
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
        str(fps),
        "-i",
        "-",
        "-an",
        *cfg.pick_vopts(),
        str(out_mp4),
    ]

    plotter = pv.Plotter(off_screen=True, window_size=[w, h])
    plotter.set_background("#0B0F19", top="#111827")
    plotter.enable_anti_aliasing("ssaa")

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    last_raw_3d: np.ndarray | None = None

    try:
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            t_global = global_start + t_local
            global_prog = t_global / max(1.0, total_video_dur)

            caption_str = _sentence_at_time(sents, t_local)
            need_3d_update = (f_idx % 4 == 0) or (last_raw_3d is None) or (f_idx == n_frames - 1)
            if not need_3d_update:
                composited = composite_9x16_reel_frame(
                    last_raw_3d,
                    section_index=sec.index,
                    total_sections=total_secs,
                    reel_title="BEAM vs COLUMN • 3D FEA",
                    section_title=f"{sec.index}. {sec.title}",
                    badge_tag="PYVISTA 3D PBR + TRIMESH + MOTION CANVAS",
                    formula_text=formula_str,
                    metric_label=metric_lbl,
                    metric_value=stage_str,
                    metric_color=badge_col,
                    motion_canvas_mode=mc_mode,
                    section_progress=p,
                    global_progress=global_prog,
                    caption_text=caption_str,
                    highlight_words=hl_words,
                    callouts_2d=callouts,
                )
                if proc.stdin is not None:
                    proc.stdin.write(composited.tobytes())
                continue

            plotter.clear_actors()
            _add_studio_lights(plotter)

            if sec.index == 1:
                # ---------------------------------------------------------------
                # BEAT 1: 3D PBR Structural Portal Frame & Animated Load Chain
                # ---------------------------------------------------------------
                _add_3d_floor_grid(plotter, z_level=-1.35)
                hx, hy = 1.45, 1.05
                z_bot, z_top = -1.20, 1.05

                # 4 Emerald Foundation Footings + 4 Amber Columns
                for cx in (-hx, hx):
                    for cy in (-hy, hy):
                        foot = pv.Box(bounds=(cx - 0.38, cx + 0.38, cy - 0.38, cy + 0.38, z_bot - 0.18, z_bot))
                        plotter.add_mesh(
                            foot,
                            color="#10B981" if p > 0.72 else "#059669",
                            pbr=True, metallic=0.25, roughness=0.45,
                        )
                        col = pv.Box(bounds=(cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, z_bot, z_top))
                        plotter.add_mesh(
                            col,
                            color="#F59E0B",
                            pbr=True, metallic=0.40, roughness=0.30,
                        )

                # 4 Cyan Horizontal Beams
                for cy in (-hy, hy):
                    bm_x = pv.Box(bounds=(-hx - 0.18, hx + 0.18, cy - 0.16, cy + 0.16, z_top, z_top + 0.32))
                    plotter.add_mesh(bm_x, color="#00F0FF", pbr=True, metallic=0.45, roughness=0.25)
                for cx in (-hx, hx):
                    bm_y = pv.Box(bounds=(cx - 0.16, cx + 0.16, -hy + 0.16, hy - 0.16, z_top, z_top + 0.32))
                    plotter.add_mesh(bm_y, color="#00F0FF", pbr=True, metallic=0.45, roughness=0.25)

                # Translucent Floor Slab on top
                slab = pv.Box(bounds=(-hx - 0.30, hx + 0.30, -hy - 0.30, hy + 0.30, z_top + 0.32, z_top + 0.46))
                plotter.add_mesh(slab, color="#94A3B8", opacity=0.48, smooth_shading=True)

                # 3D Gravity Load Arrows pushing down onto slab
                for ax in (-0.85, 0.0, 0.85):
                    for ay in (-0.55, 0.55):
                        arr = pv.Arrow(
                            start=(ax, ay, z_top + 1.35),
                            direction=(0.0, 0.0, -1.0),
                            scale=0.82,
                            tip_length=0.28,
                            tip_radius=0.11,
                            shaft_radius=0.045,
                        )
                        plotter.add_mesh(arr, color="#EF4444", pbr=True, metallic=0.3, roughness=0.3)

                # Animated 3D Load Pulses traveling Slab -> Beams -> Columns -> Footings
                if p < 0.45:
                    # Pulses spread outward along beams
                    spread = (p / 0.45) * hx
                    for sy in (-hy, hy):
                        for sign in (-1.0, 1.0):
                            sp = pv.Sphere(radius=0.14, center=(sign * spread, sy, z_top + 0.16))
                            plotter.add_mesh(sp, color="#00F0FF", pbr=True, metallic=0.1, roughness=0.1)
                else:
                    # Pulses travel down the 4 columns to footings
                    desc = (p - 0.45) / 0.55
                    z_curr = z_top - desc * (z_top - z_bot)
                    for cx in (-hx, hx):
                        for cy in (-hy, hy):
                            sp = pv.Sphere(radius=0.15, center=(cx, cy, z_curr))
                            plotter.add_mesh(sp, color="#FBBF24", pbr=True, metallic=0.1, roughness=0.1)

                azim = -48.0 + 38.0 * p
                rad = math.radians(azim)
                dist = 10.6
                plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 4.2)
                plotter.camera.focal_point = (0.0, 0.0, -0.05)
                plotter.camera.up = (0.0, 0.0, 1.0)

                stage_str = (
                    "1. Floor Slab Load (q)" if p < 0.25 else
                    ("2. Beam Flexural Span" if p < 0.55 else
                     ("3. Column Axial Path" if p < 0.80 else "4. Foundation Footings"))
                )
                badge_col = (0, 240, 255) if p < 0.55 else ((245, 158, 11) if p < 0.80 else (16, 185, 129))
                callouts = [
                    (540, 465, "FLOOR SLAB: Gravity Area Load q", (239, 68, 68)),
                    (310, 680, "BEAMS (Cyan): Horizontal Span", (0, 240, 255)),
                    (770, 860, "COLUMNS (Amber): Vertical Axis", (245, 158, 11)),
                    (540, 1110, "FOOTINGS (Green): Soil Transfer", (16, 185, 129)),
                ]
                formula_str = "Slab → Beam → Column → Earth"
                metric_lbl = "ACTIVE LOAD STAGE"
                mc_mode = "load_path"
                hl_words = ("beams", "columns", "gravity", "slab", "horizontal", "vertical", "earth")

            elif sec.index == 2:
                # ---------------------------------------------------------------
                # BEAT 2: 3D Finite-Element Beam Flexure & Continuous Stress Map
                # ---------------------------------------------------------------
                _add_3d_floor_grid(plotter, z_level=-1.30)
                # Smoothly ramp flexural deflection from 0.12 to 0.44 so FEA colors are vivid throughout
                smooth_p = 0.5 - 0.5 * math.cos(math.pi * min(1.0, p * 1.15))
                curr_deflect = 0.14 + 0.30 * smooth_p

                beam_mesh = build_pyvista_beam_fea_mesh(
                    length=3.6, width=0.76, depth=0.82, deflection=curr_deflect
                )
                plotter.add_mesh(
                    beam_mesh,
                    scalars="stress_mpa",
                    cmap="coolwarm",
                    clim=[-22.0, 22.0],
                    show_scalar_bar=False,
                    smooth_shading=True,
                    pbr=False,
                    specular=0.50,
                    specular_power=28,
                )

                # Pin and Roller 3D End Supports
                for sx in (-1.62, 1.62):
                    sup = pv.Cone(center=(sx, 0.0, -0.66), direction=(0, 0, 1), height=0.50, radius=0.34, resolution=4)
                    plotter.add_mesh(sup, color="#F59E0B", pbr=True, metallic=0.4, roughness=0.3)

                # Neutral Axis Glowing Yellow 3D Plane/Curve across front face
                na_x = np.linspace(-1.8, 1.8, 50)
                u_na = na_x / 1.8
                na_z = -curr_deflect * (1.0 - u_na ** 2) * (5.0 - u_na ** 2) / 5.0
                na_pts = np.column_stack([na_x, np.full_like(na_x, -0.41), na_z])
                na_spline = pv.Spline(na_pts, 50).tube(radius=0.028)
                plotter.add_mesh(na_spline, color="#FACC15", pbr=True, metallic=0.1, roughness=0.2)

                # 5 Distributed Transverse Load Arrows pushing down on top surface
                for lx in np.linspace(-1.35, 1.35, 5):
                    u_l = lx / 1.8
                    z_surf = 0.41 - curr_deflect * (1.0 - u_l ** 2) * (5.0 - u_l ** 2) / 5.0
                    arr = pv.Arrow(
                        start=(float(lx), 0.0, float(z_surf + 0.95)),
                        direction=(0.0, 0.0, -1.0),
                        scale=0.88,
                        tip_length=0.28,
                        tip_radius=0.11,
                        shaft_radius=0.045,
                    )
                    plotter.add_mesh(arr, color="#EF4444", pbr=True, metallic=0.3, roughness=0.3)

                azim = -58.0 + 32.0 * p
                rad = math.radians(azim)
                dist = 9.8
                plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 2.65)
                plotter.camera.focal_point = (0.0, 0.0, -0.10)
                plotter.camera.up = (0.0, 0.0, 1.0)

                peak_mpa = 12.0 + 20.4 * smooth_p
                stage_str = f"±{peak_mpa:.1f} MPa Flexure"
                badge_col = (239, 68, 68) if p > 0.45 else (0, 240, 255)
                callouts = [
                    (540, 480, "TRANSVERSE LOAD q (90° to Span)", (239, 68, 68)),
                    (540, 685, f"TOP FIBERS: -{peak_mpa:.0f} MPa COMPRESSION (Blue)", (96, 165, 250)),
                    (540, 825, "NEUTRAL AXIS: 0 MPa Zero-Stress Plane", (250, 204, 21)),
                    (540, 965, f"BOTTOM FIBERS: +{peak_mpa:.0f} MPa TENSION (Red)", (248, 113, 113)),
                ]
                formula_str = "σ_x = -M·z / I   (M = wL²/8)"
                metric_lbl = "FEA PEAK FIBER STRESS"
                mc_mode = "beam_bmd"
                hl_words = ("beam", "perpendicular", "flexure", "compression", "tension", "neutral", "axis")

            elif sec.index == 3:
                # ---------------------------------------------------------------
                # BEAT 3: 3D Column Axial Compression vs. Euler Buckling FEA
                # ---------------------------------------------------------------
                _add_3d_floor_grid(plotter, z_level=-1.60)
                smooth_p = 0.5 - 0.5 * math.cos(math.pi * min(1.0, p * 1.15))

                # Left Column: Short Stocky Column (Crushing strain)
                crush_val = max(0.0, min(1.0, (p - 0.10) / 0.65))
                short_mesh = build_pyvista_column_fea_mesh(
                    height=2.1,
                    width=0.72,
                    buckling_delta=0.0,
                    crushing_strain=crush_val,
                    center_offset=(-1.15, 0.0, -0.45),
                )
                plotter.add_mesh(
                    short_mesh,
                    scalars="stress_mpa",
                    cmap="coolwarm",
                    clim=[-32.0, 12.0],
                    show_scalar_bar=False,
                    smooth_shading=True,
                    pbr=False,
                    specular=0.45,
                    specular_power=25,
                )
                pad_l = pv.Box(bounds=(-1.65, -0.65, -0.5, 0.5, -1.60, -1.45))
                plotter.add_mesh(pad_l, color="#10B981", pbr=True, metallic=0.2, roughness=0.5)

                # Right Column: Tall Slender Column (Euler Lateral Buckling)
                buckle_val = 0.54 * max(0.0, min(1.0, (p - 0.15) / 0.65))
                slender_mesh = build_pyvista_column_fea_mesh(
                    height=3.05,
                    width=0.38,
                    buckling_delta=buckle_val,
                    crushing_strain=0.0,
                    center_offset=(1.05, 0.0, 0.05),
                )
                plotter.add_mesh(
                    slender_mesh,
                    scalars="stress_mpa",
                    cmap="coolwarm",
                    clim=[-32.0, 12.0],
                    show_scalar_bar=False,
                    smooth_shading=True,
                    pbr=False,
                    specular=0.45,
                    specular_power=25,
                )
                pad_r = pv.Box(bounds=(0.55, 1.55, -0.5, 0.5, -1.60, -1.45))
                plotter.add_mesh(pad_r, color="#10B981", pbr=True, metallic=0.2, roughness=0.5)

                # Downward Axial Load Arrows P on both columns
                arr_l = pv.Arrow(start=(-1.15, 0.0, 1.45), direction=(0, 0, -1), scale=0.85, tip_radius=0.12, shaft_radius=0.05)
                arr_r = pv.Arrow(start=(1.05, 0.0, 2.45), direction=(0, 0, -1), scale=0.88, tip_radius=0.12, shaft_radius=0.05)
                plotter.add_mesh(arr_l, color="#F59E0B", pbr=True, metallic=0.3, roughness=0.3)
                plotter.add_mesh(arr_r, color="#EF4444", pbr=True, metallic=0.3, roughness=0.3)

                # Lateral Buckling Instability Vector Arrow on Slender Column
                if buckle_val > 0.08:
                    lat_arr = pv.Arrow(
                        start=(1.05, 0.0, 0.05),
                        direction=(1.0, 0.0, 0.0),
                        scale=0.65 + buckle_val * 0.7,
                        tip_radius=0.12,
                        shaft_radius=0.048,
                    )
                    plotter.add_mesh(lat_arr, color="#EF4444", pbr=True, metallic=0.2, roughness=0.2)

                azim = -52.0 + 28.0 * p
                rad = math.radians(azim)
                dist = 9.6
                plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 2.5)
                plotter.camera.focal_point = (0.0, 0.0, 0.05)
                plotter.camera.up = (0.0, 0.0, 1.0)

                stage_str = "Euler Buckling (λ > 50)" if p > 0.40 else "Axial Compression P/A"
                badge_col = (239, 68, 68) if p > 0.40 else (245, 158, 11)
                callouts = [
                    (310, 480, "SHORT COLUMN: Crushing", (16, 185, 129)),
                    (760, 480, "SLENDER COLUMN: P > P_cr", (239, 68, 68)),
                    (740, 815, f"EULER BUCKLING Δ = {buckle_val * 100:.0f} mm!", (248, 113, 113)),
                    (310, 960, "Uniform Axial σ = P / A", (245, 158, 11)),
                ]
                formula_str = "P_cr = π²·E·I / (K·L)²"
                metric_lbl = "INSTABILITY MODE"
                mc_mode = "column_buckling"
                hl_words = ("column", "axial", "compression", "crushing", "slender", "euler", "buckling")

            else:
                # ---------------------------------------------------------------
                # BEAT 4: 3D Translucent Concrete X-Ray Rebar Cage & Seismic Rule
                # ---------------------------------------------------------------
                _add_3d_floor_grid(plotter, z_level=-1.65)

                # --- Upper 3D Model (z = +0.72): Horizontal Reinforced Concrete Beam Cage ---
                bz = 0.72
                beam_shell = pv.Box(bounds=(-1.65, 1.65, -0.42, 0.42, bz - 0.46, bz + 0.46))
                plotter.add_mesh(beam_shell, color="#64748B", opacity=0.24, smooth_shading=True)

                # 4 Heavy Bottom Tensile Rebars (Glowing Cyan Cylinders)
                for by in (-0.28, -0.09, 0.09, 0.28):
                    bar = pv.Cylinder(center=(0.0, by, bz - 0.32), direction=(1, 0, 0), radius=0.042, height=3.15)
                    plotter.add_mesh(bar, color="#00F0FF", pbr=True, metallic=0.65, roughness=0.2)

                # 2 Lighter Top Hanger Bars (Amber Cylinders)
                for by in (-0.28, 0.28):
                    hbar = pv.Cylinder(center=(0.0, by, bz + 0.32), direction=(1, 0, 0), radius=0.028, height=3.15)
                    plotter.add_mesh(hbar, color="#F59E0B", pbr=True, metallic=0.60, roughness=0.25)

                # Vertical Rectangular Shear Stirrups (tight spacing near ends, wider at midspan)
                stirrup_xs = [-1.42, -1.18, -0.92, -0.58, -0.20, 0.20, 0.58, 0.92, 1.18, 1.42]
                for sx in stirrup_xs:
                    pts_loop = np.array([
                        [sx, -0.31, bz - 0.35],
                        [sx, 0.31, bz - 0.35],
                        [sx, 0.31, bz + 0.35],
                        [sx, -0.31, bz + 0.35],
                        [sx, -0.31, bz - 0.35],
                    ])
                    loop = pv.Spline(pts_loop, 20).tube(radius=0.018)
                    plotter.add_mesh(loop, color="#10B981", pbr=True, metallic=0.5, roughness=0.3)

                # --- Lower 3D Model (z = -0.68): Vertical Reinforced Concrete Column Cage ---
                cz = -0.68
                col_shell = pv.Box(bounds=(-0.62, 0.62, -0.62, 0.62, cz - 0.88, cz + 0.88))
                plotter.add_mesh(col_shell, color="#64748B", opacity=0.24, smooth_shading=True)

                # 8 Symmetrical Perimeter Longitudinal Rebars (Amber Cylinders)
                ring_pts = [
                    (-0.44, -0.44), (0.0, -0.44), (0.44, -0.44),
                    (0.44, 0.0), (0.44, 0.44), (0.0, 0.44),
                    (-0.44, 0.44), (-0.44, 0.0),
                ]
                for rx, ry in ring_pts:
                    cbar = pv.Cylinder(center=(rx, ry, cz), direction=(0, 0, 1), radius=0.040, height=1.68)
                    plotter.add_mesh(cbar, color="#F59E0B", pbr=True, metallic=0.65, roughness=0.2)

                # Horizontal Seismic Confinement Ties (Emerald Loops)
                for tz in np.linspace(cz - 0.72, cz + 0.72, 6):
                    pts_tie = np.array([
                        [-0.47, -0.47, tz],
                        [0.47, -0.47, tz],
                        [0.47, 0.47, tz],
                        [-0.47, 0.47, tz],
                        [-0.47, -0.47, tz],
                    ])
                    tie = pv.Spline(pts_tie, 20).tube(radius=0.018)
                    plotter.add_mesh(tie, color="#10B981", pbr=True, metallic=0.5, roughness=0.3)

                # Ductile Plastic Hinge Glow Spheres at Beam Ends when seismic rule is explained
                if p > 0.55:
                    for hx_end in (-1.35, 1.35):
                        hinge = pv.Sphere(radius=0.16, center=(hx_end, -0.35, bz))
                        plotter.add_mesh(hinge, color="#10B981", pbr=True, metallic=0.1, roughness=0.1)

                azim = -48.0 + 42.0 * p
                rad = math.radians(azim)
                dist = 9.2
                plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 2.35)
                plotter.camera.focal_point = (0.0, 0.0, 0.0)
                plotter.camera.up = (0.0, 0.0, 1.0)

                stage_str = "Strong-Column Weak-Beam" if p > 0.52 else "3D Steel Rebar Cages"
                badge_col = (16, 185, 129) if p > 0.52 else (0, 240, 255)
                callouts = [
                    (540, 465, "BEAM CAGE (Top): Bottom Tensile Bars + Stirrups", (0, 240, 255)),
                    (540, 775, "COLUMN CAGE (Bottom): 8 Perimeter Bars + Ties", (245, 158, 11)),
                    (540, 1085, "SEISMIC RULE: Columns 1.2x Stronger Than Beams!", (16, 185, 129)),
                ]
                formula_str = "ΣM_col ≥ 1.2 · ΣM_beam"
                metric_lbl = "REINFORCEMENT & SEISMIC"
                mc_mode = "rebar_seismic"
                hl_words = ("steel", "tension", "stirrups", "ties", "earthquakes", "outlast", "columns", "beams")

            if need_3d_update:
                last_raw_3d = plotter.screenshot(return_img=True)
            raw_3d = last_raw_3d
            composited = composite_9x16_reel_frame(
                raw_3d,
                section_index=sec.index,
                total_sections=total_secs,
                reel_title="BEAM vs COLUMN • 3D FEA",
                section_title=f"{sec.index}. {sec.title}",
                badge_tag="PYVISTA 3D PBR + TRIMESH + MOTION CANVAS",
                formula_text=formula_str,
                metric_label=metric_lbl,
                metric_value=stage_str,
                metric_color=badge_col,
                motion_canvas_mode=mc_mode,
                section_progress=p,
                global_progress=global_prog,
                caption_text=caption_str,
                highlight_words=hl_words,
                callouts_2d=callouts,
            )

            if proc.stdin is not None:
                proc.stdin.write(composited.tobytes())
    finally:
        plotter.close()
        if proc.stdin is not None:
            proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg reel encode failed for section {sec.stem}: {stderr_out}")

    return out_mp4


def render_section_gps_3d(
    proj_dir: Path,
    script: project.Script,
    sec: project.Section,
    target_dur: float,
    global_start: float,
    total_video_dur: float,
    out_mp4: Path,
) -> Path:
    """Render a clean, cinematic 9:16 GPS reel section in full 3D with PyVista."""
    if pv is None:
        raise RuntimeError("PyVista is required for GPS 3D reel rendering")

    from pyvista import examples

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])

    fps = cfg.FPS
    w, h = 1080, 1920
    n_frames = max(1, round(target_dur * fps))
    total_secs = len(script.sections)

    # Open FFmpeg pipe for zero-disk-bottleneck H.264 encoding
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
        str(fps),
        "-i",
        "-",
        "-an",
        *cfg.pick_vopts(),
        str(out_mp4),
    ]

    plotter = pv.Plotter(off_screen=True, window_size=[w, h])
    plotter.set_background("#030712", top="#080E1E")
    plotter.enable_anti_aliasing("ssaa")

    # Pre-load textured Earth base mesh and globe texture
    earth_base = examples.planets.load_planet(radius=1.8)
    globe_tex = examples.load_globe_texture()

    # Fundamental geometry constants
    U = np.array([1.336, 0.623, 1.032])  # Receiver location on Earth surface (norm = 1.80)
    S1 = np.array([2.1, 1.8, 3.2])
    S2 = np.array([0.3, 3.4, 2.2])
    S3 = np.array([3.3, 0.4, 1.4])
    S4 = np.array([0.8, -1.6, 3.6])
    d1 = float(np.linalg.norm(S1 - U))
    d2 = float(np.linalg.norm(S2 - U))
    d3 = float(np.linalg.norm(S3 - U))
    d4 = float(np.linalg.norm(S4 - U))

    # Analytical intersection circle of Spheres 1 & 2
    D = float(np.linalg.norm(S2 - S1))
    ex = (S2 - S1) / D
    x_circ = (d1**2 - d2**2 + D**2) / (2.0 * D)
    r_circ = float(np.sqrt(max(0.01, d1**2 - x_circ**2)))
    C_circ = S1 + x_circ * ex
    arbitrary = np.array([0.0, 0.0, 1.0])
    ey = np.cross(ex, arbitrary)
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    thetas_circ = np.linspace(0, 2.0 * math.pi, 90)
    ring_pts = C_circ[None, :] + r_circ * (
        np.cos(thetas_circ)[:, None] * ey[None, :] + np.sin(thetas_circ)[:, None] * ez[None, :]
    )
    ring_spline = pv.Spline(ring_pts, 90).tube(radius=0.036)

    # Discarded deep space point for Beat 3
    P2_space = np.array([2.939, 2.285, 0.806])

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    last_raw_3d: np.ndarray | None = None

    try:
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            t_global = global_start + t_local
            global_prog = t_global / max(1.0, total_video_dur)

            caption_str = _sentence_at_time(sents, t_local)
            need_3d_update = (f_idx % 2 == 0) or (last_raw_3d is None) or (f_idx == n_frames - 1)

            if need_3d_update:
                plotter.clear()
                plotter.remove_all_lights()
                key_l = pv.Light(position=(6.0, -5.0, 6.0), focal_point=(0, 0, 0), color="white", intensity=1.1)
                fill_l = pv.Light(position=(-5.0, 4.0, 3.0), focal_point=(0, 0, 0), color="#38BDF8", intensity=0.45)
                plotter.add_light(key_l)
                plotter.add_light(fill_l)

                # Rotate textured Earth slightly
                earth_rot_deg = -35.0 + 22.0 * p
                earth_mesh = earth_base.copy().rotate_z(earth_rot_deg, inplace=False)
                plotter.add_mesh(earth_mesh, texture=globe_tex, smooth_shading=True, specular=0.18)

                # Atmosphere halo
                atmo = pv.Sphere(radius=1.85, theta_resolution=50, phi_resolution=50)
                plotter.add_mesh(atmo, color="#38BDF8", opacity=0.12)

                # User Phone receiver pin on Earth surface
                plotter.add_mesh(pv.Sphere(radius=0.075, center=U), color="#00F0FF", pbr=True, metallic=0.5)
                beacon_pin = pv.Cylinder(center=U * 1.035, direction=U, radius=0.018, height=0.09)
                plotter.add_mesh(beacon_pin, color="#00F0FF")

                if sec.index == 1:
                    # -----------------------------------------------------------
                    # BEAT 1: 31-Satellite Constellation & Passive Receiver Phone
                    # -----------------------------------------------------------
                    # 6 Inclined Orbits (55 deg) & Orbiting Satellites
                    R_orb = 4.2
                    inc = math.radians(55.0)
                    for k in range(6):
                        omega = math.radians(k * 60.0)
                        th = np.linspace(0, 2 * math.pi, 72)
                        x0 = R_orb * np.cos(th)
                        y0 = R_orb * np.sin(th)
                        z0 = np.zeros_like(th)
                        y1 = y0 * math.cos(inc)
                        z1 = y0 * math.sin(inc)
                        x1 = x0
                        x = x1 * math.cos(omega) - y1 * math.sin(omega)
                        y = x1 * math.sin(omega) + y1 * math.cos(omega)
                        z = z1
                        pts_orb = np.column_stack([x, y, z])
                        plotter.add_mesh(pv.Spline(pts_orb, 72).tube(radius=0.014), color="#1E3A8A", opacity=0.55)

                        # Satellite on this orbit plane
                        t_sat = (0.5 + k * 1.05 + p * 0.4) % (2 * math.pi)
                        sx0 = R_orb * math.cos(t_sat)
                        sy0 = R_orb * math.sin(t_sat)
                        sy1 = sy0 * math.cos(inc)
                        sz1 = sy0 * math.sin(inc)
                        sx1 = sx0
                        spos = np.array([
                            sx1 * math.cos(omega) - sy1 * math.sin(omega),
                            sx1 * math.sin(omega) + sy1 * math.cos(omega),
                            sz1,
                        ])
                        plotter.add_mesh(pv.Box(bounds=(-0.08, 0.08, -0.08, 0.08, -0.08, 0.08)).translate(spos), color="#F59E0B", pbr=True, metallic=0.7)
                        plotter.add_mesh(pv.Box(bounds=(-0.36, 0.36, -0.06, 0.06, -0.01, 0.01)).translate(spos), color="#2563EB", pbr=True, metallic=0.4)

                    # Camera
                    azim = -40.0 + 16.0 * p
                    rad = math.radians(azim)
                    dist = 8.6
                    plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 4.8)
                    plotter.camera.focal_point = (0.2, 0.2, 0.2)
                    plotter.camera.up = (0, 0, 1)

                    callouts = [
                        (540, 480, "GPS CONSTELLATION: 31 Satellites in 55° Orbits", (245, 158, 11)),
                        (540, 1070, "PHONE: 100% Passive Receiver (Never Transmits)", (0, 240, 255)),
                    ]
                    hl_words = ("phone", "silent", "receiver", "constellation", "thirty-one", "satellites", "orbiting", "earth")

                elif sec.index == 2:
                    # -----------------------------------------------------------
                    # BEAT 2: 3D Trilateration & Intersection Ring
                    # -----------------------------------------------------------
                    # Satellites S1 & S2
                    plotter.add_mesh(pv.Box(bounds=(-0.10, 0.10, -0.10, 0.10, -0.10, 0.10)).translate(S1), color="#00F0FF", pbr=True, metallic=0.7)
                    plotter.add_mesh(pv.Box(bounds=(-0.42, 0.42, -0.08, 0.08, -0.015, 0.015)).translate(S1), color="#2563EB", pbr=True, metallic=0.4)

                    plotter.add_mesh(pv.Box(bounds=(-0.10, 0.10, -0.10, 0.10, -0.10, 0.10)).translate(S2), color="#F59E0B", pbr=True, metallic=0.7)
                    plotter.add_mesh(pv.Box(bounds=(-0.42, 0.42, -0.08, 0.08, -0.015, 0.015)).translate(S2), color="#2563EB", pbr=True, metallic=0.4)

                    # Expanding sphere 1
                    r1_curr = d1 * min(1.0, p / 0.38)
                    sph1 = pv.Sphere(radius=max(0.1, r1_curr), center=S1, theta_resolution=40, phi_resolution=40)
                    plotter.add_mesh(sph1, color="#00F0FF", opacity=0.15)

                    # Expanding sphere 2
                    if p > 0.22:
                        r2_curr = d2 * min(1.0, (p - 0.22) / 0.38)
                        sph2 = pv.Sphere(radius=max(0.1, r2_curr), center=S2, theta_resolution=40, phi_resolution=40)
                        plotter.add_mesh(sph2, color="#F59E0B", opacity=0.15)

                    # Golden intersection circle appears when both spheres meet
                    if p > 0.42:
                        plotter.add_mesh(ring_spline, color="#F59E0B", pbr=True, metallic=0.8, roughness=0.2)

                    azim = -46.0 + 18.0 * p
                    rad = math.radians(azim)
                    dist = 7.3
                    plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 4.2)
                    plotter.camera.focal_point = (0.9, 0.9, 0.9)
                    plotter.camera.up = (0, 0, 1)

                    callouts = [
                        (320, 580, "Sphere 1: d₁ = c · Δt₁", (0, 240, 255)),
                        (780, 500, "Sphere 2: d₂ = c · Δt₂", (245, 158, 11)),
                    ]
                    if p > 0.42:
                        callouts.append((540, 920, "2 Spheres Intersect → 3D Circle", (250, 204, 21)))
                    hl_words = ("radio", "speed", "light", "delay", "distance", "expanding", "sphere", "intersect", "ring")

                elif sec.index == 3:
                    # -----------------------------------------------------------
                    # BEAT 3: Third Satellite & Pinpointing Earth vs Space Point
                    # -----------------------------------------------------------
                    # Satellites S1, S2, and S3
                    plotter.add_mesh(pv.Box(bounds=(-0.08, 0.08, -0.08, 0.08, -0.08, 0.08)).translate(S1), color="#00F0FF")
                    plotter.add_mesh(pv.Box(bounds=(-0.08, 0.08, -0.08, 0.08, -0.08, 0.08)).translate(S2), color="#F59E0B")
                    plotter.add_mesh(pv.Box(bounds=(-0.10, 0.10, -0.10, 0.10, -0.10, 0.10)).translate(S3), color="#10B981", pbr=True, metallic=0.7)
                    plotter.add_mesh(pv.Box(bounds=(-0.42, 0.42, -0.08, 0.08, -0.015, 0.015)).translate(S3), color="#2563EB", pbr=True, metallic=0.4)

                    # Golden intersection circle
                    plotter.add_mesh(ring_spline, color="#F59E0B", pbr=True, metallic=0.8, roughness=0.2)

                    # Expanding sphere 3 (emerald)
                    r3_curr = d3 * min(1.0, p / 0.42)
                    sph3 = pv.Sphere(radius=max(0.1, r3_curr), center=S3, theta_resolution=40, phi_resolution=40)
                    plotter.add_mesh(sph3, color="#10B981", opacity=0.15)

                    # When sphere 3 slices the circle (p > 0.35)
                    if p > 0.35:
                        # Point 1: Earth surface locked point
                        plotter.add_mesh(pv.Sphere(radius=0.10, center=U), color="#10B981", pbr=True, metallic=0.6)
                        # Point 2: Deep space discarded point
                        plotter.add_mesh(pv.Sphere(radius=0.09, center=P2_space), color="#EF4444")
                        c1 = pv.Line(P2_space - [0.14, 0.14, 0], P2_space + [0.14, 0.14, 0]).tube(radius=0.018)
                        c2 = pv.Line(P2_space - [-0.14, 0.14, 0], P2_space + [-0.14, 0.14, 0]).tube(radius=0.018)
                        plotter.add_mesh(c1, color="#EF4444")
                        plotter.add_mesh(c2, color="#EF4444")

                    azim = -32.0 + 20.0 * p
                    rad = math.radians(azim)
                    dist = 6.9
                    plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 3.9)
                    plotter.camera.focal_point = (1.2, 0.9, 0.9)
                    plotter.camera.up = (0, 0, 1)

                    callouts = [
                        (540, 480, "3rd Sphere Slices Circle at Exactly 2 Points", (16, 185, 129)),
                    ]
                    if p > 0.35:
                        callouts.append((420, 880, "Point 1: Earth Surface [LOCKED]", (16, 185, 129)))
                        callouts.append((780, 1320, "Point 2: Deep Space [DISCARDED]", (239, 68, 68)))
                    hl_words = ("third", "satellite", "sphere", "slices", "points", "deep", "space", "earth", "latitude", "longitude")

                else:
                    # -----------------------------------------------------------
                    # BEAT 4: Fourth Satellite, Relativistic Shift & Lock
                    # -----------------------------------------------------------
                    # All 4 satellites & convergent laser beams
                    cols = ["#00F0FF", "#F59E0B", "#10B981", "#A855F7"]
                    for spos, col in zip([S1, S2, S3, S4], cols):
                        plotter.add_mesh(pv.Box(bounds=(-0.09, 0.09, -0.09, 0.09, -0.09, 0.09)).translate(spos), color=col, pbr=True, metallic=0.7)
                        plotter.add_mesh(pv.Box(bounds=(-0.38, 0.38, -0.07, 0.07, -0.012, 0.012)).translate(spos), color="#2563EB", pbr=True, metallic=0.4)
                        beam = pv.Line(spos, U).tube(radius=0.024)
                        plotter.add_mesh(beam, color=col)

                    # Pulsing green radar ripples on Earth surface centered at U
                    tang_u = np.cross(U, [0, 0, 1])
                    tang_u /= np.linalg.norm(tang_u)
                    bitang_u = np.cross(U, tang_u)
                    bitang_u /= np.linalg.norm(bitang_u)
                    pulse_phase = (p * 5.0) % 1.0
                    for ring_i in (0, 1, 2):
                        r_pulse = 0.22 + ((pulse_phase + ring_i * 0.33) % 1.0) * 0.70
                        th_ring = np.linspace(0, 2 * math.pi, 50)
                        pts_r = U[None, :] + r_pulse * (
                            np.cos(th_ring)[:, None] * tang_u[None, :] + np.sin(th_ring)[:, None] * bitang_u[None, :]
                        )
                        pts_sph = pts_r / np.linalg.norm(pts_r, axis=1, keepdims=True) * 1.815
                        plotter.add_mesh(pv.Spline(pts_sph, 50).tube(radius=0.016), color="#10B981", opacity=0.75)

                    azim = -38.0 + 16.0 * p
                    rad = math.radians(azim)
                    dist = 6.6
                    plotter.camera.position = (dist * math.cos(rad), dist * math.sin(rad), 4.7)
                    plotter.camera.focal_point = (1.1, 0.8, 0.9)
                    plotter.camera.up = (0, 0, 1)

                    callouts = [
                        (540, 480, "4th Signal: Resolves Clock Bias (Δt_clock = 0)", (0, 240, 255)),
                        (540, 560, "Relativity Shift: +38 μs/day (GR & SR)", (245, 158, 11)),
                        (540, 900, "COORDINATES LOCKED: 40.7128° N, 74.0060° W", (16, 185, 129)),
                    ]
                    hl_words = ("fourth", "satellite", "clock", "drift", "thirty-eight", "microseconds", "einstein", "relativity", "locks", "meter")

                last_raw_3d = plotter.screenshot(return_img=True)

            raw_3d = last_raw_3d
            composited = composite_clean_reel_frame(
                raw_3d,
                section_index=sec.index,
                total_sections=total_secs,
                reel_title="HOW GPS WORKS",
                section_title=sec.title,
                global_progress=global_prog,
                caption_text=caption_str,
                highlight_words=hl_words,
                callouts_3d=callouts,
            )

            if proc.stdin is not None:
                proc.stdin.write(composited.tobytes())
    finally:
        plotter.close()
        if proc.stdin is not None:
            proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg reel encode failed for section {sec.stem}: {stderr_out}")

    return out_mp4


def _add_diorama_city_to_plotter(plotter: Any, city_m: dict[str, Any]) -> None:
    if not city_m:
        return
    plotter.add_mesh(city_m["ground"], color="#11131A", smooth_shading=False)
    plotter.add_mesh(city_m["grid_strips"], color="#1A1D28", smooth_shading=False)
    plotter.add_mesh(city_m["buildings"], color="#0C0E14", pbr=True, metallic=0.15, roughness=0.65)
    plotter.add_mesh(city_m["windows_warm"], color="#FEF08A", ambient=0.85, diffuse=0.4)
    plotter.add_mesh(city_m["windows_cool"], color="#E2E8F0", ambient=0.80, diffuse=0.4)
    plotter.add_mesh(city_m["tree_trunks"], color="#3E2723")
    plotter.add_mesh(city_m["tree_crowns"], color="#1A3828", smooth_shading=False)
    if "roadbed" in city_m:
        plotter.add_mesh(city_m["roadbed"], color="#1B1917", roughness=0.7)
        plotter.add_mesh(city_m["curb_glow_outer"], color="#D97706", opacity=0.45, ambient=0.9)
        plotter.add_mesh(city_m["curb_glow_inner"], color="#FBBF24", ambient=0.95)
        plotter.add_mesh(city_m["road_dashes"], color="#E7E5E4", ambient=0.75)
        plotter.add_mesh(city_m["lamp_poles"], color="#18181B")
        plotter.add_mesh(city_m["lamp_bulbs"], color="#FEF9C3", ambient=0.98)


def _add_capitol_to_plotter(plotter: Any, cap_m: dict[str, Any], show_beacons: bool = True) -> None:
    if not cap_m:
        return
    plotter.add_mesh(cap_m["cream"], color="#DDD6CC", pbr=True, metallic=0.08, roughness=0.52)
    plotter.add_mesh(cap_m["slate"], color="#788696", pbr=True, metallic=0.25, roughness=0.40)
    plotter.add_mesh(cap_m["win_center"], color="#FDE68A", ambient=0.9)
    plotter.add_mesh(cap_m["win_senate_red"], color="#EF4444", ambient=0.95)
    plotter.add_mesh(cap_m["win_house_blue"], color="#3B82F6", ambient=0.95)
    if show_beacons:
        plotter.add_mesh(cap_m["senate_beacon"], color="#60A5FA", opacity=0.58, ambient=0.85, smooth_shading=True)
        plotter.add_mesh(cap_m["house_beacon"], color="#2563EB", opacity=0.52, ambient=0.85, smooth_shading=True)


def _add_white_house_to_plotter(plotter: Any, wh_m: dict[str, Any], show_flag: bool = True) -> None:
    if not wh_m:
        return
    plotter.add_mesh(wh_m["cream"], color="#E2DDD5", pbr=True, metallic=0.08, roughness=0.52)
    plotter.add_mesh(wh_m["slate"], color="#64748B", pbr=True, metallic=0.2, roughness=0.45)
    plotter.add_mesh(wh_m["windows"], color="#FDE68A", ambient=0.92)
    if show_flag:
        plotter.add_mesh(wh_m["flagpole"], color="#CBD5E1", pbr=True, metallic=0.7, roughness=0.25)
        plotter.add_mesh(wh_m["flag_red"], color="#EF4444", ambient=0.85)
        plotter.add_mesh(wh_m["flag_blue"], color="#1D4ED8", ambient=0.85)


def _world_to_pixel(
    plotter: Any,
    pt_3d: tuple[float, float, float],
    w: int = 1080,
    h: int = 1920,
) -> tuple[int, int]:
    """Project a 3D world coordinate (X, Y, Z) to 2D top-left image pixel (px, py) via VTK camera matrix."""
    try:
        import vtk
        coord = vtk.vtkCoordinate()
        coord.SetCoordinateSystemToWorld()
        coord.SetValue(float(pt_3d[0]), float(pt_3d[1]), float(pt_3d[2]))
        disp = coord.GetComputedDisplayValue(plotter.renderer)
        px = max(20, min(w - 20, int(disp[0])))
        py = max(20, min(h - 20, int(h - disp[1])))
        return (px, py)
    except Exception:
        return (w // 2, h // 2)


def render_section_diorama_3d(
    proj_dir: Path,
    script: project.Script,
    sec: project.Section,
    target_dur: float,
    global_start: float,
    total_video_dur: float,
    out_mp4: Path,
) -> Path:
    """Render one 9:16 3D Isometric Low-Poly Diorama section with kinetic word-box captions & leader-line badges."""
    if pv is None:
        raise RuntimeError("PyVista is required for 3D Diorama reel rendering")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])

    fps = cfg.FPS
    w, h = 1080, 1920
    n_frames = max(1, round(target_dur * fps))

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
        str(fps),
        "-i",
        "-",
        "-an",
        *cfg.pick_vopts(),
        str(out_mp4),
    ]

    plotter = pv.Plotter(off_screen=True, window_size=[w, h])
    plotter.set_background("#04060C", top="#020307")
    plotter.enable_anti_aliasing("ssaa")
    plotter.camera.view_angle = 50.0

    # Pre-build static merged 3D diorama meshes once before frame loop for blazing-fast 30fps rendering
    city_m = build_diorama_city_meshes(include_glowing_avenue=True, avenue_y_range=(-6.8, 6.2))
    cap_m = build_us_capitol_meshes(center=(0.0, 2.2, 0.0))
    wh_m = build_white_house_meshes(center=(-1.45, -3.8, 0.0))
    hemi_top_m = build_hemicycle_meshes(center=(0.0, 0.0, 1.55), highlight_fraction=0.667, scale=0.88)
    hemi_bot_m = build_hemicycle_meshes(center=(0.0, 0.0, -1.75), highlight_fraction=0.667, scale=0.88)
    hemi_senate_m = build_hemicycle_meshes(center=(0.0, 0.0, -0.55), highlight_fraction=0.67, scale=0.95)
    oval_inbox_m = build_oval_office_and_jets_meshes(mode="inbox", progress=0.5)
    bill_capitol_m = build_bill_document_meshes(center=(-0.65, 0.15, 1.35), scale=0.62)
    bill_locked_m = build_bill_document_meshes(center=(0.0, -0.20, 1.25), scale=0.72)
    padlock_m = build_padlock_and_chains_meshes(center=(0.06, -0.44, 0.98), scale=0.72)

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    last_raw_3d: np.ndarray | None = None
    last_callouts: list[dict[str, Any]] = []
    last_prop_labels: list[dict[str, Any]] = []

    try:
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            need_3d_update = (f_idx % 2 == 0) or (last_raw_3d is None) or (f_idx == n_frames - 1)

            center_stat: dict[str, Any] | None = None
            hl_words: Sequence[str] = ()

            if sec.index == 1:
                hl_words = ("democrats", "won", "house", "senate", "first", "congress", "other", "stop")
                if p < 0.48:
                    # Sub-scene 1A: Wide isometric US Capitol with Senate [R] & House [D] light beacons (frame_001)
                    sp = p / 0.48
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        _add_capitol_to_plotter(plotter, cap_m, show_beacons=True)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (3.4 - 1.6 * sp, -9.2 + 0.6 * sp, 4.4 + 0.3 * sp)
                        plotter.camera.focal_point = (0.0, 1.2, 0.85)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        t_sen = _world_to_pixel(plotter, (-1.98, 2.15, 1.05), w, h)
                        t_hou = _world_to_pixel(plotter, (1.98, 2.15, 1.05), w, h)
                        last_callouts = [
                            {"badge_xy": (max(210, t_sen[0] + 45), max(540, t_sen[1] - 290)), "target_xy": t_sen, "text": "SENATE", "party": "R", "theme": "gold"},
                            {"badge_xy": (min(860, t_hou[0] - 45), max(580, t_hou[1] - 290)), "target_xy": t_hou, "text": "HOUSE", "party": "D", "theme": "gold"},
                        ]
                        last_prop_labels = []
                else:
                    # Sub-scene 1B: High aerial isometric view connecting White House (PRESIDENT [R]) & Capitol (CONGRESS [D]) (frame_002)
                    sp = (p - 0.48) / 0.52
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        _add_capitol_to_plotter(plotter, cap_m, show_beacons=False)
                        _add_white_house_to_plotter(plotter, wh_m, show_flag=False)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (6.8 - 1.0 * sp, 6.2 - 1.4 * sp, 11.2 + 0.6 * sp)
                        plotter.camera.focal_point = (-0.5, -0.8, 0.2)
                        plotter.camera.up = (-0.35, -0.85, 0.35)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        t_wh = _world_to_pixel(plotter, (-1.45, -3.8, 1.05), w, h)
                        t_cap = _world_to_pixel(plotter, (0.0, 2.2, 2.65), w, h)
                        last_callouts = [
                            {"badge_xy": (min(780, max(320, t_wh[0] + 90)), max(95, t_wh[1] - 165)), "target_xy": t_wh, "text": "PRESIDENT", "party": "R", "theme": "gold"},
                            {"badge_xy": (min(880, max(320, t_cap[0] + 60)), max(850, t_cap[1] - 190)), "target_xy": t_cap, "text": "CONGRESS", "party": "D", "theme": "gold"},
                        ]
                        last_prop_labels = []

            elif sec.index == 2:
                hl_words = ("bill", "pass", "chambers", "desk", "democrats", "funding", "budget", "judges", "cabinet", "house", "committees", "subpoena")
                if p < 0.34:
                    # Sub-scene 2A: Floating 3D "CONGRESS / A BILL" document in front of Capitol (frame_003)
                    sp = p / 0.34
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        _add_capitol_to_plotter(plotter, cap_m, show_beacons=False)
                        plotter.add_mesh(bill_capitol_m["gold_frame"], color="#EAB308", ambient=0.85)
                        plotter.add_mesh(bill_capitol_m["paper"], color="#F5F5F0", ambient=0.75)
                        plotter.add_mesh(bill_capitol_m["text_lines"], color="#27272A")
                        plotter.add_mesh(bill_capitol_m["wax_seal"], color="#CA8A04", pbr=True, metallic=0.7, roughness=0.25)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (-1.6 + 0.5 * sp, -5.8, 2.55)
                        plotter.camera.focal_point = (-0.15, 1.6, 1.05)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        b_xy = _world_to_pixel(plotter, (-0.65, 0.15, 1.48), w, h)
                        last_prop_labels = [{"kind": "bill", "xy": b_xy}]
                        last_callouts = []
                elif p < 0.62:
                    # Sub-scene 2B: Oval Office desk with empty "INBOX" tray at night (frame_004)
                    sp = (p - 0.34) / 0.28
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        plotter.add_mesh(oval_inbox_m["desk"], color="#2E160E", pbr=True, metallic=0.1, roughness=0.45)
                        plotter.add_mesh(oval_inbox_m["blotter"], color="#0F291E", pbr=True, metallic=0.05, roughness=0.6)
                        plotter.add_mesh(oval_inbox_m["window_sky"], color="#081230", ambient=0.8)
                        plotter.add_mesh(oval_inbox_m["win_mullions"], color="#CBD5E1")
                        plotter.add_mesh(oval_inbox_m["drapes"], color="#A16207", roughness=0.6)
                        plotter.add_mesh(oval_inbox_m["tray_wood"], color="#3E1C10", pbr=True, metallic=0.15, roughness=0.35)
                        plotter.add_mesh(oval_inbox_m["brass_plate"], color="#D4AF37", ambient=0.85)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (0.25 - 0.5 * sp, -5.85, 2.25)
                        plotter.camera.focal_point = (0.0, 0.2, 0.55)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        inb_xy = _world_to_pixel(plotter, (-0.05, -0.68, 0.18), w, h)
                        last_prop_labels = [{"kind": "inbox", "xy": inb_xy}]
                        last_callouts = []
                else:
                    # Sub-scene 2C: 3D Capsule Official walking with briefcase & House Committee bench (frame_005 & frame_006)
                    sp = (p - 0.62) / 0.38
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        _add_capitol_to_plotter(plotter, cap_m, show_beacons=False)
                        char_y = -2.2 + 2.0 * sp
                        char_m = build_capsule_character_meshes(pos=(-0.12, char_y, 0.02), walk_phase=sp * 3.0)
                        plotter.add_mesh(char_m["suit"], color="#0F172A", pbr=True, metallic=0.35, roughness=0.25)
                        plotter.add_mesh(char_m["skin"], color="#FDBA74", smooth_shading=True)
                        plotter.add_mesh(char_m["hair"], color="#18181B", smooth_shading=True)
                        plotter.add_mesh(char_m["briefcase"], color="#3E1F14", pbr=True, metallic=0.2, roughness=0.4)
                        plotter.add_mesh(char_m["gold_handle"], color="#FACC15", pbr=True, metallic=0.8, roughness=0.2)
                        # Semicircular House Committee Bench in front of Capitol right wing
                        th_b = np.linspace(math.radians(-40), math.radians(140), 32)
                        bench_pts = np.column_stack([1.15 + 0.68 * np.cos(th_b), 0.72 + 0.68 * np.sin(th_b), np.full_like(th_b, 0.25)])
                        plotter.add_mesh(pv.Spline(bench_pts, 32).tube(radius=0.14), color="#2E150B", pbr=True, metallic=0.2, roughness=0.35)
                        plotter.add_mesh(pv.Spline(bench_pts + [0, 0, 0.09], 32).tube(radius=0.11), color="#E2E8F0", ambient=0.8)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (-3.8 + 2.2 * sp, -6.4 + 1.2 * sp, 3.65)
                        plotter.camera.focal_point = (0.45 * sp, -0.8 + 1.6 * sp, 0.65)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        t_bench = _world_to_pixel(plotter, (1.15, 0.72, 0.35), w, h)
                        last_prop_labels = []
                        if sp > 0.42:
                            last_callouts = [
                                {"badge_xy": (min(760, max(320, t_bench[0] - 20)), max(560, t_bench[1] - 220)), "target_xy": t_bench, "text": "HOUSE COMMITTEE", "party": "D", "theme": "gold"},
                            ]
                        else:
                            last_callouts = []

            elif sec.index == 3:
                hl_words = ("powerless", "veto", "two-thirds", "chambers", "executive", "orders", "military", "sixty-seven", "senators")
                if p < 0.25:
                    # Sub-scene 3A: White House South Portico & waving US Flag with ~~POWERLESS?~~ badge (frame_007)
                    sp = p / 0.25
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        _add_white_house_to_plotter(plotter, wh_m, show_flag=True)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (-1.45 + 0.35 * sp, -9.8, 2.15)
                        plotter.camera.focal_point = (-1.45, -3.8, 1.05)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        t_flag = _world_to_pixel(plotter, (-1.45, -4.0, 1.65), w, h)
                        last_callouts = [
                            {"badge_xy": (t_flag[0], max(430, t_flag[1] - 185)), "target_xy": t_flag, "text": "POWERLESS?", "party": None, "theme": "gold", "strikethrough": True},
                        ]
                        last_prop_labels = []
                elif p < 0.54:
                    # Sub-scene 3B: Dual 3D Hemicycle Chambers with "2/3" supermajority threshold (frame_008)
                    sp = (p - 0.25) / 0.29
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        for hm in (hemi_top_m, hemi_bot_m):
                            plotter.add_mesh(hm["risers"], color="#1E293B", pbr=True, metallic=0.2, roughness=0.5)
                            plotter.add_mesh(hm["gold_seats"], color="#F59E0B", ambient=0.88)
                            plotter.add_mesh(hm["slate_seats"], color="#64748B", pbr=True, metallic=0.2, roughness=0.45)
                            plotter.add_mesh(hm["needle"], color="#FBBF24", ambient=0.95)
                            plotter.add_mesh(hm["podium"], color="#3B1D11", pbr=True, metallic=0.2, roughness=0.35)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (0.0, -7.8 + 0.3 * sp, 3.25)
                        plotter.camera.focal_point = (0.0, 0.8, 0.10)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        last_callouts = []
                        last_prop_labels = []
                    center_stat = {"main": "2/3", "sub": "", "y": 845}
                elif p < 0.78:
                    # Sub-scene 3C: Oval Office Executive Order desk + stamp + 2 banking 3D fighter jets (frame_009)
                    sp = (p - 0.54) / 0.24
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        eo_m = build_oval_office_and_jets_meshes(mode="exec_order", progress=sp)
                        plotter.add_mesh(eo_m["desk"], color="#2E160E", pbr=True, metallic=0.1, roughness=0.45)
                        plotter.add_mesh(eo_m["blotter"], color="#0F291E", pbr=True, metallic=0.05, roughness=0.6)
                        plotter.add_mesh(eo_m["window_sky"], color="#081230", ambient=0.8)
                        plotter.add_mesh(eo_m["win_mullions"], color="#CBD5E1")
                        plotter.add_mesh(eo_m["drapes"], color="#A16207", roughness=0.6)
                        plotter.add_mesh(eo_m["eo_paper"], color="#E7E5E0", ambient=0.75)
                        plotter.add_mesh(eo_m["stamp_dark"], color="#18181B", pbr=True, metallic=0.4, roughness=0.22)
                        plotter.add_mesh(eo_m["stamp_brass"], color="#CA8A04", pbr=True, metallic=0.75, roughness=0.2)
                        plotter.add_mesh(eo_m["stamp_red"], color="#DC2626", ambient=0.85)
                        plotter.add_mesh(eo_m["jets"], color="#1E293B", pbr=True, metallic=0.55, roughness=0.25)
                        plotter.add_mesh(eo_m["afterburners"], color="#FEF08A", ambient=0.98)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (0.15, -6.15, 2.25)
                        plotter.camera.focal_point = (0.0, 0.2, 0.55)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        eo_xy = _world_to_pixel(plotter, (-0.80, -0.25, 0.05), w, h)
                        last_prop_labels = [{"kind": "exec_order", "xy": eo_xy}]
                        last_callouts = []
                else:
                    # Sub-scene 3D: Senate Hemicycle with "67 / TO REMOVE" and "SENATE" badge (frame_010)
                    sp = (p - 0.78) / 0.22
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        plotter.add_mesh(hemi_senate_m["risers"], color="#1E293B", pbr=True, metallic=0.2, roughness=0.5)
                        plotter.add_mesh(hemi_senate_m["gold_seats"], color="#475569", pbr=True, metallic=0.2, roughness=0.45)
                        plotter.add_mesh(hemi_senate_m["slate_seats"], color="#64748B", pbr=True, metallic=0.2, roughness=0.45)
                        plotter.add_mesh(hemi_senate_m["needle"], color="#FBBF24", ambient=0.95)
                        plotter.add_mesh(hemi_senate_m["podium"], color="#3B1D11", pbr=True, metallic=0.2, roughness=0.35)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (0.0, -6.6 + 0.25 * sp, 3.45)
                        plotter.camera.focal_point = (0.0, 0.7, -0.1)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        last_prop_labels = []
                        last_callouts = [
                            {"badge_xy": (540, 1390), "target_xy": None, "text": "SENATE", "party": None, "theme": "gold"},
                        ]
                    center_stat = {"main": "67", "sub": "TO REMOVE", "y": 745}

            else:
                hl_words = ("two", "years", "nothing", "passes", "both", "sides", "deal", "guardrail", "gridlock", "below")
                if p < 0.56:
                    # Sub-scene 4A: 3D "CONGRESS / A BILL" locked by heavy brass padlock with Red/Blue keyholes & chains (frame_011)
                    sp = p / 0.56
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        plotter.add_mesh(bill_locked_m["gold_frame"], color="#EAB308", ambient=0.85)
                        plotter.add_mesh(bill_locked_m["paper"], color="#F5F5F0", ambient=0.75)
                        plotter.add_mesh(bill_locked_m["text_lines"], color="#27272A")
                        plotter.add_mesh(padlock_m["brass_body"], color="#784B12", pbr=True, metallic=0.78, roughness=0.24)
                        plotter.add_mesh(padlock_m["chrome_shackle"], color="#CBD5E1", pbr=True, metallic=0.85, roughness=0.18)
                        plotter.add_mesh(padlock_m["red_keyhole"], color="#EF4444", ambient=0.92)
                        plotter.add_mesh(padlock_m["blue_keyhole"], color="#3B82F6", ambient=0.92)
                        plotter.add_mesh(padlock_m["key_slots"], color="#09090B")
                        plotter.add_mesh(padlock_m["chains"], color="#94A3B8", pbr=True, metallic=0.8, roughness=0.25)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (3.4 - 0.8 * sp, -7.2, 4.8)
                        plotter.camera.focal_point = (0.0, -0.2, 0.85)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        b_lock_xy = _world_to_pixel(plotter, (0.0, -0.20, 1.48), w, h)
                        last_prop_labels = [{"kind": "bill", "xy": b_lock_xy}]
                        last_callouts = []
                else:
                    # Sub-scene 4B: Guardrail vs Gridlock road barriers across nighttime city avenue (frame_012)
                    sp = (p - 0.56) / 0.44
                    if need_3d_update:
                        plotter.clear_actors()
                        _add_studio_lights(plotter)
                        _add_diorama_city_to_plotter(plotter, city_m)
                        rails = _merge_meshes([
                            pv.Box(bounds=(-2.8, 2.8, -0.58, -0.50, 0.22, 0.30)),
                            pv.Box(bounds=(-2.8, 2.8, 0.50, 0.58, 0.22, 0.30)),
                        ])
                        boards_red = _merge_meshes([
                            pv.Box(bounds=(bx - 0.52, bx + 0.52, -0.05, 0.05, 0.22, 1.18))
                            for bx in (-1.85, 0.0, 1.85)
                        ])
                        boards_cream = _merge_meshes([
                            pv.Box(bounds=(bx - 0.45, bx + 0.45, -0.06, 0.06, 0.28, 1.12))
                            for bx in (-1.85, 0.0, 1.85)
                        ])
                        plotter.add_mesh(rails, color="#FACC15", ambient=0.92)
                        plotter.add_mesh(boards_red, color="#EF4444", ambient=0.88)
                        plotter.add_mesh(boards_cream, color="#E2E0D8", ambient=0.75)
                        plotter.camera.view_angle = 50.0
                        plotter.camera.position = (1.2 - 1.0 * sp, -7.8, 4.4)
                        plotter.camera.focal_point = (0.0, 0.2, 0.65)
                        plotter.camera.up = (0.0, 0.0, 1.0)
                        last_raw_3d = plotter.screenshot(return_img=True)
                        last_prop_labels = []
                        last_callouts = [
                            {"badge_xy": (330, 755), "target_xy": None, "text": "GUARDRAIL", "party": None, "theme": "gold"},
                            {"badge_xy": (745, 1285), "target_xy": None, "text": "GRIDLOCK", "party": None, "theme": "red"},
                        ]

            raw_3d = last_raw_3d
            composited = composite_diorama_reel_frame(
                raw_3d,
                sentences=sents,
                t_local=t_local,
                highlight_words=hl_words,
                callouts=last_callouts,
                center_stat=center_stat,
                prop_labels=last_prop_labels,
            )

            if proc.stdin is not None:
                proc.stdin.write(composited.tobytes())
    finally:
        plotter.close()
        if proc.stdin is not None:
            proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg reel encode failed for section {sec.stem}: {stderr_out}")

    return out_mp4


# ---------------------------------------------------------------------------
# 3. End-to-End 9:16 Reel Builder (`prompt2render reel <slug>`)
# ---------------------------------------------------------------------------

def build_reel(
    slug: str,
    *,
    title: str | None = None,
    platform: str = "both",
    seconds: float = 48.0,
    sections: int = 4,
    engine: str = "hybrid",
    voice_name: str = "am_eric",
    speed: float = 1.06,
    burn: bool = False,
    burn_captions: bool = False,
    force: bool = False,
    force_script: bool = False,
) -> dict[str, Any]:
    """Build a 30-to-60s 9:16 Vertical Reel for Instagram Reels & YouTube Shorts."""
    raw_slug = slug
    slug = cfg.slugify(raw_slug)
    cfg.set_dimensions("9:16")
    do_burn = bool(burn or burn_captions)
    do_force = bool(force or force_script)

    eng_status = available_engines()
    active_list = [k for k, v in eng_status.items() if v.get("available")]
    cfg.say(f"[reel] Active 9:16 Visualization Engines: {', '.join(active_list)}")

    # 1. Scaffold or load 9:16 script.md
    proj_dir = scaffold_reel_project(
        slug,
        title=title,
        seconds=seconds,
        sections=sections,
        voice_name=voice_name,
        force=do_force,
    )
    script = project.parse_script(proj_dir / "script.md")
    cfg.set_dimensions("9:16")

    # 2. Synthesize voice & word-level alignment
    eff_voice = voice_name
    if voice_name == "am_eric" and isinstance(script.meta, dict) and script.meta.get("voice"):
        eff_voice = str(script.meta.get("voice"))
    eff_speed = speed
    if speed == 1.06 and isinstance(script.meta, dict) and script.meta.get("speed"):
        eff_speed = float(script.meta.get("speed"))
    v_args = type(
        "VoiceArgs",
        (),
        {
            "backend": "kokoro",
            "voice": eff_voice,
            "speed": eff_speed,
            "lufs": cfg.LUFS,
            "audio_profile": "tts",
            "pause_sentence": 220,
            "pause_paragraph": 400,
        },
    )()
    voice.build(proj_dir, script, voice.settings(v_args, script=script), force=do_force)
    align.align(proj_dir, script, force=do_force)

    amap = voice.audio_map(proj_dir)
    total_dur = float(amap.get("duration", 0.0))
    if not total_dur:
        total_dur = sum(float(amap["sections"][s.stem]["dur"]) for s in script.sections)

    cfg.say(f"[reel] Narration mastered: {total_dur:.2f}s across {len(script.sections)} beats (target 30-60s 9:16)")

    # 3. Generate Blender 4.x (`bpy`) bridge + `.stl` meshes & Three.js + Motion Canvas HTML5 twin
    blender_script = generate_blender_project_bridge(proj_dir, script.title)
    threejs_html = generate_threejs_motion_canvas_html(proj_dir, script.title)
    cfg.say(f"[reel] Connected Blender 3D script: {blender_script}")
    cfg.say(f"[reel] Connected Three.js + Motion Canvas 9:16 WebGL viewer: {threejs_html}")

    # 4. Render 9:16 3D Section Clips
    section_clips: dict[str, Path] = {}
    scenes_dir = proj_dir / "build" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    use_hybrid_pyvista = (
        engine in ("hybrid", "pyvista", "diorama", "company_ai", "multi", "blender", "threejs")
        and pv is not None
    )

    if use_hybrid_pyvista:
        is_company_ai = (engine == "company_ai") or is_company_ai_topic(slug, script)
        is_embeddings = (engine == "embeddings") or is_embeddings_topic(slug, script)
        is_tokenization = (engine == "tokenization") or is_tokenization_topic(slug, script)
        is_dam = (engine == "dam") or is_dam_topic(slug, script)
        is_diorama = (engine == "diorama") or _is_diorama_topic(slug, script)
        is_gps = any(k in slug.lower() for k in ("gps", "satellite", "trilateration", "navigation"))
        for sec in script.sections:
            sec_info = amap["sections"][sec.stem]
            sec_dur = float(sec_info["dur"])
            sec_start = float(sec_info["start"])
            sec_dir = scenes_dir / sec.stem
            sec_dir.mkdir(parents=True, exist_ok=True)
            clip_path = sec_dir / f"scene_{sec.stem}.mp4"

            if is_company_ai:
                cfg.say(
                    f"[reel] Rendering Company AI Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with 2D Dark-Mode UI Motion Graphics + 3D PyVista PBR Architecture Engine..."
                )
                render_section_company_ai_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            elif is_embeddings:
                cfg.say(
                    f"[reel] Rendering AI Embeddings Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with 2D Cyber-Dark UI Motion Graphics + 3D PyVista Vector Space Engine..."
                )
                render_section_embeddings_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            elif is_tokenization:
                cfg.say(
                    f"[reel] Rendering Tokenization Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with 3D Slicing + Subword Lego Puzzles + Transformer Conveyor Engine..."
                )
                render_section_tokenization_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            elif is_dam:
                cfg.say(
                    f"[reel] Rendering Dam Water Storage Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with 3D PyVista Hydro-Engineering Simulation & Mechanics Engine..."
                )
                render_section_dam_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            elif is_diorama:
                cfg.say(
                    f"[reel] Rendering Diorama Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with 3D Isometric Low-Poly Diorama & Kinetic Word-Box Engine..."
                )
                render_section_diorama_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            elif is_gps:
                cfg.say(
                    f"[reel] Rendering GPS Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with PyVista Clean 3D Cinematic Engine..."
                )
                render_section_gps_3d(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            else:
                cfg.say(
                    f"[reel] Rendering Beat {sec.stem} ({sec_dur:.2f}s @ 1080x1920 9:16) "
                    "with PyVista 3D PBR/FEA + Trimesh + 2D Motion Canvas..."
                )
                render_section_pyvista_motion_canvas(
                    proj_dir,
                    script,
                    sec,
                    target_dur=sec_dur,
                    global_start=sec_start,
                    total_video_dur=total_dur,
                    out_mp4=clip_path,
                )
            section_clips[sec.stem] = clip_path
    else:
        from . import scenes
        os.environ["P2R_RENDERER"] = "manim"
        os.environ["P2R_MANIM"] = "1"
        scenes.generate_all(proj_dir, script, jobs=1)
        section_clips = scenes.render_manim_parallel(proj_dir, script)

    # 5. Assemble & Mux Master 9:16 Video (`out/final.mp4`)
    final_mp4 = finish.finish_manim(proj_dir, script, section_clips, burn=do_burn)

    # 6. Export Platform-Specific Deliverables (Instagram Reels & YouTube Shorts)
    out_dir = proj_dir / "out"
    ig_mp4 = out_dir / "instagram_reel.mp4"
    yt_mp4 = out_dir / "youtube_short.mp4"

    platform_norm = platform.lower().strip()
    if platform_norm in ("both", "instagram", "ig", "reels"):
        shutil.copy2(final_mp4, ig_mp4)
        cfg.say(f"[reel] Exported Instagram Reel (9:16, 1080x1920): {ig_mp4}")
    if platform_norm in ("both", "youtube", "yt", "shorts"):
        shutil.copy2(final_mp4, yt_mp4)
        cfg.say(f"[reel] Exported YouTube Short (9:16, 1080x1920): {yt_mp4}")

    # Copy to Final Results directory with a clean Reel name
    final_results_dir = cfg.ROOT / "Final Results"
    if final_results_dir.is_dir():
        clean_reel_path = final_results_dir / f"{slug.replace('-', '_')}_9x16_Reel.mp4"
        try:
            shutil.copy2(final_mp4, clean_reel_path)
            cfg.say(f"[reel] Published to Final Results: {clean_reel_path}")
        except Exception:
            pass

    # 7. Write Upload Packet & Run Quality Gates
    publish.build_packet(proj_dir, script)
    qc_code = qc.check(proj_dir, script, strict=False)

    return {
        "slug": slug,
        "project_dir": proj_dir,
        "final_mp4": final_mp4,
        "instagram_reel": ig_mp4 if ig_mp4.exists() else None,
        "youtube_short": yt_mp4 if yt_mp4.exists() else None,
        "blender_script": blender_script,
        "threejs_html": threejs_html,
        "duration_s": total_dur,
        "qc_code": qc_code,
        "qc_exit_code": qc_code,
    }
