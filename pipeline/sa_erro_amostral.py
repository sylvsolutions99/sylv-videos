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

# ---- simulação ilustrativa: parcelas lognormais, CV 40% ----
from scipy import stats
rngv=np.random.default_rng(11)
_s2=np.log(1+0.4**2); POP=rngv.lognormal(np.log(100)-_s2/2,np.sqrt(_s2),20000)
def errsim(n,R=1500):
    r=np.random.default_rng(5+n); es=[]
    for _ in range(R):
        x=r.choice(POP,n,replace=False); es.append(stats.t.ppf(.975,n-1)*x.std(ddof=1)/x.mean()/np.sqrt(n)*100)
    return float(np.mean(es))
NS=[8,16,24,32,48,64,96,128]; ES={n:errsim(n) for n in NS}
def need_n(cv,E=10.0):
    n=30
    for _ in range(30): n=(stats.t.ppf(.975,max(2,n-1))*cv/E)**2
    return int(round(n))
print({k:round(v,1) for k,v in ES.items()}, {cv:need_n(cv) for cv in (25,40,60)})
SOUP=(214,128,52,255)
def S0(L,t,t0=0.0):
    tit(L,"Provar a sopa",330,58)
    q=E(t,0.2,0.6)
    L.rrect((300,800,780,1130),70,(78,86,92,255),WH,5)
    L.rrect((250,820,300,880),20,(78,86,92,255),WH,4); L.rrect((780,820,830,880),20,(78,86,92,255),WH,4)
    L.ell(540,800,240,46,0,SOUP,WH,5)
    for k in range(4):
        x=420+k*80; ph=t*2+k
        L.line([(x+math.sin(ph+j*0.7)*14,740-j*34) for j in range(6)],(230,235,240,int(150*q)),8)
    a=E(t,1.0,1.0)
    sx=900-300*a; sy=450+330*a
    L.line([(sx+130,sy-200),(sx,sy)],(205,160,110,255),16); L.ell(sx,sy+8,38,24,0.5,(205,160,110,255),WH,4)
    if t>2.0: pill(L,540,1260,"uma colher basta",46*sc(P(t,2.0)),DK,AMBc,AMBc)
    if t>3.0: L.text((540,1340),"a colher = a amostra",36,WH,stroke=3)
def S1(L,t,t0=0.0):
    tit(L,"Parcelas estimam a floresta",330,50)
    cols,rows=14,6; x0,y0,dx,dy=95,470,66,62
    for r in range(rows):
        for c in range(cols):
            k=r*cols+c
            if t>0.1+k*0.006: L.circ(x0+c*dx,y0+r*dy,22,(46,125,50,255),(120,200,120,255),3)
    rr=np.random.default_rng(3); pos=[(1,2),(4,9),(2,6),(5,1),(0,11),(3,4),(5,12),(1,8)]
    for j,(r,c) in enumerate(pos):
        a=1.3+j*0.35
        if t>a:
            s=sc(P(t,a,.4),.3,1.2); cx,cy=x0+c*dx,y0+r*dy
            L.rrect((cx-34*s,cy-34*s,cx+34*s,cy+34*s),8,(255,193,7,70),AMBc,6)
    if t>4.0:
        for k in range(3): arrow(L,540,900+k*0,540,990,AMBc,10,34) if k==0 else None
    if t>4.2:
        q=P(t,4.2); card(L,(160,1010,920,1230)); L.text((540,1075),"volume estimado da floresta",int(42*sc(q,.4,1.05)),WH,stroke=3)
        L.text((540,1160),"média ± erro",int(64*sc(q,.4,1.05)),AMBc,stroke=4)
def S2(L,t,t0=0.0):
    tit(L,"Erro de amostragem",330,56)
    q=P(t,0.3,.6); card(L,(70,470,1010,720),DK,AMBc)
    L.text((540,595),"E = t · s / √n",int(112*sc(q,.4,1.05)),WH,stroke=5)
    items=[("t","valor de t de Student",2.6),("s","desvio padrão entre parcelas",3.9),("n","número de parcelas",5.4)]
    for k,(sym,lab,a) in enumerate(items):
        if t>a:
            qq=P(t,a,.45); y=830+k*150; card(L,(90,y-60,990,y+60))
            L.text((190,y),sym,int(80*sc(qq,.4,1.05)),AMBc,stroke=4); L.text((600,y),lab,int(40*sc(qq,.5,1.05)),WH,stroke=3)
def S3(L,t,t0=0.0):
    tit(L,"Em percentual",330,58)
    q=P(t,0.3,.6); card(L,(70,470,1010,720),DK,AMBc)
    L.text((540,595),"E% = t · CV / √n",int(104*sc(q,.4,1.05)),WH,stroke=5)
    if t>2.2:
        qq=P(t,2.2,.5); card(L,(90,810,990,980)); L.text((540,895),"CV = desvio padrão / média",int(46*sc(qq,.5,1.05)),WH,stroke=3)
    if t>3.8: pill(L,540,1110,"CV: variação relativa entre parcelas",36*sc(P(t,3.8)),DK,AMBc,WH)
    if t>5.0: L.text((540,1230),"menos parcelas, mais erro",40*sc(P(t,5.0),.5,1.05),(255,200,120,255),stroke=3)
    if t>5.0 and False: pass
def S4(L,t,t0=0.0):
    tit(L,"CV de 40%",330,64)
    x0,x1,y1,y0=140,940,1100,600
    L.rrect((x0-50,y0-60,x1+40,y1+110),20,(10,34,20,235),LN,3)
    h,ed=np.histogram(POP[:3000],bins=16,range=(20,260)); h=h/h.max()
    bw=(x1-x0)/16
    for i,v in enumerate(h):
        a=0.3+i*0.12; q=E(t,a,0.5)
        L.rrect((x0+i*bw+3,y1-(y1-y0)*v*q,x0+(i+1)*bw-3,y1),4,(120,200,130,255),WH,2)
    L.line([(x0,y1),(x1,y1)],WH,4)
    mx=x0+(100-20)/240*(x1-x0)
    if t>2.6:
        a=E(t,2.6,0.5); dashed(L,mx,y0-20,mx,y1,AMBc,6,20)
        L.text((mx,y0-45),"média",34,AMBc,stroke=3)
    L.text((540,y1+55),"volume por parcela (m³/ha, ilustrativo)",30,(190,210,195,255),False,stroke=3)
    if t>3.2: pill(L,540,1280,"CV = 40%",50*sc(P(t,3.2)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
CX0,CX1,CY0,CY1=150,930,620,1120
def bars(L,t,vals,labs,a0,mx=24.0,cols=None,fsz=44):
    n=len(vals); w=(CX1-CX0)/n
    L.rrect((CX0-60,CY0-80,CX1+40,CY1+130),20,(10,34,20,235),LN,3)
    L.line([(CX0,CY1),(CX1,CY1)],WH,4)
    for i,(v,lb) in enumerate(zip(vals,labs)):
        a=a0+i*0.9; q=E(t,a,0.8); hh=(CY1-CY0)*v/mx*q; x=CX0+w*(i+0.5)
        col=(cols[i] if cols else AMBc)
        L.rrect((x-w*0.3,CY1-hh,x+w*0.3,CY1),10,col,WH,3)
        L.text((x,CY1+50),lb,36,WH,stroke=3)
        if q>.9: L.text((x,CY1-hh-40),f"{v:.0f}%",int(54*sc(P(t,a+0.8,.4),.4,1.05)),AMBc,stroke=4)
def S5(L,t,t0=0.0):
    tit(L,"16 parcelas",330,64)
    # dots of 16 parcelas
    for k in range(16):
        r,c=divmod(k,8)
        if t>0.2+k*0.05: L.rrect((190+c*100-30,445+r*60-22,190+c*100+30,445+r*60+22),6,(255,193,7,255),WH,2)
    bars(L,t,[ES[16]],["n = 16"],1.2,24)
    if t>2.8: pill(L,540,1330,"erro médio ≈ 20%",46*sc(P(t,2.8)),DK,AMBc,AMBc)
    tag(L,"simulação: 1.500 sorteios",395)
def S6(L,t,t0=0.0):
    tit(L,"Dobrei: 32 parcelas",330,56)
    bars(L,t,[ES[16],ES[32]],["n = 16","n = 32"],0.3,24)
    if t>3.0:
        a=E(t,3.0,0.5); x=CX0+(CX1-CX0)*0.75; yh=CY1-(CY1-CY0)*(ES[16]/2)/24
        dashed(L,CX0+30,yh,CX1-10,yh,RED,6,22); pill(L,540,yh,"pela metade seria 10%",30,DK,RED,WH,padx=24)
    if t>3.9: pill(L,540,1330,"não caiu pela metade",44*sc(P(t,3.9)),DK,RED,WH)
    tag(L,"simulação ilustrativa",395)
def S7(L,t,t0=0.0):
    tit(L,"Metade do erro: 4× parcelas",330,48)
    bars(L,t,[ES[16],ES[32],ES[64]],["n = 16","n = 32","n = 64"],0.3,24)
    if t>3.2:
        q=P(t,3.2,.5); L.text((820,560),"×4",int(110*sc(q,.4,1.05)),AMBc,stroke=5)
        arrow(L,300,540,730,540,AMBc,10,36)
    if t>4.8: pill(L,540,1330,"64 parcelas = erro ≈ 10%",44*sc(P(t,4.8)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
def S8(L,t,t0=0.0):
    tit(L,"Raiz de n",330,64)
    x0,x1,y0,y1=170,920,600,1100
    L.rrect((x0-70,y0-70,x1+40,y1+120),20,(10,34,20,235),LN,3)
    L.line([(x0,y1),(x1,y1)],WH,4); L.line([(x0,y1),(x0,y0)],WH,4)
    def mx(n): return x0+(n-0)/(128)*(x1-x0)
    def my(e): return y1-e/34*(y1-y0)
    pts=[(mx(n),my(40*stats.t.ppf(.975,n-1)/np.sqrt(n))) for n in range(6,129,2)]
    u=E(t,0.4,2.2); m=max(2,int(len(pts)*u)); L.line(pts[:m],WH,8)
    for i,n in enumerate((16,32,64,128)):
        a=2.7+i*0.5
        if t>a:
            L.circ(mx(n),my(ES[n]),int(16*sc(P(t,a,.35),.3,1.2)),AMBc,WH,3); L.text((mx(n),y1+40),str(n),30,WH,stroke=3)
    L.text((540,y1+90),"número de parcelas (n)",30,(190,210,195,255),False,stroke=3); L.text((x0+100,y0-30),"erro (%)",30,WH,stroke=3)
    if t>4.6: pill(L,540,1340,"cada parcela ajuda menos",44*sc(P(t,4.6)),DK,AMBc,AMBc)
    tag(L,"simulação ilustrativa",395)
def S9(L,t,t0=0.0):
    tit(L,"Planeje antes do campo",330,50)
    vals=[(25,need_n(25)),(40,need_n(40)),(60,need_n(60))]
    L.rrect((CX0-60,470,CX1+40,1180),20,(10,34,20,235),LN,3)
    L.text((540,540),"parcelas para erro de 10%",38,WH,stroke=3)
    mxn=max(v[1] for v in vals)
    for i,(cv,n) in enumerate(vals):
        a=0.5+i*0.9; q=E(t,a,0.8); y=650+i*150
        L.text((250,y),f"CV {cv}%",44,AMBc,stroke=4)
        L.rrect((380,y-40,380+(440)*n/mxn*q,y+40),12,(120,200,130,255),WH,3)
        if q>.9: L.text((380+440*n/mxn+10,y),f"{n}",int(50*sc(P(t,a+0.8,.4),.4,1.05)),WH,anchor="lm",stroke=4)
    if t>3.6: pill(L,540,1280,"mais variação, mais parcelas",42*sc(P(t,3.6)),DK,AMBc,AMBc)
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

