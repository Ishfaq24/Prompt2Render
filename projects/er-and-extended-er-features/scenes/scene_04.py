from manim import *
import numpy as np

def make_label(text, font_size=20, color=WHITE, weight=BOLD, **kwargs):
    mob = Text(text, font="Segoe UI", font_size=40, color=color, weight=weight, **kwargs)
    mob.scale(font_size / 40.0)
    return mob

class Scene04(ThreeDScene):
    def construct(self):
        # ----------------------------------------------------
        # Visual Styling & Palette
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
        COLOR_BORDER = "#1E293B"
        COLOR_TEXT_MUTED = "#94A3B8"
        
        # ----------------------------------------------------
        # Fixed 2D Universal Header (NO TOP WATERMARK)
        # ----------------------------------------------------
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.8, height=0.5,
            color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = make_label("PART 04 • EER CONSTRAINTS & MATRIX", font_size=13, color=COLOR_GREEN).move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = make_label("Disjointness (d/o) & Completeness Quadrants", font_size=24, color=WHITE)
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.add_fixed_in_frame_mobjects(header)
        
        # Fixed intro banner
        banner_box = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        banner_t = make_label("GOVERNING HIERARCHIES: Structural rules defining subclass exclusivity & completeness", font_size=14, color=COLOR_GREEN).move_to(banner_box)
        banner_grp = VGroup(banner_box, banner_t)
        self.add_fixed_in_frame_mobjects(banner_grp)
        
        # ----------------------------------------------------
        # 3D Scene Setup
        # ----------------------------------------------------
        self.set_camera_orientation(phi=55 * DEGREES, theta=-55 * DEGREES)
        
        # LEFT: DISJOINT (d) STAGE
        p_d1 = np.array([-4.4, -0.8, 0.0])
        p_d2 = np.array([-1.6, -0.8, 0.0])
        
        prism_eng = Prism(dimensions=[2.2, 1.6, 0.5], fill_color=COLOR_DARK, fill_opacity=0.9, stroke_color=COLOR_CYAN, stroke_width=2.0).move_to(p_d1)
        lbl_eng = make_label("ENGINEER", font_size=15, color=COLOR_CYAN).move_to(p_d1 + OUT * 0.35)
        
        prism_sec = Prism(dimensions=[2.2, 1.6, 0.5], fill_color=COLOR_DARK, fill_opacity=0.9, stroke_color=COLOR_GREEN, stroke_width=2.0).move_to(p_d2)
        lbl_sec = make_label("SECRETARY", font_size=15, color=COLOR_GREEN).move_to(p_d2 + OUT * 0.35)
        
        d_barrier = Line3D(start=np.array([-3.0, -1.6, 0]), end=np.array([-3.0, 0.2, 0]), color=COLOR_RED, thickness=0.035)
        d_badge = make_label("[ d ] DISJOINT: Mutually Exclusive (A ∩ B = ∅)", font_size=13, color=COLOR_CYAN).move_to(np.array([-3.0, 0.6, 0.1]))
        
        disjoint_grp = VGroup(prism_eng, lbl_eng, prism_sec, lbl_sec, d_barrier, d_badge)
        
        # RIGHT: OVERLAPPING (o) STAGE
        p_o1 = np.array([1.6, -0.8, 0.0])
        p_o2 = np.array([3.6, -0.8, 0.0])
        
        prism_stu = Prism(dimensions=[2.2, 1.6, 0.5], fill_color=COLOR_DARK, fill_opacity=0.8, stroke_color=COLOR_AMBER, stroke_width=2.0).move_to(p_o1)
        lbl_stu = make_label("STUDENT", font_size=15, color=COLOR_AMBER).move_to(p_o1 + OUT * 0.35)
        
        prism_emp = Prism(dimensions=[2.2, 1.6, 0.5], fill_color=COLOR_DARK, fill_opacity=0.8, stroke_color=COLOR_PURPLE, stroke_width=2.0).move_to(p_o2)
        lbl_emp = make_label("EMPLOYEE", font_size=15, color=COLOR_PURPLE).move_to(p_o2 + OUT * 0.35)
        
        p_inter = np.array([2.6, -0.8, 0.08])
        prism_inter = Prism(dimensions=[0.8, 1.6, 0.55], fill_color=COLOR_AMBER, fill_opacity=0.35, stroke_color=WHITE, stroke_width=2.2).move_to(p_inter)
        lbl_inter = make_label("TA", font_size=13, color=WHITE).move_to(p_inter + OUT * 0.38)
        
        o_badge = make_label("[ o ] OVERLAPPING: Shared Intersection (A ∩ B ≠ ∅)", font_size=13, color=COLOR_AMBER).move_to(np.array([2.6, 0.6, 0.1]))
        
        overlap_grp = VGroup(prism_stu, lbl_stu, prism_emp, lbl_emp, prism_inter, lbl_inter, o_badge)
        
        # ----------------------------------------------------
        # Sentence 0 (0.0s -> 8.2s): Intro to Constraints
        # ----------------------------------------------------
        self.play(FadeIn(disjoint_grp), run_time=1.8)
        self.wait(6.0)
        
        # ----------------------------------------------------
        # Sentence 1 & 2 (8.2s -> 16.5s): Disjoint Subclass Exclusivity
        # ----------------------------------------------------
        pulse_box = RoundedRectangle(corner_radius=0.08, width=5.6, height=0.5, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(DOWN * 2.2 + LEFT * 3.0)
        pulse_t = make_label("DISJOINT: Entity belongs to AT MOST ONE subclass", font_size=13, color=COLOR_CYAN).move_to(pulse_box)
        pulse_grp = VGroup(pulse_box, pulse_t)
        self.add_fixed_in_frame_mobjects(pulse_grp)
        
        self.play(FadeIn(pulse_grp, shift=UP * 0.1), run_time=1.0)
        self.wait(7.0)
        
        # ----------------------------------------------------
        # Sentence 3 (16.5s -> 25.2s): Overlapping Subclass Multi-membership
        # ----------------------------------------------------
        self.play(FadeIn(overlap_grp), run_time=1.5)
        
        pulse_box2 = RoundedRectangle(corner_radius=0.08, width=5.6, height=0.5, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(DOWN * 2.2 + RIGHT * 3.0)
        pulse_t2 = make_label("OVERLAPPING: Entity belongs to MULTIPLE subclasses", font_size=13, color=COLOR_AMBER).move_to(pulse_box2)
        pulse_grp2 = VGroup(pulse_box2, pulse_t2)
        self.add_fixed_in_frame_mobjects(pulse_grp2)
        
        self.play(FadeIn(pulse_grp2, shift=UP * 0.1), run_time=1.0)
        self.move_camera(phi=48 * DEGREES, theta=-40 * DEGREES, run_time=4.5)
        self.wait(1.5)
        
        # ----------------------------------------------------
        # Sentence 4 (25.2s -> 35.6s): The 4 Quadrants Matrix
        # ----------------------------------------------------
        # Fade out 3D models and pulse boxes to reveal 2x2 Matrix with ZERO overlaps
        self.play(
            FadeOut(disjoint_grp),
            FadeOut(overlap_grp),
            FadeOut(pulse_grp),
            FadeOut(pulse_grp2),
            FadeOut(banner_box),
            FadeOut(banner_t),
            run_time=0.8
        )
        
        matrix_bg = RoundedRectangle(corner_radius=0.1, width=12.2, height=3.0, color=COLOR_GREEN, fill_color="#070D18", fill_opacity=0.98, stroke_width=2.0).move_to(UP * 0.2)
        
        m_title = make_label("THE 4 EER CONSTRAINT QUADRANTS", font_size=15, color=COLOR_GREEN).move_to(matrix_bg.get_top() + DOWN * 0.3)
        
        col1_hdr = make_label("Disjoint (d) [Exclusive]", font_size=14, color=COLOR_CYAN).move_to(matrix_bg.get_top() + DOWN * 0.75 + LEFT * 2.4)
        col2_hdr = make_label("Overlapping (o) [Shared]", font_size=14, color=COLOR_AMBER).move_to(matrix_bg.get_top() + DOWN * 0.75 + RIGHT * 2.8)
        
        r1_lbl = make_label("Total (=)\n[Mandatory]", font_size=13, color=WHITE, line_spacing=1.1).move_to(matrix_bg.get_left() + RIGHT * 1.3 + UP * 0.1)
        r2_lbl = make_label("Partial (-)\n[Optional]", font_size=13, color=COLOR_TEXT_MUTED, line_spacing=1.1).move_to(matrix_bg.get_left() + RIGHT * 1.3 + DOWN * 0.8)
        
        q1 = make_label("Total Disjoint [d, =]\ne.g. Current vs Alumnus", font_size=13, color=COLOR_CYAN, line_spacing=1.1).move_to(matrix_bg.get_center() + LEFT * 2.4 + UP * 0.1)
        q2 = make_label("Total Overlap [o, =]\ne.g. Vehicle = Car / Truck", font_size=13, color=COLOR_AMBER, line_spacing=1.1).move_to(matrix_bg.get_center() + RIGHT * 2.8 + UP * 0.1)
        q3 = make_label("Partial Disjoint [d, -]\ne.g. Employee = Engineer / Sec", font_size=13, color=COLOR_CYAN, line_spacing=1.1).move_to(matrix_bg.get_center() + LEFT * 2.4 + DOWN * 0.8)
        q4 = make_label("Partial Overlap [o, -]\ne.g. Person = Student / Staff", font_size=13, color=COLOR_AMBER, line_spacing=1.1).move_to(matrix_bg.get_center() + RIGHT * 2.8 + DOWN * 0.8)
        
        div_h = Line(matrix_bg.get_left() + UP * 0.45, matrix_bg.get_right() + UP * 0.45, color=COLOR_BORDER, stroke_width=1.2)
        div_v = Line(matrix_bg.get_top() + DOWN * 0.55 + LEFT * 0.1, matrix_bg.get_bottom() + LEFT * 0.1, color=COLOR_BORDER, stroke_width=1.2)
        
        bottom_bar = RoundedRectangle(corner_radius=0.08, width=12.2, height=0.6, color=COLOR_GREEN, fill_color=COLOR_GREEN, fill_opacity=0.18, stroke_width=1.5).move_to(DOWN * 1.9)
        bottom_t = make_label("THE 4 EER QUADRANTS: Unambiguous mathematical constraints for production database schemas", font_size=13, color=COLOR_GREEN).move_to(bottom_bar)
        
        matrix_grp = VGroup(matrix_bg, m_title, col1_hdr, col2_hdr, r1_lbl, r2_lbl, q1, q2, q3, q4, div_h, div_v, bottom_bar, bottom_t)
        self.add_fixed_in_frame_mobjects(matrix_grp)
        
        self.play(FadeIn(matrix_grp, shift=UP * 0.2), run_time=1.5)
        self.wait(7.7)
