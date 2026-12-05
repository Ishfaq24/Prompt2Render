
from manim import *
import random
import math

# ==========================================================
# RSA-2048: DID AI BREAK THE INTERNET?
# Vertical cinematic educational reel
# Resolution: 1080 x 1920
# ==========================================================

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30

BG = "#070B14"
BLUE = "#29B6F6"
CYAN = "#00E5FF"
RED = "#FF3D57"
GREEN = "#00E676"
WHITE = "#F4F7FF"
GREY = "#8291A8"
PURPLE = "#9C6BFF"


# Keep every text object inside the portrait frame's horizontal safe area.
# This also prevents long headlines and subtitles from being cropped.
ManimText = Text

def SafeText(*args, **kwargs):
    mob = ManimText(*args, **kwargs)
    max_width = 7.65
    max_height = 10.5
    scale_factor = min(1.0, max_width / max(mob.width, 1e-6),
                       max_height / max(mob.height, 1e-6))
    if scale_factor < 1:
        mob.scale(scale_factor)
    return mob


class RSA2048Reel(Scene):

    def construct(self):

        self.camera.background_color = BG

        # Match the measured 104.40-second scene to the 91.83-second narration.
        original_play = self.play
        sync_scale = 91.83 / 104.40

        def play_synced(*animations, **kwargs):
            if "run_time" in kwargs:
                kwargs["run_time"] *= sync_scale
            else:
                runtimes = [
                    animation.get_run_time()
                    for animation in animations
                    if hasattr(animation, "get_run_time")
                ]
                kwargs["run_time"] = max(runtimes, default=1.0) * sync_scale
            return original_play(*animations, **kwargs)

        self.play = play_synced

        # ---------- GLOBAL HELPERS ----------

        def background_grid():
            lines = VGroup()

            for x in range(-4, 5):
                lines.add(
                    Line(
                        [x, -8, 0],
                        [x, 8, 0],
                        color=BLUE,
                        stroke_width=0.35,
                        stroke_opacity=0.13
                    )
                )

            for y in range(-8, 9):
                lines.add(
                    Line(
                        [-4.5, y, 0],
                        [4.5, y, 0],
                        color=BLUE,
                        stroke_width=0.35,
                        stroke_opacity=0.13
                    )
                )

            return lines

        def heading(text, color=WHITE, size=42):
            obj = SafeText(
                text,
                font_size=size,
                weight=BOLD,
                color=color,
                line_spacing=0.9
            )
            obj.move_to([0, 6.05, 0])
            return obj

        def caption(lines, color=WHITE, size=34):
            group = VGroup()

            for line in lines:
                group.add(
                    SafeText(
                        line,
                        font_size=size,
                        color=color,
                        weight=MEDIUM
                    )
                )

            group.arrange(DOWN, buff=0.16)
            if group.width > 7.65:
                group
            if group.height > 2.55:
                group.scale_to_fit_height(2.55)
            group.move_to([0, -5.05, 0])

            return group

        def replace_caption(new_caption, old_caption=None):
            if old_caption is not None:
                self.play(FadeOut(old_caption), run_time=0.25)

            self.play(FadeIn(new_caption), run_time=0.35)
            return new_caption

        def neural_network():
            random.seed(12)

            layers = [
                [-2.5, -1.2, 0, 1.2, 2.5],
                [-3, -1.8, -0.6, 0.6, 1.8, 3],
                [-2.5, -1.25, 0, 1.25, 2.5],
                [-1.8, -0.6, 0.6, 1.8]
            ]

            nodes = []
            connections = VGroup()

            for i, layer in enumerate(layers):
                current = []

                for y in layer:
                    node = Circle(
                        radius=0.11,
                        color=CYAN,
                        fill_color=BLUE,
                        fill_opacity=0.9,
                        stroke_width=2
                    )
                    node.move_to([i * 1.65 - 2.5, y, 0])
                    current.append(node)
                    nodes.append(node)

                if i > 0:
                    for previous in layers[i - 1]:
                        for current_y in layer:
                            connections.add(
                                Line(
                                    [((i - 1) * 1.65 - 2.5),
                                     previous, 0],
                                    [(i * 1.65 - 2.5),
                                     current_y, 0],
                                    color=BLUE,
                                    stroke_opacity=0.25,
                                    stroke_width=1
                                )
                            )

            return connections, VGroup(*nodes)

        def lock_icon(color=CYAN):
            body = RoundedRectangle(
                width=2.1,
                height=1.8,
                corner_radius=0.25,
                color=color,
                stroke_width=5
            )

            body.shift(DOWN * 0.55)

            shackle = Arc(
                radius=0.65,
                start_angle=0,
                angle=PI,
                color=color,
                stroke_width=5
            )

            shackle.move_to([0, 0.8, 0])

            keyhole = VGroup(
                Circle(
                    radius=0.13,
                    color=color,
                    fill_opacity=1
                ),
                Rectangle(
                    width=0.13,
                    height=0.45,
                    color=color,
                    fill_opacity=1
                ).shift(DOWN * 0.23)
            )

            keyhole.move_to([0, -0.55, 0])

            return VGroup(body, shackle, keyhole)

        # ---------- INTRO ----------

        grid = background_grid()
        self.add(grid)

        title = SafeText(
            "DID AI JUST\nBREAK THE INTERNET?",
            font_size=48,
            weight=BOLD,
            color=WHITE,
            line_spacing=0.9
        )

        title.move_to([0, 5.0, 0])

        lock = lock_icon()
        lock.move_to([0, 0.8, 0])

        self.play(FadeIn(title, shift=UP), run_time=1)
        self.play(Create(lock), run_time=1.5)

        self.play(
            lock.animate.set_color(RED),
            run_time=0.5
        )

        self.play(
            Rotate(lock, angle=0.12),
            run_time=0.3
        )

        crack = Line(
            [-0.1, 1.5, 0],
            [0.25, -0.3, 0],
            color=RED,
            stroke_width=7
        )

        self.play(Create(crack), run_time=0.4)

        cap = caption([
            "One of the world's most",
            "widely used encryption systems?"
        ], size=32)

        self.play(FadeIn(cap), run_time=0.5)
        self.wait(1)

        self.play(
            FadeOut(title),
            FadeOut(lock),
            FadeOut(crack),
            FadeOut(cap)
        )

        # ---------- AI LAB RUMOUR ----------

        title = heading("THE RUMOUR", RED)
        connections, nodes = neural_network()

        connections.shift(UP * 0.5)
        nodes.shift(UP * 0.5)

        self.play(Write(title))
        self.play(Create(connections), run_time=1.2)
        self.play(
            LaggedStart(
                *[FadeIn(n, scale=1.5) for n in nodes],
                lag_ratio=0.06
            ),
            run_time=1.5
        )

        ai_text = SafeText(
            "AI LAB",
            font_size=65,
            color=CYAN,
            weight=BOLD
        ).move_to([0, -0.2, 0])

        self.play(FadeIn(ai_text, scale=1.5))

        cap2 = caption([
            "An advanced AI lab may have",
            "cracked RSA-2048."
        ])

        self.play(FadeIn(cap2))
        self.wait(1)

        self.play(
            FadeOut(title),
            FadeOut(connections),
            FadeOut(nodes),
            FadeOut(ai_text),
            FadeOut(cap2)
        )

        # ---------- ELON MUSK RUMOUR ----------

        title = heading("THE RUMOUR SPREADS", RED)

        post = RoundedRectangle(
            width=7,
            height=4.2,
            corner_radius=0.25,
            color=GREY,
            stroke_width=2
        )

        post.move_to([0, 0.5, 0])

        profile = Circle(
            radius=0.35,
            color=BLUE,
            fill_opacity=0.8
        ).move_to([-2.8, 1.8, 0])

        name = SafeText(
            "ELON MUSK",
            font_size=30,
            weight=BOLD
        ).next_to(profile, RIGHT, buff=0.25)

        quote = SafeText(
            "I've heard the same\nrumour from multiple people.",
            font_size=32,
            color=WHITE,
            line_spacing=0.9
        ).move_to([0, 0.2, 0])

        disclaimer = SafeText(
            "ACKNOWLEDGING A RUMOUR ≠ PROOF",
            font_size=21,
            color=RED,
            weight=BOLD
        ).move_to([0, -1.2, 0])

        self.play(FadeIn(title))
        self.play(Create(post), FadeIn(profile), Write(name))
        self.play(Write(quote))
        self.play(FadeIn(disclaimer))
        self.wait(1)

        self.play(
            FadeOut(title),
            FadeOut(post),
            FadeOut(profile),
            FadeOut(name),
            FadeOut(quote),
            FadeOut(disclaimer)
        )

        # ---------- WHAT IS RSA? ----------

        title = heading("WHAT IS RSA?", CYAN)

        lock = lock_icon(CYAN)
        lock.move_to([0, 1.0, 0])

        rsa = SafeText(
            "RSA-2048",
            font_size=75,
            color=CYAN,
            weight=BOLD
        ).move_to([0, -1.7, 0])

        cap3 = caption([
            "A mathematical security system",
            "used to protect sensitive data",
            "and verify digital identities."
        ], size=29)

        self.play(Write(title))
        self.play(Create(lock))
        self.play(Write(rsa))
        self.play(FadeIn(cap3))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(lock),
            FadeOut(rsa),
            FadeOut(cap3)
        )

        # ---------- PUBLIC AND PRIVATE KEYS ----------

        title = heading("TWO MATHEMATICAL KEYS", CYAN)

        public = RoundedRectangle(
            width=3.1,
            height=2,
            corner_radius=0.2,
            color=BLUE,
            stroke_width=4
        ).move_to([-1.9, 1.5, 0])

        private = RoundedRectangle(
            width=3.1,
            height=2,
            corner_radius=0.2,
            color=GREEN,
            stroke_width=4
        ).move_to([1.9, 1.5, 0])

        public_label = SafeText(
            "PUBLIC\nKEY",
            font_size=35,
            color=BLUE,
            weight=BOLD
        ).move_to(public)

        private_label = SafeText(
            "PRIVATE\nKEY",
            font_size=35,
            color=GREEN,
            weight=BOLD
        ).move_to(private)

        arrow = DoubleArrow(
            LEFT * 0.3,
            RIGHT * 0.3,
            color=WHITE
        ).move_to([0, 1.5, 0])

        cap4 = caption([
            "Public-key cryptography",
            "uses mathematically related keys",
            "for encryption and signatures."
        ], size=29)

        self.play(Write(title))
        self.play(
            Create(public),
            Create(private)
        )
        self.play(
            FadeIn(public_label),
            FadeIn(private_label),
            GrowArrow(arrow)
        )
        self.play(FadeIn(cap4))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(public),
            FadeOut(private),
            FadeOut(public_label),
            FadeOut(private_label),
            FadeOut(arrow),
            FadeOut(cap4)
        )

        # ---------- MATHEMATICAL PROBLEM ----------

        title = heading("THE MATHEMATICAL CHALLENGE", CYAN)

        equation = SafeText(
            "N = p × q",
            font_size=85,
            color=CYAN,
            weight=BOLD
        ).move_to([0, 2, 0])

        p = Circle(
            radius=0.65,
            color=BLUE,
            fill_opacity=0.3
        ).move_to([-1.5, -0.2, 0])

        q = Circle(
            radius=0.65,
            color=PURPLE,
            fill_opacity=0.3
        ).move_to([1.5, -0.2, 0])

        p_label = SafeText("p", font_size=50).move_to(p)
        q_label = SafeText("q", font_size=50).move_to(q)

        question = SafeText(
            "FIND THE TWO PRIME FACTORS",
            font_size=27,
            color=RED,
            weight=BOLD
        ).move_to([0, -1.6, 0])

        cap5 = caption([
            "RSA's security relies on the",
            "difficulty of factoring an",
            "enormous composite number."
        ], size=29)

        self.play(Write(title))
        self.play(Write(equation))
        self.play(
            Create(p),
            Create(q),
            Write(p_label),
            Write(q_label)
        )
        self.play(FadeIn(question))
        self.play(FadeIn(cap5))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(equation),
            FadeOut(p),
            FadeOut(q),
            FadeOut(p_label),
            FadeOut(q_label),
            FadeOut(question),
            FadeOut(cap5)
        )

        # ---------- RSA 2048 ----------

        title = heading("RSA-2048", CYAN)

        bits = SafeText(
            "2048",
            font_size=145,
            weight=BOLD,
            color=CYAN
        ).move_to([0, 1.5, 0])

        binary = SafeText(
            "101101001010110010101101",
            font_size=25,
            color=GREEN
        ).move_to([0, 0, 0])

        bars = VGroup()

        random.seed(9)

        for i in range(28):
            height = random.uniform(0.3, 1.3)
            bar = Rectangle(
                width=0.13,
                height=height,
                fill_color=BLUE,
                fill_opacity=0.8,
                stroke_width=0
            )
            bar.move_to([
                -3.3 + i * 0.245,
                -1.5 + height / 2,
                0
            ])
            bars.add(bar)

        cap6 = caption([
            "A 2048-bit RSA key is",
            "extremely difficult to factor",
            "with known classical methods."
        ], size=29)

        self.play(Write(title))
        self.play(FadeIn(bits, scale=1.5))
        self.play(Write(binary))
        self.play(
            LaggedStart(
                *[GrowFromEdge(b, DOWN) for b in bars],
                lag_ratio=0.025
            ),
            run_time=1.5
        )
        self.play(FadeIn(cap6))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(bits),
            FadeOut(binary),
            FadeOut(bars),
            FadeOut(cap6)
        )

        # ---------- WHAT IF AI SUCCEEDS? ----------

        title = heading("WHAT IF AI FINDS A WAY?", RED)

        connections, nodes = neural_network()

        self.play(Write(title))
        self.play(Create(connections), run_time=1)
        self.play(FadeIn(nodes, lag_ratio=0.04))

        lightning = VGroup()

        for i in range(5):
            lightning.add(
                Line(
                    [-2 + i, -2, 0],
                    [-1.5 + i, 1.5, 0],
                    color=RED,
                    stroke_width=3
                )
            )

        self.play(
            *[Create(x) for x in lightning],
            run_time=0.7
        )

        warning = SafeText(
            "SECURITY AT RISK?",
            font_size=52,
            color=RED,
            weight=BOLD
        ).move_to([0, -3.3, 0])

        self.play(FadeIn(warning))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(connections),
            FadeOut(nodes),
            FadeOut(lightning),
            FadeOut(warning)
        )

        # ---------- POSSIBLE CONSEQUENCES ----------

        title = heading("POTENTIAL CONSEQUENCES", RED)

        items = [
            ("01", "ENCRYPTED DATA"),
            ("02", "DIGITAL SIGNATURES"),
            ("03", "DIGITAL CERTIFICATES"),
        ]

        cards = VGroup()

        for number, label in items:
            card = RoundedRectangle(
                width=7,
                height=1.55,
                corner_radius=0.18,
                color=RED,
                stroke_width=2
            )

            number_text = SafeText(
                number,
                font_size=35,
                color=RED,
                weight=BOLD
            )

            label_text = SafeText(
                label,
                font_size=30,
                color=WHITE,
                weight=BOLD
            )

            content = VGroup(
                number_text,
                label_text
            ).arrange(RIGHT, buff=0.5)

            content.move_to(card)

            cards.add(VGroup(card, content))

        cards.arrange(DOWN, buff=0.45)
        cards.move_to([0, 0.8, 0])

        cap7 = caption([
            "Attackers could potentially",
            "decrypt protected information",
            "or forge digital signatures."
        ], size=29)

        self.play(Write(title))

        for card in cards:
            self.play(
                FadeIn(card, shift=RIGHT),
                run_time=0.5
            )

        self.play(FadeIn(cap7))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(cards),
            FadeOut(cap7)
        )

        # ---------- UNVERIFIED CLAIM ----------

        title = heading("BUT THERE'S A CATCH...", RED)

        circle = Circle(
            radius=1.8,
            color=RED,
            stroke_width=8
        ).move_to([0, 1.0, 0])

        cross = VGroup(
            Line(
                [-1.1, -0.1, 0],
                [1.1, 2.1, 0],
                color=RED,
                stroke_width=9
            ),
            Line(
                [-1.1, 2.1, 0],
                [1.1, -0.1, 0],
                color=RED,
                stroke_width=9
            )
        )

        proof = SafeText(
            "NO PUBLIC PROOF",
            font_size=43,
            color=RED,
            weight=BOLD
        ).move_to([0, -1.7, 0])

        cap8 = caption([
            "No AI company has publicly",
            "demonstrated an RSA-2048 break."
        ], size=30)

        self.play(Write(title))
        self.play(Create(circle))
        self.play(Create(cross))
        self.play(Write(proof))
        self.play(FadeIn(cap8))
        self.wait(2)

        self.play(
            FadeOut(title),
            FadeOut(circle),
            FadeOut(cross),
            FadeOut(proof),
            FadeOut(cap8)
        )

        # ---------- BANKING AND UPI ----------

        title = heading("WHAT ABOUT YOUR MONEY?", CYAN)

        phone = RoundedRectangle(
            width=3.2,
            height=5.2,
            corner_radius=0.4,
            color=BLUE,
            stroke_width=5
        ).move_to([0, 0.8, 0])

        screen = RoundedRectangle(
            width=2.7,
            height=4.3,
            corner_radius=0.2,
            color=GREY,
            fill_color="#101B2D",
            fill_opacity=1
        ).move_to(phone)

        upi = SafeText(
            "UPI",
            font_size=65,
            color=GREEN,
            weight=BOLD
        ).move_to([0, 1.6, 0])

        payment = SafeText(
            "PAYMENT\nSUCCESSFUL",
            font_size=28,
            color=WHITE,
            weight=BOLD
        ).move_to([0, -0.1, 0])

        shield = Polygon(
        [-0.65, 0.45, 0],
        [0.65, 0.45, 0],
        [0.55, -0.35, 0],
        [0, -0.85, 0],
        [-0.55, -0.35, 0],
        color=GREEN,
        fill_color=GREEN,
        fill_opacity=0.15,
        stroke_width=4
    ).scale(0.5).move_to([0, -1.3, 0])

        cap9 = caption([
            "Banking systems use multiple",
            "layers of security.",
            "This does NOT mean everyone's",
            "money is suddenly at risk."
        ], size=26)

        self.play(Write(title))
        self.play(Create(phone), FadeIn(screen))
        self.play(Write(upi))
        self.play(Write(payment))
        self.play(FadeIn(shield))
        self.play(FadeIn(cap9))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(phone),
            FadeOut(screen),
            FadeOut(upi),
            FadeOut(payment),
            FadeOut(shield),
            FadeOut(cap9)
        )

        # ---------- POST QUANTUM CRYPTOGRAPHY ----------

        title = heading("THE NEXT GENERATION", GREEN)

        quantum = Circle(
            radius=1.6,
            color=PURPLE,
            stroke_width=5
        ).move_to([0, 1.0, 0])

        orbit1 = Ellipse(
            width=4.5,
            height=1.6,
            color=CYAN,
            stroke_width=3
        ).move_to(quantum)

        orbit2 = Ellipse(
            width=4.5,
            height=1.6,
            color=BLUE,
            stroke_width=3
        ).rotate(PI / 2).move_to(quantum)

        center = Dot(
            quantum.get_center(),
            radius=0.18,
            color=WHITE
        )

        pqc = SafeText(
            "POST-QUANTUM\nCRYPTOGRAPHY",
            font_size=37,
            color=GREEN,
            weight=BOLD,
            line_spacing=0.9
        ).move_to([0, -2.0, 0])

        cap10 = caption([
            "Researchers are developing",
            "cryptographic systems designed",
            "to resist future quantum attacks."
        ], size=29)

        self.play(Write(title))
        self.play(Create(quantum))
        self.play(Create(orbit1), Create(orbit2))
        self.play(FadeIn(center))
        self.play(Write(pqc))
        self.play(FadeIn(cap10))
        self.wait(1.5)

        self.play(
            FadeOut(title),
            FadeOut(quantum),
            FadeOut(orbit1),
            FadeOut(orbit2),
            FadeOut(center),
            FadeOut(pqc),
            FadeOut(cap10)
        )

        # ---------- FINAL QUESTION ----------

        final_title = SafeText(
            "DID AI REALLY\nCRACK RSA-2048?",
            font_size=49,
            weight=BOLD,
            color=WHITE,
            line_spacing=0.9
        ).move_to([0, 2.2, 0])

        question_mark = SafeText(
            "?",
            font_size=230,
            color=RED,
            weight=BOLD
        ).move_to([0, -1.0, 0])

        final_subtitle = SafeText(
            "BREAKTHROUGH OR UNVERIFIED RUMOUR?",
            font_size=25,
            color=CYAN,
            weight=BOLD
        ).move_to([0, -3.1, 0])

        self.play(
            FadeIn(final_title, shift=UP),
            run_time=1
        )

        self.play(
            FadeIn(question_mark, scale=2),
            run_time=0.8
        )

        self.play(Write(final_subtitle))
        self.wait(1.5)

        self.play(
            FadeOut(final_title),
            FadeOut(question_mark),
            FadeOut(final_subtitle),
            run_time=1
        )

        self.wait(0.5)