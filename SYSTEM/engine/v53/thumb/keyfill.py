"""Fill the clothes the matting model drops: grabCut on a small copy, only below the chin; head/hair edge stays from isnet."""
import cv2,numpy as np,sys
for n in sys.argv[1:]:
    im=cv2.imread(f'in/{n}.png');A=cv2.imread(f'in/{n}_a.png',0);h,w=im.shape[:2];k=4
    s=cv2.resize(im,(w//k,h//k),interpolation=3);a=cv2.resize(A,(w//k,h//k),interpolation=3)
    g=np.clip((s/255.)**.6*255,0,255).astype(np.uint8)
    hh,ww=a.shape;m=np.full((hh,ww),cv2.GC_PR_BGD,np.uint8);y0=int(hh*.42)
    m[int(hh*.55):]=cv2.GC_PR_FGD;m[a>200]=cv2.GC_FGD
    m[:y0][a[:y0]<20]=cv2.GC_BGD
    m[int(hh*.68):]=cv2.GC_FGD          # below the shoulders the body fills the frame
    cv2.grabCut(g,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8);f[:y0]=0
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((15,15)));f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((5,5)))
    c,l,q,_=cv2.connectedComponentsWithStats(1-f)
    for i in range(1,c):
        if q[i,1]>y0 : f[l==i]=1        # closed holes
    F=cv2.GaussianBlur(cv2.resize(f*255,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),4);F=np.clip((F.astype(float)-128)*2.2+90,0,255)
    A=np.maximum(A,F).astype(np.uint8);cv2.imwrite(f'in/{n}_a.png',A)
    m=A[...,None]/255.;cv2.imwrite(f'in/{n}_k.jpg',(im*m+np.array([255,0,255])*(1-m)).astype(np.uint8))
