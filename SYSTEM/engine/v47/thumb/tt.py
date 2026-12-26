#!/usr/bin/env python3
"""Legends & Betrayals thumbnail template v5 "Poster band".
Usage: python3 thumb_template.py config.json      (writes <out>-A.jpg, -B.jpg, -small.png, -qa.txt)
Config keys (all paths absolute): story, creator (RGBA PNG of the creator, already keyed), line1, line2, stamp,
 out (base name without extension), impact (default [255,226,0]), impact_b (second colour for B, default [255,150,8]),
 font ('anton'|'cinzel'|'montserrat'), story_scale 0.97, story_oy 400, chars_crop [0,0,2100,1100] (area of characters
 to key out, in story-scaled pixels), creator_h 1240, creator_right_over 31, stamp_xy [960,1240], seed 7, outdir.
"""
import numpy as np, cv2, random, sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cfg=json.load(open(sys.argv[1]))
G=lambda k,d: cfg.get(k,d)
W,H=2560,1440
random.seed(G('seed',7)); np.random.seed(G('seed',7))
OUT=G('out','thumb'); OD=G('outdir','.'); os.makedirs(OD,exist_ok=True)
FONTS={'anton':'/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',
 'archivo':'/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf',
 'cinzel':'/home/claude/fonts/cinzel.ttf','montserrat':'/home/claude/fonts/Montserrat%5Bwght%5D.ttf'}
def font(name):
    p=FONTS[name]
    def f(sz):
        ft=ImageFont.truetype(p,sz)
        if name in('montserrat','cinzel'):
            try: ft.set_variation_by_axes([900])
            except Exception: pass
        return ft
    return f
FONT=font(G('font','anton')); ARCH=font('archivo')

# ---------- story ----------
SC=G('story_scale',0.97); OY=G('story_oy',400)
story=Image.open(cfg['story']).convert('RGB')
sw,sh=int(W*SC),int(H*SC)
s=story.resize((sw,sh),Image.LANCZOS); a=np.array(s)
top=cv2.GaussianBlur(cv2.flip(a[:OY+40],0)[:OY+40],(0,0),22)
canvas=np.zeros((H,W,3),np.uint8); canvas[:]=(8,12,20)
canvas[:OY,:sw]=top[:OY]; canvas[OY:OY+sh,:sw]=a[:H-OY]
if G('top_flat',False):
    col=cv2.GaussianBlur(a[:16].mean(0,keepdims=True).astype(np.float32),(0,0),45)
    ramp=(np.linspace(0.12,1,OY)**1.5)[:,None,None]
    canvas[:OY,:sw]=np.clip(col*ramp*0.85+np.array([8,12,20],np.float32)*(1-ramp),0,255).astype(np.uint8)
    wv=np.linspace(0,1,80)[:,None,None]; seg=a[:80].astype(np.float32)
    canvas[OY:OY+80,:sw]=(canvas[OY-1:OY,:sw].astype(np.float32)*(1-wv)+seg*wv).astype(np.uint8)
if sw<W: canvas[:,sw:]=canvas[:,sw-1:sw]
bg=Image.fromarray(canvas)
ZK=G('story_zoom',1.2)
def zoomL(im):
    if ZK==1: return im
    r=im.resize((int(W*ZK),int(H*ZK)),Image.LANCZOS); r=r.crop((0,r.height-H,W,r.height))
    dx=G('story_dx',230)
    if dx==0: return r
    a_=np.array(r); M=np.float32([[1,0,dx],[0,1,0]])
    return Image.fromarray(cv2.warpAffine(a_,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT if (a_.shape[2]==3 and G("story_reflect",False)) else cv2.BORDER_CONSTANT,borderValue=((8,12,20) if a_.shape[2]==3 else 0)))
bg=zoomL(bg)
yy,xx=np.mgrid[0:H,0:W]
rb=np.zeros((H,W,3),np.float32)
glow=np.clip(1-np.sqrt(((xx-2250)/700.)**2+((yy-800)/900.)**2),0,1)**1.6
rb[...,0]=14+90*glow; rb[...,1]=10+32*glow; rb[...,2]=12+28*glow
right=Image.fromarray(np.clip(rb,0,255).astype(np.uint8))
# ---------- torn paper divider (diagonal) ----------
def noise1d(n,wl,amp):
    k=n//wl+3; v=np.random.uniform(-1,1,k); return np.interp(np.arange(n)/wl,np.arange(k),v)*amp
ys=np.arange(-30,H+30); n=len(ys)
off=sum(noise1d(n,wl,am) for wl,am in ((520,60),(210,34),(90,18),(38,10),(14,5)))
ex=1965+G('div_dx',-60)-(ys/H)*270+off
X=np.arange(W)[None,:]
exf=ex[30:30+H]
left_mask=Image.fromarray((X<exf[:,None]).astype(np.uint8)*255)
wv=np.clip(22+noise1d(H+60,40,14)+noise1d(H+60,11,6),6,48)[30:30+H]
paper=cv2.GaussianBlur(((X>=exf[:,None])&(X<(exf+wv)[:,None])).astype(np.uint8)*255,(0,0),1.2)
carr=np.array(Image.composite(bg,right,left_mask)).astype(np.float32)
dist=np.abs(X-exf[:,None]).astype(np.float32)
gl=np.exp(-dist/70.)*np.where(X<exf[:,None],1.0,0.55)
carr[...,0]+=gl*215; carr[...,1]+=gl*62; carr[...,2]+=gl*12
ch=np.exp(-np.clip(exf[:,None]-X,0,None)/9.)*(X<exf[:,None]); carr*=(1-0.55*ch)[...,None]
fib=cv2.GaussianBlur(np.random.uniform(0.82,1,(H,W)).astype(np.float32),(0,0),sigmaX=0.8,sigmaY=3.0)
pa=paper.astype(np.float32)/255.
carr=carr*(1-pa[...,None])+np.stack([250*fib,238*fib,218*fib],-1)*pa[...,None]
hot=np.exp(-np.abs(dist-1)/3.)*0.7
carr[...,0]+=hot*255; carr[...,1]+=hot*120; carr[...,2]+=hot*30
comp=Image.fromarray(np.clip(carr,0,255).astype(np.uint8)).convert('RGBA')
em=Image.new('RGBA',(W,H),(0,0,0,0)); de=ImageDraw.Draw(em)
for _ in range(170):
    y=random.randint(0,H-1); x=int(exf[y]+random.gauss(-60,70)); r=random.choice([2,2,3,3,4,6])
    c=random.choice([(255,190,60),(255,140,30),(255,230,120)])
    de.ellipse((x-r,y-r,x+r,y+r),fill=c+(random.randint(150,255),))
comp.alpha_composite(em.filter(ImageFilter.GaussianBlur(9))); comp.alpha_composite(em.filter(ImageFilter.GaussianBlur(1.2)))
# ---------- creator ----------
ex_=G('extra',None)
if ex_:
    e=Image.open(ex_['png']).convert('RGBA'); eh=ex_['h']; e=e.resize((int(e.width*eh/e.height),eh),Image.LANCZOS)
    ea=np.array(e).astype(np.float32); ea[...,:3]*=ex_.get('bright',1.15); e=Image.fromarray(np.clip(ea,0,255).astype(np.uint8))
    comp.alpha_composite(e,(ex_['x'],ex_['y']))
comp0=comp.copy()
hc=Image.open(cfg['creator']).convert('RGBA'); hh=G('creator_h',1290); hw=int(hc.width*hh/hc.height)
hw=int(hw*G('creator_wscale',1.0)); hc=hc.resize((hw,hh),Image.LANCZOS); hx=W+G('creator_right_over',31)-hw; hy=H-hh
rim=hc.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(20))
rl=Image.new('RGBA',(W,H),(0,0,0,0)); rl.paste(Image.new('RGBA',hc.size,(255,60,20,170)),(hx,hy),rim)
comp.alpha_composite(rl); comp.alpha_composite(hc,(hx,hy))
SHY=G('shoulder_y',860)
WL=((X<(exf+wv)[:,None]).astype(np.float32))*np.clip((np.mgrid[0:H,0:W][0]-SHY)/110.,0,1)
WL=cv2.GaussianBlur(WL,(0,0),3)
comp=Image.fromarray((np.array(comp).astype(np.float32)*(1-WL[...,None])+np.array(comp0).astype(np.float32)*WL[...,None]).astype(np.uint8))
# ---------- grade ----------
arr=np.array(comp.convert('RGB')).astype(np.float32)
vig=np.clip(1-(np.sqrt(((xx-1500)/1900.)**2+((yy-800)/1100.)**2))**2.2*0.55,0.5,1)
tl=np.clip(1-np.sqrt((xx/1500.)**2+(yy/700.)**2),0,1)*0.45
MULT=(vig*(1-tl)*(1-np.clip((yy-1150)/290.,0,1)*0.5)).astype(np.float32)
comp=Image.fromarray(np.clip(arr*MULT[...,None],0,255).astype(np.uint8)).convert('RGBA')
# ---------- text ----------
def fit(t,fn,target):
    sz=60
    while fn(sz+4).getbbox(t)[2]-fn(sz+4).getbbox(t)[0]<target: sz+=4
    return sz
def fitcap(t,fn,target,maxh):
    sz=fit(t,fn,target)
    while fn(sz).getbbox(t)[3]-fn(sz).getbbox(t)[1]>maxh: sz-=4
    return sz
def mask(t,f,x,ytop,target=None):
    b=f.getbbox(t); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    if target and len(t)>1 and (b[2]-b[0])<target-6:
        tr=min(28,(target-(b[2]-b[0]))/(len(t)-1)); cx=x-b[0]
        for ch in t:
            d.text((cx,ytop-b[1]),ch,font=f,fill=255); cx+=f.getlength(ch)+tr
        return m,(b[3]-b[1]),b[2]-b[0]+tr*(len(t)-1)
    d.text((x-b[0],ytop-b[1]),t,font=f,fill=255); return m,(b[3]-b[1]),(b[2]-b[0])
def fillgrad(layer,m,c1,c2,bh,yt):
    g=np.zeros((H,W,3),np.uint8)
    for y in range(H):
        t=min(max((y-yt)/max(1,bh),0),1); g[y,:]=[int(c1[i]*(1-t)+c2[i]*t) for i in range(3)]
    layer.paste(Image.fromarray(g).convert('RGBA'),(0,0),m)
def shadow(layer,m,dx,dy,blur,op):
    sh=Image.new('L',(W,H),0); sh.paste(m,(dx,dy)); sh=sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op))
    layer.paste(Image.new('RGBA',(W,H),(0,0,0,255)),(0,0),sh)
L1,L2=cfg['line1'],cfg['line2']
w1=G('line1_w',2432); w2=G('line2_w',1760)
f1=FONT(fitcap(L1,FONT,w1,G('line1_maxh',255))); f2=FONT(fitcap(L2,FONT,w2,G('line2_maxh',470)))
m1,h1,tw1=mask(L1,f1,64,36,w1); m2,h2,tw2=mask(L2,f2,68,G('line2_y',300))
if G('text_center',0):
    tcx=G('text_center',0)
    for nm in ('m1','m2'):
        mm=globals()[nm]; bb=mm.getbbox(); sh=int(tcx-(bb[0]+bb[2])/2)
        n=Image.new('L',(W,H),0); n.paste(mm,(sh,0)); globals()[nm]=n
# characters
cc=Image.open(cfg['chars_cut']) if G('chars_cut',None) else None
def render(impact,path):
    layer=Image.new('RGBA',(W,H),(0,0,0,0))
    for m,c1,c2,bh,yt in ((m1,(255,255,255),(214,220,232),h1,36),(m2,tuple(impact),tuple(int(v*.85) for v in impact),h2,G('line2_y',300))):
        shadow(layer,m,10,16,18,0.9)
        layer.paste(Image.new('RGBA',(W,H),(18,10,6,255)),(0,0),m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(5)))
        fillgrad(layer,m,c1,c2,bh,yt)
    out=comp.copy(); out.alpha_composite(layer)
    lm=np.array(left_mask).astype(np.float32)/255.
    if cc is not None:
        cg=Image.new('RGBA',(W,H),(0,0,0,0)); cg.paste(cc,(0,OY)); cg=zoomL(cg)
        ga=np.array(cg).astype(np.float32); ga[...,:3]*=1.16; ga[...,3]*=lm
        out.alpha_composite(Image.fromarray(np.clip(ga,0,255).astype(np.uint8)))
    cw=min(hw,W-hx); hg=np.array(hc.crop((0,0,cw,hh))).astype(np.float32); hg[...,:3]*=1.14
    hg[...,3]*=(1-WL[hy:hy+hh,hx:hx+cw]); hl=Image.new('RGBA',(W,H),(0,0,0,0)); hl.paste(Image.fromarray(np.clip(hg,0,255).astype(np.uint8)),(hx,hy)); out.alpha_composite(hl)
    fs=ARCH(70); tb=fs.getbbox(G('stamp','')); SW=max(520,tb[2]-tb[0]+90)
    st=Image.new('RGBA',(SW,150),(0,0,0,0)); ds=ImageDraw.Draw(st)
    ds.rounded_rectangle((10,14,SW+1,155),18,fill=(0,0,0,150)); ds.rounded_rectangle((4,4,SW-5,145),18,outline=(255,255,255,255),width=6,fill=(214,32,26,255))
    ds.text((SW//2-(tb[2]+tb[0])//2,76-(tb[3]+tb[1])//2),G('stamp',''),font=fs,fill=(255,255,255,255))
    sx,sy=G('stamp_xy',[960,1240]); out.alpha_composite(st.rotate(5,expand=True,resample=Image.BICUBIC),(sx,sy))
    if G('corner_dark',0):
        oa=np.array(out).astype(np.float32); yy2,xx2=np.mgrid[0:H,0:W]
        rr=np.clip(((xx2-2000)/560.)*0.6+((yy2-1150)/290.)*0.6,0,1)**1.2*G('corner_dark',0)
        oa[...,:3]*=(1-rr)[...,None]; out=Image.fromarray(np.clip(oa,0,255).astype(np.uint8))
    out.convert('RGB').resize((1280,720),Image.LANCZOS).save(path,quality=92); return out
render(G('impact',[255,226,0]),f'{OD}/{OUT}-A.jpg')
render(G('impact_b',[255,150,8]),f'{OD}/{OUT}-B.jpg')
A=Image.open(f'{OD}/{OUT}-A.jpg'); A.resize((168,94),Image.LANCZOS).resize((672,376),Image.NEAREST).save(f'{OD}/{OUT}-small.png')
# ---------- automatic QA ----------
q=[]; ok=lambda c,t:q.append(('PASS ' if c else 'FAIL ')+t)
ok(A.size==(1280,720),'size 1280x720')
ok(os.path.getsize(f'{OD}/{OUT}-A.jpg')<2e6,'file under 2 MB')
ok(tw1<=W-2*30-64+64 and 64+tw1<=W-30,f'line 1 fits with margin (right edge {64+tw1}px of {W})')
c=np.array(A.convert('L'))[640:720,1130:1280]; ok(c.std()<45,f'timestamp corner calm (std {c.std():.0f})')
ok(len(L1.split())<=3 and len(L2.split())==1,'3 words + 1 impact word')
ok(chars:=cc is not None,'characters keyed (text goes behind them)')
open(f'{OD}/{OUT}-qa.txt','w').write('\n'.join(q)+'\nMANUAL (look at the image): faces/emotions, hands, creator identity + both shoulders, keying edges on magenta, text behind characters, divider, 168x94 readability, vidIQ score 90+.\n')
print('\n'.join(q))
