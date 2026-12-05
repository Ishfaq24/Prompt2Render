from manim import *
import numpy as np

class Scene01(Scene):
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
        # Top-Left Section Badge
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.2, height=0.45,
            color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 01 • DATA & DBMS", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        # Title
        title_txt = Text("From Raw Noise to Relational Models", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.8s -> 6.0s): Raw Data is Everywhere
        # ----------------------------------------------------
        raw_box = RoundedRectangle(corner_radius=0.15, width=5.2, height=3.6, color=COLOR_BORDER, fill_color=COLOR_DARK, fill_opacity=0.92, stroke_width=1.5)
        raw_box.move_to(LEFT * 3.4 + UP * 0.3)
        raw_header = Text("RAW DATA (Unprocessed Noise)", font=FONT_MAIN, font_size=13, color=COLOR_AMBER, weight="BOLD").move_to(raw_box.get_top() + DOWN * 0.35)
        
        tokens_data = [
            ("0x7F3A", LEFT * 4.4 + UP * 0.9, COLOR_TEXT_MUTED),
            ('"Alice"', LEFT * 2.4 + UP * 0.9, COLOR_CYAN),
            ("98.4 %", LEFT * 3.4 + UP * 0.2, COLOR_GREEN),
            ("ID: 17154", LEFT * 4.4 + DOWN * 0.5, COLOR_TEXT_MUTED),
            ('"CS-101"', LEFT * 2.4 + DOWN * 0.5, COLOR_PURPLE),
            ("2026-11-12", LEFT * 3.4 + DOWN * 1.1, COLOR_AMBER)
        ]
        
        token_mobs = VGroup()
        for txt, pos, col in tokens_data:
            pill = RoundedRectangle(corner_radius=0.08, width=1.7, height=0.48, color=col, fill_color=col, fill_opacity=0.18, stroke_width=1.2).move_to(pos)
            plabel = Text(txt, font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(pill)
            token_mobs.add(VGroup(pill, plabel))
            
        raw_group = VGroup(raw_box, raw_header, token_mobs)
        self.play(FadeIn(raw_group, shift=RIGHT * 0.3), run_time=1.2)
        self.wait(4.0)
        
        # ----------------------------------------------------
        # Sentence 1 (6.0s -> 12.5s): Raw Data -> Information
        # ----------------------------------------------------
        arrow_trans = Arrow(LEFT * 0.5 + UP * 0.3, RIGHT * 0.5 + UP * 0.3, color=COLOR_CYAN, stroke_width=3, max_tip_length_to_length_ratio=0.3)
        proc_label = Text("Context +\nStructure", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").next_to(arrow_trans, UP, buff=0.12)
        
        info_box = RoundedRectangle(corner_radius=0.15, width=5.2, height=3.6, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.92, stroke_width=1.5)
        info_box.move_to(RIGHT * 3.4 + UP * 0.3)
        info_header = Text("INFORMATION (Structured)", font=FONT_MAIN, font_size=13, color=COLOR_GREEN, weight="BOLD").move_to(info_box.get_top() + DOWN * 0.35)
        
        info_row1 = Text("Student: Alice (ID: 17154)", font=FONT_MAIN, font_size=12, color=WHITE, weight="BOLD")
        info_row2 = Text("Course: CS-101 (Intro DBMS)", font=FONT_MAIN, font_size=12, color=COLOR_CYAN)
        info_row3 = Text("Exam Score: 98.4% [Grade: A+]", font=FONT_MAIN, font_size=12, color=COLOR_AMBER)
        info_row4 = Text("Recorded: 2026-11-12 19:50 UTC", font=FONT_MAIN, font_size=11, color=COLOR_TEXT_MUTED)
        
        info_rows = VGroup(info_row1, info_row2, info_row3, info_row4).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        info_rows.next_to(info_header, DOWN, buff=0.4)
        info_group = VGroup(info_box, info_header, info_rows)
        
        self.play(
            GrowArrow(arrow_trans),
            FadeIn(proc_label),
            FadeIn(info_group, shift=LEFT * 0.3),
            run_time=1.5
        )
        self.wait(4.7)
        
        # ----------------------------------------------------
        # Sentence 2 & 3 (12.5s -> 29.5s): Relational Database Core (NO OVERLAPS)
        # ----------------------------------------------------
        self.play(
            FadeOut(raw_group),
            FadeOut(arrow_trans),
            FadeOut(proc_label),
            FadeOut(info_group),
            run_time=0.8
        )
        
        # Top banner
        db_banner = RoundedRectangle(corner_radius=0.08, width=10.0, height=0.5, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.18, stroke_width=1.5).move_to(UP * 2.3)
        db_txt = Text("DATABASE CORE: Persistent, Structured & Logically Interrelated", font=FONT_MAIN, font_size=12, color=COLOR_AMBER, weight="BOLD").move_to(db_banner)
        
        # Table 1: STUDENTS (Upper Left)
        # Position: x = -3.4, y = 0.8. Width: 4.8, Height: 1.8 (Span: x in [-5.8, -1.0], y in [-0.1, 1.7])
        t1_box = RoundedRectangle(corner_radius=0.1, width=4.8, height=1.8, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 3.4 + UP * 0.8)
        t1_bar = RoundedRectangle(corner_radius=0.08, width=4.8, height=0.4, color=COLOR_CYAN, fill_color=COLOR_CYAN, fill_opacity=0.25, stroke_width=0).move_to(t1_box.get_top() + DOWN * 0.2)
        t1_title = Text("STUDENTS (Entity Table)", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(t1_bar)
        t1_cols = Text("ID    |  Name    |  Major", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").next_to(t1_bar, DOWN, buff=0.15)
        t1_r1 = Text("101  |  Alice    |  CS", font=FONT_MAIN, font_size=10, color=WHITE).next_to(t1_cols, DOWN, buff=0.12)
        t1_r2 = Text("102  |  Bob      |  Data Sci", font=FONT_MAIN, font_size=10, color=COLOR_TEXT_MUTED).next_to(t1_r1, DOWN, buff=0.1)
        t1_group = VGroup(t1_box, t1_bar, t1_title, t1_cols, t1_r1, t1_r2)
        
        # Table 2: COURSES (Upper Right)
        # Position: x = +3.4, y = 0.8. Width: 4.8, Height: 1.8 (Span: x in [1.0, 5.8], y in [-0.1, 1.7])
        t2_box = RoundedRectangle(corner_radius=0.1, width=4.8, height=1.8, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 3.4 + UP * 0.8)
        t2_bar = RoundedRectangle(corner_radius=0.08, width=4.8, height=0.4, color=COLOR_PURPLE, fill_color=COLOR_PURPLE, fill_opacity=0.25, stroke_width=0).move_to(t2_box.get_top() + DOWN * 0.2)
        t2_title = Text("COURSES (Entity Table)", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(t2_bar)
        t2_cols = Text("Code   |  Title  |  Credits", font=FONT_MAIN, font_size=11, color=COLOR_PURPLE, weight="BOLD").next_to(t2_bar, DOWN, buff=0.15)
        t2_r1 = Text("CS101  |  DBMS   |  4.0", font=FONT_MAIN, font_size=10, color=WHITE).next_to(t2_cols, DOWN, buff=0.12)
        t2_r2 = Text("CS202  |  OS     |  4.0", font=FONT_MAIN, font_size=10, color=COLOR_TEXT_MUTED).next_to(t2_r1, DOWN, buff=0.1)
        t2_group = VGroup(t2_box, t2_bar, t2_title, t2_cols, t2_r1, t2_r2)
        
        # Table 3: ENROLLMENTS (Bottom Center - Zero Collision)
        # Position: x = 0.0, y = -1.6. Width: 6.2, Height: 1.8 (Span: x in [-3.1, 3.1], y in [-2.5, -0.7])
        t3_box = RoundedRectangle(corner_radius=0.1, width=6.2, height=1.8, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(DOWN * 1.6)
        t3_bar = RoundedRectangle(corner_radius=0.08, width=6.2, height=0.4, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.25, stroke_width=0).move_to(t3_box.get_top() + DOWN * 0.2)
        t3_title = Text("ENROLLMENTS (Linking Relationship)", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(t3_bar)
        t3_cols = Text("StudentID (FK)  |  CourseCode (FK)  |  Grade", font=FONT_MAIN, font_size=11, color=COLOR_GREEN, weight="BOLD").next_to(t3_bar, DOWN, buff=0.15)
        t3_r1 = Text("101             |  CS101            |  A+", font=FONT_MAIN, font_size=10, color=WHITE).next_to(t3_cols, DOWN, buff=0.12)
        t3_r2 = Text("102             |  CS101            |  B+", font=FONT_MAIN, font_size=10, color=COLOR_TEXT_MUTED).next_to(t3_r1, DOWN, buff=0.1)
        t3_group = VGroup(t3_box, t3_bar, t3_title, t3_cols, t3_r1, t3_r2)
        
        # Foreign Key connector arrows (Cleanly routing into Table 3 without collision)
        fk1 = Arrow(t1_box.get_bottom() + RIGHT * 0.5, t3_box.get_left() + UP * 0.3, color=COLOR_CYAN, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        fk2 = Arrow(t2_box.get_bottom() + LEFT * 0.5, t3_box.get_right() + UP * 0.3, color=COLOR_PURPLE, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)
        
        self.play(
            FadeIn(db_banner),
            FadeIn(db_txt),
            FadeIn(t1_group, shift=RIGHT * 0.2),
            FadeIn(t2_group, shift=LEFT * 0.2),
            FadeIn(t3_group, shift=UP * 0.2),
            run_time=1.5
        )
        self.play(
            GrowArrow(fk1),
            GrowArrow(fk2),
            run_time=1.2
        )
        self.wait(13.5)
