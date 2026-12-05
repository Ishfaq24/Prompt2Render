"""Universal 3D Mobject & External Mesh Library for Prompt2Render.

Connects external 3D geometry libraries (`trimesh`, `scipy`, `networkx`) with
Manim's `ThreeDScene` (both Cairo and OpenGL hardware-accelerated backends)
to synthesize broadcast-grade 3D animations across:
  1. External 3D Meshes (.obj, .stl, .ply, .glb, .gltf) & Trimesh Primitives
  2. Computer Science & AI (LossSurfaceMobject3D, TensorCubeMobject3D, GraphNetwork3DMobject)
  3. Science, Biology & Medicine (MoleculeMobject3D, DNAHelixMobject3D, AnatomicalOrganMobject3D, VectorField3DMobject)
  4. Mathematics & Topology (ParametricSurfaceMobject3D, PolyhedronMobject3D)
  5. Cinematic 3D Tech Explainers (IsometricStage3D, FixedHUD2D)
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Callable, Sequence

try:
    import numpy as np
except ImportError:
    np = None  # type: ignore

try:
    import trimesh
except ImportError:
    trimesh = None  # type: ignore

try:
    from manim import (
        BLUE,
        BLUE_B,
        BLUE_C,
        BLUE_D,
         BLUE_E,
        DEGREES,
        DOWN,
         GOLD,
        GRAY,
        GREEN,
        GREEN_B,
        LEFT,
        MAROON_B,
        ORANGE,
        ORIGIN,
        PI,
        PURPLE,
        PURPLE_B,
        RED,
        RED_B,
        RIGHT,
        TAU,
        TEAL,
        TEAL_B,
        UP,
        WHITE,
        YELLOW,
        AnimationGroup,
        ArcBetweenPoints,
        Arrow3D,
        Circle,
        Create,
        Cube,
        Cylinder,
        Dot3D,
        FadeIn,
        FadeOut,
        Indicate,
        Line,
        Line3D,
        MoveAlongPath,
        ParametricFunction,
        Polygon,
        RoundedRectangle,
        Sphere,
        Succession,
        Surface,
        Text,
        ThreeDAxes,
        VGroup,
        VMobject,
        rate_functions,
    )
except ImportError:
    VGroup = object  # type: ignore
    VMobject = object  # type: ignore
    DEGREES = math.pi / 180.0
    PI = math.pi
    TAU = 2.0 * math.pi
    ORIGIN = (0.0, 0.0, 0.0)
    UP = (0.0, 1.0, 0.0)
    DOWN = (0.0, -1.0, 0.0)
    LEFT = (-1.0, 0.0, 0.0)
    RIGHT = (1.0, 0.0, 0.0)
    WHITE = "#FFFFFF"
    GRAY = "#888888"
    BLUE = "#58C4DD"
    BLUE_B = "#9CDCEB"
    BLUE_C = "#58C4DD"
    BLUE_D = "#29ABCA"
    BLUE_E = "#1C758A"
    TEAL = "#5CD0B3"
    TEAL_B = "#76DDC0"
    GREEN = "#83C167"
    GREEN_B = "#A6CF8C"
    YELLOW = "#FFFF00"
    GOLD = "#F0AC5F"
    ORANGE = "#FF862F"
    RED = "#FC6255"
    RED_B = "#FF8080"
    PURPLE = "#9A72AC"
    PURPLE_B = "#B189C6"
    MAROON_B = "#EC92AB"


# ---------------------------------------------------------------------------
# Color & Shading Utilities for 3D Meshes
# ---------------------------------------------------------------------------

def _hex_to_rgb(hex_color: Any) -> tuple[float, float, float]:
    """Convert a hex color string or Manim color to normalized (r, g, b) floats."""
    s = str(hex_color).strip()
    if hasattr(hex_color, "to_hex"):
        s = hex_color.to_hex()
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return (0.35, 0.77, 0.87)
    try:
        return (
            int(s[0:2], 16) / 255.0,
            int(s[2:4], 16) / 255.0,
            int(s[4:6], 16) / 255.0,
        )
    except ValueError:
        return (0.35, 0.77, 0.87)


def _rgb_to_hex(rgb: tuple[float, float, float]) -> str:
    r = max(0, min(255, int(round(rgb[0] * 255))))
    g = max(0, min(255, int(round(rgb[1] * 255))))
    b = max(0, min(255, int(round(rgb[2] * 255))))
    return f"#{r:02x}{g:02x}{b:02x}"


def _shade_color(
    base_hex: Any,
    normal: Sequence[float],
    light_dir: tuple[float, float, float] = (0.45, -0.55, 0.70),
    ambient: float = 0.38,
) -> str:
    """Compute Lambertian directional + rim shading for a 3D face normal."""
    r, g, b = _hex_to_rgb(base_hex)
    nx, ny, nz = float(normal[0]), float(normal[1]), float(normal[2])
    norm = math.sqrt(nx * nx + ny * ny + nz * nz)
    if norm > 1e-8:
        nx, ny, nz = nx / norm, ny / norm, nz / norm
    lx, ly, lz = light_dir
    lnorm = math.sqrt(lx * lx + ly * ly + lz * lz) or 1.0
    lx, ly, lz = lx / lnorm, ly / lnorm, lz / lnorm

    dot = max(0.0, nx * lx + ny * ly + nz * lz)
    intensity = min(1.25, ambient + (1.0 - ambient) * dot + 0.15 * abs(nz))
    return _rgb_to_hex((r * intensity, g * intensity, b * intensity))


# ---------------------------------------------------------------------------
# 1. External 3D Mesh Loader & Procedural Solid Engine (Trimesh-backed)
# ---------------------------------------------------------------------------

def _build_procedural_trimesh(preset: str) -> Any:
    """Build a trimesh.Trimesh object from a named geometric preset."""
    if trimesh is None:
        return None
    p = preset.lower().strip()
    if p in ("icosphere", "sphere"):
        return trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    if p == "torus":
        return trimesh.creation.torus(major_radius=1.0, minor_radius=0.35, major_sections=20, minor_sections=12)
    if p == "capsule":
        return trimesh.creation.capsule(height=1.4, radius=0.5, count=[12, 12])
    if p == "cylinder":
        return trimesh.creation.cylinder(radius=0.7, height=1.6, sections=20)
    if p in ("box", "cube"):
        return trimesh.creation.box(extents=(1.4, 1.4, 1.4))
    if p == "cone":
        return trimesh.creation.cone(radius=0.8, height=1.6, sections=20)
    if p == "tetrahedron":
        # 4 vertices of regular tetrahedron
        v = np.array([
            [1, 1, 1],
            [1, -1, -1],
            [-1, 1, -1],
            [-1, -1, 1],
        ], dtype=float)
        f = np.array([[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]])
        return trimesh.Trimesh(vertices=v, faces=f)
    if p == "octahedron":
        v = np.array([
            [1, 0, 0], [-1, 0, 0],
            [0, 1, 0], [0, -1, 0],
            [0, 0, 1], [0, 0, -1],
        ], dtype=float)
        f = np.array([
            [0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4],
            [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5],
        ])
        return trimesh.Trimesh(vertices=v, faces=f)
    if p == "icosahedron":
        return trimesh.creation.icosahedron()
    if p == "dodecahedron":
        # Dual of icosahedron
        ico = trimesh.creation.icosahedron()
        centers = ico.triangles_center
        from scipy.spatial import ConvexHull
        hull = ConvexHull(centers)
        return trimesh.Trimesh(vertices=centers, faces=hull.simplices)
    return trimesh.creation.icosphere(subdivisions=2, radius=1.0)


class ExternalMeshMobject3D(VGroup):
    """Load and render any external 3D mesh (.obj, .stl, .ply, .glb) or Trimesh preset in Manim.

    Features:
      - Automatic bounding-box centering and scale normalization
      - Lambertian 3D face normal shading for crisp volumetric appearance
      - Face budget decimation (`max_faces`) so complex meshes render fast
      - Supports both solid shaded and glowing wireframe modes
    """

    def __init__(
        self,
        mesh_or_path: Any = "icosphere",
        *,
        scale: float = 1.6,
        color: Any = BLUE_C,
        fill_opacity: float = 0.88,
        stroke_color: Any = WHITE,
        stroke_width: float = 0.6,
        stroke_opacity: float = 0.35,
        wireframe: bool = False,
        max_faces: int = 320,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        if np is None:
            raise RuntimeError("numpy is required for ExternalMeshMobject3D")

        mesh_obj = None
        if trimesh is not None:
            if hasattr(mesh_or_path, "vertices") and hasattr(mesh_or_path, "faces"):
                mesh_obj = mesh_or_path
            elif isinstance(mesh_or_path, (str, Path)):
                cand = Path(str(mesh_or_path))
                if cand.is_file():
                    loaded = trimesh.load(str(cand), force="mesh")
                    mesh_obj = loaded
                else:
                    mesh_obj = _build_procedural_trimesh(str(mesh_or_path))

        if mesh_obj is None or len(getattr(mesh_obj, "faces", [])) == 0:
            # Fallback to Manim Sphere if trimesh unavailable
            fallback = Sphere(radius=scale * 0.75, resolution=(14, 14))
            fallback.set_color(color)
            fallback.set_opacity(0.0 if wireframe else fill_opacity)
            self.add(fallback)
            return

        verts = np.array(mesh_obj.vertices, dtype=float)
        faces = np.array(mesh_obj.faces, dtype=int)

        # Center and normalize extent
        centroid = verts.mean(axis=0)
        verts = verts - centroid
        max_extent = np.max(np.linalg.norm(verts, axis=1))
        if max_extent > 1e-8:
            verts = verts * (scale / max_extent)

        # Subsample faces if mesh exceeds max_faces budget
        if len(faces) > max_faces:
            step = max(1, len(faces) // max_faces)
            faces = faces[::step][:max_faces]

        # Compute face normals and sort back-to-front along camera view vector
        triangles = verts[faces]  # (F, 3, 3)
        v1 = triangles[:, 1] - triangles[:, 0]
        v2 = triangles[:, 2] - triangles[:, 0]
        normals = np.cross(v1, v2)
        centers = triangles.mean(axis=1)

        # Camera default view direction in Manim ThreeDScene (phi=75, theta=-45)
        cam_dir = np.array([0.68, -0.68, 0.26])
        depths = centers @ cam_dir
        order = np.argsort(depths)

        eff_fill = 0.0 if wireframe else fill_opacity
        eff_stroke_w = 1.6 if wireframe else stroke_width
        eff_stroke_op = 0.85 if wireframe else stroke_opacity
        eff_stroke_col = color if wireframe else stroke_color

        for idx in order:
            tri = triangles[idx]
            norm = normals[idx]
            face_col = _shade_color(color, norm)
            poly = Polygon(
                tri[0],
                tri[1],
                tri[2],
                fill_color=face_col,
                fill_opacity=eff_fill,
                stroke_color=eff_stroke_col,
                stroke_width=eff_stroke_w,
                stroke_opacity=eff_stroke_op,
            )
            self.add(poly)


class PolyhedronMobject3D(ExternalMeshMobject3D):
    """3D Platonic & Archimedean Solids ('tetrahedron', 'cube', 'octahedron', 'dodecahedron', 'icosahedron')."""

    def __init__(
        self,
        kind: str = "icosahedron",
        *,
        radius: float = 1.5,
        color: Any = TEAL_B,
        wireframe: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            mesh_or_path=kind,
            scale=radius,
            color=color,
            wireframe=wireframe,
            stroke_width=1.2,
            stroke_opacity=0.6,
            **kwargs,
        )


# ---------------------------------------------------------------------------
# 2. Computer Science & AI 3D Widgets
# ---------------------------------------------------------------------------

class LossSurfaceMobject3D(VGroup):
    """3D Multivariable Optimization & Loss Landscape Surface with Animated Gradient Descent.

    Presets:
      - 'bowl': Convex quadratic loss basin
      - 'saddle': Minimax saddle point surface
      - 'ripple': Non-convex loss landscape with local minima ripples
    """

    def __init__(
        self,
        preset: str = "bowl",
        *,
        func: Callable[[float, float], float] | None = None,
        u_range: tuple[float, float] = (-2.2, 2.2),
        v_range: tuple[float, float] = (-2.2, 2.2),
        resolution: tuple[int, int] = (16, 16),
        include_axes: bool = True,
        fill_opacity: float = 0.78,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.preset = preset.lower().strip()
        self.u_range = u_range
        self.v_range = v_range

        if func is not None:
            self._eval_z = func
        elif self.preset == "saddle":
            self._eval_z = lambda u, v: 0.25 * (u * u - v * v)
        elif self.preset == "ripple":
            self._eval_z = lambda u, v: 0.25 * (u * u + v * v) + 0.2 * math.cos(2.0 * u) * math.cos(2.0 * v) - 1.0
        else:
            self._eval_z = lambda u, v: 0.32 * (u * u + v * v) - 1.2

        if include_axes:
            self.axes = ThreeDAxes(
                x_range=[u_range[0] - 0.5, u_range[1] + 0.5, 1],
                y_range=[v_range[0] - 0.5, v_range[1] + 0.5, 1],
                z_range=[-2.0, 2.5, 1],
                x_length=5.5,
                y_length=5.5,
                z_length=3.6,
            ).set_color(GRAY)
            self.add(self.axes)
        else:
            self.axes = None

        self.surface = Surface(
            lambda u, v: np.array([u, v, self._eval_z(u, v)]),
            u_range=list(u_range),
            v_range=list(v_range),
            resolution=resolution,
            fill_opacity=fill_opacity,
            checkerboard_colors=[BLUE_D, TEAL_B],
            stroke_color=WHITE,
            stroke_width=0.5,
        )
        self.add(self.surface)
        self.trajectory_group = VGroup()
        self.add(self.trajectory_group)
        self.ball: Any = None

    def animate_gradient_descent(
        self,
        *,
        start_xy: tuple[float, float] = (1.8, 1.5),
        lr: float = 0.22,
        steps: int = 5,
        ball_color: Any = YELLOW,
        path_color: Any = ORANGE,
        step_run_time: float = 0.55,
    ) -> Any:
        """Build a step-by-step 3D gradient descent animation along the surface."""
        from prompt2render.symbolic_engine import trace_gradient_descent_3d

        trace = trace_gradient_descent_3d(
            self.preset, start_xy=start_xy, lr=lr, steps=steps
        )
        points = [
            np.array([pt["x"], pt["y"], self._eval_z(pt["x"], pt["y"]) + 0.12])
            for pt in trace
        ]

        self.ball = Dot3D(point=points[0], radius=0.14, color=ball_color)
        self.add(self.ball)

        anims = []
        for i in range(len(points) - 1):
            p_start = points[i]
            p_end = points[i + 1]
            seg = Line(start=p_start, end=p_end, color=path_color, stroke_width=3.5)
            self.trajectory_group.add(seg)
            anims.append(
                AnimationGroup(
                    self.ball.animate(run_time=step_run_time, rate_func=rate_functions.smooth).move_to(p_end),
                    Create(seg, run_time=step_run_time),
                )
            )
        return Succession(*anims) if anims else Indicate(self.ball)


class TensorCubeMobject3D(VGroup):
    """3D Tensor / CNN Feature Volume / Voxel Grid Mobject.

    Visualizes a 3D tensor of shape (depth, rows, cols) with individual
    addressable Cube voxels and slice-highlighting animations.
    """

    def __init__(
        self,
        shape: tuple[int, int, int] = (3, 3, 3),
        *,
        voxel_size: float = 0.38,
        gap: float = 0.08,
        colors: Sequence[Any] = (BLUE_C, TEAL_B, PURPLE_B, GOLD),
        fill_opacity: float = 0.72,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.tensor_shape = shape
        d_cnt, r_cnt, c_cnt = shape
        step = voxel_size + gap

        self._voxels: dict[tuple[int, int, int], Any] = {}
        for d in range(d_cnt):
            col = colors[d % len(colors)]
            for r in range(r_cnt):
                for c in range(c_cnt):
                    x = (c - (c_cnt - 1) / 2.0) * step
                    y = ((r_cnt - 1) / 2.0 - r) * step
                    z = (d - (d_cnt - 1) / 2.0) * step
                    vox = Cube(
                        side_length=voxel_size,
                        fill_color=col,
                        fill_opacity=fill_opacity,
                        stroke_color=WHITE,
                        stroke_width=0.8,
                    ).move_to(np.array([x, y, z]))
                    self._voxels[(d, r, c)] = vox
                    self.add(vox)

    def get_voxel(self, d: int, r: int, c: int) -> Any:
        return self._voxels[(d, r, c)]

    def get_slice(self, axis: int = 0, index: int = 0) -> VGroup:
        """Return a VGroup of all voxels in the given axis slice (0=depth, 1=row, 2=col)."""
        grp = VGroup()
        for (d, r, c), vox in self._voxels.items():
            coord = (d, r, c)[axis]
            if coord == index:
                grp.add(vox)
        return grp

    def animate_slice_scan(
        self,
        axis: int = 0,
        color: Any = YELLOW,
        run_time_per_slice: float = 0.6,
    ) -> Any:
        """Animate a sequential slice highlight across the 3D tensor volume."""
        n_slices = self.tensor_shape[axis]
        anims = []
        for idx in range(n_slices):
            sl = self.get_slice(axis=axis, index=idx)
            anims.append(
                Indicate(
                    sl,
                    color=color,
                    scale_factor=1.12,
                    run_time=run_time_per_slice,
                    rate_func=rate_functions.there_and_back,
                )
            )
        return Succession(*anims)


class GraphNetwork3DMobject(VGroup):
    """3D Force-Directed / Spherical Graph Topology Mobject.

    Uses `compute_graph_layout_3d` (NetworkX 3D spring layout) for collision-free
    3D node coordinates and supports animated signal routing across 3D edges.
    """

    def __init__(
        self,
        nodes: Sequence[Any] = (0, 1, 2, 3, 4, 5),
        edges: Sequence[tuple[Any, Any]] = ((0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (2, 5), (4, 5)),
        *,
        layout: str = "spring",
        scale: float = 2.0,
        node_radius: float = 0.16,
        node_color: Any = BLUE_C,
        edge_color: Any = GRAY,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        from prompt2render.symbolic_engine import compute_graph_layout_3d

        self.positions = compute_graph_layout_3d(nodes, edges, layout=layout, scale=scale)
        self.node_mobs: dict[Any, Any] = {}
        self.edge_mobs: dict[tuple[Any, Any], Any] = {}

        for u, v in edges:
            if u in self.positions and v in self.positions:
                p1 = np.array(self.positions[u])
                p2 = np.array(self.positions[v])
                line = Line(start=p1, end=p2, color=edge_color, stroke_width=2.0, stroke_opacity=0.65)
                self.edge_mobs[(u, v)] = line
                self.add(line)

        for n, pos in self.positions.items():
            dot = Dot3D(point=np.array(pos), radius=node_radius, color=node_color)
            self.node_mobs[n] = dot
            self.add(dot)

    def animate_signal_propagation(
        self,
        path_nodes: Sequence[Any],
        *,
        color: Any = YELLOW,
        step_run_time: float = 0.5,
    ) -> Any:
        """Flash nodes along `path_nodes` in sequence across 3D space."""
        anims = []
        for n in path_nodes:
            if n in self.node_mobs:
                anims.append(
                    Indicate(
                        self.node_mobs[n],
                        color=color,
                        scale_factor=1.6,
                        run_time=step_run_time,
                        rate_func=rate_functions.there_and_back,
                    )
                )
        return Succession(*anims) if anims else Indicate(self)


# ---------------------------------------------------------------------------
# 3. Science, Biology, Chemistry & Medicine 3D Widgets
# ---------------------------------------------------------------------------

class MoleculeMobject3D(VGroup):
    """3D Ball-and-Stick Molecular Structure Mobject.

    Presets: 'water', 'methane', 'co2', 'ammonia', 'benzene'.
    """

    def __init__(
        self,
        preset: str = "methane",
        *,
        scale: float = 1.2,
        bond_color: Any = "#B0B8C8",
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        from prompt2render.symbolic_engine import compute_molecule_geometry_3d

        geom = compute_molecule_geometry_3d(preset, scale=scale)
        self.atoms_data = geom["atoms"]
        self.bonds_data = geom["bonds"]
        self.atom_mobs: list[Any] = []
        self.bond_mobs: list[Any] = []

        # Build bonds first
        for i, j in self.bonds_data:
            p1 = np.array(self.atoms_data[i]["pos"])
            p2 = np.array(self.atoms_data[j]["pos"])
            bond = Line(start=p1, end=p2, color=bond_color, stroke_width=5.0)
            self.bond_mobs.append(bond)
            self.add(bond)

        # Build CPK atom spheres
        for atom in self.atoms_data:
            dot = Dot3D(
                point=np.array(atom["pos"]),
                radius=atom["radius"],
                color=atom["color"],
            )
            self.atom_mobs.append(dot)
            self.add(dot)

    def animate_bond_pulse(self, color: Any = YELLOW, run_time: float = 1.0) -> Any:
        """Pulse all covalent bonds and atoms to highlight molecular vibration/resonance."""
        return AnimationGroup(
            *[Indicate(b, color=color, scale_factor=1.15, run_time=run_time) for b in self.bond_mobs],
            lag_ratio=0.1,
        )


class DNAHelixMobject3D(VGroup):
    """3D Double Helix Macromolecule with Antiparallel Backbones and Base-Pair Rungs."""

    def __init__(
        self,
        *,
        turns: float = 1.8,
        base_pairs: int = 12,
        radius: float = 0.95,
        height: float = 3.8,
        strand1_color: Any = BLUE_C,
        strand2_color: Any = PURPLE_B,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        t_max = turns * TAU
        half_h = height / 2.0

        strand1 = ParametricFunction(
            lambda t: np.array([
                radius * math.cos(t),
                radius * math.sin(t),
                -half_h + (t / t_max) * height,
            ]),
            t_range=[0, t_max],
            color=strand1_color,
            stroke_width=4.0,
        )
        strand2 = ParametricFunction(
            lambda t: np.array([
                radius * math.cos(t + PI),
                radius * math.sin(t + PI),
                -half_h + (t / t_max) * height,
            ]),
            t_range=[0, t_max],
            color=strand2_color,
            stroke_width=4.0,
        )
        self.add(strand1, strand2)
        self.rungs = VGroup()

        rung_colors = [TEAL_B, GOLD, GREEN_B, RED_B]
        for i in range(base_pairs):
            frac = (i + 0.5) / base_pairs
            t = frac * t_max
            z = -half_h + frac * height
            p1 = np.array([radius * math.cos(t), radius * math.sin(t), z])
            p2 = np.array([radius * math.cos(t + PI), radius * math.sin(t + PI), z])
            mid = 0.5 * (p1 + p2)
            c1 = rung_colors[i % 4]
            c2 = rung_colors[(i + 2) % 4]
            r1 = Line(start=p1, end=mid, color=c1, stroke_width=3.2)
            r2 = Line(start=mid, end=p2, color=c2, stroke_width=3.2)
            b1 = Dot3D(point=p1, radius=0.08, color=strand1_color)
            b2 = Dot3D(point=p2, radius=0.08, color=strand2_color)
            self.rungs.add(VGroup(r1, r2, b1, b2))

        self.add(self.rungs)


class AnatomicalOrganMobject3D(VGroup):
    """Procedural 3D Biological & Anatomical Organ Meshes powered by Trimesh.

    Supported organs:
      - 'heart': 3D tapered cardiac ventricles + aortic arch + coronary vessels + `.animate_heartbeat()`
      - 'brain': 3D dual-hemisphere cerebral cortex with gyri/sulci folds + neural firing nodes
      - 'neuron': 3D multipolar neuron with soma, dendrites, myelinated axon + `.animate_action_potential()`
      - 'cell': 3D eukaryotic cell cutaway with outer membrane, nucleus, and organelles
    """

    def __init__(
        self,
        organ: str = "heart",
        *,
        scale: float = 1.6,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.organ_type = organ.lower().strip()
        self._pulse_targets: list[Any] = []

        if self.organ_type == "heart":
            self._build_heart(scale)
        elif self.organ_type == "brain":
            self._build_brain(scale)
        elif self.organ_type == "neuron":
            self._build_neuron(scale)
        else:
            self._build_cell(scale)

    def _build_heart(self, scale: float) -> None:
        if trimesh is not None:
            ico = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
            v = np.array(ico.vertices, dtype=float)
            # Anatomical heart deformation: tapered apex at bottom (-z), dual atrial lobes at top (+z)
            x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
            taper = 0.65 + 0.35 * (z + 1.0) / 2.0
            v[:, 0] = x * taper * 0.95
            v[:, 1] = y * taper * 0.78
            v[:, 2] = z * 1.15 - 0.15 * np.abs(x)
            heart_mesh = trimesh.Trimesh(vertices=v, faces=ico.faces)
            body = ExternalMeshMobject3D(heart_mesh, scale=scale, color=RED_B, max_faces=240)
        else:
            body = Sphere(radius=scale * 0.8, color=RED_B)

        # Add aortic arch and pulmonary trunk tubes at top
        aorta = ParametricFunction(
            lambda t: np.array([
                0.35 * scale * math.sin(t),
                0.0,
                0.65 * scale + 0.45 * scale * math.cos(t * 1.2),
            ]),
            t_range=[-0.8, 1.4],
            color=RED,
            stroke_width=7.0,
        )
        vena_cava = Line(
            start=np.array([-0.4 * scale, 0.1 * scale, 0.4 * scale]),
            end=np.array([-0.45 * scale, 0.1 * scale, 1.15 * scale]),
            color=BLUE_C,
            stroke_width=6.0,
        )
        self.add(body, aorta, vena_cava)
        self._pulse_targets.append(body)

    def _build_brain(self, scale: float) -> None:
        if trimesh is not None:
            # Left and right cerebral hemispheres with cortical fold modulation
            hemis = []
            for sign, col in [(-1.0, MAROON_B), (1.0, PURPLE_B)]:
                ico = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
                v = np.array(ico.vertices, dtype=float)
                # Flatten medial wall and elongate anteroposterior axis (y)
                v[:, 0] = v[:, 0] * 0.52 + sign * 0.48
                v[:, 1] = v[:, 1] * 1.15
                v[:, 2] = v[:, 2] * 0.78
                # Subtle cortical gyri ripple
                ripple = 1.0 + 0.05 * np.sin(6.0 * v[:, 0]) * np.cos(6.0 * v[:, 1])
                v = v * ripple[:, None]
                h_mesh = trimesh.Trimesh(vertices=v, faces=ico.faces)
                mob = ExternalMeshMobject3D(h_mesh, scale=scale * 0.85, color=col, max_faces=160)
                mob.shift(np.array([sign * 0.42 * scale, 0.0, 0.0]))
                hemis.append(mob)
                self.add(mob)
        else:
            self.add(Sphere(radius=scale * 0.8, color=PURPLE_B))

        # Add glowing synaptic hotspots for neural activity animations
        for pos in [
            (-0.45, 0.5, 0.35), (0.45, 0.5, 0.35),
            (-0.55, -0.4, 0.25), (0.55, -0.4, 0.25),
            (0.0, 0.0, 0.55),
        ]:
            node = Dot3D(point=np.array(pos) * scale, radius=0.09, color=YELLOW)
            self._pulse_targets.append(node)
            self.add(node)

    def _build_neuron(self, scale: float) -> None:
        soma = ExternalMeshMobject3D("icosphere", scale=0.45 * scale, color=PURPLE_B, max_faces=120)
        soma.move_to( np.array([-1.4 * scale, 0.0, 0.0]))
        self.add(soma)

        # Dendrites radiating from soma
        for ang in [60, 120, 160, 200, 240, 300]:
            rad = math.radians(ang)
            p_start = np.array([-1.4 * scale, 0.0, 0.0])
            p_end = p_start + np.array([0.75 * math.cos(rad), 0.75 * math.sin(rad), 0.25 * math.sin(2 * rad)]) * scale
            self.add(Line(start=p_start, end=p_end, color=TEAL_B, stroke_width=3.0))

        # Axon & myelin sheath nodes
        axon_start = np.array([-1.0 * scale, 0.0, 0.0])
        axon_end = np.array([1.8 * scale, 0.0, 0.0])
        self.add(Line(start=axon_start, end=axon_end, color=BLUE_C, stroke_width=4.0))
        for i in range(4):
            mx = (-0.65 + i * 0.65) * scale
            sheath = Cylinder(radius=0.14 * scale, height=0.42 * scale, direction=RIGHT, color=GOLD, fill_opacity=0.8)
            sheath.move_to(np.array([mx, 0.0, 0.0]))
            self.add(sheath)
            self._pulse_targets.append(sheath)

    def _build_cell(self, scale: float) -> None:
        outer = ExternalMeshMobject3D("icosphere", scale=scale, color=TEAL_B, fill_opacity=0.32, wireframe=True, max_faces=140)
        nucleus = ExternalMeshMobject3D("icosphere", scale=0.42 * scale, color=PURPLE_B, fill_opacity=0.88, max_faces=100)
        self.add(outer, nucleus)
        self._pulse_targets.append(nucleus)

    def animate_heartbeat(self, beats: int = 2, run_time: float = 1.6) -> Any:
        """Simulate rhythmic systolic/diastolic contraction in 3D."""
        target = self._pulse_targets[0] if self._pulse_targets else self
        per_beat = run_time / max(1, beats)
        return Succession(*[
            Indicate(target, color=RED, scale_factor=1.14, run_time=per_beat, rate_func=rate_functions.there_and_back)
            for _ in range(beats)
        ])

    def animate_neural_firing(self, color: Any = YELLOW, run_time: float = 1.5) -> Any:
        """Flash synaptic nodes or myelin segments sequentially."""
        if not self._pulse_targets:
            return Indicate(self, color=color, run_time=run_time)
        step_t = run_time / len(self._pulse_targets)
        return Succession(*[
            Indicate(mob, color=color, scale_factor=1.5, run_time=step_t, rate_func=rate_functions.there_and_back)
            for mob in self._pulse_targets
        ])


class VectorField3DMobject(VGroup):
    """3D Vector Field Visualization with Magnitude-Colored 3D Arrows.

    Presets:
      - 'vortex': Swirling rotational magnetic/fluid field around z-axis
      - 'dipole': 3D electric/magnetic dipole field lines
      - 'radial': Outward point-source divergence field
      - 'shear': Layered laminar shear flow
    """

    def __init__(
        self,
        preset: str = "vortex",
        *,
        func: Callable[[float, float, float], tuple[float, float, float]] | None = None,
        coords: Sequence[ float ] = (-1.4, 0.0, 1.4),
        arrow_scale: float = 0.48,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        p = preset.lower().strip()

        def eval_vec(x: float, y: float, z: float) -> tuple[float, float, float]:
            if func is not None:
                return func(x, y, z)
            if p == "radial":
                return (x, y, z)
            if p == "dipole":
                r2 = max(0.3, x * x + y * y + z * z)
                return (3 * x * z / r2, 3 * y * z / r2, (2 * z * z - x * x - y * y) / r2)
            if p == "shear":
                return (1.0 + 0.4 * z, 0.0, 0.15 * x)
            # Default: 3D vortex swirl
            return (-y, x, 0.35 * math.sin(x + y))

        palette = [BLUE_C, TEAL_B, GREEN_B, YELLOW, ORANGE]
        for x in coords:
            for y in coords:
                for z in coords:
                    if abs(x) < 1e-4 and abs(y) < 1e-4 and abs(z) < 1e-4:
                        continue
                    vx, vy, vz = eval_vec(x, y, z)
                    mag = math.sqrt(vx * vx + vy * vy + vz * vz)
                    if mag < 1e-5:
                        continue
                    ux, uy, uz = vx / mag, vy / mag, vz / mag
                    start = np.array([x, y, z], dtype=float)
                    end = start + np.array([ux, uy, uz], dtype=float) * arrow_scale
                    col_idx = min(len(palette) - 1, int(mag * 1.5))
                    col = palette[col_idx]
                    seg = Line(start=start, end=end, color=col, stroke_width=3.0)
                    tip = Dot3D(point=end, radius=0.045, color=col)
                    self.add(VGroup(seg, tip))


# ---------------------------------------------------------------------------
# 4. Mathematics, Calculus & Topology 3D Widgets
# ---------------------------------------------------------------------------

class ParametricSurfaceMobject3D(VGroup):
    """3D Mathematical & Topological Parametric Surface Mobject.

    Presets:
      - 'torus': Ring torus in 3D space
      - 'mobius': Non-orientable Möbius strip
      - 'paraboloid': Elliptic paraboloid bowl
      - 'saddle': Hyperbolic paraboloid
      - 'wave': 3D standing sine wave interference surface
      - 'sphere': Parametric uv-sphere
    """

    def __init__(
        self,
        preset: str = "torus",
        *,
        scale: float = 1.3,
        resolution: tuple[int, int] = (18, 18),
        colors: Sequence[Any] = (BLUE_D, TEAL_B),
        fill_opacity: float = 0.82,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        p = preset.lower().strip()

        if p == "mobius":
            surf = Surface(
                lambda u, v: np.array([
                    scale * (1.2 + 0.45 * v * math.cos(u / 2.0)) * math.cos(u),
                    scale * (1.2 + 0.45 * v * math.cos(u / 2.0)) * math.sin(u),
                    scale * 0.45 * v * math.sin(u / 2.0),
                ]),
                u_range=[0, TAU],
                v_range=[-1.0, 1.0],
                resolution=resolution,
                checkerboard_colors=list(colors),
                fill_opacity=fill_opacity,
            )
        elif p == "saddle":
            surf = Surface(
                lambda u, v: np.array([u, v, 0.35 * (u * u - v * v)]),
                u_range=[-1.8 * scale, 1.8 * scale],
                v_range=[-1.8 * scale, 1.8 * scale],
                resolution=resolution,
                checkerboard_colors=list(colors),
                fill_opacity=fill_opacity,
            )
        elif p == "wave":
            surf = Surface(
                lambda u, v: np.array([u, v, 0.45 * math.sin(1.8 * u) * math.cos(1.8 * v)]),
                u_range=[-2.0 * scale, 2.0 * scale],
                v_range=[-2.0 * scale, 2.0 * scale],
                resolution=resolution,
                checkerboard_colors=list(colors),
                fill_opacity=fill_opacity,
            )
        elif p == "paraboloid":
            surf = Surface(
                lambda u, v: np.array([u, v, 0.35 * (u * u + v * v) - 1.2]),
                u_range=[-1.8 * scale, 1.8 * scale],
                v_range=[-1.8 * scale, 1.8 * scale],
                resolution=resolution,
                checkerboard_colors=list(colors),
                fill_opacity=fill_opacity,
            )
        else:
            # Default: Torus
            R = 1.25 * scale
            r = 0.45 * scale
            surf = Surface(
                lambda u, v: np.array([
                    (R + r * math.cos(v)) * math.cos(u),
                    (R + r * math.cos(v)) * math.sin(u),
                    r * math.sin(v),
                ]),
                u_range=[0, TAU],
                v_range=[0, TAU],
                resolution=resolution,
                checkerboard_colors=list(colors),
                fill_opacity=fill_opacity,
            )
        self.surface = surf
        self.add(surf)


# ---------------------------------------------------------------------------
# 5. Cinematic 3D Tech Explainers & Fixed 2D HUD Overlay
# ---------------------------------------------------------------------------

class IsometricStage3D(VGroup):
    """3D Glowing Isometric Platform Stage with 3D Component Towers and Elevated Packet Arcs."""

    def __init__(
        self,
        labels: Sequence[str] = ("Client", "Gateway", "Compute", "Storage"),
        *,
        platform_width: float = 5.6,
        platform_depth: float = 3.6,
        tower_colors: Sequence[Any] = (BLUE_C, TEAL_B, PURPLE_B, GOLD),
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        from prompt2render.cinematic import create_3d_grid_plane

        # Base deck
        deck = Cube(
            side_length=1.0,
            fill_color="#111827",
            fill_opacity=0.88,
            stroke_color=BLUE_C,
            stroke_width=1.5,
        )
        deck.scale(np.array([platform_width, platform_depth, 0.18]))
        deck.move_to(np.array([0.0, 0.0, -0.1]))
        grid = create_3d_grid_plane(size=min(platform_width, platform_depth), step=0.9, color="#1E293B")
        self.add(deck, grid)

        self.towers: list[Any] = []
        self.anchors: list[Any] = []
        n = max(1, len(labels))
        span_x = platform_width * 0.72
        start_x = -span_x / 2.0

        for i, _ in enumerate(labels):
            tx = start_x + (i / max(1, n - 1)) * span_x if n > 1 else 0.0
            ty = 0.45 if (i % 2 == 0) else -0.45
            col = tower_colors[i % len(tower_colors)]
            h = 0.85 + 0.15 * (i % 2)
            tower = Cube(
                side_length=0.65,
                fill_color=col,
                fill_opacity=0.85,
                stroke_color=WHITE,
                stroke_width=1.0,
            )
            tower.scale(np.array([1.0, 1.0, h / 0.65]))
            tower.move_to(np.array([tx, ty, h / 2.0]))
            self.towers.append(tower)
            self.anchors.append(np.array([tx, ty, h + 0.15]))
            self.add(tower)

    def create_3d_packet_arc(
        self,
        src_idx: int = 0,
        dst_idx: int = 1,
        *,
        arc_height: float = 0.9,
        color: Any = YELLOW,
    ) -> tuple[Any, Any]:
        """Create a 3D parabolic packet path and glowing Dot3D between two towers."""
        p1 = self.anchors[src_idx % len(self.anchors)]
        p2 = self.anchors[dst_idx % len(self.anchors)]
        path = ParametricFunction(
            lambda t: (1.0 - t) * p1 + t * p2 + np.array([0.0, 0.0, 4.0 * arc_height * t * (1.0 - t)]),
            t_range=[0.0, 1.0],
            color=color,
            stroke_width=3.0,
        )
        packet = Dot3D(point=p1, radius=0.11, color=color)
        return packet, path


class FixedHUD2D(VGroup):
    """Screen-Space 2D HUD Overlay for ThreeDScene.

    Automatically pins 2D title, subtitle, and badges via
    `scene.add_fixed_in_frame_mobjects(...)` so typography never tilts
    or collides with 3D camera rotations.
    """

    def __init__(
        self,
        scene: Any,
        title_text: str,
        *,
        subtitle_text: str = "",
        accent_color: Any = BLUE_C,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.title_mob = Text(title_text, font_size=26, color=WHITE, weight="BOLD")
        self.title_mob.to_edge(UP, buff=0.35)
        self.add(self.title_mob)

        if subtitle_text:
            self.sub_mob = Text(subtitle_text, font_size=15, color=accent_color)
            self.sub_mob.next_to(self.title_mob, DOWN, buff=0.15)
            self.add(self.sub_mob)
        else:
            self.sub_mob = None

        if hasattr(scene, "add_fixed_in_frame_mobjects"):
            scene.add_fixed_in_frame_mobjects(self)


# ---------------------------------------------------------------------------
# 6. Civil & Structural Engineering 3D Mechanics Widgets
# ---------------------------------------------------------------------------

def _fast_arrow_3d(
    start: np.ndarray,
    end: np.ndarray,
    color: Any = "#EF4444",
    stroke_width: float = 5.0,
    tip_size: float = 0.16,
) -> VGroup:
    """Fast, crisp 3D vector arrow with 3D cross-fin arrowhead (avoids 600-face Surface Cone/Cylinder)."""
    s = np.array(start, dtype=float)
    e = np.array(end, dtype=float)
    vec = e - s
    length = float(np.linalg.norm(vec))
    if length < 1e-6:
        return VGroup()
    u = vec / length
    # Two orthogonal vectors perpendicular to u
    ref = np.array([0.0, 1.0, 0.0]) if abs(u[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    p1 = np.cross(u, ref)
    p1 = p1 / (np.linalg.norm(p1) or 1.0)
    p2 = np.cross(u, p1)

    shaft = Line(start=s, end=e, color=color, stroke_width=stroke_width)
    base = e - u * tip_size
    fin1 = Polygon(
        e,
        base + p1 * (tip_size * 0.55),
        base - p1 * (tip_size * 0.55),
        fill_color=color,
        fill_opacity=0.95,
        stroke_color=color,
        stroke_width=1.0,
    )
    fin2 = Polygon(
        e,
        base + p2 * (tip_size * 0.55),
        base - p2 * (tip_size * 0.55),
        fill_color=color,
        fill_opacity=0.95,
        stroke_color=color,
        stroke_width=1.0,
    )
    return VGroup(shaft, fin1, fin2)


class StructuralFrame3DMobject(VGroup):
    """3D Civil Engineering Portal Frame / Building Bay (Slab -> Beams -> Columns -> Footings).

    Separates `slab`, `beams`, `columns`, `footings`, and `load_arrows` into
    distinct sub-groups so load transfer can be animated step-by-step in 3D.
    """

    def __init__(
        self,
        *,
        span_x: float = 3.2,
        span_y: float = 2.2,
        height_z: float = 2.2,
        beam_color: Any = "#00F0FF",
        column_color: Any = "#F59E0B",
        slab_color: Any = "#64748B",
        footing_color: Any = "#10B981",
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.span_x = span_x
        self.span_y = span_y
        self.height_z = height_z

        hx = span_x / 2.0
        hy = span_y / 2.0
        z_bot = -height_z / 2.0
        z_top = height_z / 2.0

        self.footings = VGroup()
        self.columns = VGroup()
        self.beams = VGroup()
        self.slab = VGroup()
        self.load_arrows = VGroup()

        corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]

        # 1. Footings (4 isolated pad foundations at base)
        for cx, cy in corners:
            pad = Cube(
                side_length=1.0,
                fill_color=footing_color,
                fill_opacity=0.85,
                stroke_color=WHITE,
                stroke_width=1.0,
            )
            pad.scale(np.array([0.85, 0.85, 0.22]))
            pad.move_to(np.array([cx, cy, z_bot - 0.11]))
            self.footings.add(pad)

        # 2. Columns (4 vertical compression members)
        for cx, cy in corners:
            col = Cube(
                side_length=1.0,
                fill_color=column_color,
                fill_opacity=0.88,
                stroke_color=WHITE,
                stroke_width=1.2,
            )
            col.scale(np.array([0.32, 0.32, height_z]))
            col.move_to(np.array([cx, cy, 0.0]))
            self.columns.add(col)

        # 3. Beams (4 horizontal flexural girders connecting column tops)
        # Front & Back X-beams
        for cy in (-hy, hy):
            bm_x = Cube(
                side_length=1.0,
                fill_color=beam_color,
                fill_opacity=0.90,
                stroke_color=WHITE,
                stroke_width=1.2,
            )
            bm_x.scale(np.array([span_x + 0.32, 0.30, 0.36]))
            bm_x.move_to(np.array([0.0, cy, z_top + 0.18]))
            self.beams.add(bm_x)

        # Left & Right Y-beams
        for cx in (-hx, hx):
            bm_y = Cube(
                side_length=1.0,
                fill_color=beam_color,
                fill_opacity=0.90,
                stroke_color=WHITE,
                stroke_width=1.2,
            )
            bm_y.scale(np.array([0.30, span_y - 0.32, 0.36]))
            bm_y.move_to(np.array([cx, 0.0, z_top + 0.18]))
            self.beams.add(bm_y)

        # 4. Top Roof/Floor Slab (translucent)
        slab_box = Cube(
            side_length=1.0,
            fill_color=slab_color,
            fill_opacity=0.42,
            stroke_color=WHITE,
            stroke_width=0.9,
        )
        slab_box.scale(np.array([span_x + 0.5, span_y + 0.5, 0.14]))
        slab_box.move_to(np.array([0.0, 0.0, z_top + 0.43]))
        self.slab.add(slab_box)

        # 5. Gravity Load Arrows above slab/beams
        for ax in (-hx * 0.6, 0.0, hx * 0.6):
            for ay in (-hy * 0.5, hy * 0.5):
                p_start = np.array([ax, ay, z_top + 1.35])
                p_end = np.array([ax, ay, z_top + 0.52])
                arr = _fast_arrow_3d(p_start, p_end, color="#EF4444")
                self.load_arrows.add(arr)

        self.add(self.footings, self.columns, self.beams, self.slab, self.load_arrows)


class BeamBending3DMobject(VGroup):
    """3D Horizontal Beam with Flexural Deflection, Compression/Tension Zones & Neutral Axis.

    Generates a 3D segmented mesh along X so it can smoothly bend downward
    under transverse vertical loads (`deflection > 0`), showing top-fiber
    compression (Red) and bottom-fiber tension (Cyan).
    """

    def __init__(
        self,
        *,
        length: float = 4.2,
        width: float = 0.65,
        depth: float = 0.72,
        deflection: float = 0.0,
        segments: int = 10,
        show_supports: bool = True,
        show_loads: bool = True,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.length = length
        self.width = width
        self.depth = depth
        self.deflection = deflection
        self.segments = segments

        self.supports = VGroup()
        self.compression_zone = VGroup()
        self.tension_zone = VGroup()
        self.neutral_axis = VGroup()
        self.load_arrows = VGroup()

        half_L = length / 2.0
        dx = length / segments

        def sag_z(x: float) -> float:
            # Parabolic simple-beam deflection: max at x=0, zero at x=+-half_L
            u = x / half_L
            return -deflection * max(0.0, 1.0 - u * u)

        # Build top compression half and bottom tension half slices
        for i in range(segments):
            x_mid = -half_L + (i + 0.5) * dx
            z_off = sag_z(x_mid)

            # Top fiber half (Compression -> Coral Red when deflected)
            top_col = "#EF4444" if deflection > 0.02 else "#38BDF8"
            top_slice = Cube(
                side_length=1.0,
                fill_color=top_col,
                fill_opacity=0.86,
                stroke_color=WHITE,
                stroke_width=0.6,
            )
            top_slice.scale(np.array([dx * 1.01, width, depth * 0.48]))
            top_slice.move_to(np.array([x_mid, 0.0, z_off + depth * 0.25]))
            self.compression_zone.add(top_slice)

            # Bottom fiber half (Tension -> Electric Cyan when deflected)
            bot_col = "#00F0FF" if deflection > 0.02 else "#0284C7"
            bot_slice = Cube(
                side_length=1.0,
                fill_color=bot_col,
                fill_opacity=0.86,
                stroke_color=WHITE,
                stroke_width=0.6,
            )
            bot_slice.scale(np.array([dx * 1.01, width, depth * 0.48]))
            bot_slice.move_to(np.array([x_mid, 0.0, z_off - depth * 0.25]))
            self.tension_zone.add(bot_slice)

        # Neutral Axis curve along front face
        na_curve = ParametricFunction(
            lambda t: np.array([t, -width * 0.55, sag_z(t)]),
            t_range=[-half_L, half_L],
            color=YELLOW,
            stroke_width=3.5,
        )
        self.neutral_axis.add(na_curve)

        if show_supports:
            for sx in (-half_L + 0.2, half_L - 0.2):
                sup = Cube(
                    side_length=1.0,
                    fill_color="#F59E0B",
                    fill_opacity=0.9,
                    stroke_color=WHITE,
                    stroke_width=0.9,
                )
                sup.scale(np.array([0.42, width * 1.05, 0.42]))
                sup.move_to(np.array([sx, 0.0, -depth * 0.5 - 0.22]))
                self.supports.add(sup)

        if show_loads:
            for lx in np.linspace(-half_L * 0.7, half_L * 0.7, 5):
                z_top_surface = sag_z(float(lx)) + depth * 0.5
                arr = _fast_arrow_3d(
                    np.array([float(lx), 0.0, z_top_surface + 1.05]),
                    np.array([float(lx), 0.0, z_top_surface + 0.05]),
                    color="#EF4444",
                )
                self.load_arrows.add(arr)

        self.add(
            self.supports,
            self.tension_zone,
            self.compression_zone,
            self.neutral_axis,
            self.load_arrows,
        )


class CantileverBeam3DMobject(VGroup):
    """3D Cantilever Beam with Fixed Wall Anchor, Tip Load, Curvature Deflection & Reversed Stress Fibers.

    Key Structural Mechanics:
      - Fixed Wall Support / Anchor Clamp at x = -length/2 with flange plates & anchor bolts.
      - Segmented 3D beam body bending downwards under tip point load or distributed load.
      - Exact stress zones: TOP fibers in TENSION (Electric Cyan #00F0FF), BOTTOM fibers in COMPRESSION (Coral Red #EF4444).
      - Neutral Axis (Yellow curve along centroid, zero normal stress).
      - Transverse downward load arrow at the free tip (P) or distributed along span (UDL).
      - Tip deflection marker / dimension line indicating delta_max = P*L^3 / (3*E*I).
      - Maximum bending moment concentration at the fixed clamp root (M_max = P*L).
    """

    def __init__(
        self,
        *,
        length: float = 4.2,
        width: float = 0.68,
        depth: float = 0.74,
        deflection: float = 0.0,
        segments: int = 12,
        show_support: bool = True,
        show_load: bool = True,
        show_reactions: bool = False,
        load_type: str = "point",
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.length = length
        self.width = width
        self.depth = depth
        self.deflection = deflection
        self.segments = segments

        self.support_wall = VGroup()
        self.compression_zone = VGroup()
        self.tension_zone = VGroup()
        self.neutral_axis = VGroup()
        self.load_arrows = VGroup()
        self.reaction_group = VGroup()

        half_L = length / 2.0
        x_root = -half_L
        dx = length / segments

        def sag_z(x: float) -> float:
            u = np.clip((x - x_root) / length, 0.0, 1.0)
            return -deflection * (3.0 * u * u - u * u * u) / 2.0

        for i in range(segments):
            x_mid = x_root + (i + 0.5) * dx
            z_off = sag_z(x_mid)

            # Top fiber half: TENSION in cantilever under downward load -> Cyan/Sky Blue
            top_col = "#00F0FF" if deflection > 0.02 else "#38BDF8"
            top_slice = Cube(
                side_length=1.0,
                fill_color=top_col,
                fill_opacity=0.88,
                stroke_color=WHITE,
                stroke_width=0.6,
            )
            top_slice.scale(np.array([dx * 1.01, width, depth * 0.48]))
            top_slice.move_to(np.array([x_mid, 0.0, z_off + depth * 0.25]))
            self.tension_zone.add(top_slice)

            # Bottom fiber half: COMPRESSION in cantilever under downward load -> Coral Red
            bot_col = "#EF4444" if deflection > 0.02 else "#0284C7"
            bot_slice = Cube(
                side_length=1.0,
                fill_color=bot_col,
                fill_opacity=0.88,
                stroke_color=WHITE,
                stroke_width=0.6,
            )
            bot_slice.scale(np.array([dx * 1.01, width, depth * 0.48]))
            bot_slice.move_to(np.array([x_mid, 0.0, z_off - depth * 0.25]))
            self.compression_zone.add(bot_slice)

        # Neutral Axis curve along front face
        na_curve = ParametricFunction(
            lambda t: np.array([t, -width * 0.55, sag_z(t)]),
            t_range=[x_root, half_L],
            color=YELLOW,
            stroke_width=3.5,
        )
        self.neutral_axis.add(na_curve)

        if show_support:
            wall_depth = depth * 2.8
            wall_thick = 0.55
            wall = Cube(
                side_length=1.0,
                fill_color="#1E293B",
                fill_opacity=0.95,
                stroke_color="#94A3B8",
                stroke_width=1.5,
            )
            wall.scale(np.array([wall_thick, width * 1.6, wall_depth]))
            wall.move_to(np.array([x_root - wall_thick * 0.5, 0.0, 0.0]))

            flange = Cube(
                side_length=1.0,
                fill_color="#475569",
                fill_opacity=0.90,
                stroke_color=WHITE,
                stroke_width=1.0,
            )
            flange.scale(np.array([0.12, width * 1.25, depth * 1.35]))
            flange.move_to(np.array([x_root - 0.06, 0.0, 0.0]))

            bolts = VGroup()
            for bz in (-depth * 0.55, depth * 0.55):
                for by in (-width * 0.45, width * 0.45):
                    bolt = Dot3D(
                        point=np.array([x_root + 0.01, by, bz]),
                        radius=0.065,
                        color="#F59E0B",
                    )
                    bolts.add(bolt)

            self.support_wall.add(wall, flange, bolts)

        if show_load:
            if load_type == "point":
                z_tip_surf = sag_z(half_L) + depth * 0.5
                tip_arrow = _fast_arrow_3d(
                    np.array([half_L, 0.0, z_tip_surf + 1.25]),
                    np.array([half_L, 0.0, z_tip_surf + 0.06]),
                    color="#EF4444",
                    stroke_width=6.0,
                    tip_size=0.20,
                )
                self.load_arrows.add(tip_arrow)
            else:
                for lx in np.linspace(x_root + dx, half_L, 6):
                    z_surf = sag_z(float(lx)) + depth * 0.5
                    arr = _fast_arrow_3d(
                        np.array([float(lx), 0.0, z_surf + 0.85]),
                        np.array([float(lx), 0.0, z_surf + 0.05]),
                        color="#EF4444",
                        stroke_width=4.0,
                        tip_size=0.14,
                    )
                    self.load_arrows.add(arr)

        if show_reactions:
            r_up = _fast_arrow_3d(
                np.array([x_root, -width * 0.65, -depth * 0.9]),
                np.array([x_root, -width * 0.65, depth * 0.5]),
                color="#10B981",
                stroke_width=5.0,
                tip_size=0.18,
            )
            self.reaction_group.add(r_up)

        self.add(
            self.support_wall,
            self.compression_zone,
            self.tension_zone,
            self.neutral_axis,
            self.load_arrows,
            self.reaction_group,
        )


class ColumnBuckling3DMobject(VGroup):
    """3D Vertical Column under Axial Compression with Short Crushing vs. Euler Lateral Buckling."""

    def __init__(
        self,
        *,
        height: float = 3.2,
        width: float = 0.52,
        buckling_delta: float = 0.0,
        segments: int = 10,
        color: Any = "#F59E0B",
        show_load: bool = True,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.height = height
        self.width = width
        self.buckling_delta = buckling_delta

        half_H = height / 2.0
        dz = height / segments

        self.base_pad = Cube(
            side_length=1.0,
            fill_color="#10B981",
            fill_opacity=0.88,
            stroke_color=WHITE,
            stroke_width=1.0,
        )
        self.base_pad.scale(np.array([1.2, 1.2, 0.24]))
        self.base_pad.move_to(np.array([0.0, 0.0, -half_H - 0.12]))

        self.shaft = VGroup()
        for i in range(segments):
            z_mid = -half_H + (i + 0.5) * dz
            frac = (z_mid + half_H) / height
            # Euler half-sine lateral deflection along X
            lat_x = buckling_delta * math.sin(math.pi * frac)
            seg_col = "#EF4444" if (buckling_delta > 0.05 and 0.3 <= frac <= 0.7) else color
            seg = Cube(
                side_length=1.0,
                fill_color=seg_col,
                fill_opacity=0.88,
                stroke_color=WHITE,
                stroke_width=0.7,
            )
            seg.scale(np.array([width, width, dz * 1.02]))
            seg.move_to(np.array([lat_x, 0.0, z_mid]))
            self.shaft.add(seg)

        self.centerline = ParametricFunction(
            lambda t: np.array([
                buckling_delta * math.sin(math.pi * ((t + half_H) / height)),
                -width * 0.55,
                t,
            ]),
            t_range=[-half_H, half_H],
            color=YELLOW,
            stroke_width=3.2,
        )

        self.load_arrow = VGroup()
        if show_load:
            arr = _fast_arrow_3d(
                np.array([0.0, 0.0, half_H + 1.15]),
                np.array([0.0, 0.0, half_H + 0.05]),
                color="#EF4444",
            )
            self.load_arrow.add(arr)

        self.add(self.base_pad, self.shaft, self.centerline, self.load_arrow)


class ReinforcedCage3DMobject(VGroup):
    """3D Translucent Concrete Cutaway Revealing Internal Steel Rebar & Stirrup/Tie Cages.

    member_type:
      - 'beam': Horizontal member with heavy bottom tensile steel bars + top hanger bars + vertical shear stirrups
      - 'column': Vertical member with symmetrical perimeter longitudinal bars + horizontal confinement ties
    """

    def __init__(
        self,
        member_type: str = "beam",
        *,
        scale: float = 1.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.member_type = member_type.lower().strip()
        self.concrete_shell = VGroup()
        self.main_bars = VGroup()
        self.ties_or_stirrups = VGroup()

        if self.member_type == "beam":
            L, W, H = 3.6 * scale, 0.85 * scale, 1.05 * scale
            shell = Cube(
                side_length=1.0,
                fill_color="#334155",
                fill_opacity=0.22,
                stroke_color="#94A3B8",
                stroke_width=1.2,
            )
            shell.scale(np.array([L, W, H]))
            self.concrete_shell.add(shell)

            rx = L * 0.46
            ry = W * 0.34
            rz_bot = -H * 0.36
            rz_top = H * 0.36

            # 4 Heavy Bottom Tensile Rebars (Cyan/Gold thick lines + end anchors)
            for y_off in (-ry, -ry * 0.33, ry * 0.33, ry):
                p1 = np.array([-rx, y_off, rz_bot])
                p2 = np.array([rx, y_off, rz_bot])
                bar = Line(start=p1, end=p2, color="#00F0FF", stroke_width=5.5)
                d1 = Dot3D(point=p1, radius=0.055 * scale, color="#00F0FF")
                d2 = Dot3D(point=p2, radius=0.055 * scale, color="#00F0FF")
                self.main_bars.add(VGroup(bar, d1, d2))

            # 2 Top Hanger Bars (Amber)
            for y_off in (-ry, ry):
                p1 = np.array([-rx, y_off, rz_top])
                p2 = np.array([rx, y_off, rz_top])
                bar = Line(start=p1, end=p2, color="#F59E0B", stroke_width=3.5)
                self.main_bars.add(bar)

            # Vertical Shear Stirrups (closer spacing near supports, wider at midspan)
            stirrup_xs = [-rx * 0.92, -rx * 0.72, -rx * 0.48, -rx * 0.16, rx * 0.16, rx * 0.48, rx * 0.72, rx * 0.92]
            for sx in stirrup_xs:
                pts = [
                    np.array([sx, -ry, rz_bot]),
                    np.array([sx, ry, rz_bot]),
                    np.array([sx, ry, rz_top]),
                    np.array([sx, -ry, rz_top]),
                ]
                loop = Polygon(*pts, stroke_color="#10B981", stroke_width=2.4, fill_opacity=0.0)
                self.ties_or_stirrups.add(loop)

        else:
            # Vertical Column Cage: 8 symmetrical perimeter bars + horizontal ties
            W, D, H = 1.0 * scale, 1.0 * scale, 3.2 * scale
            shell = Cube(
                side_length=1.0,
                fill_color="#334155",
                fill_opacity=0.22,
                stroke_color="#94A3B8",
                stroke_width=1.2,
            )
            shell.scale(np.array([W, D, H]))
            self.concrete_shell.add(shell)

            rx = W * 0.35
            ry = D * 0.35
            rz = H * 0.46
            ring_xy = [
                (-rx, -ry), (0.0, -ry), (rx, -ry),
                (rx, 0.0), (rx, ry), (0.0, ry),
                (-rx, ry), (-rx, 0.0),
            ]
            for bx, by in ring_xy:
                p1 = np.array([bx, by, -rz])
                p2 = np.array([bx, by, rz])
                bar = Line(start=p1, end=p2, color="#F59E0B", stroke_width=4.8)
                d_top = Dot3D(point=p2, radius=0.05 * scale, color="#F59E0B")
                self.main_bars.add(VGroup(bar, d_top))

            for tz in np.linspace(-rz * 0.88, rz * 0.88, 7):
                pts = [
                    np.array([-rx, -ry, float(tz)]),
                    np.array([rx, -ry, float(tz)]),
                    np.array([rx, ry, float(tz)]),
                    np.array([-rx, ry, float(tz)]),
                ]
                tie = Polygon(*pts, stroke_color="#10B981", stroke_width=2.4, fill_opacity=0.0)
                self.ties_or_stirrups.add(tie)

        self.add(self.concrete_shell, self.ties_or_stirrups, self.main_bars)


class PyVistaFEAMobject3D(VGroup):
    """3D Finite-Element Stress/Strain Mesh Mobject powered by PyVista / VTK.

    Converts a PyVista 3D structured grid (`beam` or `column`) with scalar
    Von Mises / Bending / Buckling stress fields into a face-colored Manim
    3D VGroup for seamless use inside Manim `ThreeDScene` scripts.
    """

    def __init__(
        self,
        preset: str = "beam",
        *,
        deflection: float = 0.45,
        buckling_delta: float = 0.50,
        scale: float = 1.0,
        max_faces: int = 240,
        fill_opacity: float = 0.90,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.preset = preset.lower().strip()
        try:
            from prompt2render.viz_engines import (
                build_pyvista_beam_fea_mesh,
                build_pyvista_cantilever_fea_mesh,
                build_pyvista_column_fea_mesh,
                pyvista_mesh_to_manim,
            )

            if self.preset == "column":
                mesh = build_pyvista_column_fea_mesh(buckling_delta=buckling_delta)
            elif self.preset == "cantilever":
                mesh = build_pyvista_cantilever_fea_mesh(deflection=deflection)
            else:
                mesh = build_pyvista_beam_fea_mesh(deflection=deflection)

            mob = pyvista_mesh_to_manim(
                mesh,
                scalar_name="stress_mpa",
                scale=scale,
                max_faces=max_faces,
                fill_opacity=fill_opacity,
            )
            self.add(mob)
        except Exception:
            if self.preset == "column":
                self.add(ColumnBuckling3DMobject(buckling_delta=buckling_delta).scale(scale))
            elif self.preset == "cantilever":
                self.add(CantileverBeam3DMobject(deflection=deflection).scale(scale))
            else:
                self.add(BeamBending3DMobject(deflection=deflection).scale(scale))


__all__ = [
    "ExternalMeshMobject3D",
    "PolyhedronMobject3D",
    "LossSurfaceMobject3D",
    "TensorCubeMobject3D",
    "GraphNetwork3DMobject",
    "MoleculeMobject3D",
    "DNAHelixMobject3D",
    "AnatomicalOrganMobject3D",
    "VectorField3DMobject",
    "ParametricSurfaceMobject3D",
    "IsometricStage3D",
    "FixedHUD2D",
    "StructuralFrame3DMobject",
    "BeamBending3DMobject",
    "CantileverBeam3DMobject",
    "ColumnBuckling3DMobject",
    "ReinforcedCage3DMobject",
    "PyVistaFEAMobject3D",
]
