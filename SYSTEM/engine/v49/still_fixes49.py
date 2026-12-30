import cv2,numpy as np
U='/home/claude/v49/st/up/';B='/home/claude/v49/st/orig/'
f=2560/960
a=cv2.imread(B+'lswrite.jpg').astype(np.float32);bg=cv2.GaussianBlur(cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((17,17))),(0,0),7).astype(np.float32);ink=np.clip(bg-a,0,255);km=cv2.dilate((ink.mean(2)>30).astype(np.uint8),np.ones((9,9)));ink*=cv2.GaussianBlur(km.astype(np.float32),(0,0),1.5)[...,None];km=cv2.GaussianBlur(cv2.dilate(km,np.ones((7,7))).astype(np.float32),(0,0),2)[...,None];nz=cv2.GaussianBlur(np.random.RandomState(1).normal(0,1,a.shape[:2]).astype(np.float32),(0,0),1.2)[...,None]*5;low=cv2.GaussianBlur(cv2.medianBlur(a.astype(np.uint8),31),(0,0),6).astype(np.float32);clean=a*(1-km)+(low+nz)*km;out=a.copy()
# turn the pseudo-English upside down, piece by piece: same slant, same look, no words   (coordinates in the crop at 850,350)
for x0,y0,x1,y1 in((200,165,585,215),(600,160,700,210),(200,215,530,262),(535,205,660,250),(200,262,485,300),(490,255,612,282),(200,300,500,352)):
    X0,X1,Y0,Y1=x0+850,x1+850,y0+350,y1+350;out[Y0:Y1,X0:X1]=clean[Y0:Y1,X0:X1]-ink[Y0:Y1,X0:X1][::-1,::-1]
cv2.imwrite(U+'lswrite.jpg',np.clip(out,0,255).astype(np.uint8),[1,96])
k=700/676.
p=cv2.imread(B+'parade.jpg');sx=lambda v:int(1800+(v-936)*k);sy=lambda v:int(250+(v-71)*k);x,y=sx(1150),sy(198);b=p[y:y+110,x:x+52]
h=b.astype(np.float32);g=h.mean(2);red=np.zeros(g.shape,np.float32);cv2.fillPoly(red,[np.int32([[30,38],[33,60],[29,98],[8,95],[8,82],[20,58]])],1);red=cv2.GaussianBlur(red,(0,0),1.6)[...,None]
dust=np.float32([92,118,132]);blue=(h[...,0]>h[...,2]-4)&(g<120);c=h.copy();c=c*(1-red)+(np.float32([78,98,104])*(.75+.25*g[...,None]/110))*red;p[y:y+110,x:x+52]=np.clip(c,0,255).astype(np.uint8)
cv2.imwrite(U+'parade.jpg',p,[1,96]);cv2.imwrite('/tmp/flag.png',cv2.resize(p[y-60:y+130,x-100:x+150],None,fx=3,fy=3))
q=cv2.imread(B+'procession.jpg');s=1100/1062.;cx,cy=int(500+(398-3)*s),int(100+(778-530)*s);m=np.zeros(q.shape[:2],np.uint8);m[cy-10:cy+72,cx-14:cx+14]=255;q=cv2.inpaint(q,m,5,cv2.INPAINT_TELEA);n=np.random.RandomState(0).normal(0,1.5,q.shape);w=cv2.GaussianBlur(m,(0,0),2)[...,None]/255.
X=slice(int(500+470*s),int(500+625*s));Y=slice(int(100+(780-530)*s),int(100+(806-530)*s))   # the grey modern block beside it
z=q[Y,X].astype(np.float32);sky=q[Y.start-14:Y.start-4,X].astype(np.float32).mean((0,1));gg=(np.linspace(1,.0,z.shape[0])**.5)[:,None,None];q[Y,X]=(sky*gg*.9+z*(1-gg*.9)).astype(np.uint8)
cv2.imwrite(U+'procession.jpg',np.clip(q+n*w,0,255).astype(np.uint8),[1,96]);cv2.imwrite('/tmp/ch2.png',q[250:500,600:1500])
F=cv2.imread(B+'fight.jpg')[560:1440,760:2324];h=cv2.cvtColor(F,cv2.COLOR_BGR2HSV).astype(np.float32);H,W=F.shape[:2];X=np.arange(W)[None];g=((h[...,0]>38)&(h[...,0]<100)&(h[...,1]>40)).astype(np.float32);g*=np.clip((560-X)/30,0,1)*(np.mgrid[:H,:W][0]<560);g=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),2)[...,None]
l=F.max(2,keepdims=True).astype(np.float32);cream=np.clip(l*1.5+8,0,255)*np.float32([.55,.72,.85]);F=(F*(1-g)+cream*g).astype(np.uint8);cv2.imwrite('/tmp/fi.jpg',F);cv2.imwrite(U+'fight.jpg',cv2.addWeighted(cv2.resize(F,(2560,1440),interpolation=cv2.INTER_LANCZOS4),1.4,cv2.GaussianBlur(cv2.resize(F,(2560,1440),interpolation=cv2.INTER_LANCZOS4),(0,0),2),-.4,0),[1,95])
