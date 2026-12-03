import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
FD = '/home/claude/mh/fonts/'
GOLD = (217, 178, 106); RED = (196, 32, 38); IVORY = (240, 232, 214)
def F(name, sz, wght=None):
    f = ImageFont.truetype(FD + name, sz)
    if wght:
        try: f.set_variation_by_axes([wght] if name != 'Inter.ttf' else [14, wght])
        except Exception: pass
    return f
def frame(clip, t, grade=True):
    c = cv2.VideoCapture(f'/home/claude/mh/clips/{clip}.mp4'); c.set(1, int(t * 30)); ok, f = c.read()
    f = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(f).convert('RGBA')
def letterbox(im):
    d = ImageDraw.Draw(im); bh = int((H - W / 2.39) / 2); d.rectangle((0, 0, W, bh), fill=(0, 0, 0, 255)); d.rectangle((0, H - bh, W, H), fill=(0, 0, 0, 255)); return im
def shadow_text(im, xy, txt, font, fill, anchor='mm', spacing=0, glow=None, sh=18, track=0):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if track:
        tw = sum(font.getlength(ch) for ch in txt) + track * (len(txt) - 1)
        x = xy[0] - tw / 2 if anchor[0] == 'm' else xy[0]
        for ch in txt: d.text((x, xy[1]), ch, font=font, fill=fill, anchor='l' + anchor[1]); x += font.getlength(ch) + track
    else: d.text(xy, txt, font=font, fill=fill, anchor=anchor)
    s = lay.split()[3].filter(ImageFilter.GaussianBlur(sh)); sl = Image.new('RGBA', im.size, (0, 0, 0, 0)); sl.putalpha(s.point(lambda v: int(v * 0.75)))
    im.alpha_composite(sl)
    if glow:
        g = lay.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(g)
    im.alpha_composite(lay); return im
def vignette(im, k=0.55):
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    a = np.clip((r - 0.25) * 2.2, 0, 1) * k * 255
    v = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a.astype(np.uint8)]), 'RGBA'); im.alpha_composite(v); return im
def running(im, words, key=()):
    f = F('Inter.ttf', 46, 600); x0 = W / 2; y = H - 160
    tw = sum(f.getlength(w + ' ') for w in words); x = x0 - tw / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for w in words:
        d.text((x, y), w, font=f, fill=(*GOLD, 255) if w in key else (255, 255, 255, 255), anchor='lm'); x += f.getlength(w + ' ')
    s = lay.split()[3].filter(ImageFilter.GaussianBlur(10)); sl = Image.new('RGBA', im.size, (0, 0, 0, 0)); sl.putalpha(s.point(lambda v: int(v * 0.85)))
    im.alpha_composite(sl); im.alpha_composite(lay); return im
# 1 hero caption
a = frame('w_grave', 2.0); a = vignette(a, 0.7)
dk = Image.new('RGBA', (W, H), (0, 0, 0, 110)); a.alpha_composite(dk)
shadow_text(a, (1500, 430), 'NORMAN', F('Playfair.ttf', 150, 800), (*IVORY, 255), track=10)
shadow_text(a, (1500, 545), 'DIED AT AGE TWO', F('Inter.ttf', 44, 500), (*RED, 255), track=12)
d = ImageDraw.Draw(a); d.line((1340, 600, 1660, 600), fill=(*GOLD, 200), width=2)
letterbox(a); a.convert('RGB').save('/tmp/ds1.jpg')
# 2 standard caption + running caption
b = frame('x_war1914', 1.0); vignette(b, 0.5)
scr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for k in range(40): sd.ellipse((-200 - k * 6, 230 - k * 3, 1150 + k * 2, 640 + k * 3), fill=(0, 0, 0, 8))
b.alpha_composite(scr.filter(ImageFilter.GaussianBlur(40)))
shadow_text(b, (560, 398), 'AUGUST 1914', F('Inter.ttf', 36, 800), (255, 214, 140, 255), track=16, sh=14)
shadow_text(b, (560, 398), 'AUGUST 1914', F('Inter.ttf', 36, 800), (255, 214, 140, 255), track=16, sh=6)
shadow_text(b, (560, 485), 'WORLD WAR ONE', F('Playfair.ttf', 100, 700), (255, 255, 255, 255), track=6, sh=26)
running(b, ['those', 'countries', 'went', 'to', 'war', 'with', 'each', 'other.'], key=('war',)); letterbox(b); b.convert('RGB').save('/tmp/ds2.jpg')
# 3 character freeze intro
c = frame('x_ladoux', 1.5); g = np.asarray(c.convert('L')); c = Image.fromarray(np.dstack([g, g, g])).convert('RGBA')
c = Image.blend(c, frame('x_ladoux', 1.5), 0.18); vignette(c, 0.8)
d = ImageDraw.Draw(c); d.line((140, 600, 140, 905), fill=(*GOLD, 255), width=4)
shadow_text(c, (175, 640), 'CAPTAIN GEORGES', F('Inter.ttf', 34, 600), (*GOLD, 255), anchor='ls', track=10)
shadow_text(c, (172, 775), 'LADOUX', F('Playfair.ttf', 130, 800), (*IVORY, 255), anchor='ls', track=6)
shadow_text(c, (175, 835), 'HEAD OF FRENCH COUNTER-ESPIONAGE', F('Inter.ttf', 28, 500), (220, 220, 220, 255), anchor='ls', track=6)
shadow_text(c, (175, 895), '“The man who built the case against her.”', F('Cormorant.ttf', 40, 500), (235, 220, 190, 255), anchor='ls')
letterbox(c); c.convert('RGB').save('/tmp/ds3.jpg')
# 4 chapter card with progress
dd = frame('x_hague', 1.5).filter(ImageFilter.GaussianBlur(6)); dk = Image.new('RGBA', (W, H), (0, 0, 0, 175)); dd.alpha_composite(dk); vignette(dd, 0.8)
shadow_text(dd, (W / 2, 380), 'CHAPTER  V', F('Cinzel.ttf', 40, 600), (*GOLD, 255), track=16)
shadow_text(dd, (W / 2, 505), 'Agent H-21', F('Playfair.ttf', 150, 700), (*IVORY, 255))
shadow_text(dd, (W / 2, 640), 'THE HAGUE  ·  1916', F('Inter.ttf', 30, 500), (200, 200, 200, 255), track=12)
d = ImageDraw.Draw(dd); x0 = W / 2 - 270
for k in range(10):
    x = x0 + k * 60; col = (*GOLD, 255) if k < 5 else (120, 120, 120, 255)
    d.ellipse((x - 6, 720 - 6, x + 6, 720 + 6), fill=col if k <= 4 else None, outline=col, width=2)
    if k < 9: d.line((x + 10, 720, x + 50, 720), fill=(*GOLD, 200) if k < 4 else (90, 90, 90, 255), width=2)
d.line((W / 2 - 120, 425, W / 2 + 120, 425), fill=(*GOLD, 160), width=1)
dd.convert('RGB').save('/tmp/ds4.jpg')
# 5 myth / fact
e = frame('x_kiss', 2.0); vignette(e, 0.6); dk = Image.new('RGBA', (W, H), (0, 0, 0, 90)); e.alpha_composite(dk)
st = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle((20, 40, 560, 240), 14, outline=(*RED, 255), width=10)
sd.text((290, 142), 'MYTH', font=F('Oswald.ttf', 150, 700), fill=(*RED, 255), anchor='mm')
noise = (np.random.RandomState(1).rand(300, 900) > 0.18).astype(np.uint8) * 255
al = np.minimum(np.asarray(st.split()[3]), noise); st.putalpha(Image.fromarray(al))
st = st.rotate(-8, resample=Image.BICUBIC, expand=True); e.alpha_composite(st, (1180, 300))
shadow_text(e, (1400, 640), 'She blew a kiss to the firing squad', F('Cormorant.ttf', 48, 600), (*IVORY, 255))
d = ImageDraw.Draw(e); d.line((1130, 640, 1670, 640), fill=(*RED, 230), width=4)
shadow_text(e, (1400, 720), 'FACT  ·  NO RELIABLE WITNESS RECORDS IT', F('Inter.ttf', 26, 600), (*GOLD, 255), track=6)
letterbox(e); e.convert('RGB').save('/tmp/ds5.jpg')
# 6 split screen
L = frame('x_consul', 1.5); R = frame('x_ladoux_meet', 1.5)
s = Image.new('RGBA', (W, H), (0, 0, 0, 255))
s.alpha_composite(L.crop((W // 4, 0, W // 4 + W // 2, H)), (0, 0)); s.alpha_composite(R.crop((W // 4, 0, W // 4 + W // 2, H)), (W // 2, 0))
d = ImageDraw.Draw(s); d.line((W / 2, 140, W / 2, H - 140), fill=(*GOLD, 255), width=3)
vignette(s, 0.4)
gr = np.zeros((H, W, 4), np.uint8); a_ = np.clip((np.arange(H) - 560) / 300, 0, 1) * 215; gr[..., 3] = a_[:, None].astype(np.uint8); s.alpha_composite(Image.fromarray(gr, 'RGBA'))
shadow_text(s, (W / 4, 780), 'FOR GERMANY', F('Playfair.ttf', 72, 700), (*IVORY, 255), track=4)
shadow_text(s, (W / 4, 845), 'AGENT H-21  ·  20,000 FRANCS', F('Inter.ttf', 28, 600), (*GOLD, 255), track=8)
shadow_text(s, (3 * W / 4, 780), 'FOR FRANCE', F('Playfair.ttf', 72, 700), (*IVORY, 255), track=4)
shadow_text(s, (3 * W / 4, 845), 'LADOUX  ·  ASKED 1,000,000 FRANCS', F('Inter.ttf', 28, 600), (*GOLD, 255), track=8)
letterbox(s); s.convert('RGB').save('/tmp/ds6.jpg')
imgs = [cv2.resize(cv2.imread(f'/tmp/ds{i}.jpg'), (960, 540)) for i in range(1, 7)]
cv2.imwrite('/tmp/design_sheet.jpg', np.vstack([np.hstack(imgs[i:i + 2]) for i in range(0, 6, 2)]))
