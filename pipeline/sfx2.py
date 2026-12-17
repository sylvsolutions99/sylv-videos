import numpy as np, wave, subprocess
SR=44100; D=68.75; L=int(D*SR); out=np.zeros(L); rng=np.random.default_rng(2)
def put(t,s,g=1.0):
    i=int(t*SR)
    if i<0 or i>=L: return
    s=s*g; e=min(L,i+len(s)); out[i:e]+=s[:e-i]
def tt(d): return np.arange(int(d*SR))/SR
def tick(): t=tt(0.04); return np.sin(2*np.pi*2200*t)*np.exp(-t*140)*0.5
def pop():
    t=tt(0.14); f=420+900*t/0.14; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)*0.7
def whoosh(d=0.5,up=True):
    t=tt(d); n=rng.standard_normal(len(t)); k=np.ones(40)/40; lp=np.convolve(n,k,'same'); hp=n-lp
    env=np.sin(np.pi*t/d)**2; return (0.6*lp+0.25*hp)*env*1.4
def thud():
    t=tt(0.6); s=np.sin(2*np.pi*(70-40*t)*t)*np.exp(-t*9); n=rng.standard_normal(len(t))*np.exp(-t*60)*0.5; return (s+n)*1.1
def chime(base=880):
    t=tt(1.0); s=sum(np.sin(2*np.pi*base*m*t)*a for m,a in [(1,1),(1.5,.6),(2,.5)])*np.exp(-t*4.5); return s*0.35
def scratch():
    t=tt(0.35); n=rng.standard_normal(len(t)); return n*np.exp(-t*8)*0.25*np.sin(2*np.pi*14*t)**2
def sparkle(): t=tt(0.3); return (np.sin(2*np.pi*2600*t)+np.sin(2*np.pi*3900*t)*0.6)*np.exp(-t*14)*0.25
TC=[11.62,23.10,29.66,36.32,46.85,57.15,64.15]
for tc in TC: put(tc-0.32,whoosh(0.6),0.7)
put(0.8,whoosh(0.8),0.5); put(2.2,whoosh(1.2),0.6)
for i in range(30): put(3.9+i*0.08,tick(),0.35)
put(0.3,pop(),0.5); put(4.9,pop(),0.7); put(9.9,pop(),0.7); put(10.4,scratch(),0.9)
for a in (11.7,16.4,20.4,20.95): put(a,pop(),0.7)
for a in (23.2,26.35,27.0,27.45): put(a,pop(),0.7)
put(29.8,whoosh(0.6),0.5)
for a in (30.5,31.4,32.6,33.2): put(a,sparkle(),0.9)
put(32.0,scratch(),0.9); put(33.7,whoosh(0.4),0.6); put(34.15,thud(),1.0); put(34.3,chime(784),0.8)
for i in range(14): put(36.6+i*0.12,tick(),0.5)
put(39.5,pop(),0.8); put(42.9,pop(),0.8)
for i in range(25): put(43.0+i*0.08,tick(),0.3)
put(44.6,tick(),0.8)
put(46.95,whoosh(0.4),0.5)
for a in (47.8,51.1,54.0): put(a,pop(),0.7); put(a+0.15,scratch(),0.6)
put(57.5,thud(),1.2); put(57.5,whoosh(0.3),0.4)
for a in (59.8,61.6,62.9): put(a,pop(),0.7); put(a+0.1,chime(1046),0.4)
for a in (64.3,65.5,65.9): put(a,pop(),0.9)
put(67.2,chime(880),1.0); put(67.3,chime(1320),0.6)
out=np.clip(out/max(1,np.abs(out).max()),-1,1)
w=wave.open("/home/claude/sfx2.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767*0.9).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/home/claude/fl.mp3","-i","/home/claude/sfx2.wav","-filter_complex","[1:a]volume=0.4[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95","-t","68.75","/home/claude/fl_mix.mp3"],check=True)
print("ok")
