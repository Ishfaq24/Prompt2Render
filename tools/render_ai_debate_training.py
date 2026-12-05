"""A voiced vertical reel about proposer-critic AI training loops."""
from __future__ import annotations
import math, subprocess, wave, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prompt2render import voice as voice_mod

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'projects'/'ai-debate-training'/'out'; BUILD=ROOT/'projects'/'ai-debate-training'/'build'
OUT.mkdir(parents=True,exist_ok=True); BUILD.mkdir(parents=True,exist_ok=True)
FF=ROOT/'tools'/'ffmpeg-9.1'/'ffmpeg-9.1-full_build-shared'/'bin'/'ffmpeg.exe'; W,H,FPS,DUR=720,1280,30,34
NARRATION="One of the most interesting AI training trends looks like a debate. One model proposes an answer. Another model plays the critic, searching for weak logic, missing facts, or unsafe steps. A judge gives the round a score. The training system turns that score into a reward, then makes tiny updates to the proposer’s weights. The next answer is a little stronger. Propose, challenge, score, update, repeat. This can generate useful feedback at enormous scale, but the judge must be tested too. A bad judge can reward confident nonsense. The goal is not AI arguing for fun. It is turning criticism into better learning signals."
def ft(n): return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
def tx(d,p,s,n,c=(246,249,255),a='mm'): d.text(p,s,font=ft(n),fill=c,anchor=a,stroke_width=2,stroke_fill=(5,8,21))
def box(d,b,c=(16,29,63),o=(81,177,255),w=3,r=26): d.rounded_rectangle(b,r,fill=c,outline=o,width=w)
def arr(d,a,b,c,w=6):
 d.line((a,b),fill=c,width=w);q=math.atan2(b[1]-a[1],b[0]-a[0]);x,y=b;d.polygon([(x,y),(x-18*math.cos(q-.6),y-18*math.sin(q-.6)),(x-18*math.cos(q+.6),y-18*math.sin(q+.6))],fill=c)
def bot(d,x,y,title,sub,col,t):
 r=72+int(4*math.sin(t*4+x));d.ellipse((x-r,y-r,x+r,y+r),fill=(18,35,72),outline=col,width=5)
 for i in range(6):
  a=i*math.pi/3+t*.5;d.line((x,y,x+int(math.cos(a)*48),y+int(math.sin(a)*48)),fill=col,width=2)
 tx(d,(x,y),title,18,col);tx(d,(x,y+116),sub,18,(213,228,249))
def frame(t):
 im=Image.new('RGB',(W,H),(5,9,25));d=ImageDraw.Draw(im)
 for y in range(115,H,72):d.line((0,y,W,y),fill=(11,24,51),width=1)
 tx(d,(360,55),'AI TRAINING, EXPLAINED',21,(111,208,255));d.line((95,84,625,84),fill=(49,144,255),width=3)
 if t<7:
  tx(d,(360,166),'WHAT IF AI TRAINED',40);tx(d,(360,222),'BY DEBATING ITSELF?',42,(255,207,103))
  bot(d,210,530,'PROPOSE','make a case',(88,192,255),t);bot(d,510,530,'CRITIC','challenge it',(255,120,150),t)
  for k in range(3):arr(d,(287,500+k*25),(433,500+k*25),(255,211,102),3)
  box(d,(100,820,620,1015),(32,59,83),(113,237,177),3,30);tx(d,(360,885),'A DEBATE IS A',33,(255,226,112));tx(d,(360,945),'TRAINING LOOP',42,(118,240,177));cap='Two roles. One goal: better answers.'
 elif t<15:
  tx(d,(360,155),'ROUND 1: FIND THE WEAKNESS',33,(255,226,112));box(d,(74,280,646,510),(17,33,70),(86,190,255),3);tx(d,(112,330),'PROPOSER',20,(96,201,255),'lm');tx(d,(360,405),'“This answer looks right.”',28)
  box(d,(74,600,646,855),(54,26,58),(255,121,153),3);tx(d,(112,654),'CRITIC',20,(255,130,161),'lm');tx(d,(360,730),'“But it missed this fact.”',27);tx(d,(360,790),'CHECK THE EVIDENCE',21,(255,204,107));arr(d,(360,522),(360,575),(255,211,102),5);cap='The critic turns mistakes into feedback.'
 elif t<23:
  tx(d,(360,150),'ROUND 2: TURN FEEDBACK INTO',31,(255,226,112));tx(d,(360,198),'A LEARNING SIGNAL',36,(120,238,177));bot(d,210,475,'ANSWER','proposed',(90,192,255),t);bot(d,510,475,'JUDGE','scores it',(183,128,255),t);arr(d,(285,475),(431,475),(255,210,102),5)
  box(d,(137,670,583,830),(24,80,65),(122,240,179),4,26);tx(d,(360,723),'REWARD  +0.8',35,(143,255,193));tx(d,(360,777),'USEFUL • SUPPORTED • SAFE',19)
  arr(d,(360,850),(360,930),(122,240,179),5);tx(d,(360,990),'OPTIMIZER UPDATES WEIGHTS',25,(213,231,255));cap='A score becomes a tiny weight update.'
 else:
  tx(d,(360,150),'PROPOSE • CHALLENGE • SCORE • UPDATE',27,(116,210,255));nodes=[(360,365,'PROPOSE',(88,192,255)),(545,545,'CHALLENGE',(255,121,153)),(360,725,'SCORE',(255,207,102)),(175,545,'UPDATE',(119,239,177))]
  for i,(x,y,s,c) in enumerate(nodes):
   d.ellipse((x-62,y-62,x+62,y+62),fill=(17,33,70),outline=c,width=4);tx(d,(x,y),s,15,c);nx,ny=nodes[(i+1)%4][:2];arr(d,(x+(nx-x)*.43,y+(ny-y)*.43),(x+(nx-x)*.58,y+(ny-y)*.58),c,4)
  box(d,(70,900,650,1078),(46,43,62),(255,207,102),3,28);tx(d,(360,950),'THE CATCH:',27,(255,218,112));tx(d,(360,1015),'THE JUDGE MUST BE TESTED',28,(255,246,231));cap='A bad judge can reward confident nonsense.'
 box(d,(43,1142,677,1214),(4,9,22),(45,87,149),2,20);tx(d,(360,1178),cap,23);return im
def main():
 silent=BUILD/'motion_silent.mp4';wav=BUILD/'voice.wav';final=OUT/'ai_debate_training_reel.mp4'
 p=subprocess.Popen([str(FF),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
 for i in range(FPS*DUR):p.stdin.write(frame(i/FPS).tobytes())
 p.stdin.close();p.wait()
 m,v=voice_mod._kokoro_paths();a,s=Kokoro(str(m),str(v)).create(NARRATION,voice='am_eric',speed=.90,lang='en-us');q=(np.clip(a,-1,1)*32767).astype(np.int16)
 with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(s);w.writeframes(q.tobytes())
 subprocess.run([str(FF),'-y','-v','error','-i',str(silent),'-i',str(wav),'-filter_complex','[1:a]apad=pad_dur=4[a]','-map','0:v','-map','[a]','-t',str(DUR),'-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-shortest',str(final)],check=True);print(final)
if __name__=='__main__':main()
