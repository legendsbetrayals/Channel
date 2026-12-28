import sys,subprocess,numpy as np,cv2,json
def fr(p,n,ch):
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,n/30-.01):.4f}','-i',p,'-frames:v','1','-pix_fmt',ch,'-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(1080,1920,-1).astype(np.float32)
o=[]
for a in sys.argv[2:]:
    v,l,n=a.split(':');n=int(n);p=f'k/{v}/face/{l}';F=fr(p+'_fg.mp4',n,'bgr24');A=fr(p+'_al.mp4',n,'gray')/255
    im=np.clip(F+(1-A)*np.float32([170,70,170]),0,255).astype(np.uint8)[:, 240:1920]
    im=cv2.resize(im,(1000,643),interpolation=3);cv2.putText(im,a,(6,24),0,.7,(255,)*3,2);o.append(im)
if len(o)%2:o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]))
