import sys,json
from fs_lib import *
TOTAL=60.0
SC=[]
TC=[]
MC=[]
ALL=[]
SUBS=[]
BG=r2.BG.copy().convert("RGBA")
def ccam(t):
    for i in range(len(ALL)-1):
        if ALL[i]<=t<ALL[i+1]: s,e=ALL[i],ALL[i+1]; break
    else: s,e=ALL[-2],ALL[-1]
    u=min(1,(t-s)/(e-s)); z=1.04+0.04*u
    z*=1+0.08*(1-ease((t-s-0.12)/0.45))
    return z,540,900
def xform(cl,t):
    z,cx,cy=ccam(t); a=np.array(cl)
    M=np.array([[z,0,540-z*cx],[0,z,960-z*cy]],np.float32)
    return Image.fromarray(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),"RGBA")
def wipe2(im,t):
    for tc in TC:
        dur=0.55; u=(t-(tc-dur/2))/dur
        if 0<=u<=1:
            l,d=newlayer(); bw=1500; sl=360; x=-bw-sl+(W+bw+2*sl)*ease(u)
            d.polygon([(x+sl,0),(x+bw+sl,0),(x+bw,H),(x,H)],fill=(5,12,7,255)); d.line([(x+bw+sl,0),(x+bw,H)],fill=(255,193,7,255),width=10); comp(im,l)
    for i,tc in enumerate(MC):
        dur=0.34; u=(t-(tc-dur/2))/dur
        if 0<=u<=1:
            l,d=newlayer(); e=ease(u); mode=i%3
            if mode==0: x=-W-300+(2*W+600)*e; d.polygon([(x+300,0),(x+W+300,0),(x+W,H),(x,H)],fill=(8,26,14,255)); d.line([(x+W+300,0),(x+W,H)],fill=(255,255,255,255),width=8)
            elif mode==1: x=W+300-(2*W+600)*e; d.polygon([(x-300,0),(x+W-300,0),(x+W,H),(x,H)],fill=(8,26,14,255)); d.line([(x,H),(x-300,0)],fill=(255,255,255,255),width=8)
            else: y=-H-200+(2*H+400)*e; d.rectangle([0,y,W,y+H],fill=(8,26,14,255)); d.line([0,y+H,W,y+H],fill=(255,193,7,255),width=10)
            comp(im,l)
def subs(im,t):
    for (a,b,s) in SUBS:
        if a<=t<=b+0.05:
            fs=46 if len(s)<60 else 42; L=Lay(); f=F(fs); lines=wrap(s,f,940); y0=1650-(len(lines)-1)*30
            for i,ln in enumerate(lines): L.text((540,y0+i*60),ln,fs,(255,255,255,255),stroke=6)
            comp(im,L.done(),min(1,(t-a)/0.12)); return
def frame_full(t):
    im=BG.copy(); r2.particles(im,t)
    cl=Image.new("RGBA",(W,H),(0,0,0,0))
    for fn,a,b in SC:
        if a-0.05<=t<=b+0.05: scene(cl,t,a,b,fn)
    im.alpha_composite(xform(cl,t))
    wipe2(im,t); subs(im,t)
    im.alpha_composite(logo,((W-logo.width)//2,40))
    return im
if __name__=="__main__":
    m=sys.argv[1]
    if m=="frames":
        ts=[float(x) for x in sys.argv[2].split(",")]
        ims=[frame_full(x).convert("RGB").resize((360,640)) for x in ts]
        sh=Image.new("RGB",(360*6,640*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*360,(i//6)*640))
        sh.save("/tmp/fs_sheet.png")
    else:
        import subprocess
        out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame_full(i/30).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
