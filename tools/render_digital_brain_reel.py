"""Purpose-built motion-graphics renderer for the Digital Brain Glitches reel."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects" / "why-you-remember-songs-but-forget-passwords" / "out"
OUT.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W, H, FPS, DUR = 720, 1280, 30, 30
FONT = "C:/Windows/Fonts/arialbd.ttf"


def font(size: int):
    return ImageFont.truetype(FONT, size)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def text(draw: ImageDraw.ImageDraw, xy, value, size, fill=(245, 247, 255), anchor="mm"):
    draw.text(xy, value, font=font(size), fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(6, 10, 24))


def rounded(draw, box, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def frame(t: float) -> Image.Image:
    im = Image.new("RGB", (W, H), (6, 10, 24))
    d = ImageDraw.Draw(im)
    # Moving grid and glowing orbital lines keep every frame alive.
    for y in range(130, H, 70):
        offset = int(18 * math.sin(t * 1.7 + y))
        d.line((0, y + offset, W, y + offset), fill=(14, 28, 56), width=1)
    for x in range(-80, W + 80, 80):
        d.line((x + int(15 * math.sin(t)), 110, x - 130, H), fill=(12, 25, 50), width=1)
    text(d, (W // 2, 62), "DIGITAL BRAIN GLITCHES", 22, (102, 205, 255))
    d.line((100, 88, 620, 88), fill=(38, 132, 255), width=3)

    if t < 7:
        p = ease(t / 1.0)
        text(d, (W // 2, 190), "SONG LYRICS? EASY.", 42, (247, 250, 255))
        text(d, (W // 2, 244), "PASSWORD? GONE.", 46, (255, 112, 130))
        # Audio waveform / cue ripples.
        pts = []
        for x in range(58, 662, 8):
            amp = 68 * (0.35 + 0.65 * math.sin(x * 0.045 + t * 7) ** 2)
            pts.append((x, 480 + math.sin(x * .09 + t * 8) * amp * p))
        d.line(pts, fill=(75, 222, 255), width=7, joint="curve")
        for r in (85, 125, 165):
            a = int(110 * (1 - ((t * .8) % 1)))
            d.ellipse((360-r, 680-r, 360+r, 680+r), outline=(90, 190, 255), width=max(1, a // 45))
        rounded(d, (96, 850, 624, 1010), 30, (17, 28, 57), (255, 83, 110), 3)
        text(d, (360, 895), "••••••••", 54, (255, 255, 255))
        text(d, (360, 956), "Try again", 25, (255, 110, 125))
        caption = "Your brain remembers a song…"
    elif t < 18:
        u = t - 7
        text(d, (W // 2, 175), "SONGS GIVE MEMORY A MAP", 34, (255, 229, 112))
        labels = [("RHYTHM", (145, 470), (80, 214, 255)), ("RHYME", (360, 370), (166, 118, 255)), ("EMOTION", (575, 470), (255, 112, 161))]
        for i, (label, pos, col) in enumerate(labels):
            pulse = 1 + .10 * math.sin(t * 4 - i)
            r = int(72 * pulse)
            d.ellipse((pos[0]-r, pos[1]-r, pos[0]+r, pos[1]+r), fill=(17, 34, 70), outline=col, width=5)
            text(d, pos, label, 19, col)
        for a, b in zip(labels, labels[1:]):
            phase = (math.sin(t * 4) + 1) / 2
            d.line((a[1], b[1]), fill=(80, 220, 255), width=int(3 + 5 * phase))
        text(d, (W // 2, 630), "EACH CUE LIGHTS THE NEXT", 27, (220, 235, 255))
        # Password tiles remain deliberately disconnected.
        tiles = [(110, 820, "GREEN"), (280, 820, "TIGER"), (470, 820, "47")]
        for i, (x, y, label) in enumerate(tiles):
            dy = int(14 * math.sin(t * 2.3 + i))
            rounded(d, (x, y+dy, x+135, y+dy+92), 18, (30, 39, 74), (123, 139, 185), 2)
            text(d, (x+68, y+dy+46), label, 22, (239, 243, 255))
        text(d, (W // 2, 980), "ISOLATED DATA", 26, (255, 118, 136))
        caption = "Rhythm, rhyme, and emotion cue the next word."
    else:
        u = t - 18
        text(d, (W // 2, 175), "TURN DATA INTO A SCENE", 38, (123, 239, 177))
        # 47 glowing stair steps, with a stylised green tiger moving upward.
        base_x, base_y = 130, 960
        for i in range(12):
            x = base_x + i * 35
            y = base_y - i * 42
            d.rectangle((x, y, x+55, y+42), fill=(28, 85, 88), outline=(91, 239, 181), width=2)
        tiger_step = min(11, int((u / 7) * 12))
        tx, ty = base_x + tiger_step*35 + 27, base_y - tiger_step*42 - 35
        d.ellipse((tx-48, ty-28, tx+48, ty+28), fill=(81, 213, 112), outline=(231, 255, 155), width=3)
        d.polygon([(tx-26,ty-20),(tx-38,ty-54),(tx-5,ty-28)], fill=(81,213,112))
        d.polygon([(tx+26,ty-20),(tx+38,ty-54),(tx+5,ty-28)], fill=(81,213,112))
        text(d, (tx, ty), "TIGER", 16, (6, 22, 20))
        text(d, (W//2, 1080), "GREEN TIGER • 47 STEPS", 29, (239, 255, 238))
        if u > 7:
            q = ease((u - 7) / 1.2)
            rounded(d, (120, 1130, 600, 1210), 25, (29, 147, 92), (126, 255, 184), 3)
            text(d, (360, 1170), "SAVE THIS BEFORE YOUR NEXT RESET", 20, (255, 255, 255))
        caption = "Same password. Now your brain has hooks."
    rounded(d, (46, 1065, 674, 1135), 20, (5, 9, 21), (42, 84, 141), 2)
    text(d, (360, 1100), caption, 24, (246, 249, 255))
    return im


def main():
    silent = OUT / "motion_silent.mp4"
    proc = subprocess.Popen([str(FFMPEG), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(FPS * DUR):
        proc.stdin.write(frame(i / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("video encoding failed")
    audio = ROOT / "projects" / "why-you-remember-songs-but-forget-passwords" / "build" / "master.wav"
    final = OUT / "why_you_remember_songs_but_forget_passwords_reel.mp4"
    subprocess.run([str(FFMPEG), "-y", "-v", "error", "-i", str(silent), "-i", str(audio), "-filter_complex", "[1:a]apad=pad_dur=1[a]", "-map", "0:v:0", "-map", "[a]", "-t", "30", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    print(final)


if __name__ == "__main__":
    main()
