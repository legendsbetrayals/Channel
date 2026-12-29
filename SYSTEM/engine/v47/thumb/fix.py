import cv2,numpy as np
from PIL import Image
a=np.array(Image.open('me2.png'));h,w=a.shape[:2];s=2.4
p=np.array([(0,632),(30,608),(75,582),(125,548),(172,512),(215,600),(440,600),(494,512),(540,545),(590,580),(640,612),(640,1147),(0,1147)])*s
m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[p.astype(np.int32)],255);m=cv2.GaussianBlur(m,(0,0),3)
im=np.array(Image.open('p2.jpg').convert('RGB')).astype(np.float32);old=a[...,3:4]/255.
g=np.clip(im*1.9+6,0,255);k=(cv2.GaussianBlur((cv2.cvtColor(im.astype(np.uint8),6+1)>70).astype(np.float32),(0,0),6))[...,None]
coat=g*(1-k)+im*k;yy=np.arange(h)[:,None,None];low=np.clip((yy-560*s)/60,0,1)
o=np.where(old>.98,im*(1-low)+np.maximum(im,im*1.25)*low,im*old+coat*(1-old)).clip(0,255)
Image.fromarray(np.dstack([o.astype(np.uint8),np.maximum(a[...,3],m)])).save('me3.png',compress_level=1)
f=np.array(Image.open('/home/claude/v47/st/up/.px2/095_fg.png'));E=300
t=np.zeros((f.shape[0]+E,f.shape[1],4),np.uint8);t[E:]=f
row=np.where(f[4,:,3]>200)[0];x0,x1=row.min(),row.max();print(x0,x1);c=(x0+x1)/2;r=(x1-x0)/2
mir=f[2:2+E][::-1].copy();mir[...,:3]=np.clip(mir[...,:3]*.6,0,255);X=np.arange(f.shape[1])
for i in range(E):
    u=(E-i)/E; half=(r+14*np.sin(u*3.1)*(u<.5))*np.sqrt(max(0,1-u**2.3)); al=np.clip((half-np.abs(X-c))/3+.5,0,1)*255
    q=mir[i].copy()
    bad=q[:,:3].max(1)>60; q[bad,:3]=(14,15,18)
    q[:,3]=al; t[i]=q
t[:E,:,:3]=cv2.GaussianBlur(t[:E,:,:3],(0,0),1.2);d_=np.random.RandomState(1).normal(0,1,(1,t.shape[1])).astype(np.float32);d_=cv2.GaussianBlur(d_,(0,0),2)[0]*14;v=np.linspace(.75,1,E)[:,None];hair=np.clip((np.array([16,18,23])[None,None]+d_[None,:,None])*v[...,None],4,60);w=np.clip((E-np.arange(E))/70,0,1)[:,None,None];t[:E,:,:3]=(t[:E,:,:3]*(1-w)+hair*w).astype(np.uint8);Image.fromarray(t).save('joan.png',compress_level=1)
