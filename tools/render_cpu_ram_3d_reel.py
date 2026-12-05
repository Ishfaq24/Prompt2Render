"""A voiced, social-first 3D-style reel explaining CPU/RAM communication."""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SLUG = "how-cpu-talks-to-ram"
OUT = ROOT / "projects" / SLUG / "out"; BUILD = ROOT / "projects" / SLUG / "build"
OUT.mkdir(parents=True, exist_ok=True); BUILD.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W, H, FPS, DUR = 720, 1280, 30, 27
FONT = "C:/Windows/Fonts/arialbd.ttf"
WHITE=(244,249,255); BG=(5,9,24); CYAN=(78,220,255); BLUE=(55,117,255); GOLD=(255,205,89); PINK=(255,91,137); MINT=(91,241,174)
NARRATION = """Your CPU is ridiculously fast, but it cannot keep every app, photo, and game level inside itself. So it asks RAM for exactly the data it needs, right now. First, the CPU sends an address: think of it as a locker number. RAM does not search the whole room. It opens that exact tiny location and places the requested bytes on the data bus. The bytes race back to the CPU, which calculates, renders, or decides. When it needs to save a result, the same conversation runs in reverse: CPU sends an address, then writes new bytes there. But RAM is still far away compared with the CPU. That is why tiny caches sit beside the core, keeping recently used data within reach. CPU, cache, RAM: an insanely fast conversation, repeated billions of times every second."""

def f(n): return ImageFont.truetype(FONT,n)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def txt(d,p,s,z,c=WHITE,a="mm"): d.text(p,s,font=f(z),fill=c,anchor=a,stroke_width=2,stroke_fill=(3,7,18))
def poly(d,p,fill,line=None,w=2):
    d.polygon(p,fill=fill)
    if line: d.line(p+[p[0]],fill=line,width=w,joint="curve")
def card(d,b,fill,line,r=22,w=3): d.rounded_rectangle(b,r,fill,line,w)
def arrow(d,a,b,col,w=6):
    d.line((a,b),fill=col,width=w)
    q=math.atan2(b[1]-a[1],b[0]-a[0]); x,y=b
    d.polygon([(x,y),(x-19*math.cos(q-.52),y-19*math.sin(q-.52)),(x-19*math.cos(q+.52),y-19*math.sin(q+.52))],fill=col)
def glow(im, x,y,r,c):
    z=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(z); d.ellipse((x-r,y-r,x+r,y+r),fill=(*c,150)); im.alpha_composite(z.filter(ImageFilter.GaussianBlur(r//2)))

def chip(d,x,y,s,label,col,active=False):
    # Top, front, and side faces sell a physical package.
    skew=int(s*.22); dep=int(s*.16)
    poly(d,[(x,y),(x+s,y),(x+s+dep,y+skew),(x+dep,y+skew)],tuple(min(255,v+25) for v in col),(205,246,255),2)
    poly(d,[(x,y),(x+dep,y+skew),(x+dep,y+s+skew),(x,y+s)],tuple(int(v*.48) for v in col),(31,61,105),2)
    poly(d,[(x+s,y),(x+s+dep,y+skew),(x+s+dep,y+s+skew),(x+s,y+s)],tuple(int(v*.68) for v in col),(31,61,105),2)
    d.rectangle((x,y,x+s,y+s),fill=tuple(int(v*.78) for v in col),outline=(160,233,255),width=3)
    for i in range(5):
        p=x+15+i*(s-30)/4
        d.line((p,y+s+3,p+dep,y+s+skew+12),fill=(180,188,205),width=5)
        d.line((p,y-8,p+dep,y+skew-1),fill=(180,188,205),width=5)
    txt(d,(x+s/2,y+s*.42),label,max(18,int(s*.16)),WHITE)
    if active: d.rectangle((x+s*.17,y+s*.61,x+s*.83,y+s*.70),fill=GOLD)

def ram(d,x,y,scale,chosen=-1):
    w=int(250*scale); h=int(520*scale); dep=int(32*scale)
    poly(d,[(x+w,y),(x+w+dep,y+20),(x+w+dep,y+h+20),(x+w,y+h)],(25,72,113),(104,220,255),2)
    d.rounded_rectangle((x,y,x+w,y+h),24,fill=(22,99,89),outline=MINT,width=4)
    txt(d,(x+w/2,y+42),"RAM",30,MINT)
    for row in range(5):
        yy=y+78+row*77
        active=row==chosen
        card(d,(x+28,yy,x+w-28,yy+53),(29,62,75) if not active else (111,68,42),GOLD if active else (68,161,142),12,3)
        txt(d,(x+w/2,yy+26),f"0x{row+1:02X}  " + ("DATA" if active else "BYTE SLOT"),16,GOLD if active else (178,239,219))
    for i in range(8): d.rectangle((x+22+i*27,y+h,x+40+i*27,y+h+16),fill=(225,186,77))

def background(t):
    im=Image.new("RGBA",(W,H),(*BG,255)); d=ImageDraw.Draw(im)
    for r in range(900,80,-60): d.ellipse((360-r,610-r,360+r,610+r),fill=(10,24,67,max(0,20-r//60)))
    for i in range(-7,8): d.line((360+i*20,820,360+i*120,H),fill=(17,47,94,150),width=2)
    for j in range(7):
        y=820+int((j/6)**1.8*450); d.line((0,y,W,y),fill=(17,47,94,150),width=2)
    for i in range(24):
        x=(i*137+40)%W; y=120+(i*197+int(t*30*(i%3-1)))%900; d.ellipse((x-2,y-2,x+2,y+2),fill=(70,176,255,160))
    return im

def packet(d,x,y,label,col):
    card(d,(x-65,y-30,x+65,y+30),(14,32,67),col,15,3); txt(d,(x,y),label,18,col)

def frame(t):
    im=background(t); d=ImageDraw.Draw(im)
    txt(d,(360,57),"COMPUTERS, VISUALIZED",20,(125,207,255)); d.line((95,85,625,85),fill=BLUE,width=3)
    cap=""
    if t<6:
        txt(d,(360,163),"HOW CPU TALKS TO RAM",39,WHITE); txt(d,(360,215),"A TINY CONVERSATION. BILLIONS OF TIMES.",19,GOLD)
        glow(im,246,580,170,CYAN); chip(d,105,430,280,"CPU",BLUE,True); ram(d,420,330,.9)
        for i in range(3):
            x=300+(t*105+i*135)%260; arrow(d,(x,600),(x+55,600),CYAN,5)
        packet(d,360,590,"NEED DATA",CYAN); cap="CPU: “RAM, send me this.”"
    elif t<13:
        txt(d,(360,155),"STEP 1: SEND AN ADDRESS",36,GOLD); txt(d,(360,207),"LIKE A LOCKER NUMBER",25,WHITE)
        chip(d,83,430,220,"CPU",BLUE,True); ram(d,408,290,1.02,2)
        arrow(d,(315,590),(414,520),GOLD,8)
        p=ease((t-6)/1.2); packet(d,315+int(p*105),570,"0x03F2",GOLD)
        txt(d,(360,920),"RAM OPENS ONE EXACT SLOT",28,MINT); cap="An address picks the precise location."
    elif t<20:
        txt(d,(360,155),"STEP 2: DATA COMES BACK",35,MINT); txt(d,(360,207),"BYTES RIDE THE DATA BUS",22,WHITE)
        chip(d,93,410,245,"CPU",BLUE,True); ram(d,420,300,.92,2)
        p=(t-13)/7; x=505-int(p*205); y=530-int(math.sin(p*math.pi)*85)
        arrow(d,(470,565),(330,565),MINT,5); packet(d,x,y,"1010",MINT)
        if t>16.5:
            txt(d,(360,950),"THEN CPU WRITES RESULTS BACK",25,GOLD)
            arrow(d,(320,760),(480,760),PINK,6); packet(d,420,760,"SAVE",PINK)
        cap="Read. Calculate. Write. Repeat."
    else:
        txt(d,(360,150),"THE SPEED TWIST: CACHE",37,PINK); txt(d,(360,202),"KEEP THE HOT STUFF CLOSE",23,WHITE)
        glow(im,250,560,130,BLUE); chip(d,72,430,255,"CPU",BLUE,True)
        chip(d,360,500,125,"L1\nCACHE",PINK,True); ram(d,525,330,.65)
        for i in range(6):
            q=(t*1.5+i/6)%1; x=300+q*80; arrow(d,(x,590),(x+27,590),PINK,4)
        txt(d,(360,840),"CPU  →  CACHE  →  RAM",34,MINT)
        txt(d,(360,915),"REPEATED BILLIONS OF TIMES / SECOND",22,GOLD)
        cap="Fast chips win by avoiding the long trip."
    card(d,(42,1133,678,1206),(4,10,25),(42,99,170),20,2); txt(d,(360,1169),cap,23)
    txt(d,(360,1238),"SAVE THIS FOR YOUR NEXT PC BUILD",15,(135,195,255))
    return im.convert("RGB")

def main():
    silent=BUILD/"cpu_ram_3d_silent.mp4"; voice=BUILD/"voice.wav"; final=OUT/"how_cpu_talks_to_ram_3d_reel.mp4"
    p=subprocess.Popen([str(FFMPEG),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",str(silent)],stdin=subprocess.PIPE)
    for i in range(FPS*DUR): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit("video encode failed")
    from kokoro_onnx import Kokoro
    from prompt2render import voice as vm
    model,voices=vm._kokoro_paths(); samples,rate=Kokoro(str(model),str(voices)).create(NARRATION,voice="am_eric",speed=1.12,lang="en-us")
    pcm=(np.clip(np.asarray(samples),-1,1)*32767).astype(np.int16)
    with wave.open(str(voice),"wb") as out: out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate); out.writeframes(pcm.tobytes())
    subprocess.run([str(FFMPEG),"-y","-v","error","-i",str(silent),"-i",str(voice),"-filter_complex","[1:a]apad=pad_dur=1[a]","-map","0:v:0","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","17","-c:a","aac","-b:a","192k","-movflags","+faststart",str(final)],check=True)
    subprocess.run([str(FFMPEG),"-y","-v","error","-ss","00:00:08","-i",str(final),"-frames:v","1",str(OUT/"thumbnail.png")],check=True)
    print(final)
if __name__ == "__main__": main()
