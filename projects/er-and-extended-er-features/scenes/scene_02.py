from manim import *
import numpy as np

class Scene02(Scene):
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
            color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 02 • THE COMPLEXITY CEILING", font=FONT_MAIN, font_size=13, color=COLOR_AMBER, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("Why Flat ER Models Fail on Hierarchies", font=FONT_MAIN, font_size=24, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.8s -> 8.3s): Classic ER excels at simple domains
        # ----------------------------------------------------
        banner_box = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        banner_t = Text("FLAT SCHEMA LIMITATION: Real-world organizations feature deep role hierarchies", font=FONT_MAIN, font_size=15, color=COLOR_AMBER, weight="BOLD").move_to(banner_box)
        
        self.play(FadeIn(banner_box), FadeIn(banner_t), run_time=1.0)
        self.wait(6.5)
        
        # ----------------------------------------------------
        # Sentence 1 & 2 (8.3s -> 21.4s): The University Role Dilemma
        # ----------------------------------------------------
        def make_role_card(title, role_type, attrs, color, pos):
            card = RoundedRectangle(corner_radius=0.12, width=3.8, height=3.0, color=color, fill_color=COLOR_CARD_BG, fill_opacity=0.95, stroke_width=2.0).move_to(pos)
            tag_box = RoundedRectangle(corner_radius=0.06, width=3.4, height=0.45, color=color, fill_color=color, fill_opacity=0.2, stroke_width=1.2).move_to(card.get_top() + DOWN * 0.35)
            tag_txt = Text(title, font=FONT_MAIN, font_size=13, color=color, weight="BOLD").move_to(tag_box)
            role_lbl = Text(f"Role: {role_type}", font=FONT_MAIN, font_size=13, color=WHITE, weight="BOLD").next_to(tag_box, DOWN, buff=0.2)
            
            lines = []
            for i, attr in enumerate(attrs):
                a_dot = Dot(radius=0.04, color=color)
                a_txt = Text(attr, font=FONT_MAIN, font_size=13, color=COLOR_TEXT_MUTED, weight="BOLD")
                line_grp = VGroup(a_dot, a_txt).arrange(RIGHT, buff=0.15)
                line_grp.move_to(card.get_top() + DOWN * (1.2 + i * 0.45))
                lines.append(line_grp)
                
            return VGroup(card, tag_box, tag_txt, role_lbl, *lines)
            
        card_student = make_role_card("UNDERGRAD STUDENT", "Academic", ["GPA: Float", "Major: Varchar", "Year: Integer"], COLOR_CYAN, LEFT * 4.2 + DOWN * 0.1)
        card_ta = make_role_card("GRADUATE TA", "Hybrid Student/Staff", ["ThesisTopic: Text", "Stipend: Currency", "AssignedCourse: Ref"], COLOR_AMBER, DOWN * 0.1)
        card_faculty = make_role_card("TENURED PROFESSOR", "Academic Faculty", ["Salary: Currency", "OfficeRoom: Varchar", "AcademicRank: Text"], COLOR_PURPLE, RIGHT * 4.2 + DOWN * 0.1)
        
        roles_group = VGroup(card_student, card_ta, card_faculty)
        
        self.play(FadeIn(roles_group, shift=UP * 0.2), run_time=1.8)
        self.wait(11.3)
        
        # ----------------------------------------------------
        # Sentence 3 (21.4s -> 29.8s): The Flat Table Failure (Sparse NULLs)
        # ----------------------------------------------------
        # Fade out role cards completely so table has full screen space with ZERO overlaps
        self.play(
            FadeOut(roles_group),
            FadeOut(banner_box),
            FadeOut(banner_t),
            run_time=0.8
        )
        
        # Draw the naive flat table in center
        table_bg = RoundedRectangle(corner_radius=0.1, width=12.6, height=2.8, color=COLOR_RED, fill_color="#080D1A", fill_opacity=0.98, stroke_width=2.0).move_to(UP * 0.3)
        
        cols = ["ID", "Name", "Role", "GPA", "Major", "Thesis", "Stipend", "Office", "Rank"]
        col_xs = np.linspace(-5.6, 5.6, len(cols))
        
        header_texts = []
        for name, x in zip(cols, col_xs):
            header_texts.append(Text(name, font=FONT_MAIN, font_size=14, color=COLOR_RED, weight="BOLD").move_to(np.array([x, table_bg.get_top()[1] - 0.35, 0])))
        h_line = Line(table_bg.get_left() + UP * 0.75, table_bg.get_right() + UP * 0.75, color=COLOR_BORDER, stroke_width=1.5)
        
        # Rows showing NULLs in bold red
        row1_vals = ["101", "Alice", "Student", "3.85", "CS", "NULL", "NULL", "NULL", "NULL"]
        row2_vals = ["102", "Dr. Bob", "Faculty", "NULL", "NULL", "NULL", "NULL", "Tech402", "Prof"]
        row3_vals = ["103", "Carlos", "Grad-TA", "3.90", "AI", "Vision", "$2,400", "Lab108", "TA"]
        
        def make_row_mobs(vals, y):
            mobs = []
            for v, x in zip(vals, col_xs):
                c = COLOR_RED if v == "NULL" else (WHITE if x < -2 else COLOR_CYAN)
                mobs.append(Text(v, font=FONT_MAIN, font_size=13, color=c, weight="BOLD").move_to(np.array([x, y, 0])))
            return mobs
            
        r1_mobs = make_row_mobs(row1_vals, table_bg.get_top()[1] - 0.85)
        r2_mobs = make_row_mobs(row2_vals, table_bg.get_top()[1] - 1.45)
        r3_mobs = make_row_mobs(row3_vals, table_bg.get_top()[1] - 2.05)
        
        warning_badge = RoundedRectangle(corner_radius=0.08, width=12.6, height=0.6, color=COLOR_RED, fill_color=COLOR_RED, fill_opacity=0.2, stroke_width=1.5).move_to(DOWN * 1.6)
        warning_t = Text("FLAT SCHEMA FAILURE: Severe NULL-value proliferation, storage bloat & anomaly risks", font=FONT_MAIN, font_size=14, color=COLOR_RED, weight="BOLD").move_to(warning_badge)
        
        flat_table_grp = VGroup(table_bg, *header_texts, h_line, *r1_mobs, *r2_mobs, *r3_mobs, warning_badge, warning_t)
        
        self.play(FadeIn(flat_table_grp, shift=UP * 0.2), run_time=1.5)
        self.wait(6.9)
        
        # ----------------------------------------------------
        # Sentence 4 (29.8s -> 35.8s): The Extended ER (EER) Solution
        # ----------------------------------------------------
        sol_banner = RoundedRectangle(corner_radius=0.08, width=12.6, height=0.65, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.98, stroke_width=2.0).move_to(DOWN * 2.45)
        sol_t = Text("THE SOLUTION: EXTENDED ER (EER) • Superclasses, Subclasses & Type Inheritance", font=FONT_MAIN, font_size=15, color=COLOR_GREEN, weight="BOLD").move_to(sol_banner)
        
        self.play(
            FadeIn(sol_banner, shift=UP * 0.1),
            FadeIn(sol_t),
            run_time=1.2
        )
        self.wait(4.1)
