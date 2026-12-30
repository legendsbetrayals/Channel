"""NA NB NC mattes: the net's edge plus hand-drawn areas (sleeves, swords, veils) refined by grabCut. Points in 960x536."""
import cv2,numpy as np
SURE={'NA':[[(64,30),(72,50),(196,380),(180,385),(128,240)],[(150,400),(230,385),(235,420),(222,480),(170,480)],[(200,190),(300,75),(365,80),(380,330),(260,380),(200,330)],[(140,320),(190,290),(260,400),(230,480),(130,520),(80,480),(90,400)],[(560,250),(598,180),(605,320),(560,340)],[(390,250),(420,300),(405,350),(385,350)]],
'NB':[[(400,30),(470,20),(500,10),(600,12),(690,8),(790,30),(770,60),(690,85),(600,90),(560,95),(410,95)],[(696,2),(706,2),(664,425),(634,425)],[(610,430),(690,440),(775,480),(770,530),(612,530)],[(0,180),(100,205),(160,215),(290,232),(230,270),(165,270),(0,262)],[(0,300),(60,320),(180,365),(170,405),(60,385),(0,362)],[(380,250),(400,310),(420,350),(390,400),(362,385)],[(560,310),(585,190),(605,390),(570,390)]],
'NC':[[(256,0),(342,0),(350,300),(352,450),(248,450)],[(120,460),(480,460),(480,474),(120,474)],[(215,500),(260,480),(400,480),(410,510),(380,534),(190,534)],[(600,20),(655,60),(700,500),(610,480),(590,400),(610,300)],[(356,330),(385,400),(370,480),(358,470)],[(600,480),(700,490),(770,515),(780,534),(560,534)]]}
W0=1376;k=W0/960
for n in SURE:
    im=cv2.imread(f'in/{n}.png');H,W=im.shape[:2];h=768;s=cv2.resize(im,(W0,h),interpolation=3)
    import os
    if not os.path.exists(f'in/{n}_net.png'): cv2.imwrite(f'in/{n}_net.png',cv2.imread(f'in/{n}_a.png',0))
    a=cv2.resize(cv2.imread(f'in/{n}_net.png',0),(W0,h),interpolation=3);P=np.zeros((h,W0),np.uint8)
    for p in SURE[n]: cv2.fillPoly(P,[(np.array(p)*k).astype(np.int32)],1)
    core=cv2.erode(P,np.ones((7,7)))|(cv2.erode((a>230).astype(np.uint8),np.ones((5,5))));near=cv2.dilate(P,np.ones((21,21)))
    m=np.full((h,W0),0,np.uint8);m[near>0]=3;m[(a>20)]=3;m[P>0]=3;m[core>0]=1
    g=np.clip((s/255.)**.55*255,0,255).astype(np.uint8)
    cv2.grabCut(g,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8);f=np.where((near==0),0,f)|(a>128).astype(np.uint8)
    f=cv2.morphologyEx(cv2.morphologyEx(f,2,np.ones((3,3))),3,np.ones((9,9)))
    c,l,q,_=cv2.connectedComponentsWithStats(f);f=np.isin(l,[i for i in range(1,c) if q[i,4]>2500]).astype(np.uint8)
    F=cv2.GaussianBlur(f*255,(0,0),1.4);F=np.maximum(np.where(near>0,F,0),a);F=cv2.resize(F,(W,H),interpolation=3);cv2.imwrite(f'in/{n}_a.png',F)
o=[]
for n in SURE:
    i=cv2.resize(cv2.imread(f'in/{n}.png'),(960,536));a=cv2.resize(cv2.imread(f'in/{n}_a.png',0),(960,536))[...,None]/255.
    o.append((np.clip((i/255.)**.7*255,0,255)*a+np.array([255,0,255])*(1-a)).astype(np.uint8))
cv2.imwrite('/tmp/k.jpg',np.vstack(o))
# the veils: dark on dark, so their edge is drawn by hand, straight and soft; the crown gets no dark halo
HARD={'NA':[[(596,160),(602,170),(612,330),(560,345),(545,300),(570,250)],[(385,240),(420,300),(415,350),(380,350)]],
'NB':[[(584,190),(592,200),(609,400),(604,412),(560,415),(535,370),(545,330),(572,280)],[(374,230),(405,300),(430,360),(400,400),(355,410)]],
'NC':[[(600,18),(640,22),(668,120),(706,490),(690,480),(590,470),(570,420),(595,350),(612,280)],[(352,270),(368,290),(385,350),(398,400),(372,430),(352,455)]]}
for n in HARD:
    a=cv2.imread(f'in/{n}_a.png',0);H,W=a.shape;p=np.zeros((H,W),np.uint8)
    for q in HARD[n]: cv2.fillPoly(p,[(np.array(q)*W/960).astype(np.int32)],255)
    a=np.maximum(a,cv2.GaussianBlur(p,(0,0),5))
    if n=='NB':
        z=np.zeros((H,W),np.uint8);cv2.fillPoly(z,[(np.array(q)*W/960).astype(np.int32) for q in [[(380,0),(500,0),(476,20),(462,34),(448,40),(438,30),(424,24),(416,40),(406,36),(394,30)],[(520,0),(620,0),(600,8),(560,10)]][:1]],255);a=np.minimum(a,255-cv2.GaussianBlur(z,(0,0),3))
    cv2.imwrite(f'in/{n}_a.png',a)
import shutil;shutil.copy('in/NC_a.png','in/NC2_a.png')
