"""44A: the real FBI photo print (as shown in the video, unaltered) stands in front of the tape-machine scene."""
import cv2,numpy as np
f=cv2.imread('/mnt/user-data/uploads/L&B/Claude Work/_thumb-parts-44-47/fbi-frame.jpg');q=np.float32([(983,303),(1605,325),(1579,1090),(957,1070)])
s=cv2.imread('in/S44A.png');a=cv2.imread('in/S44A_a.png',0)
S,X,Y=1.25,-480,60           # scene placement used in F()
k=.95/S;c=q.mean(0);t=np.float32([370,955]);t=(t-np.float32([X,Y]))/S
th=np.deg2rad(-5);R=np.float32([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])*k
M=np.hstack([R,(t-R@c)[:,None]]).astype(np.float32);h,w=s.shape[:2]
m=np.zeros(f.shape[:2],np.uint8);cv2.fillConvexPoly(m,np.int32(q),255)
F=cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_AREA);A=cv2.warpAffine(m,M,(w,h),flags=cv2.INTER_AREA)
sh=cv2.GaussianBlur(np.roll(A,(14,14),(0,1)),(0,0),18)[...,None]/255.
o=s*(1-.7*sh);z=A[...,None]/255.;o=o*(1-z)+F*z
cv2.imwrite('in/S44A1.png',o.astype(np.uint8));cv2.imwrite('in/S44A1_a.png',np.maximum(a,A))
