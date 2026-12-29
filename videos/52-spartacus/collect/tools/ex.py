import json,base64,io,sys
from PIL import Image
import numpy as np
d=json.load(open("/mnt/user-data/uploads/L&B/Downloads/lb_v52_stills.json"))
import os
O="/mnt/project-files/52-spartacus/";os.makedirs(O+"stills",exist_ok=True);os.makedirs(O+"refs",exist_ok=True);os.makedirs("s52",exist_ok=True)
P={x["id"]:x for x in d["prompts"]}
json.dump({k:{a:v.get(a) for a in("line","prompt","ref","motion")} for k,v in P.items()},open(O+"prompts.json","w"),indent=1,ensure_ascii=False)
redo="waves strait descent2 consuls army_no frame marblemask raft horse_back hoofprints edge_sea".split()
n=0
for k,u in d["img"].items():
    im=Image.open(io.BytesIO(base64.b64decode(u.split(",",1)[1]))).convert("RGB")
    a=np.asarray(im.convert("L")).astype(int)
    h,w=a.shape
    rows=np.where((a>16).mean(1)>.02)[0]; cols=np.where((a>16).mean(0)>.02)[0]
    t,b,l,r=rows[0],h-rows[-1]-1,cols[0],w-cols[-1]-1
    if 2<max(t,b)<h*.2 and min(t,b)>0 or 2<max(l,r)<w*.1 and min(l,r)>0:
        # crop symmetric to 16:9
        y0,y1=t+2,h-b-2;x0,x1=l+2,w-r-2
        ch,cw=y1-y0,x1-x0
        if cw/ch>w/h: nw=int(ch*w/h);x0+=(cw-nw)//2;x1=x0+nw
        else: nh=int(cw*h/w);y0+=(ch-nh)//2;y1=y0+nh
        im=im.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS);print("crop",k,t,b,l,r)
    if k in redo: continue
    f=("refs/" if k.startswith(("ref","r_")) or k not in P else "stills/")+k+".jpg"
    im.save(O+f,quality=93);n+=1
print(n,im.size)
