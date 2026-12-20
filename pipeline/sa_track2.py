import sys,os,json,math,re
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np, cv2
TM=json.load(open("/home/claude/sa5/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
AMBc=(255,193,7,255); WH=(255,255,255,255); CARD=(10,34,20,235); LN=(120,200,130,255); DK=(60,40,0,240)
REDc=(235,72,62,255); GRNc=(76,175,80,255); SOFT=(190,210,195,255)
def sc(p,lo=.4,hi=1.1): return max(lo,min(hi,p))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def tit(L,txt,y=335,fsz=54,col=AMBc): L.text((540,y),txt,fsz,col,stroke=4)
def tag(L,txt,y=395): L.text((540,y),txt,30,SOFT,False,stroke=3)

def card(L,box,fill=CARD,ln=LN): L.rrect(box,24,fill,ln,3)
def tag(L,txt,y=395): L.text((540,y),txt,30,SOFT,False,stroke=3)
def pin(L,x,y,txt,s=1.0,col=GRNc):
    L.poly([(x,y),(x-16*s,y-34*s),(x+16*s,y-34*s)],col)
    L.circ(x,y-44*s,22*s,col,WH,3)



# ---------------- elementos ----------------
def device(L,cx,cy,s=1.0,t=0,showtrack=1.0,menu=None,press=0):
    w,h=300*s,520*s
    L.rrect((cx-w/2-14*s,cy-h/2-14*s,cx+w/2+14*s,cy+h/2+14*s),44*s,(38,42,40,255),(90,100,95,255))
    L.rrect((cx-w/2,cy-h/2,cx+w/2,cy+h/2),30*s,(28,32,30,255),None)
    sx0,sy0,sx1,sy1=cx-w/2+22*s,cy-h/2+30*s,cx+w/2-22*s,cy+h/2-130*s
    L.rrect((sx0,sy0,sx1,sy1),12*s,(24,58,34,255),(110,170,120,255))
    if menu is None:
        for k in range(1,5):
            y=sy0+(sy1-sy0)*k/5; L.line([(sx0,y),(sx1,y)],(40,90,52,255),max(1,2*s))
            x=sx0+(sx1-sx0)*k/5; L.line([(x,sy0),(x,sy1)],(40,90,52,255),max(1,2*s))
        pts=[(0.12,0.85),(0.3,0.7),(0.38,0.5),(0.55,0.45),(0.62,0.28),(0.8,0.2),(0.9,0.08)]
        n=max(2,int(len(pts)*showtrack+0.99)); P_=[(sx0+(sx1-sx0)*a,sy0+(sy1-sy0)*b) for a,b in pts][:n]
        if len(P_)>1: L.line(P_,AMBc,max(3,7*s))
        L.circ(P_[-1][0],P_[-1][1],max(4,9*s),AMBc,WH,2)
    else:
        for k,(txt,hl) in enumerate(menu):
            y=sy0+(sy1-sy0)*(0.14+k*0.24)
            if hl: L.rrect((sx0+8*s,y-26*s,sx1-8*s,y+26*s),8*s,(255,193,7,230) if not press else (255,236,150,255),None)
            L.text(((sx0+sx1)/2,y),txt,max(14,int(22*s)),DK if hl else WH,stroke=0 if hl else 2)
    for k in range(3):
        L.circ(cx-60*s+k*60*s,cy+h/2-70*s,14*s,(70,76,72,255),(120,130,125,255),2)
def monitor(L,cx,cy,s=1.0):
    w,h=640*s,420*s
    L.rrect((cx-w/2,cy-h/2,cx+w/2,cy+h/2),22*s,(40,44,42,255),(100,110,105,255))
    L.rrect((cx-w/2+14*s,cy-h/2+14*s,cx+w/2-14*s,cy+h/2-14*s),12*s,(18,44,28,255),None)
    L.rrect((cx-30*s,cy+h/2,cx+30*s,cy+h/2+60*s),6,(60,66,62,255),None)
    L.rrect((cx-150*s,cy+h/2+55*s,cx+150*s,cy+h/2+78*s),10,(70,76,72,255),None)
    return (cx-w/2+14*s,cy-h/2+14*s,cx+w/2-14*s,cy+h/2-14*s)
def cable(L,x0,y0,x1,y1,prog,t):
    pts=[]
    for j in range(31):
        u=j/30*prog; x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+140*math.sin(math.pi*u)
        pts.append((x,y))
    L.line(pts,(20,20,20,255),16); L.line(pts,(90,95,95,255),8)
    if prog>=1:
        for k in range(3):
            u=((t*0.9+k/3)%1); x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+140*math.sin(math.pi*u)
            L.circ(x,y,9,AMBc,None)
def mapdraw(L,box,prog):
    x0,y0,x1,y1=box
    L.rrect(box,10,(22,50,30,255),None)
    for k in range(5):
        R=40+k*34; pts=[]
        for j in range(41):
            a=j*2*math.pi/40; rr=R*(1+0.12*math.sin(3*a+1.2))
            pts.append(((x0+x1)/2+rr*math.cos(a)*1.3,(y0+y1)/2+rr*math.sin(a)*0.8))
        L.line(pts,(46,92,58,255),2)
    tr=[(0.1,0.85),(0.25,0.7),(0.3,0.5),(0.5,0.55),(0.6,0.35),(0.75,0.3),(0.9,0.12)]
    P_=[(x0+(x1-x0)*a,y0+(y1-y0)*b) for a,b in tr]
    n=max(2,int(len(P_)*prog+0.99)); 
    if n>=2: L.line(P_[:n],AMBc,7)
    for k,(a,b) in enumerate([(0.3,0.5),(0.6,0.35),(0.9,0.12)]):
        if prog>0.35+k*0.25: pin(L,x0+(x1-x0)*a,y0+(y1-y0)*b,"",0.7,GRNc)
def numchip(L,n,y=330):
    L.circ(130,y,40,AMBc,WH,4); L.text((130,y),str(n),52,DK,stroke=0)

# ---------------- cenas ----------------
def appwin(L,cx,cy,s,title,menus=None,hl=None):
    w,h=900*s,760*s
    box=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
    L.rrect(box,18,(236,238,236,255),(120,130,125,255))
    L.rrect((box[0],box[1],box[2],box[1]+56*s),18,(40,70,110,255),None)
    L.text((cx,box[1]+28*s),title,max(18,int(30*s)),WH,stroke=0)
    L.rrect((box[0],box[1]+56*s,box[2],box[1]+112*s),0,(210,214,212,255),None)
    if menus:
        x=box[0]+30*s
        for m in menus:
            wd=len(m)*17*s+34*s; on=(m==hl)
            if on: L.rrect((x-8*s,box[1]+64*s,x+wd-8*s,box[1]+104*s),6,(255,193,7,255),None)
            L.text((x+wd/2-8*s,box[1]+84*s),m,max(16,int(26*s)),(20,20,20,255),stroke=0)
            x+=wd
    return box
def dropdown(L,x,y,items,hl,s=1.0,wd=330):
    h=len(items)*54*s
    L.rrect((x,y,x+wd*s,y+h+16*s),8,(250,250,248,255),(110,120,115,255))
    for k,it in enumerate(items):
        yy=y+8*s+k*54*s
        if k==hl: L.rrect((x+6*s,yy,x+wd*s-6*s,yy+50*s),6,(255,193,7,255),None)
        L.text((x+24*s+len(it)*7*s,yy+26*s),it,max(16,int(28*s)),(20,20,20,255),stroke=0)
def S0(L,t):
    q=P(t,0.0,.5); L.text((540,325),"Onde fica o track?",int(70*sc(q,.4,1.08)),AMBc,stroke=5)
    z=1.0+0.9*E(t,1.0,2.4)
    device(L,540,900,z,t,showtrack=clamp(t/2.0))
    if t>1.0:
        r=int(150*E(t,1.0,0.7))
        if r>10: L.circ(560,760,r,None,WH,10)
    tag(L,"passo a passo: GPS Garmin + TrackMaker",1370)
def S1(L,t):
    numchip(L,1); tit(L,"No GPS: da tela inicial ao track",335,42)
    device(L,540,860,1.4,t,menu=[])
    sx0,sy0,sx1,sy1=360.8,538,719,1042
    if t<2.7:
        L.text((540,sy0+22),"MENU PRINCIPAL",20,(200,230,205,255),stroke=0)
        its=["Mapa","Para Onde?","Bússola","Marcar Ponto","Comp. Viagem","Gestor de trajeto","Geocaches","Configur"]
        cur=0 if t<0.6 else (2 if t<1.0 else (4 if t<1.4 else 5))
        for k,nm in enumerate(its):
            r,c=divmod(k,2); x0=sx0+8+c*176; y0=sy0+44+r*114; hl=(k==cur)
            L.rrect((x0,y0,x0+168,y0+106),10,(255,193,7,255) if hl else (30,74,44,255),(110,170,120,255) if not hl else None)
            L.circ(x0+84,y0+36,16,DK if hl else (120,200,130,255),None)
            L.text((x0+84,y0+80),nm,18 if len(nm)>12 else 20,DK if hl else WH,stroke=0)
        if t>2.0 and t<2.5: L.rrect((sx0+8+176-4,sy0+44+228-4,sx0+8+176+172,sy0+44+228+110),12,None,WH,4)
        L.text((540,1260),"tela inicial > Gestor de trajeto",32,SOFT,False,stroke=3)
    else:
        u=t-2.7
        L.text((540,sy0+22),"GESTOR DE TRAJETO",20,(200,230,205,255),stroke=0)
        k=0 if u<1.1 else (1 if u<3.6 else 2)
        rows=["Trajecto Actual","Trajectos arquivados"]
        for j,nm in enumerate(rows):
            y0=sy0+90+j*90; hl=(j==k-1) if k>0 else False
            L.rrect((sx0+10,y0,sx1-10,y0+74),10,(255,193,7,255) if hl else (30,74,44,255),(110,170,120,255) if not hl else None)
            L.text(((sx0+sx1)/2,y0+37),nm,26,DK if hl else WH,stroke=0)
        if u>1.1 and u<3.6: L.text((540,1260),"Trajecto Actual = o track de agora",30,SOFT,False,stroke=3)
        if u>3.6: L.text((540,1260),"Trajectos arquivados = os antigos",30,SOFT,False,stroke=3)
        if u>5.2: pill(L,540,1340,"não precisa salvar: grava sozinho",36*sc(P(t,2.7+5.2,.4),.4,1.05),(14,60,28,240),GRNc,WH)
def S2(L,t):
    numchip(L,2); tit(L,"Cabo: USB-A para mini-USB",335,46)
    q=P(t,0.1,.6); s=1.1*sc(q,.4,1.0)
    # aparelho de lado com tampa de borracha
    cx,cy=540,900; w,h=300*s,520*s
    L.rrect((cx-w/2-14*s,cy-h/2-14*s,cx+w/2+14*s,cy+h/2+14*s),44*s,(38,42,40,255),(90,100,95,255))
    L.rrect((cx-w/2,cy-h/2,cx+w/2,cy+h/2),30*s,(28,32,30,255),None)
    L.rrect((cx-w/2+22*s,cy-h/2+30*s,cx+w/2-22*s,cy+h/2-130*s),12*s,(24,58,34,255),(110,170,120,255))
    # tampa de borracha no topo, levanta
    lift=E(t,0.8,0.8)
    L.rrect((cx-60*s,cy-h/2-34*s-lift*30*s,cx+60*s,cy-h/2-8*s),8*s,(60,64,62,255),(110,115,110,255))
    L.rrect((cx-34*s,cy-h/2-8*s,cx+34*s,cy-h/2+8*s),4*s,(15,15,15,255),(160,165,160,255))
    if t>1.4: L.text((cx+170*s,cy-h/2-10*s),"mini-USB",max(24,int(36*s)),AMBc,False,stroke=3); arrow(L,cx+130*s,cy-h/2-10*s,cx+40*s,cy-h/2-4*s,AMBc,6,18)
    if t>2.4:
        pr=E(t,2.4,1.2); y0=cy-h/2-10*s-260*s*(1-pr)
        L.line([(cx,y0-120*s),(cx,y0-250*s)],(20,20,20,255),22*s)
        L.rrect((cx-34*s,y0-150*s,cx+34*s,y0),8*s,(70,75,75,255),(150,155,155,255))
        L.rrect((cx-24*s,y0-62*s,cx+24*s,y0),6*s,(190,195,195,255),(230,235,235,255))
    if t>3.8:
        pill(L,540,1350,"computador: USB-A (retangular)",34*sc(P(t,3.8),.4,1.05),DK,AMBc,WH)
def S3(L,t):
    numchip(L,3); tit(L,"Datum e coordenadas",335,50)
    b=appwin(L,540,860,1.0,"GPS TrackMaker",["Arquivo","Ferramentas","GPS","Ajuda"],"Ferramentas" if t>0.6 else None)
    if t>0.8: dropdown(L,b[0]+120,b[1]+118,["Opções","Mapas","Imagem"],0 if t<2.0 else 0,1.0,300)
    if t>2.0:
        q=P(t,2.0,.4); card(L,(b[0]+60,b[1]+300,b[2]-60,b[1]+620),(246,248,246,255),(120,130,125,255))
        L.text((b[0]+260,b[1]+350),"Coordenadas   Datum",30,(20,20,20,255),stroke=0)
        L.rrect((b[0]+110,b[1]+420,b[0]+470,b[1]+490),8,(255,193,7,255),None)
        L.text((b[0]+290,b[1]+455),"<WGS84>",int(38*sc(q,.4,1.05)),(20,20,20,255),stroke=0)
        L.text((b[0]+620,b[1]+455),"= igual ao do GPS",32,(30,90,40,255),stroke=0)
def S4(L,t):
    numchip(L,4); tit(L,"GPS > Interface > Garmin",335,48)
    b=appwin(L,540,860,1.0,"GPS TrackMaker",["Arquivo","Ferramentas","GPS","Ajuda"],"GPS" if t>0.4 else None)
    if t>0.6:
        k=0 if t<1.6 else 1
        dropdown(L,b[0]+260,b[1]+118,["Interface","Navegação"],k,1.0,300)
    if t>1.6:
        dropdown(L,b[0]+560,b[1]+118,["Garmin","Magellan","NMEA"],0,1.0,260)
    if t>2.6:
        L.rrect((b[0]+160,b[1]+420,b[2]-160,b[1]+520),14,AMBc if t>3.2 else (200,205,200,255),WH,3)
        L.text((540,b[1]+470),"identificar",int(44*sc(P(t,2.6,.4),.4,1.05)),DK if t>3.2 else (20,20,20,255),stroke=0)
    if t>3.6: pill(L,540,1330,"reconhece o aparelho",36*sc(P(t,3.6),.4,1.05),(14,60,28,240),GRNc,WH)
def S5(L,t):
    numchip(L,5); tit(L,"Receber os dados",335,54)
    b=appwin(L,540,860,1.0,"Interface Garmin")
    for k,nm in enumerate(["Rotas","Trilhas (tracks)","Waypoints"]):
        y=b[1]+170+k*90; on=t>0.4+k*0.5
        L.rrect((b[0]+120,y,b[0]+170,y+50),6,(255,255,255,255),(60,70,65,255))
        if on: checkm(L,b[0]+145,y+27,20,(30,140,50,255),8)
        L.text((b[0]+210+len(nm)*8,y+26),nm,34,(20,20,20,255),stroke=0)
    if t>2.2:
        L.rrect((b[0]+160,b[1]+470,b[2]-160,b[1]+560),14,AMBc,WH,3)
        L.text((540,b[1]+515),"Receber",44,DK,stroke=0)
    if t>2.8:
        pg=E(t,2.8,1.8); L.rrect((b[0]+120,b[1]+610,b[2]-120,b[1]+660),12,(210,214,212,255),(100,110,105,255))
        L.rrect((b[0]+124,b[1]+614,b[0]+124+(b[2]-b[0]-248)*pg,b[1]+656),10,GRNc,None)
def S6(L,t):
    numchip(L,6); tit(L,"O track vira linha no mapa",335,48)
    b=appwin(L,540,860,1.0,"GPS TrackMaker")
    mapdraw(L,(b[0]+20,b[1]+70,b[2]-20,b[3]-20),E(t,0.4,3.0))
    if t>3.2: pill(L,540,1330,"+ pontos marcados (waypoints)",36*sc(P(t,3.2),.4,1.05),DK,AMBc,WH)
def S7(L,t):
    numchip(L,7); tit(L,"Salve e exporte",335,56)
    fm=[("GTM","do programa",None),("KML","Google Earth",None),("TXT","planilha",None)]
    for k,(a,b_,_) in enumerate(fm):
        if t<0.3+k*0.9: continue
        q=P(t,0.3+k*0.9,.5); s=sc(q,.4,1.05); y=640+k*230
        card(L,(150,y-85,930,y+85)); 
        L.rrect((190,y-60,370,y+60),14,AMBc,None); L.text((280,y),a,int(60*s),DK,stroke=0)
        L.text((650,y),b_,int(48*s),WH,stroke=3)
def S8(L,t):
    tit(L,"Alternativa: o GPS vira pendrive",340,46)
    q=P(t,0.2,.5); sx=sc(q,.4,1.05)
    card(L,(100,470,980,1020))
    L.rrect((150,560,330,700),14,(60,70,66,255),WH,3); L.text((240,630),"GPS",int(44*sx),WH,stroke=0)
    arrow(L,350,630,470,630,AMBc,8,24)
    steps=[("Garmin",1.0,170),("GPX",1.8,130),(".gpx",2.6,130)]
    x=490
    for nm,t0,wd in steps:
        if t>t0:
            qq=P(t,t0,.4); L.rrect((x,590,x+wd,670),12,AMBc if nm==".gpx" else (255,255,255,255),None)
            L.text((x+wd/2,630),nm,int(36*sc(qq,.4,1.05)),DK,stroke=0)
        x+=wd+15
    if t>3.2: L.text((540,800),"copie o arquivo .gpx, o track bruto",34,WH,stroke=3)
    if t>4.4:
        L.text((540,900),"não reconheceu? driver USB da Garmin",34*1.0,AMBc,stroke=3)
    if t>6.0: L.text((540,1080),"(o QGIS abre esse arquivo)",32,SOFT,stroke=3)
def S9(L,t):
    p=P(t,0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),AMBc,stroke=5)
    L.text((540,1180),"@sylv_solutions",52,WH,False,stroke=3)
FN=[S0,S1,S2,S3,S4,S5,S6,S7,S8,S9]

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
    if i==0: z*=1+0.05*ease((tl-1.0)/1.5)
    if i==2: rot=-2.0*math.sin(0.9*tl)
    if i==3 or i==4: z*=1+0.04*ease((tl-1.0)/2.0)
    if i==6: rot=2.5*math.sin(0.8*tl)
    return z,rot
def xform2(cl,t):
    z,rot=cam(t); a=np.array(cl)
    M=cv2.getRotationMatrix2D((540,900),rot,z); M[1,2]+=60
    return Image.fromarray(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),"RGBA")
TRX=["flip","whip","zoomblur","spin","whip","zoomblur","flip","whip","spin"]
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
Ls=json.load(open("/home/claude/sa5/lines.json"))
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
