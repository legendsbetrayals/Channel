"""getclips.py id=name ... : staged Artlist files -> clips/<name>.mp4 (30 fps, 1920x1080) + a sheet of 6 full frames each"""
import sys, glob, subprocess, shutil, os, numpy as np, cv2
D='/mnt/user-data/uploads/L&B/Downloads/'; C='/home/claude/v54/clips/'; K='/mnt/project-files/54-attila/clips/'; os.makedirs(K,exist_ok=True); rows=[]
for a in sys.argv[1:]:
    i,n=a.split('='); f=glob.glob(D+f'*{i}*.mp4')[0]; shutil.copy(f,K+n+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-an','-vf','scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30','-c:v','libx264','-preset','medium','-crf','12','-pix_fmt','yuv420p',C+n+'.mp4'],check=True)
    c=cv2.VideoCapture(C+n+'.mp4'); N=int(c.get(7)); r=[]
    for k in np.linspace(2,N-3,6).astype(int): c.set(1,int(k)); r.append(cv2.resize(c.read()[1],(640,360),interpolation=3))
    cv2.putText(r[0],f'{n} {N/30:.1f}s',(10,30),0,.9,(0,255,255),2); rows.append(np.vstack([np.hstack(r[:3]),np.hstack(r[3:])]))
for j in range(0,len(rows),2): cv2.imwrite(f'/tmp/clp_{os.getpid()}_{j//2}.jpg',np.vstack(rows[j:j+2]),[1,88]); print(f'/tmp/clp_{os.getpid()}_{j//2}.jpg')
