from manim import *
import numpy as np

def make_label(text, font_size=20, color=WHITE, weight=BOLD, **kwargs):
    mob = Text(text, font="Segoe UI", font_size=40, color=color, weight=weight, **kwargs)
    mob.scale(font_size / 40.0)
    return mob

class Scene06(Scene):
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
        COLOR_CARD_BG = "#0D182E"
        
        # ----------------------------------------------------
        # Universal Header (NO TOP WATERMARK)
        # ----------------------------------------------------
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.8, height=0.5,
            color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = make_label("PART 06 • RELATIONAL SCHEMA MAPPING", font_size=13, color=COLOR_CYAN).move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = make_label("Projecting EER Hierarchies to SQL Tables", font_size=24, color=WHITE)
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.0s -> 7.8s): Intro to Schema Mapping
        # ----------------------------------------------------
        banner_box = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        banner_t = make_label("PHYSICAL PROJECTION: Translating EER conceptual inheritance into relational SQL schemas", font_size=14, color=COLOR_CYAN).move_to(banner_box)
        
        self.play(FadeIn(banner_box), FadeIn(banner_t), run_time=1.0)
        self.wait(6.0)
        
        # ----------------------------------------------------
        # Sentence 1 (7.8s -> 22.6s): The 3 Relational Tables with Foreign Keys
        # ----------------------------------------------------
        def make_rel_table(title, cols, row_data, color, pos, width=5.6, height=1.45):
            bg = RoundedRectangle(corner_radius=0.08, width=width, height=height, color=color, fill_color="#080E1C", fill_opacity=0.95, stroke_width=1.8).move_to(pos)
            t_bar = RoundedRectangle(corner_radius=0.05, width=width, height=0.35, color=color, fill_color=color, fill_opacity=0.25, stroke_width=1.0).move_to(bg.get_top() + DOWN * 0.18)
            t_txt = make_label(title, font_size=14, color=color).move_to(t_bar)
            
            c_txt = make_label(cols, font_size=13, color=WHITE).move_to(bg.get_top() + DOWN * 0.58)
            h_div = Line(bg.get_left() + UP * 0.18, bg.get_right() + UP * 0.18, color=COLOR_BORDER, stroke_width=1.2)
            
            r_txt = make_label(row_data, font_size=13, color=COLOR_CYAN if "Student" in title else (COLOR_AMBER if "Faculty" in title else "#E2E8F0")).move_to(bg.get_top() + DOWN * 1.0)
            
            return VGroup(bg, t_bar, t_txt, c_txt, h_div, r_txt)
            
        # Superclass Table: Person (Top Center)
        tbl_person = make_rel_table("RELATION: Person [Superclass]", "ssn [PK]   |   first_name   |   last_name   |   email", "901-23-4567   |   John   |   Doe   |   jdoe@uni.edu", COLOR_CYAN, UP * 1.1, width=8.6, height=1.45)
        
        # Subclass Table 1: Student (Bottom Left)
        tbl_student = make_rel_table("RELATION: Student [Subclass]", "ssn [PK, FK]   |   major   |   gpa", "901-23-4567   |   CompSci   |   3.92", COLOR_GREEN, LEFT * 3.6 + DOWN * 0.85, width=5.8, height=1.45)
        
        # Subclass Table 2: Faculty (Bottom Right)
        tbl_faculty = make_rel_table("RELATION: Faculty [Subclass]", "ssn [PK, FK]   |   rank   |   salary", "812-44-1290   |   Prof   |   $115k", COLOR_AMBER, RIGHT * 3.6 + DOWN * 0.85, width=5.8, height=1.45)
        
        # Foreign Key Reference Arrows
        arr_s_p = Arrow(tbl_student.get_top() + RIGHT * 0.6, tbl_person.get_bottom() + LEFT * 1.8, buff=0.12, color=COLOR_GREEN, stroke_width=2.5, max_tip_length_to_length_ratio=0.15)
        lbl_fk1 = make_label("FK -> Person.ssn", font_size=12, color=COLOR_GREEN).next_to(arr_s_p, LEFT, buff=0.12)
        
        arr_f_p = Arrow(tbl_faculty.get_top() + LEFT * 0.6, tbl_person.get_bottom() + RIGHT * 1.8, buff=0.12, color=COLOR_AMBER, stroke_width=2.5, max_tip_length_to_length_ratio=0.15)
        lbl_fk2 = make_label("FK -> Person.ssn", font_size=12, color=COLOR_AMBER).next_to(arr_f_p, RIGHT, buff=0.12)
        
        mapping_vis = VGroup(tbl_person, tbl_student, tbl_faculty, arr_s_p, lbl_fk1, arr_f_p, lbl_fk2)
        
        self.play(FadeIn(mapping_vis, shift=UP * 0.2), run_time=1.8)
        self.wait(13.0)
        
        # ----------------------------------------------------
        # Sentence 2 (22.6s -> 33.6s): Episode 02 Comprehensive Master Recap
        # ----------------------------------------------------
        self.play(
            FadeOut(mapping_vis),
            FadeOut(banner_box),
            FadeOut(banner_t),
            run_time=0.8
        )
        
        recap_card = RoundedRectangle(corner_radius=0.12, width=12.2, height=3.8, color=COLOR_CYAN, fill_color="#070D18", fill_opacity=0.98, stroke_width=2.0).move_to(DOWN * 0.2)
        
        rc_title = make_label("EPISODE 02 SUMMARY • ER & EXTENDED ER MASTERY", font_size=16, color=COLOR_CYAN).move_to(recap_card.get_top() + DOWN * 0.35)
        rc_div = Line(recap_card.get_left() + UP * 1.35, recap_card.get_right() + UP * 1.35, color=COLOR_BORDER, stroke_width=1.2)
        
        bullet_items = [
            ("Classic ER Primitives", "Peter Chen's Entities, Attributes, Relationships & Cardinalities", COLOR_CYAN),
            ("Specialization & Generalization", "Top-down & bottom-up hierarchies with 3D Attribute Inheritance", COLOR_PURPLE),
            ("The 4 Constraint Quadrants", "Disjointness (d vs o) and Completeness (Total = vs Partial -) Matrix", COLOR_GREEN),
            ("Higher Abstractions", "Aggregation meta-entities and Heterogeneous Union Categories [U]", COLOR_AMBER),
            ("Relational Mapping", "Proven conversion patterns preserving referential integrity via Foreign Keys", COLOR_BLUE),
        ]
        
        b_mobs = []
        for i, (head, desc, col) in enumerate(bullet_items):
            y_pos = recap_card.get_top()[1] - 0.85 - i * 0.45
            check = make_label("✔", font_size=13, color=col).move_to(np.array([-5.4, y_pos, 0]))
            h_mob = make_label(head + ":", font_size=13, color=WHITE).next_to(check, RIGHT, buff=0.18)
            d_mob = make_label(desc, font_size=12, color=COLOR_TEXT_MUTED).next_to(h_mob, RIGHT, buff=0.18)
            b_mobs.extend([check, h_mob, d_mob])
            
        next_bar = RoundedRectangle(corner_radius=0.06, width=11.4, height=0.5, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.15, stroke_width=1.2).move_to(recap_card.get_bottom() + UP * 0.4)
        next_t = make_label("NEXT IN SERIES: EPISODE 03 • RELATIONAL ALGEBRA & CALCULUS", font_size=13, color=COLOR_GREEN).move_to(next_bar)
        
        recap_full = VGroup(recap_card, rc_title, rc_div, *b_mobs, next_bar, next_t)
        
        self.play(FadeIn(recap_full, shift=UP * 0.15), run_time=1.5)
        self.wait(8.7)
