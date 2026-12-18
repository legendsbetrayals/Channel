"""Rebuild the creator side of a finished L&B v5/v6 thumbnail with a new creator cutout, following the template exactly.
usage: python3 rebuild.py cfg.json
cfg: thumb, me (RGBA cutout), out, line1, line2, font, impact, div_dx(-60), shoulder_y(860), creator_h(1290),
     creator_right_over(31), seed(7), line2_y(300), line1_w, line2_w, me_dx(0)"""
import sys, json, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rembg import new_session, remove
C = json.load(open(sys.argv[1])); G = lambda k, d: C.get(k, d)
W, H = 2560, 1440
random.seed(G('seed', 7)); np.random.seed(G('seed', 7))
T = cv2.cvtColor(cv2.resize(cv2.imread(C['thumb']), (W, H), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB)
X = np.arange(W)[None, :]; yy, xx = np.mgrid[0:H, 0:W]
# ---- the template's divider, same seed => same tear
def noise1d(n, wl, amp):
    k = n // wl + 3; v = np.random.uniform(-1, 1, k); return np.interp(np.arange(n) / wl, np.arange(k), v) * amp
ys = np.arange(-30, H + 30); n = len(ys)
off = sum(noise1d(n, wl, am) for wl, am in ((520, 60), (210, 34), (90, 18), (38, 10), (14, 5)))
ex = 1965 + G('div_dx', -60) - (ys / H) * 270 + off; exf = ex[30:30 + H]
wv = np.clip(22 + noise1d(H + 60, 40, 14) + noise1d(H + 60, 11, 6), 6, 48)[30:30 + H]
LEFT = X < exf[:, None]
# ---- old creator mask (to clear what of him sits left of the divider)
r = remove(Image.fromarray(T[:, 1450:]), session=new_session('u2net_human_seg'), only_mask=True)
m = np.zeros((H, W), np.uint8); m[:, 1450:] = np.array(r)
nl, lab, st, _ = cv2.connectedComponentsWithStats((m > 100).astype(np.uint8))
keep = [i for i in range(1, nl) if st[i, 0] + st[i, 2] >= W - 5 and st[i, 4] > 20000]
old = cv2.dilate(np.isin(lab, keep).astype(np.uint8) * 255, np.ones((21, 21), np.uint8))
clr = ((old > 0) & LEFT).astype(np.uint8) * 255                      # his leftovers on the story side
sm = cv2.inpaint(cv2.resize(T, (W // 2, H // 2)), cv2.resize(clr, (W // 2, H // 2)), 9, cv2.INPAINT_TELEA)
ip = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (W, H)); a = (cv2.GaussianBlur(clr, (0, 0), 3) / 255.)[..., None]
left = (T * (1 - a) + ip * a).astype(np.float32)
# ---- right background exactly as the template
rb = np.zeros((H, W, 3), np.float32)
glow = np.clip(1 - np.sqrt(((xx - 2250) / 700.) ** 2 + ((yy - 800) / 900.) ** 2), 0, 1) ** 1.6
rb[..., 0] = 14 + 90 * glow; rb[..., 1] = 10 + 32 * glow; rb[..., 2] = 12 + 28 * glow
carr = np.where(LEFT[..., None], left, rb)
dist = np.abs(X - exf[:, None]).astype(np.float32)
gl = np.exp(-dist / 70.) * np.where(LEFT, 0.0, 0.55)                  # left side already carries its glow
carr[..., 0] += gl * 215; carr[..., 1] += gl * 62; carr[..., 2] += gl * 12
paper = cv2.GaussianBlur(((X >= exf[:, None]) & (X < (exf + wv)[:, None])).astype(np.uint8) * 255, (0, 0), 1.2)
fib = cv2.GaussianBlur(np.random.uniform(0.82, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=0.8, sigmaY=3.0)
pa = paper.astype(np.float32) / 255.
carr = carr * (1 - pa[..., None]) + np.stack([250 * fib, 238 * fib, 218 * fib], -1) * pa[..., None]
hot = np.exp(-np.abs(dist - 1) / 3.) * 0.7 * (~LEFT)
carr[..., 0] += hot * 255; carr[..., 1] += hot * 120; carr[..., 2] += hot * 30
comp = Image.fromarray(np.clip(carr, 0, 255).astype(np.uint8)).convert('RGBA')
em = Image.new('RGBA', (W, H), (0, 0, 0, 0)); de = ImageDraw.Draw(em)
for _ in range(170):
    y = random.randint(0, H - 1); x = int(exf[y] + random.gauss(-60, 70)); rr = random.choice([2, 2, 3, 3, 4, 6])
    c = random.choice([(255, 190, 60), (255, 140, 30), (255, 230, 120)])
    if x >= exf[y]: de.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (random.randint(150, 255),))
comp.alpha_composite(em.filter(ImageFilter.GaussianBlur(9))); comp.alpha_composite(em.filter(ImageFilter.GaussianBlur(1.2)))
comp0 = comp.copy()
# ---- creator: crop to his outline, scale to creator_h, right-aligned, bottom-aligned (template)
hc = Image.open(C['me']).convert('RGBA'); hc = hc.crop(hc.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox())
hc = hc.crop((0, 0, hc.width, int(hc.height * G('crop_h', 1.0))))
hh = G('creator_h', 1290); hw = int(hc.width * hh / hc.height); hc = hc.resize((hw, hh), Image.LANCZOS)
hx = W + G('creator_right_over', 31) - hw + G('me_dx', 0); hy = H - hh
rim = hc.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(20))
rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rl.paste(Image.new('RGBA', hc.size, (255, 60, 20, 170)), (hx, hy), rim)
RIGHT = cv2.GaussianBlur(((X >= (exf + wv + 6)[:, None]).astype(np.float32)), (0, 0), 1.2)
def clipR(img):
    a_ = np.array(img).astype(np.float32); a_[..., 3] *= RIGHT; return Image.fromarray(a_.astype(np.uint8))
hcl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hcl.paste(hc, (hx, hy))
comp.alpha_composite(clipR(rl)); comp.alpha_composite(clipR(hcl))
SHY = G('shoulder_y', 860)
WL = np.zeros((H, W), np.float32)
comp = Image.fromarray((np.array(comp).astype(np.float32) * (1 - WL[..., None]) + np.array(comp0).astype(np.float32) * WL[..., None]).astype(np.uint8))
# ---- grade (template MULT) only on the new pixels; the story side keeps its finished grade
arr = np.array(comp.convert('RGB')).astype(np.float32)
vig = np.clip(1 - (np.sqrt(((xx - 1500) / 1900.) ** 2 + ((yy - 800) / 1100.) ** 2)) ** 2.2 * 0.55, 0.5, 1)
MULT = (vig * (1 - np.clip((yy - 1150) / 290., 0, 1) * 0.5)).astype(np.float32)
new = (~LEFT) | (clr > 0)
arr = np.where(new[..., None], arr * MULT[..., None], arr)
comp = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
# ---- text (template), drawn only where pixels are new
FON = {'anton': '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', 'cinzel': '/home/claude/fonts/cinzel.ttf', 'montserrat': '/home/claude/fonts/Montserrat%5Bwght%5D.ttf'}
def FN(sz):
    f = ImageFont.truetype(FON[G('font', 'anton')], sz)
    if G('font', 'anton') in ('cinzel', 'montserrat'):
        try: f.set_variation_by_axes([900])
        except Exception: pass
    return f
def fit(t, target):
    sz = 60
    while FN(sz + 4).getbbox(t)[2] - FN(sz + 4).getbbox(t)[0] < target: sz += 4
    return sz
def fitcap(t, target, maxh):
    sz = fit(t, target)
    while FN(sz).getbbox(t)[3] - FN(sz).getbbox(t)[1] > maxh: sz -= 4
    return sz
def tmask(t, f, x, ytop, target=None):
    b = f.getbbox(t); mm = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mm)
    if target and len(t) > 1 and (b[2] - b[0]) < target - 6:
        tr = min(28, (target - (b[2] - b[0])) / (len(t) - 1)); cx = x - b[0]
        for ch in t: d.text((cx, ytop - b[1]), ch, font=f, fill=255); cx += f.getlength(ch) + tr
        return mm, b[3] - b[1]
    d.text((x - b[0], ytop - b[1]), t, font=f, fill=255); return mm, b[3] - b[1]
L1, L2 = C['line1'], C['line2']; y2 = G('line2_y', 300); w1 = G('line1_w', 2432); w2 = G('line2_w', 1760)
m1, h1 = tmask(L1, FN(fitcap(L1, w1, G('line1_maxh', 255))), 64, 36, w1)
m2, h2 = tmask(L2, FN(fitcap(L2, w2, G('line2_maxh', 470))), 68, y2)
imp = tuple(G('impact', [255, 226, 0]))
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for mm, c1, c2, bh, yt in ((m1, (255, 255, 255), (214, 220, 232), h1, 36), (m2, imp, tuple(int(v * .85) for v in imp), h2, y2)):
    sh = Image.new('L', (W, H), 0); sh.paste(mm, (10, 16)); sh = sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .9))
    lay.paste(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0), sh)
    lay.paste(Image.new('RGBA', (W, H), (18, 10, 6, 255)), (0, 0), mm.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(5)))
    g = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        t = min(max((y - yt) / max(1, bh), 0), 1); g[y, :] = [int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)]
    lay.paste(Image.fromarray(g).convert('RGBA'), (0, 0), mm)
la = np.array(lay).astype(np.float32); nm = cv2.GaussianBlur(new.astype(np.float32), (0, 0), 1.5)
la[..., 3] *= nm
out = comp.copy(); out.alpha_composite(Image.fromarray(np.clip(la, 0, 255).astype(np.uint8)))
# ---- creator re-pasted over the text (template), brightened, tucked under the divider below the shoulders
cw = min(hw, W - hx); hg = np.array(hc.crop((0, 0, cw, hh))).astype(np.float32); hg[..., :3] *= G('creator_bright', 1.10)
hg[..., 3] *= RIGHT[hy:hy + hh, hx:hx + cw]
hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hl.paste(Image.fromarray(np.clip(hg, 0, 255).astype(np.uint8)), (hx, hy)); out.alpha_composite(hl)
# ---- brush underline under the impact word, tucked behind the story characters
if G('underline', True):
    bb = m2.getbbox(); ux0, ux1 = bb[0] - 10, bb[2] + 18; uy = bb[3] + G('ul_gap', 14); th_ = G('ul_h', 72)
    ul = Image.new('L', (W, H), 0); du = ImageDraw.Draw(ul); rnd = np.random.RandomState(3)
    top = [(x, uy + (x - ux0) * -0.012 + rnd.uniform(-3, 3)) for x in range(int(ux0), int(ux1) + 1, 24)]
    bot = [(x, uy + th_ - (x - ux0) / (ux1 - ux0) * th_ * 0.45 + (x - ux0) * -0.012 + rnd.uniform(-4, 4)) for x in range(int(ux1), int(ux0) - 1, -24)]
    sty = G('ul_style', 'brush')
    if sty == 'brush': du.polygon(top + bot, fill=255)
    elif sty == 'double':
        for k, t2 in ((0, th_ * .42), (th_ * .62, th_ * .3)):
            du.polygon([(x, y + k) for x, y in top] + [(ux1, uy + k + t2), (ux0, uy + k + t2)], fill=255)
    elif sty == 'swoosh':
        xs = np.linspace(ux0, ux1, 120); tt_ = (xs - ux0) / (ux1 - ux0)
        yc = uy + th_ * .5 + np.sin(tt_ * np.pi) * th_ * .35 - tt_ * th_ * .6; hw = th_ * .5 * np.sin(np.clip(tt_, .02, .98) * np.pi) ** .6
        du.polygon(list(zip(xs, yc - hw)) + list(zip(xs[::-1], (yc + hw)[::-1])), fill=255)
    elif sty == 'scribble':
        for k in range(3):
            pts = [(x, uy + k * th_ * .3 + rnd.uniform(-6, 6) + (8 if (i % 2) else -8)) for i, x in enumerate(range(int(ux0) + k * 20, int(ux1) - k * 30, 40))]
            du.line(pts, fill=255, width=int(th_ * .28), joint='curve')
    elif sty == 'tape':
        du.polygon([(ux0, uy - 4), (ux1, uy + 4), (ux1 - 14, uy + th_ * .5), (ux1, uy + th_ + 6), (ux0 + 10, uy + th_ - 2), (ux0 - 8, uy + th_ * .5)], fill=255)
    ul = ul.filter(ImageFilter.GaussianBlur(1.4))
    uc = tuple(G('ul_color', [255, 59, 31] if imp[1] > 180 else [255, 226, 0]))
    sha = Image.new('L', (W, H), 0); sha.paste(ul, (8, 12)); sha = sha.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .8))
    ua = np.array(ul).astype(np.float32) / 255.; sa = np.array(sha).astype(np.float32) / 255.
    # story characters in front: person/object mask on the story side
    xr = int(exf.max()); crop = Image.fromarray(T[:, :xr])
    c1 = np.array(remove(crop, session=new_session('u2net'), only_mask=True)).astype(np.float32)
    c2 = np.array(remove(crop, session=new_session('u2net_human_seg'), only_mask=True)).astype(np.float32)
    cm = np.zeros((H, W), np.float32); cm[:, :xr] = (c2 if G('ul_mask', 'both') == 'human' else np.maximum(c1, c2)) / 255.
    cm = np.where(np.arange(H)[:, None] < G('ul_hatline', 0), 0, cm)
    cm = cv2.GaussianBlur(np.clip(cm * 2.5, 0, 1), (0, 0), 1.5) * LEFT
    keepT = (1 - cm); ua *= keepT; sa *= keepT; ua *= (np.array(Image.fromarray((X < exf[:, None] - 4).astype(np.uint8) * 255)) / 255.)
    sa *= (X < exf[:, None] - 4)
    oa = np.array(out.convert('RGB')).astype(np.float32)
    oa = oa * (1 - sa[..., None]) ; oa = oa * (1 - ua[..., None]) + np.array(uc, np.float32) * ua[..., None]
    # thin dark edge like the letters
    ed = cv2.dilate((ua > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32) - (ua > 0.5)
    out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)).convert('RGBA')
# ---- hooks
oa = np.array(out.convert('RGB')).astype(np.float32)
txt = cv2.dilate(((np.array(m1) > 0) | (np.array(m2) > 0)).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
if G('bg_dark', 0) and 'cm' in dir():   # darker background so characters and text stand out
    kb = G('keep_box', None)
    keep_ = np.clip(cv2.GaussianBlur(np.maximum(np.maximum(cm, txt.astype(np.float32)), (ua > 0.05).astype(np.float32) if 'ua' in dir() else 0), (0, 0), 6) * 1.3, 0, 1)
    if kb: keep_[kb[1]:kb[3], kb[0]:kb[2]] = 1
    dk = (1 - G('bg_dark', 0) * (1 - keep_)) ; dk = np.where(LEFT, dk, 1.0)
    oa = oa * dk[..., None]
if G('hook_cool', True):   # 4: cool story side vs warm creator side
    lum = oa.mean(2, keepdims=True) / 255.; wgt = (LEFT & ~txt)[..., None] * np.clip(1 - lum * 1.6, 0, 1) * 0.35
    oa = oa * (1 - wgt) + (oa * np.array([0.78, 0.92, 1.25])) * wgt
fd = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (W, H), 0.6, 0.3, 20)
_, faces = fd.detect(cv2.cvtColor(np.clip(oa, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
sf = sorted([f for f in (faces if faces is not None else []) if f[0] + f[2] < exf.min()], key=lambda f: f[0])
lay2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
glw = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glw)
if G('hook_spot', None) is not None and len(sf) > G('hook_spot', 0):   # spotlight: lit face, darker surroundings, red glow behind the head
    fx, fy, fw, fh = sf[G('hook_spot', 0)][:4]; cx, cy = fx + fw / 2, fy + fh * 0.45
    d_ = np.sqrt(((xx - cx) / (fw * 1.25)) ** 2 + ((yy - cy) / (fh * 1.15)) ** 2).astype(np.float32)
    lit = np.clip(1.3 - d_, 0, 1) ** 1.5                                    # 1 on the face, 0 far away
    head = cm * (d_ < 2.2)                                                  # the character near this face
    halo = np.clip(cv2.GaussianBlur(cv2.dilate(head, np.ones((25, 25), np.uint8)), (0, 0), 14) - head, 0, 1) * np.clip(1.7 - d_, 0, 1)
    oa = oa * (1 - 0.25 * (1 - lit) * LEFT * (1 - txt))[..., None]           # darker around
    sh_ = cv2.GaussianBlur(oa, (0, 0), 2); oa = np.where((lit * head > 0.2)[..., None], np.clip(oa * 1.12 + (oa - sh_) * 0.8, 0, 255), oa)
    oa = oa + halo[..., None] * np.array([230, 50, 25], np.float32) * 0.45
if G('hook_ring', None) is not None and len(sf) > G('hook_ring', 0):   # 1: focus ring on the key face
    fx, fy, fw, fh = sf[G('hook_ring', 0)][:4]; cx, cy = fx + fw / 2, fy + fh * 0.42; r = max(fw, fh) * G('ring_r', 0.62)
    for wdt, al_ in ((26, 90), (12, 255)):
        (dg if wdt > 20 else d2).ellipse((cx - r * 1.08, cy - r * 0.62, cx + r * 1.08, cy + r * 0.62), outline=(255, 40, 30, al_), width=wdt)
if G('hook_arrow', None):   # 2: one red arrow from the impact word to the prop
    (ax0, ay0), (ax1, ay1) = G('hook_arrow', None)
    pts = [(ax0 + (ax1 - ax0) * t + G('arrow_bow', 25) * np.sin(np.pi * t), ay0 + (ay1 - ay0) * t) for t in np.linspace(0, 1, 30)]
    for wdt, col, tgt in ((34, (0, 0, 0, 150), dg), (18, (255, 40, 30, 255), d2)):
        tgt.line(pts, fill=col, width=wdt, joint='curve')
    ang = np.arctan2(pts[-1][1] - pts[-4][1], pts[-1][0] - pts[-4][0]); L_ = 52
    tri = [(ax1 + 10 * np.cos(ang), ay1 + 10 * np.sin(ang)), (ax1 - L_ * np.cos(ang - 0.5), ay1 - L_ * np.sin(ang - 0.5)), (ax1 - L_ * np.cos(ang + 0.5), ay1 - L_ * np.sin(ang + 0.5))]
    d2.polygon(tri, fill=(255, 40, 30, 255))
glw = glw.filter(ImageFilter.GaussianBlur(10))
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)).convert('RGBA'); out.alpha_composite(glw); out.alpha_composite(lay2)
if G('hook_sticker', None):   # 3: question sticker
    txt_, (sx, sy) = G('hook_sticker', None), G('sticker_xy', [1100, 560])
    fsz = ImageFont.truetype(FON['anton'], G('sticker_size', 56)); tb = fsz.getbbox(txt_); SW, SH = tb[2] - tb[0] + 56, int(G('sticker_size', 56) * 1.6)
    stk = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); ds = ImageDraw.Draw(stk)
    ds.rounded_rectangle((0, 0, SW - 1, SH - 1), 16, fill=(250, 238, 210, 255), outline=(20, 12, 8, 255), width=6)
    ds.text((28 - tb[0], SH // 2 - (tb[1] + tb[3]) // 2), txt_, font=fsz, fill=(200, 25, 20, 255))
    stk = stk.rotate(-4, expand=True, resample=Image.BICUBIC)
    shd = Image.new('RGBA', stk.size, (0, 0, 0, 0)); shd.putalpha(stk.split()[3].point(lambda v: int(v * .6)))
    out.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10)), (sx + 8, sy + 12)); out.alpha_composite(stk, (sx, sy))
print('faces on story side', [(int(f[0]), int(f[1]), int(f[2])) for f in sf])
o = out.convert('RGB'); o.save(C['out'].replace('.jpg', '_2k.png'))
o.resize((1280, 720), Image.LANCZOS).save(C['out'], quality=92)
o.resize((1280, 720), Image.LANCZOS).resize((168, 94), Image.LANCZOS).resize((672, 376), Image.NEAREST).save(C['out'].replace('.jpg', '_small.png'))
print('ok', C['out'])
