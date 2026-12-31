"""fr.py t1 t2 ... : exact frames of the timeline -> /tmp/fr.jpg (3 per row)"""
import sys;ts=[float(x) for x in sys.argv[1:]];sys.argv=['make54.py','--none'];exec(open('make54.py').read())
import numpy as np,cv2
from core import grade
o=[]
for t in ts:
    s=next((s for s in segs if s['t0']<=t<s['t0']+s['dur']),segs[-1]);fr=np.array(s['shot'].frame(t-s['t0']),np.float32)
    for q in ov:
        if q.t0<=t<q.t1:q.fn(t,fr)
    o.append(cv2.resize(np.clip(grade(fr),0,255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA))
while len(o)%3:o.append(np.zeros_like(o[0]))
cv2.imwrite('/tmp/fr.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
