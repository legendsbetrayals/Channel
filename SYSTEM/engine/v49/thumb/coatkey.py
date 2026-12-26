"""Dark coats: the network matte keeps the head, hand and prop; GrabCut on a brightened copy finds the coat edge: coatkey.py MA MC"""
import cv2,numpy as np,sys
P={'MB':[(92,205),(50,228),(0,252),(0,500),(280,500),(280,248),(225,222),(200,204)],
   'MA':[(95,205),(55,232),(0,262),(0,500),(280,500),(280,246),(225,222),(205,203)],
   'MC':[(72,180),(48,200),(10,266),(0,275),(0,500),(280,500),(280,268),(272,262),(238,205),(213,175)]}
for n in sys.argv[1:]:
    im=cv2.imread(f'in/{n}.png');h,w=im.shape[:2];W,H=768,1376
    a=cv2.imread(f'in/{n}_a.png',0);s=((cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)/255.)**.4*255).astype(np.uint8);s=cv2.bilateralFilter(s,7,25,7)
    p=np.zeros((H,W),np.uint8);cv2.fillPoly(p,[np.array([(x*W/280,y*H/500) for x,y in P[n]],np.int32)],255)
    k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    pad=lambda m,f,r:f(cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_REPLICATE),k(r))[40:-40,40:-40]
    sm=cv2.resize(a,(W,H));inn=pad(p,cv2.erode,22);out=pad(p,cv2.dilate,22)
    g=np.full((H,W),cv2.GC_BGD,np.uint8);g[out>0]=cv2.GC_PR_BGD;g[p>0]=cv2.GC_PR_FGD;g[(inn>0)|(sm>200)]=cv2.GC_FGD
    cv2.grabCut(s,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    m=((g==1)|(g==3)).astype(np.uint8)*255;m=pad(pad(m,cv2.dilate,6),cv2.erode,6);m=pad(pad(m,cv2.erode,6),cv2.dilate,6)
    m=cv2.GaussianBlur(m,(0,0),3.5);m=np.where(m>127,255,0).astype(np.uint8)
    m=cv2.resize(cv2.GaussianBlur(cv2.erode(m,k(1)),(0,0),1.2),(w,h),interpolation=cv2.INTER_CUBIC)
    y0=int(min(y for _,y in P[n])*h/500)+20;m[:y0]=0
    o=np.maximum(a,m);cv2.imwrite(f'in/{n}_a.png',o)
    q=o[...,None]/255.;cv2.imwrite(f'in/{n}_k.jpg',im*q+np.array([255,0,255])*(1-q))
