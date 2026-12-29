"""Cinematic depth for the two-card thumbnails (Hassan, 24 Dec 2026): it all happens in the light, the background and the
colour, so his skin keeps the approved natural look. Used by F() in mk.py."""
import cv2,numpy as np
from PIL import Image
W,H=2560,1440
yy,xx=np.mgrid[0:144,0:256]/np.array([144.,256.])[:,None,None]
def fl(im): return np.array(im,np.float32)/255
def im8(a): return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def blur(a,r):   # wide blurs at quarter size
    if r<8: return cv2.GaussianBlur(a,(0,0),r)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),r/4),(W,H))
def far(C,m,r=7,k=.80):
    """scene behind the characters: out of focus and darker, with a soft haze of light around them"""
    a=fl(C);q=(fl(m)<.02).astype(np.float32);w=blur(q,r)[...,None];b=np.where(w>.02,blur(a*q[...,None],r)/np.maximum(w,.02),a)
    h=blur(fl(m),110)[...,None];return im8(b*(k+.30*h)+h*(1-h)*np.array([.16,.085,.035],np.float32))
def rim(a,m,warm,cool,x0,k=.5,w=9):
    """thin light along the outline: warm on the story side, cool on the other"""
    f=fl(m);e=np.clip(f-blur(f,w),0,1)*f*2;t=np.clip((np.arange(W)-x0)/500,0,1)[None,:,None].astype(np.float32)
    c=np.array(warm,np.float32)*(1-t)+np.array(cool,np.float32)*t;return 1-(1-a)*(1-np.clip(e[...,None]*c*k,0,1))
def bokeh(seed,x0,n=16):
    """lights out of focus"""
    rs=np.random.RandomState(seed);L=np.zeros((H,W,3),np.float32)
    for _ in range(n):
        d=np.zeros((H,W),np.float32);p=(int(rs.uniform(x0,W)),int(rs.uniform(0,H*.8)));q=int(rs.uniform(16,46));cv2.circle(d,p,q,.75,-1,cv2.LINE_AA);cv2.circle(d,p,q,1.,2,cv2.LINE_AA)
        L+=d[...,None]*np.array([1.,.45,.13],np.float32)*rs.uniform(.10,.30)
    return cv2.GaussianBlur(L,(0,0),2.5)
def his(c,m,fc):
    """the body falls into shadow while the face stays lit; thin warm and cool outline"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);q=np.sqrt(((X-fc[0])/520)**2+((Y-fc[1])/620)**2);return im8(rim(fl(c)*(1.03-.42*np.clip(q-.72,0,1))[...,None],m,(1.,.50,.20),(.35,.62,1.),1950,.55))
def grade(a,face):
    """film colour: deeper contrast, cool shadows, warm lights, bloom, vignette; only a quarter of it on him"""
    l=a.mean(2,keepdims=True);g=a+.40*a*(1-a)*(2*a-1)+(1-l)**2*np.array([-.018,.004,.026],np.float32)+l**2*np.array([.03,.008,-.03],np.float32)
    g=1-(1-np.clip(g,0,1))*(1-.22*blur(np.clip(a-.62,0,1)*2,34));d=((xx-.5)/.62)**2+((yy-.48)/.70)**2;v=cv2.resize((1-.42*np.clip(d-.45,0,1)).astype(np.float32),(W,H))[...,None]
    k=1-.75*face[...,None];return a*(1-k)+g*v*k
