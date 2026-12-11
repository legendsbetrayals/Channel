import cv2, numpy as np, subprocess, sys
from keyer2 import RVM, key, edge_clean, grade
T=float(sys.argv[1]); tag=sys.argv[2]
VF="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=pc,format=rgb48le"
def frames(t0,n,w,h):
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i','face4k.mov','-frames:v',str(n),'-vf',VF+(f',scale={w}:{h}' if w!=3840 else ''),'-f','rawvideo','-'],capture_output=True).stdout
    return (np.frombuffer(p,np.uint16).reshape(n,h,w,3).astype(np.float32)/65535)
rvm=RVM()
for f in frames(T-0.5,15,1920,1080): rvm(f)
x=frames(T,1,3840,2160)[0]; ai=rvm(x)
rgb,a=key(x,ai); rgb=edge_clean(rgb,a,ai); rgb=grade(rgb)
setimg=cv2.cvtColor(cv2.imread('/home/claude/v43/set43.png'),cv2.COLOR_BGR2RGB).astype(np.float32)/255
setimg=cv2.resize(setimg,(3840,2160)); setimg=cv2.GaussianBlur(setimg,(0,0),9)*0.62
# place him right of centre (story side left free for the side stage)
M=np.float32([[1,0,620],[0,1,0]])
fg=cv2.warpAffine(rgb,M,(3840,2160)); al=cv2.warpAffine(a,M,(3840,2160))
# light wrap from set onto his edges
wrap=cv2.GaussianBlur(setimg,(0,0),25)*(1-cv2.GaussianBlur(al,(0,0),12))[...,None]*al[...,None]*0.6
comp=fg*al[...,None]+setimg*(1-al[...,None])+wrap
# soft shadow behind him
sh=cv2.GaussianBlur(al,(0,0),60); comp*= (1-0.25*sh*(1-al))[...,None]
out=(comp.clip(0,1)*255+0.5).astype(np.uint8)
cv2.imwrite(f'look_{tag}.png',cv2.cvtColor(out,cv2.COLOR_RGB2BGR))
cv2.imwrite(f'look_{tag}_s.jpg',cv2.cvtColor(cv2.resize(out,(1600,900),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
c=out[100:1000,2250:3050]; cv2.imwrite(f'look_{tag}_crop.jpg',cv2.cvtColor(c,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
