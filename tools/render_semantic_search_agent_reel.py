"""Render a vertical, narrated 3D short about semantic search in Agentic RAG."""
from __future__ import annotations

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kokoro_onnx import Kokoro
from prompt2render import voice as voice_mod

OUT = ROOT / "projects" / "semantic-search-agent-rag-reel" / "out"
BUILD = ROOT / "projects" / "semantic-search-agent-rag-reel" / "build"
SCENE = ROOT / "projects" / "semantic-search-agent-rag-reel" / "semantic_search_reel.py"
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
OUT.mkdir(parents=True, exist_ok=True)
BUILD.mkdir(parents=True, exist_ok=True)

NARRATION = (
    "Your AI agent is only as smart as what it can find. Keyword search sees words. "
    "Semantic search sees meaning. First, every document becomes a point in a 3D meaning map. "
    "When you ask a question, your query becomes a point too. The agent retrieves the nearest evidence, "
    "not just the exact same wording. Then RAG puts those trusted chunks in the model's context. "
    "Now the agent can plan, answer, and act from live knowledge instead of guessing. "
    "That is the unlock: search by meaning, ground with evidence, and turn an LLM into an agent you can trust."
)

SCENE_CODE = r'''from manim import *
import numpy as np

BG = "#050A18"; CYAN = "#22D3EE"; GREEN = "#5EEAD4"; AMBER = "#FBBF24"; PINK = "#FB7185"; WHITE = "#F8FAFC"; MUTED = "#94A3B8"

class SemanticSearchAgentReel(ThreeDScene):
    def hud(self, text, color=CYAN):
        box = RoundedRectangle(corner_radius=.16, width=6.6, height=.55, color=color, fill_color="#0A1530", fill_opacity=.96, stroke_width=2)
        label = Text(text, font="Segoe UI", weight=BOLD, font_size=27, color=color).scale_to_fit_width(6.05)
        label.move_to(box)
        group = VGroup(box, label).to_edge(DOWN, buff=.38)
        self.add_fixed_in_frame_mobjects(group)
        return group
    def title(self, top, sub):
        a = Text(top, font="Segoe UI", weight=BOLD, font_size=38, color=WHITE).to_edge(UP, buff=.35)
        b = Text(sub, font="Segoe UI", weight=BOLD, font_size=20, color=CYAN).next_to(a, DOWN, buff=.08)
        g = VGroup(a,b); self.add_fixed_in_frame_mobjects(g); return g
    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(phi=66*DEGREES, theta=-42*DEGREES, zoom=.9)
        title = self.title("AI AGENTS NEED BETTER MEMORY", "SEMANTIC SEARCH + RAG")
        hook = self.hud("KEYWORDS MATCH WORDS. AGENTS NEED MEANING.", PINK)
        # Search failure: isolated keyword tiles.
        tiles = VGroup(*[Cube(side_length=.58, fill_opacity=.8, fill_color=PINK, stroke_color=PINK).move_to([x,0,z]) for x,z in [(-2,-.5),(-.7,.5),(.7,-.3),(2,.7)]])
        self.play(FadeIn(tiles, lag_ratio=.14), run_time=1.3)
        self.play(tiles.animate.rotate(PI/5, axis=UP), run_time=1.2)
        self.wait(.8)
        self.play(FadeOut(tiles), FadeOut(hook), run_time=.45)
        # The 3D semantic map.
        axes = ThreeDAxes(x_range=[-3,3,1], y_range=[-2,2,1], z_range=[-2,2,1], x_length=5.7, y_length=4.4, z_length=4.0, axis_config={"color":"#253556", "stroke_width":1.4})
        map_hud = self.hud("STEP 1  •  TURN DOCUMENTS INTO EMBEDDING VECTORS", CYAN)
        labels = VGroup(*[Text(s, font="Segoe UI", font_size=17, color=c).move_to(p) for s,p,c in [("billing",[-2.2,.1,1.6],CYAN),("auth",[1.9,.1,1.5],GREEN),("deploy",[.1,.1,-1.5],AMBER)]])
        pts = []
        clusters = [((-1.5,.8,1.0),CYAN), ((1.25,-.2,1.0),GREEN), ((.0,.2,-1.1),AMBER)]
        for center,col in clusters:
            for dx,dy,dz in [(-.32,.12,.2),(.22,-.15,-.15),(.1,.25,.12),(-.1,-.18,-.22),(.35,.08,.0)]:
                pts.append(Sphere(radius=.105, resolution=(10,10), color=col).move_to(axes.c2p(center[0]+dx,center[1]+dy,center[2]+dz)))
        dots = VGroup(*pts)
        self.play(Create(axes), FadeIn(dots, lag_ratio=.035), run_time=2)
        self.move_camera(phi=72*DEGREES, theta=-76*DEGREES, run_time=1.7)
        self.wait(.5)
        # Query flies into appropriate cluster.
        self.play(FadeOut(map_hud), run_time=.25)
        qhud = self.hud("STEP 2  •  QUERY BECOMES A POINT IN THE SAME SPACE", GREEN)
        q = Sphere(radius=.18, resolution=(14,14), color=WHITE).move_to(axes.c2p(-2.65,-1.2,-1.65))
        trail = DashedLine(q.get_center(), axes.c2p(-1.5,.8,1.0), color=GREEN, stroke_width=3)
        self.play(FadeIn(q, scale=1.5), Create(trail), run_time=.8)
        self.play(q.animate.move_to(axes.c2p(-1.48,.8,1.0)), run_time=1.5)
        near = VGroup(*pts[:5])
        self.play(near.animate.set_color(WHITE), Flash(q.get_center(), color=GREEN, flash_radius=.65), run_time=.9)
        self.wait(.5)
        # RAG grounding and agent loop, fixed overlay.
        self.play(FadeOut(axes), FadeOut(dots), FadeOut(q), FadeOut(trail), FadeOut(labels), FadeOut(qhud), run_time=.55)
        rag = self.hud("STEP 3  •  RAG GIVES THE AGENT TRUSTED EVIDENCE", AMBER)
        docs = VGroup(*[RoundedRectangle(corner_radius=.12,width=1.3,height=.72,color=CYAN,fill_color="#102A47",fill_opacity=1).shift(LEFT*2.15+UP*y) for y in [1.0,0,-1.0]])
        doc_text = VGroup(*[Text(t,font="Segoe UI",font_size=17,color=WHITE).move_to(d) for t,d in zip(["SOURCE 01","SOURCE 02","SOURCE 03"],docs)])
        brain = Sphere(radius=.72,resolution=(16,16),color=GREEN).shift(RIGHT*1.8)
        brain_text = Text("AGENT",font="Segoe UI",weight=BOLD,font_size=23,color=WHITE).move_to(brain.get_center())
        arrows = VGroup(*[Arrow3D(d.get_right(), brain.get_left()+UP*(i-.9)*.32, color=AMBER, thickness=.025) for i,d in enumerate(docs)])
        self.play(FadeIn(docs), FadeIn(doc_text), FadeIn(brain), FadeIn(brain_text), run_time=1)
        self.play(LaggedStart(*[GrowFromPoint(a,a.get_start()) for a in arrows],lag_ratio=.15), run_time=1.2)
        self.play(Indicate(brain, color=GREEN, scale_factor=1.18), run_time=.75)
        self.wait(.5)
        self.play(FadeOut(rag), FadeOut(docs), FadeOut(doc_text), FadeOut(arrows), FadeOut(brain), FadeOut(brain_text), run_time=.5)
        end = self.hud("SEARCH MEANING → RETRIEVE EVIDENCE → ACT WITH CONFIDENCE", GREEN)
        final = Text("STOP MAKING AGENTS GUESS.",font="Segoe UI",weight=BOLD,font_size=37,color=WHITE).move_to(UP*.4)
        final2 = Text("BUILD GROUNDED AGENTS WITH RAG.",font="Segoe UI",weight=BOLD,font_size=27,color=GREEN).next_to(final,DOWN,buff=.25)
        self.add_fixed_in_frame_mobjects(final,final2)
        self.play(FadeIn(final, shift=UP*.2), FadeIn(final2), run_time=.9)
        self.wait(2.4)
'''

def synthesize(dst: Path) -> None:
    model, voices = voice_mod._kokoro_paths()
    audio, sr = Kokoro(str(model), str(voices)).create(NARRATION, voice="am_eric", speed=1.13, lang="en-us")
    data = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(str(dst), "wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sr); wav.writeframes(data.tobytes())

def main() -> None:
    SCENE.parent.mkdir(parents=True, exist_ok=True)
    SCENE.write_text(SCENE_CODE, encoding="utf-8")
    silent = BUILD / "semantic_search_3d_silent.mp4"
    voice = BUILD / "narration.wav"
    final = OUT / "semantic_search_ai_agents_rag_reel.mp4"
    synthesize(voice)
    # Low-quality Manim is deliberately used for the render pass: it keeps the
    # Cairo 3D scene practical on CPU, then the delivery encode scales to the
    # platform-standard portrait canvas.
    subprocess.run([sys.executable, "-m", "manim", "-ql", "--media_dir", str(BUILD), str(SCENE), "SemanticSearchAgentReel"], check=True)
    rendered = next((BUILD / "videos").rglob("SemanticSearchAgentReel.mp4"))
    subprocess.run([str(FFMPEG), "-y", "-v", "error", "-i", str(rendered), "-i", str(voice), "-filter_complex", "[0:v]tpad=stop_mode=clone:stop_duration=8,scale=1080:1920:flags=lanczos[v];[1:a]highpass=f=85,acompressor=threshold=0.09:ratio=2.5:attack=12:release=180,volume=1.5dB[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(final)], check=True)
    print(final)

if __name__ == "__main__": main()
