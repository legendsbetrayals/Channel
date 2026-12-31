"""TB2 matte: the net's own edge for hat, sword and hood, grabCut for the dark clothes it drops"""
import cv2,numpy as np
im=cv2.imread('in/TB2.png');A=cv2.imread('in/TB2_a.png',0);H,W=im.shape[:2];w=900;h=int(H*w/W);s=cv2.resize(im,(w,h),interpolation=3);a=cv2.resize(A,(w,h),interpolation=3)
g=np.clip((s/255.)**.5*255,0,255).astype(np.uint8);m=np.full((h,w),0,np.uint8)
P=lambda p,v:cv2.fillPoly(m,[np.array(p)],v)
P([(0,140),(26,150),(38,118),(75,80),(130,48),(200,28),(290,24),(292,0),(300,0),(345,0),(430,60),(425,140),(340,200),(345,360),(400,350),(470,375),(540,410),(600,450),(660,h),(0,h)],3);P([(440,h),(480,370),(445,250),(455,150),(530,125),(615,190),(620,330),(690,430),(720,h)],3)
P([(35,170),(80,95),(180,45),(290,40),(330,90),(330,370),(360,400),(370,h),(20,h),(80,350),(100,200)],1);P([(462,230),(480,170),(540,145),(595,210),(590,320),(640,400),(650,h),(610,h),(540,400),(505,360),(470,300)],1)
cv2.grabCut(g,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);f=((m==1)|(m==3)).astype(np.uint8);f=cv2.morphologyEx(cv2.morphologyEx(f,2,np.ones((3,3))),3,np.ones((7,7)))
c,l,q,_=cv2.connectedComponentsWithStats(f);f=np.isin(l,[i for i in range(1,c) if q[i,4]>3000]).astype(np.uint8)
F=cv2.GaussianBlur(cv2.resize(f*255,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),4);F=np.clip((F.astype(float)-128)*2+128,0,255).astype(np.uint8)
cv2.imwrite('in/TB2_a.png',F);k=F[...,None]/255.;cv2.imwrite('/tmp/k.jpg',cv2.resize((im*k+np.array([255,0,255])*(1-k)).astype(np.uint8),(900,502),interpolation=3))
