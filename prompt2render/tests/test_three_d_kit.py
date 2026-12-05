"""Comprehensive tests for the Universal 3D Engine & External Mesh Library (`three_d_kit.py`)."""
from __future__ import annotations

import tempfile
from pathlib import Path

from prompt2render import scenes, symbolic_engine, topic_router
from prompt2render.assets.mobjects import (
    AnatomicalOrganMobject3D,
    DNAHelixMobject3D,
    ExternalMeshMobject3D,
    FixedHUD2D,
    GraphNetwork3DMobject,
    IsometricStage3D,
    LossSurfaceMobject3D,
    MoleculeMobject3D,
    NeuralNetworkMobject3D,
    ParametricSurfaceMobject3D,
    PolyhedronMobject3D,
    TensorCubeMobject3D,
    VectorField3DMobject,
)


def test_symbolic_3d_solvers():
    # 1. 3D Graph Layout
    pos = symbolic_engine.compute_graph_layout_3d([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (3, 0)])
    assert len(pos) == 4
    for coord in pos.values():
        assert len(coord) == 3

    # 2. 3D Gradient Descent Trajectory
    traj = symbolic_engine.trace_gradient_descent_3d("bowl", start_xy=(1.8, 1.5), lr=0.25, steps=5)
    assert len(traj) == 6
    assert traj[-1]["loss"] < traj[0]["loss"]

    # 3. 3D Molecular Geometry
    for preset in ("water", "methane", "co2", "ammonia", "benzene"):
        mol = symbolic_engine.compute_molecule_geometry_3d(preset)
        assert len(mol["atoms"]) >= 3
        assert len(mol["bonds"]) >= 2


def test_external_obj_mesh_loading_and_polyhedra():
    import trimesh

    # Export a real .obj file and load it into ExternalMeshMobject3D
    with tempfile.TemporaryDirectory() as tmpdir:
        obj_path = Path(tmpdir) / "sample_torus.obj"
        mesh = trimesh.creation.torus(major_radius=1.0, minor_radius=0.35, major_sections=16, minor_sections=10)
        mesh.export(str(obj_path))

        mob = ExternalMeshMobject3D(obj_path, scale=1.5, max_faces=120)
        assert len(mob.submobjects) > 0

    for kind in ("tetrahedron", "cube", "octahedron", "icosahedron", "dodecahedron"):
        poly = PolyhedronMobject3D(kind=kind, radius=1.2)
        assert len(poly.submobjects) >= 4


def test_cs_and_ai_3d_widgets():
    loss_surf = LossSurfaceMobject3D(preset="bowl", resolution=(8, 8))
    anim_gd = loss_surf.animate_gradient_descent(start_xy=(1.5, 1.2), steps=3)
    assert anim_gd is not None
    assert loss_surf.ball is not None

    tensor = TensorCubeMobject3D(shape=(2, 2, 2))
    assert len(tensor.submobjects) == 8
    sl = tensor.get_slice(axis=0, index=0)
    assert len(sl.submobjects) == 4
    anim_scan = tensor.animate_slice_scan(axis=0)
    assert anim_scan is not None

    net3d = GraphNetwork3DMobject(nodes=[0, 1, 2, 3], edges=[(0, 1), (1, 2), (2, 3)])
    anim_sig = net3d.animate_signal_propagation([0, 1, 2])
    assert anim_sig is not None

    nn3d = NeuralNetworkMobject3D([2, 3, 2])
    assert nn3d.animate_forward_pass() is not None


def test_science_biology_and_medicine_3d_widgets():
    mol = MoleculeMobject3D(preset="methane")
    assert len(mol.atom_mobs) == 5
    assert len(mol.bond_mobs) == 4
    assert mol.animate_bond_pulse() is not None

    dna = DNAHelixMobject3D(turns=1.5, base_pairs=8)
    assert len(dna.rungs.submobjects) == 8

    for organ in ("heart", "brain", "neuron", "cell"):
        org_mob = AnatomicalOrganMobject3D(organ=organ, scale=1.4)
        assert len(org_mob.submobjects) > 0
        if organ == "heart":
            assert org_mob.animate_heartbeat(beats=2) is not None
        else:
            assert org_mob.animate_neural_firing() is not None

    vf = VectorField3DMobject(preset="vortex", coords=(-1.0, 1.0))
    assert len(vf.submobjects) > 0


def test_math_topology_and_cinematic_3d_widgets():
    for preset in ("torus", "mobius", "saddle", "wave", "paraboloid"):
        surf = ParametricSurfaceMobject3D(preset=preset, resolution=(8, 8))
        assert surf.surface is not None

    iso = IsometricStage3D(labels=("Edge", "Auth", "Engine", "DB"))
    assert len(iso.towers) == 4
    pkt, path = iso.create_3d_packet_arc(0, 2)
    assert pkt is not None and path is not None


def test_heal_manim_source_auto_imports_and_promotes_3d():
    raw_code = """from manim import *

class Scene01(Scene):
    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
        hud = FixedHUD2D(self, "3D Loss Optimization", subtitle_text="Gradient Descent")
        surf = LossSurfaceMobject3D(preset="bowl")
        mol = MoleculeMobject3D(preset="water")
        self.play(Create(surf), FadeIn(mol))
        self.play(surf.animate_gradient_descent(steps=3))
        orbit_3d_camera(self, delta_theta=45, run_time=2.0)
        self.wait(1)
"""
    healed = scenes.heal_manim_source(raw_code)
    assert "class Scene01(ThreeDScene):" in healed
    assert "from prompt2render.assets.mobjects import" in healed
    assert "LossSurfaceMobject3D" in healed
    assert "MoleculeMobject3D" in healed
    assert "FixedHUD2D" in healed
    assert "from prompt2render.cinematic import" in healed

    errors = scenes.validate_manim_source(healed)
    assert not errors, f"Expected zero validation errors, got: {errors}"


def test_topic_router_3d_detection():
    assert topic_router.brief_suggests_3d("Show a 3D surface of the non-convex loss landscape")
    assert topic_router.brief_suggests_3d("Render DNA double helix with base pair rungs")
    assert not topic_router.brief_suggests_3d("Draw a static binary representation register table")
