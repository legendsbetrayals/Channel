"""one50.py out LINE:i:t ...: single test frames with overlays"""
import sys,cv2,numpy as np,make50 as M
for q in sys.argv[2:]:
    l,i,t=q.split(':'); s=[x for x in M.segs if x['lid']==l][int(i)]; t=float(t); f=s['shot'].frame(t).astype(np.float32); T=s['t0']+t
    for o in M.ov:
        if o.t0<=T<=o.t1: o.fn(T,f)
    cv2.imwrite(f'{sys.argv[1]}/{l}_{i}_{t}.png',cv2.resize(np.clip(f,0,255).astype(np.uint8),(960,540),interpolation=3))
