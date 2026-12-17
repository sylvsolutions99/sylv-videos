import numpy as np,json,wave,wave as W_
from piper import PiperVoice
v=PiperVoice.load("pt_BR-faber-medium.onnx")
L=json.load(open("lines.json"))
aud=[];tm=[];t=0;sr=v.config.sample_rate
for s in L:
    ch=[np.frombuffer(c.audio_int16_bytes,np.int16).astype(np.float32)/32768 for c in v.synthesize(s)]
    x=np.concatenate(ch); k=np.where(np.abs(x)>0.01)[0]; x=x[k[0]:k[-1]+1]
    tm.append((round(t,2),round(t+len(x)/sr,2))); aud+=[x,np.zeros(int(sr*0.4),np.float32)]; t+=len(x)/sr+0.4
a=np.concatenate(aud); a=a/np.abs(a).max()*0.9
w=wave.open("sa.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
json.dump({"tm":tm,"total":t},open("tm.json","w")); print(sr,tm,t)
