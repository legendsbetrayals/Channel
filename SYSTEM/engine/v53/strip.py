"""strip.py a b step out : contact sheet of the rendered chunks, seconds a..b"""
import sys,cv2,numpy as np
a,b,st=map(float,sys.argv[1:4]); g=[]; caps={}
t=a
while t<b:
    c=int(t//41)
    if c not in caps: caps[c]=cv2.VideoCapture(f'/home/claude/v53/rd/c{c}.mp4')
    caps[c].set(1,int(round((t-c*41)*30))); ok,f=caps[c].read(); f=cv2.resize(f,(320,180),interpolation=3) if ok else np.zeros((180,320,3),np.uint8); cv2.putText(f,f'{t:.1f}',(4,14),0,.42,(0,255,255),1); g.append(f); t+=st
while len(g)%6: g.append(g[0]*0)
cv2.imwrite(sys.argv[4],np.vstack([np.hstack(g[i:i+6]) for i in range(0,len(g),6)]),[1,85])
