from __future__ import annotations
import math, subprocess, wave, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from kokoro_onnx import Kokoro
from prompt2render import voice as voice_mod
OUT=ROOT/'projects'/'ai-agents-detailed'/'out'; BUILD=ROOT/'projects'/'ai-agents-detailed'/'build';OUT.mkdir(parents=True,exist_ok=True);BUILD.mkdir(parents=True,exist_ok=True)
FF=ROOT/'tools'/'ffmpeg-9.1'/'ffmpeg-9.1-full_build-shared'/'bin'/'ffmpeg.exe';W,H,FPS,DUR=720,1280,15,54
N="An AI agent is more than a chatbot that writes text. It is a system that can observe a goal, decide what to do next, use tools, inspect the result, and keep going until it reaches a stopping point. At the center is an LLM. It reads the user request and the current state, then chooses an action. That action might be an answer, a web search, a database query, writing code, sending a message, or asking a human for approval. Tools are what turn language into action. But tools alone do not make a reliable agent. The agent also needs state: the task, past tool results, constraints, and any important memory. A planner can split a large goal into smaller steps, while an orchestrator routes work between specialists. The core loop is simple: observe, think, act, check, repeat. If a tool fails, the agent can retry, choose another route, or escalate. If the task is risky, it should pause before acting. That is why production agents need guardrails: permissions, sandboxing, validation, human approval, logs, and evaluation. The real challenge is not making an AI take actions. It is making sure it takes the right actions, for the right reasons, with a clear record of what happened."
def F(n):return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
def T(d,p,s,n,c=(247,249,255),a='mm'):d.text(p,s,font=F(n),fill=c,anchor=a,stroke_width=2,stroke_fill=(4,8,21))
def B(d,b,c=(15,30,62),o=(82,176,255),w=3,r=25):d.rounded_rectangle(b,r,fill=c,outline=o,width=w)
def A(d,a,b,c,w=5):
 d.line((a,b),fill=c,width=w);q=math.atan2(b[1]-a[1],b[0]-a[0]);x,y=b;d.polygon([(x,y),(x-17*math.cos(q-.6),y-17*math.sin(q-.6)),(x-17*math.cos(q+.6),y-17*math.sin(q+.6))],fill=c)
def node(d,x,y,s,c,r=58):d.ellipse((x-r,y-r,x+r,y+r),fill=(17,33,69),outline=c,width=4);T(d,(x,y),s,16,c)
def canvas():
 im=Image.new('RGB',(W,H),(5,10,27));d=ImageDraw.Draw(im)
 for y in range(115,H,72):d.line((0,y,W,y),fill=(10,24,51),width=1)
 T(d,(360,55),'AI AGENTS, EXPLAINED',21,(112,208,255));d.line((95,84,625,84),fill=(49,143,255),width=3);return im,d
def frame(t):
 im,d=canvas()
 if t<8:
  T(d,(360,166),'A CHATBOT TALKS.',41);T(d,(360,225),'AN AGENT ACTS.',45,(128,239,177));B(d,(77,352,643,765),(18,39,75),(86,193,255),4,34);node(d,360,475,'GOAL',(94,196,255),72);node(d,180,650,'THINK',(255,208,104));node(d,540,650,'ACT',(128,239,177));A(d,(320,525),(220,610),(255,210,105));A(d,(400,525),(500,610),(128,239,177));T(d,(360,855),'AN AGENT CAN:',26,(255,226,112));T(d,(360,915),'OBSERVE • DECIDE • USE TOOLS',26);T(d,(360,965),'CHECK RESULTS • CONTINUE',26,(128,239,177));cap='The difference is a loop of decisions and actions.'
 elif t<17:
  T(d,(360,148),'THE CORE: LLM + CURRENT STATE',31,(255,226,112));B(d,(160,285,560,605),(25,49,91),(105,204,255),4,38);T(d,(360,355),'LLM',46,(114,211,255));T(d,(360,418),'REASONS ABOUT THE NEXT STEP',20);T(d,(360,486),'GOAL + CONTEXT + TOOL RESULTS',18,(219,232,251));B(d,(72,745,648,980),(18,35,70),(185,129,255),3,29);T(d,(360,800),'STATE = THE AGENT’S WORKING',26,(194,144,255));T(d,(360,853),'NOTEBOOK',29,(194,144,255));T(d,(360,923),'task • history • constraints • memory',20);cap='Every decision should be grounded in state.'
 elif t<26:
  T(d,(360,150),'TOOLS TURN WORDS INTO ACTIONS',31,(128,239,177));tools=[('SEARCH','find current information',(92,195,255)),('DATABASE','read or write records',(255,207,103)),('CODE','compute or automate',(185,129,255)),('MESSAGE','notify people',(255,125,154))]
  for i,(a,b,c) in enumerate(tools):
   x=190 if i%2==0 else 530;y=350+(i//2)*245;B(d,(x-135,y-78,x+135,y+80),(16,33,68),c,3,24);T(d,(x,y-20),a,23,c);T(d,(x,y+31),b,15,(224,235,251))
  T(d,(360,1015),'THE LLM CHOOSES. THE TOOL EXECUTES.',22,(255,226,112));cap='Tools need narrow inputs and checked outputs.'
 elif t<35:
  T(d,(360,150),'PLAN BIG GOALS INTO SMALL STEPS',31,(255,226,112));steps=[('1','RESEARCH',(91,194,255)),('2','COMPARE',(255,207,103)),('3','DRAFT',(128,239,177)),('4','VERIFY',(185,129,255))]
  for i,(n,s,c) in enumerate(steps):
   y=310+i*170;d.ellipse((89,y-36,161,y+36),fill=c);T(d,(125,y),n,24,(5,10,24));B(d,(185,y-55,625,y+55),(16,33,68),c,2,20);T(d,(405,y),s,25,c)
  T(d,(360,1055),'PLANNER: BREAK DOWN THE WORK',23,(220,233,251));cap='A plan keeps a long task from becoming one huge prompt.'
 elif t<44:
  T(d,(360,150),'THE AGENT LOOP',40,(128,239,177));pts=[(360,340,'OBSERVE',(91,194,255)),(550,535,'THINK',(255,207,103)),(360,730,'ACT',(128,239,177)),(170,535,'CHECK',(185,129,255))]
  for i,(x,y,s,c) in enumerate(pts):node(d,x,y,s,c,64);nx,ny=pts[(i+1)%4][:2];A(d,(x+(nx-x)*.43,y+(ny-y)*.43),(x+(nx-x)*.58,y+(ny-y)*.58),c,4)
  T(d,(360,890),'FAILURE?',25,(255,128,155));T(d,(360,940),'RETRY • CHANGE ROUTE • ESCALATE',23,(255,220,123));B(d,(95,1010,625,1095),(24,59,70),(128,239,177),3,22);T(d,(360,1054),'STOP WHEN THE GOAL IS MET',23);cap='An agent is a controlled feedback loop.'
 else:
  T(d,(360,145),'PRODUCTION AGENTS NEED GUARDRAILS',29,(255,226,112));items=[('PERMISSIONS','limit what tools may do',(92,195,255)),('SANDBOX','isolate risky execution',(185,129,255)),('APPROVAL','pause for human review',(255,125,154)),('EVALUATION','measure outcome quality',(128,239,177))]
  for i,(a,b,c) in enumerate(items):
   y=290+i*175;B(d,(65,y-57,655,y+58),(16,33,68),c,2,20);T(d,(105,y),a,20,c,'lm');T(d,(320,y),b,20,(225,236,251),'lm')
  T(d,(360,1040),'THE HARD PART IS RELIABLE ACTION',25,(255,226,112));T(d,(360,1083),'WITH A CLEAR AUDIT TRAIL',23,(128,239,177));cap='Autonomy without controls is not production-ready.'
 B(d,(42,1142,678,1214),(4,9,23),(45,87,149),2,20);T(d,(360,1178),cap,22);return im
def main():
 silent=BUILD/'motion_silent.mp4';wav=BUILD/'voice.wav';out=OUT/'ai_agents_detailed.mp4'
 p=subprocess.Popen([str(FF),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
 for i in range(FPS*DUR):p.stdin.write(frame(i/FPS).tobytes())
 p.stdin.close();p.wait();m,v=voice_mod._kokoro_paths();a,s=Kokoro(str(m),str(v)).create(N,voice='am_eric',speed=1.05,lang='en-us');q=(np.clip(a,-1,1)*32767).astype(np.int16)
 with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(s);w.writeframes(q.tobytes())
 subprocess.run([str(FF),'-y','-v','error','-i',str(silent),'-i',str(wav),'-filter_complex','[1:a]apad=pad_dur=3[a]','-map','0:v','-map','[a]','-t',str(DUR),'-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-shortest',str(out)],check=True);print(out)
if __name__=='__main__':main()
