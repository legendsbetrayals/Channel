import sys, json, subprocess, numpy as np, cv2, time
from keyer3 import tonemap, Keyer, grade, sharp_ratio
X0,X1=600,3240; W=X1-X0; H=2160
def grab(t):
    vf=f"crop={W}:{H}:{X0}:0,zscale=t=linear:npl=1000:p=bt709,format=gbrpf32le"
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','face4k.mov','-frames:v','1','-vf',vf,'-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(b,np.float32).reshape(3,H,W); return np.stack([a[2],a[0],a[1]],-1)  # gbr -> rgb
M=json.load(open('face4k_map.json'))
if __name__=="__main__":
 for k in sys.argv[1:]:
     t=M[k]['t4k']+M[k]['dur']*0.6
     lin=grab(t); ts=time.time()
     rgb=tonemap(lin); K=Keyer()
     out,a,prot=K(lin); out=grade(out)
     print(k,'key s',round(time.time()-ts,1))
     bg=np.full_like(out,0.12); bg[...,2]=0.16
     c=out*a[...,None]+bg*(1-a[...,None])
     sz=(1760,1440); cs=cv2.resize(c,sz,interpolation=cv2.INTER_AREA); src=cv2.resize(grade(rgb),sz,interpolation=cv2.INTER_AREA)
     pm=cv2.resize(prot,sz,interpolation=cv2.INTER_NEAREST)
     print(k,'sharp ratio',round(sharp_ratio(cs,src,pm),3),'green px in prot', int(((a<0.999)&(prot>0)).sum()))
     cv2.imwrite(f'/tmp/k3_{k}.png',cv2.cvtColor((cs*255).astype(np.uint8),cv2.COLOR_RGB2BGR))
     # face 100% crop vs source
     ys,xs=np.where(prot>0); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
     cr=lambda im:(im[y0:y1,x0:x1]*255).astype(np.uint8)
     cv2.imwrite(f'/tmp/k3c_{k}.jpg',cv2.cvtColor(np.hstack([cr(grade(rgb)),cr(c)]),cv2.COLOR_RGB2BGR))
