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


# ---- simulação ilustrativa: parcela 10x50 m, 30 árvores ----
_r=np.random.default_rng(13); DAPS=np.round(10+_r.gamma(1.6,7.5,30)).clip(10,90)
GG=np.pi*DAPS**2/4/1e4; GTOT=float(GG.sum()); ORD=np.argsort(-GG)
_p=np.random.default_rng(5); POS=[(float(_p.uniform(0.03,0.97)),float(_p.uniform(0.12,0.88))) for _ in range(30)]
WOOD=(150,104,66,255); WOODd=(110,74,44,255); PIZ=(240,170,60,255); PIZd=(200,110,40,255); PEP=(190,60,50,255)
def fmt(x,n=2): return f"{x:.{n}f}".replace(".",",")
def section(L,x,y,r,a=255):
    L.circ(x,y,int(r),(170,126,84,a),WH,4)
    for k in (0.72,0.45,0.2):
        L.circ(x,y,int(r*k),None,(120,82,50,a),3)
def pizza(L,x,y,r):
    L.circ(x,y,int(r),PIZ,PIZd,6)
    n=max(3,int(r/22))
    for k in range(n):
        ang=k*2.4; rr=r*0.55*((k%3)+1)/3+r*0.1
        L.circ(x+rr*math.cos(ang),y+rr*math.sin(ang),max(5,int(r*0.1)),PEP)
def S0(L,t,t0=0.0):
    tit(L,"Pizza de 40 cm x 20 cm",330,50)
    a=sc(P(t,0.3,.5),.2,1.05); pizza(L,300,900,110*a)
    b=sc(P(t,1.0,.6),.2,1.05); pizza(L,720,900,220*b)
    if t>1.6:
        q=E(t,1.6,0.4); L.text((300,1040),"20 cm",42,WH,stroke=4); L.text((720,1160),"40 cm",42,WH,stroke=4)
    if t>2.4:
        for k,(x,y) in enumerate([(640,830),(800,830),(640,970),(800,970)]):
            if t>2.4+k*0.3:
                s=sc(P(t,2.4+k*0.3,.35),.2,1.1); L.circ(x,y,int(62*s),None,WH,5)
    if t>4.0: pill(L,540,1330,"área x 4, não x 2",44*sc(P(t,4.0)),DK,AMBc,AMBc)
def S1(L,t,t0=0.0):
    tit(L,"Dobrou o DAP",330,56)
    a=sc(P(t,0.2,.5),.2,1.05); section(L,290,880,90*a)
    b=sc(P(t,0.8,.6),.2,1.05); section(L,740,880,180*b)
    if t>1.3:
        u=E(t,1.3,0.5); L.line([(200,1060),(200+180*u,1060)],AMBc,8); L.line([(560,1110),(560+360*u,1110)],AMBc,8)
        if u>.9: L.text((290,1100),"DAP 20",40,AMBc,stroke=4); L.text((740,1160),"DAP 40",40,AMBc,stroke=4)
    if t>2.6: arrow(L,380,700,560,700,AMBc,8) if False else None
    if t>2.8:
        q=sc(P(t,2.8,.5),.3,1.1); L.text((290,600),"1 x",int(70*q),WH,stroke=5); L.text((740,560),"4 x",int(110*q),AMBc,stroke=5)
    if t>4.2: pill(L,540,1330,"DAP x 2 = área x 4",44*sc(P(t,4.2)),DK,AMBc,AMBc)
def S2(L,t,t0=0.0):
    tit(L,"Área basal (g)",330,56)
    cx,yb=220,1380; q=E(t,0.2,0.6)
    L.poly(trunk_pts(cx,yb,yb-900*q+0,52),TRK,TRKs,5)
    yd=yb-390
    if t>0.8:
        a=E(t,0.8,0.5); x=cx+120; L.line([(x,yb),(x,yb-390*a)],WH,6); L.line([(x-16,yb),(x+16,yb)],WH,6); L.line([(x-16,yb-390*a),(x+16,yb-390*a)],WH,6)
        if a>.9: L.text((x+20,yb-195),"1,30 m",38,WH,anchor="lm",stroke=4)
    if t>1.4:
        a=E(t,1.4,0.4); L.line([(cx-52,yd),(cx+52*a,yd)],AMBc,9)
    if t>2.0:
        card(L,(420,520,1020,760),DK,AMBc); L.text((720,640),"g = π · DAP² / 4",int(54*sc(P(t,2.0,.5),.4,1.05)),WH,stroke=4)
    if t>3.6: section(L,560,960,int(90*sc(P(t,3.6,.5),.2,1.05))); 
    if t>4.2: L.text((830,930),"seção",42,WH,stroke=4); L.text((830,990),"do tronco",42,WH,stroke=4)
    if t>5.4: pill(L,720,1230,"em m², DAP em metros",34*sc(P(t,5.4)),DK,AMBc,AMBc)
def S3(L,t,t0=0.0):
    tit(L,"Área basal por árvore",330,50)
    yb=1180; H0=520; sc_=H0/0.13
    L.line([(120,yb),(960,yb)],WH,4)
    for k,(lab,d,g,x,dl) in enumerate([("DAP 20 cm",20,0.0314,330,0.4),("DAP 40 cm",40,0.1257,720,1.6)]):
        q=E(t,dl,0.8); hh=g*sc_*q
        L.rrect((x-100,yb-hh,x+100,yb),12,(76,175,80,255) if k==0 else AMBc,WH,4)
        L.text((x,yb+50),lab,38,WH,stroke=3)
        if q>.95: L.text((x,yb-hh-40),fmt(g,2)+" m²",int(52*sc(P(t,dl+0.8,.4),.4,1.05)),AMBc if k==0 else WH,stroke=4)
    if t>4.6: pill(L,540,1330,"4 x maior",44*sc(P(t,4.6)),DK,AMBc,AMBc)
def S4(L,t,t0=0.0):
    tit(L,"Quantas de 20 cm?",330,52)
    R=int(150*sc(P(t,0.3,.6),.2,1.05)); section(L,760,860,R)
    for k in range(9):
        a=1.0+k*0.25
        if t>a:
            r_,c_=divmod(k,3); s=sc(P(t,a,.35),.2,1.1); section(L,170+c_*125,700+r_*125,int(50*s))
    if t>3.4: L.text((300,1000),"9 x 20 cm",44,WH,stroke=4); L.text((760,1060),"1 x 60 cm",44,WH,stroke=4)
    if t>3.9: pill(L,540,1330,"9 x 0,031 = 0,28 m²",42*sc(P(t,3.9)),DK,AMBc,AMBc)
def strip(L,y0,alpha=255):
    L.rrect((90,y0,990,y0+180),10,(20,60,32,255),LN,4)
def S5(L,t,t0=0.0):
    tit(L,"Da árvore ao hectare",330,52)
    u=sc(P(t,0.2,.5),.2,1.05); strip(L,520)
    for k in range(30):
        a=0.5+k*0.04
        if t>a:
            x=90+POS[k][0]*900; y=520+POS[k][1]*180; L.circ(x,y,int(DAPS[k]*0.45),(170,126,84,255),WH,2)
    if t>2.0:
        card(L,(70,760,1010,1000),DK,AMBc); L.text((540,880),"G = soma(g) ÷ área (ha)",int(50*sc(P(t,2.0,.5),.4,1.05)),WH,stroke=4)
    if t>3.2: L.text((540,1100),"soma(g) = soma das áreas basais",38,(190,210,195,255),False,stroke=3)
    if t>4.0: pill(L,540,1260,"resultado em m²/ha",44*sc(P(t,4.0)),DK,AMBc,AMBc)
def S6(L,t,t0=0.0):
    tit(L,"Parcela de 10 x 50 m",330,52)
    strip(L,470)
    for k in range(30):
        a=0.4+k*0.12
        if t>a:
            s=sc(P(t,a,.3),.2,1.15); x=90+POS[k][0]*900; y=470+POS[k][1]*180; L.circ(x,y,int(DAPS[k]*0.45*s),(170,126,84,255),WH,2)
    if t>3.6:
        L.text((540,720),"30 árvores · 0,05 ha · DAP 12 a 45 cm",36,WH,stroke=4)
    # histograma
    bins=[("10–20",15),("20–30",8),("30–40",4),("40–50",3)]; yb=1250; x0=170
    if t>4.2:
        L.line([(110,yb),(960,yb)],WH,4)
        for k,(lab,n) in enumerate(bins):
            a=4.4+k*0.35
            if t>a:
                q=E(t,a,0.5); hh=n*26*q; x=x0+k*200
                L.rrect((x-60,yb-hh,x+60,yb),8,(76,175,80,255),WH,3)
                L.text((x,yb+40),lab,30,WH,stroke=3)
                if q>.9: L.text((x,yb-hh-30),str(n),38,AMBc,stroke=3)
        L.text((540,800),"nº de árvores por classe de DAP (cm)",30,(190,210,195,255),False,stroke=3) if False else None
    tag(L,"simulação ilustrativa",395)
def S7(L,t,t0=0.0):
    tit(L,"Área basal da parcela",330,52)
    strip(L,470)
    for k in range(30): L.circ(90+POS[k][0]*900,470+POS[k][1]*180,int(DAPS[k]*0.45),(170,126,84,255),WH,2)
    v=min(1.0,max(0.0,(t-0.5)/1.8))
    if t>0.5: L.text((540,800),f"g total = {fmt(GTOT*v)} m²",int(70*sc(P(t,0.5,.4),.4,1.05)),WH,stroke=5)
    if t>2.6: L.text((540,930),f"÷ 0,05 ha",56,AMBc,stroke=4)
    if t>3.4:
        q=sc(P(t,3.4,.5),.3,1.1); L.text((540,1090),"≈ 30 m²/ha",int(100*q),AMBc,stroke=6)
        L.text((540,1190),"(29,5 m²/ha)",38,(190,210,195,255),False,stroke=3)
    tag(L,"simulação ilustrativa",395)
def S8(L,t,t0=0.0):
    tit(L,"Quem pesa na área basal",330,50)
    yb=860; x0=95; w=27
    L.line([(80,yb),(1000,yb)],WH,3)
    gm=GG.max()
    for j,k in enumerate(ORD):
        a=0.2+j*0.05
        if t>a:
            q=E(t,a,0.4); hh=GG[k]/gm*340*q; x=x0+j*w
            L.rrect((x-10,yb-hh,x+10,yb),3,AMBc if j<5 else (76,175,80,255),None,0)
    L.text((540,900),"30 árvores, da maior para a menor",30,(190,210,195,255),False,stroke=3) if t>1.8 else None
    for k,(lab,pc,dl,y) in enumerate([("árvores",5/30,2.4,1040),("área basal",float(GG[ORD[:5]].sum()/GTOT),3.6,1200)]):
        if t>dl:
            q=E(t,dl,0.6); L.rrect((80,y,1000,y+70),10,(40,70,48,255),WH,3); L.rrect((80,y,80+920*pc*q,y+70),10,AMBc,None,0)
            L.text((540,y-30),lab,32,WH,stroke=3)
            if q>.95: L.text((80+920*pc+60,y+35),f"{round(pc*100)}%",44,WH,stroke=4) 
    tag(L,"5 maiores, simulação",395)
def S9(L,t,t0=0.0):
    tit(L,"Do DAP ao volume",330,54)
    card(L,(90,450,990,640),DK,AMBc); L.text((540,545),"V ≈ g · h · f",int(78*sc(P(t,0.3,.5),.4,1.05)),WH,stroke=5)
    q=E(t,1.2,0.8)
    L.poly(trunk_pts(300,1250,1250-480*q,70),TRK,TRKs,5)
    if t>2.2: L.line([(430,1250),(430,770)],WH,5); L.line([(412,1250),(448,1250)],WH,5); L.line([(412,770),(448,770)],WH,5); L.text((470,1010),"h",54,AMBc,stroke=4,anchor="lm")
    if t>3.0: section(L,300,1300,0) if False else None
    for k,(sym,txt,a) in enumerate([("g","área basal",3.4),("h","altura",5.0),("f","fator de forma",6.6)]):
        if t>a:
            s=sc(P(t,a,.4),.3,1.05); y=760+k*150; card(L,(560,y-55,1010,y+55)); L.text((620,y),sym,int(54*s),AMBc,stroke=4); L.text((800,y),txt,int(36*s),WH,stroke=3)
    if t>8.0: pill(L,540,1370,"simulação ilustrativa",36*sc(P(t,8.0)),DK,AMBc,AMBc)
def S10(L,t,t0=0.0):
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
        try: return f(L,t-BND[FN.index(f)],0.0)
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

