import sys; sys.path.insert(0,'/home/claude/v54/code')
import plan54 as P, cv2, numpy as np, traceback
S=P.build()[0]; a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; fr=[float(x) for x in (sys.argv[4] if len(sys.argv)>4 else '.6').split(',')]
g=[]
for i,s in enumerate(S[a:b],a):
    for f in fr:
        try: im=np.clip(s['shot'].frame(s['dur']*f),0,255).astype(np.uint8)
        except Exception as e: traceback.print_exc(limit=-3); im=np.zeros((1080,1920,3),np.uint8); print('FAIL',i,s['lid'],e)
        im=cv2.resize(im,(480,270),interpolation=3); cv2.putText(im,f"{i} {s['lid']} {s['dur']:.1f}",(6,264),0,.5,(0,255,255),1); g.append(im)
    getattr(s['shot'],'close',lambda:0)()
while len(g)%4: g.append(g[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(g[i:i+4]) for i in range(0,len(g),4)]),[1,85])
