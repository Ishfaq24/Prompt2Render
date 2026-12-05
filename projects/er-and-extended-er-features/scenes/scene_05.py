from manim import *
import numpy as np

def make_label(text, font_size=20, color=WHITE, weight=BOLD, **kwargs):
    mob = Text(text, font="Segoe UI", font_size=40, color=color, weight=weight, **kwargs)
    mob.scale(font_size / 40.0)
    return mob

class Scene05(Scene):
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
            color=COLOR_BLUE, fill_color=COLOR_BLUE, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = make_label("PART 05 • ADVANCED EER ABSTRACTIONS", font_size=13, color=COLOR_BLUE).move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = make_label("Aggregation & Union Categories (U)", font_size=24, color=WHITE)
        title_txt.next_to(badge, RIGHT, buff=0.4)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentence 0 (0.0s -> 6.1s): Intro to Advanced Abstractions
        # ----------------------------------------------------
        banner_box = RoundedRectangle(corner_radius=0.08, width=11.2, height=0.6, color=COLOR_BLUE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(UP * 2.2)
        banner_t = make_label("BEYOND INHERITANCE: Aggregation & Categories for complex relationship dynamics", font_size=14, color=COLOR_BLUE).move_to(banner_box)
        
        self.play(FadeIn(banner_box), FadeIn(banner_t), run_time=1.0)
        self.wait(4.3)
        
        # ----------------------------------------------------
        # Sentence 1 (6.1s -> 17.7s): Aggregation
        # ----------------------------------------------------
        # Left Panel for Aggregation
        agg_panel = RoundedRectangle(corner_radius=0.12, width=6.1, height=4.4, color=COLOR_CYAN, fill_color="#071022", fill_opacity=0.85, stroke_width=1.8).move_to(LEFT * 3.4 + DOWN * 0.4)
        agg_tag = make_label("1. AGGREGATION [Relationship as Entity]", font_size=13, color=COLOR_CYAN).move_to(agg_panel.get_top() + DOWN * 0.3)
        
        # Entities: EMPLOYEE <-> WORKS_ON <-> PROJECT
        ent_emp = RoundedRectangle(corner_radius=0.08, width=1.6, height=0.75, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 5.1 + UP * 0.35)
        txt_emp = make_label("EMPLOYEE", font_size=12, color=WHITE).move_to(ent_emp)
        grp_emp = VGroup(ent_emp, txt_emp)
        
        rel_work = Polygon(UP * 0.42, RIGHT * 0.65, DOWN * 0.42, LEFT * 0.65, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 3.4 + UP * 0.35)
        txt_work = make_label("WORKS_ON", font_size=10, color=COLOR_AMBER).move_to(rel_work)
        grp_work = VGroup(rel_work, txt_work)
        
        ent_proj = RoundedRectangle(corner_radius=0.08, width=1.6, height=0.75, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 1.7 + UP * 0.35)
        txt_proj = make_label("PROJECT", font_size=12, color=WHITE).move_to(ent_proj)
        grp_proj = VGroup(ent_proj, txt_proj)
        
        l_e_w = Line(ent_emp.get_right(), rel_work.get_left(), color=WHITE, stroke_width=1.5)
        l_w_p = Line(rel_work.get_right(), ent_proj.get_left(), color=WHITE, stroke_width=1.5)
        
        # Dashed bounding box for Aggregation (clean separation from agg_tag)
        agg_box = DashedVMobject(RoundedRectangle(corner_radius=0.1, width=5.5, height=1.35, color=COLOR_GREEN, stroke_width=2.0).move_to(LEFT * 3.4 + UP * 0.35), num_dashes=36)
        agg_lbl = make_label("[ Aggregate Meta-Entity ]", font_size=11, color=COLOR_GREEN).move_to(LEFT * 3.4 + UP * 1.15)
        
        # Manager entity below connecting to the aggregate box
        ent_mgr = RoundedRectangle(corner_radius=0.08, width=1.8, height=0.7, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 3.4 + DOWN * 1.75)
        txt_mgr = make_label("MANAGER", font_size=12, color=WHITE).move_to(ent_mgr)
        grp_mgr = VGroup(ent_mgr, txt_mgr)
        
        rel_sup = Polygon(UP * 0.35, RIGHT * 0.6, DOWN * 0.35, LEFT * 0.6, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(LEFT * 3.4 + DOWN * 0.85)
        txt_sup = make_label("SUPERVISES", font_size=9, color=COLOR_PURPLE).move_to(rel_sup)
        grp_sup = VGroup(rel_sup, txt_sup)
        
        l_m_s = Line(ent_mgr.get_top(), rel_sup.get_bottom(), color=WHITE, stroke_width=1.5)
        l_s_a = Line(rel_sup.get_top(), agg_box.get_bottom(), color=WHITE, stroke_width=1.5)
        
        agg_full = VGroup(agg_panel, agg_tag, grp_emp, l_e_w, grp_work, l_w_p, grp_proj, agg_box, agg_lbl, l_m_s, grp_sup, l_s_a, grp_mgr)
        
        self.play(FadeIn(agg_full, shift=RIGHT * 0.2), run_time=2.0)
        self.wait(9.5)
        
        # ----------------------------------------------------
        # Sentence 2 (17.7s -> 31.9s): Union Categories (U)
        # ----------------------------------------------------
        # Right Panel for Union Categories
        cat_panel = RoundedRectangle(corner_radius=0.12, width=6.1, height=4.4, color=COLOR_AMBER, fill_color="#120D1D", fill_opacity=0.85, stroke_width=1.8).move_to(RIGHT * 3.4 + DOWN * 0.4)
        cat_tag = make_label("2. CATEGORIES [U] (Union Types)", font_size=13, color=COLOR_AMBER).move_to(cat_panel.get_top() + DOWN * 0.3)
        
        # 3 Heterogeneous Superclasses
        sup_p = RoundedRectangle(corner_radius=0.06, width=1.5, height=0.6, color=COLOR_CYAN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 1.5 + UP * 0.85)
        sup_p_t = make_label("PERSON", font_size=11, color=WHITE).move_to(sup_p)
        grp_p = VGroup(sup_p, sup_p_t)
        
        sup_b = RoundedRectangle(corner_radius=0.06, width=1.5, height=0.6, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 3.4 + UP * 0.85)
        sup_b_t = make_label("BANK", font_size=11, color=WHITE).move_to(sup_b)
        grp_b = VGroup(sup_b, sup_b_t)
        
        sup_c = RoundedRectangle(corner_radius=0.06, width=1.5, height=0.6, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 5.3 + UP * 0.85)
        sup_c_t = make_label("COMPANY", font_size=11, color=WHITE).move_to(sup_c)
        grp_c = VGroup(sup_c, sup_c_t)
        
        # Category node (U)
        u_node = Circle(radius=0.3, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=1.0, stroke_width=2.0).move_to(RIGHT * 3.4 + DOWN * 0.1)
        u_txt = make_label("U", font_size=16, color=COLOR_AMBER).move_to(u_node)
        grp_u = VGroup(u_node, u_txt)
        
        l_p_u = Line(sup_p.get_bottom(), u_node.get_top() + LEFT * 0.15, color=COLOR_CYAN, stroke_width=1.5)
        l_b_u = Line(sup_b.get_bottom(), u_node.get_top(), color=COLOR_AMBER, stroke_width=1.5)
        l_c_u = Line(sup_c.get_bottom(), u_node.get_top() + RIGHT * 0.15, color=COLOR_PURPLE, stroke_width=1.5)
        
        # Subclass: OWNER
        sub_own = RoundedRectangle(corner_radius=0.08, width=1.6, height=0.75, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(RIGHT * 1.8 + DOWN * 1.3)
        sub_own_t = make_label("OWNER\n[Category]", font_size=11, color=COLOR_GREEN, line_spacing=1.1).move_to(sub_own)
        grp_own = VGroup(sub_own, sub_own_t)
        
        l_u_o = Line(u_node.get_bottom(), sub_own.get_top(), color=COLOR_AMBER, stroke_width=2.0)
        
        # Target Entity: VEHICLE
        ent_veh = RoundedRectangle(corner_radius=0.08, width=1.6, height=0.75, color=COLOR_BLUE, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 5.4 + DOWN * 1.3)
        ent_veh_t = make_label("VEHICLE", font_size=11, color=WHITE).move_to(ent_veh)
        grp_veh = VGroup(ent_veh, ent_veh_t)
        
        # Relationship Diamond: OWNS (properly positioned with zero overlap and clear connector lines)
        rel_owns = Polygon(UP * 0.35, RIGHT * 0.5, DOWN * 0.35, LEFT * 0.5, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(RIGHT * 3.6 + DOWN * 1.3)
        txt_owns = make_label("OWNS", font_size=9, color=COLOR_AMBER).move_to(rel_owns)
        grp_owns = VGroup(rel_owns, txt_owns)
        
        l_o_rel = Line(sub_own.get_right(), rel_owns.get_left(), color=WHITE, stroke_width=1.5)
        l_rel_v = Line(rel_owns.get_right(), ent_veh.get_left(), color=WHITE, stroke_width=1.5)
        
        cat_full = VGroup(cat_panel, cat_tag, grp_p, grp_b, grp_c, l_p_u, l_b_u, l_c_u, grp_u, l_u_o, grp_own, l_o_rel, grp_owns, l_rel_v, grp_veh)
        
        self.play(FadeIn(cat_full, shift=LEFT * 0.2), run_time=2.0)
        self.wait(13.0)
