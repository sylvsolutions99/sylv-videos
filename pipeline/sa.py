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
# ---- S0: cone x cilindro
def S0(L,t,t0=0.0):
    tit(L,"Volume: cone ≠ cilindro",330,54)
    gy0,gy1=620,1180; cx1,cx2=300,780; hw=170
    p=P(t,0.15,0.6)
    # cilindro
    L.rrect((cx1-hw,gy0,cx1+hw,gy1),18,(220,235,230,40),(220,235,230,255),6)
    f=E(t,0.7,1.8)
    L.rrect((cx1-hw+6,gy1-(gy1-gy0)*f+6 if f>0 else gy1,cx1+hw-6,gy1-6),12,(255,193,7,200)) if f>0.02 else None
    # cone (taça)
    L.poly([(cx2-hw,gy0),(cx2+hw,gy0),(cx2,gy1)],(220,235,230,40),(220,235,230,255),6)
    if f>0.02:
        h=(gy1-gy0)*f*1.0; yy=gy1-h; w=hw*(h/(gy1-gy0))
        L.poly([(cx2-w,yy),(cx2+w,yy),(cx2,gy1-4)],(255,193,7,200))
    L.text((cx1,gy0-40),"cilindro",40,WH,stroke=3); L.text((cx2,gy0-40),"cone",40,WH,stroke=3)
    if t>2.4:
        q=P(t,2.4); pill(L,540,1320,"mesma altura, mesma boca",42*sc(q),(14,40,22,240),LN,WH)
    if t>3.3:
        q=P(t,3.3); pill(L,540,1410,"volume diferente",44*sc(q),(60,40,0,240),AMBc,AMBc)
# ---- S1: tronco real x cilindro
def S1(L,t,t0=4.73):
    t=t-t0
    tit(L,"Tronco ≠ cilindro",330,56)
    cx,yb,yt,r0=300,1330,560,95
    u=E(t,0.2,0.6)
    # cilindro (excesso)
    if t>0.9:
        q=E(t,0.9,0.7)
        L.rrect((cx-r0,yt+(yb-yt)*(1-q),cx+r0,yb),6,(235,72,62,90),RED,5)
    L.poly(trunk_pts(cx,yb,yt,r0),TRK,TRKs,5)
    L.text((cx,yb+55),"tronco real",34,WH,stroke=3)
    # barras
    bx=520
    if t>1.8:
        q=E(t,1.8,0.8); L.text((bx,640),"volume do cilindro",36,WH,anchor="lm",stroke=3)
        L.rrect((bx,690,bx+int(470*q)+4,780),16,RED,WH,3)
        if q>.9: L.text((bx+480-20,735),"100%",44,WH,anchor="rm",stroke=3)
    if t>3.2:
        q=E(t,3.2,0.8); L.text((bx,900),"volume real",36,WH,anchor="lm",stroke=3)
        L.rrect((bx,950,bx+int(235*q)+4,1040),16,GRNc,WH,3)
        if q>.9: L.text((bx+255,995),"≈ 50%",44,WH,anchor="lm",stroke=3)
    if t>4.6:
        q=P(t,4.6); pill(L,640,1180,"cilindro ≈ 2× o real",42*sc(q),(60,40,0,240),AMBc,AMBc)
    tag(L,"exemplo ilustrativo (f = 0,5)",420)
# ---- S2: DAP a 1,30 m
def S2(L,t,t0=11.29):
    t=t-t0
    tit(L,"DAP",330,64,AMBc)
    cx,yb,yt,r0=540,1360,640,70
    L.line([(160,yb),(920,yb)],(150,120,80,255),8)
    L.poly(trunk_pts(cx,yb,yt,r0),TRK,TRKs,5)
    for k in range(7): a=k*0.9
    L.circ(cx,yt-40,150,(46,125,50,255),(120,200,120,255),4); L.circ(cx-95,yt+10,100,(40,110,45,255)); L.circ(cx+95,yt+10,100,(40,110,45,255))
    yd=yb-90
    q=E(t,1.3,0.6)
    if q>0:
        L.line([(cx-r0-90,yd),(cx+r0+90,yd)],AMBc,5)
        rr=r0*math.sqrt(1-(90/(yb-yt))*0.97)
        arrow(L,cx-rr,yd,cx+rr,yd,AMBc,7,24); arrow(L,cx+rr,yd,cx-rr,yd,AMBc,7,24)
        pill(L,cx+310,yd-10,"DAP",44*sc(q),(60,40,0,240),AMBc,AMBc)
    q=E(t,2.6,0.7)
    if q>0:
        xr=cx-250; arrow(L,xr,yb,xr,yb-(yb-yd)*q,WH,6,22)
    if t>3.3:
        q=P(t,3.3); pill(L,cx-250,yb-250,"1,30 m",44*sc(q),(14,40,22,240),LN,WH)
    L.text((540,1440),"diâmetro à altura do peito",36,WH,False,stroke=3)
# ---- S3: area basal
def S3(L,t,t0=16.17):
    t=t-t0
    tit(L,"Área basal (g)",330,56)
    p=P(t,0.4,0.6); R=150*sc(p,.2,1.05)
    L.circ(540,640,R,(120,84,52,255),TRKs,6)
    for k,r in enumerate((0.7,0.45,0.2)): L.circ(540,640,R*r,None,(170,125,80,255),3)
    if t>1.4:
        q=E(t,1.4,0.5); L.line([(540-R*q,640),(540+R*q,640)],AMBc,7); L.text((540,570),"DAP",34,AMBc,stroke=3)
    if t>3.6:
        L.rrect((70,860,1010,1130),24,CARD,LN,3)
        q=P(t,3.7,0.6); s=sc(q,.4,1.05)
        L.text((540,950),"g  =  π · DAP²",int(80*s),WH)
        if t>5.4:
            L.line([(250,1010),(830,1010)],WH,6)
            L.text((540,1075),"40.000",int(66*sc(P(t,5.4,.5))),AMBc)
    if t>6.6:
        q=P(t,6.6); pill(L,540,1260,"DAP em cm → g em m²",40*sc(q),(14,40,22,240),LN,WH)
# ---- S4: exemplo DAP 30 cm
def S4(L,t,t0=23.69):
    t=t-t0
    tit(L,"Exemplo",330,56)
    p=P(t,0.2,0.6); L.circ(540,650,160*sc(p,.2,1.05),(120,84,52,255),TRKs,6)
    if t>0.8:
        q=E(t,0.8,0.5); L.line([(540-160*q,650),(540+160*q,650)],AMBc,7)
    pill(L,540,880,"DAP = 30 cm",50*sc(P(t,0.8,.5)),(60,40,0,240),AMBc,AMBc) if t>0.8 else None
    if t>1.8:
        q=P(t,1.8,.5); L.text((540,1010),"π · 30² ÷ 40.000",int(60*sc(q)),WH,stroke=3)
    if t>3.0:
        v=0.0707*min(1,(t-3.0)/0.7); q=P(t,3.0)
        pill(L,540,1190,f"g ≈ {v:.4f} m²".replace(".",","),int(66*sc(q)),(60,40,0,240),AMBc,AMBc,padx=60)
    tag(L,"exemplo ilustrativo",395)
# ---- S5: volume do cilindro
def S5(L,t,t0=29.81):
    t=t-t0
    tit(L,"Volume do cilindro",330,54)
    cx=420; yt,yb=560,1160; rx,ry=130,34
    q=E(t,0.2,0.6)
    top=yb-(yb-yt)*q
    L.rrect((cx-rx,top,cx+rx,yb),4,(255,193,7,150),AMBc,5)
    L.ell(cx,yb,rx,ry,0,(255,193,7,200),AMBc,5); L.ell(cx,top,rx,ry,0,(255,224,130,255),AMBc,5)
    L.text((cx,yb+5),"g",40,(60,40,0,255))
    if t>1.4:
        a=E(t,1.4,0.5); arrow(L,cx-rx-70,yb,cx-rx-70,yb-(yb-yt)*a,WH,6,22); L.text((cx-rx-95,(yb+yt)/2),"20 m",44,WH,anchor="rm",stroke=3)
    if t>0.7: L.text((cx,yb+110),"g = 0,0707 m²",38,WH,stroke=3)
    if t>2.4:
        L.rrect((590,700,1020,1000),22,CARD,LN,3)
        L.text((805,770),"V = g · h",int(54*sc(P(t,2.4,.5))),WH)
    if t>3.2:
        L.text((805,860),"0,0707 × 20",int(46*sc(P(t,3.2,.5))),WH,stroke=3)
    if t>4.2:
        v=1.414*min(1,(t-4.2)/0.5); q=P(t,4.2)
        pill(L,805,950,f"{v:.2f} m³".replace(".",","),int(66*sc(q)),(60,40,0,240),AMBc,AMBc)
    tag(L,"exemplo ilustrativo",395)
# ---- S6: tronco afina
def S6(L,t,t0=36.57):
    t=t-t0
    tit(L,"Mas o tronco afina",330,54)
    cx,yb,yt,r0=540,1330,600,120
    q=E(t,0.2,0.7)
    top=yb+(yt-yb)*q
    L.poly(trunk_pts(cx,yb,top,r0),TRK,TRKs,5) if q>.02 else None
    if t>1.0:
        for k,(u,tx) in enumerate([(0.12,""),(0.5,""),(0.88,"")]):
            y=yb+(yt-yb)*u; r=r0*math.sqrt(1-u*0.97); a=E(t,1.0+k*0.3,0.4)
            if a>0:
                arrow(L,cx-r,y,cx+r,y,AMBc,6,20); arrow(L,cx+r,y,cx-r,y,AMBc,6,20)
    if t>2.0:
        q=P(t,2.0); pill(L,540,1420,"diâmetro diminui com a altura",38*sc(q),(14,40,22,240),LN,WH)
    if t>2.8:
        q=P(t,2.8); pill(L,820,820,"≠ cilindro",48*sc(q),(70,20,15,240),RED,WH); xmark(L,820,700,34)
# ---- S7: fator de forma
def S7(L,t,t0=40.41):
    t=t-t0
    tit(L,"Fator de forma (f)",330,54)
    L.rrect((70,540,1010,1010),24,CARD,LN,3)
    q=P(t,0.3,0.6); s=sc(q,.4,1.05)
    L.text((540,640),"f  =",int(76*s),WH,anchor="mm") if False else None
    L.text((200,775),"f  =",int(84*s),WH)
    if t>1.0:
        L.text((620,700),"volume real",int(58*sc(P(t,1.0,.5))),GRNc)
        L.line([(380,775),(880,775)],WH,7)
    if t>1.7:
        L.text((620,850),"volume do cilindro",int(54*sc(P(t,1.7,.5))),AMBc)
    if t>3.2:
        q=P(t,3.2); pill(L,540,1150,"V  =  g · h · f",64*sc(q),(60,40,0,240),AMBc,AMBc,padx=60)
    if t>4.2:
        q=P(t,4.2); pill(L,540,1280,"f sempre menor que 1",38*sc(q),(14,40,22,240),LN,WH)
# ---- S8: Embrapa
FF=[0.4498,0.4543,0.4896,0.4961,0.5533,0.5772]
def S8(L,t,t0=45.69):
    t=t-t0
    tit(L,"Eucalipto: estudo da Embrapa",330,46)
    L.text((540,400),"Rondônia · 6 povoamentos · com casca",32,(190,210,195,255),False,stroke=3)
    x0,x1,y=190,890,860
    def X(v): return x0+(x1-x0)*(v-0.40)/0.20
    L.rrect((x0-30,640,x1+30,1100),20,CARD,LN,3)
    L.line([(x0,y),(x1,y)],WH,6)
    for v in (0.40,0.45,0.50,0.55,0.60):
        L.line([(X(v),y-14),(X(v),y+14)],WH,5); L.text((X(v),y+55),f"{v:.2f}".replace(".",","),34,WH,False)
    for k,v in enumerate(FF):
        a=2.3+k*0.3; q=P(t,a,.4)
        if q>0: L.circ(X(v),y-70-(k%2)*50,16*sc(q,.3,1.1),AMBc,WH,3); L.line([(X(v),y-70-(k%2)*50),(X(v),y)],(255,193,7,120),3)
    if t>5.3:
        q=E(t,5.3,0.6); L.rrect((X(0.4498),y-12,X(0.4498)+(X(0.5772)-X(0.4498))*q,y+12),8,GRNc)
    if t>5.5:
        L.text((X(0.4498),960),"0,45",50*sc(P(t,5.5)),AMBc)
    if t>6.9:
        L.text((X(0.5772),960),"0,58",50*sc(P(t,6.9)),AMBc)
    if t>7.3:
        q=P(t,7.3); pill(L,540,1230,"f  entre 0,45 e 0,58",42*sc(q),(60,40,0,240),AMBc,AMBc)
# ---- S9: resultado
def S9(L,t,t0=53.53):
    t=t-t0
    tit(L,"Aplicando f = 0,5",330,54)
    bx=140
    L.text((bx,560),"cilindro",38,WH,anchor="lm",stroke=3)
    q=E(t,0.3,0.7); L.rrect((bx,600,bx+int(780*q)+4,700),16,RED,WH,3)
    if q>.9: L.text((bx+750,650),"1,41 m³",44,WH,anchor="rm",stroke=3)
    if t>0.9:
        L.text((540,820),"× 0,5",int(80*sc(P(t,0.9,.5))),AMBc,stroke=4)
    if t>2.6:
        L.text((bx,960),"volume real",38,WH,anchor="lm",stroke=3)
        q=E(t,2.6,0.7); L.rrect((bx,1000,bx+int(390*q)+4,1100),16,GRNc,WH,3)
        if q>.9: L.text((bx+400,1050),"0,7 m³",44,WH,anchor="lm",stroke=3)
    if t>5.3:
        q=P(t,5.3); pill(L,540,1260,"metade do cilindro",50*sc(q),(60,40,0,240),AMBc,AMBc,padx=60)
    tag(L,"exemplo ilustrativo",395)
def S10(L,t,t0=60.33):
    p=P(t,t0+0.1,0.6); L.text((540,880),"Curta e siga",int(100*sc(p,.3,1.1)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*sc(p,.3,1.1)),AMBc,stroke=5)
    L.text((540,1180),"@sylv_solutions",52,WH,False,stroke=3)
BND=[0]+[round(a-0.15,2) for a,b in TT[1:]]+[TOTAL]
FN=[S0,S1,S2,S3,S4,S5,S6,S7,S8,S9,S10]
SCx=[]
for i,f in enumerate(FN):
    a=BND[i]-(0.25 if i else 0); b=BND[i+1]+0.25
    SCx.append((f,a,b))
def wrapper(f,a0):
    def g(L,t): 
        try: return f(L,t,BND[FN.index(f)]) if f.__code__.co_argcount>2 else f(L,t)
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
