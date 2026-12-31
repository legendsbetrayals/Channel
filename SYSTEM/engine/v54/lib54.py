"""Video 51 picture kit: shots, annotations and small graphics (from the video 50 engine; exec'd inside plan54)"""
import os
AR = '/home/claude/v54/arch/'
def trim(p):
    a, sr = sf.read(p, always_2d=True); m = np.abs(a).max(1); on = np.where(m > m.max() * .02)[0]; return max(0, on[0] / sr - .04), min(len(a) / sr, on[-1] / sr + .12)
class Still:
    """parallax still + annotations glued to it. an: [fn(fr, t, M)] built by the helpers below"""
    def __init__(s, n, d, mv, an=(), focus=(.5, .5), sfx='whoosh_cut', amt=1.): s.px = px2.Px(bgp(n), d, mv, focus, sfx, amt); s.dur, s.an, s.n = d, [a[0] for a in an], n; s.ev = s.px.ev + [e for a in an for e in a[1]]
    def frame(s, t):
        s.px.dur = s.dur; fr = s.px.frame(t); M = getattr(s.px, 'Mf', s.px.Mb)
        for a in s.an: a(fr, t, M, s.px)
        return fr
class Clip:
    def __init__(s, n, d, start=0., speed=1., an=(), z=1.03, sfx='whoosh_cut', cx=.5, cy=.5): s.n, s.dur, s.st, s.sp, s.an, s.z, s.c = n, d, start, speed, [a[0] for a in an], z, (cx, cy); s.r = None; s.k = 0; s.ev = [(0., 'cut:' + n, sfx)] + [e for a in an for e in a[1]]
    def frame(s, t):
        want = int(t * s.sp * FPS + 1e-6) + 1
        if s.r is None or want < s.k: s.close(); s.r = Reader(CL + s.n + '.mp4', s.st); s.k = 0
        while s.k < want: s.r.next(); s.k += 1
        z = s.z + .035 * t / max(s.dur, .1); M = np.float32([[z, 0, W * s.c[0] * (1 - z)], [0, z, H * s.c[1] * (1 - z)]]); f = cv2.warpAffine(s.r.last.astype(np.uint8), M, (W, H), borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(f, (0, 0), 1.6); fr = np.clip(f.astype(np.float32) * 1.15 - b.astype(np.float32) * .15, 0, 255)
        for a in s.an: a(fr, t, M, None)
        return fr
    def close(s):
        if s.r: s.r.close(); s.r = None
def Mv(n, d, st=0., sp=1., an=(), mv='dolly_in', focus=(.5, .5), sfx='whoosh_cut', **k):
    """moving clip made from still n; the living still stands in until the clip exists"""
    return Clip(n, d, st, sp, an, sfx=sfx, **k) if os.path.exists(CL + n + '.mp4') else Still(n, d, mv, an, focus, sfx)
def Film(n, d, tag, src, an=(), bar=0):
    """real public-domain film : REAL FILM tag and SOURCE line; bar lifts both clear of the cinema bars"""
    def lab(fr, t, M, px):
        AN.tag(fr, tag, 44, 70 + bar, 'yellow', eout(ramp(t, .1, .3))); tw = CT.word('SOURCE: ' + src, 'mono', 24, WH, 1)[3]; x0 = int(W - 40 - tw - 14); fr[H - 62 - bar:H - 18 - bar, x0:W - 26] *= .35; mono(fr, 'SOURCE: ' + src, W - 40, H - 32 - bar, 24, (235, 238, 242), 1, 'r', 1)
    return Clip(n, d, .05, 1., [(lab, [])] + list(an), z=1., sfx='projector')
class Arch:
    """real archival photo, full frame, slow push, SOURCE line and REAL PHOTO tag"""
    def __init__(s, n, d, src, z=(1.05, 1.16), f=(.5, .45), an=(), tag='REAL PHOTO'): s.n, s.dur, s.src, s.z, s.f, s.an, s.tag = n, d, src, z, f, [a[0] for a in an], tag; s.ev = [(0., 'cut:' + n, 'shutter')] + [e for a in an for e in a[1]]; s.im = None
    def frame(s, t):
        if s.im is None: s.im = cv2.imread(X.ar(s.n)); r = 2560 / s.im.shape[1]; s.im = cv2.resize(s.im, None, fx=r, fy=r, interpolation=3) if r < 1 else s.im
        h, w = s.im.shape[:2]; u = t / max(s.dur, .1); b = max(W / w, H / h) * lerp(s.z[0], s.z[1], u * .6 + ease(u) * .4); tx = min(0, max(W - w * b, W / 2 - w * s.f[0] * b)); ty = min(0, max(H - h * b, H / 2 - h * s.f[1] * b)); A = np.float32([[b, 0, tx], [0, b, ty]])
        fr = cv2.warpAffine(s.im, A, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32); M = np.float32([[b * w / W, 0, tx], [0, b * h / H, ty]])
        if s.tag: AN.tag(fr, s.tag.lstrip('_'), 44, H - 60 if s.tag[0] == '_' else 70, 'yellow', eout(ramp(t, .1, .3)))  # '_' = bottom left, off the faces
        for a in s.an: a(fr, t, M, None)
        tw = CT.word('SOURCE: ' + s.src, 'mono', 24, WH, 1)[3]; x0 = int(W - 40 - tw - 14); fr[H - 62:H - 18, x0:W - 26] *= .35; mono(fr, 'SOURCE: ' + s.src, W - 40, H - 32, 24, (235, 238, 242), 1, 'r', 1); return fr
def G(t0, path, box, col, label=None, side='top'):
    def f(fr, t, M, px): AN.glow(fr, t, t0, M, UP + path + '.jpg', box, col, label, side)
    return f, [(t0, 'glow:' + str(label), 'glow'), (t0 + .2, 'tag', 'tick_big')] if label else [(t0, 'glow', 'glow')]
def R(t0, cx, cy, rx, ry, col='red', label=None, lp=(1, -1)): return (lambda fr, t, M, px: AN.ring(fr, t, t0, M, cx, cy, rx, ry, col, label, lp)), [(t0, 'ring', 'marker', .5)] + ([(t0 + .35, 'tag:' + label, 'tick_big')] if label else [])
def Ar(t0, a, b, col='red', label=None): return (lambda fr, t, M, px: AN.arrow(fr, t, t0, M, a, b, col, label)), [(t0, 'arrow', 'marker', .4)]
def Tg(t0, s, x, y, col='yellow'): return (lambda fr, t, M, px: AN.tag(fr, s, x * W, y * H, col, eout(ramp(t, t0, .3)))), [(t0, 'tag:' + s, 'tick_big')]
def Fo(t0, cx, cy, rx, ry): return (lambda fr, t, M, px: AN.focus(fr, t, t0, M, cx, cy, rx, ry)), [(t0, 'focus', 'whoosh_soft')]
def St(t0, s, cx, cy, col='red', rot=-8): return (lambda fr, t, M, px: AN.stamp(fr, t, t0, s, cx, cy, col, rot)), [(t0, 'stamp:' + s, 'stamp')]
def Cn(t0, n, s, x, y, col='yellow', d=.8): return (lambda fr, t, M, px: AN.counter(fr, t, t0, n, s, x, y, col, d)), [(t0, 'counter', 'counter', d), (t0 + d, 'counter_land', 'hit')]
def So(date, a, kw, t0=.15): return (lambda fr, t, M, px: CT.story_overlay(fr, t, date, a, kw, '', t0)), [(t0, 'story_date', 'type_short'), (t0 + .35, 'story_text', 'tick_big')]
def K(s, t0=.1):
    w = CT.kw(s)
    def f(fr, t, M, px): CT.panel(fr, (0, 0, int((w + 160) / .75), 170), r=60, feather=70, a=.7); CT.kicker(fr, s, 60 + w / 2, 60, t, t0)
    return f, [(t0, 'kicker', 'type_short')]
def Dark(t0, d=.8, to=0.): return (lambda fr, t, M, px: fr.__imul__(1 - (1 - to) * ease(ramp(t, t0, d)))), [(t0, 'dark', 'subdrop')]
def cap(fr, t, t0, small, big, x, y=250, col=Y, size=104):
    """two-line face caption: mono label + large Playfair keyword, fitted to the free side"""
    if t < t0: return
    AN_w = CT.word(small, 'mono', 40, WH, 5)[3]; mono(fr, small, x, y, 40 if AN_w < 720 else int(40 * 720 / AN_w), WH, ramp(t, t0, .3), 'c', 5); sz = size
    while CT.run([(big, 'key', col)], sz)[1] > 740: sz -= 6
    it, w = CT.run([(big, 'key', col, (RED, 24, 4))], sz); CT.draw_run(fr, it, x - w / 2, y + 60 + sz * .8, t, t0 + .12)
# ---------------------------------------------------------------- small drawn props for the explainers
def poly(fr, p, col, a=1.):
    o = fr if a >= 1 else fr.copy(); cv2.fillPoly(o, [np.round(np.asarray(p) * 8).astype(np.int32)], tuple(int(v) for v in col[::-1]), cv2.LINE_AA, 3)
    if a < 1: fr[:] = fr * (1 - a) + o * a
def silcard(w, h, cap_, src=None):
    global SILP
    if cap_ in BACK: return photo(V + f'arch/back_{BACK[cap_]}.jpg', w, h, cy=.2, cap=cap_, src=src or 'RECONSTRUCTION')
    if SILP is None:
        im = np.zeros((620, 500, 3), np.uint8); im[:] = (86, 74, 64); cv2.circle(im, (250, 230), 104, (26, 22, 20), -1, cv2.LINE_AA); cv2.ellipse(im, (250, 620), (205, 250), 0, 180, 360, (26, 22, 20), -1, cv2.LINE_AA); SILP = V + 'arch/sil.png'; cv2.imwrite(SILP, cv2.GaussianBlur(im, (0, 0), 1.2))
    return photo(SILP, w, h, cap=cap_, src=src)
def T_(lid, cut):
    def f(w, n=1, off=0.):
        if isinstance(w, (int, float)): return max(0., w - cut)
        k = w.lower().strip('.,:?!'); ws = [(t, x.lower().strip('.,:?!"')) for t, x in WT[lid]]; hit = [t for t, x in ws if x == k] or [t for t, x in ws if x.startswith(k)]; hit = ([t for t in hit if t >= cut - .08] or hit) if n == 1 else hit; assert len(hit) >= n, (lid, w); return max(0., hit[n - 1] + off - cut)
    return f
def at0(sh, off):
    if isinstance(sh, Face): sh.t0 = max(0., off)
    return sh
HSRC = {}
SILP = None
BACK = {}
_XY = np.mgrid[:H // 8, :W // 8].astype(np.float32)
YY, XX = np.mgrid[:H, :W].astype(np.float32)
def subbtn(fr, t, F, x):
    u = ramp(t, F('subscribe'), .35)
    if u > 0: k = eback(u) * (1 - .08 * math.exp(-((t - F('subscribe') - .7) / .08) ** 2)); w, h = int(250 * k), int(48 * k); cv2.rectangle(fr, (x - w, 494 - h), (x + w, 494 + h), (45, 40, 225), -1, cv2.LINE_AA); mono(fr, 'SUBSCRIBE', x, 510, 44, WH, u, 'c', 6)
def lerp3(a, b, u): return tuple(int(lerp(p, q, u)) for p, q in zip(a, b))
def box(fr, x, y, w, h, c, u=1., fill=(26, 20, 16)):
    if u <= 0: return
    k = eback(u); w, h = w / 2 * k, h / 2 * k; cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), fill, -1); cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), c[::-1], 5, cv2.LINE_AA)
def bign(fr, s, x, y, size=330, col=WH, a=1.): im, p, b, w = CT.word(str(s), 'inter', size, col); CT.over(fr, im, x - w / 2 - p, y - b, a); return w
def sparks(fr, t, seed, n, col, vy=(.10, .16), vx=.0, size=2, a=1., soft=3):
    """floating particles: embers rise (vy > 0), ash and dust fall or drift (vy < 0 / small)"""
    r = np.random.RandomState(seed); g = np.zeros((H // 2, W // 2, 3), np.uint8)
    for x, y, v, q in r.rand(n, 4): yy = (y - t * (vy[0] + vy[1] * v)) % 1.1; xx = (x + vx * t * (.5 + v) + .02 * math.sin(t * (1 + 2 * q) + q * 9)) % 1; k = .55 + .45 * q; cv2.circle(g, (int(xx * W / 2), int(yy * H / 2)), 1 + int(size * q), tuple(int(c * k) for c in col[::-1]), -1, cv2.LINE_AA)
    fr += cv2.resize(cv2.addWeighted(g, 1, cv2.GaussianBlur(g, (0, 0), soft), 1.2, 0), (W, H)).astype(np.float32) * a
def leak(fr, u, col, x0=.15, y0=.2):
    """one soft sweep of coloured light, u 0..1, drifting to the right"""
    if not 0 < u < 1: return
    g = np.exp(-((_XY[1] / (W / 8) - x0 - .30 * u) ** 2 * 5 + (_XY[0] / (H / 8) - y0) ** 2 * 3)); fr += cv2.resize(g, (W, H))[..., None] * np.array(col[::-1], np.float32) * math.sin(math.pi * u)
def bars(fr, h):
    if h >= 1: fr[:int(h)] = 0; fr[-int(h):] = 0
def thump(fr, u, z=.05, sh=9):
    """camera reacts to the hit: small punch and shake that settle in .4 s"""
    if not 0 <= u < .5: return fr
    k = 1 + z * math.exp(-u * 7); dx, dy = sh * math.exp(-u * 11) * math.sin(u * 80), sh * .8 * math.exp(-u * 11) * math.cos(u * 70); k = max(k, 1 + 2 * max(abs(dx) / W, abs(dy) / H)); return cv2.warpAffine(fr.astype(np.float32), np.float32([[k, 0, W / 2 * (1 - k) + dx], [0, k, H / 2 * (1 - k) + dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
def bigk(t0, a, kw, y=.86, size=120, x=.5, w=760): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - w, int(y * 1440) - 170, int(x * 2560) + w, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W * x, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
def Place(t0, name, sub, x=64, y=150):
    """where we are: a pin, the name of the place, and the region or the country of today under it"""
    def f(fr, t, M, px):
        if t < t0: return
        u = eout(ramp(t, t0, .35)); w1 = CT.run([(name, 'serif', WH)], 92)[1]; w2 = CT.word(sub.upper(), 'mono', 36, WH, 3)[3]; w = max(w1, w2) + 150; CT.panel(fr, (0, int((y - 130) / .75), int((x + w) / .75), int((y + 100) / .75)), r=110, feather=80, a=.78 * u)
        cv2.rectangle(fr, (x, y - 70), (x + 8, int(y - 70 + 136 * u)), RED[::-1], -1); k = eback(ramp(t, t0 + .05, .3)); cx, cy = x + 52, y - 38
        if k > 0: r = max(2, int(20 * k)); cv2.fillPoly(fr, [np.int32([[cx - r + 2, cy + 7], [cx + r - 2, cy + 7], [cx, cy + int(2.2 * r)]])], RED[::-1], cv2.LINE_AA); cv2.circle(fr, (cx, cy), r, RED[::-1], -1, cv2.LINE_AA); cv2.circle(fr, (cx, cy), max(1, r // 3), (255, 255, 255), -1, cv2.LINE_AA)
        text(fr, [(name, 'serif', WH)], 92, x + 92, y, t, t0 + .08, 'l'); mono(fr, sub.upper(), x + 96, y + 56, 36, Y, ramp(t, t0 + .3, .3), 'l', 3)
    return f, [(t0, 'place:' + name, 'pin'), (t0 + .3, 'place_sub', 'type_short')]
CHX = {'ai_orestes': .66, 'ai_odoacer': .515}
def Chip(t0, img, name, sub, x=150, y=150):
    """who is speaking: a round portrait with the name and what they are"""
    c_ = {}
    def f(fr, t, M, px):
        if t < t0: return
        if 'i' not in c_: i = cv2.imread(AR + img + '.jpg'); h, w = i.shape[:2]; cx = CHX.get(img, .5) * w; k = .48 if img in CHX else .70; q = i[int(h * .02):int(h * (.02 + k)), int(cx - h * k / 2):int(cx + h * k / 2)]; c_['i'] = cv2.resize(q, (190, 190), interpolation=3).astype(np.float32); m = np.zeros((190, 190), np.uint8); cv2.circle(m, (95, 95), 92, 255, -1, cv2.LINE_AA); c_['m'] = m[..., None] / 255.
        u = eout(ramp(t, t0, .35)); x0, y0 = x - 95, y - 95; w1 = CT.word(name, 'mono', 44, Y, 4)[3]; w2 = CT.word(sub, 'mono', 32, WH, 2)[3]; CT.panel(fr, (0, 0, int((x + 130 + max(w1, w2) + 60) / .75), 380), r=110, feather=80, a=.7 * u); r = fr[y0:y0 + 190, x0:x0 + 190]; r[:] = r * (1 - c_['m'] * u) + c_['i'] * c_['m'] * u; cv2.circle(fr, (x, y), 95, Y[::-1], 4, cv2.LINE_AA)
        mono(fr, name, x + 122, y - 4, 44, Y, u, 'l', 4); mono(fr, sub, x + 122, y + 46, 32, WH, u, 'l', 2)
    return f, [(t0, 'person_chip:' + name, 'pop')]
def Say(lines, who, src, F, d, x=W / 2, sz=84):
    """a character speaks: their own words come up as film subtitles, with who said it and where the words are from"""
    q = [(max(0., F(*(w if isinstance(w, tuple) else (w,))) - .05) if w else .05, a, k) for w, a, k in lines]
    def f(fr, t, M, px):
        g = np.clip((np.arange(H, dtype=np.float32) / H - .62) / .25, 0, 1)[:, None, None]; fr *= 1 - .72 * g; bars(fr, 64); n = len(q); u_ = min(1., max(0., (d - t) / .12))
        for i, (t0, a, k) in enumerate(q):
            if t >= t0: text(fr, ([(a, 'serif', WH)] if a else []) + ([(k, 'key', Y, (Y, 20, 3))] if k else []), sz, x, 880 - (n - 1 - i) * 104, t, t0)
        if who: a, b = who.split('|'); u = eout(ramp(t, .1, .4)); ww = np.clip((900 - XX[:240, :]) / 500, 0, 1)[..., None]; hh = np.clip((240 - YY[:240, :]) / 70, 0, 1)[..., None]; fr[:240] *= 1 - .62 * u * ww * hh; mono(fr, a, 60, 128, 40, Y, u, 'l', 5); mono(fr, b, 60, 176, 36, (245, 247, 250), u, 'l', 3)
        if src: mono(fr, src, W - 44, H - 24, 24, (220, 225, 232), eout(ramp(t, .2, .4)), 'r', 1)
    return f, [(t0, 'said', 'hush') for t0, *_ in q]
def Snd(t0, n, sfx): return (lambda fr, t, M, px: None), [(t0, n, sfx)]   # a sound tied to an action inside a clip
class Hero:
    """a breathing pause in the story: one strong picture, no words, light and particles that fit its mood"""
    MOOD = {'pride': ((255, 200, 110), (255, 225, 170), 'c_hdeep c_hheavy', 'bells', .5), 'dread': ((90, 130, 220), (190, 210, 255), 'c_hdeep', 'f_wind', .5), 'storm': ((120, 150, 255), (150, 180, 255), 'c_hheavy c_hrev', 'f_wind', .8), 'grief': ((190, 200, 220), (200, 205, 215), 'c_hrev', 'f_wind', .5), 'calm': ((255, 225, 170), (255, 235, 200), 'c_hrev c_hdeep', 'bells', .5), 'verdict': ((255, 200, 120), (255, 230, 190), 'braam c_hheavy c_hdeep', 'quill', .6), 'justice': ((255, 150, 70), (230, 220, 205), 'braam c_hdeep', 'f_wind', .5), 'terror': ((255, 60, 50), (255, 90, 70), 'braam c_hdeep', 'f_wind', .5)}
    def __init__(s, n, d, mood): s.n, s.dur, s.mood = n, d, mood; s.sh = Mv(n, d, .15, 1., z=1.02, mv='crane_up' if mood == 'grief' else 'dolly_in', sfx='whoosh_cut'); s.c = s.MOOD[mood]; s.ev = [(0., 'cine_hit:' + s.c[2], 'cine')]
    def frame(s, t):
        lk, pc, *_ = s.c; soft = s.mood in ('dread', 'grief', 'calm'); fr = np.array(thump(s.sh.frame(t), t, .025 if soft else .055, 4 if soft else 11), np.float32)
        if s.mood == 'grief': sparks(fr, t + 5, 31, 90, (170, 176, 186), (-.02, -.05), .02, 1, .5, 1.); fr *= 1 - .22 * ease(t / s.dur)
        elif s.mood == 'storm': fr += np.float32([255, 190, 170]) * .42 * max([0.] + [1 - (t - q) / w for q, w in ((.0, .16), (.22, .10), (1.35, .14)) if 0 <= t - q < w])
        elif s.mood == 'terror': p = max(0., math.sin(t * 7.4)); fr *= np.float32([1 - .35 * p, 1 - .35 * p, 1 + .15 * p])
        else: sparks(fr, t, 34, 90, pc, (.015, .035), .01, 2, .5)
        if s.mood == 'dread': fr *= 1 - .22 * ease(t / s.dur)
        if t < .30 and s.mood != 'storm': fr += np.float32(lk[::-1]) * (.25 if soft else .45) * (1 - t / .30) ** 2
        leak(fr, t / 2.4, tuple(v * (.45 if soft else .6) for v in lk), .1, .15); bars(fr, getattr(s, 'bar', 96) * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3)))
        if s.n in HSRC: mono(fr, HSRC[s.n], W - 44, H - 34, 24, (235, 238, 242), 1, 'r', 1)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def _bg_room(t):
    from explain import _bg
    return _bg(t, 1.0)
def pin(n, ll, t, off=(80, -70), col='yellow', w=None): return dict(name=n, ll=ll, t=t, col=col), dict(text=(w or n).upper(), ll=ll, t=t + .1, kind='city', off=off, col=col)
def port(fr, n, x, y, w, h, u, rot=0, cap=None, src='WIKIMEDIA COMMONS', cy=.08, sc=1.): put(fr, photo(n, w, h, cy, cap=cap, src='SOURCE: ' + src), x, y, u, rot, sc)
def tick(fr, x, y, u, c=GN, s=1.):
    if u > 0: p = np.round(np.array([[-30, 0], [-6, 26], [38, -34]]) * s + [x, y]).astype(np.int32); cv2.polylines(fr, [p], False, c[::-1], int(13 * s), cv2.LINE_AA)
# ---- explainers, one for its own line
LS = lambda s, ll, t=0., **k: dict(text=s, ll=ll, t=t, **k)
