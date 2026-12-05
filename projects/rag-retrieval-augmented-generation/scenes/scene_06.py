import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene06(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        header = make_header("PART 06 • PRODUCTION & EVOLUTION", "Pitfalls, RAG Triad & Agentic RAG", COLOR_AMBER)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 7.2s): Prototype vs Production Engineering
        # ------------------------------------------------------------------
        banner0 = make_pill(
            "FROM PROTOTYPE TO PRODUCTION: Reliability Requires Disciplined Engineering",
            width=11.6,
            height=0.52,
            color=COLOR_AMBER,
            font_size=13.5,
            pos=UP * 2.25,
        )

        p_left = make_card(4.6, 2.3, accent_color=COLOR_BLUE, fill_color=COLOR_DARK).move_to(LEFT * 3.1 + DOWN * 0.1)
        p_lt = make_label("AFTERNOON PROTOTYPE", font_size=15, color=COLOR_BLUE).move_to(p_left.get_top() + DOWN * 0.4)
        p_lb = make_label("• Fixed 500-char split\n• Naive top-3 cosine\n• Unverified answers", font_size=13, color=COLOR_TEXT_MUTED, line_spacing=1.3).move_to(p_left.get_center() + DOWN * 0.15)

        p_right = make_card(4.6, 2.3, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 3.1 + DOWN * 0.1)
        p_rt = make_label("PRODUCTION RAG", font_size=15, color=COLOR_GREEN).move_to(p_right.get_top() + DOWN * 0.4)
        p_rb = make_label("• Structure-aware chunking\n• Hybrid + Reranking\n• Continuous eval & sync", font_size=13, color=WHITE, line_spacing=1.3).move_to(p_right.get_center() + DOWN * 0.15)

        arr_evo = Arrow(p_left.get_right(), p_right.get_left(), color=COLOR_AMBER, buff=0.15, stroke_width=3.5)

        self.play(FadeIn(banner0), FadeIn(p_left), FadeIn(p_lt), FadeIn(p_lb), run_time=1.8)
        self.play(GrowArrow(arr_evo), FadeIn(p_right), FadeIn(p_rt), FadeIn(p_rb), run_time=2.0)
        self.wait(2.6)  # t = 7.2s

        # ------------------------------------------------------------------
        # Cue 1 (7.2s -> 19.1s): Three Common Failure Modes
        # ------------------------------------------------------------------
        self.play(
            FadeOut(banner0), FadeOut(p_left), FadeOut(p_lt), FadeOut(p_lb),
            FadeOut(arr_evo), FadeOut(p_right), FadeOut(p_rt), FadeOut(p_rb),
            run_time=0.8,
        )

        banner1 = make_pill(
            "COMMON PRODUCTION FAILURE MODES",
            width=11.4,
            height=0.52,
            color=COLOR_RED,
            font_size=14,
            pos=UP * 2.25,
        )

        f1 = make_card(3.5, 2.6, accent_color=COLOR_RED, fill_color=COLOR_DARK).move_to(LEFT * 4.0 + DOWN * 0.15)
        f1_t = make_label("1. BROKEN CHUNKS", font_size=14, color=COLOR_RED).move_to(f1.get_top() + DOWN * 0.4)
        f1_b = make_label("Splitting tables or code\nblocks mid-row destroys\nstructural meaning.", font_size=12.5, color=COLOR_TEXT_MUTED, line_spacing=1.25).move_to(f1.get_center() + DOWN * 0.15)

        f2 = make_card(3.5, 2.6, accent_color=COLOR_AMBER, fill_color=COLOR_DARK).move_to(ORIGIN + DOWN * 0.15)
        f2_t = make_label("2. LOST IN THE MIDDLE", font_size=14, color=COLOR_AMBER).move_to(f2.get_top() + DOWN * 0.4)
        f2_b = make_label("Stuffing noisy chunks\ncauses LLMs to overlook\nfacts buried in the middle.", font_size=12.5, color=COLOR_TEXT_MUTED, line_spacing=1.25).move_to(f2.get_center() + DOWN * 0.15)

        f3 = make_card(3.5, 2.6, accent_color=COLOR_PURPLE, fill_color=COLOR_DARK).move_to(RIGHT * 4.0 + DOWN * 0.15)
        f3_t = make_label("3. STALE INDEX", font_size=14, color=COLOR_PURPLE).move_to(f3.get_top() + DOWN * 0.4)
        f3_b = make_label("Source documents update\nwhile vector embeddings\nserve outdated truth.", font_size=12.5, color=COLOR_TEXT_MUTED, line_spacing=1.25).move_to(f3.get_center() + DOWN * 0.15)

        fails = VGroup(VGroup(f1, f1_t, f1_b), VGroup(f2, f2_t, f2_b), VGroup(f3, f3_t, f3_b))

        self.play(FadeIn(banner1), run_time=0.6)
        for grp in fails:
            self.play(FadeIn(grp, shift=UP * 0.15), run_time=2.3)
            self.wait(0.8)
        self.play(Indicate(f2, color=COLOR_AMBER), run_time=1.2)
        # t = 19.1s

        # ------------------------------------------------------------------
        # Cue 2 (19.1s -> 27.8s): The RAG Triad Evaluation Framework
        # ------------------------------------------------------------------
        self.play(FadeOut(banner1), FadeOut(fails), run_time=0.7)

        banner2 = make_pill(
            "EVALUATION FRAMEWORK: The RAG Triad",
            width=11.4,
            height=0.52,
            color=COLOR_CYAN,
            font_size=14,
            pos=UP * 2.25,
        )

        v_q = np.array([0.0, 1.15, 0.0])
        v_c = np.array([-3.2, -1.55, 0.0])
        v_a = np.array([3.2, -1.55, 0.0])

        e_qc = Line(v_q, v_c, color=COLOR_CYAN, stroke_width=3.5)
        e_ca = Line(v_c, v_a, color=COLOR_GREEN, stroke_width=3.5)
        e_qa = Line(v_q, v_a, color=COLOR_PURPLE, stroke_width=3.5)

        n_q = make_pill("USER QUERY", width=2.4, height=0.55, color=COLOR_BLUE, font_size=13, pos=v_q)
        n_c = make_pill("RETRIEVED CONTEXT", width=3.0, height=0.55, color=COLOR_AMBER, font_size=12.5, pos=v_c)
        n_a = make_pill("FINAL ANSWER", width=2.6, height=0.55, color=COLOR_GREEN, font_size=13, pos=v_a)

        m_cr = make_pill("1. Context Relevance", width=2.8, height=0.44, color=COLOR_CYAN, font_size=12, pos=np.array([-2.8, 0.05, 0.0]))
        m_gr = make_pill("2. Groundedness", width=2.6, height=0.44, color=COLOR_GREEN, font_size=12, pos=np.array([0.0, -2.2, 0.0]))
        m_ar = make_pill("3. Answer Relevance", width=2.8, height=0.44, color=COLOR_PURPLE, font_size=12, pos=np.array([2.8, 0.05, 0.0]))

        triad = VGroup(e_qc, e_ca, e_qa, n_q, n_c, n_a, m_cr, m_gr, m_ar)

        self.play(FadeIn(banner2), Create(e_qc), Create(e_ca), Create(e_qa), FadeIn(n_q), FadeIn(n_c), FadeIn(n_a), run_time=2.0)
        self.play(FadeIn(m_cr, shift=RIGHT * 0.1), run_time=1.3)
        self.play(FadeIn(m_gr, shift=UP * 0.1), run_time=1.3)
        self.play(FadeIn(m_ar, shift=LEFT * 0.1), run_time=1.3)
        self.wait(2.1)  # t = 27.8s

        # ------------------------------------------------------------------
        # Cue 3 (27.8s -> 40.46s): GraphRAG & Agentic RAG Self-Correction Loop
        # ------------------------------------------------------------------
        self.play(FadeOut(banner2), FadeOut(triad), run_time=0.8)

        banner3 = make_pill(
            "THE FRONTIER: GraphRAG Multi-Hop Reasoning & Agentic RAG Loops",
            width=11.6,
            height=0.52,
            color=COLOR_PURPLE,
            font_size=13.5,
            pos=UP * 2.25,
        )

        # Left panel: GraphRAG
        graph_card = make_card(4.5, 3.2, accent_color=COLOR_CYAN, fill_color=COLOR_DARK).move_to(LEFT * 3.7 + DOWN * 0.25)
        graph_h = make_label("GRAPHRAG", font_size=16, color=COLOR_CYAN).move_to(graph_card.get_top() + DOWN * 0.36)
        graph_s = make_label("Entity & Community Graphs\nfor Multi-Hop Synthesis", font_size=12, color=COLOR_TEXT_MUTED, line_spacing=1.15).move_to(graph_card.get_bottom() + UP * 0.42)

        # Mini knowledge graph inside GraphRAG card
        g_pts = [
            graph_card.get_center() + np.array([-1.0, 0.35, 0]),
            graph_card.get_center() + np.array([0.0, 0.75, 0]),
            graph_card.get_center() + np.array([1.0, 0.35, 0]),
            graph_card.get_center() + np.array([-0.5, -0.25, 0]),
            graph_card.get_center() + np.array([0.65, -0.25, 0]),
        ]
        g_edges = VGroup(*[
            Line(g_pts[i], g_pts[j], color=COLOR_BORDER, stroke_width=2.2)
            for i, j in [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4)]
        ])
        g_nodes = VGroup(*[
            Dot(pt, radius=0.14, color=col)
            for pt, col in zip(g_pts, [COLOR_CYAN, COLOR_PURPLE, COLOR_GREEN, COLOR_AMBER, COLOR_BLUE])
        ])

        # Right panel: Agentic RAG Loop
        agent_card = make_card(6.6, 3.2, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 2.4 + DOWN * 0.25)
        agent_h = make_label("AGENTIC RAG (SELF-CORRECTION LOOP)", font_size=15, color=COLOR_GREEN).move_to(agent_card.get_top() + DOWN * 0.36)

        st1 = make_pill("1. Rewrite Query", width=2.4, height=0.52, color=COLOR_BLUE, font_size=12, pos=agent_card.get_center() + np.array([-1.6, 0.35, 0]))
        st2 = make_pill("2. Retrieve Docs", width=2.4, height=0.52, color=COLOR_CYAN, font_size=12, pos=agent_card.get_center() + np.array([1.6, 0.35, 0]))
        st3 = make_pill("3. Grade Evidence", width=2.4, height=0.52, color=COLOR_AMBER, font_size=12, pos=agent_card.get_center() + np.array([1.6, -0.65, 0]))
        st4 = make_pill("4. Verified Answer", width=2.4, height=0.52, color=COLOR_GREEN, font_size=12, pos=agent_card.get_center() + np.array([-1.6, -0.65, 0]))

        la1 = Arrow(st1.get_right(), st2.get_left(), color=COLOR_CYAN, buff=0.08, stroke_width=2.2)
        la2 = Arrow(st2.get_bottom(), st3.get_top(), color=COLOR_AMBER, buff=0.08, stroke_width=2.2)
        la3 = Arrow(st3.get_left(), st4.get_right(), color=COLOR_GREEN, buff=0.08, stroke_width=2.2)
        la_loop = CurvedArrow(st3.get_top() + LEFT * 0.4, st1.get_bottom() + RIGHT * 0.4, angle=0.35, color=COLOR_RED, stroke_width=2.0)
        loop_lbl = make_label("Retry if Weak", font_size=10.5, color=COLOR_RED).move_to(agent_card.get_center() + DOWN * 0.15)

        self.play(
            FadeIn(banner3),
            FadeIn(graph_card), FadeIn(graph_h), FadeIn(graph_s), Create(g_edges), FadeIn(g_nodes),
            FadeIn(agent_card), FadeIn(agent_h),
            run_time=2.2,
        )
        self.play(FadeIn(st1), GrowArrow(la1), FadeIn(st2), run_time=1.8)
        self.play(GrowArrow(la2), FadeIn(st3), Create(la_loop), FadeIn(loop_lbl), run_time=2.0)
        self.play(GrowArrow(la3), FadeIn(st4), run_time=1.8)
        self.play(Indicate(st4, color=COLOR_GREEN), Indicate(g_nodes, color=COLOR_CYAN), run_time=1.4)
        self.wait(2.66)  # total ~ 40.46s
