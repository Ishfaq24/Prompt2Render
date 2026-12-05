import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene01(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # Universal Header
        header = make_header("PART 01 • THE LLM PROBLEM", "Knowledge Cutoffs & Hallucinations", COLOR_RED)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 8.2s): Strong LLM capabilities + Two Fatal Flaws banner
        # ------------------------------------------------------------------
        banner = make_pill(
            "STANDALONE LLMs: Impressive Reasoning — Yet Bound by Two Fatal Flaws",
            width=11.4,
            height=0.52,
            color=COLOR_BLUE,
            font_size=14,
            pos=UP * 2.25,
        )

        llm_card = make_card(4.2, 2.7, accent_color=COLOR_BLUE, fill_color=COLOR_DARK).move_to(LEFT * 3.1 + DOWN * 0.15)
        llm_title = make_label("PRETRAINED LLM", font_size=17, color=COLOR_BLUE).move_to(llm_card.get_top() + DOWN * 0.38)
        llm_sub = make_label("Autoregressive Transformer", font_size=12, color=COLOR_TEXT_MUTED).next_to(llm_title, DOWN, buff=0.1)

        cap_pills = VGroup(
            make_pill("Write & Debug Code", width=3.4, height=0.42, color=COLOR_CYAN, font_size=12),
            make_pill("Summarize Papers", width=3.4, height=0.42, color=COLOR_GREEN, font_size=12),
            make_pill("Multi-Step Reasoning", width=3.4, height=0.42, color=COLOR_PURPLE, font_size=12),
        ).arrange(DOWN, buff=0.14).move_to(llm_card.get_center() + DOWN * 0.25)

        flaw_card = make_card(4.8, 2.7, accent_color=COLOR_RED, fill_color=COLOR_DARK).move_to(RIGHT * 2.9 + DOWN * 0.15)
        flaw_title = make_label("TWO FATAL FLAWS", font_size=17, color=COLOR_RED).move_to(flaw_card.get_top() + DOWN * 0.38)
        flaw1 = make_pill("1. Frozen Knowledge Cutoff", width=4.1, height=0.55, color=COLOR_AMBER, font_size=13)
        flaw2 = make_pill("2. Confident Hallucinations", width=4.1, height=0.55, color=COLOR_RED, font_size=13)
        flaws_grp = VGroup(flaw1, flaw2).arrange(DOWN, buff=0.3).move_to(flaw_card.get_center() + DOWN * 0.2)

        self.play(FadeIn(banner), FadeIn(llm_card), FadeIn(llm_title), FadeIn(llm_sub), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.15) for p in cap_pills], lag_ratio=0.2), run_time=1.8)
        self.play(FadeIn(flaw_card), FadeIn(flaw_title), FadeIn(flaws_grp, shift=LEFT * 0.15), run_time=1.4)
        self.wait(3.0)  # t = 8.2s

        # ------------------------------------------------------------------
        # Cue 1 (8.2s -> 17.7s): Parametric Weights + Cutoff Wall vs Private Data
        # ------------------------------------------------------------------
        self.play(
            FadeOut(cap_pills), FadeOut(llm_sub), FadeOut(flaw_card), FadeOut(flaw_title), FadeOut(flaws_grp),
            FadeOut(banner),
            llm_card.animate.stretch_to_fit_width(3.8).stretch_to_fit_height(2.8).move_to(LEFT * 4.0 + UP * 0.15),
            run_time=1.0,
        )
        llm_title.move_to(llm_card.get_top() + DOWN * 0.35)

        banner1 = make_pill(
            "FLAW 1: Knowledge Is Frozen Inside Parametric Weights at Pretraining",
            width=11.4,
            height=0.52,
            color=COLOR_AMBER,
            font_size=14,
            pos=UP * 2.25,
        )

        # Matrix grid inside LLM card
        weights_tex = MathTex(r"W = \begin{bmatrix} w_{11} & \dots & w_{1n} \\ \vdots & \ddots & \vdots \\ w_{m1} & \dots & w_{mn} \end{bmatrix}", font_size=26, color=COLOR_CYAN)
        weights_tex.move_to(llm_card.get_center() + DOWN * 0.05)
        frozen_tag = make_label("FROZEN AT t = T0", font_size=12, color=COLOR_AMBER).move_to(llm_card.get_bottom() + UP * 0.35)

        # Cutoff wall
        wall_line = DashedLine(np.array([-0.7, 1.55, 0]), np.array([-0.7, -1.45, 0]), color=COLOR_RED, stroke_width=3.5, dash_length=0.18)
        wall_tag = make_pill("CUTOFF WALL", width=2.0, height=0.42, color=COLOR_RED, font_size=11, pos=np.array([-0.7, -1.78, 0]))

        # Live & Private Data on Right
        live_card = make_card(4.6, 2.8, accent_color=COLOR_GREEN, fill_color=COLOR_DARK).move_to(RIGHT * 3.4 + UP * 0.15)
        live_title = make_label("UNSEEN LIVE & PRIVATE DATA", font_size=15, color=COLOR_GREEN).move_to(live_card.get_top() + DOWN * 0.35)
        live_items = VGroup(
            make_pill("Yesterday's Breaking News", width=3.9, height=0.46, color=COLOR_CYAN, font_size=12),
            make_pill("Internal Company Wikis & PDFs", width=3.9, height=0.46, color=COLOR_GREEN, font_size=12),
            make_pill("Live SQL & API Telemetry", width=3.9, height=0.46, color=COLOR_PURPLE, font_size=12),
        ).arrange(DOWN, buff=0.16).move_to(live_card.get_center() + DOWN * 0.2)

        blocked_arrow = Arrow(live_card.get_left(), wall_line.get_center() + RIGHT * 0.1, color=COLOR_RED, buff=0.1, stroke_width=3)
        blocked_x = make_label("BLOCKED", font_size=12, color=COLOR_RED).next_to(blocked_arrow, UP, buff=0.1)

        self.play(
            FadeIn(banner1),
            FadeIn(weights_tex),
            FadeIn(frozen_tag),
            Create(wall_line),
            FadeIn(wall_tag),
            FadeIn(live_card),
            FadeIn(live_title),
            LaggedStart(*[FadeIn(it, shift=LEFT * 0.15) for it in live_items], lag_ratio=0.15),
            run_time=2.2,
        )
        self.play(GrowArrow(blocked_arrow), FadeIn(blocked_x), run_time=1.0)
        self.play(Indicate(wall_line, color=COLOR_RED), Indicate(frozen_tag, color=COLOR_AMBER), run_time=1.2)
        self.wait(4.1)  # t = 17.7s

        # ------------------------------------------------------------------
        # Cue 2 (17.7s -> 28.3s): Autoregressive Next-Token Fabrication (Hallucination)
        # ------------------------------------------------------------------
        self.play(
            FadeOut(banner1), FadeOut(wall_line), FadeOut(wall_tag),
            FadeOut(live_card), FadeOut(live_title), FadeOut(live_items),
            FadeOut(blocked_arrow), FadeOut(blocked_x),
            FadeOut(weights_tex), FadeOut(frozen_tag),
            llm_card.animate.stretch_to_fit_width(3.6).stretch_to_fit_height(2.2).move_to(ORIGIN + UP * 0.25),
            run_time=1.0,
        )
        llm_title.move_to(llm_card.get_top() + DOWN * 0.32)

        banner2 = make_pill(
            "FLAW 2: Autoregressive Next-Token Prediction Fabricates Confident Hallucinations",
            width=11.8,
            height=0.52,
            color=COLOR_RED,
            font_size=13.5,
            pos=UP * 2.25,
        )
        prob_tex = MathTex(r"P(w_t \mid w_{<t}) \rightarrow \text{Plausible Guess}", font_size=24, color=COLOR_CYAN).move_to(llm_card.get_center() + DOWN * 0.2)

        query_box = make_pill("Prompt: \"What is Q4 refund cap?\"", width=3.9, height=0.75, color=COLOR_BLUE, font_size=13, pos=LEFT * 4.5 + UP * 0.25)
        arr_q = Arrow(query_box.get_right(), llm_card.get_left(), color=COLOR_BLUE, buff=0.12)

        hal_box = make_card(4.0, 1.8, accent_color=COLOR_RED, fill_color="#220A12").move_to(RIGHT * 4.4 + UP * 0.25)
        hal_head = make_label("HALLUCINATED OUTPUT", font_size=14, color=COLOR_RED).move_to(hal_box.get_top() + DOWN * 0.34)
        hal_body = make_label("\"Policy allows $5,000 cap...\"\n(Invented Fact • 99% Confident)", font_size=12, color=WHITE, line_spacing=1.2).move_to(hal_box.get_center() + DOWN * 0.18)
        arr_h = Arrow(llm_card.get_right(), hal_box.get_left(), color=COLOR_RED, buff=0.12)

        self.play(FadeIn(banner2), FadeIn(prob_tex), run_time=1.0)
        self.play(FadeIn(query_box, shift=RIGHT * 0.2), GrowArrow(arr_q), run_time=1.2)
        self.play(GrowArrow(arr_h), FadeIn(hal_box), FadeIn(hal_head), FadeIn(hal_body), run_time=1.5)
        self.play(Circumscribe(hal_box, color=COLOR_RED, time_width=0.6), run_time=1.4)
        self.wait(4.5)  # t = 28.3s

        # ------------------------------------------------------------------
        # Cue 3 (28.3s -> 37.6s): Why Retraining / Fine-Tuning Fails to Scale
        # ------------------------------------------------------------------
        self.play(
            FadeOut(banner2), FadeOut(query_box), FadeOut(arr_q),
            FadeOut(llm_card), FadeOut(llm_title), FadeOut(prob_tex),
            FadeOut(arr_h), FadeOut(hal_box), FadeOut(hal_head), FadeOut(hal_body),
            run_time=0.8,
        )

        banner3 = make_pill(
            "WHY NOT RETRAIN? Full Fine-Tuning Is Slow, Expensive & Lacks Citations",
            width=11.4,
            height=0.52,
            color=COLOR_AMBER,
            font_size=14,
            pos=UP * 2.25,
        )

        c1 = make_card(3.4, 2.3, accent_color=COLOR_RED, fill_color=COLOR_DARK).move_to(LEFT * 4.0 + DOWN * 0.1)
        c1_t = make_label("PROHIBITIVE COST", font_size=15, color=COLOR_RED).move_to(c1.get_top() + DOWN * 0.4)
        c1_b = make_label("Thousands of GPU hours\nfor every doc update", font_size=13, color=COLOR_TEXT_MUTED, line_spacing=1.2).move_to(c1.get_center() + DOWN * 0.15)

        c2 = make_card(3.4, 2.3, accent_color=COLOR_AMBER, fill_color=COLOR_DARK).move_to(ORIGIN + DOWN * 0.1)
        c2_t = make_label("IMMEDIATE STALENESS", font_size=15, color=COLOR_AMBER).move_to(c2.get_top() + DOWN * 0.4)
        c2_b = make_label("Knowledge freezes again\nthe moment training ends", font_size=13, color=COLOR_TEXT_MUTED, line_spacing=1.2).move_to(c2.get_center() + DOWN * 0.15)

        c3 = make_card(3.4, 2.3, accent_color=COLOR_PURPLE, fill_color=COLOR_DARK).move_to(RIGHT * 4.0 + DOWN * 0.1)
        c3_t = make_label("ZERO CITATIONS", font_size=15, color=COLOR_PURPLE).move_to(c3.get_top() + DOWN * 0.4)
        c3_b = make_label("No source trail or\nauditable provenance", font_size=13, color=COLOR_TEXT_MUTED, line_spacing=1.2).move_to(c3.get_center() + DOWN * 0.15)

        cards = VGroup(VGroup(c1, c1_t, c1_b), VGroup(c2, c2_t, c2_b), VGroup(c3, c3_t, c3_b))

        self.play(FadeIn(banner3), LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.25), run_time=2.2)
        self.wait(6.3)  # t = 37.6s

        # ------------------------------------------------------------------
        # Cue 4 (37.6s -> 46.15s): Bridge Frozen Reasoning with Live Truth -> RAG
        # ------------------------------------------------------------------
        self.play(FadeOut(banner3), FadeOut(cards), run_time=0.8)

        left_b = make_pill("Frozen LLM Reasoning", width=3.8, height=0.85, color=COLOR_BLUE, font_size=16, pos=LEFT * 3.9 + UP * 0.5)
        right_b = make_pill("Live Verifiable Truth", width=3.8, height=0.85, color=COLOR_GREEN, font_size=16, pos=RIGHT * 3.9 + UP * 0.5)
        bridge = DoubleArrow(left_b.get_right(), right_b.get_left(), color=COLOR_CYAN, stroke_width=4, buff=0.15)
        bridge_lbl = make_label("GROUNDING BRIDGE", font_size=12, color=COLOR_CYAN).next_to(bridge, UP, buff=0.12)

        hero = make_card(9.6, 1.3, accent_color=COLOR_CYAN, fill_color="#091D2C", stroke_width=2.5).move_to(DOWN * 1.4)
        hero_t = make_label("RETRIEVAL-AUGMENTED GENERATION (RAG)", font_size=24, color=COLOR_CYAN).move_to(hero.get_center() + UP * 0.18)
        hero_s = make_label("Dynamic external knowledge meets neural reasoning — with zero retraining.", font_size=14, color=WHITE).move_to(hero.get_center() + DOWN * 0.26)

        self.play(FadeIn(left_b), FadeIn(right_b), GrowArrow(bridge), FadeIn(bridge_lbl), run_time=1.6)
        self.play(FadeIn(hero, scale=0.95), FadeIn(hero_t), FadeIn(hero_s), run_time=1.4)
        self.play(Indicate(hero, color=COLOR_CYAN), run_time=1.2)
        self.wait(3.55)  # total ~ 46.15s
