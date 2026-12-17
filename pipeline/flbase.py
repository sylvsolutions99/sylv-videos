import sys,math,pickle,subprocess,random
import numpy as np,cv2
from PIL import Image,ImageDraw
import r2
from r2 import W,H,F,ease,newlayer,comp,T,shadowT,rr,WHITE,GREEN,AMB,logo
G=pickle.load(open('/home/claude/geo.pkl','rb'))
FL=G['flona'][0]
FCEN=(-50.31,-6.20)
def mer(lon,lat):
    lon=np.asarray(lon,float); lat=np.asarray(lat,float)
    return np.radians(lon), np.log(np.tan(np.pi/4+np.radians(np.clip(lat,-85,85))/2))
def prep(rs):  # list of polys -> projected arrays + bbox
    out=[]
    for poly in rs:
        o=[]
        for r in poly:
            x,y=mer(r[:,0],r[:,1]); o.append(np.stack([x,y],1))
        out.append(o)
    return out
SA=[(n,prep(r)) for n,r in G['sa'] if n!='Brazil']
ST=[(n,prep(r)) for n,r in G['states']]
FLP=prep([[FL]])[0][0]
def mxy(lon,lat): x,y=mer(lon,lat); return float(x),float(y)
# ---- câmera
K=[(0.0,mxy(-53,-12),1250),(0.9,mxy(-53,-12),1250),(2.3,mxy(-52.3,-4.2),3900),(4.0,mxy(FCEN[0],FCEN[1]),30000),(99,mxy(FCEN[0],FCEN[1]),34000)]
FC=mxy(FCEN[0],FCEN[1])
def cam(t):
    if t<=4.0:
        for i in range(3):
            t0,c0,s0=K[i]; t1,c1,s1=K[i+1]
            if t<=t1:
                u=ease((t-t0)/(t1-t0)); S=s0*(s1/s0)**u
                w=0 if s0==s1 else (1/s0-1/S)/(1/s0-1/s1)
                return (c0[0]+(c1[0]-c0[0])*w, c0[1]+(c1[1]-c0[1])*w), S
    dt=t-4.0
    return (FC[0]+0.00009*dt, FC[1]+0.00003*dt), 30000*math.exp(0.0095*dt)
OFX=[0.0]
MAPA=[1.0]
def scr(p,c,S): 
    return np.stack([W/2+OFX[0]+(p[:,0]-c[0])*S, 880-(p[:,1]-c[1])*S],1)
def bbox_vis(p,c,S):
    s=scr(p[:,:],c,S); return not(s[:,0].max()<-50 or s[:,0].min()>W+50 or s[:,1].max()<-50 or s[:,1].min()>H+50)
# ---- fundo
yy=np.linspace(0,1,H)[:,None,None]
OCEAN=np.ones((H,W,3))*np.array([22,34,16])*(1-yy)+np.ones((H,W,3))*np.array([34,48,24])*yy   # BGR
OCEAN=OCEAN.astype(np.uint8)
rng=np.random.RandomState(4)
def noise(sz,sc):
    n=rng.rand(sz[1]//sc+2,sz[0]//sc+2).astype(np.float32); return cv2.resize(n,sz,interpolation=cv2.INTER_CUBIC)
NZf=(noise((W,H),5)*0.6+noise((W,H),2)*0.4); NZf=(NZf-NZf.mean())/NZf.std()
# relevo (raster em mercator, ancorado no mundo)
RX0,RX1=mxy(-76,0)[0],mxy(-32,0)[0]; RY0,RY1=mxy(0,-36)[1],mxy(0,8)[1]
NR=3072
def fbm(n,seed):
    r=np.random.RandomState(seed); a=np.zeros((n,n),np.float32); amp=1.0
    for o,sc in enumerate((4,8,16,32,64,128,256,512)):
        g=r.rand(sc+3,sc+3).astype(np.float32); a+=amp*cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC); amp*=0.55
    return a
HT=fbm(NR,7); HT=(HT-HT.mean())/HT.std()
HT=cv2.GaussianBlur(HT,(0,0),1.2)
gy,gx=np.gradient(HT); HS=np.clip((-gx-gy)*4.0,-1.5,1.5)   # luz noroeste
def relevo(c,S):
    # pixel de tela -> pixel do raster (affine)
    kx=NR/(RX1-RX0); ky=NR/(RY1-RY0)
    sx=S*kx; sy=-S*ky
    # col = (xm-RX0)*kx ; xm = c0+(px-W/2-OFX)/S
    ax=kx/S; bx=((c[0]-RX0)*kx)-(W/2+OFX[0])*ax
    ay=-ky/S; by=((RY1-c[1])*ky)-(880)*ay*(1)
    # y: row=(RY1-ym)*ky ; ym=c1-(py-930)/S -> row=(RY1-c1)*ky+(py-930)*ky/S
    ay=ky/S; by=(RY1-c[1])*ky-880*ay
    M=np.array([[ax,0,bx],[0,ay,by]],np.float32)
    return cv2.warpAffine(HS,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
VIG=np.clip(1-0.55*(((np.mgrid[0:H,0:W][0]-H/2)/(H/2))**2*0.7+((np.mgrid[0:H,0:W][1]-W/2)/(W/2))**2*0.5),0.35,1).astype(np.float32)
def poly_draw(img,polys,c,S,fill,line=None,lw=1,aa=True):
    for o in polys:
        pts=[scr(r,c,S) for r in o]
        if not bbox_vis(o[0],c,S): continue
        arrs=[np.round(p*16).astype(np.int32) for p in pts]
        if fill is not None: cv2.fillPoly(img,arrs,fill,cv2.LINE_AA,4)
        if line is not None:
            for a in arrs: cv2.polylines(img,[a],True,line,lw,cv2.LINE_AA,4)
def terrain(t):
    c,S=cam(t)
    img=OCEAN.copy()
    for n,rs in SA: poly_draw(img,rs,c,S,(52,70,46),(74,100,66),1)
    hs=lambda n: (hash(n)%9-4)
    for n,rs in ST:
        base=(70+hs(n)*2,122+hs(n)*3,56+hs(n)*2)
        if n=='Pará': base=(86,150,66)
        poly_draw(img,rs,c,S,base,None)
    lwst=1 if S<20000 else 2
    for n,rs in ST:
        poly_draw(img,rs,c,S,None,(120,190,110) if n!='Pará' else (190,235,170),lwst if n!='Pará' else lwst+1)
    f=img.astype(np.float32)*(1+0.22*relevo(c,S)[...,None]+0.035*NZf[...,None])
    f*=VIG[...,None]
    return np.clip(f,0,255).astype(np.uint8),c,S
def flona_layer(img,c,S,p,fa):
    if p<=0: return img
    pts_all=np.round(scr(FLP,c,S)*16).astype(np.int32)
    n=max(2,int(len(pts_all)*min(1,p))); pts=pts_all[:n]
    amb=np.array([7,193,255],np.float32)
    out=img.astype(np.float32)
    if fa>0:
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[pts_all],255,cv2.LINE_AA,4)
        mm=(m[...,None]/255.0)*0.32*fa
        out=out*(1-mm)+amb*mm
    st=np.zeros((H,W),np.uint8); cv2.polylines(st,[pts],p>=1,255,7,cv2.LINE_AA,4)
    g=cv2.GaussianBlur(cv2.resize(st,(W//4,H//4)),(0,0),7); g=cv2.resize(g,(W,H)).astype(np.float32)/255
    out+=amb*0.9*g[...,None]
    img=np.clip(out,0,255).astype(np.uint8)
    cv2.polylines(img,[pts],p>=1,(7,193,255),4,cv2.LINE_AA,4)
    if p<1:
        x,y=pts[-1]/16.0; cv2.circle(img,(int(x),int(y)),11,(255,255,255),-1,cv2.LINE_AA)
    return img
def to_xy(lon,lat,c,S):
    x,y=mxy(lon,lat); return (W/2+OFX[0]+(x-c[0])*S, 880-(y-c[1])*S)
# ---- textos
def wrap(txt,font,maxw):
    words=txt.split(); lines=[]; cur=""
    for w in words:
        tr=(cur+" "+w).strip()
        if font.getlength(tr)<=maxw: cur=tr
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
SUBS=[(0.0,3.95,"Por que a mineração é permitida dentro da Floresta Nacional de Carajás?"),
(4.46,9.42,"Porque a Floresta Nacional de Carajás é uma unidade de conservação de uso sustentável..."),
(9.84,11.4,"e não de proteção integral."),
(11.91,15.97,"Na de proteção integral, só é admitido o uso indireto da natureza."),
(16.36,20.15,"Ou seja, o uso que não consome os recursos."),
(20.45,22.8,"Por exemplo: pesquisa científica e turismo ecológico."),
(23.38,29.38,"Na Flona de Carajás, que é de uso sustentável, a conservação convive com o uso dos recursos."),
(29.93,33.35,"Além disso... o minério não é de quem cuida da terra."),
(33.74,36.08,"Pela Constituição, ele pertence à União."),
(36.58,39.2,"E tem mais... a mineração chegou primeiro."),
(39.58,42.4,"A Vale começou em 1985."),
(42.89,46.7,"A Flona de Carajás só foi criada em 1998."),
(47.03,50.62,"O próprio decreto de criação da Flona de Carajás reconhece isso."),
(51.02,56.92,"Ele inclui a lavra nos objetivos da unidade e define as áreas de mineração como zonas de mineração."),
(57.38,59.27,"Mas nada disso dispensa licença."),
(59.66,63.94,"Toda atividade precisa de licenciamento ambiental e segue o plano de manejo."),
(64.4,66.76,"Legal... não significa sem impacto."),
(67.2,68.8,"Curta e siga o perfil.")]
def subtitle(im,t,skip_first=True):
    for (a,b,s) in SUBS:
        if a<=t<=b+0.05:
            if a==0.0 and skip_first: return
            l,d=newlayer(); f=F(46); lines=wrap(s,f,880); h=len(lines)*62+34
            y0=1640-h//2
            rr(d,(70,y0,1010,y0+h),30,(8,20,12,200))
            for i,ln in enumerate(lines): T(d,(540,y0+17+31+i*62),ln,f,WHITE+(255,))
            comp(im,l,min(1,(t-a)/0.15)); return
def pill(im,cx,cy,txt,col,a,w=None,strike=0.0,icon=None):
    l,d=newlayer(); f=F(54); w=w or int(f.getlength(txt))+150
    rr(d,(cx-w//2,cy-52,cx+w//2,cy+52),52,col+(235,),(255,255,255,200),3)
    T(d,(cx+34,cy),txt,f,WHITE+(255,))
    ix=cx-w//2+52
    if icon=="leaf":
        d.ellipse([ix-20,cy-20,ix+20,cy+20],fill=(255,255,255,255)); d.polygon([(ix-10,cy+12),(ix+14,cy-14),(ix+14,cy-4),(ix-2,cy+12)],fill=col+(255,))
    if icon=="lock":
        d.rounded_rectangle([ix-17,cy-4,ix+17,cy+22],6,fill=(255,255,255,255)); d.arc([ix-11,cy-24,ix+11,cy],180,360,fill=(255,255,255,255),width=6)
    if strike>0:
        x1=cx-w//2-14; x2=x1+(w+28)*strike
        d.line([x1,cy,x2,cy],fill=(255,70,60,255),width=10)
    comp(im,l,a)
def frame_map(t):
    OFX[0]=0
    img,c,S=terrain(t)
    img=flona_layer(img,c,S,min(1,max(0,(t-3.9)/2.4)),ease((t-6.3)/0.7))
    dm=0.62*ease((t-11.3)/0.5)*(1-0.45*ease((t-64.3)/0.6))
    if dm>0:
        img=(cv2.GaussianBlur(img,(0,0),2+5*dm).astype(np.float32)*(1-dm)).astype(np.uint8)
    im=Image.fromarray(img[...,::-1]).convert("RGBA")
    # rótulos geográficos
    l,d=newlayer()
    # BRASIL
    a=1-ease((t-0.6)/1.2)
    if a>0: 
        x,y=to_xy(-53,-10,c,S); shadowT(d,(x,y),"BRASIL",F(92),(255,255,255,int(255*a)))
    a=ease((t-1.2)/0.8)*(1-ease((t-3.0)/1.0))
    if a>0:
        x,y=to_xy(-52.5,-3.2,c,S); shadowT(d,(x,y),"PARÁ",F(110),(255,255,255,int(255*a)))
        for nm,lo,la in (("Belém",-48.48,-1.45),("Marabá",-49.12,-5.35)):
            x,y=to_xy(lo,la,c,S); d.ellipse([x-9,y-9,x+9,y+9],fill=(255,255,255,int(255*a)),outline=(0,0,0,int(255*a)),width=3); shadowT(d,(x+18,y-4),nm,F(36,False),(255,255,255,int(255*a)),"lm")
    a=ease((t-4.4)/0.8)
    if a>0:
        x,y=to_xy(-49.90,-6.07,c,S); d.ellipse([x-10,y-10,x+10,y+10],fill=(255,255,255,int(255*a)),outline=(0,0,0,int(255*a)),width=3); shadowT(d,(x-22,y-6),"Parauapebas",F(36,False),(255,255,255,int(255*a)),"rm")
        x,y=to_xy(-49.88,-6.53,c,S); d.ellipse([x-10,y-10,x+10,y+10],fill=(255,255,255,int(255*a)),outline=(0,0,0,int(255*a)),width=3); shadowT(d,(x-22,y-6),"Canaã dos Carajás",F(36,False),(255,255,255,int(255*a)),"rm")
        x,y=to_xy(-50.31,-5.72,c,S)
        shadowT(d,(x,y-60),"FLONA DE CARAJÁS",F(64),AMB+(int(255*a),))
        shadowT(d,(x,y-12),"Gestão ICMBio · 391 mil hectares",F(36,False),WHITE+(int(255*a),))
    comp(im,l,MAPA[0])
    # título
    a=ease((t-0.15)/0.6)*(1-ease((t-3.7)/0.4))
    if a>0:
        l,d=newlayer(); f=F(58)
        for i,s in enumerate(("Por que a mineração","é permitida dentro da","Floresta Nacional de Carajás?")):
            shadowT(d,(540,235+i*74),s,f,WHITE+(255,))
        comp(im,l,a)
    # selos
    a1=ease((t-4.9)/0.5)
    if a1*MAPA[0]>0: pill(im,540,1360-int((1-a1)*40),"USO SUSTENTÁVEL",(46,125,50),a1*MAPA[0],icon="leaf")
    a2=ease((t-9.9)/0.4)
    if a2*MAPA[0]>0: pill(im,540,1500-int((1-a2)*40),"PROTEÇÃO INTEGRAL",(90,98,92),a2*MAPA[0],icon="lock",strike=ease((t-10.4)/0.35))
    a=ease((t-4.2)/0.6)
    if a>0:
        km=10; px=km/(6371*math.cos(math.radians(6.2)))*S
        l,d=newlayer(); x0=90; y0=800
        d.line([x0,y0,x0+px,y0],fill=(255,255,255,255),width=5); d.line([x0,y0-12,x0,y0+12],fill=(255,255,255,255),width=5); d.line([x0+px,y0-12,x0+px,y0+12],fill=(255,255,255,255),width=5)
        shadowT(d,(x0+px/2,y0-30),f"{km} km",F(32,False),(255,255,255,255)); comp(im,l,a*MAPA[0])
    return im
if False:
    m=sys.argv[1]
    if m=="frames":
        ts=[0.3,1.5,2.6,3.6,4.6,6.5,9.0,10.8]; ims=[frame_map(x).convert("RGB").resize((360,640)) for x in ts]
        sh=Image.new("RGB",(360*4,640*2))
        for i,im in enumerate(ims): sh.paste(im,((i%4)*360,(i//4)*640))
        sh.save("/tmp/fl_sheet.png")
    else:
        dur=float(sys.argv[2]); out=sys.argv[3]
        n=int(dur*30)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i","/home/claude/fl.mp3","-t",str(dur),"-af",f"afade=t=out:st={dur-0.15}:d=0.15","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",out],stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(frame_map(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
