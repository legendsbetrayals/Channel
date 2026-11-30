import json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
topo=json.load(open('/tmp/package/countries-50m.json'))
sc=topo['transform']['scale']; tr=topo['transform']['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0; pts=[]
    for dx,dy in a: x+=dx;y+=dy; pts.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(pts)
def ring(idx):
    out=[]
    for i in idx:
        p=arcs[i] if i>=0 else arcs[~i][::-1]
        out+=p[1:] if out else p
    return out
countries={}
for g in topo['objects']['countries']['geometries']:
    name=g['properties'].get('name'); polys=[]
    if g['type']=='Polygon': polys=[g['arcs']]
    elif g['type']=='MultiPolygon': polys=g['arcs']
    countries[name]=[[ring(r) for r in p] for p in polys]
F="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def font(sz,w=800):
    f=ImageFont.truetype(F,sz)
    try: f.set_variation_by_axes([w])
    except: pass
    return f
def render(name,lon0,lon1,lat0,lat1,W,H,hi,labels):
    def P(lon,lat): return ((lon-lon0)/(lon1-lon0)*W,(lat1-lat)/(lat1-lat0)*H)
    sea=np.zeros((H,W,3),np.uint8); 
    yy,xx=np.mgrid[0:H,0:W]; r=np.hypot((xx-W/2)/W,(yy-H/2)/H)
    sea[:]=np.stack([8+0*r,18+0*r,30+0*r],-1).astype(np.uint8)
    im=Image.fromarray((sea*(1-0.6*r[...,None])).astype(np.uint8))
    d=ImageDraw.Draw(im)
    # grid
    for lo in range(-180,181,5):
        x,_=P(lo,0); d.line([(x,0),(x,H)],fill=(20,38,56),width=1)
    for la in range(-90,91,5):
        _,y=P(0,la); d.line([(0,y),(W,y)],fill=(20,38,56),width=1)
    glow=Image.new("RGB",(W,H)); gd=ImageDraw.Draw(glow)
    for n,polys in countries.items():
        fill=({"Israel":(30,70,130),"Argentina":(40,80,120),"Egypt":(90,70,40)}.get(n,(150,105,30))) if n in hi else (34,44,56)
        for p in polys:
            for k,rg in enumerate(p):
                pts=[P(*q) for q in rg]
                if len(pts)>2:
                    d.polygon(pts,fill=fill if k==0 else (8,18,30))
                    d.line(pts+[pts[0]],fill=(255,200,90) if n in hi else (70,95,120),width=3 if n in hi else 1)
                    if n in hi: gd.line(pts+[pts[0]],fill=(90,160,255) if n in ("Israel","Argentina") else (255,170,40),width=10)
    glow=glow.filter(ImageFilter.GaussianBlur(14))
    im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(glow),0,255).astype(np.uint8))
    d=ImageDraw.Draw(im)
    for txt,lon,lat,sz in labels:
        x,y=P(lon,lat); f=font(sz,700)
        d.text((x,y),txt,font=f,fill=(200,215,230),anchor="mm")
    im.save(f"gfx/{name}.png")
    return P
if __name__=="__main__":
    # wide: Buenos Aires -> Middle East
    render("map_wide",-80,55,-50,50,3840,2844,{"Argentina","Syria","Israel","Egypt"},
           [("ATLANTIC OCEAN",-30,5,60),("EUROPE",15,48,48),("AFRICA",20,5,60),("SOUTH AMERICA",-62,-12,48)])
    render("map_me",26,44,25.5,38.5,3840,2773,{"Syria","Israel"},
           [("MEDITERRANEAN SEA",30.5,34.2,64),("EGYPT",30,27.5,72),("JORDAN",37.2,31,64),("LEBANON",35.2,34.15,40),("TURKEY",36,37.8,60),("IRAQ",42,33,64)])
