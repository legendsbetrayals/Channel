import os
import json, math, sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render as R
from render import W, H, FPS, cl, ease, eout, eback, img, cover, vat, grade, letterbox, text_img, paste, shadowed, typecard, counter, archive, tag, word_img, bigwords, big_fill
sys.path.insert(0, '/home/claude/edit'); from keyer import key

KEEP = [(111.1, 141.45), (148.6, 224.75), (239.4, 260.35), (279.6, 284.05), (284.15, 322.6), (334.1, 493.9), (499.1, 523.3),
        (540.35, 564.3), (620.3, 636.55), (645.4, 731.4), (741.65, 781.95), (787.95, 830.6)]
segs = []; t = 0.0
for a, b in KEEP: segs.append((a, b, t)); t += b - a
DUR = t + 1.2
def o2t(x):
    for a, b, s in segs:
        if a - 0.06 <= x <= b + 0.06: return s + (x - a)
    return None
def t2o(t):
    for a, b, s in segs:
        if s <= t < s + (b - a) + 1e-6: return a + (t - s)
    return segs[-1][1]
FIX = {'Ladox,': 'Ladoux,', 'Ladocs,': 'Ladoux,', 'Ladoc,': 'Ladoux,', 'Jules': 'jewels', 'Silk': 'silk', 'Girtruda': 'Geertruida', 'H21': 'H-21', 'H21.': 'H-21.', 'Vadym': 'Vadim', 'Moslov': 'Maslov', 'Moslov.': 'Maslov.', 'Ladocs': 'Ladoux', 'Ladoc': 'Ladoux', 'Clunett': 'Clunet', 'Liwarden,': 'Leeuwarden,', 'scenes.': '', 'actress.': '', 'Guidme,': 'Guimet,', 'Edward': 'Édouard', 'Andre': 'André', 'Matahari.': 'Mata Hari.', 'Matahari': 'Mata Hari', 'Matahari,': 'Mata Hari,', 'Margarita': 'Margaretha', 'Girtrude': 'Geertruida', 'Leewarden,': 'Leeuwarden,',
       'McLeod.': 'MacLeod.', 'McLeod': 'MacLeod', 'Jean,': 'Jeanne,', 'Jean': 'Jeanne', 'Jean.': 'Jeanne.', 'Guimette,': 'Guimet,', 'carrier': 'career', 'Krummer': 'Kroemer',
       'first': 'furs', 'Madame': 'Vadim', 'Ladox.': 'Ladoux.', 'Ladox': 'Ladoux', "George's": 'Georges', 'Kelly.': 'Kalle.', 'Kelly': 'Kalle', 'Elysees': 'Elysée',
       'mutinite.': 'mutinied.', 'Mordnet,': 'Mornet,', 'Mordnet': 'Mornet', 'Edward': 'Edouard', 'Clonet,': 'Clunet,', 'fines,': 'files,', 'musloff': 'Maslov', 'win': 'Vincennes.',
       'scenes': '', 'Lewarden': 'Leeuwarden,', 'won': 'one', 'H-21.': 'H-21.', 'program': 'programme', 'country.': 'dozen', 'Guidme,': 'Guimet,'}
WORDS = []
for s in json.load(open('words.json')):
    for w0, w1, w in s['w']:
        a = o2t(w0); b = o2t(w1)
        if a is None or b is None: continue
        w = FIX.get(w.strip(), w.strip())
        if w: WORDS.append([round(a, 3), round(b, 3), w])
WORDS.sort()
def T(o): return o2t(o)

# ---- running captions plug into render module
R.WORDS = WORDS; R.CH = R.chunks(); R.CAPC.clear(); R.HIDE.clear()
for k in ['twenty', '20,000', 'francs', 'million', 'H21,', 'H-21.', 'Guilty.', 'guilty', 'death', 'traitor', 'scapegoat']:
    R.KEYC[k] = (235, 40, 50)
for k in ['Paris,', 'Madrid,', 'Berlin', 'Vienna.', 'Java.', 'Indies,', 'Netherlands.', 'Hague,', 'Eiffel', 'Tower.']:
    R.KEYC[k] = (60, 220, 255)

# ---------------- maps ----------------
TOPO = json.load(open('/tmp/package/countries-50m.json'))
sc_, tr_ = TOPO['transform']['scale'], TOPO['transform']['translate']
ARCS = []
for a in TOPO['arcs']:
    x = y = 0; pts = []
    for dx, dy in a: x += dx; y += dy; pts.append((x * sc_[0] + tr_[0], y * sc_[1] + tr_[1]))
    ARCS.append(pts)
def ring(idx):
    out = []
    for i in idx:
        p = ARCS[i] if i >= 0 else ARCS[~i][::-1]; out += p[1:] if out else p
    return out
COUNTRIES = {}
for g in TOPO['objects']['countries']['geometries']:
    n = g['properties'].get('name'); ps = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
    COUNTRIES[n] = [[ring(r) for r in p] for p in ps]
MAPC = {}
REL = None
def relief():
    global REL
    if REL is None:
        p = '/home/claude/mh/geo/relief_graded.png'
        if not os.path.exists(p): build_relief(p)
        REL = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return REL
def build_relief(p):
    src = cv2.cvtColor(cv2.imread('/home/claude/mh/geo/relief.png'), cv2.COLOR_BGR2RGB); out = np.zeros_like(src)
    for y0 in range(0, src.shape[0], 400):
        y1 = min(src.shape[0], y0 + 400); a0 = max(0, y0 - 30); a1 = min(src.shape[0], y1 + 30)
        r = src[a0:a1].astype(np.float32)
        R_, G_, B_ = r[..., 0], r[..., 1], r[..., 2]
        water = cv2.GaussianBlur(np.clip((B_ - R_ - 18) / 25, 0, 1), (0, 0), 1.2)[..., None]
        hsv = cv2.cvtColor(r.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.4 + 12, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 0.70, 0, 255)
        land = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) * np.array([1.06, 1.0, 0.86], np.float32)
        lum = r.mean(-1, keepdims=True); land += (lum - cv2.GaussianBlur(lum, (0, 0), 6)[..., None]) * 0.9
        d = lum / 255.0; ocean = np.concatenate([8 + 30 * d, 32 + 70 * d, 58 + 95 * d], -1)
        out[y0:y1] = np.clip(land * (1 - water) + ocean * water, 0, 255).astype(np.uint8)[y0 - a0:y0 - a0 + (y1 - y0)]
    cv2.imwrite(p, cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
def mapbase(key_, ext, hi):
    if key_ in MAPC: return MAPC[key_]
    lon0, lon1, lat0, lat1 = ext; MW = 4400; MH = int(MW * (lat1 - lat0) / (lon1 - lon0) * 1.25)
    def P(lo, la): return ((lo - lon0) / (lon1 - lon0) * MW, (lat1 - la) / (lat1 - lat0) * MH)
    rel = relief(); ppd = 60.0
    xs = (lon0 + (np.arange(MW) + .5) / MW * (lon1 - lon0) + 25) * ppd
    ys = (65 - (lat1 - (np.arange(MH) + .5) / MH * (lat1 - lat0))) * ppd
    mx, my = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
    base = cv2.GaussianBlur(cv2.remap(rel, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (0, 0), max(0.1, 0.35 * MW / ((lon1 - lon0) * 60))).astype(np.float32)
    yy, xx = np.mgrid[0:MH, 0:MW]; rr = np.hypot((xx - MW / 2) / MW, (yy - MH / 2) / MH)
    base *= (1 - 0.55 * rr[..., None] ** 1.5)
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    glow = Image.new('RGB', (MW, MH)); gd = ImageDraw.Draw(glow)
    for n, polys in COUNTRIES.items():
        col = hi.get(n)
        for p in polys:
            for k, rg in enumerate(p):
                pts = [P(*q) for q in rg]
                if len(pts) < 3: continue
                if col and k == 0: d.polygon(pts, fill=(*col, 28))
                d.line(pts + [pts[0]], fill=(*col, 200) if col else (230, 215, 180, 55), width=3 if col else 2)
                if col: gd.line(pts + [pts[0]], fill=col, width=10)
    glow = glow.filter(ImageFilter.GaussianBlur(20))
    base2 = np.asarray(im).astype(np.float32) * np.array([0.86, 0.9, 0.95]) * 0.82   # darker cinematic grade
    out = np.clip(base2 + np.asarray(glow).astype(np.float32) * 0.55, 0, 255).astype(np.uint8)
    MAPC[key_] = (out, P); return MAPC[key_]
CY = (120, 200, 235); RD = (220, 70, 70); GD = (232, 185, 95)
GLOBE = None
def globe(lon0, lat0, rad, size=(960, 540)):
    global GLOBE
    if GLOBE is None:
        g = cv2.cvtColor(cv2.imread('/home/claude/mh/geo/2_no_clouds_4k.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32)
        GLOBE = np.clip((g - 6) * 0.85, 0, 255).astype(np.uint8)
    w, h = size; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (xx - w / 2) / rad; y = -(yy - h / 2) / rad; r2 = x * x + y * y; ins = r2 < 1
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la0, lo0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(z * math.sin(la0) + y * math.cos(la0), -1, 1))
    lon = lo0 + np.arctan2(x, z * math.cos(la0) - y * math.sin(la0))
    Hg, Wg = GLOBE.shape[:2]
    mx = (((np.degrees(lon) + 180) % 360) / 360 * Wg).astype(np.float32); my = ((90 - np.degrees(lat)) / 180 * Hg).astype(np.float32)
    im = cv2.remap(GLOBE, mx, my, cv2.INTER_LINEAR).astype(np.float32)
    shade = (0.35 + 0.65 * z)[..., None]; im = im * shade
    rim = np.exp(-((np.sqrt(r2) - 1) ** 2) / 0.0015)[..., None] * np.array([60, 160, 255])
    stars = (np.random.RandomState(3).rand(h, w) > 0.9985)[..., None] * 180
    out = np.where(ins[..., None], im, stars) + rim * 0.8
    return cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
CLOUD = None
def clouds(fr, t):
    global CLOUD
    if CLOUD is None:
        rs = np.random.RandomState(7); c = np.zeros((270, 960), np.float32)
        for k, sz in enumerate([(4, 12), (8, 24), (16, 48), (32, 96)]):
            c += cv2.resize(rs.rand(*sz).astype(np.float32), (960, 270), interpolation=cv2.INTER_CUBIC) / (k + 1)
        c = np.clip((c - c.mean()) / c.std() * 0.5 - 0.2, 0, 1); CLOUD = np.concatenate([c, c], 1)
    off = int(t * 40) % 960; m = cv2.GaussianBlur(cv2.resize(CLOUD[:, off:off + 960], (W, H)), (0, 0), 25)[..., None] * 0.10
    return (fr.astype(np.float32) * (1 - m) + 225 * m).astype(np.uint8)
def map_shot(key_, ext, hi, cam0, cam1, route=None, pins=(), token=None, intro=None):
    """cam=(z,cx,cy) ; route=[(lon,lat)...] with (t_start,t_end); pins=[(lon,lat,label,t_on,col)]"""
    def f(t, t0, t1):
        if intro:
            lo, la, d = intro; u = (t - t0) / d
            if u < 1:
                rad = 230 * (1 + 7 * ease(u) ** 2); g = globe(lo + 25 * (1 - ease(u)), la - 8 * (1 - ease(u)), rad)
                if u > 0.7:
                    m_ = g0(t0 + d, t0 + d, t1); k = (u - 0.7) / 0.3; g = (g * (1 - k) + m_ * k).astype(np.uint8)
                return g
            t0 = t0 + d
        return clouds(g0(t, t0, t1), t)
    def g0(t, t0, t1):
        base, P = mapbase(key_, ext, hi); p = ease((t - t0) / (t1 - t0))
        Hb, Wb = base.shape[:2]
        def C(c):
            if abs(c[1]) > 1.5 or abs(c[2]) > 1.5:
                X, Y = P(c[1], c[2]); return (c[0], X / Wb, Y / Hb)
            return c
        c0, c1 = C(cam0), C(cam1)
        z = c0[0] + (c1[0] - c0[0]) * p; cx = c0[1] + (c1[1] - c0[1]) * p; cy = c0[2] + (c1[2] - c0[2]) * p
        if route:
            pts_, (ra_, rb_) = route; q_ = ease(cl((t - ra_) / (rb_ - ra_)))
            seg_n = len(pts_) - 1; fi = q_ * seg_n; i_ = min(int(fi), seg_n - 1); u_ = fi - i_
            hx_, hy_ = P(pts_[i_][0] + (pts_[i_ + 1][0] - pts_[i_][0]) * u_, pts_[i_][1] + (pts_[i_ + 1][1] - pts_[i_][1]) * u_)
            r_ = cl((t - ra_) / (rb_ - ra_)); wf = 0.9 * min(1, r_ * 4, (1 - r_) * 2 + 0.5) if t >= ra_ else 0.0
            cx = cx * (1 - wf) + hx_ / Wb * wf; cy = cy * (1 - wf) + hy_ / Hb * wf; z *= 1 + 0.12 * wf
        s = max(W / Wb, H / Hb) * z
        cw, ch = W / s, H / s; x0 = min(max(cx * Wb - cw / 2, 0), Wb - cw); y0 = min(max(cy * Hb - ch / 2, 0), Hb - ch)
        M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
        fr = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR)
        def S(lo, la): X, Y = P(lo, la); return (X - x0) * s, (Y - y0) * s
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
        if route:
            pts, (ra, rb) = route
            q = cl((t - ra) / (rb - ra))
            sp = [S(*a) for a in pts]
            # densify bezier-ish
            dense = []
            for i in range(len(sp) - 1):
                (xa, ya), (xb, yb) = sp[i], sp[i + 1]; mx, my = (xa + xb) / 2, (ya + yb) / 2 - 0.18 * math.hypot(xb - xa, yb - ya)
                for k in range(40):
                    u = k / 40; dense.append(((1 - u) ** 2 * xa + 2 * (1 - u) * u * mx + u * u * xb, (1 - u) ** 2 * ya + 2 * (1 - u) * u * my + u * u * yb))
            dense.append(sp[-1]); n = max(2, int(len(dense) * ease(q)))
            seg = dense[:n]
            g.line(seg, fill=(255, 190, 90, 150), width=8)                       # soft glow of the whole path
            d.line(seg, fill=(255, 236, 200, 170), width=3)                      # fine persistent line
            tail = seg[-min(len(seg), 28):]
            for k in range(len(tail) - 1):                                        # comet tail: brighter + thicker toward head
                a_ = (k + 1) / len(tail); d.line([tail[k], tail[k + 1]], fill=(255, 245, 225, int(255 * a_)), width=int(3 + 7 * a_))
                g.line([tail[k], tail[k + 1]], fill=(255, 170, 60, int(255 * a_)), width=int(10 + 26 * a_))
            if 0 < q < 1.0 or token:
                hx, hy = seg[-1]; rs_ = np.random.RandomState(int(t * 30))
                g.ellipse((hx - 40, hy - 40, hx + 40, hy + 40), fill=(255, 200, 110, 255))
                d.ellipse((hx - 10, hy - 10, hx + 10, hy + 10), fill=(255, 255, 255, 255))
                for _ in range(10):                                               # sparks
                    sx_, sy_ = hx - rs_.rand() * 60 + 20, hy + (rs_.rand() - .5) * 40; r_ = 1 + rs_.rand() * 2.5
                    d.ellipse((sx_ - r_, sy_ - r_, sx_ + r_, sy_ + r_), fill=(255, 220, 160, int(200 * rs_.rand())))
        for lo, la, lab, ton, col in pins:
            if t < ton: continue
            a = eout((t - ton) / 0.35); X, Y = S(lo, la)
            for ph_ in (0.0, 0.5):
                fr_ = ((t - ton) * 0.9 + ph_) % 1; pr = 8 + 46 * fr_
                d.ellipse((X - pr, Y - pr, X + pr, Y + pr), outline=(*col, int(210 * (1 - fr_) * a)), width=3)
            g.ellipse((X - 22, Y - 22, X + 22, Y + 22), fill=(*col, int(255 * a)))
            d.ellipse((X - 8, Y - 8, X + 8, Y + 8), fill=(255, 255, 255, int(255 * a)), outline=(*col, int(255 * a)), width=3)
            parts = lab.split(' · '); f1 = ImageFont.truetype('/home/claude/mh/fonts/Cinzel.ttf', 42); f2 = ImageFont.truetype('/home/claude/mh/fonts/Inter.ttf', 22)
            tw = max(f1.getlength(parts[0]), f2.getlength(parts[1]) if len(parts) > 1 else 0) + 44; th = 70 if len(parts) > 1 else 58
            side_ = 1 if X < W * 0.7 else -1; lx = X + side_ * 70; ly = Y - 90 if Y > 260 else Y + 30
            u2 = eout((t - ton - 0.1) / 0.35)
            d.line((X, Y, X + side_ * 40 * u2, ly + th / 2, lx, ly + th / 2), fill=(*GD, int(220 * u2)), width=2)
            bx0 = lx if side_ > 0 else lx - tw
            d.rectangle((bx0, ly, bx0 + tw * u2, ly + th), fill=(12, 12, 14, int(200 * u2)), outline=(*GD, int(230 * u2)), width=2)
            if u2 > 0.6:
                al_ = int(255 * cl((u2 - 0.6) / 0.4))
                d.text((bx0 + 22, ly + (24 if len(parts) > 1 else th / 2)), parts[0], font=f1, fill=(245, 236, 215, al_), anchor='lm')
                if len(parts) > 1: d.text((bx0 + 22, ly + 54), parts[1], font=f2, fill=(*GD, al_), anchor='lm')
        gl = gl.filter(ImageFilter.GaussianBlur(14))
        fr = fr.astype(np.float32)
        G = np.asarray(gl).astype(np.float32); fr = fr + G[..., :3] * (G[..., 3:] / 255) * 0.9
        O = np.asarray(ov).astype(np.float32); A = O[..., 3:] / 255; fr = fr * (1 - A) + O[..., :3] * A
        fr = np.clip(fr, 0, 255).astype(np.uint8)
        k = 0.11; src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dst = np.float32([[-W * k, -H * .06], [W * (1 + k), -H * .06], [W, H], [0, H]])
        fr = cv2.warpPerspective(fr, cv2.getPerspectiveTransform(src, dst), (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        hz = np.clip(1 - np.arange(H) / (H * 0.45), 0, 1)[:, None, None] ** 2
        fr = fr * (1 - 0.45 * hz) + np.array([20, 40, 60]) * 0.45 * hz
        yy_, xx_ = np.mgrid[0:H, 0:W]; vg = np.clip(np.hypot((xx_ - W / 2) / W, (yy_ - H / 2) / H) * 1.7, 0, 1) ** 1.6
        fr = fr * 0.86 * (1 - 0.7 * vg[..., None]) * np.array([1.04, 1.0, 0.92])
        return np.clip(fr, 0, 255).astype(np.uint8)
    return f

# ---------------- face ----------------
FACES = {352: 'face_352.mp4', 414: 'face_414.mp4', 546: 'face_546.mp4', 760: 'face_760.mp4', 816: 'face_816.mp4'}
FST = {}
SETBG = None
def face(words=()):
    def f(t, t0, t1):
        global SETBG
        if SETBG is None:
            s = cv2.cvtColor(cv2.imread('set.jpg'), cv2.COLOR_BGR2RGB)
            SETBG = cv2.resize(s, (2200, int(2200 * s.shape[0] / s.shape[1])), interpolation=cv2.INTER_LANCZOS4)
        o = t2o(t); st = max(k for k in FACES if k <= o + 0.01)
        if st not in FST: FST[st] = {'cap': cv2.VideoCapture(FACES[st]), 'idx': -1, 'last': None}
        S = FST[st]; want = int((o - st) * 60)
        if want < S['idx']:
            S['cap'].set(cv2.CAP_PROP_POS_FRAMES, want); S['idx'] = want - 1
        while S['idx'] < want:
            ok, fr = S['cap'].read()
            if not ok: break
            S['idx'] += 1; S['last'] = fr
        fr = cv2.cvtColor(S['last'], cv2.COLOR_BGR2RGB)
        if fr.shape[1] != W: fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        rgb, a = key(fr); a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.0)
        A = a.astype(np.float32) / 255
        bg = cover(SETBG, 1.0 + 0.03 * ((t - t0) / 15), 0.42 + 0.01 * math.sin(t * 0.3), 0.5)
        bg = cv2.GaussianBlur(bg, (0, 0), 3.2).astype(np.float32) * 0.78
        subj = rgb.astype(np.float32); lum = subj.mean(-1, keepdims=True); subj = np.where(lum > 200, 200 + (subj - 200) * 0.6, subj)
        Ms = np.float32([[1, 0, -110], [0, 1, 0]]); subj = cv2.warpAffine(subj, Ms, (W, H)); A = cv2.warpAffine(A, Ms, (W, H))
        z, cx_, cy_ = cam(t, t0, t1)
        bgz = cover(np.clip(bg, 0, 255).astype(np.uint8), z, cx_, cy_)
        sz = cover(np.clip(subj, 0, 255).astype(np.uint8), z, cx_, cy_).astype(np.float32)
        Az = cover((A * 255).astype(np.uint8), z, cx_, cy_).astype(np.float32)[..., None] / 255
        if words: bgz = bigwords(bgz, t, words, t0, t1)
        bf = bgz.astype(np.float32); out = sz * Az + bf * (1 - Az)
        e = Az * (1 - Az) * 4; out = out * (1 - e * 0.5) + cv2.GaussianBlur(bf, (0, 0), 20) * e * 0.5
        return np.clip(out, 0, 255).astype(np.uint8)
    f.face = True
    return f


# ---- two-camera documentary feel: angle changes ONLY in sentence pauses, slow push-in / pull-out inside each angle
ANG = [(1.00, .50, .42, +1), (1.42, .47, .31, +1), (1.20, .49, .37, -1), (1.50, .45, .30, -1), (1.08, .51, .40, +1)]
_CC = {}
def cam(t, t0, t1):
    k_ = (round(t0, 3), round(t1, 3))
    if k_ not in _CC:
        cuts = [t0]
        ws = [w for w in R.WORDS if t0 <= w[0] < t1]
        for a_, b_ in zip(ws, ws[1:]):
            if a_[2][-1:] in '.?!,' and b_[0] - a_[1] >= 0.15 and (b_[0] + a_[1]) / 2 - cuts[-1] >= 2.2 and t1 - (b_[0] + a_[1]) / 2 >= 1.8 and ws[-1][1] - (b_[0] + a_[1]) / 2 >= 1.2:
                cuts.append((b_[0] + a_[1]) / 2)
        _CC[k_] = cuts + [t1]
    cuts = _CC[k_]; i = max(j for j in range(len(cuts) - 1) if cuts[j] <= t) if t >= cuts[0] else 0
    z0, cx, cy, dr = ANG[(i + int(t0 * 7)) % len(ANG)]; p_ = (t - cuts[i]) / max(0.5, cuts[i + 1] - cuts[i])
    z = z0 * (1 + 0.07 * (p_ if dr > 0 else 1 - p_))       # smooth push-in or pull-out
    return z, cx, cy

# ---------------- shot list (orig times) ----------------
def I(name, z0=1.04, z1=1.16, c0=(.5, .5), c1=(.5, .5)): return R.S_img(name, z0, z1, c0, c1)
def V(name, off=0, speed=1.0, z0=1.0, z1=1.06): return R.S_vid(name, off, speed, z0, z1)
def ARC(photo, label, bgname):
    def f(t, t0, t1):
        bg = cover(img(bgname), 1.1, .5, .5); return archive(bg, t, t0, t1, photo, label, bg)
    return f
NL = {'Netherlands': CY}; EU_EXT = (-12, 32, 34, 58); WORLD_EXT = (-15, 122, -14, 60)
WR = 'arch/'
P_ = PUNCH = []
SHOTS = [
    (111.1, ARC(WR + 'Margaretha_Geertruida_MacLeod-Zelle_in_the_Dutch_East_Indies_-_1900.jpg', 'MARGARETHA ZELLE · REAL PHOTO', 'c_hatshop')),
    (117.4, map_shot('nl', EU_EXT, {'Netherlands': CY}, (2.2, .43, .42), (3.4, .44, .30), pins=[(5.80, 53.20, 'LEEUWARDEN', T(119.5), CY)])),
    (124.0, I('c_hatshop', 1.04, 1.18, (.45, .5), (.55, .45))), (126.6, I('c_bailiffs', 1.18, 1.04)),
    (128.6, I('c_funeral15', 1.05, 1.2, (.5, .45), (.5, .35))), (132.4, I('c_portrait_broken', 1.2, 1.05)),
    (134.2, I('c_newspaper_ad', 1.05, 1.25, (.5, .5), (.6, .55))),
    (148.6, I('c_macleod', 1.04, 1.22, (.5, .45), (.52, .35))), (154.7, I('c_wedding', 1.18, 1.04)),
    (157.6, map_shot('w', WORLD_EXT, {'Netherlands': CY, 'Indonesia': GD}, (1.25, .25, .30), (1.1, .55, .55),
                     route=([(4.9, 52.4), (32.3, 31.2), (43.1, 12.8), (80, 6), (106.8, -6.2)], (T(157.9), T(161.6))),
                     pins=[(4.9, 52.4, 'AMSTERDAM', T(157.7), CY), (110.4, -7.5, 'JAVA', T(161.2), GD)])),
    (162.7, I('c_java_harbour', 1.04, 1.18, (.4, .5), (.6, .5))), (166.6, I('c_gamelan', 1.15, 1.04)),
    (170.8, I('c_cradle', 1.04, 1.2)), (174.6, I('c_drunk', 1.2, 1.04, (.6, .5), (.5, .5))),
    (183.06, I('c_sick_children', 1.04, 1.18)), (187.86, I('mh_java_grave', 1.2, 1.06, (.45, .5), (.5, .5))),
    (191.3, I('c_poison', 1.05, 1.3, (.45, .55), (.45, .45))), (199.0, I('c_jeanne', 1.04, 1.2, (.5, .4), (.5, .35))),
    (201.96, I('c_father_takes', 1.15, 1.03)), (209.0, I('c_father_takes', 1.03, 1.3, (.35, .5), (.25, .5))),
    (216.4, I('c_paris_station', 1.04, 1.18)), (219.9, I('a_paris_arrival', 1.18, 1.04, (.6, .45), (.55, .45))),
    (222.58, I('a_mirror', 1.04, 1.25, (.5, .45), (.42, .4))),
    (239.4, I('c_guimet_ext', 1.04, 1.18, (.5, .55), (.55, .5))),
    (248.9, ARC(WR + 'Mata_Hari_dancing_in_the_Musée_Guimet_(1905)_-_1.jpg', 'MUSÉE GUIMET · 13 MARCH 1905 · REAL PHOTO', 'c_guimet_ext')),
    (256.6, I('a_dance_close', 1.04, 1.2, (.5, .4), (.5, .35))),
    (279.6, ARC(WR + 'Mata_Hari_(1905).jpg', 'MATA HARI · 1905 · REAL PHOTO', 'a_dance_close')),
    (284.3, I('c_ovation', 1.04, 1.18)),
    (290.1, map_shot('eu', EU_EXT, {'France': CY, 'Spain': CY, 'Germany': GD, 'Austria': GD, 'Monaco': CY}, (1.5, .45, .5), (1.6, .55, .45),
                     pins=[(2.35, 48.86, 'PARIS', T(290.6), CY), (-3.70, 40.42, 'MADRID', T(291.6), CY), (7.42, 43.74, 'MONTE CARLO', T(292.1), CY),
                           (13.40, 52.52, 'BERLIN', T(292.9), GD), (16.37, 48.21, 'VIENNA', T(293.6), GD)])),
    (294.5, I('a_salon', 1.04, 1.18)), (299.1, I('c_posters', 1.15, 1.04)),
    (304.0, I('c_march1914', 1.04, 1.2, (.5, .5), (.4, .5))), (309.66, I('c_berlin1914', 1.1, 1.22)),
    (311.9, I('a_berlin_window', 1.04, 1.18, (.6, .45), (.65, .42))), (314.0, I('c_dressing_room', 1.18, 1.04)),
    (319.58, map_shot('eu', EU_EXT, {'Netherlands': CY, 'Germany': RD, 'France': (90, 140, 255)}, (2.2, .52, .38), (2.6, .45, .30),
                      route=([(13.40, 52.52), (4.30, 52.08)], (T(319.8), T(321.9))), pins=[(4.30, 52.08, 'THE HAGUE · NEUTRAL', T(321.0), CY)])),
    (334.1, I('c_hague_night', 1.04, 1.2, (.5, .5), (.6, .5))), (341.7, I('a_money', 1.04, 1.2)),
    (347.06, I('c_francs', 1.08, 1.3)), (348.38, I('c_german_files', 1.04, 1.2, (.45, .45), (.4, .4))),
    (352.4, face()), (355.9, I('c_furs', 1.04, 1.18)), (362.0, face()),
    (375.08, I('a_maslov_cafe', 1.04, 1.18)), (380.3, I('c_maslov', 1.15, 1.04, (.55, .45), (.55, .4))),
    (382.3, I('c_maslov_wounded', 1.04, 1.18)), (386.76, I('c_appeal', 1.05, 1.25)),
    (392.26, I('c_ladoux', 1.04, 1.2, (.6, .45), (.62, .4))), (399.5, I('c_surveillance', 1.04, 1.18, (.4, .5), (.35, .45))),
    (402.9, I('a_ladoux_meet', 1.15, 1.04)), (407.82, I('c_high_command', 1.04, 1.18)),
    (414.7, face()),
    (427.2, map_shot('eu', EU_EXT, {'France': CY, 'Spain': GD}, (1.8, .40, .55), (2.0, .33, .62),
                     route=([(2.35, 48.86), (-3.70, 40.42)], (T(427.4), T(429.4))), pins=[(-3.70, 40.42, 'MADRID · LATE 1916', T(429.0), GD)])),
    (430.26, I('c_attache', 1.04, 1.18)), (435.94, I('a_madrid', 1.18, 1.04)),
    (444.9, I('c_morse', 1.04, 1.25, (.55, .6), (.6, .65))), (452.36, I('c_eiffel_antenna', 1.04, 1.18, (.5, .55), (.5, .4))),
    (458.38, I('mh_radio_eiffel', 1.18, 1.04)), (464.5, I('c_german_files', 1.2, 1.05, (.6, .5), (.55, .5))),
    (470.98, I('c_arrest_door', 1.04, 1.2)), (478.5, I('a_arrest', 1.04, 1.18, (.35, .45), (.3, .45))),
    (484.9, I('c_nomansland', 1.04, 1.18)), (488.5, I('c_mutiny', 1.15, 1.04)),
    (499.1, I('c_ministry', 1.04, 1.18)), (502.46, I('a_court', 1.04, 1.2, (.6, .45), (.62, .4))),
    (506.86, I('c_clock', 1.04, 1.25, (.65, .5), (.68, .45))), (511.5, I('c_prosecutor', 1.04, 1.18, (.6, .45), (.62, .4))),
    (516.4, I('c_lawyer', 1.15, 1.04)), (540.35, I('c_evidence', 1.04, 1.22)),
    (546.9, face()),
    (620.3, I('c_clock', 1.3, 1.45, (.68, .45), (.68, .45))), (627.64, I('a_court', 1.25, 1.4, (.62, .4), (.62, .35))),
    (630.72, I('a_cell', 1.04, 1.2)), (645.4, I('c_cell_empty', 1.04, 1.18)),
    (651.26, I('a_dressing', 1.04, 1.2, (.4, .45), (.38, .4))), (658.3, I('c_convoy', 1.04, 1.18)),
    (663.96, V('blindfold', 1.0, 0.9, 1.05, 1.15)), (669.46, I('a_kiss', 1.04, 1.25, (.5, .4), (.5, .35))),
    (675.48, ARC(WR + 'The_Execution_of_Mata_Hari.jpg', 'VINCENNES · 15 OCTOBER 1917 · PRESS PHOTO', 'c_officer_final')),
    (681.0, I('c_officer_final', 1.04, 1.2)), (683.5, I('c_medschool', 1.04, 1.18)),
    (686.98, I('c_ladoux_arrested', 1.04, 1.18, (.5, .4), (.48, .35))), (699.7, I('c_ladoux', 1.2, 1.05, (.62, .4), (.6, .45))),
    (704.96, I('c_jeanne_adult', 1.04, 1.2, (.45, .45), (.42, .4))), (717.56, I('mh_archive_box', 1.04, 1.25, (.55, .55), (.6, .5))),
    (723.94, I('c_historians', 1.04, 1.18)), (741.65, I('c_francs', 1.3, 1.05, (.4, .5), (.5, .5))),
    (747.0, I('c_nomansland', 1.2, 1.05, (.6, .5), (.5, .5))), (752.28, I('mh_leeuwarden', 1.15, 1.04)),
    (760.4, face()), (767.72, I('a_money', 1.2, 1.05, (.4, .5), (.45, .5))), (770.0, I('a_ladoux_meet', 1.04, 1.2, (.4, .5), (.35, .5))),
    (773.66, face()), (788.28, I('a_mirror', 1.2, 1.05, (.45, .45), (.5, .45))), (793.36, I('c_ministry', 1.2, 1.05)),
    (797.0, face([('TRAITOR', 170, R.R, 380, 470, T(799.66), True), ('OR', 90, R.WH, 380, 640, T(799.90), False),
                  ('SCAPEGOAT?', 130, R.G, 1560, 560, T(801.42), True)])),
    (803.94, ARC(WR + 'Mata-Hari_1915.jpg', 'MATA HARI · 1876 – 1917', 'c_cell_empty')),
    (807.16, I('c_napoleon', 1.04, 1.25, (.4, .5), (.35, .5))),
    (820.9, face()),
]
SH = []
for k, (o, fn) in enumerate(SHOTS):
    t0 = T(o)
    t1 = T(SHOTS[k + 1][0]) if k + 1 < len(SHOTS) else DUR
    if t0 is None: raise SystemExit(f'bad time {o}')
    if getattr(fn, 'face', False) or t1 - t0 <= 4.6:
        SH.append((t0, t1, fn)); continue
    n = math.ceil((t1 - t0) / 3.3); L = (t1 - t0) / n
    VAR = [(1.0, .5, .5), (1.22, .38, .42), (1.18, .62, .48), (1.3, .5, .38)]
    for j in range(n):
        z, cx, cy = VAR[j % 4]
        g = fn if j == 0 else (lambda F, Z, X, Y, A, B: (lambda t, a, b: cover(F(t, A, B), Z, X, Y)))(fn, z, cx, cy, t0, t1)
        SH.append((t0 + j * L, t0 + (j + 1) * L, g))
PUNCH[:] = []   # no punch-in zooms on face cam (user rule: face segments smooth)

STAMPS = [(111.4, '01', 'THE DUTCH GIRL'), (157.7, '02', 'JAVA'), (239.6, '03', 'THE DANCE'), (304.2, '04', 'WAR'),
          (334.3, '05', 'AGENT H-21'), (375.2, '06', 'THE TRAP'), (427.3, '07', 'MADRID'), (484.95, '08', 'THE TRIAL'),
          (651.3, '09', 'DAWN AT VINCENNES'), (717.7, '10', 'THE SECRET FILES')]
def stamp(fr, t):
    for o, n, title in STAMPS:
        a = T(o); d = t - a
        if 0 <= d < 2.6:
            al = eout(d / 0.35) * cl((2.6 - d) / 0.4); x = 120 - 60 * (1 - eout(d / 0.4))
            im = Image.new('RGBA', (900, 150), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            dr.text((0, 10), n, font=R.font(96, 900), fill=(255, 196, 60, 255))
            dr.rectangle((150, 30, 156, 120), fill=(235, 40, 50, 255))
            dr.text((176, 22), 'CHAPTER', font=R.font(28, 700), fill=(200, 200, 200, 255))
            dr.text((176, 56), title, font=R.font(56, 900), fill=(255, 255, 255, 255))
            fr = paste(fr, shadowed(im, 12, 220), x + 450, 230, al)
    return fr

HIDE = []
def H_(a, b): HIDE.append((T(a), T(b)))
OVL = []
def ovl(o0, o1, fn): OVL.append((T(o0), T(o1), fn)); H_(o0, o1)
ovl(341.7, 347.0, lambda fr, t, a, b: counter(fr, t, a, b, 20000, 'FRANCS FROM GERMANY', color=(255, 196, 60)))
ovl(404.96, 407.8, lambda fr, t, a, b: counter(fr, t, a, b, 1000000, 'FRANCS — HER PRICE', color=(255, 196, 60)))
ovl(348.38, 352.3, lambda fr, t, a, b: bigwords(fr, t, [('CODE NAME', 90, R.WH, W / 2, 380, a + 0.1, False), ('H-21', 320, R.R, W / 2, 600, a + 0.4, True)], a, b))
ovl(482.1, 484.8, lambda fr, t, a, b: bigwords(fr, t, [('ARRESTED', 230, R.R, W / 2, H / 2, a, True)], a, b))
ovl(627.5, 630.6, lambda fr, t, a, b: bigwords(fr, t, [('GUILTY.', 260, R.WH, W / 2, 430, a + 0.1, False), ('DEATH', 200, R.R, W / 2, 660, T(630.0), True)], a, b))
ovl(781.0, 781.95, lambda fr, t, a, b: fr)
TC = [(470.98, 472.6, ['FEBRUARY 13, 1917', 'ELYSÉE PALACE HOTEL']), (502.46, 504.4, ['JULY 24, 1917', 'MILITARY COURT · CLOSED DOORS']),
      (651.26, 653.4, ['OCTOBER 15, 1917', 'BEFORE DAWN']), (717.56, 720.0, ['2017', '100 YEARS LATER'])]
for a, b, l in TC: ovl(a, b, (lambda L: lambda fr, t, x, y: typecard(fr, t, x, y, L, 84, H / 2 - 30))(l))
TAGS = [(162.8, 'JAVA', 'DUTCH EAST INDIES · 1897'), (334.2, 'THE HAGUE', 'NETHERLANDS · 1916'), (392.3, 'CAPT. GEORGES LADOUX', 'FRENCH COUNTER-ESPIONAGE'),
        (430.3, 'MAJOR ARNOLD KALLE', 'GERMAN MILITARY ATTACHÉ · MADRID'), (511.5, 'ANDRÉ MORNET', 'PROSECUTOR'), (516.5, 'EDOUARD CLUNET', 'DEFENCE LAWYER · AGE 74'),
        (148.7, 'RUDOLF MACLEOD', 'DUTCH ARMY OFFICER'), (380.4, 'VADIM MASLOV', 'RUSSIAN CAPTAIN')]
for o, a, b in TAGS: OVL.append((T(o), T(o) + 3.0, (lambda A, B: lambda fr, t, x, y: tag(fr, t, x, y, A, B))(a, b)))
R.HIDE.extend(HIDE)
FLASH = [T(o) for o in (117.4, 157.6, 239.4, 290.1, 304.0, 334.1, 427.2, 470.98, 484.9, 651.26, 675.48, 717.56)]
GUN = [T(678.1), T(681.6)]

def frame(i):
    t = i / FPS
    for t0, t1, fn in SH:
        if t0 <= t < t1: break
    fr = fn(t, t0, t1); isface = getattr(fn, 'face', False)
    fr = fr.astype(np.float32)
    if t < 0.4: fr *= 0.3 + 0.7 * ease(t / 0.4)
    if t > DUR - 1.0: fr *= cl((DUR - t) / 1.0)
    for tf in FLASH + GUN:
        d = t - tf
        if -0.06 < d < 0.25: fr = fr + np.array([255, 220, 170]) * math.exp(-abs(d) * 14) * 0.5
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    fr = (fr.astype(np.float32) * R.VIG ** 0.5).astype(np.uint8) if isface else grade(fr, i)
    for a, b, fn2 in OVL:
        if a <= t < b: fr = fn2(fr, t, a, b)
    fr = stamp(fr, t)
    if not isface: fr = letterbox(fr)
    fr = R.draw_running(fr, t, not isface)
    return fr

if __name__ == '__main__':
    a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    i0, i1 = int(a * FPS), int(min(b, DUR) * FPS)
    if len(sys.argv) > 4:
        for i in range(i0, i1, int(FPS * float(sys.argv[5]))):
            cv2.imwrite(f'{out}_{i/FPS:06.1f}.jpg', cv2.cvtColor(frame(i), cv2.COLOR_RGB2BGR))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
