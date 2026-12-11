import cv2, numpy as np, subprocess, json, sys, time
from keyer2 import RVM, key, edge_clean, grade
X0,X1=600,3240; W=X1-X0; H=2160
VF=f"fps=30,crop={W}:{H}:{X0}:0,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=pc,format=rgb48le"
M=json.load(open('face4k_map.json'))
ids=sys.argv[1:] or list(M)
import os
for k in ids:
    if os.path.exists(f"out/{k}.json"): continue
    m=M[k]; t0=max(0,m['t4k']-0.6); dur=m['dur']+0.9
    src=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i','face4k.mov','-t',str(dur),'-vf',VF,'-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**8)
    enc=lambda fn,pf,crf: subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pf,'-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv444p' if pf=='rgb24' else 'gray','-x264-params','keyint=30',fn],stdin=subprocess.PIPE)
    ef=enc(f'out/{k}_fg.mp4','rgb24',10); ea=enc(f'out/{k}_a.mp4','gray',8)
    rvm=RVM(); n=0; ts=time.time(); fb=W*H*3*2
    while True:
        b=src.stdout.read(fb)
        if len(b)<fb: break
        x=np.frombuffer(b,np.uint16).reshape(H,W,3).astype(np.float32)*(1/65535)
        ai=rvm(x)
        rgb,a=key(x,ai); rgb=edge_clean(rgb,a,ai); rgb=grade(rgb)
        ef.stdin.write((rgb*255+0.5).astype(np.uint8).tobytes()); ea.stdin.write((a*255+0.5).astype(np.uint8).tobytes()); n+=1
    ef.stdin.close(); ea.stdin.close(); ef.wait(); ea.wait()
    json.dump(dict(t_start=t0,frames=n),open(f'out/{k}.json','w'))
    print(k,n,'frames',round((time.time()-ts)/max(n,1),2),'s/frame',flush=True)
