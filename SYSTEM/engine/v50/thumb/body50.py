"""Closes the holes in the portrait mattes (polygons in % of the picture) and builds the three story scenes from the real photos."""
import cv2,numpy as np
P={'MA':[(0,52.3),(10,51),(14,50),(25,62),(100,62),(100,100),(0,100)],'MB':[(0,56),(20,60),(60,55),(76,47),(84,49),(95,51.5),(100,53),(100,100),(0,100)],
   'MC':[(0,58),(30,62),(55,60),(60,56),(100,51.8),(100,100),(0,100)],'QA':[(0,76),(40,60),(66,50.5),(72,53),(80,56.5),(88,61),(100,69),(100,100),(0,100)],'QC':[(0,72),(29,63),(70,68),(100,76.5),(100,100),(0,100)]}
for n,p in P.items():
    im=cv2.imread(f'in/{n}.png');h,w=im.shape[:2];a=cv2.imread(f'in/{n}_a.png',0);m=np.zeros_like(a);cv2.fillPoly(m,[np.int32([(x*w/100,y*h/100) for x,y in p])],255)
    if n=='QC':a=cv2.erode(a,cv2.getStructuringElement(2,(9,9)))
    b=cv2.GaussianBlur(a,(0,0),1.5) if n[0]=='Q' else a
    a=np.maximum(b,cv2.GaussianBlur(m,(0,0),2.5));cv2.imwrite(f'in/{n}_b.png',a);k=a[...,None]/255.;cv2.imwrite(f'in/{n}_k.jpg',im*k+np.array([255,0,255])*(1-k))
U='../st/up/';W,H=2560,1440
def scene(o,bg,cx,cy,cw,n,h,x,y,card=False,rot=0):
    b=cv2.imread(U+bg+'.jpg');ch=int(cw*9/16);b=cv2.resize(b[cy:cy+ch,cx:cx+cw],(W,H),interpolation=cv2.INTER_AREA if cw>W else cv2.INTER_CUBIC)
    q=cv2.imread(f'in/{n}.png');q=q[int(.17*q.shape[0]):int(.96*q.shape[0]),int(.10*q.shape[1]):int(.93*q.shape[1])] if card else q;s=h/q.shape[0];a=np.full(q.shape[:2],255,np.uint8) if card else cv2.imread(f'in/{n}_b.png',0)
    g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;lo,hi=np.percentile(g[a>200],(1,99.7));g=np.clip((g-lo)/(hi-lo),0,1)
    if not card:g=cv2.bilateralFilter(g.astype(np.float32),5,.06,4)
    g=g**1.12*.80;q=np.stack([g**1.10*.86,g**1.03*.94,g],2).astype(np.float32)
    if card:
        bd=int(.045*q.shape[1]);q=cv2.copyMakeBorder(q,bd,bd*4,bd,bd,cv2.BORDER_CONSTANT,value=(.82,.9,.95));a=np.full(q.shape[:2],255,np.uint8)
    M=cv2.getRotationMatrix2D((0,0),rot,s);M[:,2]=(x,y);c=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA);m=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)/255.
    cv2.imwrite(f'in/{o}.png',(b*(1-m[...,None])+c*255*m[...,None]).clip(0,255).astype(np.uint8));cv2.imwrite(f'in/{o}_a.png',(m*255).astype(np.uint8))
scene('PA','road',0,0,2560,'QA',1500,330,395)
scene('PB','steppeblast',0,0,2560,'QC',1330,420,520)
scene('PC','safe',0,0,2560,'QB',830,640,655,True,5)
