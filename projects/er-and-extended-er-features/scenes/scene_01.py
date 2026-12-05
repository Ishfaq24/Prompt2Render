from manim import *
import numpy as np

class Scene01(Scene):
    def construct(self):
        # ----------------------------------------------------
        # Visual Styling & Palette (1920x1080 16:9)
        # ----------------------------------------------------
        self.camera.background_color = "#0A0F1D"
        
        FONT_MAIN = "Segoe UI"
        COLOR_CYAN = "#00F0FF"
        COLOR_AMBER = "#F59E0B"
        COLOR_GREEN = "#10B981"
        COLOR_RED = "#EF4444"
        COLOR_BLUE = "#38BDF8"
        COLOR_PURPLE = "#A855F7"
        COLOR_DARK = "#0D182E"
        COLOR_BORDER = "#1E2E4A"
        COLOR_TEXT_MUTED = "#94A3B8"
        
        # ----------------------------------------------------
        # Universal Header (NO TOP WATERMARK)
        # ----------------------------------------------------
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.6, height=0.5,
            color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 01 • CLASSIC ER MODEL", font=FONT_MAIN, font_size=14, color=COLOR_CYAN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("Peter Chen's Conceptual Blueprint", font=FONT_MAIN, font_size=24, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.8s -> 9.6s): Intro to ER Conceptual Blueprint
        # ----------------------------------------------------
        intro_pill = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        intro_t = Text("CONCEPTUAL SCHEMA: Defining Entities & Relationships Before Writing SQL", font=FONT_MAIN, font_size=15, color=COLOR_CYAN, weight="BOLD").move_to(intro_pill)
        
        self.play(FadeIn(intro_pill), FadeIn(intro_t), run_time=1.2)
        self.wait(7.5)
        
        # ----------------------------------------------------
        # Sentence 1 (9.6s -> 22.4s): Entities, Attributes & Relationships
        # ----------------------------------------------------
        # Fade out intro pill to clear space for diagram
        self.play(FadeOut(intro_pill), FadeOut(intro_t), run_time=0.6)
        
        # Entity 1: STUDENT (Rectangle)
        e1_box = RoundedRectangle(corner_radius=0.1, width=2.8, height=1.3, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=2.0).move_to(LEFT * 4.2 + UP * 0.1)
        e1_txt = Text("STUDENT\n[Entity]", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD", line_spacing=1.1).move_to(e1_box)
        e1_group = VGroup(e1_box, e1_txt)
        
        # Relationship: ENROLLS_IN (Diamond)
        rel_poly = Polygon(
            UP * 0.8, RIGHT * 1.5, DOWN * 0.8, LEFT * 1.5,
            color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=2.0
        ).move_to(UP * 0.1)
        rel_txt = Text("ENROLLS_IN\n[Relationship]", font=FONT_MAIN, font_size=14, color=COLOR_AMBER, weight="BOLD", line_spacing=1.1).move_to(rel_poly)
        rel_group = VGroup(rel_poly, rel_txt)
        
        # Entity 2: COURSE (Rectangle)
        e2_box = RoundedRectangle(corner_radius=0.1, width=2.8, height=1.3, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=2.0).move_to(RIGHT * 4.2 + UP * 0.1)
        e2_txt = Text("COURSE\n[Entity]", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD", line_spacing=1.1).move_to(e2_box)
        e2_group = VGroup(e2_box, e2_txt)
        
        # Connection lines with Cardinality
        l1 = Line(e1_box.get_right(), rel_poly.get_left(), color=WHITE, stroke_width=2.0)
        l2 = Line(rel_poly.get_right(), e2_box.get_left(), color=WHITE, stroke_width=2.0)
        
        card1 = Text("M", font=FONT_MAIN, font_size=18, color=COLOR_CYAN, weight="BOLD").next_to(l1, UP, buff=0.12)
        card2 = Text("N", font=FONT_MAIN, font_size=18, color=COLOR_PURPLE, weight="BOLD").next_to(l2, UP, buff=0.12)
        
        self.play(
            FadeIn(e1_group, shift=RIGHT * 0.2),
            Create(l1),
            FadeIn(card1),
            FadeIn(rel_group),
            Create(l2),
            FadeIn(card2),
            FadeIn(e2_group, shift=LEFT * 0.2),
            run_time=2.0
        )
        self.wait(9.9)
        
        # ----------------------------------------------------
        # Sentence 2 (22.4s -> 34.4s): Advanced Attributes (Key, Derived, Multivalued)
        # ----------------------------------------------------
        def make_attr_oval(text, color, pos, is_double=False):
            ov = Ellipse(width=2.4, height=0.75, color=color, fill_color="#0A1120", fill_opacity=1, stroke_width=1.8).move_to(pos)
            txt = Text(text, font=FONT_MAIN, font_size=14, color=WHITE, weight="BOLD").move_to(ov)
            if is_double:
                ov_outer = Ellipse(width=2.65, height=0.95, color=color, stroke_width=1.5).move_to(pos)
                return VGroup(ov_outer, ov, txt)
            return VGroup(ov, txt)
            
        # Student Attributes (generous positioning, zero overlap)
        a_key = make_attr_oval("StudentID [PK]", COLOR_GREEN, LEFT * 5.6 + UP * 2.0)
        a_multi = make_attr_oval("Phone [Multi]", COLOR_CYAN, LEFT * 2.8 + UP * 2.0, is_double=True)
        a_der = make_attr_oval("Age [Derived]", COLOR_AMBER, LEFT * 4.2 + DOWN * 1.6)
        
        link_k = Line(e1_box.get_top() + LEFT * 0.5, a_key.get_bottom(), color=COLOR_BORDER, stroke_width=1.5)
        link_m = Line(e1_box.get_top() + RIGHT * 0.5, a_multi.get_bottom(), color=COLOR_BORDER, stroke_width=1.5)
        link_d = Line(e1_box.get_bottom(), a_der.get_top(), color=COLOR_BORDER, stroke_width=1.5)
        
        # Course Attributes
        a_cid = make_attr_oval("CourseID [PK]", COLOR_GREEN, RIGHT * 5.6 + UP * 2.0)
        a_title = make_attr_oval("Title", COLOR_PURPLE, RIGHT * 2.8 + UP * 2.0)
        a_cred = make_attr_oval("Credits", COLOR_PURPLE, RIGHT * 4.2 + DOWN * 1.6)
        
        link_c1 = Line(e2_box.get_top() + RIGHT * 0.5, a_cid.get_bottom(), color=COLOR_BORDER, stroke_width=1.5)
        link_c2 = Line(e2_box.get_top() + LEFT * 0.5, a_title.get_bottom(), color=COLOR_BORDER, stroke_width=1.5)
        link_c3 = Line(e2_box.get_bottom(), a_cred.get_top(), color=COLOR_BORDER, stroke_width=1.5)
        
        student_attrs = VGroup(link_k, link_m, link_d, a_key, a_multi, a_der)
        course_attrs = VGroup(link_c1, link_c2, link_c3, a_cid, a_title, a_cred)
        
        summary_bar = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.55, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.18, stroke_width=1.5).move_to(DOWN * 2.65)
        summary_t = Text("PRIMARY NOTATIONS: Rectangle (Entity) • Oval (Attribute) • Diamond (Relationship)", font=FONT_MAIN, font_size=15, color=COLOR_GREEN, weight="BOLD").move_to(summary_bar)
        
        self.play(
            FadeIn(student_attrs),
            FadeIn(course_attrs),
            FadeIn(summary_bar),
            FadeIn(summary_t),
            run_time=2.0
        )
        self.wait(11.2)
