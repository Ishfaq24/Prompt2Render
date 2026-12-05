from manim import *
import numpy as np

class Scene03(Scene):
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
        badge_txt = Text("PART 03 • ENGINE ANATOMY", font=FONT_MAIN, font_size=11, color=COLOR_CYAN, weight="BOLD").move_to(badge_box)
        badge = VGroup(badge_box, badge_txt).to_corner(UL, buff=0.4)
        
        title_txt = Text("The Internal Architecture of a Modern DBMS", font=FONT_MAIN, font_size=18, color=WHITE, weight="BOLD")
        title_txt.next_to(badge, RIGHT, buff=0.35)
        
        div_line = Line(LEFT * 6.8, RIGHT * 6.8, stroke_color="#1E293B", stroke_width=1.5)
        div_line.move_to(np.array([0.0, 2.95, 0]))
        
        header = VGroup(badge, title_txt, div_line)
        self.play(FadeIn(header, shift=DOWN * 0.15), run_time=0.8)
        
        # ----------------------------------------------------
        # Sentences 0 & 1 (0.8s -> 16.8s): Guardian Architecture
        # ----------------------------------------------------
        apps_bar = RoundedRectangle(corner_radius=0.08, width=10.4, height=0.6, color=COLOR_BLUE, fill_color=COLOR_DARK, fill_opacity=0.92, stroke_width=1.5).move_to(UP * 2.3)
        apps_t = Text("CLIENT APPLICATIONS & USER INTERFACES (SQL Queries, Microservices, APIs)", font=FONT_MAIN, font_size=11, color=COLOR_BLUE, weight="BOLD").move_to(apps_bar)
        
        dbms_container = RoundedRectangle(corner_radius=0.12, width=10.4, height=3.3, color=COLOR_CYAN, fill_color="#080E1C", fill_opacity=0.95, stroke_width=1.8).move_to(UP * 0.1)
        dbms_title = Text("DATABASE MANAGEMENT SYSTEM (CORE SUBSYSTEMS)", font=FONT_MAIN, font_size=12, color=COLOR_CYAN, weight="BOLD").move_to(dbms_container.get_top() + DOWN * 0.28)
        
        storage_bar = RoundedRectangle(corner_radius=0.08, width=10.4, height=0.6, color="#64748B", fill_color=COLOR_DARK, fill_opacity=0.92, stroke_width=1.5).move_to(DOWN * 2.2)
        storage_t = Text("PHYSICAL STORAGE HARDWARE (NVMe SSD / 4KB Disk Pages / Raw Data)", font=FONT_MAIN, font_size=11, color=COLOR_TEXT_MUTED, weight="BOLD").move_to(storage_bar)
        
        self.play(
            FadeIn(apps_bar),
            FadeIn(apps_t),
            FadeIn(dbms_container),
            FadeIn(dbms_title),
            FadeIn(storage_bar),
            FadeIn(storage_t),
            run_time=1.5
        )
        self.wait(14.0)
        
        # ----------------------------------------------------
        # Sentence 2 (16.8s -> 23.4s): Query Processor Layer
        # ----------------------------------------------------
        qp_box = RoundedRectangle(corner_radius=0.08, width=9.8, height=0.6, color=COLOR_PURPLE, fill_color=COLOR_DARK, fill_opacity=0.9, stroke_width=1.5).move_to(UP * 0.85)
        qp_t = Text("1. QUERY PROCESSOR:  Parser  ->  Semantic Checker  ->  Cost Optimizer  ->  Plan", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(qp_box)
        
        self.play(
            FadeIn(qp_box, shift=DOWN * 0.1),
            FadeIn(qp_t),
            run_time=1.2
        )
        self.wait(5.0)
        
        # ----------------------------------------------------
        # Sentence 3 (23.4s -> 28.6s): Storage Manager & Buffer Pool
        # ----------------------------------------------------
        sm_box = RoundedRectangle(corner_radius=0.08, width=9.8, height=0.6, color=COLOR_GREEN, fill_color=COLOR_DARK, fill_opacity=0.9, stroke_width=1.5).move_to(UP * 0.1)
        sm_t = Text("2. STORAGE MANAGER:  Buffer Pool (RAM Cache)  ->  Page Allocation (4KB Blocks)", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(sm_box)
        
        self.play(
            FadeIn(sm_box, shift=DOWN * 0.1),
            FadeIn(sm_t),
            run_time=1.0
        )
        self.wait(4.0)
        
        # ----------------------------------------------------
        # Sentence 4 (28.6s -> 37.5s): Transaction Manager & ACID
        # ----------------------------------------------------
        tm_box = RoundedRectangle(corner_radius=0.08, width=9.8, height=0.6, color=COLOR_AMBER, fill_color=COLOR_DARK, fill_opacity=0.9, stroke_width=1.5).move_to(DOWN * 0.65)
        tm_t = Text("3. TRANSACTION & RECOVERY:  Lock Manager (Concurrency)  ->  WAL Logger", font=FONT_MAIN, font_size=11, color=WHITE, weight="BOLD").move_to(tm_box)
        
        # 4 ACID Badges cleanly positioned at y = -1.25
        acid_pills = VGroup()
        acid_data = [("A", "Atomic", COLOR_RED), ("C", "Consistent", COLOR_GREEN), ("I", "Isolated", COLOR_CYAN), ("D", "Durable", COLOR_AMBER)]
        for letter, full, col in acid_data:
            p_card = RoundedRectangle(corner_radius=0.06, width=2.2, height=0.38, color=col, fill_color=col, fill_opacity=0.2, stroke_width=1.2)
            p_txt = Text(f"[{letter}] {full}", font=FONT_MAIN, font_size=10, color=WHITE, weight="BOLD").move_to(p_card)
            acid_pills.add(VGroup(p_card, p_txt))
        acid_pills.arrange(RIGHT, buff=0.3).move_to(DOWN * 1.25)
        
        self.play(
            FadeIn(tm_box, shift=DOWN * 0.1),
            FadeIn(tm_t),
            FadeIn(acid_pills, shift=UP * 0.1),
            run_time=1.5
        )
        self.wait(7.0)
