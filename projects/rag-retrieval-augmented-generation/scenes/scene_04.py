import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene04(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES)

        header = make_header("PART 04 • SEMANTIC RETRIEVAL", "Cosine Similarity & Hybrid Search", COLOR_CYAN)
        self.add_fixed_in_frame_mobjects(header)
        self.play(FadeIn(header, shift=DOWN * 0.12), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 7.6s): Query Embedding into the Same Vector Space
        # ------------------------------------------------------------------
        banner0 = make_pill(
            "RUNTIME RETRIEVAL: Embed the User Query with the Exact Same Model",
            width=11.4,
            height=0.52,
            color=COLOR_CYAN,
            font_size=13.5,
            pos=UP * 2.25,
        )

        q_card = make_card(4.2, 2.3, accent_color=COLOR_BLUE, fill_color=COLOR_DARK).move_to(LEFT * 4.1 + UP * 0.35)
        q_h = make_label("USER QUERY -> VECTOR q", font_size=14, color=COLOR_BLUE).move_to(q_card.get_top() + DOWN * 0.35)
        q_txt = make_label("\"How does OAuth token\nrotation work?\"", font_size=13, color=WHITE, line_spacing=1.2).move_to(q_card.get_center() + UP * 0.12)
        q_vec = make_label("q = [0.26, -0.79, 0.61, ...]", font_size=12, color=COLOR_CYAN).move_to(q_card.get_bottom() + UP * 0.36)
        q_grp = VGroup(q_card, q_h, q_txt, q_vec)

        self.add_fixed_in_frame_mobjects(banner0, q_grp)

        # 3D Axes & Vector Space on Right
        axes = ThreeDAxes(
            x_range=[-0.5, 3.0, 1],
            y_range=[-0.5, 3.0, 1],
            z_range=[-0.5, 2.5, 1],
            x_length=4.5,
            y_length=4.5,
            z_length=3.2,
            axis_config={"color": "#334155", "stroke_width": 1.6},
        ).shift(RIGHT * 2.1 + DOWN * 0.5)

        origin_pt = axes.c2p(0, 0, 0)
        q_end = axes.c2p(2.2, 1.8, 1.5)
        d1_end = axes.c2p(2.4, 1.5, 1.4)   # Close match
        d2_end = axes.c2p(0.4, 2.3, 0.3)   # Farther doc

        vec_q = Arrow3D(start=origin_pt, end=q_end, color=COLOR_CYAN)
        vec_d1 = Arrow3D(start=origin_pt, end=d1_end, color=COLOR_GREEN)
        vec_d2 = Arrow3D(start=origin_pt, end=d2_end, color=COLOR_AMBER)

        self.play(FadeIn(banner0), FadeIn(q_grp), Create(axes), run_time=1.8)
        self.play(FadeIn(vec_q), FadeIn(vec_d1), FadeIn(vec_d2), run_time=1.8)
        self.move_camera(phi=56 * DEGREES, theta=-30 * DEGREES, run_time=2.5)
        self.wait(0.7)  # t = 7.6s

        # ------------------------------------------------------------------
        # Cue 1 (7.6s -> 17.0s): Cosine Similarity Formula & Angular Distance
        # ------------------------------------------------------------------
        cos_card = make_card(4.2, 2.2, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(LEFT * 4.1 + DOWN * 2.05)
        cos_title = make_label("COSINE SIMILARITY (Angle θ)", font_size=13.5, color=COLOR_GREEN).move_to(cos_card.get_top() + DOWN * 0.32)
        cos_math = MathTex(
            r"\cos(\theta) = \frac{\vec{q} \cdot \vec{d}}{\|\vec{q}\| \, \|\vec{d}\|}",
            font_size=28,
            color=WHITE,
        ).move_to(cos_card.get_center() + DOWN * 0.05)
        cos_scores = make_label("d1 (small θ): 0.94  ✓   |   d2 (large θ): 0.21", font_size=11.5, color=COLOR_CYAN).move_to(cos_card.get_bottom() + UP * 0.28)
        cos_grp = VGroup(cos_card, cos_title, cos_math, cos_scores)

        # Highlight cone / line connecting q and d1 in 3D
        sim_arc = Line3D(q_end * 0.65 + origin_pt * 0.35, d1_end * 0.65 + origin_pt * 0.35, color=COLOR_GREEN, thickness=0.03)
        far_arc = Line3D(q_end * 0.55 + origin_pt * 0.45, d2_end * 0.55 + origin_pt * 0.45, color=COLOR_RED, thickness=0.02)

        self.add_fixed_in_frame_mobjects(cos_grp)
        self.play(FadeIn(cos_grp, shift=UP * 0.15), Create(sim_arc), Create(far_arc), run_time=2.2)
        self.move_camera(phi=52 * DEGREES, theta=-55 * DEGREES, run_time=5.0)
        self.play(Indicate(cos_scores, color=COLOR_GREEN), run_time=1.2)
        self.wait(1.0)  # t = 17.0s

        # ------------------------------------------------------------------
        # Cue 2 (17.0s -> 22.3s): Blind Spot of Pure Semantic Search
        # ------------------------------------------------------------------
        self.play(
            FadeOut(axes), FadeOut(vec_q), FadeOut(vec_d1), FadeOut(vec_d2),
            FadeOut(sim_arc), FadeOut(far_arc),
            FadeOut(q_grp), FadeOut(cos_grp), FadeOut(banner0),
            run_time=0.8,
        )

        blind_banner = make_pill(
            "LIMITATION: Pure Dense Vectors Can Miss Exact Codes, Acronyms & Rare IDs",
            width=11.8,
            height=0.52,
            color=COLOR_AMBER,
            font_size=13.5,
            pos=UP * 2.25,
        )
        ex_card = make_card(9.2, 2.2, accent_color=COLOR_RED, fill_color=COLOR_DARK).move_to(DOWN * 0.1)
        ex_h = make_label("EXACT-MATCH BLIND SPOTS IN DENSE EMBEDDINGS", font_size=15, color=COLOR_RED).move_to(ex_card.get_top() + DOWN * 0.4)
        ex_items = VGroup(
            make_pill("Error Code: ERR_409_X", width=2.7, height=0.55, color=COLOR_AMBER, font_size=12.5),
            make_pill("Part SKU: XK-9940-B", width=2.7, height=0.55, color=COLOR_CYAN, font_size=12.5),
            make_pill("Statute: Sec. 402(b)", width=2.7, height=0.55, color=COLOR_PURPLE, font_size=12.5),
        ).arrange(RIGHT, buff=0.3).move_to(ex_card.get_center() + DOWN * 0.25)
        blind_grp = VGroup(blind_banner, ex_card, ex_h, ex_items)

        self.add_fixed_in_frame_mobjects(blind_grp)
        self.play(FadeIn(blind_grp), run_time=1.5)
        self.play(Indicate(ex_items, color=COLOR_RED), run_time=1.2)
        self.wait(1.8)  # t = 22.3s

        # ------------------------------------------------------------------
        # Cue 3 (22.3s -> 38.09s): Hybrid Search (Dense + BM25) -> RRF -> Reranker
        # ------------------------------------------------------------------
        self.play(FadeOut(blind_grp), run_time=0.7)

        hyb_banner = make_pill(
            "PRODUCTION HYBRID RETRIEVAL: Dense + BM25 + Reciprocal Rank Fusion + Reranking",
            width=12.0,
            height=0.52,
            color=COLOR_GREEN,
            font_size=13,
            pos=UP * 2.25,
        )

        q_node = make_pill("Query", width=1.6, height=0.8, color=COLOR_BLUE, font_size=14, pos=LEFT * 5.2 + DOWN * 0.1)

        dense_box = make_card(3.0, 1.15, accent_color=COLOR_CYAN, fill_color=COLOR_DARK).move_to(LEFT * 2.0 + UP * 0.8)
        dense_t = make_label("DENSE VECTOR\nSemantic Meaning", font_size=12.5, color=COLOR_CYAN, line_spacing=1.2).move_to(dense_box)

        bm25_box = make_card(3.0, 1.15, accent_color=COLOR_AMBER, fill_color=COLOR_DARK).move_to(LEFT * 2.0 + DOWN * 1.0)
        bm25_t = make_label("SPARSE BM25\nExact Keywords", font_size=12.5, color=COLOR_AMBER, line_spacing=1.2).move_to(bm25_box)

        rrf_box = make_card(2.6, 1.9, accent_color=COLOR_PURPLE, fill_color=COLOR_DARK).move_to(RIGHT * 1.45 + DOWN * 0.1)
        rrf_t = make_label("RRF FUSION", font_size=14, color=COLOR_PURPLE).move_to(rrf_box.get_top() + DOWN * 0.38)
        rrf_f = MathTex(r"\sum \frac{1}{k + r_i}", font_size=26, color=WHITE).move_to(rrf_box.get_center() + DOWN * 0.18)

        rerank_box = make_card(2.65, 1.9, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 4.75 + DOWN * 0.1)
        rerank_t = make_label("CROSS-ENCODER\nRERANKER", font_size=13.5, color=COLOR_GREEN, line_spacing=1.15).move_to(rerank_box.get_center() + UP * 0.28)
        rerank_s = make_label("Top-K Precision", font_size=12, color=WHITE).move_to(rerank_box.get_center() + DOWN * 0.45)

        a_qd = Arrow(q_node.get_right(), dense_box.get_left(), color=COLOR_CYAN, buff=0.08)
        a_qb = Arrow(q_node.get_right(), bm25_box.get_left(), color=COLOR_AMBER, buff=0.08)
        a_dr = Arrow(dense_box.get_right(), rrf_box.get_left() + UP * 0.35, color=COLOR_CYAN, buff=0.08)
        a_br = Arrow(bm25_box.get_right(), rrf_box.get_left() + DOWN * 0.35, color=COLOR_AMBER, buff=0.08)
        a_rk = Arrow(rrf_box.get_right(), rerank_box.get_left(), color=COLOR_GREEN, buff=0.08)

        foot = make_pill(
            "RESULT: Recall of Dense Search + Precision of Exact Keywords + Deep Cross-Attention Scoring",
            width=11.6,
            height=0.5,
            color=COLOR_CYAN,
            font_size=12.5,
            pos=DOWN * 2.45,
        )

        hyb_grp = VGroup(
            hyb_banner, q_node,
            dense_box, dense_t, bm25_box, bm25_t,
            rrf_box, rrf_t, rrf_f,
            rerank_box, rerank_t, rerank_s,
            a_qd, a_qb, a_dr, a_br, a_rk, foot,
        )
        self.add_fixed_in_frame_mobjects(hyb_grp)

        self.play(FadeIn(hyb_banner), FadeIn(q_node), run_time=1.0)
        self.play(GrowArrow(a_qd), GrowArrow(a_qb), FadeIn(dense_box), FadeIn(dense_t), FadeIn(bm25_box), FadeIn(bm25_t), run_time=2.2)
        self.play(GrowArrow(a_dr), GrowArrow(a_br), FadeIn(rrf_box), FadeIn(rrf_t), FadeIn(rrf_f), run_time=2.2)
        self.play(GrowArrow(a_rk), FadeIn(rerank_box), FadeIn(rerank_t), FadeIn(rerank_s), FadeIn(foot), run_time=2.2)
        self.play(Indicate(rerank_box, color=COLOR_GREEN), Indicate(foot, color=COLOR_CYAN), run_time=1.5)
        self.wait(5.99)  # total ~ 38.09s
