"""Hides the striped chair seen between his arm and shirt: holefix.py L007 (writes /tmp/L007_fg.mp4). Only fine stripes that go on for 20 rows or more count; plain edges never do."""
import sys,cv2,numpy as np,subprocess as sp
L=sys.argv[1];P=f'/home/claude/v49/face/{L}_fg.mp4';c=cv2.VideoCapture(P);X0,X1,Y0,Y1=670,825,790 if L=='L012' else 830,1050;prev=[];i=N=0
o=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',f'/tmp/{L}_fg.mp4'],stdin=sp.PIPE)
while 1:
    ok,f=c.read()
    if not ok:break
    r=f[Y0:Y1,X0:X1];g=r.astype(np.float32).mean(2);d=cv2.blur(np.abs(np.diff(g,axis=0,prepend=g[:1])),(3,7))
    s=cv2.dilate(cv2.erode((d>8).astype(np.uint8),np.ones((15,2))),np.ones((23,9)));k,l,q,_=cv2.connectedComponentsWithStats(s);m=np.zeros_like(s)
    for j in range(1,k):
        if q[j,4]>280: m|=(l==j).astype(np.uint8)
    if m.any():
        skin=((r[...,2].astype(int)-r[...,0]>66)&(cv2.blur(g,(1,7))>100)).astype(np.uint8);skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((9,9)));near=cv2.dilate(m,np.ones((31,21)))   # the metal buckle under the chair back
        m|=near&(r.min(2)>70).astype(np.uint8)&(skin==0);m=cv2.dilate(m,np.ones((5,5)));m[skin>0]=0
        w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None];r[:]=(r*(1-w)+np.float32([26,20,17])*w).astype(np.uint8);N+=1;prev.append(cv2.resize(f[760:1050,560:960],None,fx=.75,fy=.75))
    o.stdin.write(f.tobytes());i+=1
o.stdin.close();o.wait();print(L,i,N);k=prev[::max(1,len(prev)//8)][:8];k+=[np.zeros((217 if not k else k[0].shape[0],300,3),np.uint8)]*(8-len(k));cv2.imwrite(f'/tmp/ch_{L}.jpg',np.hstack(k))
