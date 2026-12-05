"""Purpose-built motion reel: why awkward memories replay at night."""
from __future__ import annotations
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]; SLUG = "why-your-brain-replays-embarrassing-moments-at-2am"
OUT = ROOT / "projects" / SLUG / "out"; OUT.mkdir(parents=True, exist_ok=True)
FFMPEG = ROOT / "tools" / "ffmpeg-9.1" / "ffmpeg-9.1-full_build-shared" / "bin" / "ffmpeg.exe"
W,H,FPS,DUR = 720,1280,30,30; FONT = "C:/Windows/Fonts/arialbd.ttf"
def ft(n): return ImageFont.truetype(FONT,n)
def tx(d,xy,s,n,c=(246,249,255),a="mm"): d.text(xy,s,font=ft(n),fill=c,anchor=a,stroke_width=2,stroke_fill=(5,8,20))
def bx(d,b,fill,out=None,w=2,r=22): d.rounded_rectangle(b,r,fill,out,w)

def frame(t):
    im=Image.new("RGB",(W,H),(5,8,21)); d=ImageDraw.Draw(im)
    # Slow moving stars create a calm night contrast with the urgent replay.
    for i in range(38):
        x=(i*97+31)%W; y=(i*137+int(t*8*(i%3-1)))%H
        d.ellipse((x,y,x+3,y+3),fill=(41,83,139))
    tx(d,(360,60),"DIGITAL BRAIN GLITCHES",22,(102,205,255)); d.line((100,88,620,88),fill=(38,132,255),width=3)
    if t<9:
        tx(d,(360,175),"WHY DOES THIS HAPPEN",39); tx(d,(360,224),"AT 2 AM?",45,(255,119,143))
        # Clock and looping embarrassment card.
        d.ellipse((235,335,485,585),fill=(16,27,58),outline=(108,199,255),width=5)
        tx(d,(360,455),"2:00",56,(238,247,255)); tx(d,(360,510),"AM",24,(115,209,255))
        p=(math.sin(t*5)+1)/2; bx(d,(120,690,600,865),(51,28,57),(255,104,139),4,28)
        tx(d,(360,748),"THAT THING YOU SAID…",30); tx(d,(360,800),"3 YEARS AGO",23,(255,163,179))
        for r in (180,225): d.arc((360-r,775-r,360+r,775+r),20,290,fill=(255,92,132),width=int(3+3*p))
        tx(d,(360,1018),"REPLAYING IN FULL HD",29,(255,222,112)); cap="Your brain picked the worst possible time."
    elif t<20:
        tx(d,(360,175),"YOUR BRAIN FLAGS A THREAT",35,(255,222,112))
        # Stylised brain shell, red scan line and threat stamp.
        d.ellipse((130,330,590,800),fill=(22,40,79),outline=(95,188,255),width=5)
        for i in range(7):
            yy=410+i*52+int(10*math.sin(t*3+i)); d.arc((205,yy-45,515,yy+65),180,355,fill=(61,115,185),width=3)
        scan=365+int(((t-9)%2)/2*375); d.line((155,scan,565,scan),fill=(255,87,119),width=7)
        bx(d,(188,530,532,640),(104,32,49),(255,116,139),4,18); tx(d,(360,585),"SOCIAL THREAT",33,(255,238,242))
        tx(d,(360,900),"BELONGING ONCE MEANT SAFETY",27,(205,225,255)); cap="The loop is searching for a better ending."
    else:
        tx(d,(360,175),"NAME THE LESSON, NOT THE CRINGE",31,(116,239,173))
        # The replay card visibly shrinks into a saved lesson.
        s=max(.36,1-(t-20)*.07); ww=int(470*s); hh=int(175*s); x=360-ww//2; y=470-hh//2
        bx(d,(x,y,x+ww,y+hh),(47,35,69),(255,116,148),3,24); tx(d,(360,470),"AWKWARD MEMORY",max(14,int(28*s)),(255,208,220))
        bx(d,(135,680,585,835),(22,122,83),(126,255,185),4,28); tx(d,(360,735),"LESSON SAVED",40); tx(d,(360,790),"DANGER OVER",24,(186,255,216))
        tx(d,(360,985),"\"I LEARNED TO PAUSE.\"",31,(255,229,112)); cap="Save this for your next 2 AM replay."
    bx(d,(44,1110,676,1182),(5,10,23),(43,85,144),2,21); tx(d,(360,1146),cap,24)
    return im

def main():
    silent=OUT/"motion_silent.mp4"
    p=subprocess.Popen([str(FFMPEG),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",str(silent)],stdin=subprocess.PIPE)
    for i in range(FPS*DUR): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    out=OUT/"why_your_brain_replays_embarrassing_moments_at_2am_reel.mp4"; audio=ROOT/"projects"/SLUG/"build"/"master.wav"
    subprocess.run([str(FFMPEG),"-y","-v","error","-i",str(silent),"-i",str(audio),"-filter_complex","[1:a]apad=pad_dur=1[a]","-map","0:v","-map","[a]","-t","30","-c:v","libx264","-crf","18","-c:a","aac","-b:a","192k",str(out)],check=True)
    print(out)
if __name__=="__main__": main()
