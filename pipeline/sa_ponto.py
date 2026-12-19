import sys,os,json,math,re
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np, cv2
TM=json.load(open("/home/claude/sa2/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
AMBc=(255,193,7,255); WH=(255,255,255,255); CARD=(10,34,20,235); LN=(120,200,130,255); DK=(60,40,0,240)
REDc=(235,72,62,255); GRNc=(76,175,80,255); SOFT=(190,210,195,255)
def sc(p,lo=.4,hi=1.1): return max(lo,min(hi,p))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def tit(L,txt,y=335,fsz=54,col=AMBc): L.text((540,y),txt,fsz,col,stroke=4)
def tag(L,txt,y=395): L.text((540,y),txt,30,SOFT,False,stroke=3)
def card(L,box,fill=CARD,ln=LN): L.rrect(box,24,fill,ln,3)
def dcirc(L,x,y,r,col,w=5,n=40,ph=0.0):
    for k in range(0,n,2):
        a0=ph+k*2*math.pi/n; a1=ph+(k+1)*2*math.pi/n
        L.line([(x+r*math.cos(a0+j*(a1-a0)/4),y+r*math.sin(a0+j*(a1-a0)/4)) for j in range(5)],col,w)

# ---------------- mapa (espaço do mapa 0..2000) ----------------
WIN=(50,385,1030,1455); CY0=920
P13=(700,1250); P14=(1150,900); P15=(1500,600)
rng=np.random.default_rng(21)
def seg(a,b,n,wob=18,seed=0):
    r=np.random.default_rng(seed); out=[]
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy); nx,ny=-dy/d,dx/d
    for k in range(n):
        u=k/n; w=wob*math.sin(u*9+seed)*math.sin(math.pi*u)
        out.append((a[0]+dx*u+nx*w+r.normal(0,3),a[1]+dy*u+ny*w+r.normal(0,3)))
    return out
def cluster(c,n,sig,seed,start):
    r=np.random.default_rng(seed); x=np.array(start,float); out=[]
    for _ in range(n):
        x=x+0.30*(np.array(c)-x)+r.normal(0,sig*0.55,2); out.append((float(x[0]),float(x[1])))
    return out
TRK=[]
TRK+=seg((420,1690),(640,1290),40,22,1)
C13=cluster(P13,26,16,3,TRK[-1]); TRK+=C13
TRK+=seg(TRK[-1],(1000,990),40,26,2)
C14=cluster(P14,240,30,5,TRK[-1]); i14=(len(TRK),len(TRK)+len(C14)); TRK+=C14
TRK+=seg(TRK[-1],(1440,650),40,24,4)
C15=cluster(P15,26,16,7,TRK[-1]); TRK+=C15
TRK+=seg(TRK[-1],(1780,880),30,20,6)+seg((1780,880),(1850,1300),30,20,8)+seg((1850,1300),(1800,1640),30,20,9)
NT=len(TRK)
CEN14=(float(np.mean([p[0] for p in C14])),float(np.mean([p[1] for p in C14])))
FOREST=[];_r=np.random.default_rng(4)
while len(FOREST)<1100:
    x,y=_r.uniform(60,1940),_r.uniform(60,1520)
    if (x-380)**2*0+abs(x-(250+0.35*y))<70: continue
    FOREST.append((x,y,_r.uniform(9,17),_r.integers(0,3)))
RIVER=[(250,60),(380,500),(300,900),(450,1300),(380,1700),(500,2000)]
ROAD=[(0,1750),(500,1700),(1000,1640),(1500,1680),(2000,1600)]
class mclip:
    def __init__(s,L,r=24): s.L=L; s.r=r
    def __enter__(s):
        c=s.L.c; c.save(); x0,y0,x1,y1=WIN; r=s.r
        c.new_path(); c.arc(x1-r,y0+r,r,-1.5708,0); c.arc(x1-r,y1-r,r,0,1.5708); c.arc(x0+r,y1-r,r,1.5708,3.1416); c.arc(x0+r,y0+r,r,3.1416,4.7124); c.close_path(); c.clip(); c.new_path()
    def __exit__(s,*a): s.L.c.restore()
def TM_(z,cx,cy): return lambda x,y:(540+(x-cx)*z,CY0+(y-cy)*z)
def base(L,z,cx,cy):
    T=TM_(z,cx,cy)
    L.rrect(WIN,24,(22,50,30,255),None)
    with mclip(L):
        L.rrect((0,0,W,H),0,(22,50,30,255))
        for k in range(8):
            R=180+k*140; pts=[]
            for j in range(61):
                a=j*2*math.pi/60; rr=R*(1+0.14*math.sin(3*a+1.2)+0.09*math.sin(5*a+k))
                pts.append(T(1250+rr*math.cos(a),800+rr*math.sin(a)*0.8))
            L.line(pts,(46,92,58,255),max(2,2.2*z**0.5))
        for g in range(0,2001,250):
            a=T(g,0);b=T(g,2000); L.line([a,b],(60,110,70,70),1.5)
            a=T(0,g);b=T(2000,g); L.line([a,b],(60,110,70,70),1.5)
        L.line([T(*p) for p in RIVER],(70,140,200,255),max(6,46*z))
        for (x,y,r,k) in FOREST:
            sx,sy=T(x,y)
            if WIN[0]-60<sx<WIN[2]+60 and WIN[1]-60<sy<WIN[3]+60:
                col=[(34,96,46,230),(42,110,52,230),(28,82,40,230)][k]
                L.circ(sx,sy,max(2.5,r*z*0.9),col)
        L.rrect(T(0,1560)+T(2000,2200),0,(70,92,52,200),None)
        rd=[T(*p) for p in ROAD]; L.line(rd,(206,170,120,255),max(8,56*z)); L.line(rd,(236,205,150,255),max(2,4*z),)
def trackline(L,z,cx,cy,frac,wd=6,alpha=255):
    T=TM_(z,cx,cy); m=max(2,int(NT*clamp(frac)))
    pts=[T(*p) for p in TRK[:m]]
    L.line(pts,(255,193,7,alpha),wd)
    if m<NT: L.circ(pts[-1][0],pts[-1][1],14,AMBc,WH,3)
    return pts[-1]
def pin(L,x,y,txt,s=1.0,col=GRNc):
    L.poly([(x,y),(x-16*s,y-34*s),(x+16*s,y-34*s)],col)
    L.circ(x,y-44*s,22*s,col,WH,3)
    L.text((x,y-44*s),txt,max(14,int(22*s)),WH,stroke=2)
def frame_win(L): L.rrect(WIN,24,None,LN,4)

# ---------------- cenas ----------------
def S0(L,t):
    tit(L,"Parcela sem ponto",340,60)
    qb=P(t,0.0,.45); w=int(300*qb)
    if w>20: L.rrect((540-w,215,540+w,285),35,(255,193,7,255),WH,3); L.text((540,250),"DICA DE CAMPO",int(40*sc(qb,.4,1.05)),DK,stroke=0)
    q=P(t,0.2,.6); card(L,(90,470,990,1180),CARD,LN)
    L.text((260,545),"Parcela",38,SOFT,stroke=3); L.text((760,545),"Ponto GPS",38,SOFT,stroke=3)
    L.line([(110,590),(970,590)],LN,3)
    rows=[("P12",True),("P13",True),("P14",False),("P15",True)]
    for k,(nm,ok) in enumerate(rows):
        y=680+k*125; a=0.5+k*0.35; qq=P(t,a,.4)
        if t<a: continue
        if nm=="P14":
            pulse=0.5+0.5*math.sin(t*9) if t>2.0 else 0
            L.rrect((100,y-52,980,y+52),16,(200,40,40,int(90+110*pulse)) if t>2.0 else (60,40,40,200),REDc,4)
        L.text((260,y),nm,int(60*sc(qq,.4,1.05)),WH,stroke=3)
        if ok: checkm(L,760,y,28*sc(qq,.3,1.1))
        else:
            if t>1.6: L.text((760,y),"sem ponto",int(44*sc(P(t,1.6,.4),.4,1.05)),(255,170,160,255),stroke=3)
    if t>3.7:
        q=P(t,3.7,.5); L.text((540,1290),"E agora?",int(110*sc(q,.3,1.1)),AMBc,stroke=6)
def S1(L,t):
    tit(L,"O GPS guarda o track",340,54)
    frac=E(t,0.3,4.9); i=int(NT*frac); i=min(max(i,1),NT-1); tip=TRK[i]
    cx=clamp(tip[0],700,1300); cy=clamp(tip[1],700,1300); z=0.95
    base(L,z,cx,cy);
    with mclip(L): tp=trackline(L,z,cx,cy,frac,7)
    frame_win(L)
    if t>0.2: pill(L,300,1420,"rastro da equipe",34,DK,AMBc,AMBc)
def S2(L,t):
    tit(L,"Abra o rastro no mapa",340,52)
    z=0.95-0.47*E(t,0.0,0.7)
    cx=1000+(0)*0; cy=1000
    base(L,z,cx,cy)
    with mclip(L): trackline(L,z,cx,cy,1.0,6)
    T=TM_(z,cx,cy)
    if t>0.8:
        q=P(t,0.8); pin(L,*T(*P13),"P13",sc(q,.3,1.1));
    if t>1.1:
        q=P(t,1.1); pin(L,*T(*P15),"P15",sc(q,.3,1.1))
    if t>1.8:
        x,y=T(1000,1735); L.text((x,y+10),"estrada",36,WH,stroke=4)
    if t>2.4:
        x,y=T(1300,300); L.text((x,y),"mata",42,(190,235,190,255),stroke=3)
    frame_win(L)
    if t>3.0: L.text((540,1420),"P14: sem ponto",44*sc(P(t,3.0),.4,1.05),(255,170,160,255),stroke=4)
def S3(L,t):
    tit(L,"Dá um zoom",340,60)
    u=E(t,0.5,1.9); z=0.48+(3.4-0.48)*u**1.5
    cx=1000+(CEN14[0]-1000)*u; cy=1000+(CEN14[1]-1000)*u
    base(L,z,cx,cy)
    with mclip(L): trackline(L,z,cx,cy,1.0,max(4,6-2*u))
    frame_win(L)
    T=TM_(z,cx,cy)
    if t>3.2: pill(L,540,1420,"um trecho diferente",36*sc(P(t,3.2),.4,1.05),DK,AMBc,AMBc)
Z4=3.4
def S4(L,t):
    tit(L,"Parado: GPS procurando sinal",340,44)
    z=Z4+0.4*E(t,0,6); cx,cy=CEN14
    base(L,z,cx,cy); T=TM_(z,cx,cy)
    n=max(2,int(len(C14)*E(t,0.3,4.6))); pts=[T(*p) for p in C14[:n]]
    with mclip(L):
        L.line(pts,(255,200,60,200),3)
        for (x,y) in pts[:-1]: L.circ(x,y,6,(255,220,120,255))
        gx,gy=pts[-1]; L.glow(gx,gy,60,(255,200,60),0.9); L.circ(gx,gy,13,AMBc,WH,3)
    frame_win(L)
    pill(L,320,1420,f"posições: {n}",34,DK,AMBc,WH)
def S5(L,t):
    tit(L,"Nuvem de posições",340,56)
    z=3.8-0.55*E(t,0,3.5); cx,cy=CEN14
    base(L,z,cx,cy); T=TM_(z,cx,cy)
    pts=[T(*p) for p in C14]
    with mclip(L):
        L.line(pts,(255,200,60,int(200*(1-E(t,0.1,0.7)))),3)
        for (x,y) in pts: L.circ(x,y,6.5,(255,215,100,255),(60,40,0,255),1.5)
        d=np.array([math.hypot(p[0]-CEN14[0],p[1]-CEN14[1]) for p in C14]); r=float(np.percentile(d,92))*z
        qx,qy=T(*CEN14)
        if t>1.0: dcirc(L,qx,qy,r*sc(E(t,1.0,0.6),.05,1.0),WH,5,48,t*0.8)
    frame_win(L)
    if t>2.2: pill(L,540,1420,"cada ponto é uma posição",36*sc(P(t,2.2),.4,1.05),DK,AMBc,WH)
def S6(L,t):
    tit(L,"O centro é o ponto",340,56)
    z=3.25+0.9*E(t,0.1,1.6); cx,cy=CEN14
    base(L,z,cx,cy); T=TM_(z,cx,cy)
    pts=[T(*p) for p in C14]; qx,qy=T(*CEN14)
    with mclip(L):
        for (x,y) in pts: L.circ(x,y,6.5,(255,215,100,200),(60,40,0,200),1.5)
        u=E(t,0.2,1.5)
        hx=WIN[0]+(qx-WIN[0])*u if u<1 else qx; vy=WIN[1]+(qy-WIN[1])*u
        L.line([(WIN[0],qy),(WIN[2],qy)],(255,255,255,int(160*u)),3); L.line([(qx,WIN[1]),(qx,WIN[3])],(255,255,255,int(160*u)),3)
        if t>1.7:
            for k in range(3):
                a=1.7+k*0.25;
                if t>a: L.circ(qx,qy,40+(t-a)*220,None,(76,175,80,int(max(0,255*(1-(t-a)/0.9)))),6)
    frame_win(L)
    if t>1.7:
        q=P(t,1.7,.5); pin(L,qx,qy-4,"P14",sc(q,.3,1.3),GRNc)
        pill(L,540,1420,"ponto estimado da P14",38*sc(P(t,2.3),.4,1.05),DK,AMBc,AMBc)
SIGM=5.0
def sim_err(n,R=2000):
    r=np.random.default_rng(100+n); e=[]
    for _ in range(R):
        p=r.normal(0,SIGM,(n,2)); e.append(math.hypot(*p.mean(0)))
    return float(np.mean(e))
NS=[10,60,300]; ERR={n:sim_err(n) for n in NS}
CL={n:np.random.default_rng(7+n).normal(0,SIGM,(n,2)) for n in NS}
def S7(L,t):
    tit(L,"Mais posições, mais perto",340,50)
    for k,n in enumerate(NS):
        a=0.3+k*0.9;
        if t<a: continue
        q=P(t,a,.5); cx=190+k*350; cy=830; w=150*sc(q,.3,1.0)
        card(L,(cx-w,cy-250*sc(q,.3,1),cx+w,cy+250*sc(q,.3,1)))
        if q<0.8: continue
        m=int(n*E(t,a+0.2,0.9)); sc_=11.5
        for (px,py) in CL[n][:m]: L.circ(cx+px*sc_,cy+py*sc_,5 if n>100 else 8,(255,215,100,230))
        c=CL[n][:max(m,1)].mean(0)
        L.line([(cx,cy),(cx+c[0]*sc_,cy+c[1]*sc_)],REDc,4)
        L.line([(cx-14,cy),(cx+14,cy)],GRNc,6); L.line([(cx,cy-14),(cx,cy+14)],GRNc,6)
        L.poly([(cx+c[0]*sc_,cy+c[1]*sc_-14),(cx+c[0]*sc_+14,cy+c[1]*sc_),(cx+c[0]*sc_,cy+c[1]*sc_+14),(cx+c[0]*sc_-14,cy+c[1]*sc_)],WH,(0,0,0,255),2)
        L.text((cx,cy-215),f"n = {n}",38,WH,stroke=3)
        if t>a+1.3: L.text((cx,cy+205),f"erro {ERR[n]:.1f} m".replace(".",","),40*sc(P(t,a+1.3,.35),.4,1.05),AMBc,stroke=4)
    if t>3.6:
        L.text((540,1180),"cruz verde: ponto real  ·  losango: centro da nuvem",30,SOFT,False,stroke=3)
        tag(L,"simulação ilustrativa com erro aleatório; no campo o erro é maior",1240)
def S8(L,t):
    tit(L,"Medida x estimativa",340,54)
    for k,(nm,sub) in enumerate((("Medida","marcada em campo"),("Estimativa","pelo track"))):
        a=0.3+k*0.7; q=P(t,a,.5)
        if t<a: continue
        x0=70+k*490; wd=450*sc(q,.05,1.0)*1.0; cxm=x0+225
        card(L,(cxm-wd/2,470,cxm+wd/2,1130))
        if q<.7: continue
        L.text((cxm,540),nm,46,WH,stroke=4)
        L.text((cxm,600),sub,30,SOFT,False,stroke=3)
        cy=850
        if k==0:
            L.circ(cxm,cy,14,GRNc,WH,3); pin(L,cxm,cy-10,"",0.9)
        else:
            dcirc(L,cxm,cy,130,WH,5,36,t*0.6)
            wx=cxm+110*math.sin(t*7.3)*math.cos(t*2.1); wy=cy+110*math.cos(t*5.9)*math.sin(t*3.3)
            L.circ(wx,wy,14,AMBc,WH,3)
    if t>2.6: pill(L,540,1260,"o GPS nunca para no mesmo lugar",38*sc(P(t,2.6),.4,1.05),DK,AMBc,WH)
def S9(L,t):
    tit(L,"Marque o ponto em campo",340,50)
    q=P(t,0.2,.6); L.circ(540,640,int(130*sc(q,.2,1.05)),(30,90,40,255),GRNc,8)
    if q>.5: checkm(L,540,640,66*sc(q,.3,1.1),(150,240,150,255),20)
    if t>1.2: L.text((540,835),"é a medida certa",46*sc(P(t,1.2),.4,1.05),WH,stroke=4)
    if t>2.2:
        q2=P(t,2.2,.5); card(L,(110,960,970,1230))
        cx,cy=260,1095; r=64
        L.circ(cx,cy,r,None,WH,26)
        for k in range(4):
            a0=k*math.pi/2+0.2; L.line([(cx+r*math.cos(a0+j*0.15),cy+r*math.sin(a0+j*0.15)) for j in range(8)],REDc,26)
        L.circ(cx,cy,r+13,None,(0,0,0,255),2); L.circ(cx,cy,r-13,None,(0,0,0,255),2)
        L.text((620,1060),"track",58*sc(q2,.4,1.05),AMBc,stroke=4); L.text((620,1135),"plano B",50*sc(q2,.4,1.05),WH,stroke=4)
def S10(L,t):
    p=P(t,0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),AMBc,stroke=5)
    L.text((540,1180),"@sylv_solutions",52,WH,False,stroke=3)

FN=[S0,S1,S2,S3,S4,S5,S6,S7,S8,S9,S10]
def wrap_(f,i):
    def g(L,t): return f(L,t-BND[i])
    return g
SC=[(wrap_(f,i),BND[i]-0.12,BND[i+1]+0.12) for i,f in enumerate(FN)]
def scene2(cl,t,a,b,fn):
    al=win(t,a,b,0.12,0.12)
    if al<=0: return
    L=Lay(); fn(L,t); comp(cl,L.done(),al)
def idx(t):
    for i in range(len(BND)-1):
        if BND[i]<=t<BND[i+1]: return i
    return len(BND)-2
def cam(t):
    i=idx(t); tl=t-BND[i]; dur=BND[i+1]-BND[i]; u=tl/dur
    z=1.03+0.04*u; z*=1+0.10*(1-ease(tl/0.45)); rot=0.0
    if i==0 and tl>3.7: rot=3.0*math.sin(46*(tl-3.7))*math.exp(-(tl-3.7)*7); z*=1+0.07*ease((tl-3.7)/0.25)
    if i==3: rot=8*math.sin(math.pi*clamp((tl-0.3)/2.4)); z*=1+0.04*math.sin(math.pi*clamp((tl-0.3)/2.4))
    if i==4: rot=-2.2*math.sin(0.9*tl)
    if i==6: z*=1+0.05*ease((tl-0.1)/0.8)
    if i==8: rot=2.0*math.sin(1.4*tl)
    if i==9: z*=1+0.04*ease((tl-1.0)/1.0)
    return z,rot
def xform2(cl,t):
    z,rot=cam(t); a=np.array(cl)
    M=cv2.getRotationMatrix2D((540,900),rot,z); M[1,2]+=60
    return Image.fromarray(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),"RGBA")
TRX=["flip","whip","zoomblur","spin","whip","zoomblur","flip","whip","spin","zoomblur"]
DKc=(5,14,8,255)
def transition(im,t):
    for i in range(1,len(BND)-1):
        h=0.22; u=(t-BND[i])/h
        if abs(u)>=1: continue
        a=np.array(im); kind=TRX[i-1]; p=1-abs(u)
        if kind=="flip":
            sx=max(0.03,abs(u)**0.75); M=np.float32([[sx,0,540*(1-sx)],[0,1,0]])
            a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=DKc)
        elif kind=="whip":
            k=1+2*int(45*p); sgn=1 if i%2 else -1
            a=cv2.blur(a,(k,1)) if k>1 else a
            dx=sgn*u*W*0.18; M=np.float32([[1,0,dx],[0,1,0]]); a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        elif kind=="zoomblur":
            acc=np.zeros(a.shape,np.float32); n=7
            for j in range(n):
                s=1+0.30*p*j/(n-1); M=cv2.getRotationMatrix2D((540,960),0,s); acc+=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            a=(acc/n).astype(np.uint8)
        else:
            ang=45*p*(1 if u>0 else -1)*-1; M=cv2.getRotationMatrix2D((540,960),ang,1+0.3*p)
            k=1+2*int(10*p); a=cv2.blur(a,(k,k)) if k>1 else a
            a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        im=Image.fromarray(a,"RGBA")
        if p>0.8:
            fl=Image.new("RGBA",(W,H),(255,255,255,int(70*(p-0.8)/0.2))); im.alpha_composite(fl)
    return im
fs.SUBS=[]
Ls=json.load(open("/home/claude/sa2/lines.json"))
for (a,b),s in zip(TT,Ls):
    ph=[p.strip() for p in re.split(r'(?<=[.,:?!])\s+',s) if p.strip()]
    tot=sum(len(p) for p in ph); c=a
    for p in ph:
        d=(b-a)*len(p)/tot; fs.SUBS.append((c,c+d,p)); c+=d
def frame_full(t):
    im=fs.BG.copy(); r2.particles(im,t)
    cl=Image.new("RGBA",(W,H),(0,0,0,0))
    for fn,a,b in SC:
        if a-0.05<=t<=b+0.05: scene2(cl,t,a,b,fn)
    im.alpha_composite(xform2(cl,t))
    im=transition(im,t)
    fs.subs(im,t)
    im.alpha_composite(logo,((W-logo.width)//2,40))
    return im
if __name__=="__main__":
    m=sys.argv[1]
    if m=="frames":
        ts=[float(x) for x in sys.argv[2].split(",")]
        ims=[frame_full(x).convert("RGB").resize((360,640)) for x in ts]
        sh=Image.new("RGB",(360*6,640*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*360,(i//6)*640))
        sh.save("/tmp/sa_sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
