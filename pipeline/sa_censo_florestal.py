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


# ---- simulação (ilustrativa): 60 árvores isoladas, amostra de 10 ----
_r=np.random.default_rng(11); NT=60
VOL=np.exp(_r.normal(0.2,0.9,NT)); TOT=VOL.sum(); ERRS=[]
for _ in range(5000):
    s_=_r.choice(NT,10,replace=False); ERRS.append((VOL[s_].mean()*NT-TOT)/TOT*100)
ERRS=np.array(ERRS); MAE=np.abs(ERRS).mean(); P90=np.percentile(np.abs(ERRS),90)
GREEN2=(46,125,50,255); DIM=(90,120,95,255)
def tree(L,x,y,s,col=GREEN2,tr=TRK):
    L.poly(trunk_pts(x,y,y-120*s,9*s),tr,TRKs,2); L.circ(x,y-135*s,38*s,col,(120,200,120,255),3)
def bottle(L,x,y,s,col):
    L.rrect((x-34*s,y-110*s,x+34*s,y+110*s),14*s,col,WH,3); L.rrect((x-14*s,y-190*s,x+14*s,y-100*s),6*s,col,WH,3)
    L.rrect((x-26*s,y-20*s,x+26*s,y+50*s),6*s,(240,235,220,255),None)
def S0(L,t,t0=0.0):
    tit(L,"Amostra ou todas?",330,58)
    if t<3.4:
        q=sc(P(t,0.3,.5),.2,1.05); bottle(L,400,820,2.0*q,(90,20,40,255))
        if t>1.0: 
            a=sc(P(t,1.0,.4),.2,1.05); L.poly([(700,640),(860,640),(830,780),(780,830),(780,950),(830,960),(830,985),(730,985),(730,960),(780,950)][:0] or [(690,650),(870,650),(840,800),(780,850),(780,960),(840,975),(840,1000),(720,1000),(720,975),(780,960),(780,850),(720,800)][:0] or [(690,650),(870,650),(820,830),(780,860),(780,960),(830,975),(830,1000),(730,1000),(730,975),(780,960),(780,860),(740,830)],(200,230,240,160),WH,4)
            L.poly([(705,700),(855,700),(820,830),(740,830)],(110,25,50,230))
        if t>2.0: pill(L,540,1300,"uma prova basta",44*sc(P(t,2.0)),DK,AMBc,AMBc)
    else:
        cols=[(90,20,40,255),(200,160,40,255),(150,60,120,255),(60,110,160,255),(190,90,50,255)]
        for k,c in enumerate(cols):
            a=3.5+k*0.25
            if t>a: bottle(L,170+k*185,860,1.15*sc(P(t,a,.4),.2,1.05),c)
        if t>5.0: L.text((540,1130),"?",int(150*sc(P(t,5.0,.5),.3,1.05)),AMBc,stroke=5)
        if t>5.6: pill(L,540,1300,"cada árvore, uma garrafa",40*sc(P(t,5.6)),DK,AMBc,AMBc)
GX0,GY0,GDX,GDY=125,560,62,62
def grid_pts(): return [(GX0+c*GDX,GY0+r*GDY) for r in range(9) for c in range(14)]
GP=grid_pts()
PAR=[(1,1,4,4),(8,0,11,3),(5,5,8,8)]  # col0,row0,col1,row1 (inclusive)
def inpar(c,r): return any(a<=c<=c2 and b<=r<=r2 for a,b,c2,r2 in PAR)
def S1(L,t,t0=0.0):
    tit(L,"Inventário por amostragem",330,50)
    tag(L,"floresta contínua",395)
    for k,(x,y) in enumerate(GP):
        c,r=k%14,k//14; a=0.15+k*0.012
        if t>a:
            sel=inpar(c,r) and t>2.6
            L.circ(x,y,int(24*sc(P(t,a,.3),.2,1.1)),AMBc if sel else (60,130,65,255),WH if sel else None,3)
    if t>2.2:
        for j,(a,b,c2,r2) in enumerate(PAR):
            if t>2.2+j*0.3: L.rrect((GX0+a*GDX-30,GY0+b*GDY-30,GX0+c2*GDX+30,GY0+r2*GDY+30),14,None,AMBc,5)
    if t>4.8: pill(L,540,1330,"mede parcelas, estima o resto",38*sc(P(t,4.8)),DK,AMBc,AMBc)
def S2(L,t,t0=0.0):
    tit(L,"Censo florestal",330,58)
    tag(L,"inventário 100%",395)
    n=0
    for k,(x,y) in enumerate(GP):
        a=0.4+k*0.035
        if t>a:
            n+=1; L.circ(x,y,int(24*sc(P(t,a,.3),.2,1.1)),AMBc,WH,3)
    pct=int(100*min(1,max(0,(t-0.4)/(126*0.035))))
    L.text((540,1210),f"{pct}%",int(110*sc(P(t,0.2,.4),.4,1.05)),WH,stroke=6)
    if t>4.6: pill(L,540,1340,"todas as árvores medidas",40*sc(P(t,4.6)),DK,AMBc,AMBc)
def S3(L,t,t0=0.0):
    tit(L,"Árvores isoladas",330,56)
    tag(L,"exemplo ilustrativo",395)
    L.rrect((60,1000,1020,1260),0,(70,130,60,255),None)
    L.line([(60,1000),(1020,1000)],(120,200,110,255),6)
    for k,(x,y,s) in enumerate([(170,1090,1.6),(390,1150,2.1),(560,1040,1.2),(760,1120,1.8),(930,1060,1.4)]):
        a=0.3+k*0.35
        if t>a: tree(L,x,y,s*sc(P(t,a,.45),.2,1.05))
    if t>2.5:
        L.rrect((330,620,810,1000),10,None,RED,6) if False else None
        dashed(L,300,600,840,600,AMBc,6); dashed(L,840,600,840,1000,AMBc,6); dashed(L,840,1000,300,1000,AMBc,6); dashed(L,300,1000,300,600,AMBc,6)
        L.text((570,560),"parcela?",40,AMBc,stroke=4)
    if t>3.4: xmark(L,570,790,int(70*sc(P(t,3.4,.4))),w=16)
    if t>4.0: pill(L,540,1370,"não representa o resto",38*sc(P(t,4.0)),DK,RED,WH)
def S4(L,t,t0=0.0):
    tit(L,"Termo de referência",330,52)
    tag(L,"IDAF-ES · corte de árvore isolada",395)
    L.rrect((80,450,1000,1260),24,(10,34,20,235),LN,3)
    items=["Censo florestal (100% dos indivíduos)","Numeração sequencial em campo","Coordenada de cada indivíduo"]
    for k,txt in enumerate(items):
        a=0.8+k*1.6
        if t>a:
            q=sc(P(t,a,.45),.4,1.05); y=600+k*210
            L.rrect((120,y-70,960,y+70),20,DK,AMBc,3)
            L.text((160,y),str(k+1),64,AMBc,anchor="lm",stroke=4)
            L.text((540,y),txt,int(36*q),WH,stroke=3)
            if t>a+0.4: checkm(L,905,y,22)
    if t>6.6: pill(L,540,1350,"exigência: inventário 100%",38*sc(P(t,6.6)),DK,AMBc,AMBc)
def S5(L,t,t0=0.0):
    tit(L,"Cada árvore identificada",330,50)
    tag(L,"valores ilustrativos",395)
    # cabeçalho
    cols=[(190,"nº"),(380,"GPS"),(600,"DAP (cm)"),(830,"altura (m)")]
    L.rrect((70,470,1010,1090),20,(10,34,20,235),LN,3)
    if t>0.3:
        for x,n in cols: L.text((x,520),n,34,AMBc,stroke=3)
        L.line([(90,555),(990,555)],LN,3)
    rows=[("1","52","18"),("2","47","15"),("3","63","21"),("4","41","14")]
    for k,(n,d,h) in enumerate(rows):
        a=0.9+k*0.9
        if t>a:
            q=sc(P(t,a,.4),.3,1.05); y=640+k*115
            L.text((190,y),n,int(44*q),WH,stroke=3); L.text((600,y),d,int(44*q),WH,stroke=3); L.text((830,y),h,int(44*q),WH,stroke=3)
            L.circ(380,y-8,int(16*q),RED,WH,3); L.poly([(380-12*q,y),(380+12*q,y),(380,y+30*q)],RED)
    if t>4.8: pill(L,540,1230,"número + ponto GPS por árvore",38*sc(P(t,4.8)),DK,AMBc,AMBc)
def S6(L,t,t0=0.0):
    tit(L,"Área pequena de floresta",330,50)
    tag(L,"exemplo ilustrativo",395)
    dap=[12,55,23,44,31,67,18,48,26,38,52,15,41,29,60,20,35,46,14,57]
    for k,d in enumerate(dap):
        c,r=k%5,k//5; x=190+c*175; y=560+r*150; a=0.2+k*0.1
        if t>a:
            keep=d>=40; flt=t>3.6
            col=AMBc if (keep and flt) else ((60,130,65,255) if not flt else DIM)
            rr=int((14+d*0.35)*sc(P(t,a,.35),.2,1.1)); L.circ(x,y,rr,col,WH if (keep and flt) else None,3)
            if t>1.8: L.text((x,y),str(d),int(26),WH if col!=DIM else (170,190,175,255),stroke=2)
    if t>3.0:
        a=E(t,3.0,0.6); y=1190; L.line([(110,y),(110+860*a,y)],AMBc,8)
        if a>.9: L.text((540,y+55),"DAP mínimo: 40 cm",40,AMBc,stroke=4)
    if t>5.2: pill(L,540,1330,"só as maiores entram",38*sc(P(t,5.2)),DK,AMBc,AMBc)
def S7(L,t,t0=0.0):
    tit(L,"Simulação",330,58)
    tag(L,"60 árvores · amostra de 10",395)
    rng_=np.random.default_rng(int(t*4)+100)
    pick=set(rng_.choice(NT,10,replace=False).tolist()) if t>1.5 else set()
    for k in range(NT):
        c,r=k%10,k//10; x=150+c*86; y=560+r*105; a=0.1+k*0.02
        if t>a:
            rr=int((10+14*math.sqrt(VOL[k]))*sc(P(t,a,.3),.2,1.1)); on=k in pick
            L.circ(x,y,rr,AMBc if on else (60,130,65,255),WH if on else None,3)
    n=int(5000*min(1,max(0,(t-1.5)/5.0)))
    if t>1.5:
        L.text((540,1230),f"repetição {n}",54,WH,stroke=4)
        if pick:
            est=sum(VOL[i] for i in pick)/10*NT; e=(est-TOT)/TOT*100
            L.text((540,1305),f"erro desta amostra: {e:+.0f}%".replace(".",","),44,AMBc if abs(e)>15 else WH,stroke=4)
def S8(L,t,t0=0.0):
    tit(L,"Erro da amostragem",330,54)
    tag(L,"5000 repetições · simulação",395)
    x0,x1,y1,y0=100,980,1120,560
    L.rrect((x0-40,y0-50,x1+40,y1+110),20,(10,34,20,235),LN,3)
    bins=np.linspace(-70,80,31); h,_=np.histogram(ERRS,bins); mx=h.max()
    for k in range(30):
        a=0.2+k*0.04
        if t>a:
            q=E(t,a,0.5); bx=x0+(x1-x0)*k/30; bw=(x1-x0)/30-3; hh=(y1-y0)*h[k]/mx*q
            mid=(bins[k]+bins[k+1])/2
            L.rrect((bx,y1-hh,bx+bw,y1),3,RED if abs(mid)>34 else (120,200,130,255),None)
    L.line([(x0,y1),(x1,y1)],WH,4)
    for v in (-50,0,50): L.text((x0+(x1-x0)*(v+70)/150,y1+40),f"{v}%",28,WH,stroke=2)
    if t>2.6: pill(L,300,1230,f"erro médio {MAE:.0f}%",40*sc(P(t,2.6)),DK,AMBc,AMBc)
    if t>3.6: pill(L,760,1230,f"1 em 10 acima de {P90:.0f}%",34*sc(P(t,3.6)),DK,RED,WH)
def S9(L,t,t0=0.0):
    tit(L,"Qual escolher?",330,56)
    def col(x,head,hc,lines,a):
        if t>a:
            q=sc(P(t,a,.5),.3,1.04)
            L.rrect((x-225*q,480,x+225*q,1100),24,(10,34,20,235),hc,5)
            L.text((x,550),head,int(44*q),hc,stroke=4)
            for i,ln in enumerate(lines):
                if t>a+0.5+i*0.5: L.text((x,660+i*105),ln,32,WH,stroke=3)
    col(290,"Amostragem",AMBc,["menos tempo e custo","tem erro de","amostragem"],0.2)
    col(790,"Censo",GRNc,["mais tempo e custo","sem erro de","amostragem"],0.7)
    if t>5.0: pill(L,540,1250,"poucas árvores, muita variação:",36*sc(P(t,5.0)),DK,AMBc,AMBc)
    if t>5.6: pill(L,540,1340,"meça todas",46*sc(P(t,5.6)),DK,AMBc,AMBc)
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
        d=(b-a)*len(p)/tot; SUBS.append((c,c+d,p.replace('D A P','DAP').replace('I D A F','IDAF').replace('G P S','GPS'))); c+=d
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

