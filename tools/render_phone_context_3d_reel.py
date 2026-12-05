"""Render a cinematic 9:16 3D-style reel about phone context switching.

Uses the project's prepared narration and renders a depth-lit, isometric phone
stage rather than flat infographic panels.  Output is intentionally social-first:
strong hook, readable captions, and a payoff that loops back to the opening.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SLUG = "why-you-open-your-phone-and-forget-why"
OUT = ROOT / "projects" / SLUG / "out"
OUT.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W, H, FPS, DURATION = 720, 1280, 30, 30
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REGULAR = "C:/Windows/Fonts/arial.ttf"

NAVY = (7, 10, 25)
WHITE = (245, 249, 255)
CYAN = (87, 221, 255)
BLUE = (54, 123, 255)
PINK = (255, 95, 138)
MINT = (102, 244, 180)
GOLD = (255, 210, 99)


def fb(n: int): return ImageFont.truetype(FONT_BOLD, n)
def fr(n: int): return ImageFont.truetype(FONT_REGULAR, n)
def clamp(v: float) -> float: return max(0.0, min(1.0, v))
def ease(v: float) -> float:
    v = clamp(v)
    return v * v * (3 - 2 * v)


def rgba(hex_or_rgb, alpha=255):
    return (*hex_or_rgb, int(alpha))


def draw_text(draw, pos, value, size, color=WHITE, anchor="mm", font=None, stroke=2):
    draw.text(pos, value, font=font or fb(size), fill=color, anchor=anchor,
              stroke_width=stroke, stroke_fill=(4, 7, 19))


def rounded(draw, box, fill, outline=None, width=2, radius=20):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def poly(draw, pts, fill, outline=None, width=1):
    draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def glow(base: Image.Image, points, color, radius=20, alpha=160):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y, r in points:
        d.ellipse((x-r, y-r, x+r, y+r), fill=rgba(color, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius)))


def cube(draw, x, y, s, color, label, t, tilt=0.0):
    """Small floating isometric app cube."""
    bob = math.sin(t * 3.2 + x * .03) * 10
    y += bob
    top = [(x, y-s*.55), (x+s*.7, y-s*.88), (x+s*1.4, y-s*.53), (x+s*.68, y-s*.20)]
    left = [(x, y-s*.55), (x+s*.68, y-s*.20), (x+s*.68, y+s*.62), (x, y+s*.29)]
    right = [(x+s*.68, y-s*.20), (x+s*1.4, y-s*.53), (x+s*1.4, y+s*.27), (x+s*.68, y+s*.62)]
    poly(draw, left, tuple(max(0, int(c*.55)) for c in color), (18, 26, 55), 2)
    poly(draw, right, tuple(max(0, int(c*.78)) for c in color), (18, 26, 55), 2)
    poly(draw, top, color, (230, 249, 255), 2)
    draw_text(draw, (x+s*.7, y-s*.52), label, max(13, int(s*.24)), (6, 15, 30), font=fb(max(13, int(s*.24))), stroke=0)


def phone(draw, x, y, scale, t, mode):
    """A lit isometric phone with visible side depth and an animated screen."""
    w, h, d = int(300*scale), int(515*scale), int(42*scale)
    skew = int(42*scale)
    # shadow and physical depth
    poly(draw, [(x+28, y+h+20), (x+w+28, y+h+20), (x+w+d+28, y+h+skew+20), (x+d+28, y+h+skew+20)], (4, 6, 14))
    poly(draw, [(x+w, y), (x+w+d, y+skew), (x+w+d, y+h+skew), (x+w, y+h)], (21, 40, 76), (80, 186, 255), 2)
    poly(draw, [(x, y+h), (x+w, y+h), (x+w+d, y+h+skew), (x+d, y+h+skew)], (12, 24, 49), (48, 112, 184), 2)
    rounded(draw, (x, y, x+w, y+h), (12, 20, 42), (113, 226, 255), 4, int(44*scale))
    rounded(draw, (x+14, y+49, x+w-14, y+h-20), (19, 42, 82), None, 0, int(31*scale))
    # camera pill
    rounded(draw, (x+w//2-30, y+20, x+w//2+30, y+28), (61, 104, 151), None, 0, 10)
    sx, sy, sw, sh = x+29, y+110, w-58, h-185
    if mode == "noise":
        for i, name in enumerate(("VIDEO", "CHAT", "MAIL", "SHOP")):
            xx = sx + (i % 2) * (sw//2 + 4); yy = sy + (i//2) * (sh//2 + 7)
            rounded(draw, (xx, yy, xx+sw//2-10, yy+sh//2-14), (30+i*5, 57+i*3, 106+i*8), None, 0, 16)
            draw_text(draw, (xx+(sw//2-10)//2, yy+(sh//2-14)//2), name, 17, (190, 228, 255), font=fb(17), stroke=0)
    elif mode == "thread":
        draw_text(draw, (x+w//2, sy+25), "SEND THAT MESSAGE", 19, (255, 185, 198), font=fb(19))
        yy = sy+92
        for i in range(10):
            xx = sx+15+i*18
            if i not in (4, 5):
                draw.line((xx, yy, xx+14, yy), fill=PINK, width=8)
        for i, name in enumerate(("PING", "NEW", "1")):
            yy2 = sy+175+i*82+int(math.sin(t*6+i)*8)
            rounded(draw, (sx+34, yy2, sx+sw-34, yy2+56), (38, 68, 126), CYAN, 2, 18)
            draw_text(draw, (x+w//2, yy2+28), name, 19, CYAN)
    else:
        rounded(draw, (sx+13, sy+125, sx+sw-13, sy+260), (27, 132, 91), MINT, 3, 24)
        draw_text(draw, (x+w//2, sy+173), "TEXT SAM", 33, WHITE)
        draw_text(draw, (x+w//2, sy+220), "ONE SHORT PHRASE", 16, (180, 255, 217), font=fb(16))
        draw_text(draw, (x+w//2, sy+333), "MISSION LOCKED", 18, MINT)


def background(t):
    im = Image.new("RGBA", (W, H), (*NAVY, 255))
    d = ImageDraw.Draw(im)
    # deep violet radial gradients / beams
    for r in range(950, 50, -35):
        a = int(1 + 12*(1-r/950))
        d.ellipse((360-r, 560-r, 360+r, 560+r), fill=(14, 25, 69, a))
    # Perspective grid establishes a real 3D floor plane.
    horizon = 850
    for i in range(-8, 9):
        xb = 360 + i*105
        d.line((360+i*17, horizon, xb, H), fill=(22, 54, 110, 110), width=2)
    for j in range(7):
        yy = horizon + int((j/6)**1.7*470)
        d.line((0, yy, W, yy), fill=(20, 49, 101, 110), width=2)
    # ambient particles
    for i in range(34):
        x = (i*113 + 47) % W; y = 130 + ((i*173 + int(t*30*(i%3-1))) % 880)
        rr = 1 + i % 3
        d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(56, 151, 244, 120))
    return im


def add_header(d, title, accent):
    draw_text(d, (360, 70), "BRAIN HACKS, VISUALIZED", 19, (139, 211, 255), font=fb(19), stroke=1)
    d.line((115, 99, 605, 99), fill=(47, 130, 244), width=3)
    draw_text(d, (360, 160), title, 39, accent)


def frame(t: float) -> Image.Image:
    im = background(t)
    d = ImageDraw.Draw(im)
    if t < 8:
        add_header(d, "YOU OPENED YOUR PHONE…", WHITE)
        draw_text(d, (360, 213), "NOW WHY ARE YOU HERE?", 39, PINK)
        p = ease(t/1.1)
        glow(im, [(360, 600, 145)], CYAN, 45, 95)
        phone(d, int(210-55*(1-p)), 315, 1.0, t, "noise")
        # Distraction cubes whirl around the device.
        for i, (name, col) in enumerate((("PING", PINK), ("LOL", GOLD), ("NEW", CYAN), ("SALE", MINT))):
            angle = t*1.55 + i*math.pi/2
            cube(d, 360+int(math.cos(angle)*230), 625+int(math.sin(angle)*165), 62, col, name, t)
        draw_text(d, (360, 1065), "THE MISSION VANISHED.", 28, GOLD)
        cap = "Not laziness. A context switch."
    elif t < 19:
        add_header(d, "YOUR BRAIN DROPS THE THREAD", GOLD)
        draw_text(d, (360, 214), "NEW CUES STEAL THE HANDLE", 25, (211, 231, 255))
        glow(im, [(360, 575, 130)], PINK, 42, 80)
        phone(d, 210, 315, 1.0, t, "thread")
        # The red thread travels in depth toward the viewer then breaks.
        for i in range(16):
            phase = (i/15 + (t-8)*.5) % 1
            x = int(80 + phase*555); y = int(820 - phase*235)
            r = int(8 + phase*15)
            d.ellipse((x-r, y-r, x+r, y+r), fill=rgba(PINK, 230))
        for i, (name, col) in enumerate((("PING", PINK), ("VIDEO", CYAN), ("SHOP", GOLD))):
            cube(d, 85+i*200, 900+int(math.sin(t*3+i)*20), 54, col, name, t)
        cap = "Every cue competes for attention."
    else:
        add_header(d, "GIVE THE TASK A LABEL", MINT)
        draw_text(d, (360, 214), "BEFORE YOU UNLOCK", 25, GOLD)
        glow(im, [(360, 585, 155)], MINT, 46, 100)
        phone(d, 210, 315, 1.0, t, "lock")
        for i, (name, col) in enumerate((("PING", PINK), ("VIDEO", CYAN), ("SALE", GOLD), ("MAIL", (150, 137, 255)))):
            angle = i*math.pi/2 + t*.25
            cube(d, 360+int(math.cos(angle)*255), 770+int(math.sin(angle)*132), 48, col, name, t)
        draw_text(d, (360, 1053), "PAUSE  •  LABEL  •  UNLOCK", 27, GOLD)
        cap = "Protect the thought before you scroll."
    # Caption-safe footer
    rounded(d, (42, 1134, 678, 1205), (5, 11, 28), (51, 111, 191), 2, 22)
    draw_text(d, (360, 1169), cap, 23, WHITE, font=fb(23))
    draw_text(d, (360, 1238), "SAVE THIS FOR THE NEXT BLANK-SCREEN MOMENT", 15, (134, 196, 255), font=fb(15), stroke=1)
    return im.convert("RGB")


def main():
    silent = OUT / "phone_context_3d_silent.mp4"
    proc = subprocess.Popen([
        str(FFMPEG), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
        "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(silent),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for index in range(FPS * DURATION):
        proc.stdin.write(frame(index/FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("Video encoding failed")
    audio = ROOT / "projects" / SLUG / "build" / "master.wav"
    final = OUT / "why_you_open_your_phone_3d_reel.mp4"
    subprocess.run([
        str(FFMPEG), "-y", "-v", "error", "-i", str(silent), "-i", str(audio),
        "-filter_complex", "[1:a]apad=pad_dur=1[a]", "-map", "0:v:0", "-map", "[a]",
        "-t", str(DURATION), "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(final),
    ], check=True)
    subprocess.run([str(FFMPEG), "-y", "-v", "error", "-ss", "00:00:02", "-i", str(final),
                    "-frames:v", "1", str(OUT / "why_you_open_your_phone_3d_thumbnail.png")], check=True)
    print(final)


if __name__ == "__main__":
    main()
