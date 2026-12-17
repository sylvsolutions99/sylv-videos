import math,random,json,sys
import numpy as np,cv2
import cairocffi as cairo
from PIL import Image,ImageDraw
import r2
from r2 import F,ease,newlayer,comp,WHITE,GREEN,AMB,logo,W,H
from fl2 import win,bounce,FS
from flbase import wrap
EV=set()
def snd(kind,a,t):
    if a<=t<a+0.0334: EV.add((round(a,2),kind))
GRN=(76,175,80); DK=(14,36,20); BLUE=(90,175,255); RED=(235,72,62); CGR=(120,128,135); BRN=(150,100,60)
def A(c,a): return tuple(c[:3])+(int(a),)

SUBS_="₀₁₂₃₄₅₆₇₈₉"
def _sub_text(d,xy,txt,fs,fill,bold,anchor,st):
    segs=[]
    for ch in txt:
        sub=ch in SUBS_
        c2=str(SUBS_.index(ch)) if sub else ch
        if segs and segs[-1][1]==sub: segs[-1][0]+=c2
        else: segs.append([c2,sub])
    fn=F(fs,bold); fsub=F(max(8,int(fs*0.62)),bold)
    wd=[ (fsub if sb else fn).getlength(tx) for tx,sb in segs]; tot=sum(wd)
    x,y=xy; x0=x-tot/2 if anchor[0]=="m" else (x if anchor[0]=="l" else x-tot)
    for (tx,sb),w in zip(segs,wd):
        kw=dict(font=(fsub if sb else fn),fill=fill,anchor="lm")
        if st: kw.update(stroke_width=st,stroke_fill=(0,0,0,200))
        d.text((x0,y+(fs*0.22 if sb else 0)),tx,**kw); x0+=w
class Lay:
    def __init__(s):
        s.sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); s.c=cairo.Context(s.sf); s.c.set_antialias(cairo.ANTIALIAS_BEST)
        s.base=Image.new("RGBA",(W,H),(0,0,0,0)); s.tx=[]
    def _col(s,col):
        a=col[3] if len(col)>3 else 255; s.c.set_source_rgba(col[0]/255,col[1]/255,col[2]/255,a/255)
    def _fs(s,fill,stroke,w):
        c=s.c
        if fill is not None:
            s._col(fill)
            if stroke is not None: c.fill_preserve()
            else: c.fill()
        if stroke is not None:
            s._col(stroke); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        if fill is None and stroke is None: c.new_path()
    def circ(s,x,y,r,fill=None,stroke=None,w=2):
        s.c.new_path(); s.c.arc(x,y,max(r,0.01),0,6.2832); s._fs(fill,stroke,w)
    def ell(s,x,y,rx,ry,rot=0,fill=None,stroke=None,w=2):
        c=s.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(rx,0.01),max(ry,0.01)); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); s._fs(fill,stroke,w)
    def poly(s,pts,fill=None,stroke=None,w=2,close=True):
        c=s.c; c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        if close: c.close_path()
        s._fs(fill,stroke,w)
    def line(s,pts,col,w=3,cap=True):
        c=s.c; c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        s._col(col); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND if cap else cairo.LINE_CAP_BUTT); c.stroke()
    def rrect(s,box,r,fill=None,stroke=None,w=2):
        x0,y0,x1,y1=box; r=min(r,(x1-x0)/2,(y1-y0)/2); c=s.c; c.new_path()
        c.arc(x1-r,y0+r,r,-1.5708,0); c.arc(x1-r,y1-r,r,0,1.5708); c.arc(x0+r,y1-r,r,1.5708,3.1416); c.arc(x0+r,y0+r,r,3.1416,4.7124); c.close_path(); s._fs(fill,stroke,w)
    def bez(s,start,segs,fill=None,stroke=None,w=2,close=True):
        c=s.c; c.new_path(); c.move_to(*start)
        for sg in segs:
            if len(sg)==6: c.curve_to(*sg)
            else: c.line_to(*sg)
        if close: c.close_path()
        s._fs(fill,stroke,w)
    def rgrad(s,x,y,r,c_in,c_out,fx=-0.3,fy=-0.3):
        g=cairo.RadialGradient(x+fx*r,y+fy*r,0,x,y,r); g.add_color_stop_rgba(0,*[v/255 for v in c_in[:3]],(c_in[3] if len(c_in)>3 else 255)/255); g.add_color_stop_rgba(1,*[v/255 for v in c_out[:3]],(c_out[3] if len(c_out)>3 else 255)/255)
        s.c.new_path(); s.c.arc(x,y,max(r,0.01),0,6.2832); s.c.set_source(g); s.c.fill()
    def glow(s,x,y,r,col,a=1.0):
        g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*[v/255 for v in col[:3]],0.9*a); g.add_color_stop_rgba(0.4,*[v/255 for v in col[:3]],0.35*a); g.add_color_stop_rgba(1,*[v/255 for v in col[:3]],0)
        s.c.new_path(); s.c.arc(x,y,r,0,6.2832); s.c.set_source(g); s.c.fill()
    def text(s,xy,txt,fs,fill=(255,255,255,255),bold=True,anchor="mm",stroke=0):
        s.tx.append((xy,txt,fs,fill,bold,anchor,stroke))
    def flush(s):
        buf=bytes(s.sf.get_data()); im=Image.frombuffer("RGBA",(W,H),buf,"raw","BGRa",0,1)
        s.base.alpha_composite(im)
        s.c.save(); s.c.set_operator(cairo.OPERATOR_CLEAR); s.c.paint(); s.c.restore(); s.sf.flush()
        if s.tx:
            d=ImageDraw.Draw(s.base)
            for (xy,txt,fs,fill,bold,anchor,st) in s.tx:
                fs=max(8,int(fs))
                if any(ch in SUBS_ for ch in txt): _sub_text(d,xy,txt,fs,fill,bold,anchor,st)
                elif st: d.text(xy,txt,font=F(fs,bold),fill=fill,anchor=anchor,stroke_width=st,stroke_fill=(0,0,0,200))
                else: d.text(xy,txt,font=F(fs,bold),fill=fill,anchor=anchor)
            s.tx=[]
    def sprite(s,im,cx,cy,sc=1.0,a=1.0):
        s.flush()
        if sc!=1.0: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
        if a<1.0:
            al=im.getchannel("A").point(lambda v:int(v*a)); im=im.copy(); im.putalpha(al)
        s.base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
    def done(s): s.flush(); return s.base
def pill(L,cx,cy,txt,fs=34,fill=(14,40,22,240),line=(120,200,130,255),col=(255,255,255,255),padx=40,h=None,icon=None):
    f=F(fs); w=int(f.getlength(txt))+padx*2+(fs*1.5 if icon else 0); h=h or int(fs*1.9)
    L.rrect((cx-w/2,cy-h/2,cx+w/2,cy+h/2),h/2,fill,line,3)
    if icon: icon(L,cx-w/2+padx*0.6+fs*0.6,cy,fs*1.2)
    L.text((cx+(fs*0.75 if icon else 0),cy),txt,fs,col)
    return w
def xmark(L,x,y,s,col=(255,70,60,255),w=12):
    L.line([(x-s,y-s),(x+s,y+s)],col,w); L.line([(x-s,y+s),(x+s,y-s)],col,w)
def checkm(L,x,y,s,col=(120,230,120,255),w=12): L.line([(x-s,y),(x-s*0.3,y+s*0.7),(x+s,y-s*0.7)],col,w)
def atom(L,x,y,r,kind,lab=True,a=255):
    col={'C':CGR,'O':RED,'H':(245,245,245),'N':(90,130,255)}[kind]
    L.rgrad(x,y,r,A(tuple(min(255,int(v*1.4)) for v in col),a),A(tuple(int(v*0.55) for v in col),a))
    L.circ(x,y,r,None,(255,255,255,int(a*0.5)),max(1.5,r*0.07))
    if lab and r>9: L.text((x,y),kind,int(r*1.05),(255,255,255,a) if kind!='H' else (30,30,30,a))
def rot(x,y,cx,cy,ang): ca,sa=math.cos(ang),math.sin(ang); dx,dy=x-cx,y-cy; return cx+dx*ca-dy*sa,cy+dx*sa+dy*ca
def co2(L,x,y,s,ang=0,a=255,lab=True):
    d=s*1.0
    for (ox,k,r) in ((-d,'O',s*0.5),(d,'O',s*0.5),(0,'C',s*0.55)):
        px,py=rot(x+ox,y,x,y,ang); atom(L,px,py,r,k,lab,a)
def h2o(L,x,y,s,ang=0,a=255,lab=True,spread=1.0):
    d=s*0.85*spread
    atom_pos=[(0,0,'O',s*0.55)]+[(sg*math.sin(0.91)*d,math.cos(0.91)*d,'H',s*0.34) for sg in (-1,1)]
    for ox,oy,k,r in atom_pos[::-1]:
        px,py=rot(x+ox,y+oy,x,y,ang); atom(L,px,py,r,k,lab,a)
def o2(L,x,y,s,ang=0,a=255,lab=True):
    for ox in (-s*0.45,s*0.45):
        px,py=rot(x+ox,y,x,y,ang); atom(L,px,py,s*0.5,'O',lab,a)
def glucose(L,x,y,R,a=255,lab=True,p=1.0):
    ang0=math.radians(-90); pts=[(x+R*math.cos(ang0+k*math.pi/3),y+R*math.sin(ang0+k*math.pi/3)) for k in range(6)]
    L.poly(pts,(255,255,255,int(18*a/255)),(235,245,235,a),max(3,R*0.06))
    for k,(px,py) in enumerate(pts):
        if k==0: atom(L,px,py,R*0.2,'O',lab,a)
        else:
            atom(L,px,py,R*0.14,'C',False,a)
            ox,oy=px+(px-x)*0.5,py+(py-y)*0.5
            L.line([(px,py),(ox,oy)],(235,245,235,a),max(2,R*0.04))
            if lab and k>1: L.text((ox+(px-x)*0.12,oy+(py-y)*0.12),"OH",int(R*0.16),(255,150,140,a))
    if lab: L.text((x+(pts[1][0]-x)*1.55,pts[1][1]-R*0.35),"CH₂OH",int(R*0.17),(255,150,140,a))
def gear(L,x,y,r,rotn,fill=(150,160,170,255),teeth=10):
    pts=[]
    for k in range(teeth*4):
        ang=rotn+k*2*math.pi/(teeth*4); rr_=r if (k%4 in (0,1)) else r*0.8; pts.append((x+rr_*math.cos(ang),y+rr_*math.sin(ang)))
    L.poly(pts,fill,(230,235,240,255),3); L.circ(x,y,r*0.35,(20,30,24,255),(230,235,240,255),3)
def cloud(L,x,y,s,col=(235,242,248,255)):
    for ox,oy,r in ((-0.9,0.1,0.55),(-0.3,-0.3,0.75),(0.4,-0.2,0.7),(1.0,0.1,0.5),(0.1,0.15,0.7)): L.circ(x+ox*s,y+oy*s,r*s,col)
def sun(L,x,y,r,t,a=1.0):
    L.glow(x,y,r*3.2,(255,200,60),a)
    for k in range(14):
        ang=t*0.5+k*2*math.pi/14; L.line([(x+math.cos(ang)*r*1.25,y+math.sin(ang)*r*1.25),(x+math.cos(ang)*r*(1.7+0.15*math.sin(t*3+k)),y+math.sin(ang)*r*(1.7+0.15*math.sin(t*3+k)))],(255,214,80,int(255*a)),max(4,r*0.1))
    L.rgrad(x,y,r,(255,240,150,int(255*a)),(255,170,30,int(255*a)))
def title(L,txt,y=250,fs=46,col=AMB+(255,)):
    L.text((540,y),txt,fs,col,stroke=4)
def big(L,txt,y,fs,p=1.0,col=(255,255,255,255)):
    L.text((540,y),txt,max(8,int(fs*max(0.3,min(1.12,p)))),col,stroke=5)
def particle_flow(L,x0,y0,x1,y1,t,n=10,r=6,col=(255,255,255,200),spd=0.6,wob=14,seed=0,ph=0):
    rnd=random.Random(seed)
    for i in range(n):
        u=((t*spd+i/n+rnd.random()*0.05+ph)%1.0); x=x0+(x1-x0)*u+math.sin(u*9+i)*wob; y=y0+(y1-y0)*u
        L.circ(x,y,r,A(col,int(col[3]*math.sin(u*math.pi))))
def lerp(a,b,u): return a+(b-a)*u
def scene(cl,t,a0,b0,fn,fi=0.2,fo=0.15):
    snd('pop',a0,t)
    al=win(t,a0,b0,fi,fo)
    if al<=0: return
    L=Lay(); fn(L,t); comp(cl,L.done(),al)
def P(t,a,d=0.5): return bounce(t,a,d)
def E(t,a,d=0.4): return ease((t-a)/d)
def arrow(L,x0,y0,x1,y1,col=(255,255,255,255),w=8,head=26):
    ang=math.atan2(y1-y0,x1-x0); L.line([(x0,y0),(x1-head*0.6*math.cos(ang),y1-head*0.6*math.sin(ang))],col,w)
    L.poly([(x1,y1),(x1-head*math.cos(ang-0.45),y1-head*math.sin(ang-0.45)),(x1-head*math.cos(ang+0.45),y1-head*math.sin(ang+0.45))],col)
def leaf_shape(L,x,y,s,ang,fill=(46,125,50,255),stroke=(200,240,190,255),w=4,vein=True,wid=0.62):
    if s<1: return
    c=L.c; c.save(); c.translate(x,y); c.rotate(ang); c.scale(s*wid,s); c.new_path(); c.move_to(0,1)
    c.curve_to(1.15,0.55,1.1,-0.55,0,-1); c.curve_to(-1.1,-0.55,-1.15,0.55,0,1); c.close_path(); c.restore()
    L._fs(fill,stroke,w)
    if vein:
        pts=[rot(x,y+s*k,x,y,ang) for k in (1.0,-0.95)]; L.line(pts,(200,240,190,255),max(2,w*0.8))
        for k in (0.6,0.25,-0.1,-0.45,-0.75):
            for sg in (-1,1):
                a=rot(x,y+s*k,x,y,ang); b=rot(x+sg*s*wid*(0.55-0.25*abs(k)),y+s*(k-0.22),x,y,ang)
                L.line([a,b],(200,240,190,200),max(2,w*0.55))
def logh(L,x,y,w,h,a=255):
    L.rrect((x-w/2,y-h/2,x+w/2,y+h/2),h*0.18,A((150,100,58),a),A((90,60,34),a),3)
    for k in range(5): L.line([(x-w/2+12,y-h*0.35+k*h*0.17),(x+w/2-30,y-h*0.35+k*h*0.17+math.sin(k)*3)],A((110,72,40),int(a*0.6)),2)
    L.ell(x+w/2,y,h*0.28,h/2,0,A((205,155,95),a),A((90,60,34),a),3)
    for r in (0.8,0.55,0.3): L.ell(x+w/2,y,h*0.28*r,h/2*r,0,None,A((150,100,58),a),2)
def logsec(L,x,y,r,rings=1.0,a=255):
    L.circ(x,y,r,A((90,62,36),a))
    n=int(10*rings)+1
    for k in range(n,0,-1):
        rr_=r*(0.93*k/n); L.circ(x,y,rr_,A((205,155,95) if k%2 else (180,130,76),a),A((120,80,44),int(a*0.7)),2)
    L.circ(x,y,r*0.05,A((110,70,40),a))
    for ang in (0.4,2.2,4.1): L.line([(x+math.cos(ang)*r*0.1,y+math.sin(ang)*r*0.1),(x+math.cos(ang)*r*0.9,y+math.sin(ang)*r*0.9)],A((110,72,40),int(a*0.5)),2)
import inspect
_ns=dict(r2.__dict__); _src=inspect.getsource(r2.side_tree).replace("crown_r*0.4","crown_r*1.2").replace('k=("t",','k=("t2",')
exec(_src,_ns); fs_side_tree=_ns['side_tree']
