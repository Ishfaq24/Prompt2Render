from manim import *
import numpy as np

class Scene02(Scene):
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
            color=COLOR_RED, fill_color=COLOR_RED, fill_opacity=0.15, stroke_width=1.5
        )
        badge_txt = Text("PART 02 • FILE SYSTEM FLAW", font=FONT_MAIN, font_size=11, color=COLOR_RED, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("Why Traditional File Systems Collapsed", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentences 0, 1, 2 (0.8s -> 13.4s): Two Isolated Applications
        # ----------------------------------------------------
        def create_app_silo(app_name, file_name, lines, color, pos):
            card = RoundedRectangle(corner_radius=0.12, width=5.4, height=3.2, color=color, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.8).move_to(pos)
            top = RoundedRectangle(corner_radius=0.08, width=5.4, height=0.45, color=color, fill_color=color, fill_opacity=0.22, stroke_width=0).move_to(card.get_top() + DOWN * 0.22)
            app_t = Text(app_name, font=FONT_MAIN, font_size=12, color=WHITE, weight="BOLD").move_to(top.get_left() + RIGHT * 1.5)
            badge_icon = Text("[FLAT FILE]", font=FONT_MAIN, font_size=10, color=color, weight="BOLD").move_to(top.get_right() + LEFT * 1.0)
            
            f_label = Text(f"Direct Disk File: {file_name}", font=FONT_MAIN, font_size=11, color=COLOR_TEXT_MUTED).next_to(top, DOWN, buff=0.2)
            
            box = RoundedRectangle(corner_radius=0.08, width=4.8, height=1.6, color=COLOR_BORDER, fill_color="#0A1120", fill_opacity=1, stroke_width=1.2).next_to(f_label, DOWN, buff=0.15)
            
            mobs = VGroup()
            for line in lines:
                mobs.add(Text(line, font="Consolas", font_size=11, color=WHITE))
            mobs.arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(box.get_center())
            
            return VGroup(card, top, app_t, badge_icon, f_label, box, mobs)

        silo_billing = create_app_silo(
            "Billing Application", "billing_data.csv",
            ["cust_id: 1042", "name: 'John Miller'", "address: '742 Evergreen'", "balance: $140.00"],
            COLOR_BLUE, LEFT * 3.4 + UP * 0.4
        )
        
        silo_shipping = create_app_silo(
            "Shipping Application", "shipping_data.csv",
            ["order_id: 9918", "recipient: 'John Miller'", "ship_to: '742 Evergreen'", "status: 'Pending'"],
            COLOR_PURPLE, RIGHT * 3.4 + UP * 0.4
        )
        
        self.play(
            FadeIn(silo_billing, shift=RIGHT * 0.3),
            FadeIn(silo_shipping, shift=LEFT * 0.3),
            run_time=1.5
        )
        self.wait(10.5)
        
        # ----------------------------------------------------
        # Sentence 3 (13.4s -> 19.5s): Crisis 1 - Data Redundancy
        # ----------------------------------------------------
        redundancy_badge = RoundedRectangle(corner_radius=0.08, width=8.5, height=0.5, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.2, stroke_width=1.5).move_to(DOWN * 1.8)
        redundancy_txt = Text("CRISIS 1: DATA REDUNDANCY (Duplicate Fields Stored Repeatedly)", font=FONT_MAIN, font_size=11, color=COLOR_AMBER, weight="BOLD").move_to(redundancy_badge)
        
        hl_left = RoundedRectangle(corner_radius=0.06, width=4.6, height=0.32, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.35, stroke_width=1.5).move_to(silo_billing[6][2].get_center())
        hl_right = RoundedRectangle(corner_radius=0.06, width=4.6, height=0.32, color=COLOR_AMBER, fill_color=COLOR_AMBER, fill_opacity=0.35, stroke_width=1.5).move_to(silo_shipping[6][2].get_center())
        
        self.play(
            FadeIn(redundancy_badge),
            FadeIn(redundancy_txt),
            Create(hl_left),
            Create(hl_right),
            run_time=1.2
        )
        self.wait(4.8)
        
        # ----------------------------------------------------
        # Sentence 4 (19.5s -> 24.8s): Crisis 2 - Data Inconsistency
        # ----------------------------------------------------
        inconsistency_badge = RoundedRectangle(corner_radius=0.08, width=8.5, height=0.5, color=COLOR_RED, fill_color=COLOR_RED, fill_opacity=0.25, stroke_width=1.5).move_to(DOWN * 1.8)
        inconsistency_txt = Text("CRISIS 2: DATA INCONSISTENCY (Conflicting Realities Across Files)", font=FONT_MAIN, font_size=11, color=COLOR_RED, weight="BOLD").move_to(inconsistency_badge)
        
        updated_billing = Text("address: '10 Downing' [NEW]", font="Consolas", font_size=11, color=COLOR_GREEN, weight="BOLD").move_to(silo_billing[6][2].get_center())
        stale_shipping = Text("ship_to: '742 Evergr' [STALE!]", font="Consolas", font_size=11, color=COLOR_RED, weight="BOLD").move_to(silo_shipping[6][2].get_center())
        
        self.play(
            ReplacementTransform(redundancy_badge, inconsistency_badge),
            ReplacementTransform(redundancy_txt, inconsistency_txt),
            Transform(silo_billing[6][2], updated_billing),
            Transform(silo_shipping[6][2], stale_shipping),
            hl_left.animate.set_stroke(color=COLOR_GREEN).set_fill(color=COLOR_GREEN, opacity=0.3),
            hl_right.animate.set_stroke(color=COLOR_RED).set_fill(color=COLOR_RED, opacity=0.3),
            run_time=1.2
        )
        self.wait(4.0)
        
        # ----------------------------------------------------
        # Sentence 5 (24.8s -> 35.0s): Triple Systemic Failures (Clean 3 Cards)
        # ----------------------------------------------------
        self.play(
            FadeOut(silo_billing),
            FadeOut(silo_shipping),
            FadeOut(hl_left),
            FadeOut(hl_right),
            FadeOut(inconsistency_badge),
            FadeOut(inconsistency_txt),
            run_time=0.8
        )
        
        def make_failure_card(title, line1, line2, color, x_pos):
            box = RoundedRectangle(corner_radius=0.1, width=3.8, height=3.0, color=color, fill_color=COLOR_DARK, fill_opacity=0.95, stroke_width=1.5).move_to(np.array([x_pos, 0.4, 0]))
            t_bar = RoundedRectangle(corner_radius=0.08, width=3.8, height=0.45, color=color, fill_color=color, fill_opacity=0.25, stroke_width=0).move_to(box.get_top() + DOWN * 0.22)
            tit = Text(title, font=FONT_MAIN, font_size=12, color=WHITE, weight="BOLD").move_to(t_bar)
            
            t_l1 = Text(line1, font=FONT_MAIN, font_size=11, color=WHITE).next_to(t_bar, DOWN, buff=0.4)
            t_l2 = Text(line2, font=FONT_MAIN, font_size=11, color=COLOR_TEXT_MUTED).next_to(t_l1, DOWN, buff=0.25)
            
            return VGroup(box, t_bar, tit, t_l1, t_l2)
            
        c1 = make_failure_card("NO CONCURRENCY", "Simultaneous writes", "corrupt file records.", COLOR_RED, -4.0)
        c2 = make_failure_card("NO CRASH RECOVERY", "Power loss leaves", "half-written bytes.", COLOR_AMBER, 0.0)
        c3 = make_failure_card("DATA ISOLATION", "Requires custom code", "for every single query.", COLOR_PURPLE, 4.0)
        
        verdict_box = RoundedRectangle(corner_radius=0.08, width=10.0, height=0.55, color=COLOR_RED, fill_color=COLOR_RED, fill_opacity=0.18, stroke_width=1.5).move_to(DOWN * 1.9)
        verdict = Text("RESULT: Flat files cannot guarantee integrity, security, or crash safety at scale.", font=FONT_MAIN, font_size=11, color=COLOR_RED, weight="BOLD").move_to(verdict_box)
        
        self.play(
            FadeIn(c1, shift=UP * 0.2),
            FadeIn(c2, shift=UP * 0.2),
            FadeIn(c3, shift=UP * 0.2),
            FadeIn(verdict_box),
            FadeIn(verdict),
            run_time=1.5
        )
        self.wait(7.8)
