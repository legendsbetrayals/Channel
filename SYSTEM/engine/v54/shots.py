"""shots.py k n frac : one graded frame of every segment (a%n==k) -> /tmp/sh/<i>.jpg ; shots.py sheet a b cols"""
import sys,os,traceback; import numpy as np, cv2
os.makedirs('/tmp/sh',exist_ok=True)
if sys.argv[1]=='sheet':
    ids=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else range(int(sys.argv[2]),int(sys.argv[3])); c=int(sys.argv[4]); w=1920//c; h=w*9//16; g=[]
    for i in ids:
        p=f'/tmp/sh/{i}.jpg'; a=cv2.resize(cv2.imread(p),(w,h),interpolation=cv2.INTER_AREA) if os.path.exists(p) else np.zeros((h,w,3),np.uint8); cv2.rectangle(a,(0,h-20),(w,h),(0,0,0),-1); cv2.putText(a,open(f'/tmp/sh/{i}.txt').read(),(4,h-5),0,.45,(0,255,255),1); g.append(a)
    while len(g)%c: g.append(np.zeros((h,w,3),np.uint8))
    cv2.imwrite(sys.argv[5],np.vstack([np.hstack(g[r:r+c]) for r in range(0,len(g),c)]),[1,88]); sys.exit()
import make54 as M, render as RN
k,n,fr_=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); only=set(sys.argv[4].split(',')) if len(sys.argv)>4 else None
for i,s in enumerate(M.segs):
    if i%n!=k or (only and s['lid'] not in only and str(i) not in only): continue
    u=round(s['dur']*fr_*30)/30; t=s['t0']+u; open(f'/tmp/sh/{i}.txt','w').write(f"{i} {s['lid']} {type(s['shot']).__name__} {getattr(s['shot'],'n','')} {s['dur']:.1f}s")
    try:
        f=np.array(s['shot'].frame(u),np.float32)
        for o in M.ov:
            if o.t0<=t<o.t1: o.fn(t,f)
        cv2.imwrite(f'/tmp/sh/{i}.jpg',np.clip(RN.grade(f),0,255).astype(np.uint8))
    except Exception: print('ERR',i,s['lid'],traceback.format_exc()[-500:],flush=True)
    if hasattr(s['shot'],'close'): s['shot'].close()
