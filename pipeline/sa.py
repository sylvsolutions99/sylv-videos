import sys,os,json
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np
TM=json.load(open("/home/claude/sa/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
AMBc=(255,193,7,255); WH=(255,255,255,255); CARD=(10,34,20,235); LN=(120,200,130,255)

import math
def tit(L,txt,y=330,fs=54,col=AMBc): L.text((540,y),txt,fs,col,stroke=4)
def sc(p,lo=.4,hi=1.1): return max(lo,min(hi,p))
GRNc=(76,175,80,255); RED=(235,72,62,255); TRK=(120,84,52,255); TRKs=(200,160,110,255)
def trunk_pts(cx,yb,yt,r0,n=24):
    L_=[];R_=[]
    for k in range(n+1):
        u=k/n; y=yb+(yt-yb)*u; r=max(r0*0.13,r0*math.sqrt(max(0.0,1-u*0.97))); L_.append((cx-r,y)); R_.append((cx+r,y))
    return L_+R_[::-1]
def dashed(L,x0,y0,x1,y1,col,w=5,dash=26):
    d=math.hypot(x1-x0,y1-y0); n=int(d//dash)
    for i in range(0,n,2):
        a=i/n;b=min(1,(i+1)/n); L.line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],col,w)
def tag(L,txt="exemplo ilustrativo",y=395): L.text((540,y),txt,32,(190,210,195,255),False,stroke=3)

def card(L,box,fill=CARD,ln=LN): L.rrect(box,24,fill,ln,3)
DK=(60,40,0,240)
def flame(L,x,y,s,a=255):
    L.poly([(x,y-90*s),(x+55*s,y+10*s),(x+40*s,y+70*s),(x,y+90*s),(x-40*s,y+70*s),(x-55*s,y+10*s),(x-15*s,y-30*s)],(235,90,40,a),(255,190,60,a),4)
    L.poly([(x,y),(x+25*s,y+45*s),(x,y+75*s),(x-25*s,y+45*s)],(255,200,60,a))
def S0(L,t,t0=0.0):
    tit(L,"Carbono da floresta",330,58)
    cx,yb=540,1250
    q=E(t,0.2,0.8)
    L.poly(trunk_pts(cx,yb,yb-520*q,70),TRK,TRKs,5) if q>.02 else None
    if q>.5:
        a=E(t,0.8,0.7); r=int(190*a)
        L.circ(cx,yb-560,r,(46,125,50,255),(120,200,120,255),4); L.circ(cx-130,yb-480,int(120*a),(40,110,45,255)); L.circ(cx+130,yb-480,int(120*a),(40,110,45,255))
    if t>2.2:
        q=P(t,2.2,.5); flame(L,820,760,1.5*sc(q,.2,1.1))
        if t>2.9: xmark(L,820,760,int(110*sc(P(t,2.9,.4))),w=18)
    if t>3.4:
        q=P(t,3.4); pill(L,540,1370,"sem derrubar, sem queimar",42*sc(q),DK,AMBc,AMBc)
def S1(L,t,t0=4.57):
    t=t-t0
    tit(L,"Do inventário à biomassa",330,50)
    items=[("DAP + altura",0.4),("volume da parcela",1.7),("× densidade da madeira",3.9),("biomassa seca (t/ha)",5.4)]
    ys=[560,760,960,1160]
    for k,((txt,a),y) in enumerate(zip(items,ys)):
        if t>a:
            q=P(t,a,.5); last=k==3
            card(L,(120,y-60,960,y+60),DK if last else CARD,AMBc if last else LN)
            L.text((540,y),txt,int(48*sc(q,.4,1.05)),AMBc if last else WH,stroke=3)
            if k<3 and t>a+0.7:
                z=E(t,a+0.7,0.4); arrow(L,540,y+68,540,y+68+64*z,AMBc,7,22)
def S2(L,t,t0=11.21):
    t=t-t0
    tit(L,"Biomassa seca",330,58)
    q=E(t,0.5,1.8); v=int(200*q)
    L.text((540,700),f"{v}",int(240*sc(P(t,0.3,.5),.4,1.05)),AMBc,stroke=6)
    L.text((540,880),"toneladas por hectare",44,WH,stroke=3)
    L.rrect((120,1000,960,1090),20,(20,50,30,255),LN,3)
    if q>.02: L.rrect((124,1004,124+int(832*q),1086),16,GRNc)
    if t>3.8:
        pill(L,540,1230,"biomassa total seca",40*sc(P(t,3.8)),(14,40,22,240),LN,WH)
    tag(L,"exemplo ilustrativo",395)
def S3(L,t,t0=18.33):
    t=t-t0
    tit(L,"Biomassa ≠ carbono",330,56)
    L.text((540,560),"massa seca = 100%",40,WH,stroke=3)
    x0,x1=120,960; w=x1-x0
    L.rrect((x0,620,x1,780),20,(20,50,30,255),LN,3)
    q=E(t,0.5,0.8)
    L.rrect((x0+4,624,x0+4+int((w-8)*q),776),16,(120,84,52,255))
    if t>2.0:
        z=E(t,2.0,0.8); cut=x0+int(w*0.47)
        L.rrect((x0+4,624,x0+4+int((cut-x0)*z),776),16,(46,125,50,255))
        L.line([(cut,600),(cut,800)],WH,6) if z>.95 else None
    if t>3.0:
        q=P(t,3.0); L.text((x0+200,900),"carbono",int(48*sc(q)),GRNc,stroke=3)
        L.text((x1-220,900),"o resto",int(48*sc(q)),TRKs,stroke=3)
    if t>3.8:
        pill(L,540,1080,"só uma fração é carbono",44*sc(P(t,3.8)),DK,AMBc,AMBc)
def S4(L,t,t0=23.69):
    t=t-t0
    tit(L,"Fração de carbono",330,56)
    L.text((540,470),"padrão do IPCC",42,WH,stroke=3)
    card(L,(120,560,960,900),CARD,LN)
    L.text((540,680),"FC =",int(80*sc(P(t,0.3,.5))),WH)
    if t>1.0:
        v=0.47*min(1,(t-1.0)/0.9)
        L.text((540,800),f"{v:.2f}".replace(".",","),int(170*sc(P(t,1.0,.5),.4,1.05)),AMBc,stroke=5)
    if t>2.3:
        x0,x1=120,960; L.rrect((x0,1000,x1,1090),20,(20,50,30,255),LN,3)
        z=E(t,2.3,0.8); L.rrect((x0+4,1004,x0+4+int((x1-x0)*0.47*z),1086),16,GRNc)
        L.text((540,1160),"47% da massa seca",40,WH,stroke=3) if z>.9 else None
def S5(L,t,t0=27.77):
    t=t-t0
    tit(L,"Carbono por hectare",330,54)
    card(L,(100,520,980,1080))
    L.text((540,610),"biomassa × FC",44,WH,stroke=3) if t>0.2 else None
    if t>0.8: L.text((540,720),"200 × 0,47",int(100*sc(P(t,0.8,.5),.4,1.05)),WH,stroke=4)
    if t>2.6:
        L.line([(240,800),(840,800)],AMBc,6)
        v=94*min(1,(t-2.9)/0.8) if t>2.9 else 0
        L.text((540,930),f"{int(round(v))} tC/ha",int(130*sc(P(t,2.9,.5),.4,1.05)),AMBc,stroke=5)
    if t>4.2: pill(L,540,1220,"toneladas de carbono por hectare",38*sc(P(t,4.2)),(14,40,22,240),LN,WH)
    tag(L,"exemplo ilustrativo",395)
def S6(L,t,t0=33.69):
    t=t-t0
    tit(L,"A atmosfera mede CO₂",330,52)
    q=P(t,0.3,.5)
    L.circ(540,720,int(110*sc(q,.2,1.05)),(70,75,85,255),WH,5); L.text((540,720),"C",90,WH)
    for dx in (-250,250):
        L.circ(540+dx,720,int(90*sc(q,.2,1.05)),(210,60,50,255),WH,5); L.text((540+dx,720),"O",76,WH)
    if t>1.3:
        L.text((540,900),"CO₂",int(110*sc(P(t,1.3,.5),.4,1.05)),AMBc,stroke=5)
    if t>2.1:
        pill(L,540,1060,"carbono + oxigênio",40*sc(P(t,2.1)),(14,40,22,240),LN,WH)
        xmark(L,540,520,0) if False else None
def S7(L,t,t0=36.97):
    t=t-t0
    tit(L,"De C para CO₂",330,56)
    q=P(t,0.4,.5)
    L.circ(300,640,int(90*sc(q,.2,1.05)),(70,75,85,255),WH,5); L.text((300,640),"C",76,WH)
    L.text((300,780),"massa 12",42,WH,stroke=3) if t>1.0 else None
    if t>1.8:
        q=P(t,1.8,.5); s=sc(q,.2,1.05)
        L.circ(760,640,int(90*s),(70,75,85,255),WH,5); L.text((760,640),"C",76,WH)
        for dx in (-150,150): L.circ(760+dx,640,int(60*s),(210,60,50,255),WH,4)
    if t>2.8: L.text((760,780),"massa 44",42,WH,stroke=3)
    if t>3.8:
        card(L,(120,900,960,1150),DK,AMBc)
        L.text((540,990),"CO₂ / C",int(50*sc(P(t,3.8,.5))),WH,stroke=3)
        if t>4.6: L.text((540,1080),"44 ÷ 12 ≈ 3,67",int(70*sc(P(t,4.6,.5),.4,1.05)),AMBc,stroke=4)
def S8(L,t,t0=43.45):
    t=t-t0
    tit(L,"Resultado em CO₂",330,56)
    L.text((540,540),"94 × 3,67",int(100*sc(P(t,0.3,.5),.4,1.05)),WH,stroke=4)
    L.text((140,700),"carbono",38,WH,anchor="lm",stroke=3) if t>1.2 else None
    if t>1.2:
        q=E(t,1.2,0.7); L.rrect((140,740,140+int(240*q)+4,830),16,GRNc,WH,3)
        if q>.9: L.text((400,785),"94 tC/ha",42,WH,anchor="lm",stroke=3)
    if t>3.2:
        L.text((140,920),"CO₂",38,WH,anchor="lm",stroke=3)
        q=E(t,3.2,1.2); L.rrect((140,960,140+int(800*q)+4,1050),16,AMBc,WH,3)
    if t>4.6:
        v=345*min(1,(t-4.6)/0.9); q=P(t,4.6)
        pill(L,540,1200,f"≈ {int(round(v))} tCO₂/ha",int(64*sc(q)),DK,AMBc,AMBc,padx=60)
    tag(L,"exemplo ilustrativo",395)
def S9(L,t,t0=51.05):
    t=t-t0
    tit(L,"0,47 é média, não regra",330,48)
    x0,x1,y=140,940,800
    L.line([(x0,y),(x1,y)],WH,6)
    cx=540; L.line([(cx,y-70),(cx,y+70)],AMBc,8); L.text((cx,y-110),"0,47",56,AMBc,stroke=4)
    if t>1.0:
        a=E(t,1.0,0.6); arrow(L,cx-30,y+40,cx-30-300*a,y+40,GRNc,8,26); arrow(L,cx+30,y+40,cx+30+300*a,y+40,GRNc,8,26)
    for k,(txt,x,yy) in enumerate([("espécie",300,1000),("tipo de floresta",740,1000),("parte da árvore",540,1130)]):
        a=2.0+k*0.9
        if t>a: pill(L,x,yy,txt,40*sc(P(t,a)),(14,40,22,240),LN,WH)
    L.text((540,560),"fração real varia",44,WH,stroke=3) if t>0.4 else None
def S10(L,t,t0=57.37):
    t=t-t0
    p=P(t,0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),AMBc,stroke=5)
    L.text((540,1180),"@sylv_solutions",52,WH,False,stroke=3)
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
FN=[S0,S1,S2,S3,S4,S5,S6,S7,S8,S9,S10]
SCx=[]
for i,f in enumerate(FN):
    a=BND[i]-(0.25 if i else 0); b=BND[i+1]+0.25
    SCx.append((f,a,b))
def wrapper(f,a0):
    def g(L,t): 
        try: return f(L,t,BND[FN.index(f)]) if f.__code__.co_argcount>2 else f(L,t)
        except TypeError: return f(L,t)
    return g
SC=[(wrapper(f,a),a,b) for f,a,b in SCx]
fs.TC=[BND[i] for i in (2,4,6,8,10)]; fs.MC=[BND[i] for i in (1,3,5,7,9)]
fs.ALL=sorted(BND[:-1]+[TOTAL]); fs.TOTAL=TOTAL
# subtitles
import re
SUBS=[]
Ls=json.load(open("/home/claude/sa/lines.json"))
for (a,b),s in zip(TT,Ls):
    ph=[p.strip() for p in re.split(r'(?<=[.,:?!])\s+',s) if p.strip()]
    tot=sum(len(p) for p in ph); c=a
    for p in ph:
        d=(b-a)*len(p)/tot; SUBS.append((c,c+d,p)); c+=d
fs.SUBS=SUBS; fs.SC=SC
if __name__=="__main__":
    m=sys.argv[1]
    if m=="frames":
        ts=[float(x) for x in sys.argv[2].split(",")]
        ims=[fs.frame_full(x).convert("RGB").resize((360,640)) for x in ts]
        sh=Image.new("RGB",(360*6,640*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*360,(i//6)*640))
        sh.save("/tmp/sa_sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(fs.frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
