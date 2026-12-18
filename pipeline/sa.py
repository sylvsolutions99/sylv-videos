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

# ---- simulação (ilustrativa) ----
rng=np.random.default_rng(7); NN=300
DD=np.clip(rng.gamma(9,2.0,NN)+5,8,60); HH=np.exp(3.3-6.0/DD)*np.exp(rng.normal(0,0.08,NN))
IDX=rng.choice(NN,20,replace=False); MSK=np.zeros(NN,bool); MSK[IDX]=True
B1,B0=np.polyfit(1/DD[MSK],np.log(HH[MSK]),1); HP=np.exp(B0+B1/DD)
PX0,PX1,PY0,PY1=170,930,640,1180
def PX(d): return PX0+(d-8)/(44-8)*(PX1-PX0)
def PY(h): return PY1-(h-10)/(30-10)*(PY1-PY0)
def axes(L,t,a=0.0,lab=True):
    q=E(t,a,0.5)
    L.rrect((PX0-50,PY0-40,PX1+30,PY1+110),20,(10,34,20,235),LN,3)
    L.line([(PX0,PY1),(PX0+(PX1-PX0)*q,PY1)],WH,5); L.line([(PX0,PY1),(PX0,PY1-(PY1-PY0)*q)],WH,5)
    if lab and q>.9:
        L.text((540,PY1+70),"DAP (cm)",34,WH,stroke=3); L.text((PX0+95,PY0-8),"altura (m)",32,WH,stroke=3)
        for d in (10,20,30,40): L.text((PX(d),PY1+28),str(d),28,(190,210,195,255),False,stroke=2)
def curve(L,u,col=AMBc,w=8):
    ds=np.linspace(10,40,40); pts=[(PX(d),PY(np.exp(B0+B1/d))) for d in ds[:max(2,int(40*u))]]
    if len(pts)>1: L.line(pts,col,w)
def S0(L,t,t0=0.0):
    tit(L,"Altura da floresta",330,58)
    for k,(x,hh) in enumerate([(220,380),(380,520),(540,640),(700,470),(860,350)]):
        q=E(t,0.2+k*0.25,0.6); yb=1250
        L.poly(trunk_pts(x,yb,yb-hh*q,38),TRK,TRKs,4)
        if q>.6:
            a=E(t,0.8+k*0.25,0.5); L.circ(x,yb-hh*q-30,int(95*a),(46,125,50,255),(120,200,120,255),4)
    if t>2.0:
        q=P(t,2.0,.5); x=540; s=sc(q,.2,1.05)
        L.line([(x-70,980),(x+120,520)],(200,160,110,255),int(14*s)); L.line([(x-10,1000),(x+180,540)],(200,160,110,255),int(14*s))
        for k in range(6): L.line([(x-55+k*30,935-k*95+95),(x+95+k*30,880-k*95+95)],(200,160,110,255),8) if False else None
    if t>2.7: xmark(L,600,770,int(130*sc(P(t,2.7,.4))),w=20)
    if t>3.3: pill(L,540,1370,"sem subir em todas",42*sc(P(t,3.3)),DK,AMBc,AMBc)
def S1(L,t,t0=0.0):
    tit(L,"DAP em todas as árvores",330,50)
    cx,yb=330,1300; q=E(t,0.2,0.6)
    L.poly(trunk_pts(cx,yb,yb-640*q,60),TRK,TRKs,5)
    yd=yb-300
    if t>1.2:
        a=E(t,1.2,0.5); L.line([(cx-120,yd),(cx-120+240*a,yd)],AMBc,10)
        L.line([(cx-120,yd-26),(cx-120,yd+26)],AMBc,8); L.line([(cx+120*a,yd-26),(cx+120*a,yd+26)],AMBc,8) if a>.9 else None
        L.text((cx-200,yd),"DAP",44,AMBc,stroke=4) if a>.9 else None
    if t>2.4:
        a=E(t,2.4,0.6); x=cx+170; L.line([(x,yb),(x,yb-300*a)],WH,6)
        L.line([(x-18,yb),(x+18,yb)],WH,6); L.line([(x-18,yb-300*a),(x+18,yb-300*a)],WH,6)
        if a>.9: L.text((x+30,yb-150),"1,30 m",44,WH,anchor="lm",stroke=4)
    for k,(txt,a) in enumerate([("DAP 18 cm",3.6),("DAP 24 cm",4.1),("DAP 31 cm",4.6)]):
        if t>a:
            q=P(t,a,.45); y=620+k*150; card(L,(640,y-55,1010,y+55)); L.text((825,y),txt,int(38*sc(q,.4,1.05)),WH,stroke=3)
            checkm(L,960,y,18) if t>a+.3 else None
    if t>5.0: pill(L,540,1400,"medido em todas",38*sc(P(t,5.0)),DK,AMBc,AMBc)
def S2(L,t,t0=0.0):
    tit(L,"Altura dá trabalho",330,56)
    x0,yb=260,1250; q=E(t,0.2,0.6)
    L.poly(trunk_pts(780,yb,yb-620*q,50),TRK,TRKs,5)
    if q>.6: L.circ(780,yb-650,int(100*E(t,.8,.5)),(46,125,50,255),(120,200,120,255),4)
    if t>1.0:
        a=E(t,1.0,0.5); L.circ(x0,yb-120,34,(235,200,160,255),WH,3); L.line([(x0,yb-85),(x0,yb)],WH,8)
        L.line([(x0,yb-120),(x0+(780-x0)*a,yb-120-(530)*a)],AMBc,6)
        dashed(L,x0,yb-120,780,yb-120,WH,4); dashed(L,780,yb-120,780,yb-120-530*a,WH,4) if a>.5 else None
    if t>2.0: L.text((330,700),"hipsômetro",42,AMBc,stroke=4)
    if t>3.2:
        for k in range(6):
            a=3.2+k*0.2; 
            if t>a: card(L,(60+k*160,1330,200+k*160,1410)) if False else None
        pill(L,540,1370,"1 árvore = 1 medição",42*sc(P(t,3.2)),DK,AMBc,AMBc)
def S3(L,t,t0=0.0):
    tit(L,"Medir só uma amostra",330,52)
    cols,rows=20,15; x0,y0,dx,dy=130,520,43,44
    n=0
    for r in range(rows):
        for c in range(cols):
            k=r*cols+c; a=0.2+k*0.004
            if t>a:
                col=(120,200,130,255)
                L.circ(x0+c*dx,y0+r*dy,13,col)
    sel=[ (int(i)) for i in np.linspace(7,293,20)]
    for j,k in enumerate(sel):
        a=2.0+j*0.12
        if t>a:
            r,c=divmod(k,cols); s=sc(P(t,a,.4),.4,1.3); L.circ(x0+c*dx,y0+r*dy,int(17*s),AMBc,WH,3)
    if t>4.3: pill(L,540,1260,"20 medidas de 300",46*sc(P(t,4.3)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
def S4(L,t,t0=0.0):
    tit(L,"Equação hipsométrica",330,52)
    axes(L,t,0.1)
    j=0
    for k in IDX:
        a=0.9+j*0.12; j+=1
        if t>a: L.circ(PX(DD[k]),PY(HH[k]),int(15*sc(P(t,a,.35),.3,1.2)),AMBc,WH,3)
    if t>3.6: pill(L,540,1365,"altura = f(DAP)",44*sc(P(t,3.6)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
def S5(L,t,t0=0.0):
    tit(L,"Modelo semilogarítmico",330,50)
    card(L,(90,420,990,560),DK,AMBc)
    L.text((540,490),"ln(h) = b₀ − b₁ · (1/DAP)",int(54*sc(P(t,0.3,.5),.4,1.05)),WH,stroke=3)
    axes(L,t,0.2,False)
    for k in IDX: L.circ(PX(DD[k]),PY(HH[k]),12,AMBc,WH,2)
    if t>1.5: curve(L,E(t,1.5,2.0),(255,255,255,255),8)
    if t>4.0: pill(L,540,1330,f"b₀ = {-B0:.2f}".replace("-","").replace(".",",")+f"   b₁ = {-B1:.2f}".replace(".",","),40*sc(P(t,4.0)),DK,AMBc,AMBc,padx=50) if False else pill(L,540,1365,"coeficientes ajustados nos 20 pares",36*sc(P(t,4.0)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395) if False else None
def S6(L,t,t0=0.0):
    tit(L,"DAP entra, altura sai",330,52)
    axes(L,t,0.0,False); curve(L,1.0,(255,255,255,255),6)
    for k in IDX: L.circ(PX(DD[k]),PY(HH[k]),12,AMBc,WH,2)
    un=[k for k in range(NN) if not MSK[k]][::4]
    for j,k in enumerate(un):
        a=0.6+j*0.08
        if t>a:
            u=E(t,a,0.45); x=PX(DD[k]); y0=PY1; y1=PY(HP[k]); L.circ(x,y0+(y1-y0)*u,7,(120,200,255,255),None)
    if t>5.0: pill(L,540,1365,"altura estimada das demais",40*sc(P(t,5.0)),DK,(120,200,255,255),WH)
    tag(L,"simulação ilustrativa",395)
def S7(L,t,t0=0.0):
    tit(L,"Erro da estimativa",330,54)
    x0,x1,y0,y1=170,920,640,1100
    L.rrect((x0-60,y0-40,x1+30,y1+90),20,(10,34,20,235),LN,3)
    L.line([(x0,y1),(x1,y1)],WH,4); L.line([(x0,y1),(x0,y0)],WH,4)
    def mx(h): return x0+(h-10)/(30-10)*(x1-x0)
    def my(h): return y1-(h-10)/(30-10)*(y1-y0)
    L.text((540,y1+55),"altura real (m)",30,WH,stroke=3); L.text((x0+40,y0-18),"estimada",28,WH,stroke=3)
    if t>0.3: dashed(L,mx(10),my(10),mx(30),my(30),AMBc,5,24)
    un=[k for k in range(NN) if not MSK[k]]
    m=int(len(un)*min(1,max(0,(t-0.6)/2.2)))
    for k in un[:m]: L.circ(mx(HH[k]),my(HP[k]),6,(120,200,255,200))
    if t>3.3:
        q=P(t,3.3); L.text((540,1275),"1,4 m",int(120*sc(q,.4,1.05)),AMBc,stroke=5)
    if t>4.2: pill(L,540,1395,"erro médio ≈ 7%",44*sc(P(t,4.2)),DK,AMBc,AMBc)
    tag(L,"280 árvores, simulação",395)
def S8(L,t,t0=0.0):
    tit(L,"Altura média",330,58)
    yb=1150; hmax=560
    for k,(lab,v,col,x) in enumerate([("estimada",20.9,(120,200,255,255),300),("real",20.2,GRNc,700)]):
        q=E(t,0.4+k*0.9,0.9); hh=hmax*(v/22)*q
        L.rrect((x-110,yb-hh,x+110,yb),16,col,WH,3)
        L.text((x,yb+50),lab,40,WH,stroke=3)
        if q>.95: L.text((x,yb-hh-45),f"{v:.1f} m".replace(".",","),int(56*sc(P(t,1.3+k*0.9,.4),.4,1.05)),AMBc,stroke=4)
    L.line([(130,yb),(950,yb)],WH,4)
    if t>3.8: pill(L,540,1330,"diferença de 0,7 m",42*sc(P(t,3.8)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
def S9(L,t,t0=0.0):
    tit(L,"Vale na faixa medida",330,52)
    axes(L,t,0.0,False)
    xa,xb=PX(11.3),PX(32.6)
    L.rrect((xa,PY0,xb,PY1),0,(46,125,50,70)) if t>0.6 else None
    for k in IDX: L.circ(PX(DD[k]),PY(HH[k]),12,AMBc,WH,2)
    curve(L,1.0,(255,255,255,255),6)
    if t>1.4: L.text(((xa+xb)/2,PY0+40),"faixa medida",34,GRNc,stroke=3)
    if t>2.6:
        a=E(t,2.6,0.8); ds=np.linspace(32.6,44,15)[:max(2,int(15*a))]
        L.line([(PX(d),PY(np.exp(B0+B1/d))) for d in ds],RED,8)
        L.line([(PX(d),PY(np.exp(B0+B1/d))) for d in np.linspace(11.3,8,4)],RED,8) if False else None
    if t>3.4: pill(L,540,1365,"fora dela, o erro cresce",42*sc(P(t,3.4)),DK,RED,WH)
    tag(L,"simulação ilustrativa",395)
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

