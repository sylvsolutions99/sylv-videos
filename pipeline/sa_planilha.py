import sys,os,json,math,re
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np, cv2
TM=json.load(open("/home/claude/sa2/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
TEAL=(64,224,208,255); ORG=(255,140,50,255); WH=(255,255,255,255); CARD=(10,34,20,235); LN=(120,200,130,255); DK=(8,40,40,240)
REDc=(235,72,62,255); GRNc=(76,175,80,255); SOFT=(190,210,195,255)
TRK=(128,86,54,255); TRKD=(78,50,30,255)
def sc(p,lo=.4,hi=1.1): return max(lo,min(hi,p))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def tit(L,txt,y=335,fsz=54,col=TEAL): L.text((540,y),txt,fsz,col,stroke=4)
def card(L,box,fill=CARD,ln=LN): L.rrect(box,24,fill,ln,3)
def ch(L,cx,cy,txt,fs=34,fill=DK,line=TEAL,col=WH): return pill(L,cx,cy,txt,fs,fill,line,col)

# ---------- desenho de arvores (vista lateral, em metros) ----------
def axis(bx,G,pm,lean,s):
    a=math.radians(lean); return (bx+s*pm*math.sin(a), G-s*pm*math.cos(a))
def r0(s): return 0.215-0.01*s            # raio (m): DAP ~40 cm
def draw_trunk(L,bx,G,pm,lean,wf,s0,s1,n=48):
    a=math.radians(lean); nx,ny=math.cos(a),math.sin(a); left=[];right=[]
    for k in range(n+1):
        s=s0+(s1-s0)*k/n; x,y=axis(bx,G,pm,lean,s); w=wf(s)*pm
        left.append((x-nx*w,y-ny*w)); right.append((x+nx*w,y+ny*w))
    L.poly(left+right[::-1],TRK,TRKD,4)
    for f in (-0.6,-0.2,0.25,0.62):
        pts=[]
        for k in range(n+1):
            s=s0+(s1-s0)*k/n; x,y=axis(bx,G,pm,lean,s); w=wf(s)*pm*f
            pts.append((x+nx*w+math.sin(s*7+f*5)*2,y+ny*w))
        L.line(pts,(92,60,36,150),3)
def draw_crown(L,x,y,r):
    for (ox,oy,rr,c) in [(-0.62,0.22,0.72,(30,100,48,255)),(0.62,0.26,0.68,(34,110,52,255)),(0,-0.45,0.82,(40,125,58,255)),(-0.3,-0.08,0.7,(46,135,64,255)),(0.36,-0.04,0.64,(52,145,70,255))]:
        L.circ(x+ox*r,y+oy*r,rr*r,c)
def ground(L,G,x0=40,x1=1040):
    L.rrect((x0,G,x1,G+34),10,(70,52,34,255),(120,90,60,255),3); L.line([(x0+12,G),(x1-12,G)],(90,170,80,255),8)
def ring(L,cx,cy,rx,ry,rot,col,w=10,back=True):
    def pts(a0,a1):
        o=[]
        for k in range(25):
            th=a0+(a1-a0)*k/24; ex=rx*math.cos(th); ey=ry*math.sin(th)
            o.append((cx+ex*math.cos(rot)-ey*math.sin(rot),cy+ex*math.sin(rot)+ey*math.cos(rot)))
        return o
    if back: L.line(pts(math.pi,2*math.pi),(col[0],col[1],col[2],110),w*0.7)
    L.line(pts(0,math.pi),col,w)
def vruler(L,x,G,pm,s,col=TEAL,lab=True):
    if s<=0.02: return
    L.line([(x,G),(x,G-s*pm)],col,5)
    k=0
    while k*0.1<=s+1e-6:
        m=k*0.1; big=(k%5==0); yy=G-m*pm
        L.line([(x-(26 if big else 13),yy),(x,yy)],col,4 if big else 3)
        if big and lab and k>0: L.text((x-70,yy),f"{m:.1f}".replace(".",","),30,SOFT,False,stroke=3)
        k+=1
def tree_small(L,bx,G,pm,lean,wf,smax,crown_r):
    draw_trunk(L,bx,G,pm,lean,wf,0,smax); cx,cy=axis(bx,G,pm,lean,smax); draw_crown(L,cx,cy-crown_r*0.1,crown_r)

# ---------------- dados da simulacao (ilustrativa) ----------------
import random as _rn
DS=[23.7,30.6,24.0,23.2,17.6,24.1,36.0,29.8,35.3,28.2,29.6,35.0,11.0,33.7,30.6,30.5,10.8,10.3,18.0,21.8,28.7,25.6,30.7,20.2,28.8,29.5,20.0,41.5,31.0,36.8]
_r=_rn.Random(11)
HS=[round(3.0*d**0.6*(1+_r.gauss(0,0.09)),1) for d in DS]
PAR=[]
_r2=_rn.Random(4)
for i,d in enumerate(DS):
    PAR.append((_r2.uniform(0.04,0.96),_r2.uniform(0.12,0.88)))
PAR[11]=(0.62,0.5)
AMBc=(255,193,7,255); LIME=(190,235,90,255); CYAN=(80,220,235,255); SOFTR=(255,170,160,255)
def g_(d): return math.pi*(d/100)**2/4
BA_OK=sum(g_(d) for d in DS); DS2=DS[:]; DS2[11]=350.0; BA_BAD=sum(g_(d) for d in DS2)
def vir(x,n=1): return f"{x:.{n}f}".replace(".",",")
# scatter helpers
def smap(box,dmax=60,hmax=50):
    x0,y0,x1,y1=box
    return (lambda d:x0+d/dmax*(x1-x0)),(lambda h:y1-h/hmax*(y1-y0))
def axes(L,box,xl="DAP (cm)",yl="altura (m)",dmax=60,hmax=50):
    x0,y0,x1,y1=box; sx,sy=smap(box,dmax,hmax)
    L.line([(x0,y0),(x0,y1),(x1,y1)],(190,210,195,255),4)
    for d in range(10,dmax+1,10):
        L.line([(sx(d),y1),(sx(d),y1+10)],SOFT,3); L.text((sx(d),y1+34),str(d),26,SOFT,False,stroke=3)
    for h in range(10,hmax+1,10):
        L.line([(x0-10,sy(h)),(x0,sy(h))],SOFT,3); L.text((x0-34,sy(h)),str(h),26,SOFT,False,stroke=3)
    L.text(((x0+x1)/2,y1+78),xl,30,SOFT,stroke=3); L.text((x0+70,y0-26),yl,30,SOFT,stroke=3)
def lupa(L,cx,cy,r,col=AMBc):
    L.circ(cx,cy,r,(255,255,255,26),col,10)
    L.line([(cx+r*0.72,cy+r*0.72),(cx+r*0.72+120,cy+r*0.72+120)],(150,100,60,255),22)
def paper(L,cx,cy,w,h,lines=5,a=255):
    L.rrect((cx-w/2,cy-h/2,cx+w/2,cy+h/2),12,(238,236,224,a),(150,140,120,a),3)
    for k in range(lines): L.line([(cx-w/2+24,cy-h/2+40+k*(h-70)/max(1,lines-1)),(cx+w/2-24-(k%2)*50,cy-h/2+40+k*(h-70)/max(1,lines-1))],(120,120,110,a),4)
def small_tree(L,x,gy,h,col=(46,125,50,255)):
    L.rrect((x-9,gy-h*0.55,x+9,gy),4,TRK,TRKD,3); L.circ(x,gy-h*0.7,h*0.38,col); L.circ(x-h*0.2,gy-h*0.55,h*0.26,(34,110,52,255)); L.circ(x+h*0.2,gy-h*0.55,h*0.26,(40,125,58,255))

# ---------------- cenas ----------------
def S0(L,t):
    q=P(t,0.05,.5); L.text((300,470),"4",int(300*sc(q,.2,1.1)),AMBc,stroke=7)
    if t>0.3: L.text((700,440),"erros de",58,WH,stroke=5); L.text((700,515),"digitação",64,WH,stroke=5)
    box=(130,700,990,1290); card(L,(60,610,1020,1400))
    axes(L,box); sx,sy=smap(box)
    rr=_rn.Random(5)
    for k in range(38):
        a=0.35+k*0.022
        if t<a: continue
        d=rr.uniform(8,56); h=3.0*d**0.6*(1+rr.gauss(0,0.08)); qq=P(t,a,.3)
        L.circ(sx(d),sy(h),9*sc(qq,.2,1.1),CYAN)
    outl=[(14,42,"1"),(52,9,"2"),(33,3,"3"),(24,47,"4")]
    for k,(d,h,lab) in enumerate(outl):
        a=1.6+k*0.55
        if t<a: continue
        qq=P(t,a,.4); pr_=0.5+0.5*math.sin(t*9+k)
        L.circ(sx(d),sy(h),(30+10*pr_)*sc(qq,.2,1.1),(235,72,62,70),REDc,5)
        L.circ(sx(d),sy(h),11*sc(qq,.2,1.1),REDc)
        L.circ(sx(d)+34,sy(h)-34,22*sc(qq,.2,1.1),AMBc); L.text((sx(d)+34,sy(h)-34),lab,30,(40,30,0,255),stroke=0)
    L.text((540,1440),"exemplo ilustrativo",28,SOFT,False,stroke=3) if t>3.4 else None
def S1(L,t):
    tit(L,"Erro 1: altura",335,56,AMBc)
    card(L,(50,420,1030,860))
    cols=[(140,"Árv."),(430,"Alt. total (m)"),(800,"Alt. comercial (m)")]
    for cx,nm in cols: L.text((cx,475),nm,30,SOFT,stroke=3)
    L.line([(70,515),(1010,515)],LN,3)
    rows=[("12","18,0","12,0"),("13","14,0","9,5"),("14","14,0","18,0")]
    for r,row in enumerate(rows):
        y=585+r*100; a=0.3+r*0.3
        if t<a: continue
        if r==2:
            pulse=0.5+0.5*math.sin(t*8) if t>1.6 else 0
            L.rrect((60,y-44,1020,y+44),14,(235,72,62,int(30+80*pulse)),REDc if t>1.6 else None,4)
        for (cx,_),v in zip(cols,row):
            c=WH if (r<2 or t<1.6) else (SOFTR if cx==800 else WH)
            L.text((cx,y),v,40,c,stroke=3)
    if t>1.8:
        q=P(t,1.8,.4); pill(L,540,905,"comercial > total",int(36*sc(q,.4,1.05)),(70,20,16,240),REDc,SOFTR)
    G=1380; pm=24
    if t>2.6:
        q=E(t,2.6,0.6); L.line([(150,G),(930,G)],(120,90,60,255),8)
        h=14*pm*q; L.rrect((540-14,G-h*0.55,540+14,G),6,TRK,TRKD,3)
        if q>0.6: draw_crown(L,540,G-h-5,min(1,(q-0.6)/0.4)*92)
        if t>3.4:
            yt=G-14*pm-60
            L.line([(650,G),(650,G-14*pm-10)],CYAN,5); L.text((760,G-14*pm*0.55),"total 14",34,CYAN,stroke=4)
        if t>4.4:
            q2=E(t,4.4,0.7); yc=G-18*pm*q2
            L.line([(250,G),(250,yc)],AMBc,5); L.text((200,yc-34),"comercial 18",28,AMBc,stroke=4)
            L.line([(235,yc),(670,yc)],(255,193,7,120),3)
        if t>5.2:
            xmark(L,830,G-18*pm,30,REDc,12); L.text((830,G-18*pm+58),"impossível",34,SOFTR,stroke=4)
def S2(L,t):
    tit(L,"Erro 2: DAP absurdo",335,56,AMBc)
    card(L,(240,420,840,590))
    L.text((540,470),"DAP (cm)",28,SOFT,stroke=3)
    k1=1-E(t,2.4,0.4); k2=E(t,2.6,0.4)
    if k1>0: L.text((540,535-30*(1-k1)),"35,0",int(84*(0.7+0.3*k1)),(WH[0],WH[1],WH[2],int(255*k1)),stroke=4)
    if k2>0: L.text((540,535),"350",int(92*(0.8+0.3*k2)),(REDc[0],REDc[1],REDc[2],int(255*k2)),stroke=5)
    if 1.6<t<2.9:
        x=620-180*E(t,1.6,0.9); L.text((x,600),",",100,AMBc,stroke=4); L.text((x,670),"vírgula",30,AMBc,False,stroke=3)
    cx,cy=540,1010; ppc=1.0
    q=P(t,0.3,.5); logsec(L,cx,cy,36*sc(q,.2,1.1),1.0)
    L.text((cx,cy+78),"35 cm",32,WH,stroke=4) if t>0.8 and t<2.6 else None
    if t>2.8:
        u=E(t,2.8,1.0); R=36+(350-36)*u
        L.circ(cx,cy,R,(235,72,62,45),REDc,7); L.circ(cx,cy,36,None,WH,3)
        if t>3.6: L.line([(cx-R,cy+R*0.12),(cx+R,cy+R*0.12)],WH,4); L.text((cx,cy+R*0.12+40),"3,5 m de diâmetro",36,SOFTR,stroke=4)
    if t>5.6: ch(L,540,1425,"uma árvore gigante na parcela",34,DK,REDc)
def S3(L,t):
    tit(L,"Erro 3: nível da parcela",335,52,AMBc)
    x0,x1=130,290; y0,y1=470,1270  # 50 m =800 px
    L.rrect((x0,y0,x1,y1),6,(20,60,40,255),LN,3)
    if t>0.4:
        q=E(t,0.4,.5); L.rrect((x0,y1-160*q,x1,y1),4,(255,193,7,70),AMBc,4)
    if t>0.9:
        q=E(t,0.9,.5); L.rrect((x1-80*q,y1-80*q,x1,y1),3,(255,120,90,90),(255,150,110,255),4)
    L.text((210,y0-30),"10 m",28,SOFT,stroke=3); L.text((85,(y0+y1)/2),"50 m",28,SOFT,stroke=3)
    if t>0.6: L.text((310,y0+300),"S2: parcela",30,CYAN,False,"lm",3); L.text((310,y0+336),"inteira 10×50",30,CYAN,False,"lm",3)
    if t>0.9: L.text((310,y1-125),"S1: subparcela 10×10",28,AMBc,False,"lm",3)
    if t>1.2: L.text((310,y1-45),"5×5 (regeneração)",26,(255,150,110,255),False,"lm",3)
    # ficha
    card(L,(560,520,1030,900))
    for cx,nm in ((620,"Árv."),(760,"DAP"),(930,"Nível")): L.text((cx,570),nm,28,SOFT,stroke=3)
    L.line([(575,605),(1015,605)],LN,3)
    bad=t<4.6
    if t>1.8:
        y=680; col=REDc if bad else (76,175,80,255)
        L.rrect((570,y-40,1020,y+40),12,(col[0],col[1],col[2],int(40+50*(0.5+0.5*math.sin(t*8)) if bad else 60)),col,4)
        L.text((620,y),"31",36,WH,stroke=3); L.text((760,y),"9,0",36,WH,stroke=3)
        L.text((930,y),"parcela inteira" if bad else "subparcela",24 if bad else 26,WH if not bad else SOFTR,stroke=3)
    if t>2.6 and bad:
        q=P(t,2.6,.4); xmark(L,985,790,22*sc(q,.3,1.1),REDc,10); L.text((780,790),"DAP não bate com o nível",26,SOFTR,False,stroke=3)
    if t>4.6:
        q=P(t,4.6,.4); checkm(L,985,790,26*sc(q,.3,1.1),(120,240,140,255),11); L.text((780,790),"agora bate",28,(160,240,170,255),False,stroke=3)
    # arvore (ponto) migrando
    if t>1.8:
        m=E(t,4.0,0.9); px=210+(165-210)*m; py=760+(1170-760)*m
        colr=(REDc if t<4.6 else (76,200,100,255))
        L.circ(px,py,16,colr,WH,3); L.text((px,py-34),"9 cm",26,WH,stroke=3)
    if t>5.4: ch(L,540,1380,"árvore pequena: nível menor",32,DK,TEAL)
    L.text((540,1440),"exemplo ilustrativo",26,SOFT,False,stroke=3)
def S4(L,t):
    tit(L,"Erro 4: altura fora da curva",335,52,AMBc)
    box=(130,470,990,1230); card(L,(60,400,1020,1330)); axes(L,box); sx,sy=smap(box)
    for k,(d,h) in enumerate(zip(DS,HS)):
        a=0.2+k*0.04
        if t<a: continue
        qq=P(t,a,.3); L.circ(sx(d),sy(h),9*sc(qq,.2,1.1),CYAN)
    if t>1.8:
        u=E(t,1.8,1.2); pts=[(sx(d),sy(3.0*d**0.6)) for d in [8+ (56-8)*i/40 for i in range(int(41*u)+1)]]
        if len(pts)>1: L.line(pts,(255,255,255,170),4)
    if t>3.0:
        q=P(t,3.0,.4); d,h=22,47; pr_=0.5+0.5*math.sin(t*9)
        L.circ(sx(d),sy(h),(34+10*pr_)*sc(q,.2,1.1),(235,72,62,70),REDc,5); L.circ(sx(d),sy(h),12*sc(q,.2,1.1),REDc)
    if t>4.2:
        u=E(t,4.2,0.5); d,h=22,47; cx,cy=sx(d)+190*(1-u)+120,sy(h)+120*(1-u)+30
        lupa(L,cx,cy,100)
        L.circ(cx,cy,26,REDc); L.text((cx,cy+150),"46 m com DAP 22 cm?",30,SOFTR,stroke=4)
    if t>5.6: ch(L,540,1415,"quem fugiu da nuvem",34,DK,AMBc)
    L.text((540,1450),"exemplo ilustrativo",26,SOFT,False,stroke=3)
def S5(L,t):
    tit(L,"Erro ou árvore real?",335,56,AMBc)
    q=P(t,0.1,.4); L.circ(540,520,30*sc(q,.2,1.1),AMBc); L.text((540,520),"?",40,(40,30,0,255),stroke=0)
    for k,(x0,x1,nm,sub) in enumerate(((50,520,"erro de digitação","valor trocado"),(560,1030,"árvore real","valor correto"))):
        a=0.6+k*0.4
        if t<a: continue
        q=E(t,a,.4); L.line([(540,555),(540+(x0+x1)/2-540 if False else (x0+x1)/2*q+540*(1-q), 560+120*q)],AMBc,5)
        card(L,(x0,700,x1,1080))
        L.text(((x0+x1)/2,770),nm,38,WH,stroke=4)
        if k==0: L.text(((x0+x1)/2,900),"35,0 vira 350",56,SOFTR,stroke=4)
        else: small_tree(L,(x0+x1)/2,1020,170)
        L.text(((x0+x1)/2,1050 if k==0 else 800+0),"" if k==1 else sub,28,SOFT,False,stroke=3)
    if t>2.0:
        q=E(t,2.0,.5); paper(L,540,1230+40*(1-q),300,200)
        L.text((540,1230),"ficha de papel",34,(40,40,30,255),stroke=0)
    if t>3.0: lupa(L,640,1170,70,AMBc)
    if t>4.0: ch(L,540,1420,"confira antes de mudar",34,DK,TEAL)
def S6(L,t):
    tit(L,"Simulação",335,60,AMBc)
    q=P(t,0.1,.4); L.text((540,420),"30 árvores · parcela 10 × 50 m",40,WH,stroke=4)
    x0,x1,y0,y1=90,990,560,740
    L.rrect((x0,y0,x1,y1),6,(20,60,40,255),LN,3)
    L.text((540,y0-30),"50 m",28,SOFT,stroke=3); L.text((x0,y1+34),"10 m (largura)",26,SOFT,False,"lm",3)
    n=0
    for k,(d,(px,py)) in enumerate(zip(DS,PAR)):
        a=0.5+k*0.05
        if t<a: continue
        n+=1; qq=P(t,a,.25); L.circ(x0+px*(x1-x0),y0+py*(y1-y0),max(3,d*0.43)*sc(qq,.2,1.1),(80,200,110,230),WH,2)
    L.text((540,900),f"{n}",int(160),AMBc,stroke=6); L.text((540,1010),"árvores medidas",44,WH,stroke=4)
    if t>2.4: L.text((540,1130),"500 m² = 0,05 ha",56,CYAN,stroke=5)
    L.text((540,1260),"exemplo ilustrativo (simulação)",32,SOFT,False,stroke=3)
BAX0=140; BASC=3.5
def bars(L,t,t0,with_bad=False,tb=0):
    L.line([(BAX0,1050),(BAX0,1330)],SOFT,3)
    for v in (0,100,200): L.text((BAX0+v*BASC,1350),str(v),26,SOFT,False,stroke=3)
    L.text((560,1390),"área basal (m²/ha)",28,SOFT,False,stroke=3)
    if t>t0:
        u=E(t,t0,0.8); w=36.0*BASC*u; L.rrect((BAX0,1080,BAX0+max(w,2),1150),8,CYAN,None)
        if u>0.4: L.text((BAX0+36*BASC+110,1115),vir(36.0*u)+" m²/ha" if u<1 else "36,0 m²/ha",38,CYAN,stroke=4)
    if with_bad and t>tb:
        u=E(t,tb,1.3); w=226.5*BASC*u; L.rrect((BAX0,1200,BAX0+max(w,2),1270),8,REDc,None)
        L.text((min(BAX0+w+10,850) if u<1 else 700,1235),f"{226.5*u:.0f} m²/ha".replace(".",","),38,WH,stroke=4)
def S7(L,t):
    tit(L,"Com os dados certos",335,54,AMBc)
    card(L,(120,430,960,700))
    v=BA_OK*E(t,0.3,1.3); L.text((540,520),vir(v,2)+" m²",110,WH,stroke=6)
    L.text((540,630),"área basal na parcela",36,SOFT,stroke=3)
    if t>2.3:
        q=P(t,2.3,.4); L.text((540,780),"÷ 0,05 ha",int(56*sc(q,.4,1.05)),SOFT,stroke=4)
    if t>3.0: L.text((540,880),"36,0 m²/ha",int(100*sc(P(t,3.0,.4),.3,1.05)),CYAN,stroke=6)
    bars(L,t,3.4)
def S8(L,t):
    tit(L,"Um único DAP trocado",335,52,AMBc)
    x0,x1,y0,y1=90,990,500,680
    L.rrect((x0,y0,x1,y1),6,(20,60,40,255),LN,3)
    for k,(d,(px,py)) in enumerate(zip(DS,PAR)):
        if k==11: continue
        L.circ(x0+px*(x1-x0),y0+py*(y1-y0),max(3,d*0.43),(80,200,110,230),WH,2)
    px,py=PAR[11]; cx,cy=x0+px*(x1-x0),y0+py*(y1-y0)
    grow=E(t,1.6,0.9); R=35*0.43+(350*0.43-35*0.43)*grow
    colr=(80,200,110,230) if grow<0.05 else (235,72,62,160)
    L.circ(cx,cy,R,colr,WH if grow<.05 else REDc,3)
    if t>0.3: L.text((cx,y0-30),("35,0" if t<1.6 else "350"),44,(WH if t<1.6 else SOFTR),stroke=4); 
    if t>0.3 and t<1.6: L.line([(cx,y0-10),(cx,cy-18)],WH,3)
    v=BA_OK+(BA_BAD-BA_OK)*E(t,2.4,1.2)
    L.text((540,860),vir(v,1)+" m² na parcela" if t>2.2 else vir(BA_OK,1)+" m² na parcela",54,WH if t<2.4 else SOFTR,stroke=4)
    bars(L,t,0.0,True,2.6)
def S9(L,t):
    tit(L,"O peso de uma árvore",335,52,AMBc)
    q=P(t,0.2,.5); v=1+(BA_BAD/BA_OK-1)*E(t,0.2,1.0)
    L.text((540,470),"×"+vir(v,1),int(150*sc(q,.3,1.05)),REDc,stroke=7)
    L.text((540,580),"na área basal da parcela",34,SOFT,stroke=3)
    if t>2.6: L.text((540,670),"g = π · d² / 4",int(64*sc(P(t,2.6,.4),.4,1.05)),WH,stroke=5)
    if t>4.6:
        # grade 10x10 de circulos pequenos = circulo grande (10x o diametro)
        r=8.5; gx0=135; gy0=860
        for i in range(10):
            for j in range(10):
                a=4.6+(i+j)*0.02
                if t<a: continue
                L.circ(gx0+j*2*r*1.0+r,gy0+i*2*r*1.0+r,r*sc(P(t,a,.2),.2,1.05),(80,200,110,230),WH,1.5)
        L.text((gx0+85,gy0+215),"100 árvores de 35 cm",28,SOFT,False,stroke=3)
    if t>5.4:
        q=E(t,5.4,0.6); Rb=85*q; L.circ(790,gy0+85,Rb,(235,72,62,150),REDc,5)
        L.text((790,gy0+215),"1 árvore de 350 cm",28,SOFTR,False,stroke=3)
        L.text((540,gy0+85),"=",90,WH,stroke=5)
    if t>7.2: L.text((540,1190),"diâmetro × 10  =  área × 100",50,AMBc,stroke=5)
    if t>8.6: L.text((540,1270),"exemplo ilustrativo (simulação)",30,SOFT,False,stroke=3)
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
    z=1.03+0.04*u; z*=1+0.10*(1-ease(tl/0.45)); rot=0.0; dx=0; dy=0
    if i==0: z*=1+0.06*ease((tl-2.0)/0.4)*(1-ease((tl-2.6)/0.8))
    if i==1: rot=-1.2*math.sin(1.4*tl)
    if i==2 and tl>3.4: z*=1+0.10*ease((tl-3.4)/1.2); 
    if i==3: z*=1+0.05*ease((tl-1.0)/1.5)
    if i==4:
        k=ease((tl-3.2)/0.9)*(1-0.7*ease((tl-5.8)/0.8)); z*=1+0.07*k; dx=30*k; dy=30*k
    if i==5: rot=1.6*math.sin(1.2*tl)
    if i==6: z*=1+0.04*ease((tl-1.5)/1.5)
    if i==8:
        k=ease((tl-0.2)/0.6)*(1-ease((tl-1.9)/0.6)); z*=1+0.20*k; dy=-90*k
    if i==9: z*=1+0.05*ease((tl-7.0)/0.8)
    return z,rot,dx,dy
def xform2(cl,t):
    z,rot,dx,dy=cam(t); a=np.array(cl)
    M=cv2.getRotationMatrix2D((540,900),rot,z); M[1,2]+=60+dy; M[0,2]+=dx
    return Image.fromarray(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),"RGBA")
TRX=["whip","zoomblur","flip","spin","whip","zoomblur","flip","whip","spin","zoomblur"]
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
        sh.save("/tmp/claude-0/-home-claude-sylv-videos/a8d5cb87-2a2c-5ca5-82f9-97da2bf70e4b/scratchpad/sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
