from manim import *
import numpy as np

class Scene04(Scene):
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
        badge_txt = Text("PART 04 • ANSI-SPARC 3-TIER", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("The Three Levels of Database Abstraction", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.8s -> 8.4s): 3-Tier Overview Hierarchy
        # ----------------------------------------------------
        def create_tier_card(tier_title, color, y_pos):
            card = RoundedRectangle(corner_radius=0.1, width=11.0, height=1.1, color=color, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(np.array([0, y_pos, 0]))
            badge_r = RoundedRectangle(corner_radius=0.06, width=3.6, height=0.38, color=color, fill_color=color, fill_opacity=0.22, stroke_width=1.2).move_to(card.get_left() + RIGHT * 2.0)
            badge_t = Text(tier_title, font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(badge_r)
            return VGroup(card, badge_r, badge_t)

        tier_ext = create_tier_card("EXTERNAL / VIEW LEVEL", COLOR_CYAN, 1.7)
        tier_con = create_tier_card("CONCEPTUAL LEVEL", COLOR_PURPLE, 0.2)
        tier_int = create_tier_card("INTERNAL / PHYSICAL LEVEL", COLOR_AMBER, -1.3)
        
        self.play(
            FadeIn(tier_ext, shift=DOWN * 0.15),
            FadeIn(tier_con),
            FadeIn(tier_int, shift=UP * 0.15),
            run_time=1.5
        )
        self.wait(6.0)
        
        # ----------------------------------------------------
        # Sentence 1 (8.4s -> 17.5s): Internal / Physical Level Details
        # ----------------------------------------------------
        int_chips = VGroup()
        int_labels = ["4KB Disk Pages", "B+ Tree Indexing", "Byte Compression"]
        for txt in int_labels:
            c_box = RoundedRectangle(corner_radius=0.06, width=2.1, height=0.45, color=COLOR_AMBER, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2)
            c_txt = Text(txt, font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(c_box)
            int_chips.add(VGroup(c_box, c_txt))
        int_chips.arrange(RIGHT, buff=0.25).move_to(tier_int[0].get_right() + LEFT * 3.6)
        
        self.play(
            tier_int[0].animate.set_stroke(color=COLOR_AMBER, width=2.5),
            FadeIn(int_chips, shift=LEFT * 0.2),
            run_time=1.2
        )
        self.wait(7.8)
        
        # ----------------------------------------------------
        # Sentence 2 (17.5s -> 27.6s): Conceptual / Logical Level Details
        # ----------------------------------------------------
        con_chips = VGroup()
        con_labels = ["Relational Tables", "Foreign Key Rules", "Check Constraints"]
        for txt in con_labels:
            c_box = RoundedRectangle(corner_radius=0.06, width=2.1, height=0.45, color=COLOR_PURPLE, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2)
            c_txt = Text(txt, font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(c_box)
            con_chips.add(VGroup(c_box, c_txt))
        con_chips.arrange(RIGHT, buff=0.25).move_to(tier_con[0].get_right() + LEFT * 3.6)
        
        self.play(
            tier_int[0].animate.set_stroke(color=COLOR_AMBER, width=1.5),
            tier_con[0].animate.set_stroke(color=COLOR_PURPLE, width=2.5),
            FadeIn(con_chips, shift=LEFT * 0.2),
            run_time=1.2
        )
        self.wait(8.8)
        
        # ----------------------------------------------------
        # Sentence 3 (27.6s -> 36.3s): External / View Level Details
        # ----------------------------------------------------
        ext_chips = VGroup()
        ext_labels = ["Student Portal", "HR Payroll View", "Public Search API"]
        for txt in ext_labels:
            c_box = RoundedRectangle(corner_radius=0.06, width=2.1, height=0.45, color=COLOR_CYAN, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2)
            c_txt = Text(txt, font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(c_box)
            ext_chips.add(VGroup(c_box, c_txt))
        ext_chips.arrange(RIGHT, buff=0.25).move_to(tier_ext[0].get_right() + LEFT * 3.6)
        
        takeaway_bar = RoundedRectangle(corner_radius=0.08, width=10.0, height=0.5, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.18, stroke_width=1.5).move_to(DOWN * 2.3)
        takeaway_t = Text("CORE PRINCIPLE: Decouples physical disk storage from user applications.", font=FONT_MAIN, font_size=11, color=COLOR_GREEN, weight="BOLD").move_to(takeaway_bar)
        
        self.play(
            tier_con[0].animate.set_stroke(color=COLOR_PURPLE, width=1.5),
            tier_ext[0].animate.set_stroke(color=COLOR_CYAN, width=2.5),
            FadeIn(ext_chips, shift=LEFT * 0.2),
            FadeIn(takeaway_bar),
            FadeIn(takeaway_t),
            run_time=1.2
        )
        self.wait(7.5)
