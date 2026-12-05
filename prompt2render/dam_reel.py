"""Enhanced 2D + 3D Hybrid Renderer for "How Water Is Stored in a Dam" Reel (9:16 Vertical Video).

Engineered for viral retention on Instagram Reels and YouTube Shorts (< 60s target):
  - 1080x1920 Full-Bleed Dark Luxury Hydro-Engineering Canvas (#0B0F19 -> #111827)
  - Frame-accurate audio synchronization using Kokoro neural TTS & Whisper word alignment
  - 3D PyVista PBR Physical Simulation & Structural Mechanics:
      Beat 1: The Pressure Monster (Reservoir Depth vs Hydrostatic Pressure Vectors P = ρ g h)
      Beat 2: The Triangular Wedge (Concrete Gravity Dam, Deadweight Equilibrium & Middle-Third Kern)
      Beat 3: The Curved Arch Dam (Convex Arch Geometry & Compressive Thrust into Canyon Abutments)
      Beat 4: Reservoir Stratification (Dead Storage Silt Trap vs Active Live Storage Pool)
      Beat 5: Penstocks & Power (Underwater Intake, High-Velocity Penstock Conduit & Spinning Hydro Turbine)
      Beat 6: The Overflow Spillway (Ogee Crest, Radial Gates, Flip-Bucket Ski Jump & Save/Follow CTA)
  - 2D Motion Graphics Telemetry HUD (composite_9x16_reel_frame):
      - Glowing cyan progress bar
      - Dual upper telemetry HUD cards (Invariant formula + Live engineering readout)
      - Dynamic 3D callout pills with pulsing anchor dots
      - Custom 2D motion canvas diagrams (hydrostatic triangle, kern equilibrium, arch thrust, stratification, penstock chain, ski jump)
      - High-impact safe-zone karaoke subtitles with golden/cyan keyword highlights
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import align, cfg, project
from .viz_engines import composite_9x16_reel_frame, pv

if pv is not None:
    try:
        pv.global_theme.allow_empty_mesh = True
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 1. Spoken Script & Storyboard Definition (Strictly < 60s for Shorts/Reels)
# ---------------------------------------------------------------------------

DAM_REEL_SCRIPT = """---
title: "How Water Is Stored in a Dam"
topic: "Dam Engineering, Hydrostatic Pressure, Gravity Dams, Reservoir Stratification, Penstocks, and Spillways"
audience: "science enthusiasts, engineering students, and curious minds on Instagram Reels and YouTube Shorts"
aspect: "9:16"
format: "reel"
style: "dam"
platforms: "instagram_reels, youtube_shorts"
voice: "am_eric"
speed: 1.10
renderer: "manim"
assets: false
---

## 1 - The Pressure Monster
> 3D: Concrete gravity dam wedge holding deep reservoir water, with hydrostatic pressure arrows exploding from surface needles to massive bedrock base vectors

How do massive dams hold back billions of gallons of water? As depth increases, hydrostatic pressure explodes: over twenty atmospheres crushing against the base!

## 2 - The Triangular Wedge
> 3D: Concrete gravity dam wedge cutaway showing downward weight pinning into bedrock, resisting overturning and horizontal water thrust

That's why dams are triangular wedges, thickest at the bottom. Millions of tons of concrete deadweight pin the structure directly into solid bedrock.

## 3 - The Curved Arch
> 3D: Upstream curved arch dam spanning canyon gorge, deflecting colossal reservoir loads into solid rock mountain walls in pure compression

In narrow canyons, arch dams curve upstream against the reservoir, deflecting the colossal water pressure directly into the mountain rock walls!

## 4 - Inside the Reservoir
> 3D: Stratified reservoir cutaway showing bottom 50-year silt dead storage, crystal cyan active live storage, and elevated intake tower

Reservoirs are stratified: the bottom zone traps river silt for fifty years, while pristine live storage above supplies drinking water and clean energy.

## 5 - Penstocks & Power
> 3D: Deep underwater intake gates feeding high-speed penstock pipe cutaway, spinning 3D hydro turbine runner and generator to produce megawatts

Deep intake gates feed high-pressure steel penstocks, accelerating falling water to spin hydro turbines and generate hundreds of clean megawatts.

## 6 - The Overflow Spillway
> 3D: Massive radial spillway gates opening, launching flood water into a soaring ski-jump arc that dissipates energy safely away from the dam

During floods, emergency spillway gates launch excess water in a massive ski-jump arc to dissipate energy safely. Save this reel, and follow for more!
"""


def is_dam_topic(slug: str, script: project.Script | None = None) -> bool:
    """Check if the given project slug or script matches dam/water storage themes."""
    norm = slug.lower()
    if script is not None:
        meta_style = str(script.meta.get("style", "")).lower()
        if meta_style in ("dam", "dams", "reservoir", "water_storage", "hydroelectric"):
            return True
    keywords = (
        "dam", "dams", "reservoir", "water-storage", "water_storage",
        "hydroelectric", "hydro-electric", "penstock", "spillway",
        "gravity-dam", "arch-dam", "water-is-stored",
    )
    return any(k in norm for k in keywords)


def _add_3d_floor_grid(plotter: Any, z_level: float = -1.25) -> None:
    """Add dark reference grid to PyVista scene."""
    if pv is None:
        return
    coords = np.arange(-2.8, 2.81, 0.7)
    lines, pts, idx = [], [], 0
    for c in coords:
        pts.extend([[-2.8, c, z_level], [2.8, c, z_level]])
        lines.extend([2, idx, idx + 1])
        idx += 2
        pts.extend([[c, -2.8, z_level], [c, 2.8, z_level]])
        lines.extend([2, idx, idx + 1])
        idx += 2
    mesh = pv.PolyData(np.array(pts, dtype=float), lines=np.array(lines, dtype=int))
    plotter.add_mesh(mesh, color="#1E293B", line_width=1.5, opacity=0.75)


def _setup_dam_studio_lights(plotter: Any, from_downstream: bool = False) -> None:
    """Configure cinematic 3-point studio lighting."""
    plotter.remove_all_lights()
    if from_downstream:
        key = pv.Light(position=(-5.5, 6.0, 6.5), focal_point=(0, 0, 0), color="white", intensity=1.15)
        fill = pv.Light(position=(6.0, 4.0, 3.5), focal_point=(0, 0, 0), color="#bae6fd", intensity=0.55)
        rim = pv.Light(position=(0.0, -6.0, 5.0), focal_point=(0, 0, 0), color="#fef08a", intensity=0.45)
    else:
        key = pv.Light(position=(5.5, -6.0, 6.5), focal_point=(0, 0, 0), color="white", intensity=1.15)
        fill = pv.Light(position=(-6.0, -4.0, 3.5), focal_point=(0, 0, 0), color="#bae6fd", intensity=0.55)
        rim = pv.Light(position=(0.0, 6.0, 5.0), focal_point=(0, 0, 0), color="#fef08a", intensity=0.45)
    plotter.add_light(key)
    plotter.add_light(fill)
    plotter.add_light(rim)


# ---------------------------------------------------------------------------
# 2. 3D Scene Geometry Builders (Frame-Accurately Synchronized with Audio)
# ---------------------------------------------------------------------------

def populate_3d_dam_scene(
    plotter: Any,
    sec_num: int,
    t_local: float,
    p: float,
) -> tuple[list[tuple[int, int, str, tuple[int, int, int]]], str, str, str, tuple[int, int, int], str]:
    """Populate 1080x1920 3D scene tightly synchronized with spoken audio timestamps."""
    plotter.clear_actors()
    plotter.set_background("#0B0F19", top="#111827")
    _add_3d_floor_grid(plotter, z_level=-1.25)

    # =======================================================================
    # BEAT 1: The Pressure Monster (Hydrostatic Pressure P = ρ g h)
    # =======================================================================
    if sec_num == 1:
        _setup_dam_studio_lights(plotter, from_downstream=False)
        # Bedrock foundation slab
        bedrock = pv.Box(bounds=(-1.8, 1.8, -2.4, 2.0, -1.4, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Concrete gravity dam wedge
        pts = [
            [-1.2, -0.2, -1.1], [1.2, -0.2, -1.1],
            [-1.2, 1.4, -1.1],  [1.2, 1.4, -1.1],
            [-1.2, 0.2, 0.9],   [1.2, 0.2, 0.9],
            [-1.2, -0.2, 0.9],  [1.2, -0.2, 0.9],
        ]
        faces = [4, 0, 1, 3, 2, 4, 6, 7, 5, 4, 4, 0, 6, 4, 2, 4, 1, 3, 5, 7, 4, 0, 1, 7, 6, 4, 2, 3, 5, 4]
        wedge = pv.PolyData(np.array(pts), faces=np.array(faces))
        plotter.add_mesh(wedge, color="#94A3B8", pbr=True, metallic=0.35, roughness=0.45)
        plotter.add_mesh(wedge.extract_all_edges(), color="#F8FAFC", line_width=2.5)

        # Reservoir water volume
        water = pv.Box(bounds=(-1.2, 1.2, -2.0, -0.2, -1.1, 0.75))
        plotter.add_mesh(water, color="#0284C7", opacity=0.55, pbr=True)

        # Animated water surface waves
        wave_pts = []
        for wx in np.linspace(-1.18, 1.18, 16):
            for wy in np.linspace(-1.98, -0.22, 16):
                wz = 0.75 + 0.03 * math.sin(wx * 4.0 + t_local * 3.0) + 0.02 * math.cos(wy * 4.0 + t_local * 2.0)
                wave_pts.append((wx, wy, wz))
        sgrid = pv.StructuredGrid()
        sgrid.points = np.array(wave_pts)
        sgrid.dimensions = (16, 16, 1)
        plotter.add_mesh(sgrid, color="#38BDF8", opacity=0.85, style="wireframe", line_width=2)

        # Hydrostatic pressure arrows growing with depth
        for z in [0.55, 0.2, -0.15, -0.55, -0.95]:
            depth = 0.75 - z
            arr_len = 0.25 + (depth / 1.7) * 1.35 * min(1.0, 0.5 + p * 0.6)
            col = "#00F0FF" if depth < 0.5 else ("#FBBF24" if depth < 1.1 else "#EF4444")
            for x in [-0.6, 0.6]:
                arr = pv.Arrow(start=(x, -0.2 - arr_len, z), direction=(0.0, 1.0, 0.0), scale=arr_len, tip_length=0.28, tip_radius=0.11, shaft_radius=0.04)
                plotter.add_mesh(arr, color=col, ambient=0.95)

        plotter.camera.position = (-6.5, -5.8, 3.0)
        plotter.camera.focal_point = (0.0, 0.0, -0.3)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (320, 520, "RESERVOIR WATER: P = ρgh", (0, 240, 255)),
            (760, 680, "CONCRETE WEDGE", (245, 158, 11)),
            (480, 1080, "BEDROCK: 20+ Atmospheres", (239, 68, 68)),
        ]
        formula_str = "P(h) = ρ • g • h (Hydrostatic)"
        metric_lbl = "BASE PRESSURE"
        metric_val = "1.96 MPa (20 atm)"
        metric_col = (239, 68, 68)
        mc_mode = "dam_hydrostatic"

    # =======================================================================
    # BEAT 2: The Triangular Wedge (Concrete Gravity Equilibrium)
    # =======================================================================
    elif sec_num == 2:
        _setup_dam_studio_lights(plotter, from_downstream=False)
        # Bedrock slab
        bedrock = pv.Box(bounds=(-0.5, 1.6, -2.1, 1.7, -1.4, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Cutaway concrete dam wedge exposing internal cross section at x=0
        pts = [
            [0.0, -0.2, -1.1], [1.3, -0.2, -1.1],
            [0.0, 1.4, -1.1],  [1.3, 1.4, -1.1],
            [0.0, 0.2, 0.9],   [1.3, 0.2, 0.9],
            [0.0, -0.2, 0.9],  [1.3, -0.2, 0.9],
        ]
        faces = [4, 0, 1, 3, 2, 4, 6, 7, 5, 4, 4, 0, 6, 4, 2, 4, 1, 3, 5, 7, 4, 0, 1, 7, 6, 4, 2, 3, 5, 4]
        wedge = pv.PolyData(np.array(pts), faces=np.array(faces))
        plotter.add_mesh(wedge, color="#94A3B8", pbr=True, metallic=0.35, roughness=0.45)
        plotter.add_mesh(wedge.extract_all_edges(), color="#F8FAFC", line_width=2.5)

        water = pv.Box(bounds=(0.0, 1.3, -1.8, -0.2, -1.1, 0.75))
        plotter.add_mesh(water, color="#0284C7", opacity=0.55, pbr=True)

        # Middle-third safe footprint kern
        kern = pv.Box(bounds=(-0.02, 1.32, 0.35, 0.95, -1.14, -1.08))
        plotter.add_mesh(kern, color="#10B981", ambient=1.0)

        # Downward concrete deadweight W on cutaway face
        w_sc = 1.45 * (1.0 + 0.04 * math.sin(t_local * 6.0))
        arr_w = pv.Arrow(start=(-0.01, 0.3, 0.8), direction=(0.0, 0.0, -1.0), scale=w_sc, tip_length=0.28, tip_radius=0.11, shaft_radius=0.04)
        plotter.add_mesh(arr_w, color="#F59E0B", ambient=1.0)

        # Horizontal water thrust F_w
        arr_f = pv.Arrow(start=(-0.01, -1.5, -0.45), direction=(0.0, 1.0, 0.0), scale=1.3, tip_length=0.28, tip_radius=0.11, shaft_radius=0.04)
        plotter.add_mesh(arr_f, color="#00F0FF", ambient=1.0)

        # Resultant vector R pointing safely into middle-third kern
        arr_r = pv.Arrow(start=(-0.01, 0.3, -0.45), direction=(0.0, 0.35, -0.65), scale=1.4, tip_length=0.28, tip_radius=0.11, shaft_radius=0.04)
        plotter.add_mesh(arr_r, color="#10B981", ambient=1.0)

        plotter.camera.position = (-6.2, -4.5, 2.2)
        plotter.camera.focal_point = (0.4, 0.2, -0.3)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (660, 500, "CONCRETE WEIGHT: W = 6.8M tons", (245, 158, 11)),
            (300, 840, "WATER THRUST: F_w", (0, 240, 255)),
            (600, 1040, "RESULTANT R IN MIDDLE-THIRD", (16, 185, 129)),
        ]
        formula_str = "ΣM_toe > 1.5 (FoS = 2.45)"
        metric_lbl = "CONCRETE DEADWEIGHT"
        metric_val = "6.8 Million Tons"
        metric_col = (245, 158, 11)
        mc_mode = "dam_equilibrium"

    # =======================================================================
    # BEAT 3: The Curved Arch Dam (Abutment Compressive Thrust)
    # =======================================================================
    elif sec_num == 3:
        _setup_dam_studio_lights(plotter, from_downstream=False)
        bedrock = pv.Box(bounds=(-3.2, 3.2, -2.6, 2.0, -1.4, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Smooth continuous parametric arch dam
        rads = np.linspace(2.1, 2.45, 4)
        thetas = np.linspace(-0.55, 0.55, 28)
        zs = np.linspace(-1.1, 0.95, 12)
        R_grid, TH_grid, Z_grid = np.meshgrid(rads, thetas, zs, indexing="ij")
        X = R_grid * np.sin(TH_grid)
        Y = 0.6 - R_grid * np.cos(TH_grid)
        grid = pv.StructuredGrid(X, Y, Z_grid)
        arch = grid.extract_surface(algorithm="dataset_surface")
        plotter.add_mesh(arch, color="#CBD5E1", pbr=True, metallic=0.35, roughness=0.45)
        plotter.add_mesh(arch.extract_all_edges(), color="#F8FAFC", line_width=1.5)

        th_max = 0.55
        x_edge = 2.275 * math.sin(th_max)
        y_edge = 0.6 - 2.275 * math.cos(th_max)

        # Canyon cliffs flanking left and right
        c_left = pv.Box(bounds=(-3.2, -x_edge, -1.8, 1.2, -1.1, 1.2))
        plotter.add_mesh(c_left, color="#334155", pbr=True, metallic=0.2, roughness=0.85)
        plotter.add_mesh(c_left.extract_all_edges(), color="#475569", line_width=1.5)

        c_right = pv.Box(bounds=(x_edge, 3.2, -1.8, 1.2, -1.1, 1.2))
        plotter.add_mesh(c_right, color="#334155", pbr=True, metallic=0.2, roughness=0.85)
        plotter.add_mesh(c_right.extract_all_edges(), color="#475569", line_width=1.5)

        # Upstream reservoir water behind the arch
        water = pv.Box(bounds=(-x_edge, x_edge, -2.4, -1.6, -1.1, 0.75))
        plotter.add_mesh(water, color="#0284C7", opacity=0.55, pbr=True)

        # Compressive thrust arrows plunging into mountain rock walls
        arr_l = pv.Arrow(start=(-x_edge + 0.15, y_edge, 0.0), direction=(-1.0, 0.25, 0.0), scale=1.1, tip_length=0.28, tip_radius=0.12, shaft_radius=0.045)
        arr_r = pv.Arrow(start=(x_edge - 0.15, y_edge, 0.0), direction=(1.0, 0.25, 0.0), scale=1.1, tip_length=0.28, tip_radius=0.12, shaft_radius=0.045)
        plotter.add_mesh(arr_l, color="#F59E0B", ambient=1.0)
        plotter.add_mesh(arr_r, color="#F59E0B", ambient=1.0)

        # Camera positioned down canyon gorge centerline
        plotter.camera.position = (0.0, -7.5, 3.8)
        plotter.camera.focal_point = (0.0, -0.6, -0.2)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (260, 680, "LEFT CANYON ABUTMENT", (245, 158, 11)),
            (540, 520, "UPSTREAM CONVEX ARCH", (0, 240, 255)),
            (820, 680, "RIGHT CANYON ABUTMENT", (245, 158, 11)),
        ]
        formula_str = "σ = P • R / t (Pure Compression)"
        metric_lbl = "ARCH THRUST"
        metric_val = "8.5 MPa (In Compression)"
        metric_col = (16, 185, 129)
        mc_mode = "dam_arch_thrust"

    # =======================================================================
    # BEAT 4: Reservoir Stratification (Dead vs Live Storage)
    # =======================================================================
    elif sec_num == 4:
        _setup_dam_studio_lights(plotter, from_downstream=False)
        bedrock = pv.Box(bounds=(-2.5, 2.0, -2.0, 2.0, -1.5, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Dam Wall cross section
        dam_wall = pv.Box(bounds=(0.7, 1.8, -1.8, 1.8, -1.1, 1.1))
        plotter.add_mesh(dam_wall, color="#64748B", pbr=True, metallic=0.35, roughness=0.55)
        plotter.add_mesh(dam_wall.extract_all_edges(), color="#F8FAFC", line_width=2.5)

        # 1. Dead storage silt layer (Bottom 25%)
        dead = pv.Box(bounds=(-2.4, 0.7, -1.8, 1.8, -1.1, -0.55))
        plotter.add_mesh(dead, color="#78350F", opacity=0.9, pbr=True, metallic=0.2, roughness=0.85)

        # 2. Active live storage (Middle 60%)
        live = pv.Box(bounds=(-2.4, 0.7, -1.8, 1.8, -0.55, 0.65))
        plotter.add_mesh(live, color="#06B6D4", opacity=0.5, pbr=True, metallic=0.1)

        # 3. Flood surcharge (Top 15%)
        flood = pv.Box(bounds=(-2.4, 0.7, -1.8, 1.8, 0.65, 0.95))
        plotter.add_mesh(flood, color="#38BDF8", opacity=0.35, pbr=True)

        # Elevated Intake Tower
        tower = pv.Cylinder(center=(-0.25, 0.0, -0.1), direction=(0, 0, 1), radius=0.32, height=1.6, resolution=28)
        plotter.add_mesh(tower, color="#E2E8F0", pbr=True, metallic=0.5, roughness=0.3)
        cap = pv.Cone(center=(-0.25, 0.0, 0.8), direction=(0, 0, 1), radius=0.40, height=0.3, resolution=28)
        plotter.add_mesh(cap, color="#0284C7", pbr=True, metallic=0.6)
        for gz in [-0.2, 0.1, 0.4]:
            grate = pv.Cylinder(center=(-0.25, 0.0, gz), direction=(0, 0, 1), radius=0.33, height=0.08, resolution=28)
            plotter.add_mesh(grate, color="#F59E0B", ambient=0.9)

        plotter.camera.position = (-6.2, -5.5, 3.0)
        plotter.camera.focal_point = (-0.2, 0.0, -0.3)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (360, 520, "LIVE STORAGE: Clean Water", (6, 182, 212)),
            (740, 680, "ELEVATED INTAKE TOWER", (0, 240, 255)),
            (360, 980, "DEAD STORAGE: 50-Yr Silt Trap", (245, 158, 11)),
        ]
        formula_str = "Total = Dead + Live + Flood"
        metric_lbl = "RESERVOIR CAPACITY"
        metric_val = "2.8 Billion m³"
        metric_col = (56, 189, 248)
        mc_mode = "dam_stratification"

    # =======================================================================
    # BEAT 5: Penstocks & Power (Hydroelectric Energy Generation)
    # =======================================================================
    elif sec_num == 5:
        _setup_dam_studio_lights(plotter, from_downstream=True)
        bedrock = pv.Box(bounds=(-2.0, 2.0, -1.2, 2.8, -1.4, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Dam wedge (downstream face sloping in +y direction)
        pts = [
            [-1.3, -0.4, -1.1], [1.3, -0.4, -1.1],
            [-1.3, 1.2, -1.1],  [1.3, 1.2, -1.1],
            [-1.3, 0.0, 0.95],  [1.3, 0.0, 0.95],
            [-1.3, -0.4, 0.95], [1.3, -0.4, 0.95],
        ]
        faces = [4, 0, 1, 3, 2, 4, 6, 7, 5, 4, 4, 0, 6, 4, 2, 4, 1, 3, 5, 7, 4, 0, 1, 7, 6, 4, 2, 3, 5, 4]
        wedge = pv.PolyData(np.array(pts), faces=np.array(faces))
        plotter.add_mesh(wedge, color="#94A3B8", pbr=True, metallic=0.35, roughness=0.45)
        plotter.add_mesh(wedge.extract_all_edges(), color="#F8FAFC", line_width=2.5)

        # Steel Penstock Pipe mounted along the downstream slope
        penstock = pv.Cylinder(center=(0.0, 0.6, -0.05), direction=(0.0, 1.2, -2.05), radius=0.22, height=2.45, resolution=28)
        plotter.add_mesh(penstock, color="#E2E8F0", pbr=True, metallic=0.85, roughness=0.25)
        for p_dist in np.linspace(-1.0, 1.0, 6):
            ring = pv.Cylinder(center=(0.0, 0.6 + p_dist * 0.52, -0.05 - p_dist * 0.9), direction=(0.0, 1.2, -2.05), radius=0.24, height=0.06, resolution=28)
            plotter.add_mesh(ring, color="#00F0FF", ambient=0.9)

        # Animated glowing high-speed water pulses
        for prog in np.linspace(0.1, 0.9, 8):
            fy = 0.0 + ((prog + p * 3.0) % 1.0) * 1.2
            fz = 0.9 - ((prog + p * 3.0) % 1.0) * 2.0
            plotter.add_mesh(pv.Sphere(radius=0.075, center=(0.0, fy + 0.05, fz + 0.05)), color="#38BDF8", ambient=1.0)

        # Powerhouse building at dam toe
        powerhouse = pv.Box(bounds=(-0.7, 0.7, 1.35, 2.35, -1.1, -0.35))
        plotter.add_mesh(powerhouse, color="#1E293B", pbr=True, metallic=0.6, roughness=0.35)
        plotter.add_mesh(powerhouse.extract_all_edges(), color="#F59E0B", line_width=2.5)

        # Glowing cutaway turbine chamber inside powerhouse
        runner = pv.Cylinder(center=(0.0, 1.85, -0.2), direction=(0, 0, 1), radius=0.26, height=0.32, resolution=24)
        runner.rotate_z(p * 360.0 * 3.0, inplace=True)
        plotter.add_mesh(runner, color="#F59E0B", pbr=True, metallic=0.85, roughness=0.2)
        flux = pv.Spline(np.column_stack([0.48 * np.cos(np.linspace(0, 2 * math.pi, 24)), 1.85 + 0.48 * np.sin(np.linspace(0, 2 * math.pi, 24)), np.full(24, 0.0)]), 24).tube(radius=0.025)
        plotter.add_mesh(flux, color="#00F0FF", ambient=1.0)

        plotter.camera.position = (2.8, 6.8, 2.8)
        plotter.camera.focal_point = (0.0, 0.8, -0.3)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (340, 580, "STEEL PENSTOCK (40 m/s)", (56, 189, 248)),
            (700, 960, "SPINNING FRANCIS TURBINE", (245, 158, 11)),
            (540, 1040, "POWERHOUSE: 850 MW CLEAN GRID", (16, 185, 129)),
        ]
        formula_str = "Power = η • ρ • g • Q • H"
        metric_lbl = "GENERATOR OUTPUT"
        metric_val = "850 Megawatts"
        metric_col = (16, 185, 129)
        mc_mode = "dam_penstock"

    # =======================================================================
    # BEAT 6: The Overflow Spillway (Emergency Ski Jump & Save/Follow CTA)
    # =======================================================================
    else:
        _setup_dam_studio_lights(plotter, from_downstream=False)
        bedrock = pv.Box(bounds=(-2.2, 2.2, -1.8, 3.8, -1.4, -1.1))
        plotter.add_mesh(bedrock, color="#1E293B", pbr=True, metallic=0.1, roughness=0.9)

        # Dam crest & piers
        crest = pv.Box(bounds=(-1.2, 1.2, -0.4, 0.4, -1.1, 0.95))
        plotter.add_mesh(crest, color="#64748B", pbr=True, metallic=0.35, roughness=0.55)
        plotter.add_mesh(crest.extract_all_edges(), color="#F8FAFC", line_width=2.0)

        # Spillway chute
        chute = pv.Box(bounds=(-0.45, 0.45, 0.4, 1.5, -1.0, 0.55))
        plotter.add_mesh(chute, color="#94A3B8", pbr=True, metallic=0.35, roughness=0.45)

        # Flip-bucket deflector lip
        lip = pv.Cylinder(center=(0.0, 1.5, -0.85), direction=(1, 0, 0), radius=0.28, height=0.95, resolution=28)
        plotter.add_mesh(lip, color="#475569", pbr=True, metallic=0.5)

        # Radial Tainter Gate (lifted open)
        gate = pv.Box(bounds=(-0.42, 0.42, 0.35, 0.42, 0.7, 1.3))
        plotter.add_mesh(gate, color="#DC2626", pbr=True, metallic=0.7)
        arm_l = pv.Line((-0.42, 0.4, 1.0), (-0.42, -0.1, 0.6)).tube(radius=0.035)
        arm_r = pv.Line((0.42, 0.4, 1.0), (0.42, -0.1, 0.6)).tube(radius=0.035)
        plotter.add_mesh(arm_l, color="#F59E0B", ambient=1.0)
        plotter.add_mesh(arm_r, color="#F59E0B", ambient=1.0)

        # Parabolic ski-jump water jet launched into air
        arc_pts = []
        for step in range(28):
            pr = step / 27.0
            ay = 1.5 + pr * 1.9
            az = -0.85 + 1.9 * math.sin(pr * math.pi) - pr * 0.35
            arc_pts.append((0.0, ay, az))
        jet = pv.Spline(np.array(arc_pts), 32).tube(radius=0.18)
        plotter.add_mesh(jet, color="#38BDF8", opacity=0.8, pbr=True, metallic=0.15, roughness=0.1)

        # Foam and spray droplets
        for i in range(24):
            pr = 0.3 + (i / 23.0) * 0.7
            dy = 1.5 + pr * 1.9 + 0.12 * math.sin(i * 1.8 + t_local * 4.0)
            dz = -0.85 + 1.9 * math.sin(pr * math.pi) + 0.12 * math.cos(i * 1.8 + t_local * 4.0)
            dx = 0.12 * math.sin(i * 2.5)
            plotter.add_mesh(pv.Sphere(radius=0.045, center=(dx, dy, dz)), color="#FFFFFF", ambient=1.0)

        plotter.camera.position = (-7.0, -4.2, 3.0)
        plotter.camera.focal_point = (0.0, 1.0, -0.2)
        plotter.camera.up = (0.0, 0.0, 1.0)

        callouts = [
            (340, 520, "RADIAL TAINTER GATES OPEN", (239, 68, 68)),
            (680, 720, "FLIP-BUCKET SKI JUMP", (0, 240, 255)),
            (540, 1060, "MID-AIR KINETIC DISSIPATION", (16, 185, 129)),
        ]
        formula_str = "v_jet = √(2gh) = 38 m/s"
        metric_lbl = "FLOOD DISCHARGE"
        metric_val = "4,500 m³/s (Dissipated)"
        metric_col = (251, 191, 36)
        mc_mode = "dam_spillway"

    return callouts, formula_str, metric_lbl, metric_val, metric_col, mc_mode


# ---------------------------------------------------------------------------
# 3. Section Video Pipeline (FFmpeg Raw Video Pipe + PyVista Offscreen)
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


def render_section_dam_3d(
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
        raise RuntimeError("PyVista is required for dam 3D reel rendering")

    w, h = 1080, 1920
    fps = cfg.FPS
    n_frames = max(1, int(round(target_dur * fps)))
    total_secs = len(script.sections)

    align_data = align.load(proj_dir, sec.stem)
    sents = align_data.get("sentences", [])
    sec_num = sec.index

    hl_words_map = {
        1: ["hydrostatic", "pressure", "twenty", "atmospheres", "physics", "base", "gallons"],
        2: ["triangular", "wedges", "gravity", "deadweight", "bedrock", "equilibrium", "concrete"],
        3: ["arch", "compression", "canyon", "walls", "curve", "thrust", "mountain"],
        4: ["dead", "storage", "silt", "sediment", "live", "drinking", "intake", "clean"],
        5: ["penstocks", "kinetic", "turbines", "megawatts", "electricity", "energy", "power"],
        6: ["spillway", "ski-jump", "dissipate", "floods", "save", "follow", "energy"],
    }
    hl_words = hl_words_map.get(sec_num, ["water", "dam", "pressure"])

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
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

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    last_raw_3d: np.ndarray | None = None
    callouts: list[tuple[int, int, str, tuple[int, int, int]]] = []
    formula_str = ""
    metric_lbl = ""
    metric_val = ""
    metric_col = (0, 240, 255)
    mc_mode = "load_path"

    try:
        for f_idx in range(n_frames):
            t_local = f_idx / float(fps)
            p = f_idx / float(max(1, n_frames - 1))
            t_global = global_start + t_local
            global_prog = t_global / max(1.0, total_video_dur)

            caption_str = _sentence_at_time(sents, t_local)
            need_3d_update = (f_idx % 3 == 0) or (last_raw_3d is None) or (f_idx == n_frames - 1)

            if need_3d_update:
                callouts, formula_str, metric_lbl, metric_val, metric_col, mc_mode = populate_3d_dam_scene(plotter, sec_num, t_local, p)
                shot = plotter.screenshot(return_img=True)
                if shot is not None and shot.shape[:2] == (h, w):
                    last_raw_3d = shot
                elif last_raw_3d is None:
                    last_raw_3d = np.zeros((h, w, 3), dtype=np.uint8)

            composited = composite_9x16_reel_frame(
                last_raw_3d if last_raw_3d is not None else np.zeros((h, w, 3), dtype=np.uint8),
                section_index=sec_num,
                total_sections=total_secs,
                reel_title="HOW WATER IS STORED IN A DAM",
                section_title=f"{sec_num}. {sec.title}",
                badge_tag="PYVISTA 3D HYDRO-MECHANICS",
                formula_text=formula_str,
                metric_label=metric_lbl,
                metric_value=metric_val,
                metric_color=metric_col,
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
        if proc.stdin is not None:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()
        try:
            plotter.close()
        except Exception:
            pass

    return out_mp4
