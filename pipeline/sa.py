import sys,os,json
sys.path.insert(0,"/home/claude")
import fs
from fs_lib import *
import numpy as np
TM=json.load(open("/home/claude/sa/tm.json")); TT=TM["tm"]; TOTAL=TM["total"]+0.3
AMBc=(255,193,7,255); WH=(255,255,255,255); CARD=(10,34,20,235); LN=(120,200,130,255)
# ---- simulation (real numbers)
rng=np.random.default_rng(7)
N=100
sig=np.sqrt(np.log(1+0.4**2))
z=rng.normal(size=(N,N)); 
import cv2 as _cv
zs=_cv.GaussianBlur(z,(0,0),3); zs=zs/zs.std()
V=np.exp(sig*(0.6*zs+0.8*rng.normal(size=(N,N)))); V=V/V.mean()*210  # m3/ha-like
CVs=V.std()/V.mean(); TRUE=V.mean()
flat=V.ravel(); perm=rng.permutation(flat.size)
run=np.cumsum(flat[perm[:200]])/np.arange(1,201)
NR=400; reps=np.array([np.cumsum(flat[rng.permutation(flat.size)[:100]])/np.arange(1,101) for _ in range(NR)])
lo=np.percentile(reps,5,axis=0)/TRUE; hi=np.percentile(reps,95,axis=0)/TRUE; runr=run[:100]/TRUE
print("CV sim",CVs,"true",TRUE,"run end",runr[-1],"band100",lo[-1],hi[-1],file=sys.stderr)
# forest sprite
X0,Y0,PX=90,420,9.0
def forest_img(vals,hl=None):
    L=Lay()
    for i in range(N):
        for j in range(N):
            v=vals[i,j]/210; u=min(1,max(0,(v-0.4)/1.4))
            col=(int(30+60*u),int(100+110*u),int(45+35*u),255)
            L.circ(X0+j*PX+PX/2,Y0+i*PX+PX/2,2.2+2.0*u,col)
    return L.done()
FOR=forest_img(V)
def fp(i,j): return X0+j*PX+PX/2,Y0+i*PX+PX/2
rs=np.random.default_rng(3)
sel=perm[:200]
def tit(L,txt,y=330,fs=54,col=AMBc): L.text((540,y),txt,fs,col,stroke=4)

WINE=(150,25,55,255); GLS=(220,235,230,90)
def S0(L,t,t0=0.0):
    tit(L,"Qualidade do vinho",330,56,AMBc)
    pb=P(t,t0+0.1,0.6)
    # garrafa
    bx,by=330,1000
    L.rrect((bx-95,by-300,bx+95,by+260),40,(20,70,40,255),(130,200,140,255),5)
    L.rrect((bx-38,by-470,bx+38,by-290),16,(20,70,40,255),(130,200,140,255),5)
    L.rrect((bx-45,by-490,bx+45,by-455),8,(200,170,60,255))
    L.rrect((bx-70,by-60,bx+70,by+120),12,(235,225,200,255)); L.text((bx,by+30),"TINTO",34,(90,30,40,255))
    # taca
    gx,gy=760,1000
    fill=min(1.0,max(0,(t-t0-0.6)/1.6))
    L.poly([(gx-130,gy-200),(gx+130,gy-200),(gx+90,gy+10),(gx,gy+60),(gx-90,gy+10)],GLS,(220,235,230,255),5)
    if fill>0:
        h=210*fill*0.55
        L.poly([(gx-88-0*h,gy+10-h),(gx+88,gy+10-h),(gx+80,gy+10),(gx,gy+55),(gx-80,gy+10)],WINE)
    L.line([(gx,gy+60),(gx,gy+270)],(220,235,230,255),9); L.line([(gx-90,gy+275),(gx+90,gy+275)],(220,235,230,255),12)
    if 0<fill<1: L.line([(bx+80,by-480),(gx-40,gy-210)],WINE,10)
    if t>t0+1.9:
        p=P(t,t0+1.9); pill(L,gx,1390,"um gole basta",46*max(.4,min(1.1,p)),(60,40,0,240),AMBc,AMBc)
    if t>t0+3.1:
        p=P(t,t0+3.1); pill(L,bx,1390,"garrafa toda",40*max(.4,min(1.1,p)),(70,20,15,240),(235,72,62,255),WH); xmark(L,bx,1250,40)
def S1(L,t,t0=0.0):
    t=t-t0
    u=E(t,0.1,0.9); L.sprite(FOR,540,960,1.0,u)
    tit(L,"10.000 árvores",330,70,WH)
    if t>3.0:
        n=int(200*min(1,(t-3.0)/2.4))
        for k in sel[:n]:
            i,j=divmod(int(k),N); x,y=fp(i,j); L.circ(x,y,8,AMBc,(255,255,255,255),2)
        pill(L,540,1370,"só 200 medidas",44,(60,40,0,240),AMBc,AMBc)
    if t>5.4: p=P(t,5.4); pill(L,540,1448,"erro menor que 10%",40*max(0.4,min(1.1,p)),(14,40,22,240),LN,WH)
def S2(L,t,t0=6.2):
    L.sprite(FOR,540,960,1.0,0.35)
    tit(L,"Parcelas sorteadas",330,56)
    L.rrect((X0-10,Y0,X0+40,Y0+N*PX),8,(90,90,95,255)); L.text((X0+15,Y0+N*PX/2),"estrada",30,WH,anchor="mm")
    r=np.random.default_rng(11)
    for k in range(18):
        a=t0+0.35+k*0.17; p=P(t,a,0.4)
        if p<=0: continue
        cx=X0+90+r.random()*(N*PX-130); cy=Y0+30+r.random()*(N*PX-60); s=34*p
        L.rrect((cx-s,cy-s,cx+s,cy+s),6,(255,193,7,70),AMBc,5)
    pill(L,540,1350,"posição aleatória",44,(14,40,22,240),LN,WH)
    if t>t0+2.9:
        p=P(t,t0+2.9); L.line([(540-250,1500),(540+250,1500)],(0,0,0,0),1)
        pill(L,540,1450,"não onde é fácil chegar",40*max(0.4,min(1.1,p)),(70,20,15,240),(235,72,62,255),WH)
        xmark(L,X0+15,Y0+N*PX/2+120,26)
def S3(L,t,t0=11.4):
    tit(L,"Uma parcela",330,60)
    p=P(t,t0+0.1,0.6); s=330*p
    L.rrect((540-s,860-s,540+s,860+s),10,(20,60,32,240),AMBc,8)
    r=np.random.default_rng(5)
    for k in range(14):
        a=t0+0.5+k*0.12; q=P(t,a,0.4)
        if q<=0: continue
        x=540+(r.random()*2-1)*270; y=860+(r.random()*2-1)*270; R=(14+r.random()*22)*q
        L.circ(x,y,R,(60,150,70,255),(200,240,190,255),3); L.circ(x,y,R*0.35,(120,80,40,255))
    if t>t0+2.2:
        v=int(212*min(1,(t-t0-2.2)/1.0)); p=P(t,t0+2.2)
        pill(L,540,1320,f"{v} m³/ha",70*max(0.4,min(1.1,p)),(60,40,0,240),AMBc,AMBc,padx=60)
        L.text((540,1420),"estimativa de 1 parcela",38,WH,False,stroke=3)
def S4(L,t,t0=15.9,t1=21.6):
    t1=BND[5]
    tit(L,"Soma de parcelas",330,56)
    gx0,gx1,gy0,gy1=140,980,540,1190
    L.rrect((gx0-30,gy0-40,gx1+30,gy1+40),16,CARD,LN,3)
    def X(n): return gx0+(gx1-gx0)*math.log(n)/math.log(100)
    def Y(r): return gy1-(gy1-gy0)*(r-0.6)/0.8
    L.line([(gx0,Y(1)),(gx1,Y(1))],AMBc,4); L.text((gx1-10,Y(1)-26),"média real",32,AMBc,anchor="rm")
    u=E(t,t0+0.6,t1-t0-1.4); n=max(1,int(1+99*u)); 
    pts_hi=[(X(k),Y(min(1.4,hi[k-1]))) for k in range(1,n+1)]; pts_lo=[(X(k),Y(max(0.6,lo[k-1]))) for k in range(n,0,-1)]
    if n>1: L.poly(pts_hi+pts_lo,(255,193,7,60))
    if n>1: L.line([(X(k),Y(runr[k-1]*(1 if k>1 else 1))) for k in range(1,n+1)],(120,230,130,255),6)
    L.circ(X(n),Y(runr[n-1]),11,WH)
    for tk in (1,10,100): L.text((X(tk),gy1+75),str(tk),34,WH,False)
    L.text((560,gy1+130),"nº de parcelas",32,(190,210,195,255),False)
    pill(L,540,1400,f"n = {n} parcelas",46,(14,40,22,240),LN,WH)
def hom_grid(L,cx,cy,cv,seed,n=7,sp=56):
    r=np.random.default_rng(seed)
    for i in range(n):
        for j in range(n):
            R=max(5,(20*(1+cv*r.normal()))*0.62*(1)); L.circ(cx+(j-(n-1)/2)*sp,cy+(i-(n-1)/2)*sp,min(R,27),(70,170,85,255))
def S5(L,t,t0=21.6):
    tit(L,"Quanto varia a floresta?",330,50)
    for k,(cx,nm,cv,sd) in enumerate([(300,"Homogênea",0.12,1),(780,"Heterogênea",0.6,2)]):
        p=P(t,t0+0.2+k*0.5,0.5)
        if p<=0: continue
        L.rrect((cx-215,520,cx+215,1180),20,CARD,LN,3)
        L.text((cx,580),nm,40*max(.3,p),WH); hom_grid(L,cx,830,cv,sd,6,58)
        if t>t0+1.4+k*0.5: pill(L,cx,1260,f"CV {int(cv*100)}%",50,(60,40,0,240),AMBc,AMBc)
    L.text((540,1350),"CV = variação entre as parcelas",38,WH,False,stroke=3)
def S6(L,t,t0=27.3):
    tit(L,"Suficiência amostral",330,54)
    p=P(t,t0+0.2,0.6); s=max(.3,p)
    L.rrect((60,560,1020,1160),24,CARD,LN,3)
    L.text((230,860),"n  =",int(110*s),WH)
    if t>t0+1.0: L.text((640,780),"t² · CV²",int(100*s),AMBc)
    if t>t0+1.0: L.line([(380,860),(900,860)],WH,8)
    if t>t0+1.6: L.text((640,950),"E²",int(100*s),AMBc)
    for k,tx in enumerate(["t = valor de Student (≈ 2)","CV = coeficiente de variação","E = erro admitido"]):
        a=t0+2.4+k*0.7
        if t>a: pill(L,540,1240+k*85,tx,38*max(.5,min(1.1,P(t,a))),(14,40,22,240),LN,WH)
def S7(L,t,t0=33.3):
    tit(L,"Na prática",330,60)
    for k,tx in enumerate(["CV = 40%","E = 10%","t ≈ 2"]):
        a=t0+0.3+k*0.9
        if t>a: pill(L,540,560+k*130,tx,52*max(.5,min(1.1,P(t,a))),(14,40,22,240),LN,WH,padx=70)
    if t>t0+3.0:
        p=P(t,t0+3.0); L.text((540,1000),"n = 2² × 0,40² ÷ 0,10²",int(50*max(.4,min(1.05,p))),WH,stroke=3)
    if t>t0+5.3:
        v=int(64*min(1,(t-t0-5.3)/0.8)); p=P(t,t0+5.3)
        pill(L,540,1230,f"{v} parcelas",int(86*max(.4,min(1.1,p))),(60,40,0,240),AMBc,AMBc,padx=70)
def S8(L,t,t0=39.5):
    tit(L,"A variação pesa ao quadrado",330,46)
    for k,(cv,n) in enumerate([(20,16),(40,64),(80,256)]):
        a=t0+0.3+k*1.0; u=E(t,a,0.7)
        y=620+k*250
        L.text((60,y),f"CV {cv}%",44,WH,anchor="lm")
        w=int(8+(n/256*500)*u)
        L.rrect((330,y-45,330+w,y+45),14,AMBc if k==1 else (76,175,80,255),WH,3)
        if u>0.7: L.text((330+w+20,y),f"{n}",56,WH,anchor="lm")
    if t>t0+3.4:
        p=P(t,t0+3.4); pill(L,540,1400,"CV × 2  =  parcelas × 4",50*max(.4,min(1.1,p)),(60,40,0,240),AMBc,AMBc)
def S9(L,t,t0=44.7):
    tit(L,"Resultado",330,56)
    for k,(cx,nm,n,seed) in enumerate([(300,"Homogênea",5,4),(780,"Heterogênea",22,9)]):
        p=P(t,t0+0.2+k*0.8,0.5)
        if p<=0: continue
        L.rrect((cx-215,520,cx+215,1180),20,CARD,LN,3); L.text((cx,580),nm,40*max(.3,p),WH)
        r=np.random.default_rng(seed)
        for q in range(n):
            a=t0+0.8+k*0.8+q*0.1; pp=P(t,a,0.3)
            if pp<=0: continue
            x=cx-170+r.random()*340; y=640+r.random()*480; s=17*pp
            L.rrect((x-s,y-s,x+s,y+s),4,(255,193,7,80),AMBc,4)
        if t>t0+2.8+k*0.5: pill(L,cx,1260,("poucas" if k==0 else "muitas")+" parcelas",38,(14,40,22,240),LN,WH)
def S10(L,t,t0=49.9):
    p=P(t,t0+0.1,0.6); L.text((540,880),"Curta e siga",int(100*max(.3,p)),WH,stroke=5); L.text((540,1010),"o perfil",int(100*max(.3,p)),AMBc,stroke=5)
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
