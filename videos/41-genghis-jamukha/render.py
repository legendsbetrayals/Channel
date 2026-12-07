import json, math, subprocess, sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/edit')
from keyer import key

W, H, FPS = 1920, 1080, 30
BAR = 132
TL = json.load(open('tl.json')); DUR = TL['dur']; WORDS = TL['words']
FD = '/usr/share/fonts/truetype/google-fonts/ofl/'
MONT = FD + 'montserrat/Montserrat[wght].ttf'
BEBAS = '/home/claude/mh/fonts/Bebas.ttf'; CINZ = '/home/claude/mh/fonts/Cinzel.ttf'
SERIF = [FD + 'cardo/' + f for f in os.listdir(FD + 'cardo') if 'Bold' in f] or [FD + 'cardo/' + os.listdir(FD + 'cardo')[0]]
SERIF = SERIF[0]
MONO = [FD + 'anonymouspro/' + f for f in os.listdir(FD + 'anonymouspro') if f.endswith('.ttf') and 'Bold' in f and 'Italic' not in f][0]
def font(sz, w=900, path=MONT):
    f = ImageFont.truetype(path, sz)
    if path == MONT:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    if path == CINZ:
        try: f.set_variation_by_name('Bold')
        except Exception: pass
    return f
def cl(x): return min(max(x, 0.0), 1.0)
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def eback(x):
    x = cl(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- sources ----------------
IMC = {}
def img(name):
    if name not in IMC:
        p = name if os.path.exists(name) else f'img/{name}.jpg'
        a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        s = 2400 / a.shape[1]
        a = cv2.resize(a, (2400, int(a.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(a, (0, 0), 1.6); a = cv2.addWeighted(a, 1.45, bl, -0.45, 0)
        IMC[name] = a
    return IMC[name]
def cover(a, z, cx, cy):
    """crop a to 16:9 with zoom z (1=cover), centre fraction cx,cy -> W x H"""
    h, w = a.shape[:2]
    s = max(W / w, H / h) * z
    cw, ch = W / s, H / s
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
VC = {}
def vframes(name):
    if name not in VC and len(VC) >= 2:
        VC.pop(next(iter(VC)))
    if name not in VC:
        cap = cv2.VideoCapture(f'clips/{name}.mp4'); fr = []
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        while True:
            ok, f = cap.read()
            if not ok: break
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            if f.shape[1] != 1920: f = cv2.resize(f, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
            bl = cv2.GaussianBlur(f, (0, 0), 1.0); f = cv2.addWeighted(f, 1.25, bl, -0.25, 0)
            fr.append(f)
        VC[name] = (fr, fps)
    return VC[name]
def vat(name, ct):
    fr, fps = vframes(name); i = ct * fps
    i0 = int(min(max(i, 0), len(fr) - 1)); i1 = min(i0 + 1, len(fr) - 1); a = i - int(i)
    if a < 0.05 or i0 == i1: return fr[i0]
    return cv2.addWeighted(fr[i0], 1 - a, fr[i1], a, 0)

# ---------------- grade ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.25).clip(0.72, 1)[..., None]
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 5.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grade(f, i, warm=0.0):
    x = f.astype(np.float32) / 255
    lum = x.mean(-1, keepdims=True)
    # teal shadows / amber highlights
    sh = (1 - lum) ** 2; hi = lum ** 2
    x = x + sh * np.array([-0.035, 0.012, 0.045]) + hi * np.array([0.05 + warm, 0.018, -0.03])
    x = (x - 0.5) * 1.07 + 0.5                      # contrast
    m = x.mean(-1, keepdims=True); x = m + (x - m) * 1.12   # saturation
    x = np.clip(x, 0, 1) ** 0.98
    x = x * VIG
    g = cv2.resize(GRAIN[i % 6], (W, H))[..., None] / 255
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
def letterbox(f, amt=1.0):
    b = int(BAR * amt)
    if b > 0: f[:b] = 0; f[H - b:] = 0
    return f

# ---------------- text ----------------
def text_img(lines, size, fill, weight=900, path=MONT, stroke=0, sc=(0, 0, 0), spacing=1.05, track=0):
    f = font(size, weight, path)
    dims = [f.getbbox(l) for l in lines]
    tw = max(d[2] - d[0] for d in dims) + 40 + track * 20
    lh = int(size * spacing); th = lh * len(lines) + 40
    im = Image.new('RGBA', (tw + stroke * 2, th + stroke * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        w = f.getbbox(l)[2]
        d.text(((tw - w) / 2 + stroke, 20 + k * lh + stroke), l, font=f, fill=fill[k] if isinstance(fill, list) else fill,
               stroke_width=stroke, stroke_fill=sc)
    return im
def paste(fr, im, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return fr
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255 * alpha
    x0 = int(cx - im.width / 2); y0 = int(cy - im.height / 2)
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + im.width, W), min(y0 + im.height, H)
    if xb <= xa or yb <= ya: return fr
    sub = fr[ya:yb, xa:xb].astype(np.float32); A = al[ya - y0:yb - y0, xa - x0:xb - x0]
    sub = sub * (1 - A) + a[ya - y0:yb - y0, xa - x0:xb - x0, :3] * A
    fr[ya:yb, xa:xb] = sub.astype(np.uint8); return fr
def shadowed(im, r=14, op=200):
    a = np.asarray(im)[..., 3]
    sh = Image.fromarray(a).filter(ImageFilter.GaussianBlur(r))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.putalpha(sh.point(lambda v: min(255, v * op // 255)))
    out.alpha_composite(im); return out

# running captions: 2-4 word chunks in bottom bar
KEYC = {'dangerous': (235, 40, 50), 'spy': (235, 40, 50), 'deaths': (235, 40, 50), 'fired.': (235, 40, 50), 'blindfold,': (235, 40, 50),
        'rifles.': (235, 40, 50), 'soldiers.': (235, 40, 50), 'blame?': (235, 40, 50), 'sword,': (235, 40, 50),
        'famous': (255, 196, 60), 'dancer': (255, 196, 60), 'Kings': (255, 196, 60), 'generals': (255, 196, 60), 'Europe.': (255, 196, 60),
        'secret': (60, 220, 255), 'files,': (60, 220, 255), 'radio': (60, 220, 255), 'message': (60, 220, 255), 'century': (60, 220, 255),
        'German': (255, 196, 60), 'French': (60, 220, 255), 'trial': (235, 40, 50), 'evidence': (235, 40, 50), 'grief.': (60, 220, 255),
        'Mata': (255, 196, 60), 'Hari.': (255, 196, 60), 'Hari': (255, 196, 60), '1917,': (255, 196, 60), '50,000': (235, 40, 50)}
KEEPT = ['world war one', 'first world war', 'world war', 'musée guimet', 'mata hari', 'rudolf macleod', 'the hague', 'monte carlo',
 'georges ladoux', 'arnold kalle', 'andré mornet', 'karl kroemer', 'vadim maslov', 'édouard clunet', 'dutch east indies', 'east indies',
 'eiffel tower', 'eye of the day', 'agent h-21', '20,000 francs', 'million francs', '1 million', 'young russian', 'double agent', 'firing squad']
def _norm(x): return x.lower().strip('.,?!:;"\'')
def _joined(a, b):
    for p in KEEPT:
        ws = p.split()
        for i in range(len(ws) - 1):
            if _norm(a) == ws[i] and _norm(b) == ws[i + 1]: return True
    return False
def chunks():
    out = []; cur = []
    for w in WORDS:
        brk = cur and (len(cur) >= 4 or w[0] - cur[-1][1] > 0.45 or cur[-1][2][-1] in '.,?!')
        if brk and _joined(cur[-1][2], w[2]) and len(cur) < 6 and cur[-1][2][-1] not in '.?!': brk = False
        if brk and len(cur) == 1 and _joined(cur[-1][2], w[2]): brk = False
        MON = ('january','february','march','april','may','june','july','august','september','october','november','december')
        if brk and len(cur) < 6 and (_norm(cur[-1][2]) in MON or (_norm(cur[-1][2]).isdigit() and len(cur) >= 1 and _norm(cur[-2][2] if len(cur) > 1 else '') in MON) or (_norm(w[2]).isdigit() and len(_norm(w[2])) == 4 and cur[-1][2].endswith(','))): brk = False
        if brk:
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    m = []   # merge 1-word fragments into the following phrase (no lonely 'BECAUSE,')
    for ck in out:
        if m and len(m[-1]) == 1 and ck[0][0] - m[-1][-1][1] < 0.5 and len(ck) < 5: m[-1] = m[-1] + ck
        else: m.append(ck)
    m2 = []
    for ck in m:   # a lonely last word joins the phrase before it
        if m2 and len(ck) == 1 and ck[0][0] - m2[-1][-1][1] < 0.5 and len(m2[-1]) <= 5: m2[-1] = m2[-1] + ck
        else: m2.append(ck)
    out = m2
    res = []
    for k, c in enumerate(out):
        t1 = out[k + 1][0][0] if k + 1 < len(out) else c[-1][1] + 0.6
        res.append((c[0][0], min(t1, c[-1][1] + 0.7), c))
    return res
CH = chunks(); CAPC = {}
HIDE = []  # (t0,t1) where running caption hidden
def cap_img(c, t):
    key_ = (id(c), sum(1 for w in c if w[0] <= t))
    if key_ in CAPC: return CAPC[key_]
    f = font(54, 800); words = [w[2].upper() for w in c]
    ws = [f.getbbox(w + ' ')[2] for w in words]; tw = sum(ws) + 30
    im = Image.new('RGBA', (tw + 40, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (w0, w1, raw), w, ww in zip(c, words, ws):
        col = KEYC.get(raw, (255, 255, 255))
        on = w0 <= t + 0.02
        fill = (*col, 255) if on else (255, 255, 255, 120)
        d.text((x, 18), w, font=f, fill=fill, stroke_width=3, stroke_fill=(0, 0, 0, 235)); x += ww
    im = shadowed(im, 8, 180); CAPC[key_] = im; return im
def draw_running(fr, t, ybar=True):
    for a, b, c in CH:
        if a - 0.05 <= t < b:
            if any(c[0][0] < h1 and c[-1][1] > h0 for h0, h1 in HIDE) or any(h0 <= t < h1 for h0, h1 in HIDE): return fr
            im = cap_img(c, t)
            y = H - BAR / 2 if ybar else H - 95
            al = cl((t - a + 0.05) / 0.12) * cl((b - t) / 0.12)
            if not ybar:   # over-picture caption (face cam): soft dark band so white text never sits on a white shirt
                y0_, y1_ = int(y - 190), H; g_ = np.linspace(0, 1, y1_ - y0_) ** 1.6
                g_ = np.minimum(g_ * 1.6, 1.0)[:, None, None] * 0.62 * al
                fr = fr.copy(); fr[y0_:y1_] = (fr[y0_:y1_].astype(np.float32) * (1 - g_)).astype(np.uint8)
            sc = 0.92 + 0.08 * eout((t - a + 0.05) / 0.15)
            return paste(fr, im, W / 2, y, al, sc)
    return fr

# big statement title: video-fill knockout text with glow + sweep
def big_fill(fr, src, lines, t, t0, t1, size=210, cy=H / 2, cols=None, neon=None, path=MONT, weight=900):
    if not (t0 <= t < t1): return fr
    p = (t - t0) / (t1 - t0); a_in = eout((t - t0) / 0.35); a_out = cl((t1 - t) / 0.3)
    m = text_img(lines, size, (255, 255, 255, 255), weight, path, spacing=0.95)
    sc = 1.08 - 0.08 * eback((t - t0) / 0.5) + 0.03 * p
    m = m.resize((int(m.width * sc), int(m.height * sc)), Image.LANCZOS)
    al = np.asarray(m)[..., 3].astype(np.float32) / 255
    x0 = int(W / 2 - m.width / 2); y0 = int(cy - m.height / 2)
    canvas = np.zeros((H, W), np.float32)
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + m.width, W), min(y0 + m.height, H)
    canvas[ya:yb, xa:xb] = al[ya - y0:yb - y0, xa - x0:xb - x0]
    A = canvas[..., None] * a_in * a_out
    # darken background
    base = (fr.astype(np.float32) * (1 - 0.55 * a_in * a_out))
    # fill: bright, contrasty source footage
    fill = src.astype(np.float32) * 1.55 + 25
    if neon is not None:
        fill = fill * 0.35 + np.array(neon, np.float32) * 0.85
    # light sweep
    sx = (-0.3 + 1.6 * p) * W; band = np.exp(-((xx - yy * 0.4 - sx) / 140) ** 2)[..., None]
    fill = fill + band * 120
    # glow + edge
    glow = cv2.GaussianBlur(canvas, (0, 0), 18)[..., None] * a_in * a_out
    gcol = np.array(neon if neon is not None else (255, 236, 200), np.float32)
    edge = (canvas - cv2.erode(canvas, np.ones((5, 5), np.uint8)))[..., None] * a_in * a_out
    out = base + glow * gcol * (0.9 if neon is not None else 0.45)
    out = out * (1 - A) + np.clip(fill, 0, 255) * A
    out = out + edge * 255 * 0.9
    return np.clip(out, 0, 255).astype(np.uint8)

# layered big words: each word pops in on its spoken time, at its own position
WIMG = {}
def word_img(txt, size, col, glow):
    k = (txt, size, col)
    if k not in WIMG:
        im = text_img([txt], size, (*col, 255), 900, stroke=5, sc=(0, 0, 0, 255), spacing=1.0)
        a = np.asarray(im)[..., 3]
        g = Image.fromarray(a).filter(ImageFilter.GaussianBlur(22 if glow else 16))
        out = Image.new('RGBA', im.size, (*(col if glow else (0, 0, 0)), 0)); out.putalpha(g.point(lambda v: min(255, int(v * (1.1 if glow else 0.9)))))
        out.alpha_composite(im); WIMG[k] = out
    return WIMG[k]
def bigwords(fr, t, items, t0, t1):
    if not (t0 <= t < t1): return fr
    q = cl((t1 - t) / 0.25)
    for txt, size, col, x, y, ta, glow in items:
        if t < ta - 0.05: continue
        p = (t - ta + 0.05) / 0.28
        sc = 1.25 - 0.25 * eback(p)
        fr = paste(fr, word_img(txt, size, col, glow), x, y, cl(p * 2) * q, sc)
    return fr
R = (235, 35, 50); G = (255, 196, 60); WH = (255, 255, 255)
SPY_WORDS = [('MOST', 150, WH, 560, 330, 26.66, False), ('DANGEROUS', 190, WH, 900, 500, 27.06, False),
             ('SPY', 330, R, 1470, 690, 27.84, True), ('OF THE WAR', 110, G, 600, 740, 28.34, False)]
FACE_WORDS = [('REALLY', 150, WH, 360, 430, 62.14, False), ('A SPY?', 180, R, 1540, 640, 62.70, True),
              ('OR THE', 105, WH, 300, 330, 64.62, False), ('PERFECT', 140, G, 370, 470, 64.78, False),
              ('WOMAN', 150, WH, 1540, 470, 65.14, False), ('TO BLAME?', 125, R, 1545, 650, 65.56, True)]
def _fw(items, a, b): return [x for x in items if a <= x[5] < b]

# small lower-third / location tag
def tag(fr, t, t0, t1, title, sub, x=150, y=H - BAR - 120):
    if not (t0 <= t < t1): return fr
    p = eout((t - t0) / 0.5); q = cl((t1 - t) / 0.3)
    f1 = font(44, 800); f2 = font(26, 600)
    n = int(len(title) * cl((t - t0) / 0.6)); tt = title[:n]
    im = Image.new('RGBA', (1000, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 18, int(8 * p), 112), fill=(235, 40, 50, 255))
    d.text((30, 14), tt, font=f1, fill=(255, 255, 255, 255))
    d.text((32, 74), sub, font=f2, fill=(255, 196, 60, int(255 * cl((t - t0 - 0.4) / 0.4))))
    return paste(fr, shadowed(im, 10, 200), x + 500, y, q)

def typecard(fr, t, t0, t1, lines, size=96, cy=H / 2):
    if not (t0 <= t < t1): return fr
    q = cl((t1 - t) / 0.35)
    tot = sum(len(l) for l in lines); n = int(tot * cl((t - t0) / 1.6)); out = []
    for l in lines:
        out.append(l[:max(0, n)]); n -= len(l)
    curs = '█' if (int(t * 3) % 2 == 0 and q > 0.5) else ' '
    out[-1] = out[-1] + curs if n <= 0 else out[-1]
    im = text_img(out, size, [(255, 255, 255, 255), (255, 196, 60, 255)], path=MONO, spacing=1.15)
    return paste(fr, shadowed(im, 12, 230), W / 2, cy, q)

def counter(fr, t, t0, t1, val, label, cy=H / 2 - 20, color=(235, 40, 50)):
    if not (t0 <= t < t1): return fr
    p = cl((t - t0) / 1.4); v = int(val * (1 - (1 - p) ** 3)); q = cl((t1 - t) / 0.3)
    land = t - t0 - 1.4
    sc = 1.0 + (0.18 * math.exp(-land * 8) if land > 0 else 0)
    im = text_img([f'{v:,}'], 260, (*color, 255), 900, stroke=4, sc=(0, 0, 0, 255))
    fr = (fr.astype(np.float32) * (1 - 0.45 * q)).astype(np.uint8)
    fr = paste(fr, shadowed(im, 26, 255), W / 2, cy, q, sc)
    l = text_img([label], 52, (255, 255, 255, 255), 800, stroke=2, sc=(0, 0, 0, 255))
    return paste(fr, l, W / 2, cy + 175, q * cl((t - t0 - 0.6) / 0.4))

# archive photo card (paper, tilt, shadow, red circle draw)
def archive(fr, t, t0, t1, photo, label, bg):
    if not (t0 <= t < t1): return fr
    p = (t - t0) / (t1 - t0); q = cl((t1 - t) / 0.3)
    ph = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB)
    ph = cv2.cvtColor(cv2.cvtColor(ph, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
    ph = (ph.astype(np.float32) * np.array([1.06, 1.0, 0.88])).clip(0, 255).astype(np.uint8)  # sepia warm
    h = 720; ph = cv2.resize(ph, (int(ph.shape[1] * h / ph.shape[0]), h), interpolation=cv2.INTER_AREA)
    card = np.full((h + 60, ph.shape[1] + 60, 3), (236, 228, 210), np.uint8); card[30:30 + h, 30:30 + ph.shape[1]] = ph
    im = Image.fromarray(card).convert('RGBA')
    ang = -3 + 2 * p; sc = 0.86 + 0.08 * eout(p) + 0.04 * p
    im = im.rotate(ang, Image.BICUBIC, expand=True)
    base = (cv2.GaussianBlur(bg, (0, 0), 6).astype(np.float32) * 0.45).astype(np.uint8)
    slide = (1 - eout((t - t0) / 0.5)) * 300
    base = paste(base, shadowed(im, 30, 230), W / 2 - 160, H / 2 + slide, 1.0, sc)
    # label
    l = text_img([label], 30, (255, 214, 140, 255), 700)
    base = paste(base, shadowed(l, 8), W / 2 + 170 + l.width / 2, H / 2 + 250, cl((t - t0 - 0.5) / 0.4))
    return cv2.addWeighted(fr, 1 - q, base, q, 0) if q < 1 else base

# ---------------- face ----------------
FACEV = None
SETBG = None
def face_frame(t, words=None):
    global FACEV, SETBG
    if FACEV is None:
        FACEV = {'cap': cv2.VideoCapture('face1.mp4'), 'idx': -1, 'last': None}
        s = cv2.cvtColor(cv2.imread('set.jpg'), cv2.COLOR_BGR2RGB)
        SETBG = cv2.resize(s, (2200, int(2200 * s.shape[0] / s.shape[1])), interpolation=cv2.INTER_LANCZOS4)
    ct = t - 49.80; fps = 60
    want = int(ct * fps)
    while FACEV['idx'] < want:
        ok, f = FACEV['cap'].read()
        if not ok: break
        FACEV['idx'] += 1; FACEV['last'] = f
    f = cv2.cvtColor(FACEV['last'], cv2.COLOR_BGR2RGB)
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    rgb, a = key(f)
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.0)
    A = a[..., None].astype(np.float32) / 255
    # background: slow drift + blur, darker
    dz = 1.0 + 0.03 * (t - 51.8) / 15
    bg = cover(SETBG, dz, 0.42 + 0.01 * math.sin(t * 0.3), 0.5)
    bg = cv2.GaussianBlur(bg, (0, 0), 3.2).astype(np.float32) * 0.78
    subj = rgb.astype(np.float32)
    # gentle highlight roll-off for the white shirt + light wrap from background
    lum = subj.mean(-1, keepdims=True); subj = np.where(lum > 200, 200 + (subj - 200) * 0.6, subj)
    # shift subject to centre of frame (body between left/right text columns)
    Ms = np.float32([[1, 0, -110], [0, 1, 0]])
    subj = cv2.warpAffine(subj, Ms, (W, H)); A = cv2.warpAffine(A, Ms, (W, H))[..., None] if A.ndim == 3 else cv2.warpAffine(A, Ms, (W, H))[..., None]
    z = 1.0 + 0.06 * (0.5 - 0.5 * math.cos(2 * math.pi * (t - 51.8) / 7.0))
    if t >= 60.76: z += 0.10 * eout((t - 60.76) / 0.25)
    if t >= 64.62: z += 0.07 * eout((t - 64.62) / 0.25)
    bgz = cover(np.clip(bg, 0, 255).astype(np.uint8), z, 0.5, 0.42)
    sz = cover(np.clip(subj, 0, 255).astype(np.uint8), z, 0.5, 0.42).astype(np.float32)
    Az = cover((A[..., 0] * 255).astype(np.uint8), z, 0.5, 0.42).astype(np.float32)[..., None] / 255
    if words is not None:
        bgz = bigwords(bgz, t, _fw(words, 62, 63), 62.0, 63.55) if t < 64 else bigwords(bgz, t, _fw(words, 64, 67), 64.5, 66.6)
    bgf = bgz.astype(np.float32)
    out = sz * Az + bgf * (1 - Az)
    edge = Az * (1 - Az) * 4
    out = out * (1 - edge * 0.5) + cv2.GaussianBlur(bgf, (0, 0), 20) * edge * 0.5
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------- shots ----------------
SH = []
def shot(t0, t1, fn, lb=True): SH.append((t0, t1, fn, lb))
def S_img(name, z0=1.04, z1=1.16, c0=(.5, .5), c1=(.5, .5)):
    def f(t, t0, t1):
        p = ease((t - t0) / (t1 - t0)); return cover(img(name), z0 + (z1 - z0) * p, c0[0] + (c1[0] - c0[0]) * p, c0[1] + (c1[1] - c0[1]) * p)
    return f
def S_vid(name, off=0.0, speed=1.0, z0=1.0, z1=1.05, c=(.5, .5)):
    def f(t, t0, t1):
        p = (t - t0) / (t1 - t0); fr = vat(name, off + (t - t0) * speed)
        return cover(fr, z0 + (z1 - z0) * p, c[0], c[1]) if (z0 != 1 or z1 != 1) else fr
    return f

shot(0.0, 5.0, S_vid('field', 0, 1.0, 1.0, 1.06))
shot(5.0, 8.9, S_img('mh_rifles_aim', 1.18, 1.06, (.62, .5), (.5, .5)))
shot(8.9, 14.2, S_vid('walk', 0, 0.95, 1.0, 1.08))
shot(14.2, 16.1, S_vid('volley', 0, 0.5, 1.12, 1.05))
shot(16.1, 18.2, S_img('mh_court', 1.1, 1.2))          # bg for archive card
shot(18.2, 22.0, S_vid('dancer', 0, 1.0, 1.0, 1.1))
shot(22.0, 24.9, S_vid('dancer', 3.6, 0.5, 1.25, 1.35, (.5, .45)))
shot(24.9, 29.4, S_img('mh_court', 1.05, 1.2, (.5, .55), (.5, .45)))
shot(29.4, 32.3, S_vid('trench', 0, 1.0, 1.0, 1.06) if os.path.exists('clips/trench.mp4') else S_img('mh_rifles_aim', 1.05, 1.15))
shot(32.3, 36.0, S_vid('trench', 2.5, 0.8, 1.1, 1.18) if os.path.exists('clips/trench.mp4') else S_img('mh_rifles_aim', 1.15, 1.3))
shot(36.0, 39.9, S_img('mh_archive_box', 1.04, 1.2, (.5, .6), (.5, .5)))
shot(39.9, 43.9, S_vid('blindfold', 0.5, 1.0, 1.0, 1.08))
shot(43.9, 47.25, S_vid('volley', 0, 0.033, 1.0, 1.16))
shot(47.25, 49.35, S_vid('volley', 0.11, 0.85, 1.1, 1.1))
shot(49.35, 51.88, S_img('mh_court', 1.1, 1.2))         # bg for passport
shot(51.88, 54.7, lambda t, a, b: face_frame(t, None), False)
shot(54.7, 56.85, S_img('mh_archive_box', 1.2, 1.35, (.5, .5), (.45, .45)))
shot(56.85, 66.62, lambda t, a, b: face_frame(t, FACE_WORDS), False)
shot(66.62, 68.85, S_img('mh_leeuwarden', 1.05, 1.2, (.55, .5), (.65, .5)))
shot(68.85, 71.7, S_img('mh_java_grave', 1.15, 1.04))
shot(71.7, 74.8, S_vid('dancer', 1.5, 0.8, 1.15, 1.05))
shot(74.8, 76.62, S_img('mh_consul_money', 1.05, 1.22, (.5, .5), (.42, .55)))
shot(76.62, 78.4, S_img('mh_set_study', 1.2, 1.05))
shot(78.4, 81.3, S_img('mh_radio_eiffel', 1.05, 1.2, (.4, .5), (.55, .5)))
shot(81.3, 85.4, S_img('mh_court', 1.25, 1.05))
shot(85.4, DUR, S_vid('walk', 1.0, 0.6, 1.1, 1.2))

# big titles (hide running caption)
HIDE.extend([(1.15, 4.4), (14.2, 16.1), (16.4, 18.2), (26.6, 29.35), (33.4, 36.0), (50.2, 51.85), (62.0, 63.5), (64.5, 66.6), (86.4, DUR)])
FLASH = [5.0, 8.9, 18.2, 24.9, 48.3, 66.62, 85.4]

def frame(i):
    t = i / FPS
    for t0, t1, fn, lb in SH:
        if t0 <= t < t1: break
    fr = fn(t, t0, t1)
    # cold fade in / out
    fr = fr.astype(np.float32)
    if t < 0.8: fr *= ease(t / 0.8)
    if t > DUR - 0.6: fr *= cl((DUR - t) / 0.6)
    # gunshot flash + shake
    if 48.3 <= t < 48.95:
        k = math.exp(-(t - 48.3) * 9); fr = fr + 255 * k * 0.9
        dx = int(18 * k * math.sin(t * 90)); fr = np.roll(fr, dx, 1)
    for tf in FLASH:
        d = t - tf
        if -0.08 < d < 0.25:
            k = math.exp(-abs(d) * 14); fr = fr + np.array([255, 220, 170]) * k * 0.55
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    face = (51.88 <= t < 54.7) or (56.85 <= t < 66.62)
    fr = fr if face else grade(fr, i)
    if face: fr = grade(fr, i, -0.02) if False else ((fr.astype(np.float32) * VIG ** 0.5).astype(np.uint8))
    # overlays
    fr = typecard(fr, t, 1.15, 4.4, ['OCTOBER 15, 1917', 'DAWN'], 92, H / 2 - 40)
    fr = tag(fr, t, 7.1, 10.2, 'VINCENNES', 'MILITARY FIELD · OUTSIDE PARIS')
    fr = archive(fr, t, 16.1, 18.2, 'arch/Mata-Hari_1915.jpg', 'REAL PHOTO · 1915', fr) if 16.1 <= t < 18.2 else fr
    fr = archive(fr, t, 49.35, 51.88, 'arch/Mata-Hari_1915.jpg', 'MARGARETHA ZELLE · 1915', fr) if 49.35 <= t < 51.88 else fr
    if 16.4 <= t < 18.15:
        fr = paste(fr, shadowed(text_img(['41'], 220, (255, 196, 60, 255), 900, stroke=4, sc=(0, 0, 0, 255)), 20), W / 2 + 520, H / 2 - 60, cl((t - 16.6) / 0.2), 1 + 0.2 * math.exp(-max(0, t - 16.66) * 9))
        fr = paste(fr, text_img(['YEARS OLD'], 48, (255, 255, 255, 255), 800, stroke=2, sc=(0, 0, 0, 255)), W / 2 + 520, H / 2 + 70, cl((t - 17.1) / 0.3))
    if 14.24 <= t < 16.1:
        fr = paste(fr, shadowed(text_img(['12'], 200, (255, 255, 255, 255), 900, stroke=4, sc=(0, 0, 0, 255)), 20), W / 2, H / 2 - 40, cl((t - 14.24) / 0.15) * cl((16.1 - t) / 0.2), 1 + 0.25 * math.exp(-(t - 14.24) * 9))
        fr = paste(fr, text_img(['SOLDIERS'], 54, (235, 40, 50, 255), 800, stroke=2, sc=(0, 0, 0, 255)), W / 2, H / 2 + 80, cl((t - 14.6) / 0.2) * cl((16.1 - t) / 0.2))
    fr = bigwords(fr, t, SPY_WORDS, 26.6, 29.35)
    fr = counter(fr, t, 33.4, 35.95, 50000, 'FRENCH SOLDIERS — THE ACCUSATION')
    fr = big_fill(fr, vat('walk', 2.0), ['MATA HARI'], t, 50.2, 51.85, 270, H / 2 + 290)
    fr = big_fill(fr, vat('dancer', 1.0 + (t - 86.4) * 0.5), ['MATA HARI'], t, 86.4, DUR, 285, H / 2 - 30)
    if 87.2 <= t:
        fr = paste(fr, text_img(['THE  DANCER  ·  THE  SPY  ·  THE  SCAPEGOAT'], 34, (255, 196, 60, 255), 700), W / 2, H / 2 + 150, cl((t - 87.2) / 0.6) * cl((DUR - t) / 0.5))
    if not face:
        lbamt = 1.0
        fr = letterbox(fr, lbamt)
        fr = draw_running(fr, t, True)
    else:
        fr = draw_running(fr, t, False)
    return fr

if __name__ == '__main__':
    a, b = float(sys.argv[1]), float(sys.argv[2]); out = sys.argv[3]
    i0, i1 = int(a * FPS), int(min(b, DUR) * FPS)
    if len(sys.argv) > 4 and sys.argv[4] == 'still':
        for i in range(i0, i1, int(FPS * float(sys.argv[5]))):
            cv2.imwrite(f'{out}_{i/FPS:05.1f}.jpg', cv2.cvtColor(frame(i), cv2.COLOR_RGB2BGR))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
