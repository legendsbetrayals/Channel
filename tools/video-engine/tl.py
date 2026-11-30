import json,soundfile as sf,numpy as np
c=json.load(open("cuts.json"))
vo,sr=sf.read("/mnt/user-data/uploads/ee85a449-Test.wav",dtype="float32")
fa,_=sf.read("face48.wav",dtype="float32")
vw=[w for s in json.load(open("vo.json")) for w in s["w"]]
fw=[w for s in json.load(open("face.json")) for w in s["w"]]
def pieces(lo,hi): return [(max(a,lo),min(b,hi)) for a,b in c["vo"] if b>lo and a<hi]
order=[("vo",pieces(0,19.8)),("face",c["face"]["F1"]),("vo",pieces(19.8,24.45)),("face",c["face"]["F2"]),
 ("vo",pieces(24.45,74.75)),("face",[c["face"]["F3"][0],c["face"]["F3"][2]]),("vo",pieces(85.0,93.5)),("face",c["face"]["F4"]),
 ("vo",pieces(93.5,200)),("face",c["face"]["F5"])]
GAP=0.12; t=0.0; out=[]; blocks=[]; words=[]
def fade(x,n=240):
    x=x.copy(); r=np.linspace(0,1,min(n,len(x)//2)); x[:len(r)]*=r[:,None]; x[len(x)-len(r):]*=r[::-1][:,None]; return x
t+=0.4; out.append(np.zeros((int(0.4*sr),2),np.float32))
for kind,segs in order:
    src=vo if kind=="vo" else fa; W=vw if kind=="vo" else fw
    b0=t
    for a,b in segs:
        x=fade(src[int(a*sr):int(b*sr)]); out.append(x)
        for w in W:
            m=(w[0]+w[1])/2
            if a<=m<b: words.append([t+w[0]-a,t+w[1]-a,w[2].strip(),kind])
        t+=len(x)/sr
        g=GAP if kind=="vo" else 0.05
        out.append(np.zeros((int(g*sr),2),np.float32)); t+=g
    blocks.append([kind,b0,t,segs])
out.append(np.zeros((int(1.5*sr),2),np.float32)); t+=1.5
sf.write("voice_tl.wav",np.concatenate(out),sr)
json.dump({"blocks":blocks,"words":words,"dur":t},open("tl.json","w"))
print(round(t,2)); [print(b[0],round(b[1],2),round(b[2],2)) for b in blocks]
