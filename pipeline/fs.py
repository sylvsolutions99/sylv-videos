import sys,json
from fs_lib import *
import fs_a,fs_b
from fs_a import *
from fs_b import *
TOTAL=89.35
SC=[(S1,0,5.8),(S2,5.6,8.5),(S3,8.3,13.4),(S4,13.2,15.1),(S5,14.9,20.1),(S6,19.9,24.1),(S7,23.9,25.8),(S8,25.6,30.6),(S9,30.4,36.4),(S10,36.2,45.1),(S11,44.9,48.8),(S12,48.6,51.6),(S13,51.4,55.1),(S14,54.9,57.3),(S15,57.1,59.7),(S16,59.5,63.3),(S17,63.1,66.2),(S18,66.0,68.8),(S19,68.6,76.8),(S20,76.6,84.2),(S21,84.0,87.6),(S22,87.4,TOTAL)]
TC=[8.4,20.0,30.5,36.3,48.7,57.2,68.7,76.7,84.1]
MC=[5.7,13.3,15.0,24.0,25.7,45.0,51.5,55.0,59.6,63.2,66.1,87.5]
ALL=sorted([0.0]+TC+MC+[TOTAL])
SUBS=[(0.0,1.5,"Existe uma fábrica..."),(1.6,2.7,"sem chaminé,"),(2.8,3.8,"sem motor"),(3.9,5.6,"e sem energia elétrica."),(5.9,8.2,"Ela transforma ar em madeira."),(8.5,10.4,"Essa fábrica é a árvore."),(10.6,13.1,"E o processo se chama fotossíntese."),(13.3,14.8,"Tudo começa na folha."),(15.0,19.9,"Dentro das células, nos cloroplastos, a clorofila absorve a luz do sol."),(20.05,23.9,"Essa energia quebra a molécula de água que a raiz trouxe do solo."),(24.0,25.6,"O oxigênio é liberado."),(25.8,30.5,"Ao mesmo tempo, o gás carbônico entra pelos estômatos, os poros da folha."),(30.7,34.4,"Com a energia da luz, o carbono do gás carbônico é fixado"),(34.6,36.2,"e forma a glicose."),(36.4,37.6,"A equação é esta:"),(37.8,41.8,"6 CO₂ + 6 H₂O + luz"),(41.9,44.8,"produzem uma glicose e 6 O₂."),(45.0,48.6,"A árvore usa parte dessa glicose como energia para viver."),(48.7,51.4,"E o resto vira celulose e lignina."),(51.6,55.0,"Celulose e lignina formam a parede das células."),(55.1,56.9,"E é isso que chamamos de madeira."),(57.2,58.0,"Então..."),(58.1,59.6,"De onde vem a madeira?"),(59.8,61.5,"Do solo, quase nada."),(61.6,63.2,"Menos de 1%."),(63.3,66.0,"A massa da madeira vem do ar e da água."),(66.2,68.6,"Metade da madeira seca é carbono."),(68.8,72.6,"Cada tonelada de madeira seca guarda meia tonelada de carbono,"),(72.6,76.7,"que veio de quase duas toneladas de gás carbônico retiradas do ar."),(76.85,79.5,"É essa conta que o inventário florestal faz,"),(79.5,84.0,"medindo diâmetro e altura para estimar volume, biomassa e carbono."),(84.25,86.1,"Toda madeira que você já viu,"),(86.3,87.45,"um dia foi ar.")]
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
