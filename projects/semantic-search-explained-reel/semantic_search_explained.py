from manim import *
import numpy as np
BG="#060B19"; WHITE="#F8FAFC"; MUTED="#A7B6CE"; CYAN="#22D3EE"; GREEN="#5EEAD4"; AMBER="#FBBF24"; PINK="#FB7185"; PANEL="#10203B"
class SemanticSearchExplained(ThreeDScene):
    def add2(self,*m): self.add_fixed_in_frame_mobjects(*m)
    def text(self,s,size=28,color=WHITE,weight=BOLD): return Text(s,font="Segoe UI",font_size=size,color=color,weight=weight)
    def box(self,w,h,color=CYAN): return RoundedRectangle(corner_radius=.16,width=w,height=h,color=color,fill_color=PANEL,fill_opacity=.96,stroke_width=2)
    def card(self,title, body, pos, color=CYAN, w=6.8, h=1.45):
        b=self.box(w,h,color).move_to(pos); t=self.text(title,22,color).move_to(b.get_top()+DOWN*.3); x=self.text(body,20,WHITE,weight=NORMAL).scale_to_fit_width(w-.5).move_to(b.get_center()+DOWN*.18); return VGroup(b,t,x)
    def footer(self,s,color=CYAN):
        b=self.box(7.25,.62,color).to_edge(DOWN,buff=.38); t=self.text(s,18,color).scale_to_fit_width(6.7).move_to(b); g=VGroup(b,t); self.add2(g); return g
    def construct(self):
        self.camera.background_color=BG
        self.set_camera_orientation(phi=68*DEGREES,theta=-45*DEGREES,zoom=.9)
        title=self.text("SEMANTIC SEARCH FOR AI AGENTS",31).to_edge(UP,buff=.38)
        subtitle=self.text("One question. The full RAG journey.",19,CYAN).next_to(title,DOWN,buff=.08)
        self.add2(title,subtitle)
        # 1. Exact terms miss the actual policy.
        q=self.card("USER ASKS", "Can a customer get a refund after renewing an annual plan?", UP*3.0, CYAN)
        bad=self.card("KEYWORD SEARCH", "Looks for exact words: 'customer', 'refund'", UP*.7, PINK)
        miss=self.card("MISS", "It may miss: 'renewal cancellation policy'", DOWN*1.55, PINK)
        f=self.footer("PROBLEM: WORDS ARE NOT THE SAME AS MEANING.",PINK)
        self.add2(q,bad,miss); self.play(FadeIn(q,shift=DOWN*.2),run_time=.7); self.play(FadeIn(bad),FadeIn(miss),run_time=.8); self.wait(3.5)
        self.play(FadeOut(q),FadeOut(bad),FadeOut(miss),FadeOut(f),run_time=.45)
        # 2. 3D semantic space, the real three-dimensional hero visual.
        f=self.footer("STEP 1: TURN THE QUESTION AND DOCUMENTS INTO VECTORS.",CYAN)
        axes=ThreeDAxes(x_range=[-3,3,1],y_range=[-2,2,1],z_range=[-2,2,1],x_length=6,y_length=4,z_length=4,axis_config={"color":"#344667","stroke_width":1.2})
        clusters=[((-1.6,.5,1.1),CYAN),((1.35,-.2,.95),GREEN),((.1,.2,-1.15),AMBER)]
        dots=[]
        for c,col in clusters:
            for off in [(-.28,.1,.16),(.24,-.12,-.12),(.08,.27,.08),(-.12,-.18,-.2),(.34,.05,.02)]: dots.append(Sphere(radius=.11,resolution=(10,10),color=col).move_to(axes.c2p(c[0]+off[0],c[1]+off[1],c[2]+off[2])))
        cloud=VGroup(*dots)
        self.play(Create(axes),FadeIn(cloud,lag_ratio=.04),run_time=1.5); self.move_camera(phi=64*DEGREES,theta=-72*DEGREES,run_time=1.4); self.wait(2.0)
        # 3. Query moves near evidence.
        self.play(FadeOut(f),run_time=.25); f=self.footer("STEP 2: THE QUERY LANDS NEAR RELATED POLICY CHUNKS.",GREEN)
        query=Sphere(radius=.2,resolution=(14,14),color=WHITE).move_to(axes.c2p(-2.65,-1.3,-1.5)); route=DashedLine(query.get_center(),axes.c2p(-1.55,.5,1.1),color=GREEN,stroke_width=3)
        self.play(FadeIn(query,scale=1.4),Create(route),run_time=.6); self.play(query.animate.move_to(axes.c2p(-1.55,.5,1.1)),run_time=1.3); self.play(Flash(query.get_center(),color=GREEN,flash_radius=.55),VGroup(*dots[:5]).animate.set_color(WHITE),run_time=.8); self.wait(2.1)
        self.play(FadeOut(axes),FadeOut(cloud),FadeOut(query),FadeOut(route),FadeOut(f),run_time=.45)
        # 4. Retrieval candidates and reranking.
        f=self.footer("STEP 3: RETRIEVE CANDIDATES, THEN RERANK FOR PRECISION.",AMBER)
        c1=self.card("CANDIDATE 1  •  0.91", "Annual-plan renewal: refunds allowed in the first 14 days.",UP*2.35,GREEN)
        c2=self.card("CANDIDATE 2  •  0.78", "Cancellation steps for active annual subscriptions.",UP*.45,AMBER)
        c3=self.card("CANDIDATE 3  •  0.41", "Customer account contact preferences.",DOWN*1.45,PINK)
        rank=self.text("RERANKER READS:  QUESTION  +  EACH CHUNK",18,CYAN).move_to(DOWN*3.0)
        self.add2(c1,c2,c3,rank); self.play(LaggedStart(FadeIn(c1),FadeIn(c2),FadeIn(c3),lag_ratio=.22),FadeIn(rank),run_time=1.4); self.play(Indicate(c1,color=GREEN,scale_factor=1.04),FadeOut(c3),run_time=.8); self.wait(3.1)
        self.play(FadeOut(c1),FadeOut(c2),FadeOut(rank),FadeOut(f),run_time=.45)
        # 5. Grounding context window.
        f=self.footer("STEP 4: RAG GIVES THE AGENT ONLY VERIFIED EVIDENCE.",CYAN)
        ctx=self.box(7.1,5.0,CYAN).move_to(DOWN*.05); head=self.text("AGENT CONTEXT WINDOW",24,CYAN).move_to(ctx.get_top()+DOWN*.35)
        rule=self.text("SYSTEM: Answer only from supplied sources.",18,AMBER,weight=NORMAL).move_to(UP*1.2)
        src=self.text("SOURCE [policy/annual-renewals]\nRefunds are permitted within 14 days of renewal.",19,WHITE,weight=NORMAL).move_to(DOWN*.05)
        question=self.text("QUESTION: Can the customer get a refund?",18,GREEN,weight=NORMAL).move_to(DOWN*1.55)
        self.add2(ctx,head,rule,src,question); self.play(FadeIn(ctx),FadeIn(head),FadeIn(rule),FadeIn(src),FadeIn(question),run_time=1.2); self.wait(4.0)
        self.play(FadeOut(ctx),FadeOut(head),FadeOut(rule),FadeOut(src),FadeOut(question),FadeOut(f),run_time=.45)
        # 6. Concrete audited answer and conclusion.
        f=self.footer("RESULT: THE AGENT ANSWERS WITH A CHECKABLE CITATION.",GREEN)
        ans=self.box(7.1,3.4,GREEN).move_to(UP*.3); ah=self.text("GROUNDED AGENT ANSWER",23,GREEN).move_to(ans.get_top()+DOWN*.35)
        body=self.text("Yes. An annual plan can be refunded\nwithin 14 days after renewal.",27,WHITE).move_to(ans.get_center()+UP*.05)
        cite=self.text("Source: policy/annual-renewals",18,AMBER).move_to(ans.get_bottom()+UP*.38)
        takeaway=self.text("SEMANTIC SEARCH FINDS MEANING.\nRAG SUPPLIES EVIDENCE.",28,CYAN).move_to(DOWN*2.65)
        self.add2(ans,ah,body,cite,takeaway); self.play(FadeIn(ans,scale=.96),FadeIn(ah),FadeIn(body),FadeIn(cite),run_time=1.0); self.play(FadeIn(takeaway),Indicate(ans,color=GREEN),run_time=.9); self.wait(5.0)
