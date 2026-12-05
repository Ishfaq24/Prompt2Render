import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene02(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        header = make_header("PART 02 • CORE PARADIGM", "Decoupling Reasoning from Memory", COLOR_CYAN)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 6.2s): Reasoning Engine vs External Factual Memory
        # ------------------------------------------------------------------
        banner0 = make_pill(
            "ARCHITECTURAL SEPARATION: Parametric Reasoning + Non-Parametric Memory",
            width=11.4,
            height=0.52,
            color=COLOR_CYAN,
            font_size=14,
            pos=UP * 2.25,
        )

        left_box = make_card(5.2, 3.0, accent_color=COLOR_BLUE, fill_color=COLOR_DARK).move_to(LEFT * 3.1 + DOWN * 0.15)
        left_h = make_label("REASONING ENGINE (LLM)", font_size=16, color=COLOR_BLUE).move_to(left_box.get_top() + DOWN * 0.4)
        left_s = make_label("Parametric Weights\n• Logic & Synthesis\n• Language Fluency", font_size=13, color=WHITE, line_spacing=1.3).move_to(left_box.get_center() + DOWN * 0.15)

        right_box = make_card(5.2, 3.0, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 3.1 + DOWN * 0.15)
        right_h = make_label("FACTUAL MEMORY (STORE)", font_size=16, color=COLOR_GREEN).move_to(right_box.get_top() + DOWN * 0.4)
        right_s = make_label("Non-Parametric Index\n• Instant Updates\n• Verifiable Sources", font_size=13, color=WHITE, line_spacing=1.3).move_to(right_box.get_center() + DOWN * 0.15)

        plus_sym = make_label("+", font_size=34, color=COLOR_CYAN).move_to(DOWN * 0.15)

        self.play(
            FadeIn(banner0),
            FadeIn(left_box), FadeIn(left_h), FadeIn(left_s),
            FadeIn(right_box), FadeIn(right_h), FadeIn(right_s),
            FadeIn(plus_sym),
            run_time=1.8,
        )
        self.wait(3.6)  # t = 6.2s

        # ------------------------------------------------------------------
        # Cue 1 (6.2s -> 12.6s): Closed-Book Exam Analogy
        # ------------------------------------------------------------------
        self.play(
            FadeOut(left_box), FadeOut(left_h), FadeOut(left_s),
            FadeOut(right_box), FadeOut(right_h), FadeOut(right_s),
            FadeOut(plus_sym), FadeOut(banner0),
            run_time=0.7,
        )

        cb_card = make_card(4.8, 3.2, accent_color=COLOR_AMBER, fill_color=COLOR_DARK).move_to(LEFT * 3.3 + UP * 0.15)
        cb_title = make_label("TRADITIONAL LLM: CLOSED-BOOK EXAM", font_size=15, color=COLOR_AMBER).move_to(cb_card.get_top() + DOWN * 0.4)
        cb_body = make_label(
            "• Relies solely on memorized weights\n• Zero access to external documents\n• Guesses when memory is blurry",
            font_size=13,
            color=COLOR_TEXT_MUTED,
            line_spacing=1.35,
        ).move_to(cb_card.get_center() + DOWN * 0.15)
        cb_badge = make_pill("MEMORY ONLY", width=2.8, height=0.44, color=COLOR_RED, font_size=12, pos=cb_card.get_bottom() + DOWN * 0.45)

        self.play(FadeIn(cb_card), FadeIn(cb_title), FadeIn(cb_body), FadeIn(cb_badge), run_time=1.6)
        self.wait(4.1)  # t = 12.6s

        # ------------------------------------------------------------------
        # Cue 2 (12.6s -> 19.8s): Open-Book Exam Analogy
        # ------------------------------------------------------------------
        ob_card = make_card(4.8, 3.2, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 3.3 + UP * 0.15)
        ob_title = make_label("RAG PIPELINE: OPEN-BOOK EXAM", font_size=15, color=COLOR_GREEN).move_to(ob_card.get_top() + DOWN * 0.4)
        ob_body = make_label(
            "• Instant research assistant (Retriever)\n• Reads live curated passages first\n• Grounds every claim in evidence",
            font_size=13,
            color=WHITE,
            line_spacing=1.35,
        ).move_to(ob_card.get_center() + DOWN * 0.15)
        ob_badge = make_pill("REASONING + LIVE LIBRARY", width=3.6, height=0.44, color=COLOR_GREEN, font_size=12, pos=ob_card.get_bottom() + DOWN * 0.45)

        vs_lbl = make_label("VS", font_size=22, color=COLOR_CYAN).move_to(UP * 0.15)

        self.play(FadeIn(vs_lbl), FadeIn(ob_card), FadeIn(ob_title), FadeIn(ob_body), FadeIn(ob_badge), run_time=1.8)
        self.play(Circumscribe(ob_card, color=COLOR_GREEN, time_width=0.6), run_time=1.0)
        self.wait(4.4)  # t = 19.8s

        # ------------------------------------------------------------------
        # Cue 3 (19.8s -> 36.34s): 4-Stage Runtime Workflow (Query -> Retrieve -> Augment -> Generate)
        # ------------------------------------------------------------------
        self.play(
            FadeOut(cb_card), FadeOut(cb_title), FadeOut(cb_body), FadeOut(cb_badge),
            FadeOut(ob_card), FadeOut(ob_title), FadeOut(ob_body), FadeOut(ob_badge),
            FadeOut(vs_lbl),
            run_time=0.8,
        )

        banner3 = make_pill(
            "THE 4-STAGE RUNTIME RAG LOOP",
            width=11.4,
            height=0.52,
            color=COLOR_CYAN,
            font_size=15,
            pos=UP * 2.25,
        )

        # 4 horizontal stage cards
        xs = [-4.65, -1.55, 1.55, 4.65]
        specs = [
            ("1. QUERY", "User asks a\nquestion", COLOR_BLUE),
            ("2. RETRIEVE", "Search external\nvector store", COLOR_PURPLE),
            ("3. AUGMENT", "Inject chunks\ninto prompt", COLOR_AMBER),
            ("4. GENERATE", "Cited, grounded\nLLM answer", COLOR_GREEN),
        ]

        stage_groups = []
        for x, (stitle, sdesc, scol) in zip(xs, specs):
            card = make_card(2.55, 2.35, accent_color=scol, fill_color=COLOR_DARK).move_to(np.array([x, 0.25, 0]))
            t_lbl = make_label(stitle, font_size=15, color=scol).move_to(card.get_top() + DOWN * 0.42)
            d_lbl = make_label(sdesc, font_size=13, color=WHITE, line_spacing=1.25).move_to(card.get_center() + DOWN * 0.2)
            stage_groups.append(VGroup(card, t_lbl, d_lbl))

        arrows = [
            Arrow(stage_groups[i].get_right(), stage_groups[i + 1].get_left(), color=COLOR_CYAN, buff=0.08, stroke_width=2.5)
            for i in range(3)
        ]

        # Bottom knowledge base bar feeding Stage 2
        kb_bar = make_pill(
            "EXTERNAL KNOWLEDGE BASE  (Docs • Wikis • Vector DB • Live APIs)",
            width=10.6,
            height=0.56,
            color=COLOR_PURPLE,
            font_size=13.5,
            pos=DOWN * 2.05,
        )
        kb_arrow = Arrow(kb_bar.get_top() + LEFT * 1.55, stage_groups[1].get_bottom(), color=COLOR_PURPLE, buff=0.1, stroke_width=2.5)

        self.play(FadeIn(banner3), run_time=0.6)
        self.play(FadeIn(kb_bar), run_time=0.7)

        # Reveal step-by-step aligned to narration
        self.play(FadeIn(stage_groups[0], shift=UP * 0.15), run_time=1.3)  # Query
        self.wait(1.0)
        self.play(GrowArrow(arrows[0]), GrowArrow(kb_arrow), FadeIn(stage_groups[1], shift=UP * 0.15), run_time=1.8)  # Retrieve
        self.wait(1.5)
        self.play(GrowArrow(arrows[1]), FadeIn(stage_groups[2], shift=UP * 0.15), run_time=1.8)  # Augment
        self.wait(1.5)
        self.play(GrowArrow(arrows[2]), FadeIn(stage_groups[3], shift=UP * 0.15), run_time=1.8)  # Generate

        # Animated pulse traveling across all 4 stages
        dot = Dot(radius=0.11, color=COLOR_CYAN).move_to(stage_groups[0].get_bottom() + UP * 0.25)
        self.play(FadeIn(dot), run_time=0.3)
        for i in range(1, 4):
            self.play(dot.animate.move_to(stage_groups[i].get_bottom() + UP * 0.25), run_time=0.9)
        self.play(FadeOut(dot), Indicate(stage_groups[3][0], color=COLOR_GREEN), run_time=1.0)
        self.wait(1.54)  # total ~ 36.34s
