import sys,math,random,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import flbase as B
from flbase import *
from r2 import F,ease,newlayer,comp,T,shadowT,rr,WHITE,GREEN,AMB,logo,W,H
LORA="/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
_lf={}
def FS(sz):
    if sz not in _lf:
        f=ImageFont.truetype(LORA,sz)
        try: f.set_variation_by_name('Bold')
        except Exception: pass
        _lf[sz]=f
    return _lf[sz]
def win(t,a,b,fi=0.25,fo=0.2): return ease((t-a)/fi)*(1-ease((t-(b-fo))/fo))
def pop(t,a,d=0.45):  # overshoot 0..1.. scale
    x=(t-a)/d
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1+1.70158*((x-1)**3)+ (x-1)**2*1.70158 if False else (1-(1-x)**3*math.cos(x*3.0)) 
def bounce(t,a,d=0.5):
    x=(t-a)/d
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1-math.exp(-6*x)*math.cos(10*x)
# ---------- ícones
def lock(d,cx,cy,s,col=(255,255,255,255)):
    d.rounded_rectangle([cx-0.28*s,cy-0.05*s,cx+0.28*s,cy+0.42*s],0.08*s,fill=col)
    d.arc([cx-0.2*s,cy-0.45*s,cx+0.2*s,cy+0.05*s],180,360,fill=col,width=max(4,int(0.1*s)))
def flask(d,cx,cy,s):
    d.polygon([(cx-0.12*s,cy-0.45*s),(cx+0.12*s,cy-0.45*s),(cx+0.12*s,cy-0.1*s),(cx+0.42*s,cy+0.42*s),(cx-0.42*s,cy+0.42*s),(cx-0.12*s,cy-0.1*s)],fill=(255,255,255,235))
    d.polygon([(cx-0.27*s,cy+0.15*s),(cx+0.27*s,cy+0.15*s),(cx+0.4*s,cy+0.4*s),(cx-0.4*s,cy+0.4*s)],fill=(76,175,80,255))
    for (x,y,r) in ((-0.1,0.28,0.05),(0.12,0.22,0.04),(0.0,0.1,0.03)): d.ellipse([cx+(x-r)*s,cy+(y-r)*s,cx+(x+r)*s,cy+(y+r)*s],fill=(255,255,255,255))
def mountain(d,cx,cy,s):
    d.polygon([(cx-0.5*s,cy+0.35*s),(cx-0.15*s,cy-0.25*s),(cx+0.2*s,cy+0.35*s)],fill=(255,255,255,235))
    d.polygon([(cx-0.05*s,cy+0.35*s),(cx+0.25*s,cy-0.1*s),(cx+0.52*s,cy+0.35*s)],fill=(200,230,200,235))
    d.ellipse([cx+0.18*s,cy-0.42*s,cx+0.34*s,cy-0.26*s],fill=(255,193,7,255))
    d.line([cx-0.35*s,cy+0.42*s,cx-0.1*s,cy+0.3*s,cx+0.15*s,cy+0.4*s,cx+0.4*s,cy+0.33*s],fill=(255,193,7,255),width=max(3,int(0.05*s)))
def tree(d,cx,cy,s):
    d.rectangle([cx-0.06*s,cy,cx+0.06*s,cy+0.45*s],fill=(120,82,48,255))
    for (x,y,r) in ((0,-0.12,0.3),(-0.2,0.05,0.22),(0.2,0.05,0.22),(0,-0.32,0.2)):
        d.ellipse([cx+(x-r)*s,cy+(y-r)*s,cx+(x+r)*s,cy+(y+r)*s],fill=(76,175,80,255))
def pickaxe(d,hx,hy,L,ang,w=10,col=(160,165,172,255)):
    tx=hx+L*math.sin(ang); ty=hy-L*math.cos(ang)
    bx=hx-0.25*L*math.sin(ang); by=hy+0.25*L*math.cos(ang)
    d.line([bx,by,tx,ty],fill=(140,96,56,255),width=w)
    pts=[]
    for k in range(-6,7):
        a=k/6.0; px=tx+a*0.45*L*math.cos(ang); py=ty+a*0.45*L*math.sin(ang)-(1-a*a)*0.12*L*(-1)*0
        py+= (a*a)*0.18*L*math.cos(ang)*0.0
        pts.append((px+ (a*a)*0.12*L*math.sin(ang)*-1, py+(a*a)*0.12*L*math.cos(ang)))
    d.line(pts,fill=col,width=w+6,joint="curve")
def miner(d,cx,by,h,t,swing=True):
    d.rounded_rectangle([cx-0.15*h,by-0.3*h,cx-0.02*h,by],8,fill=(36,48,66,255))
    d.rounded_rectangle([cx+0.02*h,by-0.3*h,cx+0.15*h,by],8,fill=(36,48,66,255))
    d.rounded_rectangle([cx-0.2*h,by-0.66*h,cx+0.2*h,by-0.26*h],14,fill=(255,140,0,255))
    d.rectangle([cx-0.2*h,by-0.5*h,cx+0.2*h,by-0.46*h],fill=(255,255,255,255))
    d.ellipse([cx-0.14*h,by-0.9*h,cx+0.14*h,by-0.62*h],fill=(236,190,150,255))
    d.ellipse([cx-0.07*h,by-0.8*h,cx-0.03*h,by-0.74*h],fill=(30,30,30,255)); d.ellipse([cx+0.03*h,by-0.8*h,cx+0.07*h,by-0.74*h],fill=(30,30,30,255))
    d.arc([cx-0.06*h,by-0.76*h,cx+0.06*h,by-0.68*h],20,160,fill=(120,50,40,255),width=3)
    d.pieslice([cx-0.17*h,by-1.0*h,cx+0.17*h,by-0.72*h],180,360,fill=(255,214,0,255))
    d.rectangle([cx-0.19*h,by-0.87*h,cx+0.19*h,by-0.84*h],fill=(240,190,0,255))
    d.ellipse([cx-0.03*h,by-0.96*h,cx+0.03*h,by-0.9*h],fill=(255,255,255,255))
    ang=(math.sin(t*7)*0.55+0.35) if swing else 0.3
    hx,hy=cx+0.3*h,by-0.5*h
    d.line([cx+0.18*h,by-0.6*h,hx,hy],fill=(255,140,0,255),width=int(0.1*h))
    d.ellipse([hx-0.05*h,hy-0.05*h,hx+0.05*h,hy+0.05*h],fill=(236,190,150,255))
    pickaxe(d,hx,hy,0.7*h,ang,w=max(6,int(0.04*h)))
def rock(d,x,y,r,seed):
    rn=random.Random(seed); pts=[]
    for i in range(8):
        a=i/8*2*math.pi; rr_=r*rn.uniform(0.7,1.05); pts.append((x+math.cos(a)*rr_,y+math.sin(a)*rr_*0.8))
    d.polygon(pts,fill=(96,100,110,255)); d.polygon([(x+(px-x)*0.6-r*0.12,y+(py-y)*0.6-r*0.12) for px,py in pts],fill=(138,142,152,255))
    for _ in range(3):
        vx=x+rn.uniform(-0.4,0.4)*r; vy=y+rn.uniform(-0.3,0.3)*r; d.ellipse([vx-r*0.14,vy-r*0.1,vx+r*0.14,vy+r*0.1],fill=(190,92,52,255))
def sparkle(d,x,y,r,a):
    if a<=0: return
    c=(255,240,170,int(255*a)); d.polygon([(x,y-r),(x+r*0.22,y-r*0.22),(x+r,y),(x+r*0.22,y+r*0.22),(x,y+r),(x-r*0.22,y+r*0.22),(x-r,y),(x-r*0.22,y-r*0.22)],fill=c)
def seal(d,cx,cy,r,txt="UNIÃO"):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(26,62,128,255),outline=(255,255,255,255),width=7)
    d.ellipse([cx-r*0.82,cy-r*0.82,cx+r*0.82,cy+r*0.82],outline=(255,215,90,255),width=4)
    T(d,(cx,cy+8),txt,F(int(r*0.42)),(255,255,255,255))
    for k in range(5):
        a=-math.pi/2+k*2*math.pi/5; x=cx+math.cos(a)*r*0.58; y=cy-r*0.45+0*k
    sx,sy=cx,cy-r*0.45; rr_=r*0.17; pts=[]
    for k in range(10):
        a=-math.pi/2+k*math.pi/5; q=rr_ if k%2==0 else rr_*0.45; pts.append((sx+math.cos(a)*q,sy+math.sin(a)*q))
    d.polygon(pts,fill=(255,215,90,255))
def flona_mini(d,cx,cy,wpx,p=1.0,fill=True,col=(255,193,7)):
    x0,y0=FLP[:,0].min(),FLP[:,1].min(); x1,y1=FLP[:,0].max(),FLP[:,1].max()
    k=wpx/(x1-x0); pts=[(cx+(x-(x0+x1)/2)*k,cy-(y-(y0+y1)/2)*k) for x,y in FLP]
    n=max(2,int(len(pts)*min(1,p))); pp=pts[:n]
    if fill and p>=1: d.polygon(pts,fill=col+(90,))
    d.line(pp+([pp[0]] if p>=1 else []),fill=col+(255,),width=6,joint="curve")
    return pts[n-1]
def pillc(im,cx,cy,txt,col,a,w=None,fs=44,strike=0.0):
    l,d=newlayer(); f=F(fs); w=w or int(f.getlength(txt))+80
    rr(d,(cx-w//2,cy-44,cx+w//2,cy+44),44,col+(235,),(255,255,255,200),3); T(d,(cx,cy),txt,f,WHITE+(255,))
    if strike>0:
        x1=cx-w//2-12; d.line([x1,cy,x1+(w+24)*strike,cy],fill=(255,70,60,255),width=9)
    comp(im,l,a)
def card(d,box,fill=(14,30,18,225),line=(120,190,125,255),r=34): rr(d,box,r,fill,line,3)
def xmark(d,cx,cy,s,col=(255,90,80,255),w=10):
    d.line([cx-s,cy-s,cx+s,cy+s],fill=col,width=w); d.line([cx-s,cy+s,cx+s,cy-s],fill=col,width=w)
def check(d,cx,cy,s,col=(120,230,120,255),w=12):
    d.line([cx-s,cy,cx-s*0.3,cy+s*0.7,cx+s,cy-s*0.7],fill=col,width=w,joint="curve")
# ---------- legendas (estilo referência: sem caixa, contorno)
def subs2(im,t):
    for (a,b,s) in SUBS:
        if a<=t<=b+0.05 and not (a==0.0) and a<67.0:
            fs=46 if len(s)<80 else 42; l,d=newlayer(); f=F(fs); lines=wrap(s,f,940); y0=1650-(len(lines)-1)*30
            for i,ln in enumerate(lines): d.text((540,y0+i*60),ln,font=f,fill=(255,255,255,255),anchor="mm",stroke_width=6,stroke_fill=(0,0,0,235))
            comp(im,l,min(1,(t-a)/0.12)); return
# ---------- transições
TC=[11.62,23.10,29.66,36.32,46.85,57.15,64.15]
def wipe(im,t):
    for tc in TC:
        dur=0.55; u=(t-(tc-dur/2))/dur
        if 0<=u<=1:
            l,d=newlayer(); bw=1500; sl=360
            x=-bw-sl+(W+bw+2*sl)*ease(u)*1.0
            d.polygon([(x,0),(x+bw+sl,0),(x+bw,H),(x-sl+sl,H)] if False else [(x+sl,0),(x+bw+sl,0),(x+bw,H),(x,H)],fill=(5,12,7,255))
            d.line([(x+bw+sl,0),(x+bw,H)],fill=(255,193,7,255),width=10)
            comp(im,l); 

# ---------- cenas
def sceneB(im,t):
    a=win(t,11.62,23.1)
    if a<=0: return
    l,d=newlayer(); s1=bounce(t,11.7,0.6)
    y=470-int((1-min(1,s1))*120)
    card(d,(90,y,990,y+290),(30,36,32,235),(170,180,172,255)); lock(d,210,y+145,100)
    T(d,(620,y+100),"PROTEÇÃO INTEGRAL",F(52),WHITE+(255,)); T(d,(620,y+180),"só uso indireto da natureza",F(36,False),AMB+(255,))
    comp(im,l,a)
    a2=win(t,16.3,23.1)
    if a2>0:
        l,d=newlayer(); p=bounce(t,16.4,0.5)
        pw=640; rr(d,(540-pw//2,840,540+pw//2,930),44,(40,60,44,240),(255,255,255,210),3)
        xmark(d,540-pw//2+60,885,16,w=9); T(d,(580,885),"não consome os recursos",F(38),WHITE+(255,))
        comp(im,l,a2*min(1,p))
    for k,(a0,txt,ic) in enumerate(((20.4,("Pesquisa","científica"),flask),(20.95,("Turismo","ecológico"),mountain))):
        aa=win(t,a0,23.1)
        if aa>0:
            l,d=newlayer(); p=bounce(t,a0,0.55); x0=90+k*470; y0=1010+int((1-min(1,p))*60)
            card(d,(x0,y0,x0+430,y0+330),(14,40,22,235),(120,200,130,255)); ic(d,x0+215,y0+110,130)
            T(d,(x0+215,y0+235),txt[0],F(40),WHITE+(255,)); T(d,(x0+215,y0+282),txt[1],F(40),WHITE+(255,))
            comp(im,l,aa)
def sceneC(im,t):
    a=win(t,23.1,29.66)
    if a<=0: return
    l,d=newlayer(); p=bounce(t,23.2,0.6); y=470-int((1-min(1,p))*100)
    card(d,(90,y,990,y+240),(26,80,40,240),(160,230,170,255)); 
    d.ellipse([150,y+60,270,y+180],fill=(255,255,255,255)); d.polygon([(175,y+150),(245,y+85),(245,y+110),(205,y+150)],fill=(46,125,50,255))
    T(d,(650,y+85),"FLONA DE CARAJÁS",F(48),WHITE+(255,)); T(d,(650,y+155),"USO SUSTENTÁVEL",F(54),AMB+(255,))
    comp(im,l,a)
    for k,(a0,txt,kind) in enumerate(((26.35,"Conservação","t"),(27.45,"Uso dos recursos","p"))):
        aa=win(t,a0,29.66)
        if aa>0:
            l,d=newlayer(); p=bounce(t,a0,0.55); x0=90+k*520; y0=870+int((1-min(1,p))*60)
            card(d,(x0,y0,x0+370,y0+420),(14,40,22,235),(120,200,130,255))
            if kind=="t": tree(d,x0+185,y0+150,230)
            else: pickaxe(d,x0+150,y0+250,200,0.6,w=14); rock(d,x0+250,y0+250,60,5)
            T(d,(x0+185,y0+350),txt,F(36 if kind=="t" else 34),WHITE+(255,))
            comp(im,l,aa)
    aa=win(t,27.0,29.66)
    if aa>0:
        l,d=newlayer(); s=bounce(t,27.0,0.4); r=int(46*s)
        d.ellipse([540-r-0,1080-r,540+r,1080+r],fill=(255,193,7,255)); d.rectangle([540-r*0.5,1080-5,540+r*0.5,1080+5],fill=(20,30,20,255)); d.rectangle([540-5,1080-r*0.5,540+5,1080+r*0.5],fill=(20,30,20,255)); comp(im,l,aa)
def sceneD(im,t):
    a=win(t,29.66,36.32)
    if a<=0: return
    l,d=newlayer(); p=bounce(t,29.8,0.6)
    flona_mini(d,540,470,440,1.0,True)
    T(d,(540,262),"SOLO · FLONA",F(40),WHITE+(255,)) 
    comp(im,l,a)
    l,d=newlayer(); by=int(780+(1-min(1,p))*500)
    rr(d,(90,by,990,by+520),30,(86,58,36,255),(140,100,64,255),4)
    d.rectangle([90,by,990,by+50],fill=(60,120,50,255))
    rn=random.Random(3)
    for i,(rx,ry,rs) in enumerate(((220,110,62),(420,300,70),(700,150,58),(840,360,66),(330,420,48),(600,400,52))):
        rock(d,rx+90,by+ry,rs,i+1)
        sparkle(d,rx+90+rs*0.4,by+ry-rs*0.5,26,0.5+0.5*math.sin(t*5+i))
    T(d,(240,by+95),"SUBSOLO",F(38),WHITE+(255,))
    comp(im,l,a)
    aa=win(t,31.0,36.32)
    if aa>0:
        pillc(im,540,700,"QUEM CUIDA DA TERRA",(90,98,92),aa,strike=ease((t-32.0)/0.4))
    if t>=33.7:
        l,d=newlayer(); q=min(1,(t-33.7)/0.5); yy=-200+(1030+200)*ease(q)
        if q>=1: yy=1030+ (-18*math.exp(-8*(t-34.2))*math.cos(18*(t-34.2)))
        seal(d,540,int(yy),120); comp(im,l,win(t,33.7,36.32,0.1,0.2))
        if t>=34.3:
            l,d=newlayer(); card(d,(90,1360,990,1500),(10,20,40,235),(255,215,90,255))
            T(d,(540,1405),"Constituição, art. 20",F(34,False),WHITE+(255,)); T(d,(540,1458),"O minério é da União",F(50),AMB+(255,)); comp(im,l,win(t,34.3,36.32,0.25,0.2))
def sceneE(im,t):
    a=win(t,36.32,46.85)
    if a<=0: return
    l,d=newlayer()
    T(d,(540,430),"A MINERAÇÃO CHEGOU PRIMEIRO",F(46),WHITE+(255,))
    q=ease((t-36.6)/1.6); d.line([140,860,140+800*q,860],fill=(255,255,255,255),width=8)
    comp(im,l,a)
    for (x,a0,yr,lab) in ((300,39.5,"1985",("Vale começa","a minerar")),(780,42.9,"1998",("Decreto de criação","da Flona"))):
        aa=win(t,a0,46.85)
        if aa>0:
            l,d=newlayer(); p=bounce(t,a0,0.5); r=int(26*min(1.3,p))
            d.ellipse([x-r,860-r,x+r,860+r],fill=(255,193,7,255),outline=(255,255,255,255),width=5)
            sc=1+1.2*max(0,1-(t-a0)/0.7); f=FS(int(130*sc if sc<1.01 else 130)) if False else FS(130)
            d.text((x,1030),yr,font=f,fill=(255,255,255,255),anchor="mm",stroke_width=3,stroke_fill=(0,0,0,150))
            T(d,(x,1140),lab[0],F(34),AMB+(255,)); T(d,(x,1183),lab[1],F(34),AMB+(255,))
            comp(im,l,aa)
    aa=win(t,39.55,46.85)
    if aa>0:
        l,d=newlayer(); miner(d,300,840,250,t); T(d,(300,548),"VALE",F(44),AMB+(255,)) 
        d.rounded_rectangle([225,580,375,640],14,outline=(255,255,255,255),width=0); comp(im,l,aa*min(1,(t-39.55)/0.3))
    aa=win(t,42.95,46.85)
    if aa>0:
        l,d=newlayer(); p=min(1,(t-43.0)/2.0); flona_mini(d,780,700,240,ease(p),True); comp(im,l,aa)
    aa=win(t,44.6,46.85)
    if aa>0:
        l,d=newlayer(); T(d,(540,925),"13 anos depois",F(34,False),AMB+(255,)); d.line([330,895,750,895],fill=(255,193,7,255),width=3); comp(im,l,aa)
def sceneF(im,t):
    a=win(t,46.85,57.15)
    if a<=0: return
    l,d=newlayer(); p=bounce(t,46.95,0.6); y=360+int((1-min(1,p))*200)
    rr(d,(80,y,1000,y+990),24,(246,240,224,255),(120,100,70,255),4)
    d.text((540,y+70),"DECRETO Nº 2.486",font=FS(60),fill=(40,30,20,255),anchor="mm")
    d.text((540,y+140),"2 de fevereiro de 1998",font=F(34,False),fill=(90,70,40,255),anchor="mm")
    d.line([140,y+190,940,y+190],fill=(120,100,70,255),width=3)
    comp(im,l,a)
    items=((47.8,"Art. 3º","Atividades de mineração já existentes continuam"),(51.1,"Art. 2º","A lavra entra nos objetivos de manejo"),(54.0,"Art. 4º","Áreas de mineração viram zonas de mineração"))
    for k,(a0,art,txt) in enumerate(items):
        aa=win(t,a0,57.15)
        if aa>0:
            l,d=newlayer(); yy=y+240+k*260; q=ease((t-a0-0.1)/0.5)
            d.rounded_rectangle([120,yy,120+int(760*q)+60,yy+190],20,fill=(255,224,102,255))
            d.text((160,yy+50),art,font=F(40),fill=(30,60,30,255),anchor="lm")
            lines=wrap(txt,F(36,False),700)
            for i,ln in enumerate(lines): d.text((160,yy+105+i*44),ln,font=F(36,False),fill=(30,30,30,255),anchor="lm")
            comp(im,l,aa)
def sceneG(im,t):
    a=win(t,57.15,64.15)
    if a<=0: return
    q=(t-57.5)
    l,d=newlayer()
    if q>0:
        sc=1+2.0*max(0,1-q/0.25); al=min(1,q/0.12)
        st=Image.new("RGBA",(900,300),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle([10,10,890,290],30,outline=(235,50,45,255),width=14); T(sd,(450,110),"LICENCIAMENTO",F(92),(235,50,45,255)); T(sd,(450,210),"AMBIENTAL",F(92),(235,50,45,255))
        st=st.rotate(8,expand=True,resample=Image.BICUBIC); st=st.resize((int(st.width*sc),int(st.height*sc)),Image.LANCZOS)
        al_im=st.getchannel("A").point(lambda v:int(v*al)); st.putalpha(al_im)
        l.alpha_composite(st,(540-st.width//2,560-st.height//2))
    comp(im,l,a)
    for k,(a0,txt,sub) in enumerate(((59.8,"Licenciamento ambiental",None),(61.6,"Plano de manejo",None),(62.9,"Gestão: ICMBio",None))):
        aa=win(t,a0,64.15)
        if aa>0:
            l,d=newlayer(); p=bounce(t,a0,0.45); yy=860+k*150+int((1-min(1,p))*50)
            card(d,(130,yy,950,yy+120),(14,40,22,235),(120,200,130,255)); check(d,200,yy+60,28) if k<2 else d.ellipse([172,yy+34,228,yy+86],outline=(120,230,120,255),width=8)
            d.text((270,yy+60),txt,font=F(46),fill=(255,255,255,255),anchor="lm"); comp(im,l,aa)
def sceneH(im,t):
    a=win(t,64.15,68.9,0.25,0.01)
    if a<=0: return
    l,d=newlayer()
    p=bounce(t,64.3,0.5); d.text((540,600),"LEGAL",font=FS(int(150*max(0.3,min(1.1,p)))),fill=(255,255,255,255),anchor="mm",stroke_width=4,stroke_fill=(0,0,0,170))
    q=bounce(t,65.5,0.5)
    if q>0:
        r=int(50*min(1.2,q)); cx,cy=540,790
        d.line([cx-r,cy-r*0.45,cx+r,cy-r*0.45],fill=(255,193,7,255),width=14); d.line([cx-r,cy+r*0.45,cx+r,cy+r*0.45],fill=(255,193,7,255),width=14); d.line([cx-r*0.5,cy+r*1.1,cx+r*0.5,cy-r*1.1],fill=(255,193,7,255),width=14)
    q=bounce(t,65.9,0.5)
    if q>0: d.text((540,980),"SEM IMPACTO",font=FS(int(110*max(0.3,min(1.1,q)))),fill=(255,255,255,255),anchor="mm",stroke_width=4,stroke_fill=(0,0,0,170))
    comp(im,l,a)
    if t>=67.2:
        l,d=newlayer(); p=bounce(t,67.2,0.5); y=1400-int((1-min(1,p))*60)
        rr(d,(110,y-70,970,y+70),70,GREEN+(255,),(255,255,255,255),4); T(d,(540,y-10),"Curta e siga o perfil",F(52),WHITE+(255,)); T(d,(540,y+36),"@sylv_solutions",F(30,False),(235,250,235,255)); comp(im,l,min(1,p))
def frame_full(t):
    B.MAPA[0]=1-ease((t-11.3)/0.4) if t<30 else (ease((t-64.3)/0.5) if t>64 else 0)
    if t>=64.3: B.MAPA[0]=ease((t-64.3)/0.5)*0.0
    im=B.frame_map(t)
    # zoom-punch na troca de cena
    for tc in TC:
        pass
    sceneB(im,t); sceneC(im,t); sceneD(im,t); sceneE(im,t); sceneF(im,t); sceneG(im,t); sceneH(im,t)
    wipe(im,t)
    subs2(im,t)
    im.alpha_composite(logo,((W-logo.width)//2,40))
    return im
if __name__=="__main__":
    m=sys.argv[1]
    if m=="frames":
        ts=[float(x) for x in sys.argv[2].split(",")]
        ims=[frame_full(x).convert("RGB").resize((360,640)) for x in ts]
        sh=Image.new("RGB",(360*6,640*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*360,(i//6)*640))
        sh.save("/tmp/fl2_sheet.png")
    else:
        dur=68.75; out=sys.argv[2]; aud=sys.argv[3]; n=int(dur*30)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",aud,"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
