from manim import *
import numpy as np

def make_label(text, font_size=20, color=WHITE, weight=BOLD, **kwargs):
    mob = Text(text, font="Segoe UI", font_size=40, color=color, weight=weight, **kwargs)
    mob.scale(font_size / 40.0)
    return mob

class Scene03(ThreeDScene):
    def construct(self):
        # ----------------------------------------------------
        # Visual Styling & Palette
        # ----------------------------------------------------
        self.camera.background_color = "#0A0F1D"
        
        FONT_MAIN = "Segoe UI"
        COLOR_CYAN = "#00F0FF"
        COLOR_AMBER = "#F59E0B"
        COLOR_GREEN = "#10B981"
        COLOR_PURPLE = "#A855F7"
        COLOR_DARK = "#0D182E"
        
        # ----------------------------------------------------
        # Fixed 2D Universal Header (NO TOP WATERMARK)
        # ----------------------------------------------------
        badge_box = RoundedRectangle(
            corner_radius=0.08, width=3.8, height=0.5,
            color=COLOR_PURPLE, fill_color=COLOR_PURPLE, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = make_label("PART 03 • SPECIALIZATION & INHERITANCE", font_size=13, color=COLOR_PURPLE).move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = make_label("EER Multi-Tier Inheritance in 3D Space", font_size=24, color=WHITE)
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.add_fixed_in_frame_mobjects(header)
        
        # Fixed intro banner
        banner_box = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        banner_t = make_label("HIERARCHICAL ABSTRACTION: Superclass / Subclass relationships form an inheritance lattice", font_size=14, color=COLOR_PURPLE).move_to(banner_box)
        banner_grp = VGroup(banner_box, banner_t)
        self.add_fixed_in_frame_mobjects(banner_grp)
        
        # Fixed bottom summary banner (revealed later)
        summary_box = RoundedRectangle(corner_radius=0.08, width=11.6, height=0.6, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.98, stroke_width=2.0).move_to(DOWN * 2.5)
        summary_t = make_label("ATTRIBUTE INHERITANCE: Subclasses automatically inherit all Superclass attributes & relationships", font_size=14, color=COLOR_CYAN).move_to(summary_box)
        summary_grp = VGroup(summary_box, summary_t)
        
        # ----------------------------------------------------
        # 3D Scene Setup: Camera angle & Lowered Pedestals
        # ----------------------------------------------------
        self.set_camera_orientation(phi=55 * DEGREES, theta=-55 * DEGREES)
        
        # Superclass Pedestal: PERSON (Comfortably positioned below header/banner)
        p_sup = np.array([0.0, 0.4, 0.6])
        sup_cube = Prism(dimensions=[3.6, 2.0, 0.4], fill_color=COLOR_DARK, fill_opacity=0.9, stroke_color=COLOR_CYAN, stroke_width=2.0).move_to(p_sup)
        
        sup_lbl = make_label("PERSON [Superclass]", font_size=16, color=WHITE).move_to(p_sup + OUT * 0.35 + UP * 0.2)
        sup_attrs = make_label("SSN [PK] • Name • Address • Email", font_size=12, color=COLOR_CYAN).next_to(sup_lbl, DOWN, buff=0.15)
        sup_grp = VGroup(sup_cube, sup_lbl, sup_attrs)
        
        # Subclass Pedestals (Lower tier)
        p_sub1 = np.array([-3.4, -1.8, -0.6])
        sub1_cube = Prism(dimensions=[3.0, 1.8, 0.4], fill_color=COLOR_DARK, fill_opacity=0.9, stroke_color=COLOR_GREEN, stroke_width=1.8).move_to(p_sub1)
        sub1_lbl = make_label("STUDENT [Subclass]", font_size=15, color=WHITE).move_to(p_sub1 + OUT * 0.35 + UP * 0.2)
        sub1_attrs = make_label("Specific: Major, GPA\nInherited: SSN, Name, Email", font_size=11, color=COLOR_GREEN, line_spacing=1.1).next_to(sub1_lbl, DOWN, buff=0.12)
        sub1_grp = VGroup(sub1_cube, sub1_lbl, sub1_attrs)
        
        p_sub2 = np.array([3.4, -1.8, -0.6])
        sub2_cube = Prism(dimensions=[3.0, 1.8, 0.4], fill_color=COLOR_DARK, fill_opacity=0.9, stroke_color=COLOR_AMBER, stroke_width=1.8).move_to(p_sub2)
        sub2_lbl = make_label("FACULTY [Subclass]", font_size=15, color=WHITE).move_to(p_sub2 + OUT * 0.35 + UP * 0.2)
        sub2_attrs = make_label("Specific: Rank, Salary\nInherited: SSN, Name, Email", font_size=11, color=COLOR_AMBER, line_spacing=1.1).next_to(sub2_lbl, DOWN, buff=0.12)
        sub2_grp = VGroup(sub2_cube, sub2_lbl, sub2_attrs)
        
        # 3D Conduits
        conduit1 = Line3D(start=p_sup + DOWN * 0.9, end=p_sub1 + UP * 0.8, color=COLOR_GREEN, thickness=0.035)
        conduit2 = Line3D(start=p_sup + DOWN * 0.9, end=p_sub2 + UP * 0.8, color=COLOR_AMBER, thickness=0.035)
        
        # Specialization indicator circle (d = disjoint)
        spec_node = Circle(radius=0.28, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=1.0, stroke_width=2.0).move_to(p_sup + DOWN * 0.9)
        spec_txt = make_label("d", font_size=16, color=COLOR_PURPLE).move_to(spec_node)
        spec_grp = VGroup(spec_node, spec_txt)
        
        # ----------------------------------------------------
        # Sentence 0 (0.0s -> 6.5s): Philosophies
        # ----------------------------------------------------
        self.play(FadeIn(sup_grp), run_time=1.5)
        self.wait(5.0)
        
        # ----------------------------------------------------
        # Sentence 1 (6.5s -> 17.3s): Top-Down Specialization
        # ----------------------------------------------------
        spec_badge = make_label("Top-Down: SPECIALIZATION", font_size=13, color=COLOR_PURPLE).move_to(np.array([0.0, -0.9, 0.2]))
        
        self.play(
            FadeIn(spec_grp),
            Create(conduit1),
            Create(conduit2),
            FadeIn(spec_badge),
            run_time=2.0
        )
        self.play(
            FadeIn(sub1_grp, shift=DOWN * 0.3),
            FadeIn(sub2_grp, shift=DOWN * 0.3),
            run_time=2.2
        )
        self.wait(6.6)
        
        # ----------------------------------------------------
        # Sentence 2 (17.3s -> 25.2s): Bottom-Up Generalization & Camera Orbit
        # ----------------------------------------------------
        gen_badge = make_label("Bottom-Up: GENERALIZATION", font_size=13, color=COLOR_CYAN).move_to(np.array([0.0, -0.9, 0.2]))
        
        self.play(
            Transform(spec_badge, gen_badge),
            run_time=1.2
        )
        self.move_camera(phi=48 * DEGREES, theta=-35 * DEGREES, run_time=4.5)
        self.wait(2.2)
        
        # ----------------------------------------------------
        # Sentence 3 (25.2s -> 37.4s): Attribute Inheritance & Conduits Streaming
        # ----------------------------------------------------
        self.add_fixed_in_frame_mobjects(summary_grp)
        self.play(FadeIn(summary_grp, shift=UP * 0.15), run_time=1.2)
        
        orb1 = Sphere(radius=0.16, color=COLOR_CYAN).move_to(conduit1.get_start())
        orb2 = Sphere(radius=0.16, color=COLOR_CYAN).move_to(conduit2.get_start())
        
        self.play(
            FadeIn(orb1), FadeIn(orb2),
            run_time=0.6
        )
        self.play(
            orb1.animate.move_to(conduit1.get_end()),
            orb2.animate.move_to(conduit2.get_end()),
            run_time=2.2
        )
        self.play(
            FadeOut(orb1), FadeOut(orb2),
            sub1_cube.animate.set_stroke(color=COLOR_CYAN, width=3.5),
            sub2_cube.animate.set_stroke(color=COLOR_CYAN, width=3.5),
            run_time=1.0
        )
        self.move_camera(theta=-65 * DEGREES, run_time=4.0)
        self.wait(3.0)
