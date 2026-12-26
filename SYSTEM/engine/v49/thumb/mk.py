# L&B two-card thumbnail style (approved 23 Dec 2026): `python3 mk.py D2` is the locked main thumbnail of video 47,
# G and J the matching B and C; F() is the reusable layout. Parts live in in/ (not in the repo: they show his face).
import cv2,numpy as np,sys,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=2560,1440
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';AR='/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
def sharp(im,a=.5): return im.filter(ImageFilter.UnsharpMask(3,int(a*100),2))
def load(n,flip=False,cut=None):
    im=Image.open(f'in/{n}.png').convert('RGB');a=Image.open(f'in/{n}_a.png').convert('L')
    if flip: im,a=im.transpose(0),a.transpose(0)
    return im,a
def place(im,a,s,x,y,sh=.5):
    sz=(int(im.width*s),int(im.height*s));c=Image.new('RGB',(W,H));m=Image.new('L',(W,H))
    c.paste(sharp(im.resize(sz,1),sh) if sh else im.resize(sz,1),(x,y));m.paste(a.resize(sz,1),(x,y));return c,m
def tone(im,g=1.,gam=1.,sat=1.):
    l=np.clip((np.linspace(0,1,256)**gam)*g*255,0,255).astype(np.uint8);im=im.point(list(l)*3)
    if sat!=1:
        from PIL import ImageEnhance;im=ImageEnhance.Color(im).enhance(sat)
    return im
def glow(C,m,col,r=26,k=.75):
    s=m.resize((W//4,H//4)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(r/4)).resize((W,H)).point(lambda v:int(v*k))
    C.paste(Image.new('RGB',(W,H),col),mask=s)
def fit(t,w,f=AN):
    z=400
    b=ImageFont.truetype(f,z).getbbox(t);return ImageFont.truetype(f,int(z*w/(b[2]-b[0])))
def text(C,t,x,y,w,col,f=AN,ol=14,rot=0,box=None,vs=1,ext=0):
    ft=fit(t,w,f);b=ft.getbbox(t);L=Image.new('RGBA',(W,H));d=ImageDraw.Draw(L)
    if box: d.rectangle([x-36,y-26,x+b[2]-b[0]+36+ext,y+b[3]-b[1]+26],fill=box)
    d.text((x-b[0],y-b[1]),t,font=ft,fill=col,stroke_width=0 if box else ol,stroke_fill=(12,6,4))
    if vs!=1: L=L.transform((W,H),Image.AFFINE,(1,0,0,0,1/vs,(y-26)*(1-1/vs)),3)
    if rot: L=L.rotate(rot,3,center=(x+w/2,y+(b[3]-b[1])/2))
    sh=Image.new('L',(W,H));sh.paste(L.split()[3],(12,18));sh=sh.filter(ImageFilter.GaussianBlur(18))
    C.paste((0,0,0),mask=sh.point(lambda v:int(v*.95)));C.paste(L.convert('RGB'),mask=L.split()[3]);return b[3]-b[1]
def sticker(C,t,x,y,w,rot,bg=(250,240,214),fg=(196,20,20)):
    ft=fit(t,w);b=ft.getbbox(t);h=b[3]-b[1];S=Image.new('RGBA',(w+90,h+76));d=ImageDraw.Draw(S)
    d.rounded_rectangle([4,4,w+85,h+71],16,fill=bg,outline=(255,255,255),width=7);d.text((45-b[0],38-b[1]),t,font=ft,fill=fg);S=S.rotate(rot,3,expand=True)
    m=Image.new('L',(W,H));m.paste(S.split()[3],(x+8,y+14));C.paste((0,0,0),mask=m.filter(ImageFilter.GaussianBlur(14)));C.paste(S.convert('RGB'),(x,y),S.split()[3])
def arrow(C,p,q,bow,col=(255,40,30),w=26):
    p,q=np.array(p,float),np.array(q,float);n=np.array([-(q-p)[1],(q-p)[0]]);n/=np.linalg.norm(n);c=(p+q)/2+n*bow
    ts=np.linspace(0,1,60)[:,None];P=(1-ts)**2*p+2*ts*(1-ts)*c+ts**2*q
    L=Image.new('L',(W,H));d=ImageDraw.Draw(L);d.line([tuple(v) for v in P[:-5]],fill=255,width=w,joint='curve')
    t=(q-c)/np.linalg.norm(q-c);o=np.array([-t[1],t[0]]);d.polygon([tuple(q+t*10),tuple(q-t*75+o*52),tuple(q-t*75-o*52)],fill=255)
    C.paste((255,255,255),mask=L.filter(ImageFilter.MaxFilter(13)));C.paste(col,mask=L)
def embers(C,n,x0,x1,seed,col=(255,150,50),keep=()):
    C0=C.copy();C=_emb(C,n,x0,x1,seed,col)
    for k in keep: C.paste(C0,mask=k)
    return C
def _emb(C,n,x0,x1,seed,col):
    random.seed(seed);L=Image.new('RGB',(W,H));d=ImageDraw.Draw(L)
    for _ in range(n):
        x,y,r=random.randint(x0,x1),random.randint(0,H),random.choice([2,3,4,6]);d.ellipse([x-r,y-r,x+r*1.6,y+r],fill=col)
    a=np.array(C,np.uint16)+np.array(L)+np.array(L.filter(ImageFilter.GaussianBlur(9)),np.uint16)*2;return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def grad(C,m):  # m: float darkening map low-res
    return Image.fromarray((np.array(C)*cv2.resize(m.astype(np.float32),(W,H))[...,None]).astype(np.uint8))
yy,xx=np.mgrid[0:144,0:256]/np.array([144.,256.])[:,None,None]
def save(C,n,face=None):   # face: mask of the presenter, left out of the last sharpening
    C.save(f'{n}_2k.png',compress_level=1);S=C.resize((1280,720),1);O=S.filter(ImageFilter.UnsharpMask(1,40,1))
    if face: O.paste(S,mask=face.resize((1280,720),1))
    O.save(f'{n}.jpg',quality=95 if face else 93)
def natural(im):
    """presenter as in his portrait (Hassan, 24 Dec 2026: the sharpened, brightened face looked grainy and too bright): no sharpening, a touch of light, highlights rolled off"""
    v=np.linspace(0,1,256)**.90;v=np.where(v>.66,.66+(v-.66)*.84,v);return im.point(list((v*255).astype(np.uint8))*3)
def A():
    im,a=load('A3');s=1.98;x,y=-70,-40
    im=tone(im,1.22,.86,1.1);C,m=place(im,a,s,x,y)
    C=grad(C,1-.93*np.clip((yy-.56)/.3,0,1)*(xx<2))
    # torn divider
    rs=np.random.RandomState(5);t=np.arange(H);e=1610-150*t/H
    for wl,am in((520,50),(210,30),(90,16),(38,9),(14,5)):
        k=rs.uniform(-1,1,H//wl+4);e=e+am*np.interp(t/wl,np.arange(len(k)),k)
    wd=26+14*np.interp(t/60,np.arange(40),rs.uniform(-1,1,40));X=np.arange(W)[None]
    right=(X>e[:,None]+wd[:,None]);strip=(X>e[:,None])&~right
    R=Image.open('in/B3.png').convert('RGB').crop((860,60,1376,768)).resize((1240,1701),1).filter(ImageFilter.GaussianBlur(10));R=tone(R,1.1)
    Rc=Image.new('RGB',(W,H));Rc.paste(R,(W-1240,-120));
    me,ma=load('mb2');me=tone(me,1.13,.9);s2=1.42
    c2,m2=place(me,ma,s2,W-int(768*s2)+30,-45);glow(Rc,m2,(255,90,20),40,.7);Rc.paste(c2,mask=m2)
    arr=np.array(C);rr=np.array(Rc);arr[right]=rr[right]
    d=np.clip(1-(e[:,None]-X)/90,0,1)*(X<e[:,None]);arr=np.clip(arr+d[...,None]**2*np.array([230,80,15]),0,255).astype(np.uint8)
    n=cv2.GaussianBlur(rs.normal(0,1,(H,W)).astype(np.float32),(0,0),2)*30;arr[strip]=np.clip(np.array([238,222,190])+n[strip][:,None],0,255).astype(np.uint8)
    C=Image.fromarray(arr);C=embers(C,120,0,1600,3,keep=[m])
    text(C,'HE SAID',60,905,520,(255,255,255));text(C,'NOTHING',60,1085,1150,(255,222,0))
    save(C,'A')
def B():
    im,a=load('B1');s=2.05;x,y=-90,125
    b0=tone(im,1.12,.95,1.15);im=tone(im,1.32,.82,1.12);c2,m=place(im,a,s,x,y);C,_=place(b0,a,s,x,y);im0=im;im=b0
    top=np.array(im.resize((int(im.width*s),int(im.height*s))).crop((-x,0,W-x,60)));col=cv2.GaussianBlur(top.mean(0,keepdims=True).astype(np.float32),(0,0),60)
    arr=np.array(C);src=np.array(im.resize((int(im.width*s),int(im.height*s)),1).crop((-x,0,W-x,y)))[::-1];arr[:y]=cv2.GaussianBlur(src,(0,0),6);C=Image.fromarray(arr)
    C=grad(C,1-.55*np.clip((.3-yy)/.3,0,1))
    C=embers(C,130,0,W,9,(255,190,60),keep=[m]);text(C,'SOLD FOR',50,56,700,(255,255,255));text(C,'GOLD',800,56,830,(255,222,0));im=im0
    mm=(np.array(m)*np.clip((y+620*s-np.arange(H))/400,0,1)[:,None]).astype(np.uint8);C.paste(c2,mask=Image.fromarray(mm))
    me,ma=load('ma0');me=tone(me,1.12,.9);s2=1.42;X0=W-int(768*s2)+70;c2,m2=place(me,ma,s2,X0,-45)
    f=np.clip((np.arange(W)-X0-2)/70,0,1);m2=Image.fromarray((np.array(m2)*f[None]).astype(np.uint8))
    glow(C,m2,(255,140,20),46,.8);C.paste(c2,mask=m2)
    # coin pile in front
    pile=im.crop((60,560,880,768)).resize((1900,482),1);p=np.array(pile).astype(np.float32);
    ph=np.zeros((482,1900),np.float32);cx=np.linspace(-1,1,1900);edge=60+330*np.abs(cx)**2.2
    ph=np.clip((np.arange(482)[:,None]-edge[None])/26,0,1);
    PX=1120;Lm=Image.new('L',(W,H));Lc=Image.new('RGB',(W,H));Lc.paste(sharp(pile),(PX,H-330));Lm.paste(Image.fromarray((ph*255).astype(np.uint8)),(PX,H-330))
    if '-p' in sys.argv: C.paste(Lc,mask=Lm)
    sticker(C,'PRICE: 10,000',960,1262,480,3)
    save(C,'B')
def Cc():
    im,a=load('C1',True);s=2.35;x,y=W-int(1376*s)+330,-160
    b0=tone(im,.98,1.08,1.35);im=tone(im,1.3,.82,1.15);C,m=place(b0,a,s,x,y)
    C=grad(C,1-.45*np.clip((.34-yy)/.34,0,1)*(1))
    C=embers(C,120,700,W,4,keep=[m]);text(C,'LOCKED OUT',1010,56,1470,(255,255,255),box=(214,18,22),rot=1.5)
    c2,_=place(im,a,s,x,y);C.paste(c2,mask=m)
    me,ma=load('mc0');me=tone(me,1.16,.88);s2=1.27;c2,m2=place(me,ma,s2,-50,-40)
    X1=-50+int(768*s2);f=np.clip((X1-np.arange(W))/110,0,1);m2=Image.fromarray((np.array(m2)*f[None]).astype(np.uint8))
    glow(C,m2,(70,190,255),40,.75);C.paste(c2,mask=m2)
    sticker(C,'BY HER OWN SIDE?',830,1195,600,3)
    save(C,'C')
def D():
    im,a=load('A3');s=2.12;x,y=-70,185
    b0=tone(im,1.12,.95,1.2);im=tone(im,1.24,.85,1.1);c1,m=place(im,a,s,x,y);C,_=place(b0,a,s,x,y)
    src=np.array(b0.resize((int(im.width*s),int(im.height*s)),1).crop((-x,0,W-x,y)))[::-1];arr=np.array(C);arr[:y]=src
    k=cv2.GaussianBlur(arr[:y+120],(0,0),9);w=np.clip((y+120-np.arange(y+120))/120,0,1)[:,None,None];arr[:y+120]=(k*w+arr[:y+120]*(1-w)).astype(np.uint8)
    C=Image.fromarray(arr);C=grad(C,1-.35*np.clip((.3-yy)/.3,0,1));C=embers(C,120,0,1850,3,keep=[m])
    if '2' in sys.argv[1]:
        text(C,'NOTHING',800,120,1000,(14,12,10),box=(255,216,0),rot=-1.2);text(C,'HE SAID',80,66,650,(255,255,255),box=(214,18,22),rot=1.5)
    else: text(C,'HE SAID NOTHING',75,70,1660,(255,255,255),box=(214,18,22),rot=1.2)
    glow(C,m,(255,110,30),30,.45);C.paste(c1,mask=m)
    rs=np.random.RandomState(5);t=np.arange(H);e=1930-170*t/H
    for wl,am in((520,50),(210,30),(90,16),(38,9),(14,5)):
        k=rs.uniform(-1,1,H//wl+4);e=e+am*np.interp(t/wl,np.arange(len(k)),k)
    wd=26+14*np.interp(t/60,np.arange(40),rs.uniform(-1,1,40));X=np.arange(W)[None]
    right=(X>e[:,None]+wd[:,None]);strip=(X>e[:,None])&~right
    R=tone(Image.open('in/B3.png').convert('RGB').crop((1000,60,1376,768)).resize((904,1701),1).filter(ImageFilter.GaussianBlur(10)),1.2)
    Rc=Image.new('RGB',(W,H));Rc.paste(R,(W-904,-120))
    me,ma=load('mb2');me=tone(me,1.13,.9);s2=1.14;c2,m2=place(me,ma,s2,1800,70);glow(Rc,m2,(255,90,20),40,.7);Rc.paste(c2,mask=m2)
    arr=np.array(C);rr=np.array(Rc);arr[right]=rr[right]
    d=np.clip(1-(e[:,None]-X)/90,0,1)*(X<e[:,None]);arr=np.clip(arr+d[...,None]**2*np.array([230,80,15]),0,255).astype(np.uint8)
    n=cv2.GaussianBlur(rs.normal(0,1,(H,W)).astype(np.float32),(0,0),2)*30;arr[strip]=np.clip(np.array([238,222,190])+n[strip][:,None],0,255).astype(np.uint8)
    save(Image.fromarray(arr),'D2' if '2' in sys.argv[1] else 'D')
def Ef():
    im,a=load('A3');s=2.12;x,y=-70,185
    b0=tone(im,1.12,.95,1.2);im=tone(im,1.24,.85,1.1);c1,m=place(im,a,s,x,y);C,_=place(b0,a,s,x,y)
    src=np.array(b0.resize((int(im.width*s),int(im.height*s)),1).crop((-x,0,W-x,y)))[::-1];arr=np.array(C);arr[:y]=src
    k=cv2.GaussianBlur(arr[:y+120],(0,0),9);w=np.clip((y+120-np.arange(y+120))/120,0,1)[:,None,None];arr[:y+120]=(k*w+arr[:y+120]*(1-w)).astype(np.uint8)
    C=Image.fromarray(arr);C=grad(C,1-.35*np.clip((.3-yy)/.3,0,1));C=embers(C,120,0,1850,3,keep=[m])
    text(C,'NOTHING',P['nx'],P['ny'],P['nw'],(14,12,10),box=(255,216,0),rot=P['nr'],vs=P['nv'],ext=900)
    text(C,'HE SAID',P['hx'],P['hy'],P['hw'],(255,255,255),box=(214,18,22),rot=1.5,vs=P['hv'])
    glow(C,m,(60,20,5),22,.55);C.paste(c1,mask=m)
    rs=np.random.RandomState(5);t=np.arange(H);e=P['d0']-P['d1']*t/H
    for wl,am in((520,50),(210,30),(90,16),(38,9),(14,5)):
        k=rs.uniform(-1,1,H//wl+4);e=e+am*np.interp(t/wl,np.arange(len(k)),k)
    wd=26+14*np.interp(t/60,np.arange(40),rs.uniform(-1,1,40));X=np.arange(W)[None]
    right=(X>e[:,None]+wd[:,None]);strip=(X>e[:,None])&~right
    R=tone(Image.open('in/B3.png').convert('RGB').crop((1000,60,1376,768)).resize((904,1701),1).filter(ImageFilter.GaussianBlur(10)),1.2)
    Rc=Image.new('RGB',(W,H));Rc.paste(R,(W-904,-120))
    arr=np.array(C);rr=np.array(Rc);arr[right]=rr[right]
    d=np.clip(1-(e[:,None]-X)/90,0,1)*(X<e[:,None]);arr=np.clip(arr+d[...,None]**2*np.array([230,80,15]),0,255).astype(np.uint8)
    n=cv2.GaussianBlur(rs.normal(0,1,(H,W)).astype(np.float32),(0,0),2)*30;arr[strip]=np.clip(np.array([238,222,190])+n[strip][:,None],0,255).astype(np.uint8)
    C=Image.fromarray(arr)
    me,ma=load('mb2');me=tone(me,1.13,.9);s2=P['s'];c2,m2=place(me,ma,s2,P['x'],P['y'])
    M=Image.fromarray((np.array(m2)*right).astype(np.uint8));G0=np.array(C);glow(C,m2,(255,90,20),40,.6);C.paste(c2,mask=m2);g=np.array(C);g[~right]=G0[~right];C=Image.fromarray(g)
    print('cut px',int(((np.array(m2)>60)&~right)[:900].sum()))
    save(C,'E')
P=dict(d0=1850,d1=150,nx=846,ny=100,nw=950,nr=-1.0,nv=1.52,hx=46,hy=56,hw=730,hv=1.14,s=1.34,x=1672,y=-118)
from cine import fl,im8,far,rim,bokeh,his,grade
def F(o,sc,s,x,y,face,s2,mx,my,t1,t2,seed,kb=None,dark=.95,soft=False,cine=False,fc=(2190,560),bg=(7,.80)):   # fc: middle of his face; bg: blur and brightness of the far background
    im,a=load(sc);b0=tone(im,1.12,dark,1.2);im=tone(im,1.26,.84,1.1);c1,m=place(im,a,s,x,y,.15 if cine else .5);C,_=place(b0,a,s,x,y)
    if y>0:
        src=np.array(b0.resize((int(im.width*s),int(im.height*s)),1).crop((-x,0,W-x,y)))[::-1];arr=np.array(C);arr[:y]=src
        k=cv2.GaussianBlur(arr[:y+120],(0,0),9);w=np.clip((y+120-np.arange(y+120))/120,0,1)[:,None,None]
        if cine:   # the mirrored wall above him, without his mirrored head
            q=np.array(m)[y:2*y][::-1];q=np.pad(q,((0,H-q.shape[0]),(0,0)))[:y];q=(cv2.dilate(q,np.ones((41,41)))<8).astype(np.float32)[...,None];z=arr[:y].astype(np.float32);b=lambda v:cv2.resize(cv2.GaussianBlur(cv2.resize(v,(W//8,y//8)),(0,0),16),(W,y))
            f=b(z*q)/np.maximum(b(np.repeat(q,3,2)),.01);k=k.astype(np.float32);k[:y]=k[:y]*q+f*(1-q);k[:y]=cv2.GaussianBlur(k[:y],(0,0),14)
        arr[:y+120]=(k*w+arr[:y+120]*(1-w)).astype(np.uint8);C=Image.fromarray(arr)
    if kb: m=Image.fromarray((np.array(m)*np.clip((kb-np.arange(H))/300,0,1)[:,None]).astype(np.uint8))
    if cine: C=far(C,m,*bg);c1=im8(rim(fl(c1),m,(1.,.62,.30),(1.,.62,.30),W,.45))
    C=grad(C,1-.35*np.clip((.3-yy)/.3,0,1));C=embers(C,120,0,1850,seed,keep=[m])
    text(C,*t2[:4],(14,12,10),box=(255,216,0),rot=-1.2);text(C,*t1[:4],(255,255,255),box=(214,18,22),rot=1.5)
    glow(C,m,(60,20,5),22,.5);C.paste(c1,mask=m)
    rs=np.random.RandomState(seed);t=np.arange(H);e=1930-170*t/H
    for wl,am in((520,50),(210,30),(90,16),(38,9),(14,5)):
        k=rs.uniform(-1,1,H//wl+4);e=e+am*np.interp(t/wl,np.arange(len(k)),k)
    wd=26+14*np.interp(t/60,np.arange(40),rs.uniform(-1,1,40));X=np.arange(W)[None]
    right=(X>e[:,None]+wd[:,None]);strip=(X>e[:,None])&~right
    R=tone(Image.open('in/B3.png').convert('RGB').crop((1000,60,1376,768)).resize((904,1701),1).filter(ImageFilter.GaussianBlur(10)),1.2)
    Rc=Image.new('RGB',(W,H));Rc.paste(R,(W-904,-120))
    me,ma=load(face);me=natural(me) if soft else tone(me,1.13,.9);c2,m2=place(me,ma,s2,mx,my,0 if soft else .5);glow(Rc,m2,(255,90,20),40,.7)
    if cine: Rc=im8(1-(1-fl(Rc)*.82)*(1-bokeh(seed,1950)));c2=his(c2,m2,fc)
    Rc.paste(c2,mask=m2)
    print(o,'cut px',int(((np.array(m2)>60)&~right)[:850].sum()))
    arr=np.array(C);rr=np.array(Rc);arr[right]=rr[right]
    if cine: arr=(arr*np.where(right,1-.55*np.exp(-np.clip(X-e[:,None]-wd[:,None],0,None)/46.),1)[...,None]).astype(np.uint8)   # the torn paper throws a shadow on his card
    d=np.clip(1-(e[:,None]-X)/90,0,1)*(X<e[:,None]);arr=np.clip(arr+d[...,None]**2*np.array([230,80,15]),0,255).astype(np.uint8)
    n=cv2.GaussianBlur(rs.normal(0,1,(H,W)).astype(np.float32),(0,0),2)*30;arr[strip]=np.clip(np.array([238,222,190])+n[strip][:,None],0,255).astype(np.uint8)
    if cine:   # colour over everything except the words
        T=Image.new('RGB',(W,H));text(T,*t2[:4],(9,9,9),box=(9,9,9),rot=-1.2);text(T,*t1[:4],(9,9,9),box=(9,9,9),rot=1.5);keep=(np.array(T)[...,0]>4)&~right
        g=grade(fl(arr),np.where(right,fl(m2),0).astype(np.float32));g[keep]=fl(arr)[keep];arr=np.array(im8(g))
    save(Image.fromarray(arr),o,Image.fromarray(np.where(right,np.array(m2),0).astype(np.uint8)) if soft else None)
def G(): F('G','B1',2.15,-90,135,'ma0',1.13,1792,10,('SOLD FOR',70,66,760),('GOLD',920,110,860),5,kb=1300)
def J(): F('J','C0',2.4,-150,-40,'mc4' if __import__('os').path.exists('in/mc4_a.png') else 'mc0',1.25,1745,-10,('LOCKED',70,66,900),('OUT',1090,120,640),5,dark=1.05)
for k in sys.argv[1].replace('2',''): {'A':A,'B':B,'C':Cc,'D':D,'E':Ef,'G':G,'J':J}[k]()
