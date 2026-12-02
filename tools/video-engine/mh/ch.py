"""Chapter renderer v2: clip-first, big captions with proper holds, gap-tightened voice."""
import json, math, sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import W, H, FPS, cl, ease, eout, eback, img, cover, vat, grade, letterbox, text_img, paste, shadowed, archive, tag, typecard
import body as B   # maps + face helpers

CH = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].replace('.', '').isdigit() else 'ch12'
CFG = json.load(open(f'{CH}.json'))
RAW = sorted([w for s in json.load(open('words.json')) for w in s['w']])

# ---- keep ranges: from coarse ranges, compress pauses > MAXGAP down to GAP
MAXGAP, GAP, PAD = 0.55, 0.28, 0.10
def build_keep(ranges):
    keep = []
    for a, b in ranges:
        ws = [w for w in RAW if a <= w[0] < b]
        cur = [max(a, ws[0][0] - PAD), None]; last = ws[0][1]
        for w in ws[1:]:
            if w[0] - last > MAXGAP:
                cur[1] = last + min(PAD + GAP / 2, (w[0] - last) / 2); keep.append(tuple(cur))
                cur = [w[0] - min(PAD + GAP / 2, (w[0] - last) / 2), None]
            last = w[1]
        cur[1] = min(b, last + 0.35); keep.append(tuple(cur))
    return keep
KEEP = build_keep(CFG['ranges'])
segs = []; t = 0.0
for a, b in KEEP: segs.append((a, b, t)); t += b - a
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
def bigcap(fr, t, c):
    t0, t1 = c['t0'], c['t1']
    if not (t0 - 0.01 <= t < t1): return fr
    pin = eout((t - t0) / 0.3); pout = ease((t1 - t) / 0.45)
    al = pin * pout; sc = (1.12 - 0.12 * eback((t - t0) / 0.45)) * (1 + 0.025 * (t - t0))
    dark = 0.38 * al
    fr = (fr.astype(np.float32) * (1 - dark)).astype(np.uint8)
    im = bc_img(c['lines'], c['sizes'], c['cols'], c.get('glow', False))
    blur = int((1 - pin) * 8)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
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
            wtxt = 2 * hw; tuck = -80
            c['fit'] = float(min(1.0, max(0.45, (space + tuck - 60) / wtxt)))
            w2 = wtxt * c['fit']
            c['x'] = edge + sgn * (w2 / 2 + 80)
            c['fit'] = float(min(c['fit'], (W - 120) / (wtxt * 1.15))); w2 = wtxt * c['fit']; c['x'] = float(np.clip(c['x'], w2 * 0.58 + 60, W - w2 * 0.58 - 60))
        if c['mode'] == 'place': c['y'] = smart_y(fr)
    if c['mode'] == 'behind':
        n = c.get('mf', 0); c['mf'] = n + 1
        if False:
            new = cv2.dilate(person_mask(fr), np.ones((9, 9), np.uint8))
            new = cv2.GaussianBlur(new, (0, 0), 4.0)
            c['mp'] = new if 'mp' not in c else 0.55 * c['mp'] + 0.45 * new
        return paste(fr, im, c.get('x', W / 2), c.get('y', H / 2 - 40), al, sc * c.get('fit', 1.0))
        out = paste(fr.copy(), im, c.get('x', W / 2), c.get('y', H / 2 - 40), al, sc * c.get('fit', 1.0))
        return (fr.astype(np.float32) * m + out.astype(np.float32) * (1 - m)).astype(np.uint8)
    return paste(fr, im, c.get('x', W / 2), c.get('y', H / 2 - 40), al, sc)
COLS = {'W': (255, 255, 255), 'Y': (255, 196, 60), 'R': (235, 35, 50), 'C': (60, 220, 255)}
CAPS = []
for c in CFG['caps']:
    o_on, o_hold, lines, style = c[0], c[1], c[2], c[3]
    t0 = T(o_on); t1 = max(T(o_hold) + 1.2, t0 + 1.8)
    sizes = [int(s) for s in style.split('/')[0].split(',')]
    cols = [COLS[x] for x in style.split('/')[1].split(',')]
    CAPS.append({'t0': t0, 't1': t1, 'lines': lines, 'sizes': sizes, 'cols': cols, 'glow': 'g' in style.split('/')[-1],
                 'y': c[4] if len(c) > 4 else H / 2 - 40, 'sfx': c[5] if len(c) > 5 else 'boom2'})
# no overlapping caps: trim earlier
CAPS.sort(key=lambda c: c['t0'])
for a, b in zip(CAPS, CAPS[1:]):
    if a['t1'] > b['t0'] - 0.1: a['t1'] = max(a['t0'] + 1.0, b['t0'] - 0.1)
R.HIDE.extend([(c['t0'] - 0.15, c['t1']) for c in CAPS])

# ---- shots
def V(name, off=0.0, sp=1.0, z0=1.0, z1=1.06, cx=.5, cy=.5):
    def f(t, t0, t1):
        fr = vat(name, off + (t - t0) * sp); p = (t - t0) / max(0.01, t1 - t0)
        return cover(fr, z0 + (z1 - z0) * p, cx, cy)
    return f
def I(name, z0=1.04, z1=1.16, c0=(.5, .5), c1=(.5, .5)): return R.S_img(name, z0, z1, c0, c1)
def ARC(photo, label, bg):
    def f(t, t0, t1):
        b = cover(img(bg), 1.1, .5, .5) if not bg.startswith('v_') else cover(vat(bg, (t - t0)), 1.1, .5, .5)
        return archive(b, t, t0, t1, photo, label, b)
    return f
SH = []
for k, s in enumerate(CFG['shots']):
    o, kind = s[0], s[1]
    t0 = T(o); t1 = T(CFG['shots'][k + 1][0]) if k + 1 < len(CFG['shots']) else DUR
    if kind == 'v': fn = V(*s[2:])
    elif kind == 'i': fn = I(*s[2:])
    elif kind == 'arc': fn = ARC(*s[2:])
    elif kind == 'map': fn = eval(s[2])
    elif kind == 'face': fn = B.face()
    SH.append((t0, t1, fn))
STAMPS = [(T(o), n, title) for o, n, title in CFG.get('stamps', [])]
TAGS = [(T(o), a, b) for o, a, b in CFG.get('tags', [])]
FLASH = [T(o) for o in CFG.get('flash', [])]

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
    for c in CAPS: fr = bigcap(fr, t, c)
    for a, x, y in TAGS:
        if a <= t < a + 3.2: fr = tag(fr, t, a, a + 3.2, x, y)
    fr = stamp(fr, t)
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
