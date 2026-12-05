"""Purpose-built animated vertical reel: context switching on a phone."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SLUG = "why-you-open-your-phone-and-forget-why"
OUT = ROOT / "projects" / SLUG / "out"
OUT.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W, H, FPS, DUR = 720, 1280, 30, 30
FONT = "C:/Windows/Fonts/arialbd.ttf"


def f(size): return ImageFont.truetype(FONT, size)
def tx(d, xy, s, size, color=(246, 249, 255), anchor="mm"):
    d.text(xy, s, font=f(size), fill=color, anchor=anchor, stroke_width=2, stroke_fill=(5, 9, 22))
def box(d, b, fill, outline=None, width=2, radius=22): d.rounded_rectangle(b, radius, fill, outline, width)


def make_frame(t):
    im = Image.new("RGB", (W, H), (5, 9, 22)); d = ImageDraw.Draw(im)
    for y in range(135, H, 76): d.line((0, y, W, y), fill=(12, 25, 50), width=1)
    tx(d, (360, 60), "DIGITAL BRAIN GLITCHES", 22, (102, 205, 255)); d.line((100, 88, 620, 88), fill=(38, 132, 255), width=3)
    # Phone stage.
    px, py, pw, ph = 155, 290, 410, 670
    box(d, (px, py, px+pw, py+ph), (12, 17, 37), (77, 181, 255), 4, 48)
    box(d, (px+18, py+55, px+pw-18, py+ph-25), (20, 35, 70), None, 1, 31)
    d.ellipse((337, py+18, 383, py+26), fill=(76, 145, 210))
    if t < 9:
        tx(d, (360, 175), "YOU OPENED YOUR PHONE…", 39)
        tx(d, (360, 225), "NOW WHY ARE YOU HERE?", 40, (255, 121, 142))
        # App cards actively fly into the phone.
        apps = [("CHAT", (255, 116, 139)), ("VIDEO", (116, 189, 255)), ("MAIL", (255, 208, 101)), ("MAP", (111, 237, 173))]
        for i, (label, col) in enumerate(apps):
            ang = t * 1.4 + i * 1.57
            x, y = 360 + int(105*math.cos(ang)), 620 + int(150*math.sin(ang))
            box(d, (x-55, y-38, x+55, y+38), (24, 38, 72), col, 3, 17); tx(d, (x, y), label, 18, col)
        tx(d, (360, 1045), "THE MISSION VANISHED.", 29, (255, 226, 112)); cap = "Not laziness. A context switch."
    elif t < 20:
        tx(d, (360, 175), "THE BRAIN DROPS THE THREAD", 36, (255, 226, 112))
        # Mission thread is cut by distractions.
        y = 580
        for x in range(210, 510, 22):
            if int((x-210) / 22) not in (5, 9, 12): d.line((x, y, x+15, y), fill=(255, 97, 119), width=8)
        tx(d, (360, 515), "SEND THAT MESSAGE", 25, (255, 142, 156))
        for i, label in enumerate(("PING", "NEW", "1")):
            x = 240 + i*125; yy = 700 + int(22*math.sin(t*5+i))
            d.ellipse((x-46, yy-46, x+46, yy+46), fill=(41, 61, 112), outline=(104, 202, 255), width=3); tx(d, (x, yy), label, 20, (135, 220, 255))
        tx(d, (360, 1038), "NEW CUES STEAL THE HANDLE", 26, (206, 225, 255)); cap = "Every cue competes for attention."
    else:
        tx(d, (360, 175), "GIVE THE TASK A LABEL", 40, (116, 239, 173))
        # Distractions rebound outward while the intended task locks in place.
        for i in range(5):
            ang = i*1.26 + t
            x, y = 360+int(210*math.cos(ang)), 635+int(160*math.sin(ang))
            d.ellipse((x-25,y-25,x+25,y+25), outline=(65, 104, 168), width=3)
        box(d, (210, 560, 510, 700), (25, 123, 83), (131, 255, 190), 4, 30)
        tx(d, (360, 615), "TEXT SAM", 42, (255, 255, 255)); tx(d, (360, 665), "ONE SHORT PHRASE", 19, (171, 255, 211))
        tx(d, (360, 1038), "PAUSE • LABEL • UNLOCK", 30, (255, 226, 112)); cap = "Protect the thought before you scroll."
    box(d, (44, 1110, 676, 1182), (5, 10, 23), (43, 85, 144), 2, 21); tx(d, (360, 1146), cap, 24)
    return im


def main():
    silent = OUT / "motion_silent.mp4"
    p = subprocess.Popen([str(FFMPEG), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    for i in range(FPS*DUR): p.stdin.write(make_frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    audio = ROOT / "projects" / SLUG / "build" / "master.wav"
    out = OUT / "why_you_open_your_phone_and_forget_why_reel.mp4"
    subprocess.run([str(FFMPEG), "-y", "-v", "error", "-i", str(silent), "-i", str(audio), "-filter_complex", "[1:a]apad=pad_dur=1[a]", "-map", "0:v", "-map", "[a]", "-t", "30", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    print(out)

if __name__ == "__main__": main()
