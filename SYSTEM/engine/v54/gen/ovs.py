import sys; sys.path.insert(0,'/home/claude/v54/code'); sys.argv=['x','--none']
import make54 as M, numpy as np, cv2
def frame(t):
    fr=None
    for s in M.segs:
        if s['t0']<=t<s['t0']+s['dur']: fr=np.array(s['shot'].frame(t-s['t0']),np.float32); break
    if fr is None: fr=np.zeros((1080,1920,3),np.float32)
    for o in M.ov:
        if o.t0<=t<=o.t1: o.fn(t,fr)
    return np.clip(fr,0,255).astype(np.uint8)
a=M.at; L=[('L049','slave',.8),('L049','slave',1.4),('L056',None,4.8),('L056',None,5.2),('L056',None,5.9)]
T=[]
for l,w,d in L:
    t=(a(l,w) if w else M.lines[l][0])+d; f=cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{l} {w} {t:.1f}',(6,18),0,.5,(0,255,255),1); T.append(f)
while len(T)%5: T.append(T[0]*0)
cv2.imwrite('/tmp/ovs.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]),[1,88])
