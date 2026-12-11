import sys, json, numpy as np, cv2, time
from keyer3 import tonemap, Keyer, grade, halo_kill
from test3 import grab, M
for k in sys.argv[1:]:
    t=M[k]['t4k']+M[k]['dur']*0.45
    lin=grab(t); K=Keyer(); out,a,prot=K(lin); out=grade(out)
    sz=(1760,1440); o=cv2.resize(np.dstack([out,a]),sz,interpolation=cv2.INTER_AREA)
    c,al=halo_kill(o[...,:3].copy(),o[...,3].copy())
    bg=np.zeros_like(c); bg[:]=(0.12,0.10,0.09)
    comp=c*al[...,None]+bg*(1-al[...,None])
    img=cv2.cvtColor((comp*255).astype(np.uint8),cv2.COLOR_RGB2BGR)
    cv2.imwrite(f'/tmp/k4_{k}.jpg',cv2.resize(img,(880,720),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
    ys,xs=np.where(al>0.5); y0=ys.min(); cx=int(np.median(xs[ys<y0+300]))
    cv2.imwrite(f'/tmp/k4c_{k}.jpg',img[max(0,y0-40):y0+560,max(0,cx-380):cx+380],[cv2.IMWRITE_JPEG_QUALITY,92])
    print(k,'ok')
