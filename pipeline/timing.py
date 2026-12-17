import json,sys
L=json.load(open("lines.json")); W=json.load(open("words.json"))
W=W["words"] if isinstance(W,dict) and "words" in W else W
W=[w for w in W if w.get("type","word")=="word"]
tm=[];i=0
for s in L:
    n=len(s.split()); a=W[i]["start"]; b=W[i+n-1]["end"]; tm.append((a,b)); i+=n
assert i==len(W),(i,len(W))
tm[0]=(0.0,tm[0][1])
json.dump({"tm":tm,"total":W[-1]["end"]+0.1},open("tm.json","w")); print(tm)
