from __future__ import annotations
import math, subprocess, wave, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from kokoro_onnx import Kokoro
from prompt2render import voice as voice_mod
OUT=ROOT/'projects'/'langchain-vs-langgraph'/'out';BUILD=ROOT/'projects'/'langchain-vs-langgraph'/'build';OUT.mkdir(parents=True,exist_ok=True);BUILD.mkdir(parents=True,exist_ok=True)
FF=ROOT/'tools'/'ffmpeg-9.1'/'ffmpeg-9.1-full_build-shared'/'bin'/'ffmpeg.exe';W,H,FPS,DUR=720,1280,30,48
N="LangChain and LangGraph are closely related, but they solve different layers of the agent problem. LangChain gives you the building blocks and high-level agent experience: models, prompts, tools, retrieval, messages, and a ready-made agent loop. It is a great starting point when an agent can reason, call a tool, observe the result, and continue. LangGraph is for when control flow becomes part of the product. You define nodes, the shared state, and the edges between steps. That makes branches, loops, parallel work, retries, and multi-agent handoffs explicit instead of hidden inside one loop. The crucial detail: they are not rivals. LangChain agents use LangGraph primitives underneath. Start with LangChain for a standard RAG or tool-calling agent. Reach directly for LangGraph when you need durable execution, checkpoints, human approval, careful recovery, or a workflow whose next action depends on state. Think of LangChain as the convenient agent toolkit, and LangGraph as the workflow engine and runtime. In many production systems, you use both: LangChain inside the nodes, LangGraph around the nodes."
def F(n):return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
def T(d,p,s,n,c=(247,249,255),a='mm'):d.text(p,s,font=F(n),fill=c,anchor=a,stroke_width=2,stroke_fill=(4,8,21))
def B(d,b,c=(15,30,62),o=(82,176,255),w=3,r=25):d.rounded_rectangle(b,r,fill=c,outline=o,width=w)
def A(d,a,b,c,w=5):
 d.line((a,b),fill=c,width=w);q=math.atan2(b[1]-a[1],b[0]-a[0]);x,y=b;d.polygon([(x,y),(x-16*math.cos(q-.6),y-16*math.sin(q-.6)),(x-16*math.cos(q+.6),y-16*math.sin(q+.6))],fill=c)
def node(d,x,y,s,c):d.ellipse((x-55,y-55,x+55,y+55),fill=(17,33,69),outline=c,width=4);T(d,(x,y),s,16,c)
def base(t):
 im=Image.new('RGB',(W,H),(5,10,27));d=ImageDraw.Draw(im)
 for y in range(118,H,72):d.line((0,y,W,y),fill=(11,24,51),width=1)
 T(d,(360,55),'AGENT FRAMEWORKS, EXPLAINED',20,(112,208,255));d.line((82,84,638,84),fill=(49,143,255),width=3);return im,d
def frame(t):
 im,d=base(t)
 if t<7:
  T(d,(360,170),'LANGCHAIN',49,(86,193,255));T(d,(360,230),'VS',27,(255,225,113));T(d,(360,285),'LANGGRAPH',49,(130,238,176));B(d,(72,405,648,735),(24,46,82),(180,128,255),4,34);T(d,(360,485),'NOT COMPETITORS.',35);T(d,(360,548),'TWO LAYERS OF',34,(219,230,250));T(d,(360,606),'THE SAME STACK.',38,(255,211,103));T(d,(360,850),'THE SHORT VERSION:',26,(255,226,112));T(d,(360,913),'LANGCHAIN BUILDS THE AGENT',25);T(d,(360,965),'LANGGRAPH RUNS THE WORKFLOW',25,(128,239,178));cap='Start with the relationship, not the names.'
 elif t<15:
  T(d,(360,154),'LANGCHAIN: THE AGENT TOOLKIT',32,(88,194,255));items=[('MODEL','reason + generate'),('PROMPTS','instructions'),('TOOLS','act outside the model'),('RETRIEVAL','bring in knowledge')]
  for i,(a,b) in enumerate(items):
   y=300+i*155;B(d,(96,y-54,624,y+55),(15,33,68),(76,177,255),2,20);T(d,(135,y),a,20,(102,204,255),'lm');T(d,(290,y),b,21,(229,237,251),'lm')
  B(d,(100,970,620,1075),(19,64,77),(121,239,177),3,25);T(d,(360,1025),'PREBUILT AGENT LOOP',27,(139,250,190));cap='Great for familiar tool-calling patterns.'
 elif t<23:
  T(d,(360,150),'A STANDARD AGENT LOOP',33,(255,226,112));steps=[(160,'THINK',(91,194,255)),(360,'TOOL',(255,205,101)),(560,'OBSERVE',(129,239,178))]
  for x,s,c in steps:node(d,x,470,s,c)
  A(d,(220,470),(295,470),(255,217,112));A(d,(420,470),(495,470),(255,217,112));A(d,(560,535),(205,640),(131,238,178),4);A(d,(205,640),(160,535),(131,238,178),4)
  T(d,(360,730),'REASON → ACT → OBSERVE → REPEAT',25,(221,233,250));B(d,(76,860,644,1050),(22,52,72),(88,193,255),3,28);T(d,(360,925),'USE THIS WHEN THE PATH IS',26);T(d,(360,980),'MOSTLY A STANDARD AGENT LOOP',25,(130,239,177));cap='LangChain keeps the common path convenient.'
 elif t<32:
  T(d,(360,148),'LANGGRAPH: EXPLICIT CONTROL FLOW',29,(130,239,177));T(d,(360,205),'NODES + STATE + EDGES',33,(255,226,112));node(d,360,400,'STATE',(185,129,255));node(d,175,590,'RETRIEVE',(91,193,255));node(d,545,590,'HUMAN?',(255,126,154));node(d,175,790,'DRAFT',(130,239,177));node(d,545,790,'RETRY',(255,205,101))
  for a,b,c in [((325,445),(205,545),(91,193,255)),((395,445),(515,545),(255,126,154)),((175,645),(175,735),(130,239,177)),((545,645),(545,735),(255,205,101)),((490,790),(235,790),(255,205,101))]:A(d,a,b,c,4)
  T(d,(360,965),'THE NEXT STEP DEPENDS ON STATE',24,(224,236,251));cap='The workflow is visible and testable.'
 elif t<41:
  T(d,(360,148),'WHY USE A GRAPH?',37,(130,239,177));features=[('BRANCHES','route by intent or risk'),('CHECKPOINTS','resume after interruption'),('HUMAN PAUSES','approve sensitive actions'),('RECOVERY','retry the right step')]
  for i,(a,b) in enumerate(features):
   y=295+i*162;B(d,(70,y-55,650,y+55),(17,35,70),(126,238,177),2,20);T(d,(105,y),a,20,(137,250,190),'lm');T(d,(310,y),b,20,(224,235,251),'lm')
  cap='Use LangGraph when control flow is product logic.'
 else:
  T(d,(360,150),'WHICH ONE SHOULD YOU USE?',33,(255,226,112));B(d,(65,275,655,550),(15,42,76),(88,193,255),3,30);T(d,(360,330),'START WITH LANGCHAIN',31,(100,203,255));T(d,(360,395),'RAG • TOOLS • STANDARD AGENT',21);T(d,(360,465),'FASTEST PATH TO A WORKING AGENT',20,(217,231,250))
  B(d,(65,630,655,925),(23,67,65),(130,239,177),3,30);T(d,(360,690),'REACH FOR LANGGRAPH',31,(140,250,190));T(d,(360,755),'BRANCHES • APPROVALS • RECOVERY',21);T(d,(360,822),'DURABLE, STATEFUL WORKFLOWS',20,(217,245,232))
  T(d,(360,1035),'BEST TOGETHER: LANGCHAIN INSIDE',24);T(d,(360,1080),'LANGGRAPH AROUND IT',26,(255,211,103));cap='Toolkit inside. Workflow engine outside.'
 B(d,(42,1142,678,1214),(4,9,23),(45,87,149),2,20);T(d,(360,1178),cap,22);return im
def main():
 silent=BUILD/'motion_silent.mp4';wav=BUILD/'voice.wav';out=OUT/'langchain_vs_langgraph_detailed.mp4'
 p=subprocess.Popen([str(FF),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
 for i in range(FPS*DUR):p.stdin.write(frame(i/FPS).tobytes())
 p.stdin.close();p.wait();m,v=voice_mod._kokoro_paths();a,s=Kokoro(str(m),str(v)).create(N,voice='am_eric',speed=1.25,lang='en-us');q=(np.clip(a,-1,1)*32767).astype(np.int16)
 with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(s);w.writeframes(q.tobytes())
 subprocess.run([str(FF),'-y','-v','error','-i',str(silent),'-i',str(wav),'-filter_complex','[1:a]apad=pad_dur=4[a]','-map','0:v','-map','[a]','-t',str(DUR),'-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-shortest',str(out)],check=True);print(out)
if __name__=='__main__':main()
