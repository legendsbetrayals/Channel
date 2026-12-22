import numpy as np,cv2,sys
from PIL import Image
from rembg import new_session,remove
S={n:new_session(n) for n in ('isnet-general-use','u2net_human_seg')}
def key(p,o,mode):
    im=Image.open(p).convert('RGB');a=np.array(remove(im,session=S['isnet-general-use'],only_mask=True)).astype(np.float32)
    if mode=='max':a=np.maximum(a,np.array(remove(im,session=S['u2net_human_seg'],only_mask=True)))
    a=np.clip((a-20)*1.12,0,255);n,l,s,_=cv2.connectedComponentsWithStats((a>60).astype(np.uint8))
    k=1+np.argmax(s[1:,4]);a=a*(cv2.dilate((l==k).astype(np.uint8),np.ones((9,9)))) 
    a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))),(0,0),1.1);Image.fromarray(np.dstack([np.array(im),a.astype(np.uint8)])).save(o,compress_level=1);print(o,im.size)
    m=Image.new('RGB',im.size,(255,0,255));m.paste(im,mask=Image.fromarray(a.astype(np.uint8)));return m
m=key('p2.jpg','me2.png','iso');m.thumbnail((700,1200));m.save('p.jpg')
