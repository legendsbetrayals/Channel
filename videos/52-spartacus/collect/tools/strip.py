import sys,glob,numpy as np
from PIL import Image
fix='--fix' in sys.argv
for V in ('52-spartacus','53-anne-boleyn'):
    for f in sorted(glob.glob(f'/mnt/project-files/{V}/stills/*.jpg')):
        im=Image.open(f).convert('RGB');a=np.asarray(im.convert('L')).astype(float);h,w=a.shape
        def edge(p,s): # p mean, s p95 along axis
            n=0
            while n<120 and p[n]<5 and s[n]<16: n+=1
            # sharp jump needed
            return n if 2<n<120 and p[min(n+4,len(p)-1)]>p[max(n-3,0)]+6 else 0
        pc=a.mean(0);sc=np.percentile(a,98,axis=0);pr=a.mean(1);sr=np.percentile(a,98,axis=1)
        e=(edge(pr,sr),edge(pr[::-1],sr[::-1]),edge(pc,sc),edge(pc[::-1],sc[::-1]))
        if any(e):
            print(V[:2],f.split('/')[-1],e)
            if fix:
                t,b,l,r=[x+4 if x else 0 for x in e];x0,x1,y0,y1=l,w-r,t,h-b;cw,ch=x1-x0,y1-y0
                if cw/ch>w/h: nw=int(ch*w/h);x0+=(cw-nw)//2;x1=x0+nw
                else: nh=int(cw*h/w);y0+=(ch-nh)//3;y1=y0+nh
                im.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS).save(f,quality=93)
