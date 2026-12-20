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

# ---------------- cenas ----------------
def bulge(s,amp=0.05): return amp*math.exp(-((s-1.3)/0.22)**2)
def butt(s): return 0.55*max(0,1-s/2.4)**2
def S0(L,t):
    tit(L,"Onde passa a fita?",340,60)
    cfg=[(190,18,r0,"1"),(540,0,lambda s:r0(s)+butt(s)*0.9,"2"),(890,0,lambda s:r0(s)+bulge(s,0.06),"3")]
    for k,(cx,lean,wf,lab) in enumerate(cfg):
        a=0.15+k*0.35
        if t<a: continue
        q=P(t,a,.5); card(L,(cx-165,480,cx+165,1340))
        if q<0.6: continue
        G=1280; pm=118; bx=cx-40 if lean else cx
        tree_small(L,bx,G,pm,lean,wf,3.4,78)
        L.line([(cx-150,G),(cx+150,G)],(120,90,60,255),8)
        L.circ(cx,540,26,TEAL,None); L.text((cx,540),lab,34,(0,40,40,255),stroke=0)
        # linha de chute subindo e descendo
        s=1.3+1.1*math.sin(t*3.1+k*2.1)*clamp((t-1.2)/0.6)
        y=G-s*pm; L.line([(cx-120,y),(cx+120,y)],ORG,6)
        L.text((cx+105,y-34),"?",56,ORG,stroke=4)
    if t>3.4: L.text((540,1400),"Chuta.",int(84*sc(P(t,3.4,.4),.3,1.1)),WH,stroke=6)
def S1(L,t):
    tit(L,"DAP = 1,30 m do solo",340,52)
    G=1370; pm=205; bx=600
    tree_small(L,bx,G,pm,0,r0,3.4,135); ground(L,G)
    s=1.3*E(t,0.3,1.7); vruler(L,bx-170,G,pm,s)
    if t>0.3:
        v=1.3*E(t,0.3,1.7); L.text((215,G-1.3*pm-70),f"{v:.2f}".replace(".",",")+" m",70,TEAL,stroke=5)
    if t>2.0:
        q=P(t,2.0,.5); y=G-1.3*pm; r=r0(1.3)*pm
        ring(L,bx,y,r*1.05*sc(q,.3,1.05),r*0.3*sc(q,.3,1.05),0,ORG,12)
        L.line([(bx-170,y),(bx-r*1.2,y)],TEAL,4)
    if t>3.6: ch(L,540,1445,"fita em volta do tronco",34)
def S2(L,t):
    tit(L,"Raiz pesa menos ali",340,54)
    G=1360; pm=250; bx=470
    wf=lambda s:0.2+0.3*math.exp(-s/0.45)
    draw_trunk(L,bx,G,pm,0,wf,0,3.0); draw_crown(L,bx,G-3.0*pm-10,120); ground(L,G)
    for k in range(6):
        a=-0.35-k*0.12; L.line([(bx,G+6),(bx+math.cos(math.pi*(0.62+0.15*k))*210,G+30+k*3)],(100,66,40,255),max(4,12-2*k))
    h=3.0*E(t,0.2,1.8)
    if h>0:
        for k in range(30):
            u=k/30
            if u*3.0>h: break
            y0=G-u*3.0*pm; y1=G-(u+1/30)*3.0*pm
            L.rrect((830,y1,880,y0+1),0,(255,140,50,int(230*(1-u)**1.2+20)),None)
        L.text((855,G-3.0*pm-48),"raízes",34,ORG,stroke=4)
    if t>1.0:
        y=G-1.3*pm; L.line([(bx-200,y),(900,y)],TEAL,5)
        L.text((bx-140,y-34),"1,30 m",40,TEAL,stroke=4)
    if t>2.2: ch(L,540,1445,"influência das raízes já é bem menor",32)
def S3(L,t):
    tit(L,"Caso 1: árvore inclinada",340,50)
    G=1370; pm=215; bx=360; lean=22
    tree_small(L,bx,G,pm,lean,r0,3.9,135); ground(L,G)
    # prumo
    L.line([(bx,G),(bx,G-3.2*pm)],(255,255,255,120),3)
    if t>0.3: L.text((bx-8,G-3.2*pm-28),"vertical",28,SOFT,False,stroke=3)
    a=math.radians(lean); px,py=math.cos(a),math.sin(a)
    sm=1.3*E(t,0.8,2.2)
    if sm>0.01:
        off=0.36
        def P_(s): x,y=axis(bx,G,pm,lean,s); return (x-px*off*pm,y-py*off*pm)
        L.line([P_(0),P_(sm)],TEAL,6)
        k=0
        while k*0.1<=sm+1e-6:
            big=(k%5==0); x,y=P_(k*0.1); L.line([(x,y),(x+px*(32 if big else 16),y+py*(32 if big else 16))],TEAL,4); k+=1
        ex,ey=P_(sm); L.text((ex-135,ey-14),f"{sm:.2f}".replace(".",",")+" m",54,TEAL,stroke=5)
    if t>3.2:
        q=P(t,3.2,.5); x,y=axis(bx,G,pm,lean,1.3); r=r0(1.3)*pm*sc(q,.3,1.05)
        ring(L,x,y,r*1.05,r*0.3,a,ORG,12)
    if t>4.2: ch(L,540,1445,"a fita acompanha o tronco",34)
def S4(L,t):
    tit(L,"Caso 2: sapopema",340,56)
    G=1380; pm=190; bx=500
    wf=lambda s:r0(s)+butt(s)
    draw_trunk(L,bx,G,pm,0,wf,0,4.6); draw_crown(L,bx,G-4.6*pm-10,140); ground(L,G)
    for sg in (-1,1):
        for f in (0.5,0.8):
            L.line([(bx+sg*r0(0)*pm*f*0.6,G-0.2*pm),(bx+sg*(wf(0.1)*pm*0.95),G+4)],(70,44,26,255),5)
    y13=G-1.3*pm
    bad=1.0-E(t,2.3,0.6)
    if t>0.8:
        q=P(t,0.8,.4); yy=y13+(G-2.75*pm-y13)*E(t,2.4,1.0)
        colr=REDc if t<2.4 else (TEAL if t<3.4 else (76,230,110,255))
        L.line([(bx-290,yy),(bx+290,yy)],colr,6)
        L.text((bx-215,yy-36),"1,30 m" if t<2.4 else "2,75 m",44,colr,stroke=4)
    if 1.2<t<2.4:
        w=wf(1.3)*pm; xmark(L,bx+w+70,y13,24,REDc,10); L.text((bx+w+215,y13),"dentro da raiz",32,(255,170,160,255),False,stroke=3)
    if t>3.6:
        y=G-2.75*pm; r=wf(2.75)*pm; ring(L,bx,y,r*1.05,r*0.3,0,ORG,12)
        checkm(L,bx+r+80,y,26,(120,240,140,255),11)
    if t>4.6: ch(L,540,1445,"acima da raiz, quando possível",34)
def S5(L,t):
    tit(L,"Caso 3: engrossamento",340,52)
    G=1400; pm=240; bx=540
    amp=0.07*E(t,0.3,1.2)
    wf=lambda s:r0(s)+bulge(s,amp)
    draw_trunk(L,bx,G,pm,0,wf,0,3.55); draw_crown(L,bx,G-3.55*pm-10,125); ground(L,G)
    y=G-1.3*pm
    if t>1.2:
        for (dx,dy,rr) in ((-26,-18,9),(20,10,12),(-8,34,8),(30,-28,7)): L.circ(bx+dx*clamp((t-1.2)/0.5),y+dy,rr,(52,36,24,255))
    if t>1.6:
        q=P(t,1.6,.5); L.line([(bx+260,y-120),(bx+90,y-10)],WH,5); L.poly([(bx+90,y-10),(bx+118,y-30),(bx+122,y-2)],WH)
        L.text((bx+330,y-150),"caroço / doença",36*sc(q,.4,1.05),WH,stroke=4)
    if t>2.8:
        r=wf(1.3)*pm; ring(L,bx,y,r*1.05,r*0.3,0,ORG,12)
        L.text((bx-340,y+6),"valor inflado",38,(255,170,160,255),stroke=4); xmark(L,bx-r-40,y+6,22,REDc,10)
    if t>4.4: ch(L,540,1462 if False else 1455,"não registre o valor inflado",34,DK,REDc)
def S6(L,t):
    tit(L,"Na prática",340,58)
    for k,(cx,nm,sub) in enumerate(((290,"A","usa o valor de baixo"),(790,"B","desconta ~1 cm"))):
        card(L,(cx-235,470,cx+235,1330)); G=1500; pm=290; s0=0.93; s1=3.4
        wf=lambda s:r0(s)+bulge(s,0.05)
        draw_trunk(L,cx,G,pm,0,wf,s0,s1)
        L.circ(cx-165,520,24,TEAL,None); L.text((cx-165,520),nm,30,(0,40,40,255),stroke=0)
        sl=1.3-0.30*E(t,0.9+k*0.3,0.9)
        y=G-sl*pm; r=wf(sl)*pm
        ring(L,cx,y,r*1.05,r*0.3,0,ORG,11)
        if t>1.3 and sl<1.3: L.text((cx+r+90,y),f"{sl:.2f}".replace(".",",")+" m",32,SOFT,False,stroke=3)
        if k==0 and t>3.6: L.text((cx,1285),sub,32,WH,stroke=4)
        if k==1 and t>5.3: L.text((cx,1285),sub,32,WH,stroke=4)
    if t>5.5:
        q=P(t,5.5,.4); pill(L,790,830,"− 1 cm",int(46*sc(q,.4,1.05)),(70,30,10,240),ORG,ORG)
    if t>6.2: ch(L,540,1400,"bom senso de campo",32)
def S7(L,t):
    tit(L,"O peso desse erro",340,56)
    cx,cy=540,790; r1=230; r2=253
    q=P(t,0.2,.6); logsec(L,cx,cy,r1*sc(q,.2,1.0),1.0)
    if t>0.8:
        u=E(t,0.8,0.9)
        L.circ(cx,cy,r2*u,(235,72,62,60),REDc,6)
        L.circ(cx,cy,r1,None,(255,255,255,200),3)
        L.line([(cx,cy),(cx+r1*0.7,cy-r1*0.7)],WH,4); L.text((cx+r1*0.45,cy-r1*0.95),"40 cm",34,WH,stroke=4)
        if t>1.4: L.line([(cx,cy),(cx-r2*0.72,cy+r2*0.69)],REDc,4); L.text((cx-r2*0.8,cy+r2*0.92),"44 cm",34,(255,170,160,255),stroke=4)
    if t>2.3:
        q=P(t,2.3,.5); v=10*E(t,2.3,0.9); L.text((540,1130),"DAP  +"+f"{v:.0f}"+"%",int(70*sc(q,.4,1.05)),TEAL,stroke=5)
    if t>4.8:
        q=P(t,4.8,.5); v=21*E(t,4.8,1.0); L.text((540,1250),"área basal  +"+f"{v:.0f}"+"%",int(70*sc(q,.4,1.05)),ORG,stroke=5)
    if t>3.2: L.text((540,1345),"g = π·d²/4:  0,126 m² para 0,152 m²",34,SOFT,False,stroke=3)
    if t>3.6: L.text((540,1395),"exemplo ilustrativo (40 cm para 44 cm)",30,SOFT,False,stroke=3)
def S8(L,t):
    tit(L,"Senso de campo, não regra",340,50)
    q=P(t,0.2,.5); card(L,(110,470,970,700))
    if q>.6:
        L.text((540,545),"bom senso de campo",46,WH,stroke=4); L.text((540,620),"ajuste prático, sem número fixo",32,SOFT,False,stroke=3)
    if t>1.4:
        q=P(t,1.4,.4); w=int(300*sc(q,.2,1.0)); L.rrect((540-w,770,540+w,850),40,(60,20,16,240),REDc,5); L.text((540,810),"não é regra rígida",int(42*sc(q,.4,1.05)),(255,170,160,255),stroke=3)
    if t>3.4:
        for k,(nm,ic) in enumerate((("Norma",0),("Protocolo do inventário",1))):
            a=3.4+k*0.35
            if t<a: continue
            q=P(t,a,.5); x0=70+k*490; cxm=x0+225; card(L,(x0,930,x0+450,1250),CARD,TEAL)
            L.text((cxm,1030),nm,38 if k==0 else 32,WH,stroke=3)
            checkm(L,cxm,1150,40*sc(q,.3,1.1),(120,240,140,255),14)
        L.text((540,1330),"é o que vale",40,TEAL,stroke=4)
def S9(L,t):
    tit(L,"Anote na ficha de campo",340,50)
    q=P(t,0.15,.5); card(L,(50,470,1030,1180))
    cols=[(150,"Parc."),(290,"Árv."),(430,"Fuste"),(610,"DAP (cm)"),(870,"Obs.")]
    for cx,nm in cols: L.text((cx,545),nm,34,SOFT,stroke=3)
    L.line([(70,590),(1010,590)],LN,3)
    rows=[("P3","12","1","52,0","—"),("P3","13","1","38,5","—"),("P3","14","1","61,0","DAP a 2,6 m")]
    for r,row in enumerate(rows):
        y=680+r*120; a=0.4+r*0.3
        if t<a: continue
        if r==2:
            pulse=0.5+0.5*math.sin(t*8) if t>1.4 else 0
            L.rrect((60,y-50,1020,y+50),14,(255,140,50,int(40+60*pulse)),ORG,4)
        for (cx,_),v in zip(cols,row):
            if r==2 and cx==870:
                n=int(len(v)*E(t,1.2,0.9)); L.text((cx,y),v[:n],36,ORG,stroke=3)
            else: L.text((cx,y),v,40,WH,stroke=3)
    if t>2.3: ch(L,540,1290,"anote a altura de medição",36)
    L.text((540,1380),"exemplo ilustrativo",28,SOFT,False,stroke=3)
def S10(L,t):
    p=P(t,0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),TEAL,stroke=5)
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
    if i==0 and tl>3.7: rot=2.5*math.sin(40*(tl-3.7))*math.exp(-(tl-3.7)*7); z*=1+0.06*ease((tl-3.7)/0.25)
    if i==1: z*=1+0.05*ease((tl-2.0)/1.2)
    if i==3: rot=3*math.sin(math.pi*clamp((tl-0.3)/3.0)); z*=1+0.04*math.sin(math.pi*clamp((tl-0.3)/3.0))
    if i==4: z*=1+0.06*ease((tl-2.2)/1.5)
    if i==5: rot=-1.8*math.sin(1.1*tl)
    if i==7: z*=1+0.05*ease((tl-4.6)/0.6)
    if i==9: z*=1+0.04*ease((tl-1.0)/1.0)
    return z,rot
def xform2(cl,t):
    z,rot=cam(t); a=np.array(cl)
    M=cv2.getRotationMatrix2D((540,900),rot,z); M[1,2]+=60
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
        sh.save("/tmp/sa_sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
