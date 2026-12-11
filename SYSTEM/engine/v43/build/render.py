"""Pilot 43 renderer: one frame at a time, every shot boundary in a pause.
usage: python3 render.py <f0> <f1> <out.mp4>"""
import sys, json, math, os, re, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/v43/eng'); sys.path.insert(0, '/home/claude/v43/pilot/maps')
import face41 as F41
W, H, FPS = 1920, 1080, 30
PI = '/home/claude/v43/pilot/'; B = PI + 'build/'
SH = json.load(open(B + 'shots.json')); EV = json.load(open(B + 'timeline.json')); EVD = {e['id']: e for e in EV}
FONT = '/home/claude/fonts/lb/'
GOLD = (226, 182, 92); RED = (214, 38, 48); YEL = (255, 230, 0); CREAM = (245, 236, 215); INK = (12, 13, 18)

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
_FC = {}
def font(name, size, wght=None):
    k = (name, int(size), wght)
    if k not in _FC:
        f = ImageFont.truetype(FONT + name, int(size))
        if wght is not None:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _FC[k] = f
    return _FC[k]
def MS(size, w=600): return font('Montserrat-VF.ttf', size, w)
def CZ(size, w=700): return font('Cinzel-VF.ttf', size, w)
def SE(size): return font('SpecialElite-Regular.ttf', size)
def PF(size): return font('PlayfairDisplay-Italic-VF.ttf', size, 500)

def words_of(eid): return EVD[eid].get('words', [])
def wtime(eid, w, nth=0):
    hits = [x['s'] for x in words_of(eid) if x['w'].strip('.,?!"\'').lower().startswith(w.lower())]
    return hits[nth] if len(hits) > nth else None

# ---------------- images ----------------
_IMG = {}
def still(name):
    p = name if name.startswith('/') else (PI + 'stills/scene/' + name + '.png')
    if p not in _IMG:
        _IMG[p] = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return _IMG[p]
def char(n): return still(PI + f'stills/char_{n}.png')
def push(img, u, z0=1.0, z1=1.08, dx=0.0, dy=0.0, fx=0.5, fy=0.45):
    """ken-burns: cover-fit then zoom toward a focus point"""
    h, w = img.shape[:2]; base = max(W / w, H / h)
    z = base * (z0 + (z1 - z0) * ease(u) if z1 != z0 else z0)
    cx = w * fx + dx * w * ease(u); cy = h * fy + dy * h * ease(u)
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), w - cw); y0 = min(max(cy - ch / 2, 0), h - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC).astype(np.float32)

_SET = None
def set_bg(blur=10, dark=0.45):
    global _SET
    if _SET is None: _SET = cv2.resize(cv2.cvtColor(cv2.imread('/home/claude/v43/set43.png'), cv2.COLOR_BGR2RGB), (W, H)).astype(np.float32)
    return cv2.GaussianBlur(_SET, (0, 0), blur) * dark

# ---------------- video readers ----------------
class Reader:
    def __init__(self, path): self.cap = cv2.VideoCapture(path); self.i = -1; self.last = None; self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
    def get(self, idx):
        idx = max(0, min(self.n - 1, idx))
        if idx < self.i or idx - self.i > 60: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx); self.i = idx - 1
        while self.i < idx:
            ok, fr = self.cap.read()
            if not ok: break
            self.i += 1; self.last = fr
        if self.last is None: return np.zeros((H, W, 3), np.float32)
        f = self.last
        if f.shape[1] != W: f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        return cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32)
_RD = {}
def reader(path):
    if path not in _RD:
        for k in list(_RD):
            if k != path and not k.endswith('face43.mp4'): _RD.pop(k).cap.release()
        _RD[path] = Reader(path)
    return _RD[path]

# ---------------- text helpers ----------------
def overlay():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def comp(fr, ov):
    O = np.asarray(ov).astype(np.float32); A = O[..., 3:] / 255
    return fr * (1 - A) + O[..., :3] * A
def shadow_text(d, xy, txt, f, fill, anchor='la', sh=3, sa=170):
    if len(fill) == 4: sa = int(sa * fill[3] / 255)
    if sa > 0: d.text((xy[0] + sh, xy[1] + sh), txt, font=f, fill=(0, 0, 0, sa), anchor=anchor)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)
def typed(txt, u): return txt[:int(len(txt) * cl(u))]

# ---------------- running caption bar (skill 6.3) ----------------
def titlecase(w):
    return ''.join(ch.upper() if i == 0 or (w[i - 1] in '-"(' ) else ch for i, ch in enumerate(w)) if w else w
CHUNKS = []
for e in EV:
    ws = e.get('words') or []
    cur = []
    for i, w in enumerate(ws):
        cur.append(w)
        txt = ' '.join(x['w'] for x in cur)
        end = re.search(r'[.,?!;:]$', w['w']) is not None
        nxt = ws[i + 1]['w'] if i + 1 < len(ws) else ''
        too_long = len(txt + ' ' + nxt) > 38
        weak = re.sub(r'[^a-z]', '', w['w'].lower()) in ('and', 'the', 'of', 'a', 'an', 'to', 'his', 'her', 'in', 'on', 'at', 'with', 'for', 'but', 'who', 'that')
        brk = len(cur) >= 7 or too_long or (end and len(cur) >= 4) or i == len(ws) - 1 or (end and len(cur) >= 2 and too_long)
        if brk and weak and not end and i < len(ws) - 1 and len(cur) > 2:
            CHUNKS.append(dict(eid=e['id'], s=cur[0]['s'] - 0.08, e=cur[-2]['e'] + 0.25, words=list(cur[:-1]))); cur = [cur[-1]]; continue
        if brk:
            CHUNKS.append(dict(eid=e['id'], s=cur[0]['s'] - 0.08, e=cur[-1]['e'] + 0.25, words=list(cur))); cur = []
for i in range(len(CHUNKS) - 1):
    CHUNKS[i]['e'] = min(CHUNKS[i]['e'], CHUNKS[i + 1]['s'] - 0.02)
BARH = int(H * 0.08); CAPW = int(W * 0.03)
NOBAR = {'INTRO', 'DOC', 'END', 'NEXT', 'TITLE'}
CAPS = json.load(open(B + 'caps.json'))
def big_active(t):
    for c in CAPS:
        if c['t'][0] - 0.25 <= t <= c['end'] + 0.2: return c
    return None
def bar_visible(t, shot):
    if shot['kind'] in NOBAR or shot['id'] in ('OPEN',) or shot.get('trailer'): return False
    if shot['kind'] == 'N4' and shot.get('sub') == 1: return False
    if big_active(t): return False
    return True
def draw_caption(d, t, shot):
    if not bar_visible(t, shot): return
    y0 = H - BARH
    d.rectangle((0, y0, W, H), fill=INK + (224,))
    d.rectangle((0, y0, W, y0 + 2), fill=(255, 230, 0, 255))
    sl = int(BARH * math.tan(math.radians(20)))
    d.polygon([(0, y0 + 2), (CAPW, y0 + 2), (CAPW - sl, H), (0, H)], fill=(224, 36, 47, 255))
    d.polygon([(W - CAPW, y0 + 2), (W, y0 + 2), (W, H), (W - CAPW - sl, H)], fill=(224, 36, 47, 255))
    for c in CHUNKS:
        if c['s'] <= t <= c['e']:
            a = min(cl((t - c['s']) / 0.12), cl((c['e'] - t) / 0.12))
            f = font('BarlowCondensed-SemiBold.ttf', int(H * 0.045))
            words = [titlecase(w['w']) for w in c['words']]
            sp = f.getlength(' ')
            def wl(x): return f.getlength(x) + 0.5 * len(x)
            total = sum(wl(x) for x in words) + sp * (len(words) - 1)
            x = W / 2 - total / 2; y = y0 + BARH / 2 + 2
            for w, src in zip(words, c['words']):
                on = src['s'] - 0.03 <= t <= src['e'] + 0.05 or (t > src['s'] and src is c['words'][-1])
                col = (255, 230, 0) if (src['s'] - 0.03 <= t < (src['e'] if src is not c['words'][-1] else c['e'])) else (255, 255, 255)
                for ch in w:
                    d.text((x, y), ch, font=f, fill=col + (int(255 * a),), anchor='lm'); x += f.getlength(ch) + 0.5
                x += sp
            return

# ---------------- big captions (skill 6.4 / 6.4a) ----------------
_HALO = None
def halo():
    global _HALO
    if _HALO is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * 0.40), (yy - H * 0.71) / (H * 0.20))
        _HALO = (np.clip(1 - r, 0, 1) ** 0.9 * 0.70).astype(np.float32)[..., None]
    return _HALO
_WIMG = {}
def word_img(txt, f, col, stroke=3):
    k = (txt, f.size, col, stroke, getattr(f, 'path', ''))
    if k not in _WIMG:
        bb = f.getbbox(txt, stroke_width=stroke); w = bb[2] - bb[0] + 40; h = bb[3] - bb[1] + 40
        im = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.text((20 - bb[0], 20 - bb[1]), txt, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        _WIMG[k] = im
    return _WIMG[k]
def layout(words, f, maxw, per=4):
    lines = [[]]
    for w in words:
        trial = ' '.join(lines[-1] + [w])
        if lines[-1] and (len(lines[-1]) >= per or f.getlength(trial) > maxw): lines.append([w])
        else: lines[-1].append(w)
    return lines[:2]
def big_caption(fr, t):
    c = big_active(t)
    if not c: return fr, 0
    out_a = 1 - cl((t - c['end']) / 0.2)
    if out_a <= 0: return fr, 0
    first = c['t'][0]; vis = cl((t - first + 0.05) / 0.12) * out_a
    fr = fr * (1 - halo() * vis)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shake = 0
    typ = c['type']
    if typ == 'CAP':
        f = MS(104, 900); words = c['text'].split(); lines = layout(words, f, W * 0.82)
        ys = [H * 0.715] if len(lines) == 1 else [H * 0.655, H * 0.775]
        idx = 0
        for li, line in enumerate(lines):
            gap_ = f.getlength(' ') + 14; widths = [f.getlength(w) for w in line]; total = sum(widths) + gap_ * (len(line) - 1); x = W / 2 - total / 2
            for wi, w in enumerate(line):
                tw = c['t'][idx]; key = idx == len(words) - 1
                cx = x + widths[wi] / 2; idx += 1; x += widths[wi] + gap_
                u = t - tw
                if u < -0.02: continue
                if key:
                    sc = 1.15 - 0.15 * eout(u / 0.12); col = (255, 230, 0)
                    if c['tier'] == 'A' and 0 <= u < 2 / 30: shake = 1
                else:
                    sc = 1.05 - 0.05 * eout(u / 0.12); col = (255, 255, 255)
                im = word_img(w, f, col)
                if abs(sc - 1) > 0.005: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
                if key and c['tier'] == 'A' and u < 0.35:
                    fl = 1 - u / 0.35; A_ = np.asarray(im).astype(np.float32); A_[..., :3] = A_[..., :3] + (255 - A_[..., :3]) * 0.6 * fl; im = Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8))
                layer.alpha_composite(im, (int(cx - im.width / 2), int(ys[li] - im.height / 2)))
    elif typ == 'NUM':
        n, unit = c['text'].split('|'); val = int(n); u = (t - (first - 0.85)) / 0.95
        cur = int(round(val * eout(u))) if u < 1 else val
        im = word_img(f'{cur:,}', MS(190, 900), (255, 230, 0), 4); layer.alpha_composite(im, (int(W / 2 - im.width / 2), int(H * 0.64 - im.height / 2)))
        im2 = word_img(unit, MS(50, 900), (255, 255, 255), 3); layer.alpha_composite(im2, (int(W / 2 - im2.width / 2), int(H * 0.78 - im2.height / 2)))
    elif typ in ('QUOTE', 'NAME'):
        u = cl((t - first) / 0.45)
        if typ == 'QUOTE':
            f = PF(82); words = c['text'].split(); lines = layout(words, f, W * 0.8, per=6)
            if len(lines) == 2 and len(lines[1]) == 1: lines = [words[:len(words) // 2 + 1], words[len(words) // 2 + 1:]] if len(words) > 3 else [words]
            tracking = 10 * (1 - eout(u)); ys = [H * 0.715] if len(lines) == 1 else [H * 0.665, H * 0.77]
            for li, line in enumerate(lines):
                txt = ' '.join(line); last = li == len(lines) - 1
                tot = sum(f.getlength(ch) + tracking for ch in txt) + 2 * f.getlength('"')
                x = W / 2 - tot / 2; dd = ImageDraw.Draw(layer)
                if li == 0: dd.text((x, ys[li]), '\u201c', font=f, fill=(224, 36, 47, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255)); x += f.getlength('"') + 6
                keyst = len(txt) - len(line[-1]) if last else 10 ** 6
                for i, ch in enumerate(txt):
                    col = (255, 230, 0) if i >= keyst else (255, 255, 255)
                    dd.text((x, ys[li]), ch, font=f, fill=col + (255,), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255)); x += f.getlength(ch) + tracking
                if last: dd.text((x + 4, ys[li]), '\u201d', font=f, fill=(224, 36, 47, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
            if u < 1: layer = layer.filter(ImageFilter.GaussianBlur(6 * (1 - eout(u))))
        else:
            f = CZ(96, 700); txt = c['text']; tracking = 40 * (1 - eout(u)) + 6
            tot = sum(f.getlength(ch) + tracking for ch in txt) - tracking; x = W / 2 - tot / 2; dd = ImageDraw.Draw(layer)
            for ch in txt:
                dd.text((x, H * 0.715), ch, font=f, fill=(255, 255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255)); x += f.getlength(ch) + tracking
    # deep drop shadow: sharp 3 px offset + wide soft shadow
    A = np.asarray(layer).astype(np.float32); al = A[..., 3:] / 255
    soft = cv2.GaussianBlur(cv2.resize(al, (W // 4, H // 4)), (0, 0), 4); soft = cv2.resize(soft, (W, H))[..., None]
    sharp = np.roll(np.roll(al, 3, 0), 3, 1)
    fr = fr * (1 - 0.55 * soft * vis) ; fr = fr * (1 - 0.8 * sharp * vis)
    fr = fr * (1 - al * vis) + A[..., :3] * al * vis
    if shake: M = np.float32([[1, 0, 6], [0, 1, -4]]); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return fr, shake

# ---------------- element drawers ----------------
def draw_stamp(d, t, s):
    if 'stamp' not in s: return
    u = (t - s['v0'] - 0.25) / 0.8
    if u <= 0: return
    f = SE(40); txt = typed(s['stamp'], u)
    shadow_text(d, (70, 78), txt, f, (240, 228, 200, 255), anchor='lm', sh=2)
    d.line((70, 108, 70 + 60 * eout(u), 108), fill=RED + (255,), width=3)

def draw_name(d, t, s):
    if 'name_tag' not in s: return
    n, role = s['name_tag']; u = eout((t - s['v0'] - 0.4) / 0.5)
    if u <= 0: return
    x, y = 90, H * 0.70
    f1 = CZ(54, 700); f2 = MS(26, 600)
    w = max(f1.getlength(n), f2.getlength(role)) + 60
    d.rectangle((x - 20, y - 50, x - 20 + w * u, y + 62), fill=INK + (int(190 * u),))
    d.rectangle((x - 20, y - 50, x - 14, y + 62), fill=RED + (int(255 * u),))
    if u > 0.5:
        a = int(255 * cl((u - 0.5) / 0.5))
        d.text((x, y), n, font=f1, fill=CREAM + (a,), anchor='ls'); d.text((x, y + 40), role, font=f2, fill=GOLD + (a,), anchor='ls')

def draw_hedge(d, t, s):
    if 'hedge' not in s: return
    a = int(220 * eout((t - s['v0'] - 0.3) / 0.4))
    if a <= 0: return
    f = MS(22, 700); txt = s['hedge']; tw = f.getlength(txt)
    d.rounded_rectangle((W - 90 - tw - 24, 60, W - 90, 100), 4, fill=INK + (int(a * 0.8),), outline=GOLD + (a,), width=1)
    d.text((W - 90 - tw / 2 - 12, 80), txt, font=f, fill=GOLD + (a,), anchor='mm')

def draw_big(d, t, s):
    if not s.get('big'): return
    txt, tb = s['big']; u = t - tb
    if not (-0.05 <= u <= 1.9): return
    k = eout(u / 0.18); fade = 1 - cl((u - 1.55) / 0.35)
    size = int(118 * (1.25 - 0.25 * k)); f = MS(size, 900)
    a = int(255 * k * fade)
    words = txt.split(' '); last = words[-1]; first = ' '.join(words[:-1])
    tw = f.getlength(txt); x = W / 2 - tw / 2; y = H * 0.80
    for ox, oy in ((5, 7),): d.text((x + ox, y + oy), txt, font=f, fill=(0, 0, 0, int(a * 0.7)), anchor='ls')
    if first:
        d.text((x, y), first + ' ', font=f, fill=(255, 255, 255, a), anchor='ls'); x += f.getlength(first + ' ')
    d.text((x, y), last, font=f, fill=YEL + (a,), anchor='ls')

def letterbox(fr, s, t):
    if not s.get('letterbox'): return fr
    h = int(H * 0.11 * eout((t - s['v0']) / 0.5)); fr[:h] = 0; fr[H - h:] = 0; return fr

# ---------------- character intro (skill 6.9) ----------------
_FACEX = {}
def face_x(n):
    if n not in _FACEX:
        img = char(n); g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        cc = cv2.CascadeClassifier('/home/claude/v43/eng/haar/face.xml')
        f = sorted(cc.detectMultiScale(g, 1.1, 6, minSize=(150, 150)), key=lambda r: -r[2] * r[3])
        _FACEX[n] = ((f[0][0] + f[0][2] / 2) / img.shape[1], (f[0][1] + f[0][3] / 2) / img.shape[0]) if len(f) else (0.5, 0.4)
    return _FACEX[n]
def intro(t, s):
    n, hook, name, role = s['char']; u = (t - s['v0']) / max(0.1, s['v1'] - s['v0'])
    fx, fy = face_x(n)
    textside = 'right' if fx < 0.5 else 'left'
    # keep the face away from the text: frame the face on its own third
    img = char(n); h_, w_ = img.shape[:2]; cwf = (W / max(W / w_, H / h_)) / w_
    fxc = fx + cwf * (0.20 if textside == 'right' else -0.20)
    fr = push(img, u, 1.0, 1.04, fx=fxc, fy=0.45)
    xs = np.linspace(0, 1, W)[None, :, None]
    m = np.clip((xs - 0.50) / 0.42, 0, 1) if textside == 'right' else np.clip((0.50 - xs) / 0.42, 0, 1)
    fr = fr * (1 - 0.88 * m ** 1.2)
    ov, d = overlay(); t0 = s['v0']
    x = W * 0.60 if textside == 'right' else W * 0.07
    y = H * 0.40
    a1 = eout((t - t0 - 0.25) / 0.4); a2 = eout((t - t0 - 0.55) / 0.45); a3 = eout((t - t0 - 0.9) / 0.4); a4 = eout((t - t0 - 1.1) / 0.4)
    out = 1 - cl((t - (t0 + 4.6)) / 0.4) if s['v1'] - s['v0'] > 5.2 else 1 - cl((t - (s['v1'] - 0.35)) / 0.35)
    f_hook = MS(28, 700); hk = ' '.join(hook)
    d.text((x, y - 80), hook.replace('', ' ')[1:-1] if False else hook, font=f_hook, fill=YEL + (int(255 * a1 * out),), anchor='ls')
    l1, l2 = name.split('|'); maxw = W * (0.36 if textside == 'right' else 0.40)
    sz = 104
    while sz > 60 and max(CZ(sz, 700).getlength(l1), CZ(sz, 700).getlength(l2)) > maxw: sz -= 4
    fn = CZ(sz, 700)
    if textside == 'right': x = min(x, W - 70 - max(fn.getlength(l1), fn.getlength(l2), MS(30, 600).getlength(role.split(' · ')[0])))
    dy = 12 * (1 - a2)
    shadow_text(d, (x, y + 30 + dy), l1, fn, (255, 255, 255, int(255 * a2 * out)), anchor='ls', sh=4)
    shadow_text(d, (x, y + 30 + sz * 1.06 + dy), l2, fn, (255, 255, 255, int(255 * a2 * out)), anchor='ls', sh=4)
    ly = y + 30 + sz * 1.06 + 38
    d.line((x, ly, x + W * 0.07 * a3, ly), fill=RED + (int(255 * out),), width=3)
    fr_ = MS(30, 600); rl = [role]
    if fr_.getlength(role) > maxw:
        parts = role.split(' · '); rl = [' · '.join(parts[:-1]), parts[-1]]
    for j, r_ in enumerate(rl): d.text((x, ly + 48 + j * 40), r_, font=fr_, fill=(240, 232, 214, int(255 * a4 * out)), anchor='ls')
    return comp(fr, ov)

# ---------------- cards ----------------
def paper(w, h, seed=3):
    rs = np.random.RandomState(seed); base = np.ones((h, w, 3), np.float32) * np.array([226, 212, 182])
    n = cv2.GaussianBlur(rs.rand(h // 8, w // 8).astype(np.float32), (0, 0), 2); n = cv2.resize(n, (w, h))
    base *= (0.92 + 0.12 * n[..., None]); yy, xx = np.mgrid[0:h, 0:w]
    e = np.clip(np.hypot((xx - w / 2) / w, (yy - h / 2) / h) * 1.8, 0, 1) ** 2; base *= (1 - 0.28 * e[..., None])
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
_PAP = {}
def doc_card(fr, t, t0, title, lines, hi_word=None, hi_t=None, source=None, medal=None, medal_red_t=None, stamp_t=None, stamp_txt=None):
    u = eout((t - t0 - 0.15) / 0.45)
    pw, ph = 1080, 640
    key = (pw, ph)
    if key not in _PAP: _PAP[key] = paper(pw, ph)
    pap = _PAP[key].copy(); d = ImageDraw.Draw(pap)
    d.text((70, 80), title, font=SE(34), fill=(60, 40, 30, 255), anchor='ls')
    d.line((70, 98, pw - 70, 98), fill=(120, 60, 50, 200), width=2)
    y = 170; fT = SE(36); el = t - t0 - 0.7
    chars_done = 0
    for ln in lines:
        n = len(ln); k = int(cl((el * 38 - chars_done) / max(1, n)) * n); chars_done += n
        txt = ln[:k]
        if hi_word and hi_t is not None and t >= hi_t and hi_word in ln and k >= ln.index(hi_word) + len(hi_word):
            i0 = ln.index(hi_word); x0 = 70 + fT.getlength(ln[:i0]); x1 = x0 + fT.getlength(hi_word)
            hw = eout((t - hi_t) / 0.35)
            d.rectangle((x0 - 4, y - 34, x0 - 4 + (x1 - x0 + 8) * hw, y + 10), fill=(255, 226, 60, 200))
        d.text((70, y), txt, font=fT, fill=(35, 28, 24, 255), anchor='ls'); y += 62
    if source: d.text((70, ph - 60), source, font=MS(22, 600), fill=(110, 80, 60, int(255 * cl((el - 2) / 0.5))), anchor='ls')
    if stamp_t is not None and t >= stamp_t:
        k = eout((t - stamp_t) / 0.18); sc = 1.6 - 0.6 * k
        st = Image.new('RGBA', (520, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((6, 6, 514, 134), 10, outline=(185, 30, 35, int(220 * k)), width=7)
        sd.text((260, 72), stamp_txt, font=MS(54, 900), fill=(185, 30, 35, int(220 * k)), anchor='mm')
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width * sc), int(st.height * sc)))
        pap.alpha_composite(st, (pw - st.width - 40, ph - st.height - 30))
    pap = pap.rotate(-1.2, expand=True, resample=Image.BICUBIC)
    ov, d2 = overlay()
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((W / 2 - pw / 2 + 20, H / 2 - ph / 2 + 40, W / 2 + pw / 2 + 20, H / 2 + ph / 2 + 40), fill=(0, 0, 0, int(170 * u)))
    ov.alpha_composite(sh.filter(ImageFilter.GaussianBlur(25)))
    y_off = int(80 * (1 - u))
    if u > 0:
        p2 = pap.copy(); A = np.asarray(p2).copy(); A[..., 3] = (A[..., 3] * u).astype(np.uint8); p2 = Image.fromarray(A)
        ov.alpha_composite(p2, (int(W / 2 - p2.width / 2), int(H / 2 - p2.height / 2 + y_off)))
    if medal:
        import livemap as LM
        rim = RED if (medal_red_t is not None and t >= medal_red_t) else GOLD
        m = LM.medallion_img(medal, 70, rim, 0.0).resize((int(LM.medallion_img(medal, 70, rim, 0.0).width / 2),) * 2, Image.LANCZOS)
        a = cl((t - t0 - 0.4) / 0.4)
        if a > 0: ov.alpha_composite(m, (int(W / 2 - pw / 2 - m.width / 2 + 10), int(H / 2 - ph / 2 - m.height / 2 + 20 + y_off)))
    return comp(fr, ov)

def medal(name, r, rim, dim=0.0):
    import livemap as LM
    m = LM.medallion_img(name, r, rim, dim); return m.resize((m.width // 2, m.height // 2), Image.LANCZOS)

def index_card(t, s):
    e = EVD['N5']; t0 = s['v0']; fr = set_bg(12, 0.38)
    ov, d = overlay()
    a = eout((t - t0 - 0.1) / 0.5)
    d.text((W / 2, 150), 'THE BETRAYAL INDEX', font=CZ(70, 700), fill=GOLD + (int(255 * a),), anchor='mm')
    d.line((W / 2 - 220 * a, 196, W / 2 + 220 * a, 196), fill=RED + (int(255 * a),), width=3)
    tm = wtime('N5', 'Marmont'); t25 = wtime('N5', '25'); tdeep = wtime('N5', 'Deep'); ttot = wtime('N5', 'total'); tsec = wtime('N5', 'secret'); tney = wtime('N5', 'Ney'); tlow = wtime('N5', 'far')
    # Marmont row
    if t >= tm - 0.2:
        k = eout((t - tm + 0.2) / 0.4)
        ov.alpha_composite(medal('marmont', 80, RED), (230, int(300 + 20 * (1 - k))))
        d.text((420, 360), 'MARMONT', font=CZ(56, 700), fill=CREAM + (int(255 * k),), anchor='ls')
        d.text((420, 400), 'Duke of Ragusa', font=MS(26, 600), fill=GOLD + (int(255 * k),), anchor='ls')
    if t >= t25 - 0.1:
        u = eout((t - t25 + 0.1) / 0.9); v = int(round(25 * u))
        d.text((1560, 380), f'{v}', font=MS(150, 900), fill=YEL + (255,), anchor='rs'); d.text((1570, 380), '/30', font=MS(60, 800), fill=CREAM + (230,), anchor='ls')
    crit = [('DEEP TRUST', tdeep, 9), ('TOTAL LOSS', ttot, 9), ('SECRET TALKS WITH THE ENEMY', tsec, 7)]
    for i, (lab, tt, sc) in enumerate(crit):
        if tt is None or t < tt - 0.1: continue
        k = eout((t - tt + 0.1) / 0.5); y = 470 + i * 62
        d.text((420, y), lab, font=MS(28, 700), fill=CREAM + (int(255 * k),), anchor='ls')
        d.rectangle((960, y - 22, 960 + 520, y - 4), fill=(60, 55, 50, int(200 * k)))
        d.rectangle((960, y - 22, 960 + 520 * sc / 10 * k, y - 4), fill=RED + (int(255 * k),))
    if tney and t >= tney - 0.2:
        k = eout((t - tney + 0.2) / 0.45); y0 = 690
        d.line((230, y0 - 20, 1690, y0 - 20), fill=(120, 110, 95, int(120 * k)), width=1)
        ov.alpha_composite(medal('ney', 64, GOLD, 0.3), (240, int(y0 + 10 + 16 * (1 - k))))
        d.text((420, y0 + 80), 'NEY', font=CZ(52, 700), fill=CREAM + (int(255 * k),), anchor='ls')
        d.text((420, y0 + 118), 'Paid with his life', font=MS(26, 600), fill=GOLD + (int(255 * k),), anchor='ls')
        if tlow and t >= tlow - 0.1:
            k2 = eout((t - tlow + 0.1) / 0.4)
            d.text((1690, y0 + 95), 'FAR LOWER', font=MS(64, 900), fill=(200, 200, 200, int(255 * k2)), anchor='rs')
    return comp(fr, ov)

def vs_card(t, s):
    t0 = SH_BY['L095']['v0']; u = eout((t - t0) / 0.45)
    L = push(char('marmont'), 0.5 + 0.5 * (t - t0) / 12, 1.0, 1.04, fx=face_x('marmont')[0], fy=0.42)
    R = push(char('ney'), 0.5 + 0.5 * (t - t0) / 12, 1.0, 1.04, fx=face_x('ney')[0], fy=0.42)
    fr = np.zeros((H, W, 3), np.float32)
    off = int(W / 2 * (1 - u))
    lw = W // 2
    fr[:, :lw] = np.roll(L[:, W // 4: W // 4 + lw], -off, axis=1) if off else L[:, W // 4: W // 4 + lw]
    fr[:, lw:] = np.roll(R[:, W // 4: W // 4 + lw], off, axis=1) if off else R[:, W // 4: W // 4 + lw]
    grad = np.clip((np.arange(H) - H * 0.45) / (H * 0.45), 0, 1)[:, None, None]; fr = fr * (1 - 0.8 * grad)
    ov, d = overlay()
    d.rectangle((W / 2 - 3, 0, W / 2 + 3, H * u), fill=RED + (255,))
    a = int(255 * u)
    d.text((W / 2, 110), 'THE REAL TRAITOR?', font=MS(64, 900), fill=YEL + (a,), anchor='mm')
    d.text((W / 4, H - 290), 'MARMONT', font=CZ(84, 700), fill=CREAM + (a,), anchor='mm')
    d.text((3 * W / 4, H - 290), 'NEY', font=CZ(84, 700), fill=CREAM + (a,), anchor='mm')
    th = wtime('L096', 'handed'); tsw = wtime('L097', 'switched'); tc = wtime('L098', 'comments')
    if th and t >= th - 0.1:
        k = eout((t - th + 0.1) / 0.35); d.text((W / 4, H - 220), 'HANDED HIS ARMY TO THE ENEMY', font=MS(32, 700), fill=(255, 110, 110, int(255 * k)), anchor='mm')
    if tsw and t >= tsw - 0.1:
        k = eout((t - tsw + 0.1) / 0.35); d.text((3 * W / 4, H - 220), 'SWITCHED SIDES TWICE', font=MS(32, 700), fill=(255, 110, 110, int(255 * k)), anchor='mm')
    if tc and t >= tc - 0.1:
        k = eout((t - tc + 0.1) / 0.3)
        d.rounded_rectangle((W / 2 - 230, H - 182 - 8 * k, W / 2 + 230, H - 130 - 8 * k), 26, fill=(255, 255, 255, int(235 * k)))
        d.text((W / 2, H - 156 - 8 * k), 'TELL ME IN THE COMMENTS', font=MS(26, 800), fill=(20, 20, 20, int(255 * k)), anchor='mm')
    return comp(fr, ov)

def next_card(t, s):
    t0 = SH_BY['L103']['v0']; img = still('s_pentagon_night')
    fr = push(img, 1.0) * 0.45; fr = cv2.GaussianBlur(fr, (0, 0), 3)
    ov, d = overlay(); u = eout((t - t0) / 0.5)
    d.text((W / 2, H * 0.36), 'NEXT STORY', font=MS(34, 700), fill=GOLD + (int(255 * u),), anchor='mm')
    ta = wtime('L103', 'Ana') or t0
    k = eout((t - ta + 0.1) / 0.5)
    shadow_text(d, (W / 2, H * 0.50), 'ANA MONTES', CZ(130, 700), (255, 255, 255, int(255 * k)), anchor='mm', sh=5)
    d.text((W / 2, H * 0.62), '17 years spying inside the Pentagon', font=PF(44), fill=CREAM + (int(255 * k),), anchor='mm')
    return comp(fr, ov)

def end_board(t, s):
    t0 = SH_BY['L105']['v0']; fr = set_bg(8, 0.5)
    ov, d = overlay(); u = eout((t - t0) / 0.6)
    d.text((W / 2, 130), 'LEGENDS & BETRAYALS', font=CZ(72, 700), fill=GOLD + (int(255 * u),), anchor='mm')
    d.line((W / 2 - 260 * u, 176, W / 2 + 260 * u, 176), fill=RED + (int(255 * u),), width=3)
    # end-screen element slots (YouTube places the video and subscribe button here)
    x0, y0, w, h = 170, 330, 900, 506
    d.text((x0, y0 - 24), 'WATCH NEXT', font=MS(30, 800), fill=CREAM + (int(255 * u),), anchor='ls')
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 12, outline=GOLD + (int(230 * u),), width=3, fill=(0, 0, 0, int(120 * u)))
    cx, cy, r = 1460, 583, 170
    tsub = wtime('L105', 'Subscribe') or t0
    k = eout((t - tsub) / 0.25); pulse = 1 + 0.05 * math.sin(max(0, t - tsub) * 4)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (int(230 * u),), width=3, fill=(0, 0, 0, int(120 * u)))
    if k > 0:
        bw, bh = 330 * pulse, 78 * pulse
        d.rounded_rectangle((cx - bw / 2, cy + r + 40, cx + bw / 2, cy + r + 40 + bh), 10, fill=(204, 0, 0, int(255 * k)))
        d.text((cx, cy + r + 40 + bh / 2), 'SUBSCRIBE', font=MS(38, 800), fill=(255, 255, 255, int(255 * k)), anchor='mm')
    return comp(fr, ov)

def title_card(t, s):
    u = (t - s['v0']) / (s['v1'] - s['v0'])
    fr = np.zeros((H, W, 3), np.float32)
    ov, d = overlay(); a = eout(u / 0.25) * (1 - cl((u - 0.82) / 0.18))
    sz = int(128 * (1.06 - 0.06 * ease(u)))
    shadow_text(d, (W / 2, H * 0.47), "NAPOLEON'S MARSHALS", CZ(sz, 700), GOLD + (int(255 * a),), anchor='mm', sh=5)
    d.text((W / 2, H * 0.58), 'THE MEN WHO BETRAYED AN EMPEROR', font=MS(34, 700), fill=CREAM + (int(230 * a),), anchor='mm')
    return comp(fr, ov)

def split_shot(t, s):
    tj = wtime('L015', 'Joachim'); u = eout((t - tj) / 0.6) if tj else 0
    A = push(still(s['a']), (t - s['v0']) / 8, 1.0, 1.06, fx=0.45)
    if u <= 0: return A
    Bm = push(still(s['b']), (t - tj) / 6, 1.0, 1.06, fx=0.5)
    fr = A.copy(); lw = int(W / 2)
    left = A[:, W // 4: W // 4 + lw]; right = Bm[:, W // 4: W // 4 + lw]
    xsplit = int(W - lw * u)
    fr[:, :] = A * (1 - u) + np.concatenate([left, left], 1)[:, :W] * u if False else A
    fr[:, :lw] = left * u + A[:, :lw] * (1 - u)
    fr[:, xsplit:] = right[:, : W - xsplit]
    ov, d = overlay(); d.rectangle((xsplit - 3, 0, xsplit + 3, H), fill=GOLD + (255,))
    tb = wtime('L015', 'barrel'); ti = wtime('L015', 'innkeeper')
    if tb and t >= tb: d.text((W / 4, 140), "A BARREL-MAKER'S SON", font=MS(36, 800), fill=CREAM + (int(255 * eout((t - tb) / 0.3)),), anchor='mm')
    if ti and t >= ti: d.text((3 * W / 4, 140), "AN INNKEEPER'S SON", font=MS(36, 800), fill=CREAM + (int(255 * eout((t - ti) / 0.3)),), anchor='mm')
    return comp(fr, ov)

def subscribe_pill(d, t, s):
    if s['id'] != 'N1': return
    ts = wtime('N1', 'subscribe')
    if ts is None or t < ts - 0.15: return
    k = eout((t - ts + 0.15) / 0.3); click = cl((t - ts - 0.5) / 0.25)
    col = (204, 0, 0) if click < 1 else (70, 70, 70)
    txt = 'SUBSCRIBE' if click < 1 else 'SUBSCRIBED'
    w = 300; x = W / 2 - w / 2; y = H * 0.70 + 30 * (1 - k)
    d.rounded_rectangle((x, y, x + w, y + 70), 10, fill=col + (int(240 * k),))
    d.text((W / 2, y + 35), txt, font=MS(34, 800), fill=(255, 255, 255, int(255 * k)), anchor='mm')

# ---------------- shot dispatch ----------------
SH_BY = {s['id']: s for s in SH}
FACEF = json.load(open(B + 'face/facefiles.json'))
FIN0 = SH_BY['L090']['v0']
N4 = EVD['N4']; N4CUT = []
for i in range(len(N4['subs']) - 1):
    N4CUT.append((N4['subs'][i]['e'] + N4['subs'][i + 1]['s']) / 2)

def visual(t, s, idx):
    k = s['kind']; u = (t - s['v0']) / max(0.1, s['v1'] - s['v0'])
    if k == 'CLIP':
        if s['id'] == 'OPEN':
            fr = reader(B + f"cp/{s['id']}.mp4").get(int((t - s['v0']) * FPS))
            fl = max(0.0, 1 - abs(t - 2.75) / 0.18) if t < 2.95 else 0
            return fr * (1 - fl * 0.92) + 235 * fl * 0.92
        fr = reader(B + f"cp/{s['id']}.mp4").get(int((t - s['v0']) * FPS))
        z = 1.0 + 0.04 * ease(u); M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if k == '3D':
        dirs = [(0.03, -0.01), (-0.03, 0.0), (0.0, -0.02), (0.025, 0.01)]
        dx, dy = dirs[idx % 4]
        return push(still(s['name']), u, 1.0, 1.08, dx=dx, dy=dy)
    if k == 'MAP':
        tm = t - (s['w0'] - 0.5)
        fr = reader(PI + f"maps/out/{s['name']}.mp4").get(int(max(0, tm) * FPS))
        if s.get('still_intro'):
            ti = t - s['v0']
            if ti < 2.1:
                st = push(still(s['still_intro']), ti / 2.1, 1.0, 1.12)
                k2 = cl((ti - 1.6) / 0.5); return st * (1 - k2) + fr * k2
        return fr
    if k == 'FINALE':
        return reader(PI + 'maps/out/map_FINALE.mp4').get(int((t - FIN0) * FPS))
    if k == 'FACE':
        ff = FACEF[s['id']]
        raw = reader(B + ff['file']).get(int(round((t - ff['start'] + ff['lag']) * 30)))
        z, cx, cy = s['cam']; out = F41.comp(raw.astype(np.uint8), z, cx, cy, t).astype(np.float32)
        g = out.mean(-1, keepdims=True); out = (g + (out - g) * 0.84) * np.array([0.97, 1.0, 1.03])
        if s.get('bw'): g = out.mean(-1, keepdims=True); out = np.repeat(g, 3, -1) * 1.05
        return out
    if k == 'INTRO': return intro(t, s)
    if k == 'SPLIT': return split_shot(t, s)
    if k == 'DOC':
        bg = reader(B + 'cp_bg_treaty.mp4').get(int((t - s['v0']) * FPS)) * 0.35
        ts = wtime('L032', 'signed'); tc = wtime('L032', 'crown')
        return doc_card(bg, t, s['v0'], 'TREATY · NAPLES · 11 JANUARY 1814',
                        ['Joachim Murat, King of Naples,', 'joins Austria against Napoleon.', 'In return, Austria guarantees', 'that Murat keeps his crown.'],
                        hi_word='keeps his crown.', hi_t=tc, medal='murat', medal_red_t=ts, stamp_t=ts, stamp_txt='SIGNED')
    if k == 'N4':
        sub = 0 if t < N4CUT[0] else (1 if t < N4CUT[2] else 2); s['sub'] = sub
        if sub == 0:
            s0 = s['v0']; return push(still('s_nap_will'), (t - s0) / max(0.1, N4CUT[0] - s0), 1.0, 1.07)
        if sub == 1:
            bg = set_bg(10, 0.35)
            tm = wtime('N4', "Marmont's")
            return doc_card(bg, t, N4CUT[0], "NAPOLEON'S WILL · SAINT HELENA · 1821",
                            ['"...due to the treason of Marmont,', 'Augereau, Talleyrand and La Fayette.', 'I forgive them."'],
                            hi_word='Marmont,', hi_t=tm, source='Last will and testament of Napoleon, 15 April 1821')
        return push(char('ney'), (t - N4CUT[2]) / max(0.1, s['v1'] - N4CUT[2]), 1.02, 1.10, fx=face_x('ney')[0], fy=0.42)
    if k == 'INDEX': return index_card(t, s)
    if k == 'VS': return vs_card(t, s)
    if k == 'NEXT': return next_card(t, s)
    if k == 'END': return end_board(t, s)
    if k == 'TITLE': return title_card(t, s)
    raise SystemExit('kind ' + k)

def frame(t):
    i = next(j for j, s in enumerate(SH) if s['v0'] <= t < s['v1'] or j == len(SH) - 1)
    s = SH[i]
    fr = visual(t, s, i)
    fr = letterbox(fr, s, t)
    ov, d = overlay()
    CARDZ = {'INDEX', 'END', 'DOC', 'NEXT', 'VS'}
    if s['kind'] in CARDZ or (s['kind'] == 'N4' and s.get('sub') == 1):
        t0c = SH_BY['L095']['v0'] if s['kind'] == 'VS' else (N4CUT[0] if s['kind'] == 'N4' else (SH_BY['L103']['v0'] if s['kind'] == 'NEXT' else (SH_BY['L105']['v0'] if s['kind'] == 'END' else s['v0'])))
        z = 1.0 + 0.0035 * (t - t0c)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    draw_stamp(d, t, s); draw_name(d, t, s); draw_hedge(d, t, s); subscribe_pill(d, t, s)
    fr = comp(fr, ov)
    fr, _ = big_caption(fr, t)
    ov2, d2 = overlay(); draw_caption(d2, t, s); fr = comp(fr, ov2)
    return np.clip(fr, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if len(sys.argv) > 4 and sys.argv[4] == 'png':
        cv2.imwrite(out, cv2.cvtColor(frame(f0 / FPS), cv2.COLOR_RGB2BGR)); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(f / FPS).tobytes())
        if f % 300 == 0: print(out, f, flush=True)
    p.stdin.close(); p.wait()
