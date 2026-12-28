"""closes the holes in the mattes and builds the three story scenes of video 51"""
import cv2,numpy as np
P={'MA':[(0,55.2),(15,52),(26,47),(50,60),(76,46),(90,52.3),(100,55),(100,100),(0,100)],'MB':[(0,51.5),(20,47.5),(28,43.8),(50,56),(75,43.3),(85,47),(100,52),(100,100),(0,100)],'MC':[(0,59),(15,55),(25,51.3),(50,62),(78,51.3),(87,53.5),(100,60),(100,100),(0,100)],
   'QS':[(0,75),(12,70),(21,68),(50,85),(78,66.5),(88,70),(100,74),(100,100),(0,100)],'QF':[(0,68),(8,60.5),(28,53.5),(40,51.5),(52,60),(67,51.5),(80,54.5),(95,64),(100,70),(100,100),(0,100)]}
for n,p in P.items():
    a=cv2.imread(f'in/{n}_a.png',0);h,w=a.shape;m=np.zeros_like(a);cv2.fillPoly(m,[np.int32([(x*w/100,y*h/100) for x,y in p])],255);cv2.imwrite(f'in/{n}_a.png',np.maximum(a,cv2.GaussianBlur(m,(0,0),2.5)))
U='/home/claude/v51/st/up/';W,H=2560,1440
def bgr(n,cx=0,cy=0,cw=2560): b=cv2.imread(U+n+'.jpg');return cv2.resize(b[cy:cy+cw*9//16,cx:cx+cw],(W,H),interpolation=cv2.INTER_CUBIC)
def put(b,M,n,h,x,y,g0=.80,flip=False,shade=0.):
    q=cv2.imread(f'in/{n}.png');a=cv2.imread(f'in/{n}_a.png',0)
    if flip: q,a=q[:,::-1],a[:,::-1]
    s=h/q.shape[0];g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;lo,hi=np.percentile(g[a>200],(1,99.5));g=np.clip((g-lo)/(hi-lo),0,1).astype(np.float32);g=cv2.bilateralFilter(g,5,.06,4)**1.12*g0
    q=np.stack([g**1.10*.86,g**1.03*.94,g],2).astype(np.float32);T=np.float32([[s,0,x],[0,s,y]]);c=cv2.warpAffine(q,T,(W,H),flags=cv2.INTER_AREA);m=cv2.warpAffine(a,T,(W,H)).astype(np.float32)/255
    ys,xs=np.mgrid[0:H,0:W].astype(np.float32);x2=x+q.shape[1]*s;m*=np.clip((xs-x)/90,0,1)*np.clip((x2-xs)/90,0,1) if n=='QS' else 1
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),14),(W,H))[...,None];b[:]=b*(1-.75*sh);b[:]=b*(1-m[...,None])+c*255*m[...,None];M[:]=np.maximum(M,m)
def ghost(b,M,h,x,y,rim=(40,120,235),q=True,k0=2.2):
    "a man with no face: a plain outline in black with light behind it, a red question mark on it; x = middle, y = top of the head"
    Z=np.zeros((H*2,W*2),np.uint8);u=h/1000.;p=lambda a,c:(int((x+a*u)*2),int((y+c*u)*2))
    cv2.ellipse(Z,p(0,265),(int(212*u*2),int(265*u*2)),0,0,360,255,-1,16);cv2.fillPoly(Z,[np.int32([p(-125,430),p(125,430),p(135,600),p(-135,600)])],255)
    for q2 in (-1,1): cv2.ellipse(Z,p(q2*214,290),(int(30*u*2),int(62*u*2)),q2*8,0,360,255,-1,16)
    t=np.linspace(0,1,40);R=[(130+400*v,575+150*v**1.6+330*v**9) for v in t];cv2.fillPoly(Z,[np.int32([p(-a,c) for a,c in R[::-1]]+[p(a,c) for a,c in R]+[p(560,2600),p(-560,2600)])],255)
    m=cv2.GaussianBlur(cv2.resize(Z,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),2.2);i=cv2.GaussianBlur(m,(0,0),22);k=np.clip(1-i,0,1)[...,None]*k0
    gl=cv2.GaussianBlur(m,(0,0),60)[...,None];b[:]=b+gl*np.array(rim,np.float32)*.35;b[:]=b*(1-m[...,None])+(np.array([12,9,9],np.float32)+k*np.array(rim,np.float32))*m[...,None];M[:]=np.maximum(M,m)
    if not q: return
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype('fonts/Anton-Regular.ttf',int(h*.42));L=Image.new('L',(W,H));w=f.getlength('?');ImageDraw.Draw(L).text((x-w/2,y+h*-.06),'?',font=f,fill=255);l=np.array(L).astype(np.float32)[...,None]/255
    b[:]=b+cv2.GaussianBlur(l,(0,0),24)[...,None]*np.array([10,10,150]);b[:]=b*(1-l)+l*np.array([26,24,226])
def out(o,b,M): cv2.imwrite(f'in/{o}.png',b.clip(0,255).astype(np.uint8));cv2.imwrite(f'in/{o}_a.png',(M*255).astype(np.uint8))
# A: three real faces from the list
b=bgr('title').astype(np.float32);M=np.zeros((H,W),np.float32)
put(b,M,'QF',1330,-190,480,.62);put(b,M,'QM',1230,670,560,.62);put(b,M,'QS',1080,480,575,.86);out('PA',b,M)
# B: two men with no faces at one table, a red thread between them
b=bgr('bs_silent',560,60,1500).astype(np.float32)*1.1;M=np.zeros((H,W),np.float32)
ghost(b,M,1000,470,600,(210,150,60),False);ghost(b,M,1000,1330,600,(30,60,235),True)
t=np.linspace(0,1,80);T=np.zeros((H,W),np.uint8);cv2.polylines(T,[np.int32(np.stack([470+860*t,1215+70*np.sin(np.pi*t)],1))],False,255,13,16);T=T.astype(np.float32)[...,None]/255;b[:]=b+cv2.GaussianBlur(T,(0,0),16)[...,None]*np.array([20,20,230]);b[:]=b*(1-T)+T*np.array([40,40,240]);out('PB',b,M)
# C: the open drawer and a man with no face
b=bgr('drw_open',330,60,2130).astype(np.float32);M=np.zeros((H,W),np.float32);ghost(b,M,1150,1230,560);out('PC',b,M)
