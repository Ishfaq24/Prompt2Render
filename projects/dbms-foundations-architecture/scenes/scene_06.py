from manim import *
import numpy as np

class Scene06(Scene):
    def construct(self):
        # ----------------------------------------------------
        # Visual Styling & Palette (1920x1080 16:9)
        # ----------------------------------------------------
        self.camera.background_color = "#0A0F1D"
        
        FONT_MAIN = "Arial"
        COLOR_CYAN = "#00F0FF"
        COLOR_AMBER = "#F59E0B"
        COLOR_GREEN = "#10B981"
        COLOR_RED = "#EF4444"
        COLOR_BLUE = "#38BDF8"
        COLOR_PURPLE = "#A855F7"
        COLOR_DARK = "#111C33"
        COLOR_BORDER = "#1E2E4A"
        COLOR_TEXT_MUTED = "#94A3B8"
        
        # ----------------------------------------------------
        # Universal Header with Corner Watermark Logo
        # ----------------------------------------------------
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.2, height=0.45,
            color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 06 • SERIES ROADMAP", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("The DBMS Mastery Series: Complete Curriculum", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentences 0 & 1 (0.8s -> 10.7s): Series Intro Cards
        # ----------------------------------------------------
        def make_ep_node(ep_num, ep_title, ep_desc, color, is_active=False):
            box = RoundedRectangle(corner_radius=0.1, width=3.4, height=1.45, color=color, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=2.0 if is_active else 1.2)
            top = RoundedRectangle(corner_radius=0.06, width=3.4, height=0.38, color=color, fill_color=color, fill_opacity=0.25, stroke_width=0).move_to(box.get_top() + DOWN * 0.19)
            t_num = Text(ep_num, font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(top.get_left() + RIGHT * 0.7)
            status = Text("[DONE]" if is_active else "[UPCOMING]", font=FONT_MAIN, font_size=9, color=COLOR_GREEN if is_active else COLOR_TEXT_MUTED, weight="BOLD").move_to(top.get_right() + LEFT * 0.7)
            
            t_tit = Text(ep_title, font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(box.get_top() + DOWN * 0.58)
            t_desc = Text(ep_desc, font=FONT_MAIN, font_size=9, color=COLOR_TEXT_MUTED).move_to(box.get_top() + DOWN * 1.05)
            return VGroup(box, top, t_num, status, t_tit, t_desc)

        # Row 1 (y = 0.85): Phase 1 Foundations
        ep1 = make_ep_node("EPISODE 01", "Foundations & 3-Tier", "Data, Files vs DBMS", COLOR_GREEN, is_active=True).move_to(LEFT * 4.0 + UP * 0.85)
        ep2 = make_ep_node("EPISODE 02", "Relational & ER Model", "Keys, Relational Algebra", COLOR_CYAN).move_to(UP * 0.85)
        ep3 = make_ep_node("EPISODE 03", "SQL Mastery & Plans", "Joins, Queries, Execution", COLOR_BLUE).move_to(RIGHT * 4.0 + UP * 0.85)
        
        # Row 2 (y = -1.05): Phase 2 Internals
        ep4 = make_ep_node("EPISODE 04", "Database Normalization", "1NF -> BCNF Decomposition", COLOR_PURPLE).move_to(LEFT * 4.0 + DOWN * 1.05)
        ep5 = make_ep_node("EPISODE 05", "Storage & B+ Tree Index", "4KB Pages, Buffer Pool", COLOR_AMBER).move_to(DOWN * 1.05)
        ep6 = make_ep_node("EPISODE 06", "ACID & Concurrency", "2PL, Schedules, WAL Log", COLOR_RED).move_to(RIGHT * 4.0 + DOWN * 1.05)
        
        row1_nodes = VGroup(ep1, ep2, ep3)
        row2_nodes = VGroup(ep4, ep5, ep6)
        
        self.play(
            FadeIn(row1_nodes, shift=DOWN * 0.2),
            FadeIn(row2_nodes, shift=UP * 0.2),
            run_time=1.5
        )
        self.wait(8.4)
        
        # ----------------------------------------------------
        # Sentence 2 (10.7s -> 25.1s): Walkthrough the Series Flow (Zero Crossing Arrows)
        # ----------------------------------------------------
        # Row 1 Horizontal Flow
        a1 = Arrow(ep1.get_right(), ep2.get_left(), color=COLOR_CYAN, buff=0.15, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        a2 = Arrow(ep2.get_right(), ep3.get_left(), color=COLOR_BLUE, buff=0.15, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        
        # Row 2 Horizontal Flow
        a3 = Arrow(ep4.get_right(), ep5.get_left(), color=COLOR_AMBER, buff=0.15, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        a4 = Arrow(ep5.get_right(), ep6.get_left(), color=COLOR_RED, buff=0.15, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        
        # Central Vertical Transition Arrow
        mid_arrow = Arrow(UP * 0.05, DOWN * 0.25, color=COLOR_CYAN, buff=0.05, stroke_width=3, max_tip_length_to_length_ratio=0.3)
        mid_badge = RoundedRectangle(corner_radius=0.06, width=2.4, height=0.32, color=COLOR_CYAN, fill_color="#0F172A", fill_opacity=0.9, stroke_width=1.2).next_to(mid_arrow, LEFT, buff=0.15)
        mid_txt = Text("Engine Deep-Dive", font=FONT_MAIN, font_size=9, color=COLOR_CYAN, weight="BOLD").move_to(mid_badge)
        
        self.play(
            GrowArrow(a1),
            GrowArrow(a2),
            GrowArrow(mid_arrow),
            FadeIn(mid_badge),
            FadeIn(mid_txt),
            GrowArrow(a3),
            GrowArrow(a4),
            ep2[0].animate.set_stroke(color=COLOR_CYAN, width=2.5),
            run_time=2.0
        )
        self.wait(12.4)
        
        # ----------------------------------------------------
        # Sentence 3 (25.1s -> 30.5s): Outro CTA & Subscription Banner
        # ----------------------------------------------------
        cta_bar = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.5, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(DOWN * 2.35)
        cta_txt = Text("DBMS MASTERY SERIES  •  Subscribe & Join Us for Episode 02: Relational Model!", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").move_to(cta_bar)
        
        self.play(
            FadeIn(cta_bar, shift=UP * 0.1),
            FadeIn(cta_txt),
            run_time=1.0
        )
        self.wait(4.4)
