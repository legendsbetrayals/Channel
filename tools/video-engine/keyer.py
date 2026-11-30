import numpy as np, cv2
def key(rgb):
    f=rgb.astype(np.float32)
    r,g,b=f[...,0],f[...,1],f[...,2]
    d=g-np.maximum(r,b)            # greenness
    a=1-np.clip((d-10)/(26-10),0,1)  # 14->opaque, 38->transparent
    a=cv2.GaussianBlur(a,(0,0),1.2)
    a=cv2.erode(a,np.ones((3,3),np.uint8)) if False else a
    # despill: limit green to max(r,b)
    sp=np.maximum(0,g-np.maximum(r,b)*1.02)
    g2=g-sp
    out=np.stack([r,g2,b],-1)
    # remove mic: handled elsewhere
    return np.clip(out,0,255).astype(np.uint8),(a*255).astype(np.uint8)
