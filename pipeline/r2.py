import sys,subprocess,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; FR="/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf"
_fc={}
def F(s,b=True):
    k=(s,b)
    if k not in _fc: _fc[k]=ImageFont.truetype(FB if b else FR,s)
    return _fc[k]
GREEN=(76,175,80);LIGHT=(232,245,233);AMB=(255,193,7);WHITE=(255,255,255);GREY=(150,175,152);CARD=(20,44,26)
LV={"S3":dict(col=(46,160,60),t="Árvores e palmeiras grandes",rng="DAP ≥ 40 cm",dims="10 × 50 m",w=50,h=10),
"S2":dict(col=(139,195,74),t="Árvores de porte médio",rng="DAP de 20 a < 40 cm",dims="10 × 20 m",w=20,h=10),
"S1":dict(col=(220,220,60),t="Árvores jovens e arbustos",rng="DAP de 5 a < 20 cm",dims="10 × 10 m",w=10,h=10),
"R3":dict(col=(255,167,38),t="Regeneração alta",rng="DAP < 5 cm · altura ≥ 1,5 m",dims="5 × 5 m",w=5,h=5),
"R2":dict(col=(255,112,67),t="Arbustos e subarbustos",rng="altura de 10 cm a 1,5 m",dims="2 × 2 m",w=2,h=2),
"R1":dict(col=(186,104,200),t="Mudas, gramíneas e ervas",rng="altura < 10 cm",dims="1 × 1 m",w=1,h=1)}
ORDER=["S3","S2","S1","R3","R2","R1"]
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def pr(t,a,d=0.6): return ease((t-a)/d)
# ---------- background
def make_bg():
    y=np.linspace(0,1,H)[:,None,None]
    top=np.array([9,22,13]);bot=np.array([18,44,26])
    arr=(top+(bot-top)*y)*np.ones((H,W,3))
    im=Image.fromarray(arr.astype('uint8'))
    d=ImageDraw.Draw(im,"RGBA"); rnd=random.Random(3)
    for i in range(26):  # forest silhouettes bottom
        x=rnd.randint(-40,W+40); h=rnd.randint(250,520); w=rnd.randint(18,34)
        d.rectangle([x-w//2,H-h,x+w//2,H],fill=(8,20,11,200))
        d.ellipse([x-90,H-h-90,x+90,H-h+90],fill=(8,22,12,170))
    im=im.filter(ImageFilter.GaussianBlur(5))
    return im
BG=make_bg()
logo=Image.open('/mnt/user-data/uploads/17d84e9f-image.png').convert('RGBA'); logo=logo.crop(logo.getbbox()); logo.thumbnail((190,95),Image.LANCZOS)
def newlayer(): 
    l=Image.new("RGBA",(W,H),(0,0,0,0)); return l,ImageDraw.Draw(l)
def comp(base,layer,a=1.0):
    if a<=0: return base
    if a<1:
        al=layer.getchannel("A").point(lambda v:int(v*a)); layer=layer.copy(); layer.putalpha(al)
    base.alpha_composite(layer); return base
def T(d,xy,s,f,c,anchor="mm"): d.text(xy,s,font=f,fill=c,anchor=anchor)
def shadowT(d,xy,s,f,c,anchor="mm"):
    d.text((xy[0]+2,xy[1]+3),s,font=f,fill=(0,0,0,170),anchor=anchor); d.text(xy,s,font=f,fill=c,anchor=anchor)
def rr(d,box,r,fill,outline=None,w=2): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
# ---------- sprites
def radial(size,c1,c2):
    n=size; yy,xx=np.mgrid[0:n,0:n]; r=np.sqrt((xx-n*0.4)**2+(yy-n*0.35)**2)/(n*0.7); r=np.clip(r,0,1)[...,None]
    a=np.array(c1)*(1-r)+np.array(c2)*r
    return Image.fromarray(a.astype('uint8'))
_s={}
def crown(rpx,col=(46,125,50)):
    k=("c",rpx,col)
    if k in _s: return _s[k]
    S=4; R=max(rpx,3); n=int(R*2*S*1.25)+8; c0=n/2
    im=Image.new("RGBA",(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); rnd=random.Random(int(R*13)+col[1])
    def sh(f): return tuple(max(0,min(255,int(v*f))) for v in col)+(255,)
    # sombra projetada
    d.ellipse([c0-R*S*0.95+R*S*0.18,c0-R*S*0.95+R*S*0.25,c0+R*S*0.95+R*S*0.18,c0+R*S*0.95+R*S*0.25],fill=(0,0,0,70))
    nl=11; lobes=[]
    for i in range(nl):
        a=2*math.pi*i/nl+rnd.uniform(-0.2,0.2); dist=R*S*rnd.uniform(0.45,0.62); rad=R*S*rnd.uniform(0.40,0.52)
        lobes.append((c0+math.cos(a)*dist,c0+math.sin(a)*dist,rad))
    lobes.append((c0,c0,R*S*0.62))
    for (x,y,r) in lobes: d.ellipse([x-r,y-r,x+r,y+r],fill=sh(0.62))           # base escura
    for (x,y,r) in lobes:                                                       # camadas mais claras (luz do canto sup. esq.)
        for f,off in ((0.82,0.0),(0.62,0.12),(0.38,0.2)):
            rr_=r*f; d.ellipse([x-rr_-r*off,y-rr_-r*off,x+rr_-r*off,y+rr_-r*off],fill=sh(0.75+0.45*(1-f)))
    for _ in range(int(R*3)):  # folhagem em pontos claros/escuros
        a=rnd.uniform(0,6.28); dist=rnd.uniform(0,R*S*0.92); x=c0+math.cos(a)*dist; y=c0+math.sin(a)*dist; q=rnd.uniform(2,4)*S/2
        d.ellipse([x-q,y-q,x+q,y+q],fill=sh(rnd.choice([0.55,1.25,1.4])))
    d.ellipse([c0-2*S,c0-2*S,c0+2*S,c0+2*S],fill=(60,40,22,255))  # tronco no centro
    im=im.resize((n//S,n//S),Image.LANCZOS); _s[k]=im; return im
def side_tree(hpx,wtrunk,crown_r,col=(40,120,48),seed=1):
    k=("t",hpx,wtrunk,crown_r,col,seed)
    if k in _s: return _s[k]
    S=2; Wd=int((crown_r*2+60)*S); Hd=int((hpx+crown_r*0.4)*S)
    im=Image.new("RGBA",(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(im); cx=Wd//2
    tw=wtrunk*S; ty=Hd
    # trunk with shading columns
    top=int(Hd-hpx*S+crown_r*S*0.5)
    for i in range(int(tw)):
        f=i/tw; sh=0.55+0.55*math.sin(f*math.pi)*(1.0-0.3*f)
        c=(int(110*sh),int(76*sh),int(44*sh),255)
        x=cx-tw/2+i; d.line([x,ty,x,top],fill=c,width=1)
    rnd=random.Random(seed)
    for j in range(int(hpx/10)):
        y=ty-rnd.random()*(ty-top); x=cx-tw/2+rnd.random()*tw
        d.line([x,y,x+rnd.uniform(-3,3),y+rnd.uniform(8,20)*S/2],fill=(60,40,22,170),width=2)
    # root flare
    d.polygon([(cx-tw/2-10*S,ty),(cx-tw/2,ty-30*S),(cx+tw/2,ty-30*S),(cx+tw/2+10*S,ty)],fill=(90,62,36,255))
    # branches
    for sgn in (-1,1):
        d.line([cx,top+60*S,cx+sgn*crown_r*S*0.55,top-crown_r*S*0.1],fill=(95,66,38,255),width=int(tw*0.35))
    # canopy blobs
    cc=crown_r*S
    for (ox,oy,rad) in [(0,-0.1,1.0),(-0.55,0.15,0.62),(0.55,0.15,0.62),(-0.25,-0.5,0.6),(0.3,-0.45,0.62)]:
        c=crown(int(rad*crown_r),col); c2=c.resize((c.width*S,c.height*S),Image.LANCZOS)
        im.alpha_composite(c2,(int(cx+ox*cc-c2.width/2),int(top-cc*0.2+oy*cc-c2.height/2)))
    im=im.resize((Wd//S,Hd//S),Image.LANCZOS); _s[k]=im; return im
def xsection(r,seed=2):
    k=("x",r)
    if k in _s: return _s[k]
    S=3; n=int(r*2*S)+10; im=Image.new("RGBA",(n,n),(0,0,0,0)); d=ImageDraw.Draw(im)
    rnd=random.Random(seed)
    d.ellipse([2,2,n-2,n-2],fill=(92,62,34,255))
    rings=max(3,int(r/9))
    for i in range(rings,0,-1):
        rad=(n/2-6)*i/rings; sh=int(190-i*(60/rings)); 
        d.ellipse([n/2-rad,n/2-rad,n/2+rad,n/2+rad],fill=(sh,int(sh*0.72),int(sh*0.45),255),outline=(110,76,42,255),width=2)
    d.ellipse([n/2-4,n/2-4,n/2+4,n/2+4],fill=(80,52,28,255))
    im=im.resize((n//S,n//S),Image.LANCZOS); _s[k]=im; return im
# ---------- plant dataset (vista de cima), plot vertical 10 m x 50 m ; y=0 bottom (corner)
MX0,MY0,MPX=70,310,20   # map left, top, px/m   -> 200 x 1000
def mp(xm,ym): return (MX0+xm*MPX, MY0+1000-ym*MPX)
rnd=random.Random(11)
TREES=[]
def addt(n,dlo,dhi,xr,yr):
    for _ in range(n): TREES.append((rnd.uniform(*xr),rnd.uniform(*yr),rnd.uniform(dlo,dhi)))
addt(5,44,80,(1.2,8.8),(21,48.5))   # S3 fora do S2
addt(2,44,70,(1.2,8.8),(2,18.5))
addt(6,22,38,(0.8,9.2),(0.8,19))     # S2 dentro
addt(4,22,38,(0.8,9.2),(21,49))      # S2 fora (não medidas)
addt(6,6,19,(0.5,9.5),(0.5,9.5))     # S1 dentro
addt(5,6,19,(0.5,9.5),(11,49))       # S1 fora
def inside(k,x,y):
    c=LV[k]; return x<=c["h"] and y<=c["w"]
def tcls(dap): return "S3" if dap>=40 else "S2" if dap>=20 else "S1"
PLANTS={"R3":[(rnd.uniform(0.3,4.7),rnd.uniform(0.3,4.7)) for _ in range(5)],
 "R2":[(rnd.uniform(0.3,1.7),rnd.uniform(0.3,1.7)) for _ in range(5)],
 "R1":[(rnd.uniform(0.15,0.85),rnd.uniform(0.15,0.85)) for _ in range(6)]}
def draw_map(base,t,t0,active=None,show=ORDER,focus=None,a=1.0,labels=True,growth=1.0,treevis=1.0,pulse=0):
    l,d=newlayer()
    x0,y0=MX0,MY0; w,h=200,1000
    # ground
    d.rectangle([x0,y0,x0+w,y0+h],fill=(30,62,32,255))
    rnd2=random.Random(5)
    for i in range(240):
        gx=x0+rnd2.random()*w; gy=y0+rnd2.random()*h; d.ellipse([gx-3,gy-2,gx+3,gy+2],fill=(38,78,40,255))
    # subparcels (nested at bottom-left corner)
    for k in ORDER[1:]:
        if k in show:
            c=LV[k]; rw=c["h"]*MPX; rh=c["w"]*MPX
            bx0,by1=x0,y0+h; 
            on=(k==active)
            fillc=c["col"]+((120,) if on else (45,))
            d.rectangle([bx0,by1-rh,bx0+rw,by1],fill=fillc,outline=c["col"]+(255,),width=4 if on else 2)
    # trees
    for (xm,ym,dap) in TREES:
        px,py=mp(xm,ym); cl=tcls(dap); r=8+dap*0.42
        c=crown(int(r),(34,110,44) if cl!="S1" else (60,140,52))
        on_active=False; dim=False
        if active in ("S3","S2","S1"):
            ok=(cl==active and inside(active,xm,ym))
            out=(cl==active and not inside(active,xm,ym))
            on_active=ok; dim=not (ok or out)
        if dim:
            c=c.copy(); c.putalpha(c.getchannel("A").point(lambda v:int(v*0.25)))
        d.bitmap if False else None
        l.alpha_composite(c,(int(px-c.width/2),int(py-c.height/2))) if treevis>0 else None
        if on_active:
            rr_=r+6+pulse*3; d.ellipse([px-rr_,py-rr_,px+rr_,py+rr_],outline=AMB+(255,),width=3)
        if active in ("S3","S2","S1") and cl==active and not inside(active,xm,ym):
            q=7; d.line([px-q,py-q,px+q,py+q],fill=(255,90,80,255),width=4); d.line([px-q,py+q,px+q,py-q],fill=(255,90,80,255),width=4)
    for k in ("R3","R2","R1"):
        if k in show:
            for (xm,ym) in PLANTS[k]:
                px,py=mp(xm,ym); r={"R3":7,"R2":4,"R1":2.5}[k]
                d.ellipse([px-r,py-r,px+r,py+r],fill=(150,230,120,255),outline=(20,70,25,255))
                if active==k: d.ellipse([px-r-5,py-r-5,px+r+5,py+r+5],outline=AMB+(255,),width=2)
    d.rectangle([x0,y0,x0+w,y0+h],outline=WHITE+(255,),width=5)
    if labels:
        T(d,(x0+w/2,y0-32),"10 m",F(30),WHITE+(255,))
        d.line([x0+w+30,y0,x0+w+30,y0+h],fill=WHITE+(255,),width=3)
        for yy in (y0,y0+h): d.line([x0+w+20,yy,x0+w+40,yy],fill=WHITE+(255,),width=3)
        tx=Image.new("RGBA",(200,50),(0,0,0,0)); dd=ImageDraw.Draw(tx); T(dd,(100,25),"50 m",F(30),WHITE+(255,))
        tx=tx.rotate(90,expand=True); l.alpha_composite(tx,(x0+w+45,int(y0+h/2-100)))
        # dimension label of active
        if active in ORDER[1:]:
            c=LV[active]; rw=c["h"]*MPX; rh=c["w"]*MPX
            ty=y0+h-rh-18 if rh>40 else y0+h-rh-24
            shadowT(d,(x0+max(rw,60)/2+ (0 if rw>60 else 0),ty),c["dims"],F(26),c["col"]+(255,))
    return comp(base,l,a)
def panel(base,box,a=1.0,r=36):
    l,d=newlayer(); rr(d,box,r,(14,32,18,215),outline=(76,175,80,120),w=2); return comp(base,l,a)
GY=1260
def draw_dap_scene(base,t,t0,dap,label,show_tree=True,a=1.0,rangeb=None,cls="S3"):
    # painel direito: árvore de lado + fita + corte
    p=ease((t-t0)/0.7)*a
    panel(base,(330,300,1010,1330),p)
    l,d=newlayer(); px0,px1=340,1000
    # chão
    d.rectangle([340,GY,1000,1320],fill=(38,70,34,255)); d.line([340,GY,1000,GY],fill=(120,170,100,255),width=4)
    hpx={"S3":780,"S2":600,"S1":430}[cls]; trw={"S3":46,"S2":34,"S1":22}[cls]; cr={"S3":190,"S2":140,"S1":95}[cls]
    tr=side_tree(hpx,trw,cr,seed=3)
    tx,ty=500,GY-tr.height+6
    l.alpha_composite(tr,(tx-tr.width//2,ty))
    # marca 1,30 m
    my=GY-int(hpx*0.17) if cls=="S3" else GY-int(hpx*0.2)
    pt=ease((t-t0-0.8)/0.8)
    d.line([tx+trw//2+4,GY,tx+trw//2+4,my],fill=WHITE+(255,),width=3)
    for yy in (GY,my): d.line([tx+trw//2-8,yy,tx+trw//2+16,yy],fill=WHITE+(255,),width=3)
    shadowT(d,(tx+trw//2+30,(GY+my)/2),"1,30 m",F(30),WHITE+(255,),"lm")
    # fita no tronco
    wlen=int((trw+14)*pt)
    d.rectangle([tx-trw//2-7,my-7,tx-trw//2-7+wlen,my+7],fill=AMB+(255,))
    for i in range(0,wlen,10): d.line([tx-trw//2-7+i,my-7,tx-trw//2-7+i,my-2],fill=(120,80,0,255),width=1)
    # linha ligando ao zoom
    zx,zy=770,640
    if pt>0.95:
        q=ease((t-t0-1.8)/0.7)
        rZ=int({"S3":150,"S2":110,"S1":70}[cls]*0.9)
        cx0=tx+trw//2+7
        d.line([cx0,my,zx-rZ*q,zy+rZ*q*0.6],fill=AMB+(180,),width=3)
        d.line([cx0,my,zx-rZ*q,zy-rZ*q*0.6],fill=AMB+(180,),width=3)
        if q>0:
            rc=int(rZ*q); xs=xsection(max(rc,6))
            l.alpha_composite(xs,(int(zx-xs.width/2),int(zy-xs.height/2)))
            d.ellipse([zx-rc-4,zy-rc-4,zx+rc+4,zy+rc+4],outline=AMB+(255,),width=6)
            # paquímetro / fita diâmetro
            d.line([zx-rc,zy+rc+40,zx+rc,zy+rc+40],fill=AMB+(255,),width=6)
            for sx in(-1,1): d.line([zx+sx*rc,zy+rc+26,zx+sx*rc,zy+rc+54],fill=AMB+(255,),width=6)
            if q>0.9:
                shadowT(d,(zx,zy+rc+95),label,F(46),AMB+(255,))
                shadowT(d,(zx,zy-rc-45),"DAP",F(54),WHITE+(255,))
    comp(base,l,p)
def draw_height(base,t,t0,cls,a=1.0):
    p=ease((t-t0)/0.7)*a; panel(base,(330,300,1010,1330),p)
    l,d=newlayer()
    d.rectangle([340,GY,1000,1320],fill=(38,70,34,255)); d.line([340,GY,1000,GY],fill=(120,170,100,255),width=4)
    # régua: 1 m = 380 px (2 m = 760)
    S=380
    rx=420
    d.rectangle([rx-8,GY-2*S,rx+8,GY],fill=(220,220,220,255))
    for i in range(0,21):
        y=GY-i*S/10; ln=34 if i%5==0 else 18
        d.line([rx+8,y,rx+8+ln,y],fill=(40,40,40,255),width=2)
    for m,lab in ((0,"0"),(1,"1 m"),(2,"2 m")): shadowT(d,(rx-30,GY-m*S),lab,F(26),WHITE+(255,),"rm")
    y15=GY-1.5*S; y10=GY-0.1*S
    d.line([rx,y15,980,y15],fill=LV["R3"]["col"]+(255,),width=4)
    shadowT(d,(985,y15-24),"1,5 m",F(30),LV["R3"]["col"]+(255,),"rm")
    d.line([rx,y10,980,y10],fill=LV["R2"]["col"]+(255,),width=4)
    shadowT(d,(985,y10-24),"10 cm",F(30),LV["R2"]["col"]+(255,),"rm")
    g=ease((t-t0-0.5)/1.0)
    # plantas por classe
    def plant(x,h,col,lw):
        hh=int(h*g)
        if hh<4: return
        d.line([x,GY,x,GY-hh],fill=(110,80,45,255),width=lw)
        r=max(8,int(hh*0.13)+10)
        c=crown(r,col); l.alpha_composite(c,(int(x-c.width/2),int(GY-hh-c.height/2+r*0.3)))
    if cls in ("R3",):
        plant(700,1.9*S,(50,140,55),12); plant(820,1.65*S,(60,150,60),9)
        shadowT(d,(760,GY-2*S-10),"≥ 1,5 m",F(40),LV["R3"]["col"]+(255,))
    if cls=="R2":
        plant(650,0.9*S,(70,160,60),7);plant(740,0.5*S,(80,170,70),6);plant(830,1.2*S,(60,150,60),7)
        shadowT(d,(745,GY-1.45*S-40),"10 cm a 1,5 m",F(36),LV["R2"]["col"]+(255,))
    if cls=="R1":
        for x,h in ((620,0.06),(690,0.08),(760,0.04),(830,0.07),(900,0.05)):
            hh=int(h*S*g); d.line([x,GY,x,GY-hh],fill=(150,230,120,255),width=4)
            d.ellipse([x-9,GY-hh-9,x+9,GY-hh+5],fill=(120,210,100,255))
        for x in range(580,950,14):
            hh=int(random.Random(x).uniform(0.03,0.09)*S*g); d.line([x,GY,x+random.Random(x).randint(-5,5),GY-hh],fill=(100,190,80,255),width=2)
        shadowT(d,(760,GY-0.45*S),"< 10 cm",F(40),LV["R1"]["col"]+(255,))
    comp(base,l,p)
def info_card(base,t,t0,k,extra=None,a=1.0):
    p=ease((t-t0)/0.6)*a; c=LV[k]
    l,d=newlayer()
    rr(d,(60,1360,1020,1560),34,(14,32,18,235),outline=c["col"]+(255,),w=4)
    rr(d,(90,1392,260,1528),26,c["col"]+(255,))
    shadowT(d,(175,1460),k,F(76),WHITE+(255,))
    T(d,(290,1415),c["t"],F(38),WHITE+(255,),"lm"); T(d,(290,1470),c["rng"],F(40),AMB+(255,),"lm")
    T(d,(290,1520),"subparcela "+c["dims"],F(30,False),LIGHT+(255,),"lm")
    if extra:
        for i,e in enumerate(extra): T(d,(540,1600+i*50),e,F(34,False),LIGHT+(255,))
    comp(base,l,p)
def chips(base,t,t0,active=None,step=0.0,y=1740,a=1.0):
    l,d=newlayer()
    for i,k in enumerate(ORDER):
        x=130+i*164; p=ease((t-t0-step*i)/0.4)
        if p<=0: continue
        on=(k==active) or active is None
        col=LV[k]["col"]+(255 if on else 90,)
        rr(d,(x-66,y-36,x+66,y+36),20,col)
        T(d,(x,y),k,F(34),WHITE+((255 if on else 140),))
    comp(base,l,a)
def title(base,t,t0,s1,s2=None,y=185):
    l,d=newlayer(); p=ease((t-t0)/0.5)
    shadowT(d,(540,y),s1,F(50),WHITE+(255,))
    if s2: shadowT(d,(540,y+52),s2,F(32,False),GREEN+(255,))
    comp(base,l,p)
def cta(base,t,t0,lines):
    p=ease((t-t0)/0.6); l,d=newlayer()
    rr(d,(100,1580,980,1700),34,GREEN+(255,))
    if len(lines)==1: T(d,(540,1640),lines[0],F(48),WHITE+(255,))
    else:
        T(d,(540,1615),lines[0],F(38,False),WHITE+(255,)); T(d,(540,1665),lines[1],F(46),WHITE+(255,))
    comp(base,l,p)
def particles(base,t):
    l,d=newlayer(); rnd=random.Random(9)
    for i in range(26):
        x=(rnd.random()*W+t*rnd.uniform(6,18))%W; y=(rnd.random()*H-t*rnd.uniform(8,24))%H
        r=rnd.uniform(2,4); a=int(90+60*math.sin(t*1.5+i))
        d.ellipse([x-r,y-r,x+r,y+r],fill=(200,255,180,a))
    comp(base,l)
def frame_base(t):
    im=BG.copy().convert("RGBA"); particles(im,t)
    im.alpha_composite(logo,((W-logo.width)//2,40)); return im
# ---------- cenas V1
def v1(t):
    im=frame_base(t)
    if t<11.99:
        title(im,t,0.2,"Inventário florestal","Níveis de inclusão")
        draw_map(im,t,0,show=ORDER[:int(max(0,(t-3.5)/0.9))+1] if t>3.5 else [],a=ease(t/0.8),treevis=1,labels=False)
        l,d=newlayer()
        for i,k in enumerate(ORDER):
            p=ease((t-(3.5+i*0.9))/0.5)
            if p<=0: continue
            y=370+i*165; c=LV[k]
            rr(d,(330,y-70,1010,y+70),30,(14,32,18,235),outline=c["col"]+(255,),w=3)
            rr(d,(350,y-52,480,y+52),22,c["col"]+(255,)); shadowT(d,(415,y),k,F(48),WHITE+(255,))
            T(d,(510,y-20),c["t"],F(30),WHITE+(255,),"lm"); T(d,(510,y+22),c["rng"].replace(" · altura ≥ 1,5 m",""),F(28),AMB+(255,),"lm")
        comp(im,l,1)
        if t>8.5: 
            l,d=newlayer(); T(d,(540,1450),"mínimo de 6 níveis",F(44),WHITE+(255,)); T(d,(540,1510),"cada nível define quem é medido",F(34,False),LIGHT+(255,)); T(d,(540,1560),"e em qual área",F(34,False),LIGHT+(255,)); comp(im,l,ease((t-8.5)/0.6))
    elif t<24.15:
        tt=t-11.99
        title(im,tt,0.2,"Parcela de exemplo","10 × 50 m")
        draw_map(im,tt,0,show=[k for i,k in enumerate(ORDER[1:]) if tt>5.0+i*1.3],treevis=1,a=ease(tt/0.8))
        l,d=newlayer(); p=ease((tt-3.0)/0.8)
        panel(im,(330,300,1010,640),p)
        shadowT(d,(670,380),"Área da parcela",F(34,False),LIGHT+(255,)); shadowT(d,(670,470),"500 m²",F(100),AMB+(255,)); shadowT(d,(670,560),"10 m × 50 m",F(38),WHITE+(255,))
        comp(im,l,p)
        # lista subparcelas
        l,d=newlayer()
        for i,k in enumerate(ORDER[1:]):
            q=ease((tt-(5.0+i*1.3))/0.5)
            if q<=0: continue
            y=720+i*100; c=LV[k]
            rr(d,(330,y-42,1010,y+42),24,(14,32,18,235),outline=c["col"]+(255,),w=3)
            rr(d,(345,y-32,445,y+32),16,c["col"]+(255,)); T(d,(395,y),k,F(36),WHITE+(255,))
            T(d,(470,y),c["dims"],F(36),WHITE+(255,),"lm"); T(d,(990,y),"dentro da parcela" if i==0 else "sobreposta",F(24,False),LIGHT+(255,),"rm")
        comp(im,l,1)
        if tt>5: 
            l,d=newlayer(); T(d,(540,1450),"subparcelas sobrepostas, uma dentro da outra",F(34,False),LIGHT+(255,)); comp(im,l,ease((tt-5)/0.6))
    elif t<32.67:
        tt=t-24.15
        title(im,tt,0.2,"DAP","Diâmetro à Altura do Peito")
        draw_map(im,tt,0,show=[],treevis=1,labels=False)
        draw_dap_scene(im,tt,0.6,40,"≈ 30 cm",cls="S2") if tt<4.2 else draw_dap_scene(im,tt,4.2,40,"≈ 60 cm",cls="S3")
        l,d=newlayer(); T(d,(540,1420),"medido a 1,30 m do chão",F(40),WHITE+(255,)); T(d,(540,1480),"diâmetro do tronco",F(34,False),LIGHT+(255,)); comp(im,l,ease((tt-1)/0.6))
    elif t<43.52:
        tt=t-32.67
        title(im,tt,0.1,"Nível S3","parcela inteira")
        draw_map(im,tt,0,show=[],active="S3",pulse=0.5+0.5*math.sin(tt*5))
        draw_dap_scene(im,tt,0.6,40,"DAP ≥ 40 cm",cls="S3")
        info_card(im,tt,0.3,"S3",extra=["árvores e palmeiras · vivas ou mortas em pé","troncos podres em pé ficam de fora"] if tt>6 else None)
    elif t<54.33:
        tt=t-43.52
        title(im,tt,0.1,"Nível S2","10 × 20 m")
        draw_map(im,tt,0,show=["S2"],active="S2",pulse=0.5+0.5*math.sin(tt*5))
        draw_dap_scene(im,tt,0.6,20,"20 a < 40 cm",cls="S2")
        info_card(im,tt,0.3,"S2")
    else:
        tt=t-54.33
        title(im,tt,0.1,"Nível S2","medida só dentro da subparcela")
        draw_map(im,tt,0,show=["S2"],active="S2",pulse=0.5+0.5*math.sin(tt*5))
        draw_dap_scene(im,tt,0.0,20,"20 a < 40 cm",cls="S2")
        info_card(im,tt,0.0,"S2",extra=["fora da subparcela ✕ não é medida"] if tt>2 else None)
        cta(im,t,58.8,["Curta e siga o perfil"]) 
        chips(im,tt,0,y=1760) if False else None
    return im
# ---------- cenas V2
def v2(t):
    im=frame_base(t)
    if t<5.84:
        title(im,t,0.2,"Parcela 10 × 50 m","agora, as subparcelas menores")
        draw_map(im,t,0,show=ORDER[1:],a=ease(t/0.6))
        chips(im,t,1.5,step=0.3,y=1500)
        l,d=newlayer(); T(d,(670,520),"S1  ·  R3  ·  R2  ·  R1",F(46),AMB+(255,)); comp(im,l,ease((t-2.5)/0.6))
    elif t<14.22:
        tt=t-5.84
        title(im,tt,0.1,"Nível S1","10 × 10 m")
        draw_map(im,tt,0,show=["S2","S1"],active="S1",pulse=0.5+0.5*math.sin(tt*5))
        draw_dap_scene(im,tt,0.6,12,"5 a < 20 cm",cls="S1")
        info_card(im,tt,0.3,"S1")
    elif t<20.61:
        tt=t-14.22
        title(im,tt,0.2,"Quanto menor a planta,","menor a área medida")
        draw_map(im,tt,0,show=["S2","S1"],active=("S3" if tt<1.5 else "S2" if tt<3 else "S1"),pulse=0.5+0.5*math.sin(tt*5))
        l,d=newlayer()
        items=[("S3","DAP ≥ 40 cm","10 × 50 m"),("S2","DAP 20 a < 40 cm","10 × 20 m"),("S1","DAP 5 a < 20 cm","10 × 10 m")]
        for i,(k,r_,dm) in enumerate(items):
            q=ease((tt-(1.0+i*1.3))/0.5)
            if q<=0: continue
            y=520+i*230; c=LV[k]; wbar=[640,260,130][i]
            T(d,(340,y-72),k+"  ·  "+r_,F(34),WHITE+(255,),"lm")
            rr(d,(340,y-35,340+int(wbar*q),y+45),18,c["col"]+(255,))
            T(d,(340,y+88),dm,F(32,False),LIGHT+(255,),"lm")
        comp(im,l,1)
        l,d=newlayer(); T(d,(540,1450),"menor planta  →  menor área",F(42),AMB+(255,)); comp(im,l,ease((tt-4)/0.6))
    elif t<34.21:
        tt=t-20.61
        if tt<4.5:
            title(im,tt,0.2,"Regeneração","classificada pela altura")
            draw_map(im,tt,0,show=["S2","S1","R3","R2","R1"],labels=True)
            draw_height(im,tt,0.8,"R3")
            l,d=newlayer(); T(d,(540,1450),"abaixo do S1: plantas menores",F(38),WHITE+(255,)); comp(im,l,ease((tt-1.5)/0.6))
        else:
            u=tt-4.5
            title(im,u,0.1,"Nível R3","5 × 5 m")
            draw_map(im,u,0,show=["S2","S1","R3"],active="R3",pulse=0.5+0.5*math.sin(u*5))
            draw_height(im,u,0.4,"R3")
            info_card(im,u,0.3,"R3")
    elif t<40.92:
        u=t-34.21
        title(im,u,0.1,"Nível R2","2 × 2 m")
        draw_map(im,u,0,show=["S2","S1","R3","R2"],active="R2",pulse=0.5+0.5*math.sin(u*5))
        draw_height(im,u,0.4,"R2")
        info_card(im,u,0.3,"R2")
    elif t<53.52:
        u=t-40.92
        title(im,u,0.1,"Nível R1","1 × 1 m")
        draw_map(im,u,0,show=ORDER[1:],active="R1",pulse=0.5+0.5*math.sin(u*5))
        draw_height(im,u,0.4,"R1")
        info_card(im,u,0.3,"R1",extra=["registra-se também a cobertura do solo (%)"] if u>6 else None)
    else:
        tt=t-53.52
        if tt<8.5:
            title(im,tt,0.2,"Seis níveis","da maior à menor subparcela")
            draw_map(im,tt,0,show=ORDER[1:],active=ORDER[min(5,int(tt/1.4))],pulse=0.5+0.5*math.sin(tt*5))
            l,d=newlayer()
            for i,k in enumerate(ORDER):
                q=ease((tt-(0.6+i*0.6))/0.4)
                if q<=0: continue
                y=400+i*150; c=LV[k]
                rr(d,(330,y-60,1010,y+60),26,(14,32,18,235),outline=c["col"]+(255,),w=3)
                rr(d,(348,y-46,468,y+46),20,c["col"]+(255,)); T(d,(408,y),k,F(44),WHITE+(255,))
                T(d,(500,y-18),c["dims"],F(40),WHITE+(255,),"lm"); T(d,(500,y+26),c["rng"].replace(" · altura ≥ 1,5 m",""),F(24,False),LIGHT+(255,),"lm")
            comp(im,l,1)
        else:
            l,d=newlayer(); p=ease((tt-8.7)/0.6)
            rr(d,(90,380,990,1130),40,(14,32,18,245),outline=AMB+(255,),w=4)
            shadowT(d,(540,470),"Atenção",F(60),AMB+(255,))
            for i,s in enumerate(["Esses tamanhos são de","um projeto de exemplo.","","A norma não fixa o tamanho","da parcela: pede que seja","justificado e adaptado","à vegetação."]):
                T(d,(540,590+i*66),s,F(42,False),WHITE+(255,))
            comp(im,l,p)
        if t>67.5: cta(im,t,67.5,["Gostou?","Curta e siga o perfil"])
    return im
AUD={"v1":"/mnt/user-data/uploads/7c7047fe-A1.mp3","v2":"/mnt/user-data/uploads/a9e3775c-A2.mp3"}
def render(name,fn,dur,out):
    n=int(dur*30)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",AUD[name],"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fn(i/30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
if __name__=="__main__":
    m=sys.argv[1]
    if m=="frames":
        ims=[]
        for fn,ts in ((v1,[5,16,20,28,36,47,60]),(v2,[2,9,17,23,26,37,45,58,70])):
            for tm in ts: ims.append(fn(tm).convert("RGB").resize((360,640)))
        sheet=Image.new("RGB",(360*8,640*2))
        for i,im in enumerate(ims): sheet.paste(im,((i%8)*360,(i//8)*640))
        sheet.save("/tmp/contact2.png")
    else:
        if m in("v1","all"): render("v1",v1,63.32,"/home/claude/Inventario_parte1_v2.mp4")
        if m in("v2","all"): render("v2",v2,74.61,"/home/claude/Inventario_parte2_v2.mp4")
