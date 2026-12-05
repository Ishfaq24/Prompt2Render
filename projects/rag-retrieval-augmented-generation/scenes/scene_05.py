import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import *
from rag_theme import *


class Scene05(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        header = make_header("PART 05 • AUGMENT & GENERATE", "Context Assembly & Grounded Answers", COLOR_GREEN)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)

        # ------------------------------------------------------------------
        # Cue 0 (0.8s -> 4.9s): Top-K Reranked Chunks Enter Augmentation
        # ------------------------------------------------------------------
        banner0 = make_pill(
            "AUGMENTATION PHASE: Packaging Top-K Verified Evidence into the Prompt",
            width=11.4,
            height=0.52,
            color=COLOR_AMBER,
            font_size=13.5,
            pos=UP * 2.25,
        )
        k1 = make_pill("Chunk [1]: Score 0.96", width=3.2, height=0.58, color=COLOR_GREEN, font_size=13, pos=LEFT * 3.8 + UP * 0.2)
        k2 = make_pill("Chunk [2]: Score 0.91", width=3.2, height=0.58, color=COLOR_CYAN, font_size=13, pos=ORIGIN + UP * 0.2)
        k3 = make_pill("Chunk [3]: Score 0.88", width=3.2, height=0.58, color=COLOR_BLUE, font_size=13, pos=RIGHT * 3.8 + UP * 0.2)
        topk_grp = VGroup(k1, k2, k3)

        self.play(FadeIn(banner0), LaggedStart(*[FadeIn(k, shift=UP * 0.15) for k in topk_grp], lag_ratio=0.18), run_time=2.0)
        self.wait(2.1)  # t = 4.9s

        # ------------------------------------------------------------------
        # Cue 1 (4.9s -> 19.0s): 3-Part Structured Prompt Context Window
        # ------------------------------------------------------------------
        self.play(FadeOut(topk_grp), FadeOut(banner0), run_time=0.7)

        banner1 = make_pill(
            "STRUCTURED PROMPT TEMPLATE: Three Essential Layers Inside the Context Window",
            width=11.8,
            height=0.52,
            color=COLOR_CYAN,
            font_size=13,
            pos=UP * 2.25,
        )

        # Left column: Context Window container
        ctx_frame = make_card(5.4, 4.1, accent_color=COLOR_CYAN, fill_color=COLOR_DARK).move_to(LEFT * 3.4 + DOWN * 0.28)
        ctx_hdr = make_label("LLM CONTEXT WINDOW", font_size=14, color=COLOR_CYAN).move_to(ctx_frame.get_top() + DOWN * 0.3)

        p_sys = make_card(4.8, 0.9, accent_color=COLOR_PURPLE, fill_color="#161230").move_to(ctx_frame.get_center() + UP * 0.92)
        p_sys_t = make_label("1. SYSTEM GUARDRAILS\n\"Rely ONLY on provided context. Cite [ID].\"", font_size=11.5, color=COLOR_PURPLE, line_spacing=1.15).move_to(p_sys)

        p_chk = make_card(4.8, 1.2, accent_color=COLOR_GREEN, fill_color="#0A231E").move_to(ctx_frame.get_center() - UP * 0.22)
        p_chk_t = make_label("2. RETRIEVED CHUNKS [1..K]\n[1] Access tokens rotate every 15 min...\n[2] Refresh tokens valid for 7 days...", font_size=11, color=COLOR_GREEN, line_spacing=1.18).move_to(p_chk)

        p_usr = make_card(4.8, 0.8, accent_color=COLOR_BLUE, fill_color="#0D1E36").move_to(ctx_frame.get_center() + DOWN * 1.32)
        p_usr_t = make_label("3. USER QUERY\n\"How does OAuth token rotation work?\"", font_size=11.5, color=COLOR_BLUE, line_spacing=1.15).move_to(p_usr)

        self.play(FadeIn(banner1), FadeIn(ctx_frame), FadeIn(ctx_hdr), run_time=1.0)
        self.play(FadeIn(p_sys), FadeIn(p_sys_t), run_time=2.5)
        self.wait(1.5)
        self.play(FadeIn(p_chk), FadeIn(p_chk_t), run_time=3.0)
        self.wait(1.5)
        self.play(FadeIn(p_usr), FadeIn(p_usr_t), run_time=2.5)
        self.wait(1.4)  # t = 19.0s

        # ------------------------------------------------------------------
        # Cue 2 (19.0s -> 27.4s): LLM Shifts from Guessing -> Synthesizing Evidence
        # ------------------------------------------------------------------
        llm_box = make_card(2.6, 2.3, accent_color=COLOR_BLUE, fill_color=COLOR_DARK).move_to(RIGHT * 0.9 + DOWN * 0.28)
        llm_t = make_label("LLM\nGENERATOR", font_size=15, color=COLOR_BLUE, line_spacing=1.15).move_to(llm_box.get_top() + DOWN * 0.45)
        mode_bad = make_label("Guessing Weights", font_size=11.5, color=COLOR_RED).move_to(llm_box.get_center() + DOWN * 0.1)
        strike = Line(mode_bad.get_left() + LEFT * 0.08, mode_bad.get_right() + RIGHT * 0.08, color=COLOR_RED, stroke_width=2.5)
        mode_ok = make_label("Synthesizing\nPrompt Evidence", font_size=12, color=COLOR_GREEN, line_spacing=1.15).move_to(llm_box.get_bottom() + UP * 0.48)

        arr_ctx = Arrow(ctx_frame.get_right(), llm_box.get_left(), color=COLOR_CYAN, buff=0.1, stroke_width=3)

        self.play(GrowArrow(arr_ctx), FadeIn(llm_box), FadeIn(llm_t), FadeIn(mode_bad), run_time=1.8)
        self.play(Create(strike), FadeIn(mode_ok, shift=UP * 0.1), run_time=1.8)
        self.play(Indicate(llm_box, color=COLOR_GREEN), Indicate(p_chk, color=COLOR_GREEN), run_time=1.4)
        self.wait(3.4)  # t = 27.4s

        # ------------------------------------------------------------------
        # Cue 3 (27.4s -> 37.00s): Citation-Backed Answer + Safe Abstention
        # ------------------------------------------------------------------
        ans_box = make_card(3.75, 1.9, accent_color=COLOR_GREEN, fill_color="#09221A").move_to(RIGHT * 4.5 + UP * 0.72)
        ans_h = make_label("GROUNDED ANSWER", font_size=13.5, color=COLOR_GREEN).move_to(ans_box.get_top() + DOWN * 0.34)
        ans_b = make_label(
            "\"Access tokens rotate\nevery 15 minutes [1], and\nrefresh tokens last 7 days [2].\"",
            font_size=11.5,
            color=WHITE,
            line_spacing=1.22,
        ).move_to(ans_box.get_center() + DOWN * 0.15)

        abs_box = make_card(3.75, 1.75, accent_color=COLOR_AMBER, fill_color="#22190A").move_to(RIGHT * 4.5 + DOWN * 1.38)
        abs_h = make_label("MISSING EVIDENCE -> ABSTAIN", font_size=12.5, color=COLOR_AMBER).move_to(abs_box.get_top() + DOWN * 0.32)
        abs_b = make_label(
            "\"Insufficient context in\nknowledge base to verify.\"\n(Zero Hallucination)",
            font_size=11.5,
            color=COLOR_TEXT_MUTED,
            line_spacing=1.2,
        ).move_to(abs_box.get_center() + DOWN * 0.18)

        arr_out1 = Arrow(llm_box.get_right() + UP * 0.35, ans_box.get_left(), color=COLOR_GREEN, buff=0.1)
        arr_out2 = Arrow(llm_box.get_right() + DOWN * 0.35, abs_box.get_left(), color=COLOR_AMBER, buff=0.1)

        self.play(
            GrowArrow(arr_out1), FadeIn(ans_box), FadeIn(ans_h), FadeIn(ans_b),
            run_time=2.0,
        )
        self.wait(1.2)
        self.play(
            GrowArrow(arr_out2), FadeIn(abs_box), FadeIn(abs_h), FadeIn(abs_b),
            run_time=2.0,
        )
        self.play(Indicate(ans_box, color=COLOR_GREEN), run_time=1.2)
        self.wait(3.2)  # total ~ 37.00s
