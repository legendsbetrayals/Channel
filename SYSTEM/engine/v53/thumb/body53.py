"""video 53: thumbnail C scene = the row of empty cradles, Anne in front; also the blurred ground for his card"""
import cv2,numpy as np
W,H=2560,1440
b=cv2.imread('../../st/up/cradles.jpg');h,w=b.shape[:2]
k=1.32;b=cv2.resize(b,(int(W*k),int(H*k)),interpolation=cv2.INTER_CUBIC)[int(H*k)-H-30:int(H*k)-30,330:330+W].astype(np.float32)
b=np.clip((b/255)**.62*1.25,0,1)*255
q=cv2.imread('in/TA2.png').astype(np.float32);a=cv2.imread('in/TA2_a.png',0).astype(np.float32)/255
n=a.shape[1];x0,x1=int(.225*n),int(.80*n);m=a.copy();m[:,:int(.20*n)]=0
# cut the swordsman away: keep only what is left of a line beside her veil and gown
hh=a.shape[0];Y=np.arange(hh)/hh;lim=np.interp(Y,[0,.45,.60,.72,.85,1],[.628,.632,.640,.685,.735,.785])*n;X=np.arange(n)[None];m*=np.clip((lim[:,None]-X)/6,0,1)
v=np.zeros(m.shape,np.uint8);cv2.fillPoly(v,[np.int32([(x*n/640,y*n/640) for x,y in ((258,60),(275,30),(323,18),(372,30),(389,60),(396,120),(402,222),(236,222),(248,120))])],255);m=np.maximum(m,cv2.GaussianBlur(v,(0,0),5).astype(np.float32)/255)
s=1.0;dx,dy=-60,20;T=np.float32([[s,0,dx],[0,s,dy]]);c=cv2.warpAffine(q,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);M=cv2.warpAffine(m.astype(np.float32),T,(W,H))
d=cv2.GaussianBlur(M,(0,0),40)[...,None];b=b*(1-.55*d);b=b*(1-M[...,None])+c*M[...,None]
cv2.imwrite('in/TC.png',b.clip(0,255).astype(np.uint8));cv2.imwrite('in/TC_a.png',(M*255).astype(np.uint8))
g=cv2.resize(cv2.imread('../../st/up/red_column.jpg'),(1376,768));cv2.imwrite('in/B3.png',g)
