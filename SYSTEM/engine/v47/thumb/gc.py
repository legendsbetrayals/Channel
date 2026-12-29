import cv2,numpy as np,sys
for n in sys.argv[1:]:
    im=cv2.imread(f'in/{n}.png');a=cv2.imread(f'in/{n}_a.png',0);h,w=a.shape
    g=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
    ys=np.where((a>200).any(1))[0];
    g[int(h*.62):]=cv2.GC_PR_FGD; g[int(h*.8):]=cv2.GC_FGD
    g[:int(h*.42)][a[:int(h*.42)]<20]=cv2.GC_BGD
    g[cv2.erode((a>215).astype(np.uint8),np.ones((5,5)))>0]=cv2.GC_FGD
    cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    m=((g==1)|(g==3)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15)))
    c,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1.3)
    r=np.linspace(0,h-1,h)[:,None];t=np.clip((r-h*.38)/(h*.04),0,1)
    f=np.maximum(a/255.,m*t);cv2.imwrite(f'in/{n}_a.png',(f*255).astype(np.uint8))
    cv2.imwrite(f'in/{n}_k.jpg',(im*f[...,None]+np.array([255,0,255])*(1-f[...,None])).astype(np.uint8))
