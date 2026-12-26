import cv2,numpy as np,sys
from PIL import Image,ImageFilter
P='/home/claude/v47/st/up/.px2/'
def build(tag,joan):
    bg=cv2.imread(P+'128_bg.jpg');bg=cv2.resize(bg,(2560,1440));bg=cv2.GaussianBlur(bg,(0,0),7);bg=(bg*.42).astype(np.uint8)
    C=Image.fromarray(bg[...,::-1]).convert('RGBA');L=Image.new('RGBA',C.size,(0,0,0,0))
    for f,h,x,y,g,cb in (('king.png',930,930,60,1.35,.8),joan):
        im=Image.open(f).convert('RGBA');im=im.crop(im.split()[3].point(lambda v:255*(v>40)).getbbox());im=im.crop((0,0,im.width,int(im.height*cb)))
        im=im.resize((int(im.width*h/im.height),h),1);a=np.array(im);a[...,:3]=np.clip(a[...,:3]*float(g),0,255);im=Image.fromarray(a)
        rim=Image.new('RGBA',im.size,(255,90,30,150));al=im.split()[3].filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(14));rl=Image.new('RGBA',C.size,(0,0,0,0));rl.paste(rim,(x,y),al.point(lambda v:v//2));C.alpha_composite(rl)
        t=Image.new('RGBA',C.size,(0,0,0,0));t.paste(im,(x,y));C.alpha_composite(t);L.alpha_composite(t);print(f,im.size)
    C.convert('RGB').save(f'sc{tag}.jpg',quality=95);L.resize((2048,1152),1).save(f'chars_s{tag}.png',compress_level=1)
build('A',(P+'070_fg.png',1060,-20,10,1.6,1));build('C',(P+'082_fg.png',1060,-60,10,1.3,1))
