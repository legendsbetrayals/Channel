import re
import math
"""Chapter renderer v2: clip-first, big captions with proper holds, gap-tightened voice."""
import json, math, sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import W, H, FPS, cl, ease, eout, eback, img, cover, vat, grade, letterbox, text_img, paste, shadowed, archive, tag, typecard
import body as B   # maps + face helpers

CH = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].replace('.', '').isdigit() else 'ch12'
CFG = json.load(open(f'{CH}.json'))
V7 = json.load(open('v7/cfg7.json'))[CH]
CFG.update(V7)
_rw = sorted(json.load(open('words2.json')))
RAW = [tuple(x[:3]) for i, x in enumerate(_rw) if not (len(x) > 3 and x[3] < 0.15 and i and x[2].lower() == _rw[i - 1][2].lower())]   # drop ghost repeats

# ---- keep ranges: from coarse ranges, compress pauses > MAXGAP down to GAP
MAXGAP, PAD = 0.62, 0.13
_VA = None
def silent(a, b):
    global _VA
    if _VA is None:
        _VA = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voice_proc.wav', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    x = _VA[int(a * 8000):int(b * 8000)]
    if len(x) < 400: return True
    r = np.sqrt(np.convolve(x ** 2, np.ones(400) / 400, 'valid'))
    return r.max() < 0.012
def build_keep(ranges):
    keep = []
    for a, b in ranges:
        ws = [w for w in RAW if a <= w[0] < b]
        cur = [max(a, ws[0][0] - PAD), None]; last = ws[0][1]; lastw = ws[0][2]
        for w in ws[1:]:
            sent = lastw.rstrip()[-1:] in '.?!'
            gap = 0.5 if sent else 0.28
            if w[0] - last > max(MAXGAP, gap + 0.05) and silent(last + 0.05, w[0] - 0.05):
                h = min(PAD + gap / 2, (w[0] - last) / 2)
                cur[1] = last + h; keep.append(tuple(cur)); cur = [w[0] - h, None]
            last = w[1]; lastw = w[2]
        cur[1] = min(b, last + 0.38); keep.append(tuple(cur))
    return keep
KEEP = build_keep(CFG['ranges'])
GAPS = sorted(CFG.get('gaps', []))   # [orig_time, seconds, kind]
_k = []
for a, b in KEEP:
    cuts = [g for g in GAPS if a < g[0] < b]
    for g in cuts: _k.append((a, g[0])); a = g[0]
    _k.append((a, b))
KEEP = _k
segs = []; t = 0.0; GAPT = []
for a, b in KEEP:
    for g in GAPS:
        if abs(g[0] - a) < 1e-6 or (g[0] <= a and g[0] > (segs[-1][1] if segs else -1)):
            GAPT.append((t, t + g[1], g[2] if len(g) > 2 else 'beat')); t += g[1]
    segs.append((a, b, t)); t += b - a
DUR = t + CFG.get('tail', 0.4)
def T(o):
    best = None
    for a, b, s in segs:
        if a - 0.02 <= o <= b + 0.02: return s + (o - a)
        if o < a and best is None: return s
    return segs[-1][2] + segs[-1][1] - segs[-1][0]
def t2o(t):
    for a, b, s in segs:
        if s <= t < s + (b - a): return a + (t - s)
    return segs[-1][1]
B.t2o = t2o
WORDS = []
for w0, w1, w in RAW:
    if any(a - 0.02 <= w0 <= b for a, b in KEEP):
        x = B.FIX.get(w.strip(), w.strip())
        if x: WORDS.append([round(T(w0), 3), round(T(w1), 3), x])
for a, b, w in CFG.get('word_fix', []): pass
_m = []
for w_ in WORDS:
    if _m and (w_[2].startswith(',') or w_[2].startswith('-')) and w_[0] - _m[-1][1] < 0.6: _m[-1] = [_m[-1][0], w_[1], _m[-1][2] + w_[2]]
    else: _m.append(w_)
WORDS = _m
R.WORDS = WORDS; R.CH = R.chunks(); R.CAPC.clear(); R.HIDE.clear()

# ---- big captions: in 0.3s, hold until max(t_end+1.2, t0+1.8), out 0.45s
BC = {}
def bc_img(lines, size, cols, glow):
    k = (tuple(lines), tuple(size), tuple(map(tuple, cols)), glow)
    if k in BC: return BC[k]
    ims = [text_img([l], s, (*c, 255), 900, stroke=5, sc=(0, 0, 0, 255), spacing=1.0) for l, s, c in zip(lines, size, cols)]
    wmax = max(i.width for i in ims); htot = sum(int(i.height * 0.86) for i in ims)
    im = Image.new('RGBA', (wmax + 80, htot + 80), (0, 0, 0, 0)); y = 40
    for i in ims: im.alpha_composite(i, ((im.width - i.width) // 2, y)); y += int(i.height * 0.86)
    a = np.asarray(im)[..., 3]
    g = Image.fromarray(a).filter(ImageFilter.GaussianBlur(20))
    gc = cols[-1] if glow else (0, 0, 0)
    out = Image.new('RGBA', im.size, (*gc, 0)); out.putalpha(g.point(lambda v: min(255, int(v * (1.0 if glow else 0.85)))))
    out.alpha_composite(im); BC[k] = out; return out
SEG = None
def person_mask(fr):
    global SEG
    from rembg import new_session, remove
    if SEG is None: SEG = new_session('u2net_human_seg')
    small = cv2.resize(fr, (640, 360), interpolation=cv2.INTER_AREA)
    m = np.asarray(remove(Image.fromarray(small), session=SEG, only_mask=True)).astype(np.float32) / 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 2.0)
    return np.clip((m - 0.3) / 0.5, 0, 1)
def smart_y(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY).astype(np.float32)
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
    bands = {300: e[180:420].mean(), 540: e[420:660].mean(), 780: e[660:900].mean()}
    return min(bands, key=bands.get)
def anim_of(c):
    txt = ' '.join(c['lines']); R_ = (235, 35, 50); C_ = (60, 220, 255)
    if any(n in txt for n in ('MARGARETHA', 'RUDOLF', 'JEANNE SURVIVED', 'NORMAN')): return 'shutter'
    if any(ch.isdigit() for ch in txt): return 'slam'
    if R_ in c['cols']: return 'hit'
    if C_ in c['cols']: return 'glitch'
    if len(txt) > 15: return 'type'
    return ['shutter', 'whip'][int(c['t0'] * 7) % 2]
def bigcap(fr, t, c):
    t0, t1 = c['t0'], c['t1']
    if not (t0 - 0.01 <= t < t1): return fr
    A = c.setdefault('anim', anim_of(c)); u = t - t0
    pout = ease((t1 - t) / 0.45); dx = dy = 0.0; blur = 0; tint = None
    lines = c['lines']
    if A == 'slam':
        p = eout(u / 0.18); pin = min(1, u / 0.08); sc = 1 + 1.3 * (1 - p); blur = int((1 - p) * 10)
        if 0.18 < u < 0.5: k = (0.5 - u) / 0.32; dx = 14 * k * math.sin(u * 90); dy = 10 * k * math.cos(u * 77)
    elif A == 'hit':
        p = eout(u / 0.14); pin = min(1, u / 0.06); sc = 1 + 0.45 * (1 - p)
        if u < 0.4: k = (0.4 - u) / 0.4; dx = 18 * k * math.sin(u * 95); dy = 12 * k * math.cos(u * 81); tint = (255, 30, 40, 0.30 * k)
    elif A == 'glitch':
        pin = 1.0 if u > 0.05 else 0.0; sc = 1.0 + 0.04 * (1 - eout(u / 0.4))
        if u < 0.4: dx = (np.random.rand() - .5) * 60 * (0.4 - u) / 0.4
    elif A == 'shutter':
        pin = 1.0; sc = 1.06 - 0.06 * eout(u / 0.3)
        if u < 0.14: tint = (255, 255, 255, 0.85 * (1 - u / 0.14))
    elif A == 'type':
        pin = 1.0; sc = 1.0; n = sum(len(l) for l in lines); k = int(min(1, u / 0.55) * n + 0.999)
        out = []
        for l in lines: out.append(l[:max(0, k)]); k -= len(l)
        lines = [l if l else ' ' for l in out]
    else:  # whip
        p = eout(u / 0.25); pin = min(1, u / 0.1); sc = 1.0; dx = (1 - p) * W * 0.55; blur = 0
    sc *= (1 + 0.02 * u) * (1 + 0.06 * (1 - pout))
    al = pin * pout
    hero = c.get('tier') == 'H'
    dark = (0.42 if hero else 0.0) * min(1, u / 0.2) * pout
    if not hero: sc *= 0.74
    fr = (fr.astype(np.float32) * (1 - dark)).astype(np.uint8)
    im = bc_img(lines, c['sizes'], c['cols'], c.get('glow', False))
    if A == 'type':
        full = bc_img(c['lines'], c['sizes'], c['cols'], c.get('glow', False))
        if im.size != full.size:
            pad = Image.new('RGBA', full.size, (0, 0, 0, 0)); pad.paste(im, (0, (full.height - im.height) // 2)); im = pad
    if A == 'whip' and u < 0.25:
        arr = np.asarray(im).astype(np.float32); kw = max(1, int((1 - eout(u / 0.25)) * 60))
        arr = cv2.filter2D(arr, -1, np.ones((1, kw), np.float32) / kw); im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if pout < 1: im = im.filter(ImageFilter.GaussianBlur(int((1 - pout) * 8)))
    if 'mode' not in c:
        m = person_mask(fr); c['mode'] = 'behind' if m.mean() > 0.04 else 'place'
        if c['mode'] == 'behind':
            cols_ = m.mean(0); xs = np.arange(W)
            cx = (cols_ * xs).sum() / max(cols_.sum(), 1e-6)
            nz = np.where(cols_ > 0.08)[0]; left, right = (nz.min(), nz.max()) if len(nz) else (cx - 300, cx + 300)
            im0 = bc_img(c['lines'], c['sizes'], c['cols'], c.get('glow', False)); hw = im0.width / 2
            space_l, space_r = left, W - right
            if space_l > space_r: space, edge, sgn = space_l, left, -1
            else: space, edge, sgn = space_r, right, 1
            wtxt = 2 * hw
            c['fit'] = float(min(1.0, max(0.85, (space - 140) / wtxt)))
            w2 = wtxt * c['fit']; c['x'] = edge + sgn * (w2 / 2 + 80)
            c['fit'] = float(max(0.85, min(c['fit'], (W - 120) / (wtxt * 1.15)))); w2 = wtxt * c['fit']; c['x'] = float(np.clip(c['x'], w2 * 0.58 + 60, W - w2 * 0.58 - 60))
        if c['mode'] == 'place': c['y'] = smart_y(fr)
    if tint is not None:
        r, g, b, k = tint; fr = (fr.astype(np.float32) * (1 - k) + np.array([r, g, b]) * k).astype(np.uint8)
    x = c.get('x', W / 2) + dx; y = c.get('y', H / 2 - 40) + dy
    out = paste(fr, im, x, y, al, sc * c.get('fit', 1.0))
    if any(re.search(r'\b1[89]\d\d\b|\b20[0-2]\d\b', l) for l in c['lines']) and not c.get('nound'):
        s_ = sc * c.get('fit', 1.0); hw = im.width * s_ * 0.36; yy = int(y + im.height * s_ / 2 - 18 * s_)
        k = eout((u - 0.3) / 0.4) * al
        if k > 0:
            out = out.copy(); x0 = int(x - hw); x1 = int(x - hw + 2 * hw * eout((u - 0.3) / 0.4))
            ov = out.copy(); cv2.line(ov, (x0, yy), (x1, yy), (206, 34, 40), max(6, int(10 * s_)), cv2.LINE_AA)
            out = cv2.addWeighted(ov, al, out, 1 - al, 0)
    if A == 'glitch' and u < 0.4:
        k = int(18 * (0.4 - u) / 0.4) + 1; out = out.copy()
        out[..., 0] = np.roll(out[..., 0], k, 1); out[..., 2] = np.roll(out[..., 2], -k, 1)
    return out
COLS = {'W': (255, 255, 255), 'Y': (255, 196, 60), 'R': (235, 35, 50), 'C': (60, 220, 255)}
CAPS = []
for c in CFG['caps']:
    o_on, o_hold, lines, style = c[0], c[1], c[2], c[3]
    t0 = T(o_on); t1 = max(T(o_hold) + 1.2, t0 + 1.8)
    sizes = [int(s) for s in style.split('/')[0].split(',')]
    cols = [COLS[x] for x in style.split('/')[1].split(',')]
    tier = CFG.get('tiers', {}).get(lines[0], 'S')
    # fixed tier sizes: main line 150 (hero shows 150, standard ×0.74 = 111); secondary lines 42 % of main
    mx = max(sizes); sizes = [150 if s_ == mx else 63 for s_ in sizes]
    nl, ns, nc = [], [], []
    for l_, s_, c_ in zip(lines, sizes, cols):
        if s_ == 150 and len(l_) > 16 and ' ' in l_:
            sp = [i for i, ch in enumerate(l_) if ch == ' ']; m = min(sp, key=lambda i: abs(i - len(l_) / 2))
            nl += [l_[:m], l_[m + 1:]]; ns += [s_, s_]; nc += [c_, c_]
        else: nl.append(l_); ns.append(s_); nc.append(c_)
    lines, sizes, cols = nl, ns, nc
    if tier == 'M': continue
    CAPS.append({'tier': tier, 't0': t0, 't1': t1, 'lines': lines, 'sizes': sizes, 'cols': cols, 'glow': 'g' in style.split('/')[-1],
                 'y': c[4] if len(c) > 4 else H / 2 - 40, 'sfx': c[5] if len(c) > 5 else 'boom2'})
# no overlapping caps: trim earlier
CAPS.sort(key=lambda c: c['t0'])
for a, b in zip(CAPS, CAPS[1:]):
    if a['t1'] > b['t0'] - 1.5: a['t1'] = max(a['t0'] + 1.3, b['t0'] - 1.5)
    if a['t1'] > b['t0'] - 0.08: a['t1'] = b['t0'] - 0.08
_BND = []
for k_, s_ in enumerate(CFG['shots']):
    if s_[1] in ('map', 'g', 'arc'): _BND.append(T(s_[0]))
for c in CAPS:
    for b_ in _BND:
        if c['t0'] + 0.3 < b_ < c['t1']: c['t1'] = max(c['t0'] + 1.0, b_ - 0.05)
R.HIDE.extend([(c['t0'] - 0.15, c['t1']) for c in CAPS])

# ---- shots
def V(name, off=0.0, sp=1.0, z0=1.0, z1=1.06, cx=.5, cy=.5):
    def f(t, t0, t1):
        fr = vat(name, off + (t - t0) * sp); p = (t - t0) / max(0.01, t1 - t0)
        dr = (hash(name) % 3 - 1) * 0.035
        return cover(fr, z0 + (z1 - z0) * p, cx + dr * (p - 0.5), cy - 0.01 * (p - 0.5))
    return f
def I(name, z0=1.04, z1=1.16, c0=(.5, .5), c1=(.5, .5)): return R.S_img(name, z0, z1, c0, c1)
def ARC(photo, label, bg):
    def f(t, t0, t1):
        b = cover(vat(bg, (t - t0)), 1.1, .5, .5) if os.path.exists(f'clips/{bg}.mp4') else cover(img(bg), 1.1, .5, .5)
        return archive(b, t, t0, t1, photo, label, b)
    return f
_sh = []
for k, s_ in enumerate(CFG['shots']):
    _sh.append(s_)
    if s_[1] == 'v' and k + 1 < len(CFG['shots']):
        a_, b_ = T(s_[0]), T(CFG['shots'][k + 1][0])
        if b_ - a_ > 4.5:
            mid = s_[0] + (CFG['shots'][k + 1][0] - s_[0]) / 2
            q = list(s_); q[0] = mid; q[3] = s_[3] + (mid - s_[0]) * (s_[4] if len(s_) > 4 else 1.0); q[5] = 1.16; q[6] = 1.24
            _sh.append(q)
CFG['shots'] = _sh
SH = []
for k, s in enumerate(CFG['shots']):
    o, kind = s[0], s[1]
    MD = s[-1] if isinstance(s[-1], int) and not isinstance(s[-1], bool) and len(s) > 2 else None
    if MD is not None: s = s[:-1]
    t0 = T(o); t1 = T(CFG['shots'][k + 1][0]) if k + 1 < len(CFG['shots']) else DUR
    if kind == 'v': fn = V(*s[2:])
    elif kind == 'i': fn = I(*s[2:])
    elif kind == 'arc': fn = ARC(*s[2:])
    elif kind == 'map': fn = eval(s[2])
    elif kind == 'face': fn = B.face()
    elif kind == 'g':
        import g7; prev = next((q[2] for q in reversed(CFG['shots'][:k]) if q[1] == 'v'), None)
        fn = g7.make(s[2], prev, T, MD)
    SH.append((t0, t1, fn))
STAMPS = [(T(o), n, title) for o, n, title in CFG.get('stamps', [])]
TAGS = [(T(o), a, b) for o, a, b in CFG.get('tags', [])]
FLASH = [T(o) for o in CFG.get('flash', [])]
for k_, v_ in CFG.get('keyc', {}).items(): R.KEYC[k_] = COLS[v_]

def texture(fr):
    sm = cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    lum = sm.max(-1, keepdims=True)
    hal = cv2.GaussianBlur(np.clip(lum - 0.72, 0, 1) * sm, (0, 0), 9) * np.array([1.0, 0.55, 0.3])
    st = np.clip(lum - 0.9, 0, 1) * 6
    st = cv2.blur(st, (161, 1))[..., None] if st.ndim == 2 else cv2.blur(st[..., 0], (161, 1))[..., None]
    st = st * np.array([0.35, 0.6, 1.0])
    add = cv2.resize(hal * 0.55 + st * 0.5, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(fr.astype(np.float32) + add * 255, 0, 255).astype(np.uint8)
def subscribe_ui(fr, t):
    if 'subscribe' not in CFG: return fr
    a = T(CFG['subscribe']); d = t - a
    if not (0 <= d < 4.6): return fr
    al = eout(d / 0.3) * ease((4.6 - d) / 0.4)
    clicked = d > 1.25; bell = d > 2.35
    im = Image.new('RGBA', (900, 200), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    pop = 1 + 0.08 * math.exp(-max(0, d - 1.25) * 10) if clicked else 1.0
    col = (60, 60, 64, 245) if clicked else (215, 30, 40, 250)
    dr.rounded_rectangle((20, 50, 560, 150), 50, fill=col)
    dr.text((290, 100), 'SUBSCRIBED' if clicked else 'SUBSCRIBE', font=R.font(58, 900), fill=(255, 255, 255, 255), anchor='mm')
    # bell
    bx, by = 700, 100; ang = math.sin(max(0, d - 2.35) * 30) * 25 * math.exp(-max(0, d - 2.35) * 3) if bell else 0
    b = Image.new('RGBA', (140, 140), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bc = (255, 200, 60, 255) if bell else (235, 235, 235, 255)
    bd.ellipse((40, 22, 100, 96), fill=bc); bd.rectangle((40, 58, 100, 96), fill=bc); bd.polygon([(30, 100), (110, 100), (100, 88), (40, 88)], fill=bc)
    bd.ellipse((60, 98, 80, 118), fill=bc); bd.ellipse((63, 12, 77, 26), fill=bc)
    if bell:
        for k in (1, 2):
            bd.arc((10 - 8 * k, 20 - 8 * k, 130 + 8 * k, 120 + 8 * k), 200, 250, fill=(255, 200, 60, 200), width=5)
            bd.arc((10 - 8 * k, 20 - 8 * k, 130 + 8 * k, 120 + 8 * k), 290, 340, fill=(255, 200, 60, 200), width=5)
    b = b.rotate(ang, resample=Image.BICUBIC, center=(70, 20)); im.alpha_composite(b, (bx - 70, by - 70))
    # cursor
    if d < 1.25: cx, cy = 290 + 400 * (1 - eout(d / 1.1)), 110 + 160 * (1 - eout(d / 1.1))
    elif d < 2.35: u = eout((d - 1.25) / 0.9); cx, cy = 290 + (bx - 290) * u, 110 + (by + 10 - 110) * u
    else: cx, cy = bx, by + 10
    press = (1.15 < d < 1.35) or (2.25 < d < 2.45)
    sz = 0.8 if press else 1.0
    pts = [(0, 0), (0, 46), (12, 35), (21, 56), (29, 52), (20, 32), (36, 32)]
    dr2 = ImageDraw.Draw(im); P_ = [(cx + x * sz, cy + y * sz) for x, y in pts]
    dr2.polygon(P_, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    im = im.resize((int(im.width * pop), int(im.height * pop)))
    return paste(fr, shadowed(im, 14, 200), W / 2 - 60, H - 300, al)
def stamp(fr, t):
    for a, n, title in STAMPS:
        d = t - a
        if 0 <= d < 2.8:
            al = eout(d / 0.35) * ease((2.8 - d) / 0.5); x = 120 - 60 * (1 - eout(d / 0.4))
            im = Image.new('RGBA', (900, 150), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            dr.text((0, 10), n, font=R.font(96, 900), fill=(255, 196, 60, 255))
            dr.rectangle((150, 30, 156, 120), fill=(235, 40, 50, 255))
            dr.text((176, 22), 'CHAPTER', font=R.font(28, 700), fill=(200, 200, 200, 255))
            dr.text((176, 56), title, font=R.font(56, 900), fill=(255, 255, 255, 255))
            fr = paste(fr, shadowed(im, 12, 220), x + 450, 230, al)
    return fr

def frame(i):
    t = i / FPS
    for t0, t1, fn in SH:
        if t0 <= t < t1: break
    fr = fn(t, t0, t1).astype(np.float32)
    if t < 0.25: fr *= 0.4 + 0.6 * ease(t / 0.25)
    for tf in FLASH:
        d = t - tf
        if -0.05 < d < 0.22: fr = fr + np.array([255, 220, 170]) * math.exp(-abs(d) * 15) * 0.45
    isface = getattr(fn, 'face', False)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    fr = (fr.astype(np.float32) * R.VIG ** 0.5).astype(np.uint8) if isface else grade(fr, i)
    fr = texture(fr)
    for c in CAPS: fr = bigcap(fr, t, c)
    for a, x, y in TAGS:
        if a <= t < a + 3.2: fr = tag(fr, t, a, a + 3.2, x, y)
    fr = stamp(fr, t)
    import g7
    for g0, g1, kd in GAPT:
        if kd.startswith('ch:') and g0 - 0.3 <= t < g1 + 0.5: fr = g7.chapter_card(fr, t, g0, g1, kd[3:])
    fr = subscribe_ui(fr, t)
    if not isface: fr = letterbox(fr)
    return R.draw_running(fr, t, not isface)

if __name__ == '__main__':
    a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    i0, i1 = int(a * FPS), int(min(b, DUR) * FPS)
    if len(sys.argv) > 5:
        for i in range(i0, i1, max(1, int(FPS * float(sys.argv[6])))):
            cv2.imwrite(f'{out}_{i/FPS:06.2f}.jpg', cv2.cvtColor(frame(i), cv2.COLOR_RGB2BGR))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
