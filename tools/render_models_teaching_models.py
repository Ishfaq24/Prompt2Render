"""Animated vertical explainer: models helping train other models."""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SLUG = "models-teaching-models"
OUT = ROOT / "projects" / SLUG / "out"
BUILD = ROOT / "projects" / SLUG / "build"
OUT.mkdir(parents=True, exist_ok=True)
BUILD.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W, H, FPS, DUR = 720, 1280, 30, 36
FONT = "C:/Windows/Fonts/arialbd.ttf"
NARRATION = """Here is a new AI training loop: models helping train models. A student model tries an answer. A teacher model checks it, writes a better example, flags mistakes, or gives a quality score. That feedback becomes a training signal. An optimizer turns that signal into tiny updates across the student's weights. Try, critique, update, repeat. This powers distillation, AI feedback, and synthetic data. The promise is faster specialization. The caution is equally important: a biased teacher can pass on bad habits. Better AI can help build better AI, but only when we evaluate the teacher too."""

def f(size): return ImageFont.truetype(FONT, size)
def ease(x):
    x = max(0, min(1, x)); return x*x*(3-2*x)
def txt(d, p, s, z, c=(245,248,255), a="mm"):
    d.text(p, s, font=f(z), fill=c, anchor=a, stroke_width=2, stroke_fill=(5, 9, 25))
def card(d, b, fill=(16,28,60), line=(77,160,255), w=3, r=26):
    d.rounded_rectangle(b, r, fill, line, w)
def arrow(d, a, b, color, width=6):
    d.line((a, b), fill=color, width=width)
    ang = math.atan2(b[1]-a[1], b[0]-a[0]); x,y=b
    tip = [(x,y),(x-18*math.cos(ang-.55),y-18*math.sin(ang-.55)),(x-18*math.cos(ang+.55),y-18*math.sin(ang+.55))]
    d.polygon(tip, fill=color)
def network(d, cx, cy, scale, col, pulse=0):
    layers=[[-1,0,1],[-1.3,-.43,.43,1.3],[-1,0,1]]
    pts=[]
    for li, ys in enumerate(layers): pts.append([(cx+(li-1)*scale*1.45,cy+y*scale*.52) for y in ys])
    for a,b in zip(pts,pts[1:]):
        for p in a:
            for q in b: d.line((p,q), fill=tuple(max(0,int(v*.42)) for v in col), width=2)
    for layer in pts:
        for x,y in layer:
            r=int(13+3*pulse); d.ellipse((x-r,y-r,x+r,y+r), fill=(17,32,67), outline=col, width=3)
def label(d, title, sub, x, y, accent, half_width=230):
    card(d,(x-half_width,y-104,x+half_width,y+104),(14,26,55),accent,4,30)
    txt(d,(x,y-74),title,24,accent); txt(d,(x,y+75),sub,18,(205,220,245))

def frame(t):
    im=Image.new("RGB",(W,H),(5,10,27)); d=ImageDraw.Draw(im)
    for y in range(120,H,72): d.line((0,y,W,y),fill=(10,25,53),width=1)
    for x in range(-100,W+100,90): d.line((x+int(20*math.sin(t)),112,x-80,H),fill=(8,21,47),width=1)
    txt(d,(360,55),"AI TRAINING, EXPLAINED",21,(112,208,255)); d.line((95,84,625,84),fill=(50,143,255),width=3)
    # Scene 1: Hook
    if t < 6:
        txt(d,(360,175),"AI MODELS ARE",42)
        txt(d,(360,232),"TEACHING AI MODELS",42,(120,234,177))
        network(d,360,530,88,(86,190,255),.25+math.sin(t*5)*.15)
        for i in range(10):
            ang=t*1.4+i*.63; r=210+20*math.sin(t*2+i)
            x,y=360+math.cos(ang)*r,530+math.sin(ang)*r*.56
            d.ellipse((x-6,y-6,x+6,y+6),fill=(255,207,91))
        card(d,(96,850,624,1005),(20,65,65),(114,242,181),3,28)
        txt(d,(360,900),"NOT JUST BIGGER",31,(255,224,122)); txt(d,(360,953),"SMARTER TRAINING LOOPS",29)
        cap="A new training loop is taking off."
    # Scene 2: Three actors
    elif t < 13:
        txt(d,(360,165),"MEET THE TRAINING TEAM",34,(255,226,118))
        label(d,"STUDENT MODEL","tries an answer",360,400,(92,191,255)); network(d,360,400,42,(92,191,255),.1)
        label(d,"TEACHER MODEL","critiques or scores",360,690,(255,178,86)); network(d,360,690,42,(255,178,86),.1)
        arrow(d,(360,510),(360,575),(118,225,255),5)
        txt(d,(360,1080),"ANSWER  →  FEEDBACK",28,(211,231,255))
        cap="One model creates. Another checks."
    # Scene 3: Feedback types
    elif t < 20:
        txt(d,(360,160),"THE TEACHER CAN GIVE…",34,(255,226,118))
        items=[("BETTER EXAMPLES","synthetic data",(92,192,255)),("A CRITIQUE","spot the mistake",(255,122,147)),("A SCORE","quality reward",(120,237,174))]
        for i,(a,b,c) in enumerate(items):
            y=340+i*220; wob=8*math.sin(t*4+i)
            card(d,(100,y-70+wob,620,y+75+wob),(17,33,67),c,3,24)
            d.ellipse((128,y-27+wob,182,y+27+wob),fill=c)
            txt(d,(210,y-18+wob),a,25,c,"lm"); txt(d,(210,y+25+wob),b,19,(214,228,247),"lm")
        cap="Feedback becomes a signal for learning."
    # Scene 4: optimizer/weights
    elif t < 28:
        txt(d,(360,158),"FEEDBACK → WEIGHT UPDATE",35,(120,238,176))
        label(d,"FEEDBACK","wrong: 1 • right: 4",180,420,(255,185,88),170)
        label(d,"OPTIMIZER","calculates the nudge",540,420,(175,126,255),170)
        arrow(d,(410,420),(460,420),(255,220,104),5)
        txt(d,(360,660),"w  ←  w  −  learning rate × error",25,(238,244,255))
        for i in range(7):
            x=135+i*75; y=830+35*math.sin(i*1.7+t*2); old=(255,95,123); new=(105,241,177)
            d.line((x,960,x,y),fill=(35,62,101),width=10)
            d.line((x,960,x,y+55),fill=old,width=10)
            d.line((x,y+55,x,y),fill=new,width=10)
            txt(d,(x,1010),"w"+str(i+1),14,(184,207,243))
        txt(d,(360,1100),"MILLIONS OF TINY NUDGES",27,(120,237,177))
        cap="Training code updates the student's weights."
    # Scene 5: loop, benefits, caution
    else:
        txt(d,(360,150),"TRY • CRITIQUE • UPDATE • REPEAT",29,(125,211,255))
        cx,cy=360,540
        nodes=[(360,335,"TRY",(89,193,255)),(555,545,"CRITIQUE",(255,180,85)),(360,755,"UPDATE",(120,238,176)),(165,545,"EVALUATE",(185,128,255))]
        for i,(x,y,s,c) in enumerate(nodes):
            d.ellipse((x-69,y-69,x+69,y+69),fill=(17,33,68),outline=c,width=4); txt(d,(x,y),s,17,c)
            nx,ny=nodes[(i+1)%4][:2]; arrow(d,(x+(nx-x)*.42,y+(ny-y)*.42),(x+(nx-x)*.59,y+(ny-y)*.59),c,4)
        card(d,(70,910,650,1085),(22,53,68),(120,238,176),3,28)
        txt(d,(360,955),"PROMISE: FASTER SPECIALIZATION",23,(135,250,190))
        txt(d,(360,1017),"CAUTION: CHECK THE TEACHER",24,(255,205,106))
        cap="Better AI needs better evaluation."
    card(d,(43,1145,677,1214),(4,10,25),(45,88,151),2,20); txt(d,(360,1180),cap,23)
    return im

def main():
    silent=BUILD/"motion_silent.mp4"; voice=BUILD/"voice.wav"; final=OUT/"models_teaching_models_reel.mp4"
    p=subprocess.Popen([str(FFMPEG),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(silent)],stdin=subprocess.PIPE)
    for i in range(FPS*DUR): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit("video encoding failed")
    try:
        from kokoro_onnx import Kokoro
        from prompt2render import voice as voice_mod
        model, voices = voice_mod._kokoro_paths()
        samples, rate = Kokoro(str(model), str(voices)).create(NARRATION, voice="am_eric", speed=0.85, lang="en-us")
        pcm = (np.clip(np.asarray(samples), -1, 1) * 32767).astype(np.int16)
        with wave.open(str(voice), "wb") as out_wav:
            out_wav.setnchannels(1); out_wav.setsampwidth(2); out_wav.setframerate(rate); out_wav.writeframes(pcm.tobytes())
    except Exception as exc:
        raise SystemExit(f"local narration failed: {exc}") from exc
    subprocess.run([str(FFMPEG),"-y","-v","error","-i",str(silent),"-i",str(voice),"-filter_complex","[1:a]apad=pad_dur=1[a]","-map","0:v:0","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-c:a","aac","-b:a","192k","-shortest",str(final)],check=True)
    print(final)
if __name__ == "__main__": main()
