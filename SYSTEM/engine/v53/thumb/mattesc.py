"""TC2 matte: net edge plus filled hair, hood and clothes; the top is left out so the words lie over the cut hood"""
import cv2,numpy as np
im=cv2.imread('in/TC2.png');A=cv2.imread('in/TC2_a.png',0);H,W=im.shape[:2];k=W/900;m=np.zeros((H,W),np.uint8)
for p in ([(412,0),(835,0),(846,60),(846,180),(800,300),(765,330),(735,400),(750,502),(485,502),(510,400),(465,315),(425,220),(405,100)],[(0,320),(60,300),(150,345),(215,250),(260,200),(330,180),(400,215),(402,300),(385,420),(370,502),(0,502)]): cv2.fillPoly(m,[(np.array(p)*k).astype(int)],255)
A=np.maximum(A,cv2.GaussianBlur(m,(0,0),5));A=(A*np.clip((np.arange(H)-62)/14,0,1)[:,None]).astype(np.uint8);cv2.imwrite('in/TC2_a.png',A)
