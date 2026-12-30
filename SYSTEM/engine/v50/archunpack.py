import json,base64,sys,cv2,numpy as np
V='/home/claude/v50/';j=json.load(open(sys.argv[1]));m=j.pop('_meta',[]);T=[]
for x in m: print(*x,sep=' | ')
for k,v in j.items():
    b=base64.b64decode(v.split(',')[1])
    if k=='film': open(V+'arch/trinity.ogv','wb').write(b); continue
    im=cv2.imdecode(np.frombuffer(b,np.uint8),1)
    if im is None: print('BAD',k); continue
    cv2.imwrite(V+f'arch/{k}.jpg',im,[1,96]);h,w=im.shape[:2];s=min(320/w,300/h);q=np.zeros((300,320,3),np.uint8);r=cv2.resize(im,(int(w*s),int(h*s)),interpolation=3);q[:r.shape[0],:r.shape[1]]=r;cv2.putText(q,f'{k} {w}x{h}',(4,292),0,.55,(0,255,255),2);T.append(q)
while len(T)%6: T.append(np.zeros((300,320,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]))
