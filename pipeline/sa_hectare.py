# Reel: expansao parcela -> hectare -> area total (gancho: resultado primeiro). Cenas S0..S10 = falas 0..10
import sys,os,json,math,re,random
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np, cv2
TM=json.load(open("/home/claude/sa2/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
LIME=(190,235,90,255); CORAL=(255,112,90,255); CYAN=(80,220,235,255); AMBc=(255,193,7,255); WH=(255,255,255,255)
CARD=(10,34,20,235); LN=(120,200,130,255); SOFT=(190,210,195,255); GRNf=(46,125,50,255)
def sc(p,lo=.4,hi=1.1): return max(lo,min(hi,p))
def tit(L,txt,y=335,fsz=54,col=LIME): L.text((540,y),txt,fsz,col,stroke=4)
def card(L,box,fill=CARD,ln=LN): L.rrect(box,24,fill,ln,3)
def vir(x,n=1): return f"{x:.{n}f}".replace(".",",")
def milh(n): return f"{n:,}".replace(",","\u202f")

# ---------- mapa esquematico (desenhado em codigo) ----------
rr=random.Random(21)
BLOB=[]
for i in range(48):
    a=2*math.pi*i/48; r=1+0.10*math.sin(3*a+1)+0.07*math.sin(5*a+2)+0.04*math.sin(9*a)
    BLOB.append((400+400*r*math.cos(a),250+245*r*math.sin(a)))
def inblob(x,y):
    c=False; n=len(BLOB)
    for i in range(n):
        x1,y1=BLOB[i]; x2,y2=BLOB[(i+1)%n]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
TREES=[]
while len(TREES)<420:
    x,y=rr.uniform(0,800),rr.uniform(0,500)
    if inblob(x,y): TREES.append((x,y,rr.uniform(3,5.5),rr.choice([(34,110,52),(40,125,58),(30,100,48),(52,140,66)])))
PARC=[(330,215),(150,170),(260,340),(470,120),(520,300),(640,200),(400,400),(300,100)]   # centro (m), 10 x 50 m
VOL=[5.0,4.2,6.1,3.9,5.6,4.4,4.8,4.0]; HA=[round(v*20) for v in VOL]
assert sum(HA)/8==95 and abs(sum(VOL)/8*20-95)<1e-9
def draw_map(L,k,fx,fy,cx,cy,clip,t,npar=8,hl=0,halo=True,tint=None,labels=None,grid=True):
    c=L.c; c.save(); c.rectangle(clip[0],clip[1],clip[2]-clip[0],clip[3]-clip[1]); c.clip()
    c.new_path(); c.rectangle(clip[0],clip[1],clip[2]-clip[0],clip[3]-clip[1]); L._col((12,40,24,255)); c.fill()
    S=lambda x,y:(cx+(x-fx)*k,cy+(y-fy)*k)
    if grid:
        step=100
        for gx in range(-400,1300,step):
            p=S(gx,0)[0]
            if clip[0]-5<p<clip[2]+5: L.line([(p,clip[1]),(p,clip[3])],(40,90,60,110),2)
        for gy in range(-400,1000,step):
            p=S(0,gy)[1]
            if clip[1]-5<p<clip[3]+5: L.line([(clip[0],p),(clip[2],p)],(40,90,60,110),2)
    pts=[S(x,y) for x,y in BLOB]
    L.poly(pts,tint or (28,84,48,255),(150,220,140,255),max(3,2.2*min(1,k)+2))
    for (x,y,r,col) in TREES:
        px,py=S(x,y)
        if clip[0]-40<px<clip[2]+40 and clip[1]-40<py<clip[3]+40: L.circ(px,py,max(1.5,r*k),col+(255,))
    for i in range(npar):
        x,y=PARC[i]; x0,y0=S(x-5,y-25); x1,y1=S(x+5,y+25)
        if halo and k<3:
            pr_=0.5+0.5*math.sin(t*6+i); L.circ((x0+x1)/2,(y0+y1)/2,16+8*pr_ ,(255,112,90,60),CORAL,3)
        L.rrect((x0,y0,x1,y1),3,(255,112,90,150) if i==hl else (255,255,255,110),CORAL if i==hl else WH,max(2,0.35*k))
    c.restore()
    return S
def zk(t,a,d,k0,k1):   # zoom exponencial suave
    u=ease((t-a)/d); return k0*(k1/k0)**u

# ---------- parcela vista de cima ----------
def parcel_h(L,x0,y0,w,h,fill=(46,150,60,235),ln=WH,lw=4):
    L.rrect((x0,y0,x0+w,y0+h),4,fill,ln,lw)

# ---------- cenas ----------
def S0(L,t):
    q=P(t,0.1,.5); L.text((540,395),"100 m³/ha",int(128*sc(q,.3,1.08)),LIME,stroke=7)
    clip=(60,520,1020,1400); card(L,(50,510,1030,1410))
    k=zk(t,1.6,2.4,0.95,9.2)
    fx=400+(PARC[0][0]-400)*ease((t-1.6)/2.4); fy=250+(PARC[0][1]-250)*ease((t-1.6)/2.4)
    npar=int(min(8,max(0,(t-0.4)/0.18)))
    draw_map(L,k,fx,fy,540,960,clip,t,npar=npar if t<1.6 else 8,hl=0)
    if t>1.1 and t<3.6: L.text((540,1370),"mapa esquemático da área",28,SOFT,False,stroke=3)
    if t>4.1:
        q=P(t,4.1,.4); pill(L,230,960,"5 m³",int(70*sc(q,.4,1.05)),(10,34,20,235),LIME,WH,padx=34)
    if t>5.6:
        q=P(t,5.6,.4); L.text((820,960),"?",int(180*sc(q,.3,1.05)),CORAL,stroke=7)
def S1(L,t):
    tit(L,"A parcela",335,56)
    x0,y0,w,h=200,680,750,160
    for i in range(5):
        a=0.9+i*0.55
        if t<a: continue
        q=P(t,a,.3); cxm=x0+i*150+75
        L.rrect((x0+i*150+4,y0+4,x0+i*150+146,y0+h-4),4,(46,150,60,int(235*min(1,q*1.4))),WH,3)
        L.text((cxm,y0+h/2),"100 m²",32,WH,stroke=3)
    L.rrect((x0,y0,x0+w,y0+h),4,None,WH,5)
    if t>0.2:
        u=E(t,0.2,0.6); L.line([(x0,y0-50),(x0+w*u,y0-50)],LIME,5)
        if u>.95: L.text((540,y0-95),"50 m",44,LIME,stroke=4)
    if t>0.5:
        u=E(t,0.5,0.5); L.line([(x0-50,y0),(x0-50,y0+h*u)],CYAN,5)
        if u>.95: L.text((x0-95,y0+h/2),"10 m",40,CYAN,stroke=4)
    n=min(5,max(0,int((t-0.9)/0.55)+1)) if t>0.9 else 0
    if t>0.9: L.text((540,1030),f"{n*100} m²",int(130*sc(P(t,0.9+(n-1)*0.55,.3),.6,1.05)),WH,stroke=6)
    if t>3.6: L.text((540,1210),"10 × 50 = 500 m²",64,LIME,stroke=5)
    if t>4.3: L.text((540,1300),"área da parcela",32,SOFT,False,stroke=3)
def ha_square(L,t,x0=160,y0=470,s=760):
    L.rrect((x0,y0,x0+s,y0+s),8,(20,70,40,255),WH,5)
    for i in range(1,10):
        L.line([(x0+i*s/10,y0),(x0+i*s/10,y0+s)],(60,120,80,120),2); L.line([(x0,y0+i*s/10),(x0+s,y0+i*s/10)],(60,120,80,120),2)
def S2(L,t):
    tit(L,"1 hectare = 100 × 100 m",335,52)
    if t>0.2: L.text((540,400),"= 10 000 m²",60,WH,stroke=5)
    x0,y0,s=160,510,760
    q=E(t,0.1,0.6); ha_square(L,t,x0,y0,s)
    if t>0.8: L.text((540,y0-18),"100 m",30,SOFT,False,stroke=3)
    if t>3.0:
        q=P(t,3.0,.5); pw,ph=380,76
        parcel_h(L,x0+4,y0+4,pw*sc(q,.2,1.0),ph*sc(q,.2,1.0),(255,112,90,235),WH,4)
        if t>3.5: L.text((x0+pw/2+4,y0+4+ph/2),"parcela",34,WH,stroke=3)
    if t>3.6: L.text((540,1330),"500 ÷ 10 000",64,WH,stroke=5)
    if t>6.2: L.text((540,1410),"= 0,05 ha",int(84*sc(P(t,6.2,.4),.4,1.05)),LIME,stroke=6)
def S3(L,t):
    tit(L,"Quantas cabem em 1 ha?",335,52)
    x0,y0,s=160,430,760
    ha_square(L,t,x0,y0,s)
    n=0
    for i in range(20):
        a=0.5+i*0.17
        if t<a: continue
        n+=1; q=P(t,a,.25); col=i%2; xx=x0+4+col*380; yy=y0+4+(i//2)*76
        parcel_h(L,xx,yy,372*sc(q,.2,1.0),68*sc(q,.2,1.0),(255,112,90,215) if i==0 else (46,150,60,225),WH,2)
        if q>0.8: L.text((xx+186,yy+34),"5 m³",34,WH,stroke=3)
    L.text((540,1260),f"{n} parcelas",64,LIME,stroke=5) if n else None
    if t>3.9: L.text((540,1360),f"{n*5} m³  =  100 m³/ha" if n==20 else f"{n*5} m³",int(78*sc(P(t,3.9,.4),.5,1.05)),WH,stroke=5)
def S4(L,t):
    tit(L,"Regra de três",335,56)
    def row(y,a,l,r,rc):
        if t<a: return
        q=P(t,a,.4)
        pill(L,260,y,l,int(62*sc(q,.4,1.05)),(10,34,20,235),LIME,WH,padx=36)
        u=E(t,a+0.2,0.4); L.line([(430,y),(430+(650-430)*u,y)],SOFT,5)
        if u>.9: L.poly([(660,y),(630,y-18),(630,y+18)],SOFT)
        pill(L,810,y,r,int(62*sc(q,.4,1.05)),(10,34,20,235),rc,WH if rc!=CORAL else CORAL,padx=36)
    row(560,0.3,"0,05 ha","5 m³",CYAN)
    row(760,5.1,"1 ha","?",CORAL)
    if t>6.2:
        u=E(t,6.2,0.6); L.text((540,980),"? = 5 ÷ 0,05",int(78*sc(u,.4,1)),WH,stroke=6)
    if t>7.0: L.text((540,1090),"÷ 0,05  =  × 20",50,SOFT,stroke=4)
    if t>8.9: L.text((540,1240),"100 m³/ha",int(120*sc(P(t,8.9,.4),.4,1.06)),LIME,stroke=7)
def S5(L,t):
    tit(L,"O erro do zero",335,56,CORAL)
    L.line([(540,420),(540,1330)],(120,200,130,160),3)
    L.text((300,470),"certo",40,LIME,stroke=4); L.text((780,470),"errado",40,CORAL,stroke=4)
    if t>0.5: L.text((300,550),"5 ÷ 0,05",56,WH,stroke=5)
    if t>2.8:
        L.text((780,550),"5 ÷ 0,5",56,WH,stroke=5)
        pr_=0.5+0.5*math.sin(t*10); L.circ(800,552,55+8*pr_,(255,112,90,40),CORAL,5)
    BASE=1280; sc_=6.0
    if t>1.0:
        hh=100*sc_*E(t,1.0,1.1); L.rrect((190,BASE-hh,410,BASE),8,(130,200,70,255),WH,3)
        if hh>60: L.text((300,BASE-hh-45),f"{100*E(t,1.0,1.1):.0f}".replace(".",",")+" m³/ha",44,LIME,stroke=4)
    if t>4.1:
        hh=10*sc_*E(t,4.1,0.7); L.rrect((670,BASE-hh,890,BASE),6,CORAL,WH,3)
        L.text((780,BASE-hh-45),f"{10*E(t,4.1,0.7):.0f} m³/ha",44,CORAL,stroke=4)
    if t>6.2:
        q=P(t,6.2,.4); L.text((540,880),"10× menor",int(66*sc(q,.4,1.05)),AMBc,stroke=5)
        L.line([(820,BASE-60-30),(820,BASE-60-200*E(t,6.2,.5))],AMBc,5) if False else None
def S6(L,t):
    tit(L,"Cada parcela, um valor por hectare",335,44)
    for i in range(8):
        a=0.2+i*0.12
        if t<a: continue
        q=P(t,a,.35); col=i%4; row_=i//4; cx=165+col*250; cy=590+row_*250
        w=sc(q,.2,1.0)
        L.rrect((cx-110*w,cy-105*w,cx+110*w,cy+105*w),18,CARD,LN,3)
        L.text((cx,cy-62),f"P{i+1}",34,SOFT,stroke=3)
        conv=t>1.8+i*0.25
        L.text((cx,cy-8),vir(VOL[i])+" m³",44,WH if not conv else SOFT,stroke=4)
        if conv:
            qq=P(t,1.8+i*0.25,.3); L.text((cx,cy+58),f"{HA[i]} m³/ha",int(36*sc(qq,.4,1.05)),LIME,stroke=3)
    if t>2.0: L.text((540,1130),"× 20 em cada uma",44,SOFT,stroke=4)
    if t>4.3:
        q=P(t,4.3,.4); L.text((540,1260),"média das parcelas",int(60*sc(q,.4,1.05)),AMBc,stroke=5)
def S7(L,t):
    tit(L,"Média de 8 parcelas",335,52,AMBc)
    card(L,(50,420,1030,1180))
    x0,x1,BASE,top=130,980,1100,520; sc_=(BASE-top)/130
    for g in (0,50,100):
        y=BASE-g*sc_; L.line([(x0-10,y),(x1,y)],(120,200,130,90),2); L.text((x0-40,y),str(g),26,SOFT,False,stroke=3)
    for i in range(8):
        a=0.3+i*0.28
        if t<a: continue
        u=E(t,a,0.5); bx=x0+30+i*104; hh=HA[i]*sc_*u
        L.rrect((bx,BASE-hh,bx+70,BASE),6,(130,200,70,255),WH,2)
        if u>.9: L.text((bx+35,BASE-hh-26),str(HA[i]),30,WH,stroke=3)
        L.text((bx+35,BASE+30),f"P{i+1}",26,SOFT,False,stroke=3)
    if t>3.0:
        u=E(t,3.0,0.7); y=BASE-95*sc_
        L.line([(x0,y),(x0+(x1-x0)*u,y)],AMBc,6)
    if t>3.9:
        q=P(t,3.9,.4); pill(L,540,1290,"média = 95 m³/ha",int(58*sc(q,.4,1.05)),(10,34,20,235),AMBc,WH,padx=40)
    if t>4.8: L.text((540,1385),"exemplo ilustrativo",28,SOFT,False,stroke=3)
def S8(L,t):
    tit(L,"Da média para a área total",335,48,CYAN)
    clip=(60,420,1020,1110); card(L,(50,410,1030,1120))
    k=zk(t,0.2,2.6,7.0,0.82); u=ease((t-0.2)/2.6)
    fx=PARC[0][0]+(400-PARC[0][0])*u; fy=PARC[0][1]+(250-PARC[0][1])*u
    draw_map(L,k,fx,fy,540,765,clip,t,npar=8,hl=0,halo=False,tint=(28,84,48,255) if t<3.2 else (36,110,70,255))
    if t>2.9:
        q=P(t,2.9,.4); L.text((540,765),"40 ha",int(110*sc(q,.4,1.05)),WH,stroke=7)
    if t>3.4: L.text((540,1190),"95 m³/ha × 40 ha",int(62*sc(P(t,3.4,.4),.4,1.05)),WH,stroke=5)
    if t>5.9:
        v=3800*E(t,5.9,1.4); L.text((540,1310),f"{milh(int(v))} m³",int(124*sc(P(t,5.9,.4),.4,1.06)),LIME,stroke=7)
    if t>7.5: L.text((540,1400),"exemplo ilustrativo",28,SOFT,False,stroke=3)
def S9(L,t):
    tit(L,"Parcela de 10 × 50 m",335,52,AMBc)
    card(L,(60,430,1020,1000))
    if t>0.2:
        q=P(t,0.2,.4); parcel_h(L,150,640,260*sc(q,.2,1),52*sc(q,.2,1),(255,112,90,235),WH,3)
        L.text((280,720),"0,05 ha",34,SOFT,stroke=3)
    if t>0.8:
        q=P(t,0.8,.4); L.text((540,670),"× 20",int(120*sc(q,.3,1.08)),LIME,stroke=7)
    if t>1.4:
        L.text((540,560),"m³/ha = m³ da parcela × 20",44,WH,stroke=4)
    if t>1.8:
        q=P(t,1.8,.4); ha_s=170*sc(q,.2,1)
        L.rrect((800-ha_s/2,690-ha_s/2,800+ha_s/2,690+ha_s/2),6,(20,70,40,255),WH,4)
        L.text((800,690+ha_s/2+28),"1 ha",30,SOFT,stroke=3)
    if t>4.0:
        q=P(t,4.0,.4); L.text((540,900),"fator = 10 000 ÷ área da parcela (m²)",int(38*sc(q,.5,1.02)),CYAN,stroke=4)
    if t>4.8: L.text((540,950),"para outras parcelas, mude o fator",30,SOFT,False,stroke=3)
    if t>3.0:
        q=P(t,3.0,.5); pill(L,540,1170,"sempre confira a unidade",int(46*sc(q,.4,1.05)),(10,34,20,235),LIME,WH,padx=44)
def S10(L,t):
    p=P(t,0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),LIME,stroke=5)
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
    z=1.03+0.035*u; z*=1+0.08*(1-ease(tl/0.45)); rot=0.0; dx=0; dy=0
    if i==1: dx=-25*math.sin(0.6*tl)
    if i==2 and tl>3.0: z*=1+0.05*ease((tl-3.0)/1.5)*(1-ease((tl-6.5)/1.0)); dx=-60*ease((tl-3.0)/1.5)*(1-ease((tl-6.5)/1.0)); dy=-80*ease((tl-3.0)/1.5)*(1-ease((tl-6.5)/1.0))
    if i==5: rot=1.0*math.sin(1.0*tl)
    if i==7: dx=20*math.sin(tl)
    return z,rot,dx,dy
def xform2(cl,t):
    z,rot,dx,dy=cam(t); a=np.array(cl)
    M=cv2.getRotationMatrix2D((540,900),rot,z); M[1,2]+=60+dy; M[0,2]+=dx
    return Image.fromarray(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),"RGBA")
TRX=["zoomblur","whip","flip","whip","spin","zoomblur","whip","flip","zoomblur","whip"]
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
        sh.save(sys.argv[3] if len(sys.argv)>3 else "/tmp/sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
