"""video 52: closes the holes in the coat mattes and builds the three story scenes (run once on fresh key.py output)"""
import cv2,numpy as np,shutil
P={'MA':[(0,51.2),(13,48.8),(22,45.6),(28.5,43.8),(50,55),(73,43),(83,47),(100,51.2),(100,100),(0,100)],'MB':[(0,54.4),(12.5,52),(26,49),(31,48),(50,57),(75.5,46.4),(86,50),(100,53),(100,100),(0,100)],'MC':[(0,50.3),(14.5,47.5),(29.5,42.6),(50,54),(74.5,41.6),(85,46.2),(100,49),(100,100),(0,100)]}
for n,p in P.items():
    a=cv2.imread(f'in0/{n}_a.png',0);h,w=a.shape;m=np.zeros_like(a);cv2.fillPoly(m,[np.int32([(x*w/100,y*h/100) for x,y in p])],255);cv2.imwrite(f'in/{n}_a.png',np.maximum(a,cv2.GaussianBlur(m,(0,0),2.5)))
W,H=2560,1440
def bg(n,cx,cy,cw,k=1.): b=cv2.imread(f'../st/up/{n}.jpg');return cv2.resize(b[cy:cy+cw*9//16,cx:cx+cw],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)*k
def put(b,M,n,s,x,y,gam=.8,gain=1.1,sh=.6):
    q=cv2.imread(f'in/{n}.png').astype(np.float32)/255;a=cv2.imread(f'in/{n}_a.png',0);q=np.clip(q**gam*gain,0,1)
    T=np.float32([[s,0,x],[0,s,y]]);c=cv2.warpAffine(q,T,(W,H),flags=cv2.INTER_CUBIC)*255;m=cv2.warpAffine(a,T,(W,H)).astype(np.float32)/255
    d=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),14),(W,H))[...,None];b[:]=b*(1-sh*d);b[:]=b*(1-m[...,None])+c.clip(0,255)*m[...,None];M[:]=np.maximum(M,m)
def out(o,b,M): cv2.imwrite(f'in/{o}.png',b.clip(0,255).astype(np.uint8));cv2.imwrite(f'in/{o}_a.png',(M*255).astype(np.uint8))
Z=lambda:np.zeros((H,W),np.float32)
b,M=bg('b_boats',0,0,1760,1.1),Z();put(b,M,'SA',1.5,-1190,350,.70,1.05);out('PA',b,M)
b,M=bg('army_no',0,440,1700,1.),Z();put(b,M,'SB',1.04,-10,330,.72,1.05);out('PB',b,M)
b,M=bg('h_line',0,0,2000,.85),Z();put(b,M,'SC',.88,30,365,.85,1.08);out('PC',b,M)
