from manim import *
import numpy as np

class Scene05(Scene):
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
            color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 05 • INDEPENDENCE", font=FONT_MAIN, font_size=11, color=COLOR_GREEN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("The Architectural Shield: Decoupling Storage from Logic", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentences 0 & 1 (0.8s -> 16.0s): Physical Data Independence
        # ----------------------------------------------------
        p_card = RoundedRectangle(corner_radius=0.12, width=5.4, height=3.6, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(LEFT * 3.4 + UP * 0.2)
        p_top = RoundedRectangle(corner_radius=0.08, width=5.4, height=0.45, color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.22, stroke_width=0).move_to(p_card.get_top() + DOWN * 0.22)
        p_tit = Text("PHYSICAL DATA INDEPENDENCE", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(p_top)
        
        p_con = RoundedRectangle(corner_radius=0.06, width=4.8, height=0.8, color=COLOR_PURPLE, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2).move_to(p_card.get_top() + DOWN * 0.95)
        p_con_t = Text("Conceptual Schema (Tables & Queries)", font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(p_con.get_top() + DOWN * 0.25)
        p_con_status = Text("[UNTOUCHED - ZERO REWRITES]", font=FONT_MAIN, font_size=9, color=COLOR_GREEN, weight="BOLD").move_to(p_con.get_bottom() + UP * 0.22)
        
        p_shield = DashedLine(p_card.get_left() + RIGHT * 0.3 + DOWN * 0.05, p_card.get_right() + LEFT * 0.3 + DOWN * 0.05, color=COLOR_CYAN, stroke_width=2.5)
        p_shield_t = Text("--- Physical Shield Boundary ---", font=FONT_MAIN, font_size=8, color=COLOR_CYAN).next_to(p_shield, UP, buff=0.05)
        
        p_phys = RoundedRectangle(corner_radius=0.06, width=4.8, height=1.1, color=COLOR_AMBER, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2).move_to(p_card.get_bottom() + UP * 0.85)
        p_phys_t = Text("Physical Storage Changes:", font=FONT_MAIN, font_size=10, color=COLOR_AMBER, weight="BOLD").move_to(p_phys.get_top() + DOWN * 0.25)
        p_phys_l1 = Text("• Upgrade HDD -> High-Speed NVMe SSD", font=FONT_MAIN, font_size=9, color=WHITE).move_to(p_phys.get_top() + DOWN * 0.55)
        p_phys_l2 = Text("• Add Secondary B+ Tree Index / Compression", font=FONT_MAIN, font_size=9, color=WHITE).move_to(p_phys.get_top() + DOWN * 0.82)
        
        p_group = VGroup(p_card, p_top, p_tit, p_con, p_con_t, p_con_status, p_shield, p_shield_t, p_phys, p_phys_t, p_phys_l1, p_phys_l2)
        
        self.play(FadeIn(p_group, shift=RIGHT * 0.3), run_time=1.5)
        self.wait(13.7)
        
        # ----------------------------------------------------
        # Sentence 2 (16.0s -> 24.9s): Logical Data Independence
        # ----------------------------------------------------
        l_card = RoundedRectangle(corner_radius=0.12, width=5.4, height=3.6, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(RIGHT * 3.4 + UP * 0.2)
        l_top = RoundedRectangle(corner_radius=0.08, width=5.4, height=0.45, color=COLOR_PURPLE, fill_color=COLOR_PURPLE, fill_opacity=0.22, stroke_width=0).move_to(l_card.get_top() + DOWN * 0.22)
        l_tit = Text("LOGICAL DATA INDEPENDENCE", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(l_top)
        
        l_ext = RoundedRectangle(corner_radius=0.06, width=4.8, height=0.8, color=COLOR_CYAN, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2).move_to(l_card.get_top() + DOWN * 0.95)
        l_ext_t = Text("External User Views (Query Interfaces)", font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(l_ext.get_top() + DOWN * 0.25)
        l_ext_status = Text("[UNBROKEN - CONTRACT PRESERVED]", font=FONT_MAIN, font_size=9, color=COLOR_GREEN, weight="BOLD").move_to(l_ext.get_bottom() + UP * 0.22)
        
        l_shield = DashedLine(l_card.get_left() + RIGHT * 0.3 + DOWN * 0.05, l_card.get_right() + LEFT * 0.3 + DOWN * 0.05, color=COLOR_PURPLE, stroke_width=2.5)
        l_shield_t = Text("--- Logical Shield Boundary ---", font=FONT_MAIN, font_size=8, color=COLOR_PURPLE).next_to(l_shield, UP, buff=0.05)
        
        l_con = RoundedRectangle(corner_radius=0.06, width=4.8, height=1.1, color=COLOR_GREEN, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2).move_to(l_card.get_bottom() + UP * 0.85)
        l_con_t = Text("Conceptual Schema Changes:", font=FONT_MAIN, font_size=10, color=COLOR_GREEN, weight="BOLD").move_to(l_con.get_top() + DOWN * 0.25)
        l_con_l1 = Text("• Add New Columns without breaking views", font=FONT_MAIN, font_size=9, color=WHITE).move_to(l_con.get_top() + DOWN * 0.55)
        l_con_l2 = Text("• Normalize / Split tables safely behind views", font=FONT_MAIN, font_size=9, color=WHITE).move_to(l_con.get_top() + DOWN * 0.82)
        
        l_group = VGroup(l_card, l_top, l_tit, l_ext, l_ext_t, l_ext_status, l_shield, l_shield_t, l_con, l_con_t, l_con_l1, l_con_l2)
        
        self.play(FadeIn(l_group, shift=LEFT * 0.3), run_time=1.5)
        self.wait(7.4)
        
        # ----------------------------------------------------
        # Sentence 3 (24.9s -> 33.3s): Decoupling Summary Banner
        # ----------------------------------------------------
        summary_pill = RoundedRectangle(corner_radius=0.08, width=10.4, height=0.5, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.2, stroke_width=1.5).move_to(DOWN * 2.1)
        summary_t = Text("RESULT: Software systems evolve, migrate, and scale without breaking legacy code.", font=FONT_MAIN, font_size=11, color=COLOR_GREEN, weight="BOLD").move_to(summary_pill)
        
        self.play(
            FadeIn(summary_pill),
            FadeIn(summary_t),
            run_time=1.0
        )
        self.wait(7.4)
