import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene03(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-48 * DEGREES)

        header = make_header("PART 03 • OFFLINE INDEXING", "Chunking, Embeddings & Vector DBs", COLOR_PURPLE)
        self.add_fixed_in_frame_mobjects(header)
        self.play(FadeIn(header, shift=DOWN * 0.12), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 5.5s): Offline Ingestion Banner + Raw Knowledge Sources
        # ------------------------------------------------------------------
        banner0 = make_pill(
            "OFFLINE INGESTION PIPELINE: Clean, Chunk, Embed & Index Before Any Query",
            width=11.6,
            height=0.52,
            color=COLOR_PURPLE,
            font_size=13.5,
            pos=UP * 2.25,
        )
        src1 = make_pill("PDF Manuals", width=3.1, height=0.72, color=COLOR_BLUE, font_size=14, pos=LEFT * 3.8 + UP * 0.3)
        src2 = make_pill("Company Wikis", width=3.1, height=0.72, color=COLOR_CYAN, font_size=14, pos=ORIGIN + UP * 0.3)
        src3 = make_pill("Engineering Specs", width=3.1, height=0.72, color=COLOR_GREEN, font_size=14, pos=RIGHT * 3.8 + UP * 0.3)
        srcs = VGroup(src1, src2, src3)
        self.add_fixed_in_frame_mobjects(banner0, srcs)

        self.play(FadeIn(banner0), LaggedStart(*[FadeIn(s, shift=UP * 0.15) for s in srcs], lag_ratio=0.2), run_time=1.8)
        self.wait(2.9)  # t = 5.5s

        # ------------------------------------------------------------------
        # Cue 1 (5.5s -> 17.2s): Sliding-Window Chunking with Context Overlap
        # ------------------------------------------------------------------
        self.play(
            srcs.animate.scale(0.82).move_to(UP * 1.25),
            run_time=0.9,
        )

        # Long document strip
        doc_bar = RoundedRectangle(corner_radius=0.08, width=10.8, height=0.72, color=COLOR_BORDER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(UP * 0.15)
        doc_lbl = make_label("RAW DOCUMENT STREAM  (e.g., 4,000+ Tokens)", font_size=13, color=COLOR_TEXT_MUTED).move_to(doc_bar)
        doc_grp = VGroup(doc_bar, doc_lbl)
        self.add_fixed_in_frame_mobjects(doc_grp)
        self.play(FadeIn(doc_grp), run_time=1.0)

        # 3 overlapping chunks below
        c1 = make_card(3.4, 1.05, accent_color=COLOR_CYAN, fill_color=COLOR_DARK).move_to(LEFT * 3.5 + DOWN * 1.15)
        c1_t = make_label("CHUNK 1\nTokens 0 - 300", font_size=12, color=COLOR_CYAN, line_spacing=1.2).move_to(c1)

        c2 = make_card(3.4, 1.05, accent_color=COLOR_PURPLE, fill_color=COLOR_DARK).move_to(ORIGIN + DOWN * 1.15)
        c2_t = make_label("CHUNK 2\nTokens 250 - 550", font_size=12, color=COLOR_PURPLE, line_spacing=1.2).move_to(c2)

        c3 = make_card(3.4, 1.05, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 3.5 + DOWN * 1.15)
        c3_t = make_label("CHUNK 3\nTokens 500 - 800", font_size=12, color=COLOR_GREEN, line_spacing=1.2).move_to(c3)

        ov1 = RoundedRectangle(corner_radius=0.05, width=0.55, height=1.18, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.35, stroke_width=2.0).move_to(LEFT * 1.75 + DOWN * 1.15)
        ov2 = RoundedRectangle(corner_radius=0.05, width=0.55, height=1.18, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.35, stroke_width=2.0).move_to(RIGHT * 1.75 + DOWN * 1.15)
        ov_note = make_pill("SLIDING WINDOW OVERLAP (~50 tokens) Preserves Sentence Context", width=8.8, height=0.48, color=COLOR_AMBER, font_size=12.5, pos=DOWN * 2.45)

        chunks_grp = VGroup(c1, c1_t, c2, c2_t, c3, c3_t, ov1, ov2, ov_note)
        self.add_fixed_in_frame_mobjects(chunks_grp)

        self.play(FadeIn(c1), FadeIn(c1_t), run_time=1.0)
        self.play(FadeIn(ov1), FadeIn(c2), FadeIn(c2_t), run_time=1.2)
        self.play(FadeIn(ov2), FadeIn(c3), FadeIn(c3_t), FadeIn(ov_note), run_time=1.4)
        self.play(Indicate(ov1, color=COLOR_AMBER), Indicate(ov2, color=COLOR_AMBER), run_time=1.2)
        self.wait(5.0)  # t = 17.2s

        # ------------------------------------------------------------------
        # Cue 2 (17.2s -> 26.4s): Embedding Model -> 3D Semantic Vector Space
        # ------------------------------------------------------------------
        self.play(FadeOut(srcs), FadeOut(doc_grp), FadeOut(chunks_grp), FadeOut(banner0), run_time=0.8)

        banner2 = make_pill(
            "EMBEDDING MODEL: Maps Language into Dense Vectors Where Similar Meanings Cluster",
            width=11.8,
            height=0.52,
            color=COLOR_CYAN,
            font_size=13,
            pos=UP * 2.25,
        )
        # Left fixed HUD panel showing Embedding Transformer
        emb_card = make_card(4.0, 2.7, accent_color=COLOR_CYAN, fill_color=COLOR_DARK).move_to(LEFT * 4.2 + DOWN * 0.15)
        emb_h = make_label("EMBEDDING TRANSFORMER", font_size=14, color=COLOR_CYAN).move_to(emb_card.get_top() + DOWN * 0.36)
        emb_in = make_pill("\"Reset OAuth API key...\"", width=3.4, height=0.48, color=COLOR_BLUE, font_size=12, pos=emb_card.get_center() + UP * 0.38)
        emb_arr = Arrow(emb_in.get_bottom(), emb_in.get_bottom() + DOWN * 0.45, color=COLOR_CYAN, buff=0.05)
        emb_vec = make_label("v = [0.24, -0.81, 0.59, ...]\n1,536-dim Dense Vector", font_size=12, color=COLOR_GREEN, line_spacing=1.2).move_to(emb_card.get_center() + DOWN * 0.65)
        emb_grp = VGroup(emb_card, emb_h, emb_in, emb_arr, emb_vec)

        self.add_fixed_in_frame_mobjects(banner2, emb_grp)
        self.play(FadeIn(banner2), FadeIn(emb_grp), run_time=1.3)

        # 3D Semantic Space on Right/Center-Right
        axes = ThreeDAxes(
            x_range=[-2.5, 2.5, 1],
            y_range=[-2.5, 2.5, 1],
            z_range=[-1.8, 1.8, 1],
            x_length=4.8,
            y_length=4.8,
            z_length=3.4,
            axis_config={"color": "#334155", "stroke_width": 1.6},
        ).shift(RIGHT * 2.0 + DOWN * 0.4)

        cluster_pts = [
            # Auth cluster (Cyan)
            (np.array([1.2, 1.1, 0.8]), COLOR_CYAN),
            (np.array([1.5, 0.8, 1.1]), COLOR_CYAN),
            (np.array([0.9, 1.3, 0.6]), COLOR_CYAN),
            # Billing cluster (Amber)
            (np.array([-1.3, 0.9, -0.5]), COLOR_AMBER),
            (np.array([-1.6, 1.2, -0.2]), COLOR_AMBER),
            (np.array([-1.0, 0.7, -0.8]), COLOR_AMBER),
            # RAG/ML cluster (Green)
            (np.array([0.3, -1.3, 0.7]), COLOR_GREEN),
            (np.array([0.7, -1.0, 1.0]), COLOR_GREEN),
            (np.array([-0.1, -1.5, 0.5]), COLOR_GREEN),
        ]
        spheres = VGroup(*[
            Sphere(radius=0.14, color=col, resolution=(12, 12)).move_to(axes.c2p(*pt))
            for pt, col in cluster_pts
        ])

        self.play(Create(axes), LaggedStart(*[FadeIn(sp, scale=0.5) for sp in spheres], lag_ratio=0.08), run_time=2.5)
        self.move_camera(phi=56 * DEGREES, theta=-28 * DEGREES, run_time=3.5)
        self.wait(1.1)  # t = 26.4s

        # ------------------------------------------------------------------
        # Cue 3 (26.4s -> 39.11s): Vector DB + HNSW Graph Connections
        # ------------------------------------------------------------------
        hnsw_edges = VGroup()
        # Connect points within and across clusters to depict HNSW navigable graph
        edge_pairs = [(0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (6, 7), (6, 8), (7, 8), (0, 6), (2, 3), (5, 8)]
        for i, j in edge_pairs:
            hnsw_edges.add(Line3D(spheres[i].get_center(), spheres[j].get_center(), color=COLOR_PURPLE, thickness=0.02))

        db_foot = make_pill(
            "VECTOR DATABASE (HNSW Graph + Text Payloads) -> Millisecond Lookup Across Millions of Chunks",
            width=11.8,
            height=0.52,
            color=COLOR_GREEN,
            font_size=12.8,
            pos=DOWN * 2.65,
        )
        self.add_fixed_in_frame_mobjects(db_foot)

        self.play(Create(hnsw_edges), FadeIn(db_foot, shift=UP * 0.15), run_time=2.4)
        self.move_camera(phi=64 * DEGREES, theta=-65 * DEGREES, run_time=5.5)
        self.play(Indicate(db_foot, color=COLOR_GREEN), run_time=1.2)
        self.wait(3.61)  # total ~ 39.11s
