"""Video 43 v4 renderer (skill 5.1/5.8a/5.9/3.9): one idea = one scene, devices, side stage, character voices.
usage: python3 render4.py <f0> <f1> <out.mp4> | python3 render4.py <frame> 0 <out.png> png"""
import sys, json, math, os, re, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/v43/pilot/build')
import render as R
from render import (W, H, FPS, cl, ease, eout, MS, CZ, SE, PF, font, push, overlay, comp, shadow_text, typed,
                    word_img, layout, halo, paper, doc_card, medal, intro, char, face_x, set_bg, GOLD, RED, YEL, CREAM, INK)
PI = '/home/claude/v43/pilot/'; B = PI + 'build/'
SH = json.load(open(B + 'shots4.json'))
T4 = json.load(open(B + 'timeline4.json')); EV = T4['events']; EVD = {e['id']: e for e in EV}
VOI = {v['id']: v for v in T4['voices']}; VBYHOST = {v['host']: v for v in T4['voices']}
TMAP = json.load(open(B + 'tmap4.json'))
def M4(t):
    for a, b, o in TMAP:
        if a <= t <= b: return o + (t - a)
    return t
# legacy helpers read EVD / SH_BY from render.py: point them at the new clock
R.EVD = EVD
FIRST = {}
for s in SH: FIRST.setdefault(s['id'], s)
R.SH_BY = {k: dict(v0=v['v0'], v1=v['v1']) for k, v in FIRST.items()}
R.FIN0 = FIRST['L090']['v0']
_nc = [x for x in SH if x['id'] == 'L102' and x['asset'] == 'next card']
if _nc: R.SH_BY['L103'] = dict(v0=_nc[0]['v0'], v1=R.SH_BY['L103']['v1'])
def wtime(eid, w, nth=0):
    hits = [x['s'] for x in EVD[eid].get('words', []) if re.sub(r"[^a-z0-9']", '', x['w'].lower()).startswith(w.lower())]
    return hits[nth] if len(hits) > nth else None
OLDSH = json.load(open(B + 'shots.json')); OLDEV = {e['id']: e for e in json.load(open(B + 'timeline.json'))}

# ---------------- media ----------------
CLIPD = '/home/claude/v43/eng/clips/'; V4D = PI + 'v4assets/'
def clip_path(a): return V4D + a + '.mp4' if os.path.exists(V4D + a + '.mp4') else CLIPD + a + '.mp4'
class Rd:
    def __init__(s, p):
        s.cap = cv2.VideoCapture(p); s.i = -1; s.last = None; s.n = int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.fps = s.cap.get(cv2.CAP_PROP_FPS) or 24
    def get(s, idx):
        idx = max(0, min(s.n - 1, idx))
        if idx < s.i or idx - s.i > 40: s.cap.set(cv2.CAP_PROP_POS_FRAMES, idx); s.i = idx - 1
        while s.i < idx:
            ok, fr = s.cap.read()
            if not ok: break
            s.i += 1; s.last = fr
        return s.last
_RD = {}
def rd(p):
    if p not in _RD:
        if len(_RD) > 6:
            k = next(iter(_RD)); _RD.pop(k).cap.release()
        _RD[p] = Rd(p)
    return _RD[p]
_IMG = {}
def img(name):
    for p in (PI + 'stills/scene/' + name + '.png', PI + 'stills/scene/' + name + '.jpg', name):
        if os.path.exists(p):
            if p not in _IMG: _IMG[p] = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
            return _IMG[p]
    raise SystemExit('missing still ' + name)

def warp_cover(src, z, fx, fy, interp=cv2.INTER_CUBIC):
    h, w = src.shape[:2]; base = max(W / w, H / h); s = base * z
    cx, cy = w * fx, h * fy; cw, ch = W / s, H / s
    x0 = min(max(cx - cw / 2, 0), w - cw); y0 = min(max(cy - ch / 2, 0), h - ch)
    Mx = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(src, Mx, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
def sharpen(fr8):
    bl = cv2.GaussianBlur(fr8, (0, 0), 1.6); return cv2.addWeighted(fr8, 1.55, bl, -0.55, 0)

MOVES = [(1.0, 1.06, 0.5, 0.45, 0.02, 0), (1.06, 1.0, 0.5, 0.45, 0, 0), (1.02, 1.08, 0.48, 0.42, 0.03, -0.01),
         (1.03, 1.10, 0.42, 0.45, 0.06, 0), (1.10, 1.03, 0.58, 0.45, -0.06, 0), (1.0, 1.08, 0.5, 0.38, 0, 0.02)]
def clip_frame(s, t, a=None, off=0.0, idx=0):
    a = a or s['asset']; r = rd(clip_path(a)); D = r.n / r.fps; L = s['v1'] - s['v0']
    u = t - s['v0']
    if s.get('trailer') and a in ('m05_cavalry', 'm03_snow'): off = 1.0
    off = max(off, {'v_cossacks': 1.6}.get(a, 0.0))
    avail = D - off - 0.05; sp = min(1.0, max(0.78, avail / max(L, 0.1)))
    st = off + u * sp
    if st > D - 0.05: st = D - 0.05 - (st - (D - 0.05))  # never freeze: play back
    fr = r.get(int(st * r.fps))
    if fr is None: return np.zeros((H, W, 3), np.uint8)
    fr = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    z0, z1, fx, fy, dx, dy = MOVES[idx % len(MOVES)]; k = ease(u / max(L, 0.1))
    out = warp_cover(fr, z0 + (z1 - z0) * k, fx + dx * k, fy + dy * k)
    return sharpen(out)
def still_frame(s, t, a=None, idx=0, zz=None):
    a = a or s['asset']; L = s['v1'] - s['v0']; k = ease((t - s['v0']) / max(L, 0.1))
    z0, z1, fx, fy, dx, dy = zz or MOVES[(idx + 2) % len(MOVES)]
    src = img(a); return warp_cover(src, z0 + (z1 - z0) * k, fx + dx * k, fy + dy * k, cv2.INTER_AREA if src.shape[1] > 2600 else cv2.INTER_CUBIC)

# ---------------- colour script (5.9) ----------------
ACTS = [(0, 80, (0.96, 1.0, 1.06)), (80, 150, (1.05, 1.01, 0.93)), (150, 250, (0.96, 0.99, 1.05)), (250, 395, (0.95, 0.98, 1.06)),
        (395, 413, (0.92, 0.95, 1.0)), (413, 520, (1.03, 1.0, 0.95)), (520, 565, (0.94, 0.97, 1.05)), (565, 700, (1.02, 1.0, 0.97))]
def grade(fr8, t):
    g = next(x[2] for x in ACTS if x[0] <= t < x[1]) if t < 700 else (1, 1, 1)
    lut = [np.clip(np.arange(256) * gg, 0, 255).astype(np.uint8) for gg in g]
    return cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(fr8), lut)])

# ---------------- shared graphic bits ----------------
_VIG = None
def vignette(fr, k=0.55):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.62))
        _VIG = np.clip(1 - 0.9 * np.clip(r - 0.35, 0, 1) ** 1.4, 0, 1).astype(np.float32)[..., None]
    return fr * (1 - k + k * _VIG)
_BG = {}
def board_bg():
    if 'board' not in _BG:
        rs = np.random.RandomState(7); n = cv2.GaussianBlur(rs.rand(H // 4, W // 4).astype(np.float32), (0, 0), 1.2); n = cv2.resize(n, (W, H))
        base = np.dstack([46 + 26 * n, 33 + 18 * n, 24 + 12 * n]).astype(np.float32)
        _BG['board'] = vignette(base, 0.8)
    return _BG['board'].copy()
def desk_bg():
    if 'desk' not in _BG: _BG['desk'] = vignette(set_bg(14, 0.30), 0.7)
    return _BG['desk'].copy()
_COIN = {}
COIN18 = ['BERTHIER', 'MURAT', 'MONCEY', 'JOURDAN', 'MASSÉNA', 'AUGEREAU', 'BERNADOTTE', 'SOULT', 'BRUNE', 'LANNES', 'MORTIER', 'NEY',
          'DAVOUT', 'BESSIÈRES', 'KELLERMANN', 'LEFEBVRE', 'PÉRIGNON', 'SÉRURIER']
PORT = {'MURAT': 'murat', 'BERNADOTTE': 'bernadotte', 'NEY': 'ney', 'MARMONT': 'marmont', 'NAPOLEON': 'napoleon'}
def coin(name, r, state='gold'):
    """gold (loyal) / red (turned) / white (royalist) / dark: portrait medallion for the 4, struck coin for the rest"""
    k = (name, r, state)
    if k in _COIN: return _COIN[k]
    rim = {'gold': GOLD, 'red': RED, 'white': (235, 235, 240), 'dark': (90, 80, 70)}[state]
    if name in PORT:
        im = medal(PORT[name], r, rim, 0.55 if state == 'dark' else 0.0)
    else:
        S = 3; R_ = r * S; sz = R_ * 2 + 12 * S
        im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = sz // 2
        base = {'gold': (176, 136, 62), 'red': (150, 40, 40), 'white': (205, 205, 210), 'dark': (70, 64, 56)}[state]
        for i in range(R_, 0, -2):
            f = 0.75 + 0.45 * (1 - i / R_); d.ellipse((c - i, c - i, c + i, c + i), fill=tuple(int(min(255, v * f)) for v in base) + (255,))
        d.ellipse((c - R_, c - R_, c + R_, c + R_), outline=rim + (255,), width=4 * S)
        d.ellipse((c - R_ * 0.78, c - R_ * 0.78, c + R_ * 0.78, c + R_ * 0.78), outline=(60, 40, 20, 140), width=S)
        nm = name if len(name) < 9 else name[:9]
        f = CZ(int(R_ * 0.30), 700)
        while f.getlength(nm) > R_ * 1.4: f = CZ(int(f.size * 0.9), 700)
        d.text((c, c), nm, font=f, fill=(40, 26, 12, 255), anchor='mm')
        im = im.resize((sz // S, sz // S), Image.LANCZOS)
    _COIN[k] = im; return im
def paste(ov, im, cx, cy, a=1.0, sc=1.0):
    if a <= 0: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if a < 0.999:
        A = np.asarray(im).copy(); A[..., 3] = (A[..., 3] * a).astype(np.uint8); im = Image.fromarray(A)
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def stamp_img(txt, col=(200, 30, 36), size=64, rot=-8):
    f = MS(size, 900); tw = f.getlength(txt); st = Image.new('RGBA', (int(tw + 70), int(size * 1.7)), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((5, 5, st.width - 5, st.height - 5), 10, outline=col + (235,), width=7)
    sd.text((st.width / 2, st.height / 2), txt, font=f, fill=col + (235,), anchor='mm')
    return st.rotate(rot, expand=True, resample=Image.BICUBIC)
def stamp_at(ov, t, t0, txt, cx, cy, size=64, col=(200, 30, 36), rot=-8):
    if t < t0: return
    k = eout((t - t0) / 0.16); paste(ov, stamp_img(txt, col, size, rot), cx, cy, k, 1.7 - 0.7 * k)
def label(d, xy, txt, f, col, a=1.0, anchor='mm', sh=3):
    if a <= 0: return
    shadow_text(d, xy, txt, f, col[:3] + (int(255 * a),), anchor=anchor, sh=sh)
def tracker(d, n, t, t_on=None):
    """roadmap tracker (5.9): BETRAYAL n OF 4, top right"""
    x, y = W - 80, 70; f = MS(28, 800)
    d.rounded_rectangle((x - 360, y - 32, x, y + 32), 6, fill=INK + (210,), outline=GOLD + (220,), width=2)
    d.text((x - 340, y), 'BETRAYAL', font=f, fill=CREAM + (255,), anchor='lm')
    k = 1 if t_on is None else eout((t - t_on) / 0.25)
    num = n if (t_on is None or t >= t_on) else n - 1
    d.text((x - 128, y), f'{num}', font=MS(40, 900), fill=(RED if k > 0.5 and t_on else YEL) + (255,), anchor='mm')
    d.text((x - 100, y), 'OF 4', font=f, fill=CREAM + (255,), anchor='lm')

# ---------------- evidence board (the betrayal web) ----------------
BPOS = {'NAPOLEON': (960, 540), 'BERNADOTTE': (520, 300), 'MURAT': (1400, 300), 'MARMONT': (520, 790), 'NEY': (1400, 790)}
ORDER = ['BERNADOTTE', 'MURAT', 'MARMONT', 'NEY']
WHITE_OK = {'MARMONT', 'NEY'}
def board(t, s, red=0, turning=None, t_turn=None, only=None, glow=None, tremble=0.0, fray=None, white=False, title=None):
    fr = board_bg(); ov, d = overlay(); u = t - s['v0']
    names = only or ORDER
    for i, n in enumerate(names):
        x0, y0 = BPOS['NAPOLEON']; x1, y1 = BPOS[n]
        isred = ORDER.index(n) < red or (n == turning and t_turn is not None and t >= t_turn)
        col = RED if isred else (GOLD if not (white and n in WHITE_OK) else (230, 230, 235))
        wd = 5
        if n == glow: col = (255, 214, 120); wd = 7 + int(3 * (0.5 + 0.5 * math.sin(u * 6)))
        jit = tremble * math.sin(u * 40 + i) * 4
        if n == fray: jit = 6 * math.sin(u * 23); col = (230, 120, 60)
        pts = []
        for k in range(21):
            a_ = k / 20; sag = math.sin(a_ * math.pi) * (18 + jit)
            pts.append((x0 + (x1 - x0) * a_, y0 + (y1 - y0) * a_ + sag))
        draw_len = eout((u - 0.1 - 0.12 * i) / 0.4) if not s.get('nodraw') else 1
        npt = max(2, int(21 * draw_len))
        d.line(pts[:npt], fill=(0, 0, 0, 120), width=wd + 4); d.line(pts[:npt], fill=col + (255,), width=wd)
        if n == turning and t_turn and 0 <= t - t_turn < 0.3:
            k = 1 - (t - t_turn) / 0.3; mx, my = pts[10]; d.ellipse((mx - 60 * k, my - 60 * k, mx + 60 * k, my + 60 * k), outline=(255, 240, 220, int(255 * k)), width=4)
    paste(ov, coin('NAPOLEON', 92, 'gold'), *BPOS['NAPOLEON'])
    for i, n in enumerate(names):
        st = 'red' if (ORDER.index(n) < red or (n == turning and t_turn and t >= t_turn)) else ('white' if white and n in WHITE_OK else 'gold')
        a = eout((u - 0.05 * i) / 0.3) if not s.get('nodraw') else 1
        cx, cy = BPOS[n]; paste(ov, coin(n, 74, st), cx, cy, a)
        label(d, (cx, cy + 92), n, MS(26, 800), CREAM, a)
    if title: label(d, (W / 2, 90), title, CZ(48, 700), GOLD, eout(u / 0.4))
    return fr, ov, d

# ---------------- devices ----------------
def dev(t, s, idx):
    a = s['asset']; u = t - s['v0']; L = s['v1'] - s['v0']; i = s['id']
    if a.startswith('board') and a != 'board flip':
        n = int(a.split()[-1]); nm = ORDER[n - 1]; tt = s['v0'] + 0.9
        fr, ov, d = board(t, s, red=n - 1, turning=nm, t_turn=tt, title='SO FAR: THREE OF FOUR HAVE TURNED' if n == 3 else None)
        tracker(d, n, t, tt); stamp_at(ov, t, tt + 0.15, 'BETRAYED', BPOS[nm][0], BPOS[nm][1] + 150, 40)
        if n == 4: stamp_at(ov, t, tt + 0.7, 'TWICE', BPOS[nm][0] + 230, BPOS[nm][1] + 20, 38, rot=6)
        return comp(fr, ov)
    if a == 'web':
        tp = wtime('L024', 'problem') or s['v1']
        fr, ov, d = board(t, s, tremble=1.0 if t >= tp else 0.0, title='EVERYTHING CAME FROM ONE MAN')
        return comp(fr, ov)
    if a == 'family web':
        fr, ov, d = board(t, s, red=1, fray='MURAT', title='FAMILY'); return comp(fr, ov)
    if a == 'web pulse':
        s2 = dict(s); fr, ov, d = board(t, s2, only=['MARMONT'], glow='MARMONT')
        label(d, (W / 2 + 420, 760), 'OLDEST FRIEND', MS(64, 900), YEL, eout((u - 0.6) / 0.3))
        label(d, (W / 2 + 420, 830), 'SINCE TOULON · 1793', MS(32, 700), CREAM, eout((u - 0.9) / 0.3))
        return comp(fr, ov)
    if a == 'board flip':
        s2 = dict(s, nodraw=1); tw = s['v0'] + 0.6
        fr, ov, d = board(t, s2, red=2, white=t >= tw)
        label(d, (W / 2, 90), 'LOYAL TO KING LOUIS XVIII', CZ(46, 700), (235, 235, 240), eout((t - tw) / 0.3))
        return comp(fr, ov)
    if a in ('marshal board', 'mystery board'):
        fr = board_bg() if a == 'marshal board' else (clip_frame(s, t, 'h05_marshals').astype(np.float32) * 0.35)
        ov, d = overlay()
        for k, nm in enumerate(COIN18):
            r_, c_ = divmod(k, 6); cx = 360 + c_ * 240; cy = 300 + r_ * 230
            tk = 0.15 + k * (min(1.6, L - 0.8) / 18)
            if u < tk: continue
            kk = eout((u - tk) / 0.14)
            paste(ov, coin(nm, 78), cx, cy - 40 * (1 - kk), kk, 1.25 - 0.25 * kk)
        if a == 'marshal board':
            cnt = min(18, int(cl((u - 0.15) / min(1.6, L - 0.8)) * 18 + 0.999))
            label(d, (W / 2, 110), f'{cnt}', MS(96, 900), YEL); label(d, (W / 2, 175), 'MARSHALS OF THE EMPIRE', MS(32, 800), CREAM, eout((u - 0.3) / 0.3))
        else:
            fr = fr * (1 - 0.5 * cl((u - 1.8) / 0.3))
        return comp(fr, ov)
    if a == 'loyalty meter':
        fr = board_bg(); ov, d = overlay()
        for k, nm in enumerate(COIN18):
            cx = 140 + k * 97; st = 'red' if nm in ('BERNADOTTE', 'MURAT') else 'gold'
            paste(ov, coin(nm, 44, st), cx, 560 + 10 * math.sin(u * 3 + k) * (st == 'gold') * 0.3, eout((u - k * 0.04) / 0.25))
        label(d, (W / 2, 380), 'THE LOYALTY OF HIS MARSHALS', CZ(50, 700), GOLD, eout(u / 0.4))
        label(d, (W / 2, 700), 'STILL STANDING WITH HIM?', MS(30, 800), CREAM, eout((u - 0.8) / 0.4))
        return comp(fr, ov)
    if a == 'countdown':
        fr = clip_frame(s, t, 'h08_crown', off=1.7).astype(np.float32) * 0.42; ov, d = overlay()
        days = ['4', '5', '6']; k = min(2, int(u / (L / 3.2))); cx, cy = W / 2, H / 2 - 20
        d.rounded_rectangle((cx - 170, cy - 200, cx + 170, cy + 170), 14, fill=(236, 228, 210, 245))
        d.rectangle((cx - 170, cy - 200, cx + 170, cy - 120), fill=(170, 30, 36, 255))
        d.text((cx, cy - 160), 'APRIL 1814', font=MS(40, 900), fill=(255, 255, 255, 255), anchor='mm')
        d.text((cx, cy + 30), days[k], font=CZ(210, 700), fill=(30, 24, 20, 255), anchor='mm')
        if k == 2: stamp_at(ov, t, s['v0'] + 2 * L / 3.2 + 0.2, 'ABDICATION', cx + 40, cy + 120, 44)
        return comp(fr, ov)
    if a in ('roadmap', 'open loop'):
        fr = desk_bg(); ov, d = overlay()
        for k in range(4):
            cx = 330 + k * 420; cy = 560; tk = 0.1 + 0.35 * k if a == 'roadmap' else -1
            if u < tk: continue
            kk = eout((u - tk) / 0.3) if a == 'roadmap' else 1
            env = Image.new('RGBA', (330, 230), (0, 0, 0, 0)); ed = ImageDraw.Draw(env)
            ed.rectangle((0, 0, 330, 230), fill=(214, 198, 166, 255)); ed.polygon([(0, 0), (165, 120), (330, 0)], fill=(196, 178, 144, 255))
            ed.ellipse((140, 95, 190, 145), fill=(150, 24, 28, 255))
            glow = a == 'open loop' and k == 3
            if glow:
                gl = 0.5 + 0.5 * math.sin(u * 5); d.rounded_rectangle((cx - 190, cy - 140, cx + 190, cy + 140), 12, outline=(230, 40, 40, int(200 * gl)), width=8)
            paste(ov, env, cx, cy + 80 * (1 - kk), kk)
            label(d, (cx, cy + 165), ['?', '?', '?', '?'][k], MS(54, 900), RED if glow else CREAM, kk)
        tracker(d, 0, t) if a == 'roadmap' else None
        label(d, (W / 2, 200), 'FOUR MEN · FOUR BETRAYALS' if a == 'roadmap' else 'ONE OF THEM PAID WITH HIS LIFE', CZ(50, 700), GOLD, eout((u - 0.3) / 0.4))
        return comp(fr, ov)
    if a == 'crown climb':
        fr = clip_frame(s, t, 'a05_murat_king', off=2.2).astype(np.float32) * 0.35; ov, d = overlay()
        k = eout((u - 0.2) / 0.8); cx = W / 2
        cr = [(cx - 230, 700), (cx - 250, 470), (cx - 125, 580), (cx, 430), (cx + 125, 580), (cx + 250, 470), (cx + 230, 700)]
        d.polygon(cr, fill=(214, 170, 70, 255), outline=(255, 230, 160, 255)); d.rectangle((cx - 230, 700, cx + 230, 750), fill=(190, 150, 60, 255))
        for jx in (-160, 0, 160): d.ellipse((cx + jx - 18, 707, cx + jx + 18, 743), fill=(170, 30, 40, 255))
        paste(ov, coin('MURAT', 110), cx, 980 - 640 * k)
        label(d, (cx, 850), 'KING OF NAPLES', CZ(72, 700), YEL, eout((u - 1.0) / 0.3))
        return comp(fr, ov)
    if a == 'title stack':
        fr = board_bg(); ov, d = overlay(); tl = [('BERNADOTTE', 'PRINCE'), ('MURAT', 'KING'), ('NEY', 'PRINCE'), ('MARMONT', 'DUKE')]
        for k, (n, ti) in enumerate(tl):
            cx = 330 + k * 420; paste(ov, coin(n, 90), cx, 520, eout((u - 0.05 * k) / 0.2)); label(d, (cx, 640), n, MS(28, 800), CREAM)
            stamp_at(ov, t, s['v0'] + 0.25 + 0.38 * k, ti, cx, 420, 44)
        return comp(fr, ov)
    if a == 'icon drain':
        fr = still_frame(s, t, 's_snow_dead').astype(np.float32) * 0.30; ov, d = overlay()
        rs = np.random.RandomState(3)
        for k in range(360):
            cx = 120 + (k % 30) * 57 + rs.randint(-6, 6); cy = 260 + (k // 30) * 50
            dead = rs.rand() < 0.83; a_ = 1.0 if not dead else 1 - 0.85 * cl((u - 0.3 - rs.rand() * 0.9) / 0.5)
            col = (235, 228, 210) if not dead else (150, 160, 175)
            d.ellipse((cx - 6, cy - 18, cx + 6, cy - 6), fill=col + (int(220 * a_),)); d.rectangle((cx - 7, cy - 5, cx + 7, cy + 16), fill=col + (int(220 * a_),))
        return comp(fr, ov)
    if a == 'reminder':
        st = still_frame(s, t, 's_murat_inn', zz=(1.08, 1.0, 0.5, 0.45, 0, 0)).astype(np.float32)
        g = st.mean(-1, keepdims=True); fr = (g * np.array([1.05, 0.95, 0.8])) * 0.85; ov, d = overlay()
        label(d, (W / 2, 200), "THE INNKEEPER'S SON", CZ(60, 700), CREAM, eout((u - 0.15) / 0.3))
        kc = eout((u - 1.4) / 0.4)
        if kc > 0: paste(ov, coin('MURAT', 90), W / 2, 560, kc); label(d, (W / 2, 690), 'KING OF NAPLES', CZ(52, 700), YEL, kc)
        k2 = eout((u - 2.4) / 0.3)
        if k2 > 0: label(d, (W / 2, 780), 'WHAT WOULD HE DO TO KEEP IT?', MS(34, 800), RED, k2)
        return comp(fr, ov)
    if a == 'condition card':
        fr = still_frame(s, t, 's_child_portrait', zz=(1.08, 1.16, 0.5, 0.4, 0, 0)).astype(np.float32)
        return fr
    if a == 'shield':
        fr = map_frame(s, t, 'map_L046', 'L046').astype(np.float32) * 0.32; ov, d = overlay()
        k = eout((u - 0.2) / 0.35); cx, cy = W / 2, H / 2 - 20; sc = 1.4 - 0.4 * k
        pts = [(cx - 110 * sc, cy - 130 * sc), (cx + 110 * sc, cy - 130 * sc), (cx + 110 * sc, cy + 10 * sc), (cx, cy + 150 * sc), (cx - 110 * sc, cy + 10 * sc)]
        d.polygon(pts, fill=(60, 70, 90, int(235 * k)), outline=GOLD + (int(255 * k),)); d.line(pts + [pts[0]], fill=GOLD + (int(255 * k),), width=6)
        label(d, (cx, cy - 20), 'VI', CZ(90, 700), GOLD, k)
        label(d, (cx, cy + 200), 'THE SIXTH CORPS', MS(44, 900), CREAM, eout((u - 0.5) / 0.3))
        label(d, (cx, cy + 250), 'BETWEEN NAPOLEON AND THE ENEMY', MS(28, 700), GOLD, eout((u - 0.8) / 0.3))
        return comp(fr, ov)
    if a == 'scales':
        fr = board_bg(); ov, d = overlay(); tilt = 0.22 * eout((u - 0.8) / 0.9); cx, cy = W / 2, 330
        d.line((cx, cy - 40, cx, 820), fill=GOLD + (255,), width=10); d.polygon([(cx - 120, 840), (cx + 120, 840), (cx, 800)], fill=GOLD + (255,))
        lx, ly = cx - 420 * math.cos(tilt), cy - 420 * math.sin(tilt); rx, ry = cx + 420 * math.cos(tilt), cy + 420 * math.sin(tilt)
        d.line((lx, ly, rx, ry), fill=GOLD + (255,), width=9)
        for px, py, txt, col in ((lx, ly, 'LOYALTY', CREAM), (rx, ry, 'EVERYTHING HE OWNS', YEL)):
            d.line((px - 140, py + 230, px, py), fill=GOLD + (200,), width=3); d.line((px + 140, py + 230, px, py), fill=GOLD + (200,), width=3)
            d.chord((px - 170, py + 170, px + 170, py + 290), 0, 180, fill=(150, 116, 50, 255))
            label(d, (px, py + 330), txt, MS(40, 900), col)
        paste(ov, coin('NAPOLEON', 56), lx, ly + 190); paste(ov, coin('MARMONT', 56), rx - 70, ry + 190)
        d.text((rx + 60, ry + 195), 'DUKE · FORTUNE · ARMY', font=MS(20, 800), fill=CREAM + (220,), anchor='mm')
        return comp(fr, ov)
    if a == 'subscribe':
        fr = still_frame(s, t, 's_marmont_empty_tent', zz=(1.06, 1.1, 0.5, 0.45, 0, 0)).astype(np.float32) * 0.6; ov, d = overlay()
        ts = wtime('N1', 'subscribe') or s['v0']; k = eout((t - ts + 0.15) / 0.3); click = cl((t - ts - 0.6) / 0.2)
        col = (204, 0, 0) if click < 1 else (70, 70, 70); txt = 'SUBSCRIBE' if click < 1 else 'SUBSCRIBED ✓'
        w = 380; x = W / 2 - w / 2; y = H * 0.62 + 30 * (1 - k)
        d.rounded_rectangle((x, y, x + w, y + 84), 12, fill=col + (int(240 * k),)); d.text((W / 2, y + 42), txt, font=MS(40, 800), fill=(255, 255, 255, int(255 * k)), anchor='mm')
        return comp(fr, ov)
    if a == 'source reveal':
        bg = clip_frame(s, t, 'x14', off=2.5).astype(np.float32) * 0.3
        tr = wtime('L057', 'unconditional') or s['v0'] + 1
        return doc_card(bg, t, s['v0'], 'ACT OF ABDICATION · FONTAINEBLEAU · 6 APRIL 1814',
                        ['The Emperor Napoleon, faithful to his oath,', 'declares that he renounces, for himself', 'and his heirs, the thrones of France', 'and Italy.'],
                        hi_word='renounces, for himself', hi_t=s['v0'] + 1.6, source='Act of abdication, 6 April 1814')
    if a == 'word':
        fr = desk_bg(); ov, d = overlay(); f = SE(110)
        w1 = 'RAGUSE'; w2 = 'RAGUSER'; t1 = u / 0.6
        d.rounded_rectangle((360, 300, 1560, 780), 8, fill=(226, 214, 186, 250))
        txt = typed(w1, t1) if u < 1.3 else typed(w2, 1 + (u - 1.3) / 0.25 - 0.0)
        d.text((W / 2, 450), txt, font=f, fill=(30, 24, 20, 255), anchor='mm')
        if u > 1.3: d.text((W / 2 + f.getlength(w2) / 2 + 30, 470), '(verb)', font=SE(40), fill=(90, 70, 60, 255), anchor='lm')
        k = eout((u - 2.0) / 0.25)
        if k > 0: d.text((W / 2, 640), '= TO BETRAY', font=MS(84, 900), fill=(180, 26, 32, int(255 * k)), anchor='mm')
        return comp(fr, ov)
    if a == 'myth/fact':
        fr = push(char('marmont'), u / L, 1.02, 1.08, fx=face_x('marmont')[0], fy=0.42) * 0.8; ov, d = overlay()
        stamp_at(ov, t, s['v0'] + 0.35, 'TRAITOR', W / 2, H / 2 + 120, 96); return comp(fr, ov)
    if a == 'elba':
        return map_frame(s, t, 'map_L067', None, start=0.6).astype(np.float32)
    if a == 'distance':
        fr = board_bg(); ov, d = overlay(); k = eout(u / L)
        x1 = 360 + 380 * k; x2 = 1560 - 380 * k
        d.line((x1, 540, x2, 540), fill=GOLD + (180,), width=3)
        paste(ov, coin('NEY', 80, 'white'), x1, 540); paste(ov, coin('NAPOLEON', 80), x2, 540)
        label(d, (x1, 650), 'NEY · THE KING\'S ARMY', MS(24, 800), CREAM); label(d, (x2, 650), 'NAPOLEON', MS(24, 800), CREAM)
        label(d, (W / 2, 440), 'DAYS AWAY', MS(54, 900), YEL, eout((u - 0.4) / 0.3))
        return comp(fr, ov)
    if a == 'count':
        fr = clip_frame(s, t, 'x34').astype(np.float32) * 0.38; ov, d = overlay(); f = font('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 150) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else MS(150, 900)
        for k in range(5):
            tk = 0.2 + k * 0.42; cx = 400 + k * 280
            if u < tk: d.text((cx, 520), '♞', font=f, fill=GOLD + (230,), anchor='mm'); continue
            kk = eout((u - tk) / 0.25)
            im = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(im).text((110, 110), '♞', font=f, fill=(150, 40, 40, 255), anchor='mm')
            paste(ov, im.rotate(-80 * kk, resample=Image.BICUBIC), cx, 520 + 60 * kk, 1 - 0.35 * kk)
        n = min(5, int((u - 0.2) / 0.42) + 1) if u > 0.2 else 0
        label(d, (W / 2, 780), f'{n}' if n else '', MS(110, 900), YEL); label(d, (W / 2, 860), 'HORSES SHOT FROM UNDER HIM', MS(34, 800), CREAM, 1.0 if n else 0)
        return comp(fr, ov)
    if a == 'map dot':
        global _SHB
        if '_SHB' not in globals() or _SHB is None: _SHB = cv2.cvtColor(cv2.imread(PI + 'maps/sthelena_bg.png'), cv2.COLOR_BGR2RGB)
        k = ease(u / L); z = 1.0 + 0.6 * k; fx = (1985 / 3840) * k + 0.5 * (1 - k); fy = (1680 / 2160) * k + 0.45 * (1 - k)
        fr = warp_cover(_SHB, z, fx, fy, cv2.INTER_AREA).astype(np.float32); ov, d = overlay()
        sc = (W / 3840) * z; px = (1985 - (fx * 3840 - W / sc / 2)) * sc; py = (1680 - (fy * 2160 - H / sc / 2)) * sc
        r = 18 + 10 * math.sin(u * 6); d.ellipse((px - r, py - r, px + r, py + r), outline=RED + (255,), width=4); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=YEL + (255,))
        ka = eout((u - 0.3) / 0.4); label(d, (px, py + 60), 'SAINT HELENA', MS(44, 900), CREAM, ka); label(d, (px, py + 105), 'SOUTH ATLANTIC', MS(26, 700), GOLD, ka)
        label(d, (W * 0.78, H * 0.30), 'AFRICA', MS(34, 800), (225, 210, 180), eout(u / 0.4))
        return comp(fr, ov)
    if a == 'stamp':
        fr = clip_frame(s, t, 'x42').astype(np.float32) * 0.6; ov, d = overlay()
        stamp_at(ov, t, s['v0'] + 0.3, 'RICH', W / 2 - 230, H / 2 - 40, 80, GOLD, -6); stamp_at(ov, t, s['v0'] + 0.9, 'DESPISED', W / 2 + 200, H / 2 + 80, 80, rot=5)
        return comp(fr, ov)
    if a == 'quote card':
        bg = still_frame(s, t, 's_nap_will').astype(np.float32) * 0.3; ov, d = overlay()
        f = PF(70); k = eout(u / 0.5)
        label(d, (W / 2, H / 2 - 40), '“an object of horror', f, CREAM, k); label(d, (W / 2, H / 2 + 50), 'for posterity”', f, YEL, k)
        label(d, (W / 2, H / 2 + 150), 'NAPOLEON ON MARMONT · SAINT HELENA (AS REPORTED)', MS(24, 700), GOLD, eout((u - 0.5) / 0.4))
        return comp(bg, ov)
    if a == 'finale':
        return rd(PI + 'maps/out/map_FINALE.mp4').get(int((t - R.FIN0) * 30))[..., ::-1].astype(np.float32)
    if a == 'willdoc':
        bg = desk_bg()
        return doc_card(bg, t, s['v0'], "NAPOLEON'S WILL · SAINT HELENA · 15 APRIL 1821",
                        ['"...the two invasions of France were', 'due to the treason of Marmont,', 'Augereau, Talleyrand and La Fayette.', 'I forgive them."'],
                        hi_word='treason', hi_t=wtime('N4', 'treason') or s['v0'] + 1.5, source='Last will and testament of Napoleon, 15 April 1821')
    if a == 'list':
        fr = desk_bg(); ov, d = overlay()
        rows = ['1  MARMONT', '2  AUGEREAU', '3  TALLEYRAND', '4  LA FAYETTE']
        label(d, (W / 2, 160), 'BLAMED IN HIS WILL', CZ(52, 700), GOLD)
        for k, r_ in enumerate(rows):
            y = 280 + k * 100; col = YEL if k == 0 else CREAM
            d.text((620, y), r_, font=MS(56 if k == 0 else 46, 900 if k == 0 else 700), fill=col + (255,), anchor='lm')
        tn = wtime('N4', "ney's") or s['v0'] + 2
        if t >= tn:
            k = eout((t - tn) / 0.3); y = 740
            d.text((620, y), 'NEY', font=MS(56, 900), fill=(200, 200, 200, int(255 * k)), anchor='lm')
            d.line((600, y + 4, 600 + 260 * k, y + 4), fill=RED + (255,), width=6)
            d.text((900, y), 'NOT ON THE LIST', font=MS(40, 800), fill=RED + (int(255 * k),), anchor='lm')
        return comp(fr, ov)
    if a == 'index': return R.index_card(t, s)
    if a == 'VS': return R.vs_card(t, s)
    if a == 'next card': return R.next_card(t, s)
    if a == 'end board': return R.end_board(t, s)
    raise SystemExit('device ' + a)

# ---------------- maps on the new clock ----------------
OLDMAP = {s['id']: s for s in OLDSH if s['kind'] == 'MAP'}
def map_frame(s, t, name=None, lid=None, start=None):
    name = name or s['asset']; lid = lid or s['id']
    r = rd(PI + f'maps/out/{name}.mp4')
    if start is not None: fi = int((start + t - s['v0']) * 30)
    else:
        om = OLDMAP.get(lid); shift = FIRST[lid]['v0'] - OLDEV[lid]['v0']
        told = t - shift; fi = int((told - (om['w0'] - 0.5)) * 30) if om else int((t - FIRST[lid]['v0']) * 30)
    f = r.get(fi); return cv2.cvtColor(f, cv2.COLOR_BGR2RGB)

# ---------------- character voice scenes (3.9) ----------------
SRC = {'V1': 'AS LATER REPORTED · FONTAINEBLEAU, APRIL 1814', 'V2': 'AS LATER REPORTED · FONTAINEBLEAU, APRIL 1814',
       'V3': 'NEY TO KING LOUIS XVIII · MARCH 1815 (AS REPORTED)', 'V4': 'PROCLAMATION · LONS-LE-SAUNIER · 14 MARCH 1815',
       'V5': 'EYEWITNESS ACCOUNT · PARIS · 7 DECEMBER 1815', 'V6': "NAPOLEON'S WILL · SAINT HELENA · 1821"}
def voice_scene(t, s, idx):
    v = VBYHOST[s['id']]; a = s['asset']; u = t - s['v0']; L = s['v1'] - s['v0']
    base = clip_frame(s, t, a, idx=1) if os.path.exists(clip_path(a)) and not os.path.exists(PI + 'stills/scene/' + a + '.png') and not os.path.exists(PI + 'stills/scene/' + a + '.jpg') else still_frame(s, t, a, zz=(1.04, 1.12, 0.5, 0.42, 0, 0))
    fr = vignette(base.astype(np.float32) * 0.42, 0.7)
    h = int(H * 0.10 * eout(u / 0.4)); fr[:h] = 0; fr[H - h:] = 0
    ov, d = overlay(); spk = v['speaker']
    paste(ov, coin(spk, 46), 140, 205, eout(u / 0.3)); label(d, (200, 205), spk, CZ(44, 700), GOLD, eout(u / 0.3), anchor='lm')
    f = PF(68); words = v['text'].split(); lines = layout(words, f, W * 0.74, per=7); lines = [l for l in lines]
    allw = v['words']; li0 = 0; ys = [H * 0.5 - 50 * (len(lines) - 1) + 100 * k for k in range(len(lines))]
    wi = 0
    for li, line in enumerate(lines):
        txt = ' '.join(line); tot = f.getlength(txt); x = W / 2 - tot / 2
        if li == 0: d.text((x - 10, ys[li]), '“', font=f, fill=RED + (255,), anchor='rm')
        for w in line:
            ws = allw[min(wi, len(allw) - 1)]['s']; k = eout((t - ws + 0.08) / 0.18); wi += 1
            col = YEL if (t >= ws and (wi >= len(allw) or t < allw[wi]['s'])) else CREAM
            if k > 0: shadow_text(d, (x, ys[li] + 10 * (1 - k)), w, f, col + (int(255 * k),), anchor='lm', sh=3)
            x += f.getlength(w + ' ')
        if li == len(lines) - 1 and t >= allw[-1]['s']: d.text((x - 6, ys[li]), '”', font=f, fill=RED + (255,), anchor='lm')
    label(d, (W / 2, H - 150), SRC[v['id']], MS(22, 700), GOLD, eout((u - 0.6) / 0.4))
    if v['id'] == 'V5' and t > v['a1'] - 0.05:  # cut short by the volley: white flash, no gore
        k = max(0.0, 1 - (t - v['a1'] + 0.05) / 0.5); return comp(fr, ov) * (1 - k) + 240 * k
    return comp(fr, ov)

# ---------------- face-cam + side stage (5.8 / 5.8a) ----------------
FMAP = json.load(open(PI + 'facecam/face4k_map.json'))
_FJ = {}
def face_layer(k, t):
    m = FMAP[k]
    if k not in _FJ: _FJ[k] = json.load(open(PI + f'facecam/out/{k}.json'))
    j = _FJ[k]; t_old = m['start']; t_new = M4(t_old)
    fi = int(round((t - t_new + m['lag'] + (m['t4k'] - j['t_start'])) * 30))
    fi = max(0, min(j['frames'] - 1, fi))
    fg = rd(PI + f'facecam/out/{k}_fg.mp4').get(fi); al = rd(PI + f'facecam/out/{k}_a.mp4').get(fi)
    return cv2.cvtColor(fg, cv2.COLOR_BGR2RGB), al[..., 0]
FCAM = {'L019': 1.0, 'L020': 1.22, 'L034': 1.12, 'L050': 1.28, 'L059': 1.08, 'L072': 1.0, 'L073': 1.25, 'L085': 1.15, 'L099': 1.0, 'L100': 1.24}
def face_scene(t, s, idx):
    k = s['id']; u = t - s['v0']
    if k not in FMAP or not os.path.exists(PI + f'facecam/out/{k}.json'):
        return still_frame(s, t, 's_nap_waiting').astype(np.float32)
    fg, al = face_layer(k, t)
    z = FCAM.get(k, 1.0) * (1 + 0.012 * u) * (1.06 if s['j'] % 2 else 1.0)
    # 4K crop (x 600..3240) -> 1080p at 0.5, placed +310 right; punch-in about the face (~x1330, y300)
    sc = 0.5 * z; fx, fy = 1330, 310
    Mx = np.float32([[sc, 0, fx - (fx - 610) * z - 0 * sc], [0, sc, fy - fy * z]])
    Mx[0, 2] = fx + (610 - fx) * z; Mx[1, 2] = fy * (1 - z)
    fgw = cv2.warpAffine(fg, Mx, (W, H), flags=cv2.INTER_AREA); aw = cv2.warpAffine(al, Mx, (W, H), flags=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    bg = set_bg(9, 0.62)
    sh = cv2.resize(cv2.GaussianBlur(cv2.resize(aw[..., 0], (W // 4, H // 4)), (0, 0), 12), (W, H))[..., None]
    bg = bg * (1 - 0.28 * sh)
    wrap = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4)), (0, 0), 6), (W, H)) * (aw * (1 - cv2.resize(cv2.GaussianBlur(cv2.resize(aw[..., 0], (W // 4, H // 4)), (0, 0), 3), (W, H))[..., None])) * 0.55
    fr = fgw.astype(np.float32) * aw + bg * (1 - aw) + wrap
    if k == 'L059':
        g = fr.mean(-1, keepdims=True); fr = np.repeat(g, 3, -1) * 1.04
        h = int(H * 0.11 * eout(u / 0.5)); fr[:h] = 0; fr[H - h:] = 0
        return fr
    ov, d = overlay(); side_stage(d, ov, k, t, s)
    return comp(fr, ov)
def side_stage(d, ov, k, t, s):
    u = t - s['v0']; X = 400
    if k == 'L019':
        ts = wtime('L019', 'strangers') or s['v0'] + 1
        for i, n in enumerate(ORDER):
            tk = ts - 0.3 + 0.14 * i; kk = eout((t - tk) / 0.2)
            cx = 230 + (i % 2) * 300; cy = 320 + (i // 2) * 360
            paste(ov, coin(n, 92), cx, cy, kk, 1.3 - 0.3 * kk); label(d, (cx, cy + 115), n, MS(26, 800), CREAM, kk)
    elif k == 'L020':
        t1 = wtime('L020', 'one') or s['v0'] + 2; tw = wtime('L020', 'walked') or s['v1'] - 1
        for i, n in enumerate(ORDER):
            cx = 230 + (i % 2) * 300; cy = 320 + (i // 2) * 360; tf = t1 + 0.35 * i
            st = 'red' if t >= tf else 'gold'; drift = eout((t - tw - 0.1 * i) / 0.6) if t > tw else 0
            sq = abs(math.cos(min(1, max(0, (t - tf + 0.15) / 0.3)) * math.pi)) if tf - 0.15 < t < tf + 0.15 else 1
            im = coin(n, 92, st); im = im.resize((max(1, int(im.width * max(0.05, sq))), im.height))
            paste(ov, im, cx - 500 * drift, cy, 1 - drift); label(d, (cx - 500 * drift, cy + 115), n, MS(26, 800), CREAM, 1 - drift)
    elif k == 'L034':
        tt = wtime('L034', 'two') or s['v0']
        for i, nm in enumerate(COIN18):
            ang = math.radians(-70 + i * (140 / 17)); cx = 380 + 300 * math.sin(ang); cy = 640 - 300 * math.cos(ang)
            st = 'red' if (nm in ('BERNADOTTE', 'MURAT') and t >= tt + 0.3) else 'gold'
            tr = 3 * math.sin(u * 30 + i) if (s['j'] == 1 and st == 'gold') else 0
            paste(ov, coin(nm, 40, st), cx + tr, cy, eout((t - s['v0'] - 0.03 * i) / 0.2) if s['j'] == 0 else 1)
        label(d, (380, 780), 'TWO DOWN', MS(64, 900), YEL, eout((t - tt) / 0.25))
    elif k == 'L050':
        if s['j'] == 0:
            kk = eout(u / 0.3); paste(ov, coin('MARMONT', 100), 380, 380, kk)
            label(d, (380, 520), 'AUGUSTE MARMONT', CZ(44, 700), CREAM, kk)
            th = wtime('L050', '48') or wtime('L050', 'forty') or s['v1'] - 1
            if t >= th: label(d, (380, 660), '48 HOURS', MS(80, 900), YEL, eout((t - th) / 0.2))
        elif s['j'] == 1:
            kk = eout(u / 0.4); d.rounded_rectangle((60, 300 + 40 * (1 - kk), 560, 760), 6, fill=(226, 214, 186, int(245 * kk)))
            d.text((90, 360), 'DICTIONNAIRE', font=SE(30), fill=(70, 50, 40, int(255 * kk)), anchor='lm')
            d.rectangle((90, 430, 430, 490), fill=(180, 26, 32, int(255 * kk))); d.text((445, 460), '(v.)', font=SE(34), fill=(40, 30, 24, int(255 * kk)), anchor='lm')
            d.text((90, 580), '= to betray', font=SE(40), fill=(40, 30, 24, int(255 * kk)), anchor='lm')
            label(d, (310, 820), 'A NEW WORD', MS(52, 900), YEL, eout((u - 0.8) / 0.3))
        else:
            tt = wtime('L050', 'traitor') or s['v1'] - 0.6
            if t >= tt: label(d, (380, 520), 'TRAITOR', MS(110, 900), RED, eout((t - tt) / 0.15))
    elif k == 'L072':
        kk = eout(u / 0.3); cx, cy = 380, 520; door = math.radians(35 * math.sin(u * 2.4))
        for i in range(7): x = cx - 150 + i * 50; d.line((x, cy - 220, x, cy + 200), fill=(150, 150, 160, int(255 * kk)), width=8)
        d.arc((cx - 160, cy - 330, cx + 160, cy - 110), 180, 360, fill=(150, 150, 160, int(255 * kk)), width=8)
        d.line((cx - 160, cy + 200, cx + 160, cy + 200), fill=(150, 150, 160, int(255 * kk)), width=10)
        label(d, (cx, cy + 280), 'THE CAGE · EMPTY', MS(34, 800), CREAM, kk)
    elif k == 'L073':
        kk = eout(u / L(s)) if False else eout(u / 1.6)
        paste(ov, coin('NEY', 80, 'red'), 250 + 60 * kk, 520); paste(ov, coin('NAPOLEON', 80), 520, 520, eout(u / 0.3))
        label(d, (385, 650), 'SIDE BY SIDE', MS(40, 900), YEL, eout((u - 0.8) / 0.3))
    elif k == 'L085':
        paste(ov, coin('NEY', 92), 380, 420, eout(u / 0.3)); label(d, (380, 560), 'THE BRAVEST OF THE BRAVE', MS(30, 800), CREAM, eout(u / 0.3))
        if s['j'] == 1: stamp_at(ov, t, s['v0'] + 0.1, 'ACCORDING TO LEGEND', 380, 700, 34, GOLD, -4)
    elif k in ('L099', 'L100'):
        kk = eout(u / 0.3); d.rounded_rectangle((110, 380, 660, 600), 24, fill=(255, 255, 255, int(235 * kk)))
        d.polygon([(200, 600), (260, 600), (190, 660)], fill=(255, 255, 255, int(235 * kk)))
        d.text((150, 440), '📌 PINNED' if False else 'PINNED COMMENT', font=MS(28, 900), fill=(200, 30, 36, int(255 * kk)), anchor='lm')
        d.text((150, 520), 'Marmont or Ney?', font=MS(40, 800), fill=(20, 20, 20, int(255 * kk)), anchor='lm')
def L(s): return s['v1'] - s['v0']

# ---------------- on-scene overlays: stamps, names, hedges, character intros ----------------
OVL = {('L001', 0): dict(stamp='FONTAINEBLEAU · 4 APRIL 1814'), ('L012', 0): dict(stamp='PARIS · 1804'), ('L026', 0): dict(stamp='RUSSIA · WINTER 1812'),
       ('L030', 0): {}, ('L032', 0): dict(stamp='NAPLES · JANUARY 1814'), ('L037', 0): dict(name_tag=('TALLEYRAND', 'Former foreign minister')),
       ('L045', 1): dict(name_tag=('ALEXANDER I', 'Tsar of Russia')), ('L040', 0): dict(stamp='FONTAINEBLEAU · 4 APRIL 1814'),
       ('L048', 0): dict(stamp='TOULON · 1793'), ('L049', 0): dict(name_tag=('DUKE OF RAGUSA', 'Marmont\'s title from Napoleon')),
       ('L051', 1): dict(name_tag=('SCHWARZENBERG', 'Austrian commander')), ('L057', 0): dict(stamp='6 APRIL 1814'),
       ('L060', 0): dict(stamp='FONTAINEBLEAU · 12 APRIL 1814'), ('L061', 0): dict(hedge='ACCORDING TO HIS AIDES'),
       ('L065', 0): dict(name_tag=('LOUIS XVIII', 'King of France')), ('L070', 0): dict(stamp='LONS-LE-SAUNIER · 14 MARCH 1815'),
       ('L079', 0): dict(stamp='SAINT HELENA · 1815'), ('L083', 0): dict(stamp='PARIS · 7 DECEMBER 1815'), ('L083', 1): dict(stamp='LUXEMBOURG GARDENS'),
       ('L084', 0): dict(hedge='ACCORDING TO EYEWITNESSES'), ('L086', 0): dict(stamp='PIZZO · 13 OCTOBER 1815'), ('L087', 0): dict(stamp='STOCKHOLM · 1818'),
       ('L087', 1): dict(stamp='STOCKHOLM · TODAY'), ('L028', 2): dict(name_tag=('NEY', 'The last Frenchman out of Russia')),
       ('L023', 1): dict(name_tag=('BERNADOTTE', 'Crown Prince of Sweden')), ('L082', 0): {}, ('L089', 0): dict(hedge='AS REPORTED'),
       ('L033', 0): dict(hedge='AS REPORTED'), ('L015', 0): dict(name_tag=('NEY', 'Son of a barrel-maker')), ('L074', 0): {}, ('L064', 0): {}}
INTRO = {('L005', 0): ['ney', 'THE BRAVEST OF THE BRAVE', 'MICHEL|NEY', 'Marshal of France · 1769–1815'],
         ('L015', 1): ['murat', "THE INNKEEPER'S SON", 'JOACHIM|MURAT', 'Marshal of France · King of Naples · 1767–1815'],
         ('L016', 0): ['marmont', 'HIS OLDEST FRIEND', 'AUGUSTE|MARMONT', 'Marshal of France · Duke of Ragusa · 1774–1852'],
         ('L023', 0): ['bernadotte', 'THE MARSHAL WHO BECAME A KING', 'JEAN-BAPTISTE|BERNADOTTE', 'Marshal of France · Crown Prince of Sweden · 1763–1844'],
         ('L010', 0): None}

def title_slam(t, s):
    u = (t - s['v0']) / L(s); fr = np.zeros((H, W, 3), np.float32); ov, d = overlay()
    a = eout(u / 0.12) * (1 - cl((u - 0.86) / 0.14)); sz = int(132 * (1.12 - 0.12 * eout(u / 0.2)))
    shadow_text(d, (W / 2, H * 0.46), "NAPOLEON'S MARSHALS", CZ(sz, 700), GOLD + (int(255 * a),), anchor='mm', sh=5)
    d.text((W / 2, H * 0.58), 'THE MEN WHO BETRAYED AN EMPEROR', font=MS(36, 700), fill=CREAM + (int(230 * a),), anchor='mm')
    fl = max(0.0, 1 - u / 0.12); return comp(fr, ov) + 200 * fl

# ---------------- big captions (6.4) + running bar ----------------
CAPS = json.load(open(B + 'caps4.json')) if os.path.exists(B + 'caps4.json') else []
R.CAPS = CAPS
CHUNKS = []
for e in EV:
    ws = e.get('words') or []; cur = []
    for i_, w in enumerate(ws):
        cur.append(w); txt = ' '.join(x['w'] for x in cur); end = re.search(r'[.,?!;:]$', w['w']) is not None
        nxt = ws[i_ + 1]['w'] if i_ + 1 < len(ws) else ''
        if len(cur) >= 7 or len(txt + ' ' + nxt) > 38 or (end and len(cur) >= 3) or i_ == len(ws) - 1:
            CHUNKS.append(dict(s=cur[0]['s'] - 0.08, e=cur[-1]['e'] + 0.25, words=list(cur))); cur = []
for k in range(len(CHUNKS) - 1): CHUNKS[k]['e'] = min(CHUNKS[k]['e'], CHUNKS[k + 1]['s'] - 0.02)
R.CHUNKS = CHUNKS
NOBAR = {'V', 'X'}
NOBAR_DEV = {'index', 'VS', 'next card', 'end board', 'finale', 'willdoc', 'source reveal', 'word', 'list', 'quote card', 'subscribe', 'marshal board', 'title stack'}
def bar_ok(t, s):
    if s['typ'] in NOBAR or s['id'] in ('OPEN', 'TRAILER') or (s['typ'] == 'D' and s['asset'] in NOBAR_DEV): return False
    if (s['id'], s['j']) in INTRO: return False
    if R.big_active(t): return False
    return True

# coming-up flashes (5.9): a 2.2 s picture-in-picture of a later scene, top right
COMING = [(FIRST['L024']['v0'] + 0.4, 'n_marmont_ride', 'THE NIGHT HIS OLDEST FRIEND SWITCHED SIDES'), (FIRST['L045']['v0'] + 0.3, 'n_blindfold', 'THE MAN WHO REFUSED A BLINDFOLD'),
          (FIRST['L066']['v0'] + 0.3, 'n_british_square', 'WATERLOO')]
def coming_up(fr, t):
    for t0, a, txt in COMING:
        u = t - t0
        if 0 <= u < 2.2:
            k = eout(u / 0.25) * (1 - cl((u - 1.9) / 0.3)); w, h = 480, 270; x, y = W - 70 - w, 120
            im = cv2.resize(img(a), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
            im = im * (0.9 + 0.1 * math.sin(u * 20)) if u < 0.3 else im
            fr[y:y + h, x:x + w] = fr[y:y + h, x:x + w] * (1 - k) + im * k
            ov, d = overlay(); d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=GOLD + (int(255 * k),), width=3)
            d.rectangle((x, y - 44, x + 210, y - 6), fill=RED + (int(240 * k),)); d.text((x + 105, y - 25), 'COMING UP', font=MS(24, 900), fill=(255, 255, 255, int(255 * k)), anchor='mm')
            d.text((x + w / 2, y + h + 30), txt, font=MS(22, 800), fill=CREAM + (int(255 * k),), anchor='mm')
            fr = comp(fr, ov)
    return fr
def scene_at(t):
    for j, s in enumerate(SH):
        if s['v0'] <= t < s['v1']: return j, s
    return len(SH) - 1, SH[-1]
def frame(t):
    j, s = scene_at(t); typ = s['typ']; key = (s['id'], s['j'])
    if key in INTRO and INTRO[key]:
        s2 = dict(s, char=INTRO[key]); fr = intro(t, s2)
    elif s['id'] == 'OPEN':
        fr = clip_frame(s, t, idx=5).astype(np.float32); fl = max(0.0, 1 - abs(t - 2.75) / 0.18) if t < 2.95 else 0; fr = fr * (1 - fl * 0.92) + 235 * fl * 0.92
    elif typ == 'X': fr = title_slam(t, s)
    elif typ == 'C':
        off = 2.4 if (s['id'], s['j']) in (('L087', 1),) else 0.0
        fr = clip_frame(s, t, off=off, idx=j).astype(np.float32)
        if s.get('trailer'):
            fl = max(0.0, 1 - (t - s['v0']) / 0.1); fr = fr * (1 - 0.6 * fl) + 220 * 0.6 * fl
    elif typ == 'S': fr = still_frame(s, t, idx=j).astype(np.float32)
    elif typ == 'M': fr = map_frame(s, t).astype(np.float32)
    elif typ == 'V': fr = voice_scene(t, s, j)
    elif typ == 'F': fr = face_scene(t, s, j)
    elif typ == 'D':
        fr = dev(t, s, j)
        if s['asset'] not in ('finale', 'elba', 'shield'):
            z = 1.0 + 0.035 * ((t - s['v0']) / max(0.5, s['v1'] - s['v0'])); Mz = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            fr = cv2.warpAffine(np.asarray(fr, np.float32), Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    else: raise SystemExit('typ ' + typ)
    if s.get('punch'):
        z = s['punch']; Mz = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z); fr = cv2.warpAffine(fr.astype(np.float32), Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ov, d = overlay(); o = OVL.get(key, {})
    s3 = dict(s, **o); R.draw_stamp(d, t, s3); R.draw_name(d, t, s3); R.draw_hedge(d, t, s3)
    if s['id'] == 'L085' and s['typ'] == 'F': pass
    fr = comp(fr, ov)
    fr = coming_up(fr, t)
    fr, _ = R.big_caption(fr, t)
    if bar_ok(t, s):
        ov2, d2 = overlay(); R.draw_caption(d2, t, dict(kind='X', id='x')); fr = comp(fr, ov2)
    fr8 = np.clip(fr, 0, 255).astype(np.uint8)
    return grade(fr8, t)
# draw_caption checks bar_visible(kind) -> make it permissive; we gate with bar_ok
R.bar_visible = lambda t, shot: True

if __name__ == '__main__':
    f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if len(sys.argv) > 4 and sys.argv[4] == 'png':
        cv2.imwrite(out, cv2.cvtColor(frame(f0 / FPS), cv2.COLOR_RGB2BGR)); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(f / FPS).tobytes())
        if f % 300 == 0: print(out, f, flush=True)
    p.stdin.close(); p.wait()
