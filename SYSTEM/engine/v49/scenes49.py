# scene list for plan49 (exec'd inside it). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter title carries on under the first words
POSTGAP = {'L001': .30, 'L006': .35, 'L007': .2, 'L048': .35, 'L054': .35, 'L061': .35, 'L062': .35}
L, RT = -330, 300                                                                 # presenter shift: L = he sits left, text on the right
GOLD = (240, 190, 60); OG = (255, 150, 50); INK = (44, 30, 20); DRED = (176, 26, 30)
QUESTION = 'DID SHE ORDER IT?'
def FA(lid, sh, caps, tint='warm', prop=None, pev=(), punch=(), size=104):
    """face shot: caps = [(word, n, small, big, colour)], the newest one replaces the last"""
    x = 1530 if sh < 0 else 450
    def mk(d, F):
        cs = [(F(w, n), s, b, c) for w, n, s, b, c in caps]
        sz = size                                                                  # both lines stay 60 px inside the frame edge
        while max(max(CT.run([(b, 'key', Y)], sz)[1], CT.kw(q)) for _, q, b, _ in cs) > 2 * (min(x, W - x) - 60) and sz > 60: sz -= 2
        def el(fr, t):
            cur = [c for c in cs if t >= c[0]]
            if prop: prop(fr, t, F, 1605 if sh < 0 else x)
            if cur: cap(fr, t, cur[-1][0], cur[-1][1], cur[-1][2], x, 215, cur[-1][3], sz)
        ev = [(c[0], 'face_caption', 'tick_big') for c in cs] + [(F(*(w if isinstance(w, tuple) else (w,))), n, s) for w, n, s in pev]
        return Face(lid, d, sh, el, ev, tint, 0., [F(*(p if isinstance(p, tuple) else (p,))) for p in punch])
    return mk
def subbtn(fr, t, F, x):
    u = ramp(t, F('subscribe'), .35)
    if u > 0: k = eback(u) * (1 - .08 * math.exp(-((t - F('subscribe') - .7) / .08) ** 2)); w, h = int(250 * k), int(48 * k); cv2.rectangle(fr, (x - w, 494 - h), (x + w, 494 + h), (45, 40, 225), -1, cv2.LINE_AA); mono(fr, 'SUBSCRIBE', x, 510, 44, WH, u, 'c', 6)
def lerp3(a, b, u): return tuple(int(lerp(p, q, u)) for p, q in zip(a, b))
def sidephoto(n, w, h, word, cy=.2, cap=None, src=None, ring=None, y=745):
    def f(fr, t, F, x):
        put(fr, photo(n, w, h, cy, cap=cap, src=src) if n else silcard(w, h, cap), x, y, ramp(t, F(word), .3), 2.5)
        if ring: u = eout(ramp(t, F(ring), .4)); cv2.ellipse(fr, (x, y - 34), (int(w * .66), int(h * .50)), -4, -100, -100 + 360 * u, RED[::-1], 12, cv2.LINE_AA) if u > 0 else None
    return f
def qchip(fr, t, F, x):                                                            # the open question comes back
    u = ramp(t, F('nobody') + .1, .3); w = CT.word(QUESTION, 'mono', 48, WH, 2)[3] / 2 + 34; x = min(x, W - 50 - w)
    if u > 0: y = 690; cv2.rectangle(fr, (int(x - w), y - 54), (int(x + w), y + 54), (24, 18, 14), -1); cv2.rectangle(fr, (int(x - w), y - 54), (int(x + w), y + 54), Y[::-1], 4, cv2.LINE_AA); mono(fr, QUESTION, x, y + 17, 48, Y, u, 'c', 2)
def poll(fr, t, F, x):
    for i, (w, s, c) in enumerate((("Catherine's", 'HER ORDER', RED), ('Orlov', 'ORLOV ALONE', Y), ('drunken', 'A DRUNKEN FIGHT', CY))):
        u = ramp(t, F(w), .3); y = 520 + i * 135
        if u > 0: cv2.rectangle(fr, (x - 300, y - 52), (x + 300, y + 52), (24, 18, 14), -1); cv2.rectangle(fr, (x - 300, y - 52), (x + 300, y + 52), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, y + 16, 46, c, u, 'c', 3)
# ---- the suspicion meter: comes back in every chapter and only climbs until the last scene
def meter(fr, a, b, u, y, al=1., x0=None):
    """10 segments; filled from a to b as u goes 0..1"""
    v = a + (b - a) * u; w, g = 78, 10; tw = 10 * (w + g) + 330; x0 = (W - tw) // 2 if x0 is None else x0
    if al <= 0: return
    mono(fr, 'SUSPICION', x0, y + 31, 42, RED if v > 5.5 else WH, al, 'l', 5)
    for i in range(10):
        q = clamp(v - i); x = x0 + 330 + i * (w + g); c = lerp3((255, 205, 40), (235, 40, 45), i / 9.); cv2.rectangle(fr, (x, y), (x + w, y + 36), (46, 40, 38), -1)
        if q > 0: cv2.rectangle(fr, (x, y), (x + int(w * q), y + 36), c[::-1], -1)
def Susp(t0, a, b):
    """meter over a story shot """
    def f(fr, t, M, px):
        al = ramp(t, t0 - .3, .25)
        if al > 0: CT.panel(fr, (300, 1260, 2260, 1420), r=60, feather=40, a=.8 * al); meter(fr, a, b, eout(ramp(t, t0, .5)), 988, al)
    return f, [(max(0, t0 - .3), 'meter:%d>%d' % (a, b), 'counter', .7), (t0 + .5, 'meter_land', 'thud')]
# ---- the motif of this video: a letter with a red wax seal; it cracks, the paper tears and the picture is behind it
_env = {}
def envelope():
    """drawn letter with a wax seal, bigger than the frame so that it can move; plus the tear line (x for every row) and the seal alone"""
    if 'a' not in _env:
        r = np.random.RandomState(9); o = np.zeros((H, W, 3), np.float32) + np.float32([150, 190, 214]); n = sum(a * cv2.resize(r.rand(H // k + 2, W // k + 2).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) for k, a in ((90, .5), (24, .3), (5, .2))); o *= (.84 + .30 * n)[..., None]; o *= (1 - .42 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.25, 0, 1) ** 2)[..., None]
        sh = np.zeros((H, W), np.uint8)
        for a, b in (((0, 0), (960, 560)), ((1920, 0), (960, 560)), ((0, 1080), (800, 470)), ((1920, 1080), (1120, 470))): cv2.line(sh, a, b, 255, 7, cv2.LINE_AA)
        o *= (1 - .55 * cv2.GaussianBlur(sh, (0, 0), 5) / 255.)[..., None]; g = np.linspace(0, 2 * np.pi, 90, endpoint=False); q = 205 + 12 * np.sin(g * 5 + 1) + 9 * np.sin(g * 8 + 2) + 6 * np.sin(g * 13); P_ = np.stack([960 + q * np.cos(g), 560 + q * np.sin(g)], 1); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(P_ * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        s = np.roll(cv2.GaussianBlur(m, (0, 0), 14), (16, 10), (0, 1)) / 255.; o *= (1 - .6 * s)[..., None]; hgt = cv2.GaussianBlur(m, (0, 0), 9).astype(np.float32) / 255; cv2.circle(m2 := np.zeros((H, W), np.uint8), (960, 560), 150, 255, 10, cv2.LINE_AA); im, pad, bs, w = CT.word('E', 'key', 250, (255, 255, 255)); f = np.zeros((H, W, 3), np.float32); CT.over(f, im, 960 - w / 2 - pad, 560 + 82 - bs); hgt += .35 * cv2.GaussianBlur(m2, (0, 0), 3) / 255. + .4 * cv2.GaussianBlur(np.clip(f[..., 0], 0, 255), (0, 0), 2.5) / 255.
        gy, gx = np.gradient(hgt); lit = np.clip(1 - 11 * (gx * .6 + gy * .8), .35, 2.2); wax = np.float32([26, 20, 158]) * lit[..., None] + 70 * np.clip(lit - 1.35, 0, 1)[..., None]; a = m[..., None] / 255.; o = o * (1 - a) + wax * a
        ys = np.arange(H); k = np.arange(0, H + 60, 45); jag = np.interp(ys, k, 960 + r.uniform(-46, 46, len(k))) + r.uniform(-2, 2, H); _env['a'] = (np.clip(o, 0, 255).astype(np.uint8), jag.astype(np.float32))
    return _env['a']
def unseal(fr, t, tc):
    """t: time since the letter appeared, tc: moment of the crack; draws the letter over the picture fr"""
    e, jag = envelope(); z = 1.06 + .05 * t / tc; u = t - tc; kick = 10 * math.exp(-u * 14) * math.sin(u * 90) if u > 0 else 0; o = cv2.warpAffine(e, np.float32([[z, 0, W / 2 * (1 - z) + kick], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); j = (jag - W / 2) * z + W / 2; v = ramp(u, .13, .42)
    if u > 0:
        c = np.clip(u / .11, 0, 1) * H * .5; ys = np.arange(max(0, int(H / 2 - c)), min(H, int(H / 2 + c)), 4); q = np.round(np.stack([j[ys], ys], 1) * 8).astype(np.int32); cv2.polylines(o, [q], False, (12, 10, 20), 9, cv2.LINE_AA, 3)
    if v <= 0: return o
    s = 1150 * v ** 2.1; L_ = np.clip(j[:, None] - s - XX, 0, 1)[..., None]; R_ = np.clip(XX - j[:, None] - s, 0, 1)[..., None]; k = int(s); d = np.clip(1 - np.minimum(np.abs(XX - (j[:, None] - s)), np.abs(XX - (j[:, None] + s))) / 40, 0, 1)[..., None]; fr = fr * (1 - .5 * d * (1 - v)) + 60 * (1 - v)
    lft = np.empty_like(o); lft[:, :W - k] = o[:, k:] if k < W else 0; lft[:, W - k:] = 0; rgt = np.empty_like(o); rgt[:, k:] = o[:, :W - k]; rgt[:, :k] = 0; return fr * (1 - L_ - R_) + lft * L_ + rgt * R_
class Seal:
    def __init__(s, sh, tc=.24): s.sh, s.dur, s.n, s.tc = sh, sh.dur, sh.n, tc; s.ev = [(0., 'letter', 'paper'), (tc, 'motif:seal', 'seal')] + [e for e in sh.ev if not (e[0] == 0. and e[1].startswith('cut:'))]
    def frame(s, t): fr = s.sh.frame(t); return unseal(fr, t, s.tc) if t < s.tc + .55 else fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
# ---- one unbroken move: the window at Ropsha, the hand that writes, the seal, and the words inside
class LongShot:
    n = 'longshot'
    def __init__(s, d, F):
        o = dur('L033') + GAP - next(q for q, y in WT['L033'] if y == 'Orlov') + F('Orlov'); w = lambda x: next(q for q, y in WT['L034'] if y.lower().strip('"').startswith(x)) + o; s.dur = d; s.a, s.b, s.c = F('Catherine') - .30, F('Two') + .85, F('own') - .1; s.q1, s.q2, s.q3 = w('our'), w('very'), w('says'); s.f = [cv2.imread(UP + q + '.jpg') for q in ('lswindow', 'lswrite', 'lsseal')]
        s.ev = [(0., 'cut:lswindow', 'whoosh_cut'), (.35, 'tag:ROPSHA', 'tick_big'), (s.a, 'long:through', 'whoosh_soft'), (s.a + .5, 'long:quill', 'type_short'), (s.b, 'long:wax', 'whoosh_soft'), (s.b + .5, 'tag:2 LETTERS SURVIVE', 'tick_big'), (s.c, 'motif:seal', 'seal'), (s.c + .35, 'long:paper', 'paper'), (s.q1, 'words:freak', 'tick_big'), (s.q3, 'long:closer', 'whoosh_soft'), (s.q2, 'words:very ill', 'hit')]
    def im(s, i, z, cx=.5, cy=.5, ox=.5, oy=.5):
        k = W / s.f[i].shape[1]; A = np.float32([[z * k, 0, ox * W - z * cx * W], [0, z * k, oy * H - z * cy * H]]); return cv2.warpAffine(s.f[i], A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    def frame(s, t):
        E = lambda x, y, u: math.exp(lerp(math.log(x), math.log(y), u)); mix = lambda a, b, u: a * (1 - u) + b * u
        if t < s.a + .6:
            u = ramp(t, 0, s.a + .6); q = ease(u) * .4 + u ** 3 * .6; fr = s.im(0, E(1.04, 3.0, q), .55, .45, lerp(.55, .5, q), lerp(.45, .5, q)); AN.tag(fr, 'ROPSHA, JULY 1762', .05 * W, .90 * H, 'yellow', eout(ramp(t, .35, .3)) * (1 - ramp(t, s.a, .2)))
        if t >= s.a and t < s.b + .6: u = ramp(t, s.a, s.b + .6 - s.a); g = s.im(1, E(1.03, 2.4, u ** 1.5), .52, .58); fr = g if t >= s.a + .6 else mix(fr, g, ease(ramp(t, s.a, .6)))
        if t >= s.b and t < s.c + .75:
            u = ramp(t, s.b, s.c + .3 - s.b); g = s.im(2, E(1.03, 1.35, u), .5, .5); fr = g if t >= s.b + .6 else mix(fr, g, ease(ramp(t, s.b, .6))); AN.tag(fr, '2 OF HIS LETTERS SURVIVE', .05 * W, .90 * H, 'yellow', eout(ramp(t, s.b + .5, .3)) * (1 - ramp(t, s.c - .1, .15)))
        if t >= s.c - .3:
            v = t - s.c; z = 1 + .035 * max(0., v) + .05 * ease(ramp(t, s.q3, 1.0)); p = _bg_room(t) * .7; put(p, parch(1360, 760, 'ALEXEI ORLOV TO CATHERINE', ()), W / 2, 560, 1, -1.2, z); text(p, [('\u201cOur ', 'serif', INK), ('freak', 'key', DRED, (RED, 22, 3))], int(150 * z), W / 2, 500, t, s.q1); text(p, [('is ', 'serif', INK), ('very ill', 'key', DRED, (RED, 22, 3)), ('\u201d', 'serif', INK)], int(150 * z), W / 2, 700, t, s.q2 - .1); mono(p, 'HIS WORDS, TRANSLATED', W / 2, 850, 34, INK, ramp(t, s.c + .5, .3), 'c', 5)
            if v < .6: l = unseal(p, v + .3, .3); fr = l if v >= 0 else mix(fr, l, ease(ramp(v, -.3, .3)))
            else: fr = p
        return fr
YY, XX = np.mgrid[:H, :W].astype(np.float32)
# ---- explainer bodies
def box(fr, x, y, w, h, c, u=1., fill=(26, 20, 16)):
    if u <= 0: return
    k = eback(u); w, h = w / 2 * k, h / 2 * k; cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), fill, -1); cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), c[::-1], 5, cv2.LINE_AA)
def bign(fr, s, x, y, size=330, col=WH, a=1.): im, p, b, w = CT.word(str(s), 'inter', size, col); CT.over(fr, im, x - w / 2 - p, y - b, a); return w
def Xtimeline(ttl, items, bg='grid', dim=.22):
    def mk(d, F):
        it = [(F(*(w if isinstance(w, tuple) else (w,))), a, b, c) for w, a, b, c in items]; n = len(it); X0 = [lerp(330, W - 330, i / max(1, n - 1)) for i in range(n)]
        def fn(fr, t):
            CT.kicker(fr, ttl, W / 2, 160, t, 0); u = 0
            for i in range(n - 1): u += eout(ramp(t, it[i + 1][0] - .35, .4)) / (n - 1)
            cv2.line(fr, (330, 640), (W - 330, 640), (70, 64, 60), 6, cv2.LINE_AA); cv2.line(fr, (330, 640), (int(lerp(330, W - 330, u)), 640), Y[::-1], 8, cv2.LINE_AA)
            for (t0, a, b, c), x in zip(it, X0):
                k = ramp(t, t0, .3)
                if k > 0: cv2.circle(fr, (int(x), 640), int(24 * eback(k)), c[::-1], -1, cv2.LINE_AA); text(fr, [(a, 'inter', c)], 120 if n < 4 else 80, x, 560, t, t0); mono(fr, b, x, 750, 42 if n < 4 else 32, WH, k, 'c', 3)
        return Ex(d, fn, [(q[0], 'mark:' + q[1], 'hit') for q in it], bg, dim)
    return mk
def sparks(fr, t, seed, n, col, vy=(.10, .16), vx=.0, size=2, a=1., soft=3):
    """floating particles: embers rise (vy > 0), ash and dust fall or drift (vy < 0 / small)"""
    r = np.random.RandomState(seed); g = np.zeros((H // 2, W // 2, 3), np.uint8)
    for x, y, v, q in r.rand(n, 4): yy = (y - t * (vy[0] + vy[1] * v)) % 1.1; xx = (x + vx * t * (.5 + v) + .02 * math.sin(t * (1 + 2 * q) + q * 9)) % 1; k = .55 + .45 * q; cv2.circle(g, (int(xx * W / 2), int(yy * H / 2)), 1 + int(size * q), tuple(int(c * k) for c in col[::-1]), -1, cv2.LINE_AA)
    fr += cv2.resize(cv2.addWeighted(g, 1, cv2.GaussianBlur(g, (0, 0), soft), 1.2, 0), (W, H)).astype(np.float32) * a
_XY = np.mgrid[:H // 8, :W // 8].astype(np.float32)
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
class Chapter:
    """a moving story shot that carries the chapter title: riser, hit, words over the lower part, danger meter climbs, words leave, the shot runs on under his next words"""
    def __init__(s, d, n, a, kw, cur, im, ld, te, mt): s.dur, s.x, s.ld, s.n, s.te, s.mt = d, (n, a, kw, cur), ld, im, te, mt; s.sh = Mv(im, d, .1, 1., z=1.02, mv=('truck_right', 'dolly_in', 'crane_up', 'dolly_in', 'truck_left', 'crane_down')[cur]); s.ev = [(0., 'chapter', 'whoosh_soft'), (ld, 'cine_hit:' + ('braam c_hheavy', 'c_hdeep', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep', 'c_hrev c_hdeep')[cur], 'cine'), (ld + .2, 'chapter_text', 'whoosh_soft'), (ld + .55, 'meter:%d>%d' % mt, 'counter', .6), (ld + 1.2, 'meter_land', 'thud')]
    def frame(s, t):
        u = t - s.ld; n, a, kw, cur = s.x; out = ease(ramp(t, s.te - .30, .35)); fr = np.array(thump(s.sh.frame(t), u, .045, 9), np.float32)
        if 0 <= u < .30: fr += 60 * (1 - u / .30) ** 2
        leak(fr, u / 1.6, (150, 95, 45)); al = (1 - out) * eout(ramp(t, s.ld - .05, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .42) / .34, 0, 1)[:, None, None]; fr *= 1 - .84 * g * al; bars(fr, 92 * eout(t / .4) * (1 - out))
        if u >= 0 and al > 0:
            o = fr.copy(); mono(o, f'CHAPTER {n}', W / 2, 700, 44, (255, 120, 110), ramp(u, .02, .25), 'c', 12); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150, W / 2, 850, u, .10, 'c', .06); meter(o, *s.mt, eout(ramp(u, .55, .6)), 922, ramp(u, .3, .25)); k = 1 - out; fr = fr * (1 - k) + o * k
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """the name of the video over the strongest picture: hit, first line, second hit on the name, room for the music"""
    K = 1.2
    def __init__(s, d): s.dur = d; s.n = 'title'; s.sh = Mv('title', d, .1, 1., z=1.02, sfx='whoosh_cut'); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.02, 'motif:seal', 'seal'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .50) / .28, 0, 1)[:, None, None]; fr *= 1 - .88 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 50, (255, 190, 90), (.02, .05), .01, 2, .6)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 110, 50), .8, .3); leak(fr, u / 2., (200, 60, 30), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('Did She Murder Her Husband?', 'serif', WH)], 96, W / 2, 775, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Catherine the Great', 'key', Y, (Y, 30, 5))], int(180 * z), W / 2, 945, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def Vline(k=0): return (lambda fr, t, M, px: (CT.panel(fr, (240, 1110, 2320, 1400), r=150, feather=70, a=.85), mono(fr, 'ALEXEI ORLOV TO CATHERINE, TRANSLATION', W / 2, 1010, 30, GR, 1, 'c', 4), text(fr, [('\u201cEverything is ready for you ', 'serif', WH), ('to be proclaimed.\u201d', 'key', Y, (Y, 18, 3))], 80, W / 2, 940, 9, 0))), []
def bigk(t0, a, kw, y=.86, size=120, x=.5, w=760): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - w, int(y * 1440) - 170, int(x * 2560) + w, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W * x, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
def Snd(t0, n, sfx): return (lambda fr, t, M, px: None), [(t0, n, sfx)]   # a sound tied to an action inside a clip
def trailer(d):
    it = [('trcarriage', 1.), ('banquet', 1.), ('cguard', 1.), ('letters3', 1.), ('snuffed', 1.), ('torches', 1.), ('handed', 1.), ('dig', 2.6), ('procession', 1.), ('orlovcrown', 1.)]; n = len(it); T1 = d - TITLE; r = []
    B_ = [T1 * (i / n) ** .93 for i in range(n + 1)]; B_ = [round(b * FPS) / FPS for b in B_]
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(TRP.get(c, c), B_[i + 1] - B_[i], s, 1.4, [Vline()] if .5 < B_[i] < 3.6 or i == 1 else [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
TRP = {'trcarriage': 'ch1'}
class Hero:
    """a breathing pause in the story: one strong picture, no words, light and particles that fit its mood"""
    MOOD = {'pride': ((255, 200, 110), (255, 225, 170), 'c_hdeep c_hheavy', 'bells', .5), 'dread': ((90, 130, 220), (190, 210, 255), 'c_hdeep', 'f_wind', .5), 'storm': ((120, 150, 255), (150, 180, 255), 'c_hheavy c_hrev', 'f_wind', .8), 'grief': ((190, 200, 220), (200, 205, 215), 'c_hrev', 'f_wind', .5), 'calm': ((255, 225, 170), (255, 235, 200), 'c_hrev c_hdeep', 'bells', .5), 'justice': ((255, 150, 70), (230, 220, 205), 'braam c_hdeep', 'f_wind', .5), 'terror': ((255, 60, 50), (255, 90, 70), 'braam c_hdeep', 'f_wind', .5)}
    def __init__(s, n, d, mood): s.n, s.dur, s.mood = n, d, mood; s.sh = Mv(n, d, .15, 1., z=1.02, mv='crane_up' if mood == 'grief' else 'dolly_in', sfx='whoosh_cut'); s.c = s.MOOD[mood]; s.ev = [(0., 'cine_hit:' + s.c[2], 'cine')]
    def frame(s, t):
        lk, pc, *_ = s.c; soft = s.mood in ('dread', 'grief', 'calm'); fr = np.array(thump(s.sh.frame(t), t, .025 if soft else .055, 4 if soft else 11), np.float32)
        if s.mood == 'grief': sparks(fr, t + 5, 31, 90, (170, 176, 186), (-.02, -.05), .02, 1, .5, 1.); fr *= 1 - .22 * ease(t / s.dur)
        elif s.mood == 'storm': fr += np.float32([255, 190, 170]) * .42 * max([0.] + [1 - (t - q) / w for q, w in ((.0, .16), (.22, .10), (1.35, .14)) if 0 <= t - q < w])
        elif s.mood == 'terror': p = max(0., math.sin(t * 7.4)); fr *= np.float32([1 - .35 * p, 1 - .35 * p, 1 + .15 * p])
        else: sparks(fr, t, 34, 90, pc, (.015, .035), .01, 2, .5)
        if s.mood == 'dread': fr *= 1 - .22 * ease(t / s.dur)
        if t < .30 and s.mood != 'storm': fr += np.float32(lk[::-1]) * (.25 if soft else .45) * (1 - t / .30) ** 2
        leak(fr, t / 2.4, tuple(v * (.45 if soft else .6) for v in lk), .1, .15); bars(fr, 96 * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3))); return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class End:
    BL, BR, SU = (132, 339, 630, 354), (1158, 339, 630, 354), (960, 516, 112)
    def __init__(s, d): s.dur = d; s.ev = [(0., 'end_in', 'whoosh_soft'), (.5, 'box_l', 'paper_pin'), (.8, 'box_r', 'paper_pin'), (1.2, 'subscribe', 'pop')]
    def frame(s, t):
        fr = _bg_room(t) * .5; text(fr, [('Keep watching the ', 'serif', WH), ('next case', 'key', Y, (Y, 18, 3))], 80, W / 2, 210, t, .1)
        for i, (x, y, w, h) in enumerate((s.BL, s.BR)):
            if ramp(t, .5 + .3 * i, .3) > 0: cv2.rectangle(fr, (x - 8, y - 8), (x + w + 8, y + h + 8), Y[::-1], 3, cv2.LINE_AA); fr[y:y + h, x:x + w] *= .3
        if t > 1.2: cv2.circle(fr, s.SU[:2], int(s.SU[2] * eback(ramp(t, 1.2, .4))), (18, 16, 16), -1, cv2.LINE_AA); cv2.circle(fr, s.SU[:2], int(s.SU[2] + 8 + 5 * math.sin(t * 3)), RED[::-1], 5, cv2.LINE_AA)
        mono(fr, 'LEGENDS & BETRAYALS', W / 2, 900, 40, WH, ramp(t, 1.4, .4), 'c', 10); return fr
def _bg_room(t):
    from explain import _bg
    return _bg(t, 1.0)
def pin(n, ll, t, off=(80, -70), col='yellow', w=None): return dict(name=n, ll=ll, t=t, col=col), dict(text=(w or n).upper(), ll=ll, t=t + .1, kind='city', off=off, col=col)
LS = lambda s, ll, t=0., **k: dict(text=s, ll=ll, t=t, **k)
def big(t0, s, x=.5, y=.62, size=230, col=WH): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - 760, int(y * 1440) - 270, int(x * 2560) + 760, int(y * 1440) + 70), r=200, feather=100, a=.55), text(fr, [(s, 'inter', col)], size, x * W, y * H, t, t0)) if t >= t0 else None), [(t0, 'big:' + s, 'boom')]
def Vq(a, b): return (lambda fr, t, M, px: (CT.panel(fr, (240, 1080, 2320, 1420), r=150, feather=70, a=.85 * eout(ramp(t, a - .2, .3))), text(fr, [('\u201cEverything is ready for you ', 'serif', WH)], 92, W / 2, 890, t, a), text(fr, [('to be proclaimed.\u201d', 'key', Y, (Y, 22, 3))], 110, W / 2, 1005, t, b))), [(a, 'quote', 'whoosh_soft'), (b, 'quote2', 'tick_big')]
def Nm(x, n): x.n = n; return x
def Xthousands(d, F):
    a = F('thousands') if d > 1 else .2
    def fn(fr, t):
        r = np.random.RandomState(5); u = ramp(t, 0, max(.6, a + .4)); base = eout(u); n = int(230 * base); P_ = sorted(((r.randint(-40, 1960), r.randint(420, 1040)) for _ in range(230)), key=lambda q: q[1])
        for i, (x, y) in enumerate(P_):
            if (i * 97) % 230 < n: s = .5 + (y - 420) / 620; person(fr, x + 30 * t * s, y, 105 * s + 26, lerp3((34, 66, 48), (70, 140, 96), s - .5))
        CT.panel(fr, (430, 130, 2130, 760), r=200, feather=120, a=.85); text(fr, [('She leads ', 'serif', WH), ('thousands', 'key', Y, (Y, 34, 5))], 170, W / 2, 330, t, a); mono(fr, 'IN UNIFORM, ON HORSEBACK', W / 2, 430, 46, WH, ramp(t, min(a + .5, d - .5), .3), 'c', 5)
    return Ex(d, fn, [(0, 'army', 'counter', max(.6, a + .4)), (a, 'text', 'boom'), (min(a + .5, d - .5), 'label', 'type_short')])
def port(fr, n, x, y, w, h, u, rot=0, cap=None, src='WIKIMEDIA COMMONS', cy=.08, sc=1.): put(fr, photo(n, w, h, cy, cap=cap, src='SOURCE: ' + src), x, y, u, rot, sc)
def tick(fr, x, y, u, c=GN, s=1.):
    if u > 0: p = np.round(np.array([[-30, 0], [-6, 26], [38, -34]]) * s + [x, y]).astype(np.int32); cv2.polylines(fr, [p], False, c[::-1], int(13 * s), cv2.LINE_AA)
def Xcolic(d, F):
    a, b, c = F('official'), F('sudden'), F('colic')
    def fn(fr, t):
        put(fr, parch(1240, 820, 'TO THE PEOPLE OF RUSSIA', ()), W / 2, 560, ramp(t, -.1, .3), -1.5, 1 + .012 * t); mono(fr, 'CAUSE OF DEATH', W / 2, 400, 46, INK, ramp(t, a + .3, .3), 'c', 6); text(fr, [('a sudden attack of', 'serif', INK)], 104, W / 2, 540, t, b); text(fr, [('colic', 'key', DRED, (RED, 28, 4))], 210, W / 2, 740, t, c); AN.stamp(fr, t, a + .8, 'OFFICIAL', .70, .80, 'red', -8)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a + .3, 'label', 'type_short'), (b, 'text', 'tick_big'), (c, 'colic', 'hit'), (a + .8, 'stamp', 'stamp')], 'room')
def Xhero49(d, F):
    a = F('King') if d > 1.6 else .15
    def fn(fr, t):
        port(fr, 'fred', 620, 540, 520, 640, ramp(t, -.1, .3), -2.5, cap='FREDERICK II', sc=1 + .015 * t); text(fr, [('His ', 'serif', WH), ('hero', 'key', Y, (Y, 30, 5))], 170, 1340, 500, t, a); mono(fr, 'THE KING OF PRUSSIA', 1340, 620, 46, WH, ramp(t, a + .2, .3), 'c', 4); mono(fr, "RUSSIA'S ENEMY", 1340, 710, 46, RED, ramp(t, a + .45, .3), 'c', 4)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (a, 'text', 'tick_big'), (a + .2, 'label', 'type_short'), (a + .45, 'enemy', 'hit')], 'room')
def Xbooks(d, F):
    a = F('everything') if d > 1.5 else .3
    def fn(fr, t):
        r = np.random.RandomState(3); n = 11
        for i in range(n):
            u = ramp(t, .04 + i * .07, .22)
            if u <= 0: continue
            w, h = r.randint(420, 640), 58; x, y = 560 + r.randint(-26, 26), 900 - i * 66 - int(90 * (1 - eout(u))); c = [(120, 34, 30), (34, 62, 92), (46, 78, 50), (96, 66, 30), (70, 40, 80)][i % 5]; cv2.rectangle(fr, (x - w // 2, y - h), (x + w // 2, y), c[::-1], -1); cv2.rectangle(fr, (x - w // 2, y - h), (x + w // 2, y), (14, 12, 12), 3); [cv2.line(fr, (x + int(q * w), y - h), (x + int(q * w), y), (60, 170, 210), 5) for q in (-.36, -.30, .30, .36)]
        text(fr, [('She read', 'serif', WH)], 120, 1330, 480, t, .05); text(fr, [('everything.', 'key', Y, (Y, 30, 5))], 170, 1330, 670, t, a)
    return Ex(d, fn, [(.04, 'books', 'counter', .8), (.05, 'text', 'type_short'), (a, 'keyword', 'hit')], 'room')
def X17(d, F):
    a = F('seventeen') if d < 3 else .1
    def fn(fr, t):
        u = eout(ramp(t, .05, .9)); CT.kicker(fr, '1745 TO 1762', W / 2, 90, t, 0); g = 130 * ease(ramp(t, .2, 1.4)); port(fr, 'catyoung', 520 - g, 540, 400, 500, ramp(t, -.1, .3), -2, 'CATHERINE'); port(fr, 'peteryoung', 1400 + g, 540, 400, 500, ramp(t, -.1, .3), 2, 'PETER'); bign(fr, int(round(17 * u)), W / 2, 600, 340, Y); text(fr, [('cold ', 'serif_i', WH), ('years', 'key', Y, (Y, 20, 3))], 110, W / 2, 770, t, .5)
    return Ex(d, fn, [(0, 'photos', 'paper_pin'), (.05, 'counter', 'counter', .9), (.95, 'land', 'boom')], 'room')
def Xbrothers(d, F):
    a = F('soldiers') if d > 1.2 else .4
    def fn(fr, t):
        CT.kicker(fr, 'THE ORLOVS', W / 2, 60, t, 0); [thread(fr, (960, 420), (x, 420), ramp(t, .1 + i * .12, .3), RED, 7, 30) for i, x in enumerate((420, 1500))]; port(fr, 'grigory', 960, 440, 330, 400, ramp(t, -.1, .3), 0, 'GRIGORY'); port(fr, 'alexei', 420, 460, 330, 400, ramp(t, .15, .3), -3, 'ALEXEI'); port(fr, 'fyodor', 1500, 460, 330, 400, ramp(t, .3, .3), 3, 'FYODOR'); text(fr, [('Brothers. ', 'serif', WH), ('Soldiers.', 'key', Y, (Y, 24, 4))], 120, W / 2, 940, t, a)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.1, 'string', 'string'), (.15, 'photo2', 'paper_pin'), (.3, 'photo3', 'paper_pin'), (a, 'text', 'hit')], 'room')
def Xrumour(d, F):
    q = [F('divorce'), F('lock') if d > F('lock') else 9]
    def fn(fr, t):
        CT.kicker(fr, 'WHAT PEOPLE WHISPERED', W / 2, 90, t, 0); port(fr, 'catmirror', 960, 480, 380, 480, ramp(t, -.1, .3), -1.5, 'CATHERINE', cy=.5); text(fr, [('He will ', 'serif', WH), ('divorce her.', 'key', RED, (RED, 24, 4))], 130, W / 2, 940, t, q[0]); u = eout(ramp(t, q[0] + .2, .35)); cv2.line(fr, (740, 230), (int(lerp(740, 1180, u)), int(lerp(230, 740, u))), RED[::-1], 14, cv2.LINE_AA) if u > 0 else None
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (q[0], 'text', 'tick_big'), (q[0] + .2, 'cross', 'marker', .35)], 'room')
def Xsix(d, F):
    a, b = F('ruled'), F('barely')
    def fn(fr, t):
        CT.kicker(fr, '25 DECEMBER 1761 TO 28 JUNE 1762', W / 2, 110, t, 0); n = clamp((t - a) / max(.4, b - a)) * 6
        for i, m in enumerate(('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUNE')): x = 330 + i * 252; u = eout(clamp(n - i)); cv2.rectangle(fr, (x - 108, 330), (x + 108, 560), (50, 46, 46), -1); cv2.rectangle(fr, (x - 108, int(560 - 230 * u)), (x + 108, 560), (RED if i == 5 else GOLD)[::-1], -1) if u > 0 else None; mono(fr, m, x, 465, 58, (24, 20, 18) if u > .6 and i < 5 else WH, 1, 'c', 2)
        text(fr, [('Emperor for ', 'serif', WH), ('six months', 'key', Y, (Y, 30, 5))], 150, W / 2, 800, t, b)
    return Ex(d, fn, [(a, 'months', 'counter', max(.4, b - a)), (b, 'text', 'boom')])
def Xabdic(d, F):
    a = F('abdication')
    def fn(fr, t):
        put(fr, parch(1160, 800, 'ACT OF ABDICATION', ()), W / 2, 560, 1, -2, 1 + .012 * t); text(fr, [('Peter III', 'key', INK)], 130, W / 2, 450, 9, 0); text(fr, [('gives up the throne', 'serif', INK)], 100, W / 2, 590, 9, 0); u = eout(ramp(t, .35, .6)); s = np.linspace(0, u, 60); p = np.stack([740 + 440 * s, 760 - 46 * np.sin(s * 21) * (1 - .6 * s) - 20 * s], 1); cv2.polylines(fr, [np.round(p * 8).astype(np.int32)], False, (70, 34, 24), 7, cv2.LINE_AA, 3) if u > 0 else None; AN.stamp(fr, t, max(a, .95), '29 JUNE 1762', .67, .82, 'red', -6)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (.35, 'signature', 'type_short'), (max(a, .95), 'stamp', 'stamp')], 'room')
def Xday(d, F):
    a = F('empire') if d > 2 else .3
    def fn(fr, t):
        CT.kicker(fr, '28 AND 29 JUNE 1762', W / 2, 100, t, 0); u = ease(ramp(t, a, .7)); port(fr, 'peter', lerp(960, 480, u), 540, 440, 540, ramp(t, -.1, .3), -3 * u, 'PETER III'); port(fr, 'catmirror', lerp(2300, 1430, u), 540, 440, 540, 1, 2, 'CATHERINE II', cy=.5)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (a, 'swap', 'whoosh_soft')], 'room')
def Xdead(d, F):
    """the betrayal: hit on the first frame, his real portrait, the word on his voice"""
    def fn(fr, t):
        port(fr, 'peterrok', 560, 530, 600, 760, 1, -2, src='WIKIMEDIA COMMONS, PUBLIC DOMAIN', sc=1.12 - .10 * eout(t / .18) + .02 * t); text(fr, [('Peter is', 'serif', WH)], 170, 1370, 480, t, HUSH); text(fr, [('dead', 'key', RED, (RED, 44, 6))], 330, 1370, 760, t, F('dead', 1)); mono(fr, '6 JULY 1762', 1370, 890, 56, WH, ramp(t, F('dead', 1) + .3, .3), 'c', 6); fr += 190 * max(0., 1 - t / .16) ** 2
    return Ex(d, fn, [(0., 'cine_hit:c_hheavy c_hdeep', 'cine'), (0., 'betrayal_hit', 'boom'), (.01, 'betrayal_braam', 'braam'), (HUSH, 'name', 'tick_big'), (F('dead', 1), 'dead', 'slam'), (F('dead', 1) + .3, 'label', 'type_short')], 'room')
def Xbegs(d, F):
    a, b, c = F('forgiveness'), F('it', 2), F('gave')
    def fn(fr, t):
        put(fr, parch(1300, 780, 'THE THIRD LETTER', ()), W / 2, 550, ramp(t, -.1, .3), -1, 1 + .012 * t); text(fr, [('Begs ', 'serif', INK), ('forgiveness', 'key', DRED, (RED, 20, 3))], 118, 420, 470, t, a - .25, 'l'); tick(fr, 1450, 440, ramp(t, a + .1, .2), (30, 130, 60), 1.5); text(fr, [('Her order?', 'serif', INK)], 118, 420, 690, t, b, 'l'); AN.stamp(fr, t, c, 'NOT MENTIONED', .60, .77, 'red', -5)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (max(0, a - .25), 'line1', 'tick_big'), (a + .1, 'tick', 'marker', .2), (b, 'line2', 'type_short'), (c, 'stamp', 'stamp')], 'room')
def Xorig(d, F):
    a = F('seen')
    def fn(fr, t):
        put(fr, parch(900, 760, 'THE ORIGINAL', ()), W / 2, 560, ramp(t, -.1, .3), 2, 1 + .012 * t); text(fr, [('?', 'inter', (176, 150, 104))], 420, W / 2, 740, t, .3); AN.stamp(fr, t, a, 'NEVER SEEN', .5, .56, 'red', -9)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (.3, 'question', 'tick_big'), (a, 'stamp', 'stamp')], 'room')
def Xnames(d, F):
    N = (('ZARUBIN', 'Count Chernyshev', F('names') if d < 3.2 else .3), ('SHIGAEV', 'Count Vorontsov', 0), ('OVCHINNIKOV', 'Count Panin', 0), ('CHUMAKOV', 'Count Orlov', 0)); t0 = max(.15, F('names') - .4); q = [t0 + i * .32 for i in range(4)]
    def fn(fr, t):
        CT.kicker(fr, 'REBELS WITH STOLEN NAMES', W / 2, 90, t, 0)
        for i, (a, b, _) in enumerate(N): y = 280 + i * 180; u = ramp(t, i * .06 - .1, .3); mono(fr, a, 760, y, 60, GR, u, 'r', 3); v = ramp(t, q[i], .25); cv2.arrowedLine(fr, (810, y - 20), (int(lerp(812, 950, v)), y - 20), WH[::-1], 8, cv2.LINE_AA, tipLength=.3) if v > .1 else None; text(fr, [(b, 'key', Y, (Y, 20, 3))], 92, 1000, y, t, q[i], 'l')
    return Ex(d, fn, [(0, 'list', 'type_short')] + [(x, 'name', 'hit' if i == 3 else 'tick_big') for i, x in enumerate(q)])
def Xpaul(d, F):
    a = F('barely')
    def fn(fr, t):
        port(fr, 'peter', 520, 520, 420, 520, ramp(t, -.1, .3), -3, 'PETER III'); port(fr, 'paulchild', 1400, 520, 420, 520, ramp(t, .1, .3), 2, 'PAUL, AS A BOY'); thread(fr, (745, 500), (1175, 500), ramp(t, .25, .4), Y, 8, 50); text(fr, [('The father he ', 'serif', WH), ('barely knew', 'key', Y, (Y, 24, 4))], 116, W / 2, 965, t, a)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.1, 'photo2', 'paper_pin'), (.25, 'string', 'string'), (a, 'text', 'tick_big')], 'room')
def Xquestion(d, F):
    a, b, c = F('Catherine'), F('order'), F('death')
    def fn(fr, t):
        CT.kicker(fr, 'THE QUESTION WE STARTED WITH', W / 2, 160, t, 0); text(fr, [('Did Catherine order', 'serif', WH)], 160, W / 2, 470, t, max(0, a - .5)); text(fr, [("her husband's death?", 'key', Y, (Y, 40, 6))], 180, W / 2, 710, t, F("husband's"))
    return Ex(d, fn, [(max(0, a - .5), 'question', 'type_short'), (F("husband's"), 'keyword', 'boom')], V + 'arch/catmirror169.jpg', .30)
CLUES = [('alexei2', 'ALEXEI ORLOV', 'She chose his ', 'guards'), ('rost', 'ROSTOPCHIN', 'The letter that ', 'clears her'), ('paul', 'PAUL I', 'Her son ', 'remembered')]; CX = (380, 960, 1540)
def Xboard(k):
    """the clue board: each line adds one card, the last card is the way into the finale"""
    def mk(d, F):
        e = {0: F('gave') if k == 0 else 0, 1: F('clears') if k == 1 else 0, 2: F('forgot') if k == 2 else 0}[k]; e = min(e, d - 1.2)
        def fn(fr, t):
            CT.kicker(fr, ('CLUE 1: WHO GUARDED HIM', 'CLUE 2: THE CONFESSION', 'CLUE 3: HER SON')[k], W / 2, 60, t, 0)
            for i in range(k): thread(fr, (CX[i] + 175, 420), (CX[i + 1] - 175, 420), 1 if i < k - 1 else ramp(t, .1, .35), RED, 8, 40)
            for i in range(k + 1): port(fr, CLUES[i][0], CX[i], 430, 330, 400, 1 if i < k else ramp(t, 0., .3), (-2, 1.5, 2)[i], CLUES[i][1])
            text(fr, [(CLUES[k][2], 'serif', WH), (CLUES[k][3], 'key', Y, (Y, 24, 4))], 120, W / 2, 880, t, e)
            if k == 1: AN.stamp(fr, t, F('copy'), 'ONLY A COPY', .77, .38, 'red', -7)
        return Ex(d, fn, [(0., 'board', 'paper_pin')] + ([(.1, 'string', 'string')] if k else []) + [(e, 'text', 'hit')] + ([(F('copy'), 'stamp', 'stamp')] if k == 1 else []), 'room')
    return mk
def Xguard(d, F):
    a, b = F('Peter'), F('Ropsha')
    def fn(fr, t):
        port(fr, 'alexei2', 560, 530, 500, 620, ramp(t, -.1, .3), -2, 'ALEXEI ORLOV', sc=1 + .012 * t); mono(fr, '1762', 1010, 330, 60, RED, 1, 'l', 4); text(fr, [('He guards ', 'serif', WH), ('Peter', 'key', Y, (Y, 22, 3))], 110, 1010, 450, t, a, 'l'); mono(fr, '1796', 1010, 640, 60, RED, ramp(t, b, .3), 'l', 4); text(fr, [('Paul ', 'serif', WH), ('sends for him', 'key', Y, (Y, 22, 3))], 98, 1010, 760, t, b, 'l')
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (a, 'text', 'tick_big'), (b, 'text2', 'hit')], 'room')
def Xpunish(d, F):
    a, b = .15, F('carry')
    def fn(fr, t):
        put(fr, parch(1300, 780, 'ALEXEI ORLOV, 1796', ()), W / 2, 550, ramp(t, -.1, .3), 1, 1 + .012 * t); text(fr, [('Charges: ', 'serif', INK), ('none', 'key', DRED, (RED, 20, 3))], 130, 430, 480, t, a, 'l'); text(fr, [('Punishment: ', 'serif', INK), ('the crown', 'key', DRED, (RED, 20, 3))], 116, 430, 700, t, b, 'l')
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a, 'line', 'tick_big'), (b, 'line2', 'boom')], 'room')
def Xindex(d, F):
    B_ = [('TRUST BROKEN', 8, F('Betrayal') + .1), ('DAMAGE', 6, F('Catherine') - .1), ('COLDNESS', 8, F('scores'))]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX', W / 2, 90, t, 0); port(fr, 'catmirror', 400, 560, 430, 560, ramp(t, .1, .3), -2, 'CATHERINE II', cy=.5)
        for i, (s, v, w) in enumerate(B_): u = eout(ramp(t, w - .1, .5)); y = 340 + i * 190; mono(fr, s, 760, y, 50, WH, ramp(t, .2 + i * .15, .3), 'l', 3); cv2.rectangle(fr, (760, y + 28), (1600, y + 80), (44, 38, 34), -1); cv2.rectangle(fr, (760, y + 28), (int(760 + 84 * v * u), y + 80), RED[::-1], -1); mono(fr, str(int(round(v * u))) if u > 0 else '', 1635, y + 78, 66, Y, u, 'l', 0)
    return Ex(d, fn, [(.1, 'photo', 'paper_pin')] + [(w - .1, 'bar', 'counter', .5) for _, _, w in B_], rate=.006)
def Xscore(d, F):
    tn = F('twenty-two'); th = F('thirty')
    def fn(fr, t):
        CT.kicker(fr, 'TOTAL SCORE', W / 2, 80, t, -1); u = ramp(t, tn, .6); bign(fr, int(round(22 * eout(u))) if u > 0 else 0, 960, 460, 380, Y); mono(fr, 'OUT OF 30', 960, 550, 54, WH, eout(ramp(t, tn + .4, .3)), 'c', 5)
        for i, (s, v) in enumerate((('CHARLES VII / JOAN OF ARC', 28), ('STALIN / SORGE', 27), ('GEORGE BLAKE', 26), ('CATHERINE THE GREAT', 22))):
            q = eout(ramp(t, th - .25 + i * .12, .35)); y = 620 + i * 96; hot = i == 3
            if q > 0: cv2.rectangle(fr, (340, y), (int(340 + 1300 * v / 30 * q), y + 78), (Y if hot else (110, 98, 92)[::-1])[::-1], -1); mono(fr, s, 368, y + 54, 44, (18, 16, 14) if hot else WH, q, 'l', 1); mono(fr, str(v), 340 + 1300 * v / 30 - 28, y + 55, 48, (18, 16, 14) if hot else WH, q, 'r', 0)
    return Ex(d, fn, [(tn, 'score', 'counter', .6), (tn + .6, 'score_land', 'boom')] + [(th - .25 + i * .12, 'rank', 'hit') for i in range(4)], rate=.006)
def Xproof(d, F):
    a, b = F('proved') if d > 2 else .4, F('ordered')
    def fn(fr, t):
        CT.kicker(fr, 'HER ORDER', W / 2, 180, t, 0); text(fr, [('No one has ever', 'serif', WH)], 150, W / 2, 470, t, F('no')); text(fr, [('proved it.', 'key', RED, (RED, 44, 6))], 250, W / 2, 750, t, a)
    return Ex(d, fn, [(F('no'), 'text', 'whoosh_soft'), (a, 'answer', 'boom')])
# ---- maps (borders of 1762, simplified)
SPB, ROP, PHF, ORB = (30.32, 59.94), (29.86, 59.73), (29.91, 59.885), (29.77, 59.915); STE, BER_, KAZ, MOW, YAIK = (14.55, 53.43), (13.4, 52.52), (49.1, 55.8), (37.62, 55.75), (51.37, 51.23)
def Mhouse(d, F): a = max(.5, F('outside') if d > 1.5 else .5); (p, l), (q, m) = pin('St Petersburg', SPB, .1, (60, -80), 'cyan'), pin('Ropsha', ROP, a, (-90, 80)); return Map49(d, 'gulf', [(0, 30.2, 59.85, 2.3, 0), (d, 30.0, 59.80, 1.35, 6)], dict(RUS=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.25, d=max(.4, a - .2), pts=[SPB, (30.1, 59.8), ROP])], kick='THE HOUSE: ROPSHA')
def Msophie(d, F): (p, l), (q, m) = pin('Stettin', STE, .05, (-80, 70), 'cyan'), pin('St Petersburg', SPB, max(.7, d - .9), (80, -60)); return Map49(d, 'europe', [(0, 19, 55.5, 26, 2), (d, 23, 57, 30, 8)], dict(RUS=0., PRU=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.7, d - .8), pts=[STE, (20.5, 54.7), (24.1, 56.9), SPB])], kick='FROM STETTIN TO RUSSIA')
def Mwar(d, F): p, l = pin('Berlin', BER_, max(.3, F('Prussia') - .3), (-80, 70), 'cyan'); return Map49(d, 'europe', [(0, 27, 55, 44, 2), (d, 20, 54, 28, 10)], dict(RUS=0., PRU=.05), pins=[p], labels=[l, LS('RUSSIA', (30.6, 57.6), .1, size=54), LS('PRUSSIA', (17, 55.3), .3, size=44)], arrows=[dict(t=.35, d=1.4, pts=[(33, 55), (24, 53.7), (15.5, 52.6)], w=40)], kick="THE SEVEN YEARS' WAR")
def Mback(d, F): a = F('back') if d > 1.5 else .3; return Map49(d, 'europe', [(0, 21, 54, 27, 8), (d, 22, 54.4, 30, 4)], dict(RUS=0., PRU=0.), labels=[LS('PRUSSIA', (17, 55.3), .1, size=44)], arrows=[dict(t=max(.1, a - .2), d=.9, pts=[(15.5, 53), (23, 54.6), (31, 56.5)], w=36, col='orange')], marks=[dict(text='ALL GIVEN BACK', ll=(25.4, 51.0), t=a + .1, size=100, sfx='boom')], kick='PEACE, MAY 1762')
def Mden(d, F): a, b = F('Denmark'), F('duchy') - .6; return Map49(d, 'europe', [(0, 16, 56, 26, 2), (d, 10.5, 55, 11, 8)], dict(RUS=0., DEN=.1, HOL=max(.2, b - .3)), labels=[LS('DENMARK', (9.4, 56.3), .15, size=48), LS('HOLSTEIN', (6.9, 54.0), max(.3, b), size=44, col='yellow')], arrows=[dict(t=max(.1, a - .2), d=.9, pts=[(21, 54.9), (15, 54.7), (11.2, 54.6)], w=40)], kick='HIS OWN WAR PLAN')
def Mnight(d, F): (p, l), (q, m) = pin('St Petersburg', SPB, .05, (60, -80), 'cyan'), pin('Peterhof', PHF, max(.6, d - .8), (-80, 90)); return Map49(d, 'gulf', [(0, 30.2, 59.92, 1.7, 0), (d, 30.08, 59.91, 1.1, 6)], dict(RUS=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.6, d - .8), pts=[SPB, (30.15, 59.85), PHF])], kick='THE NIGHT RIDE')
def Mmarch(d, F): (p, l), (q, m) = pin('St Petersburg', SPB, .05, (60, -80), 'cyan'), pin('Oranienbaum', ORB, .5, (-60, -110), 'red'); return Map49(d, 'gulf', [(0, 30.1, 59.90, 1.5, 4), (d, 30.0, 59.90, 1.2, 8)], dict(RUS=0.), pins=[p, q], labels=[l, m], arrows=[dict(t=.3, d=max(.7, d - .7), pts=[SPB, (30.1, 59.83), (29.8, 59.895)], w=34)], kick='THE MARCH, 28 JUNE 1762')
def Mropsha(d, F): (p, l), (q, m) = pin('Peterhof', PHF, .05, (70, -80), 'cyan'), pin('Ropsha', ROP, max(.6, F('Ropsha')), (80, 70)); return Map49(d, 'gulf', [(0, 29.95, 59.84, 1.2, 4), (d, 29.9, 59.79, .8, 8)], dict(RUS=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.6, F('Ropsha')), pts=[PHF, (29.95, 59.80), ROP], col='red')], kick='TAKEN TO ROPSHA')
def Mrebels(d, F): a = F('tens') if d > F('tens') else .6; p, l = pin('Kazan', KAZ, .5, (80, -60), 'red'); return Map49(d, 'europe', [(0, 47, 54, 26, 4), (d, 48.5, 54.2, 25, 6)], dict(RUS=0.), pins=[p], labels=[l], arrows=[dict(t=.15, d=1.4, pts=[YAIK, (55.3, 52.6), (55.5, 54.6), KAZ], w=34), dict(t=max(1., a), d=1.3, pts=[KAZ, (45.6, 54.2), (45.6, 51.7), (44.8, 49.3)], w=34)], marks=[dict(text='TENS OF THOUSANDS', ll=(50.3, 53.5), t=a, size=54, sfx='boom')], kick='THE REBELLION, 1773 TO 1774')
def Mgrow(d, F): a = F('expanded'); return Map49(d, 'europe', [(0, 30, 54, 34, 2), (d, 31, 52, 38, 8)], {'RUS': 0., '_GAIN': a}, labels=[LS('RUSSIA', (38, 56), .1, size=60), LS('NEW LANDS', (27.6, 52.6), a + .3, size=48)], kick='CATHERINE\u2019S EMPIRE, 1762 TO 1796')
SW = 'WIKIMEDIA COMMONS, PUBLIC DOMAIN'; BY3, BY4 = ', WIKIMEDIA COMMONS, CC BY-SA 3.0', ', WIKIMEDIA COMMONS, CC BY-SA 4.0'
BLK = next(t for t, w in WT['L035'] if w.startswith('Peter')) - HUSH            # the hit, just before the name
HU = lambda a, dur=1.3, to=.28: ((lambda fr, t, M, px: fr.__imul__(1 - (1 - to) * ease(ramp(t, a, dur)))), [(a, 'hush', 'hush')])
SC = {
 'L001': [(0, FA('L001', L, [("husband's", 1, 'SHE TOOK', 'his throne', Y)], size=130)),
          ('Eight', lambda d, F: Still('throne', d, 'dolly_in', [big(F('days'), '8 DAYS', .5, .86, 230, Y)], sfx='boom')),
          (('he', 2), FA('L001', RT, [('was', 1, 'HE WAS', 'dead.', RED)], 'red', punch=('dead',), size=150))],
 'L002': [(0, lambda d, F: Still('manor', d, 'dolly_in', [So('JULY 1762', 'A house ', 'near Petersburg', .2)])), ('A', Mhouse), ('guarded', lambda d, F: Mv('guards', d, .3, 1., [Tg(.2, 'GUARDED BY SOLDIERS', .05, .12, 'red')], 'truck_right'))],
 'L003': [(0, lambda d, F: Mv('prisoner', d, .3, 1., [Tg(F('prisoner'), 'THE PRISONER', .05, .12, 'red')], 'dolly_in')), ('eight', lambda d, F: Seal(Arch('peter', d, SW, (1.02, 1.14), (.5, .27), [Tg(.75, 'THE EMPEROR OF RUSSIA', .023, .86, 'red')], 'PETER III')))],
 'L004': [(0, lambda d, F: Mv('rider', d, .3, 1., [Tg(F('message'), 'A MESSAGE TO THE CAPITAL', .05, .12)], 'truck_left', sfx='gallop')), (('the', 4), lambda d, F: statement(d, 'The prisoner is ', 'dead.', '', .1, UP + 'rider.jpg', 190, 'boom', .2))],
 'L005': [(0, Xcolic)],
 'L006': [(0, lambda d, F: Still('sign', d, 'dolly_in', [Tg(F('signed'), 'WHO SIGNED IT?', .05, .12)])), ('had', lambda d, F: person_card(d, 'catmirror', .15, 'SHE SIGNED IT', 'Catherine ', 'II', [(F('throne'), 'SHE TOOK HIS THRONE')], SW, cy=.5)), ('She', lambda d, F: Still('couple', d, 'dolly_in', [bigk(F('wife'), 'His ', 'wife.', .88, 170)]))],
 'L007': [(0, FA('L007', L, [('became', 1, 'SHE BECAME', 'the Great.', Y)], size=130)), ('But', FA('L007', RT, [('did', 1, 'THE BIG QUESTION', 'Did she order', Y), ('killed', 1, 'DID SHE ORDER', 'his death?', RED)], 'red', pev=(('did', 'question', 'type_short'),), punch=('killed',), size=112))],
 'L008': [(0, 'CONT'), ('called', lambda d, F: Still('sophie', d, 'dolly_in', [Tg(F('Sophie'), 'SOPHIE', .05, .12)])), (('in', 1), Msophie), ('at', lambda d, F: Still('wedding', d, 'crane_up', [Tg(F('sixteen'), 'MARRIED, 1745', .05, .12)])), ('the', lambda d, F: Seal(Arch('couplep', d, SW, (1.02, 1.12), (.5, .16), [], 'THE REAL COUPLE')))],
 'L009': [(0, lambda d, F: person_card(d, 'peteryoung', F('Peter'), 'THE HEIR', 'Peter of ', 'Holstein', [(F('grandson'), "PETER THE GREAT'S GRANDSON"), (F('Germany'), 'RAISED IN GERMANY')], SW, side=1, cy=.12))],
 'L010': [(0, lambda d, F: Mv('toys', d, .3, 1., [Tg(F('toy'), 'TOY SOLDIERS', .05, .12)])), ('worshipped', Xhero49), ('and', lambda d, F: Still('petyoung', d, 'dolly_in', [Tg(F('Russian'), 'HE BARELY SPOKE RUSSIAN', .05, .12, 'red')]))],
 'L011': [(0, lambda d, F: Still('study', d, 'truck_right', [Tg(F('language'), 'SHE LEARNED RUSSIAN', .05, .12)])), ('joined', lambda d, F: Mv('church', d, .3, 1., [Tg(F('Orthodox'), 'A NEW FAITH', .05, .12)], 'crane_up')), ('and', Xbooks)],
 'L012': [(0, FA('L012', RT, [('played', 1, 'HE PLAYED AT', 'war.', Y), ('studying', 1, 'SHE STUDIED HOW TO', 'rule.', RED)], punch=('rule',), size=150))],
 'L013': [(0, lambda d, F: Still('wings', d, 'dolly_in', [], (.5, .5))), ('cold', X17), ('They', lambda d, F: Still('apart', d, 'truck_left', [Tg(F('lovers'), 'BOTH TOOK LOVERS', .05, .12, 'red')]))],
 'L014': [(0, lambda d, F: Still('grigcat', d, 'dolly_in', [Tg(F('guards'), 'HERS: A GUARDS OFFICER', .05, .12)])), ('called', lambda d, F: Arch('grigory', d, SW, (1.02, 1.14), (.5, .13), [Tg(F('Grigory'), 'GRIGORY ORLOV', .023, .86)], 'REAL PORTRAIT')), ('His', Xbrothers)],
 'L015': [(0, 'CONT'), (('Empress', 1, -.3), lambda d, F: Arch('eliz', d, SW, (1.02, 1.12), (.5, .13), [Tg(F('Elizabeth'), 'EMPRESS ELIZABETH DIES', .023, .86, 'red')], 'REAL PORTRAIT')), ('and', lambda d, F: Mv('peterthrone', d, .3, 1., [bigk(F('Peter'), 'Emperor ', 'Peter III', .88)]))],
 'L016': [(0, lambda d, F: Seal(Still('birth', d, 'dolly_in', [Tg(.8, 'APRIL 1762: A SECRET', .05, .12, 'red')]))), ('birth', lambda d, F: Mv('baby', d, .3, 1., [Tg(F("Orlov's"), "ORLOV'S SON", .05, .12)], 'truck_left')), ('and', lambda d, F: Still('hide', d, 'dolly_in', [Tg(F('husband'), 'PETER MUST NOT KNOW', .05, .12, 'red')]))],
 'L017': [(0, Mwar), ('Russian', lambda d, F: Mv('berlin', d, .3, 1., [Tg(F('Berlin') - .5, 'BERLIN, 1760', .05, .12)], 'truck_right'))],
 'L018': [(0, lambda d, F: Still('bust', d, 'dolly_in', [Tg(F('hero'), 'HE MAKES PEACE WITH HIS HERO', .05, .12, 'red')])), ('and', Mback)],
 'L019': [(0, lambda d, F: Still('coat', d, 'dolly_in', [Tg(F('Prussian'), 'THE ENEMY\u2019S STYLE', .05, .12, 'red')])), ('uniforms', lambda d, F: Still('parade', d, 'truck_right', [])), (('a', 2), Mden)],
 'L020': [(0, FA('L020', L, [('Russian', 1, 'IMAGINE YOU ARE', 'a soldier', Y), ('died', 1, 'YOUR FRIENDS', 'died.', RED)], size=112)), ('and', FA('L020', RT, [('gives', 1, 'YOUR EMPEROR', 'gives it back.', RED)], 'red', punch=('back',), size=100))],
 'L021': [(0, lambda d, F: Still('banquet', d, 'crane_down', [Tg(F('banquet'), 'A PALACE BANQUET, JUNE 1762', .05, .12)])), ('shouted', lambda d, F: Mv('shout', d, .3, 1., [], 'punch', sfx='slam')), ('and', lambda d, F: Still('insult', d, 'dolly_in', [bigk(F('fool'), 'He called her ', 'a fool.', .88, 140)]))],
 'L022': [(0, Xrumour), ('lock', lambda d, F: Still('convent', d, 'dolly_in', [Tg(F('convent'), 'LOCKED IN A CONVENT', .05, .12, 'red')], sfx='cage')), ('and', lambda d, F: Still('mistress', d, 'truck_right', [Tg(F('mistress'), 'HIS MISTRESS', .05, .12, 'red')]))],
 'L023': [(0, Xsix), ('and', lambda d, F: Mv('army', d, .3, 1., [Tg(F('against'), 'THE ARMY TURNS', .05, .12, 'red')], 'truck_left'))],
 'L024': [(0, FA('L024', RT, [('choice', 1, 'SHE HAS', 'a choice', Y), ('wait', 1, 'WAIT TO BE', 'removed', WH), ('move', 1, 'OR', 'move first.', RED)], punch=('first',), size=120))],
 'L025': [(0, 'CONT'), ('one', lambda d, F: Mv('passek', d, .2, .76, [Tg(F('Passek'), 'CAPTAIN PASSEK, PLOTTER', .05, .12), Tg(F('arrested'), 'ARRESTED', .05, .24, 'red')], 'punch', sfx='door'))],
 'L026': [(0, lambda d, F: Still('orlovs', d, 'dolly_in', [Tg(F('exposed'), 'THE PLOT IS EXPOSED?', .05, .12, 'red')])), ('so', Mnight)],
 'L027': [(0, lambda d, F: Still('bedroom', d, 'dolly_in', [Tg(.2, 'PETERHOF, DAWN', .05, .12)])), ('woke', lambda d, F: Seal(Still('wake', d, 'dolly_in', []))), ('and', lambda d, F: Still('alexquote', d, 'dolly_in', [Vq(F('"Everything'), F('proclaimed') - .6)]))],
 'L028': [(0, lambda d, F: Still('yard', d, 'crane_up', [Tg(F('Izmailovsky'), 'THE IZMAILOVSKY GUARDS', .05, .12)])), ('were', lambda d, F: Mv('kneel', d, .3, 1., [], 'dolly_in')), ('calling', lambda d, F: Still('cheer', d, 'punch', [big(F('empress') - .1, 'EMPRESS', .5, .86, 220, Y)], sfx='cheer'))],
 'L029': [(0, lambda d, F: Still('uniform', d, 'dolly_in', [Tg(F('uniform'), 'A GUARDS UNIFORM', .05, .12)])), ('and', Xthousands), ('to', Mmarch)],
 'L030': [(0, lambda d, F: Still('oranien', d, 'truck_right', [Tg(F('Oranienbaum') - .2, 'ORANIENBAUM', .05, .12)])), ('He', lambda d, F: Mv('peterbroken', d, .3, 1., [Tg(F('fight'), 'HE DOES NOT FIGHT', .05, .12)], 'dolly_in')), (('He', 2), lambda d, F: Seal(Nm(Xabdic(d, F), 'abdic')))],
 'L031': [(0, FA('L031', L, [('battle', 1, 'NO BATTLE', 'No blood.', Y)], size=130)), ('A', Xday), (('in', 1), FA('L031', RT, [('about', 1, 'AN EMPIRE IN ABOUT', 'one day.', Y)], punch=('day',), size=140))],
 'L032': [(0, Mropsha), ('a', lambda d, F: Arch('ropshaold', d, 'A. OTSUP' + BY4, (1.25, 1.36), (.5, .5), [], 'REAL PHOTO, BEFORE 1917')), ('and', lambda d, F: person_card(d, 'alexei', F('Alexei'), 'HIS JAILER', 'Alexei ', 'Orlov', [(F('Orlov') + .3, "BROTHER OF HER LOVER")], SW, cy=.12))],
 'L033': [(0, 'CONT'), ('Orlov', LongShot)], 'L034': None,
 'L035': [(0, lambda d, F: Still('window', d, 'dolly_in', [Tg(F('July'), '6 JULY 1762', .05, .12), HU(F('coup') + .1)], sfx='whoosh_soft')), (BLK, Xdead)],
 'L036': [(0, lambda d, F: Still('letters3', d, 'dolly_in', [Tg(F('third'), 'A THIRD LETTER', .05, .12)])), (('the', 2), lambda d, F: Seal(Still('confess', d, 'dolly_in', [bigk(F('confess') - .1, 'It seems to ', 'confess.', .88)])))],
 'L037': [(0, lambda d, F: Still('dinner', d, 'truck_right', [Tg(F('says'), 'WHAT THE LETTER SAYS', .05, .12)])), ('fight', lambda d, F: Mv('fight', d, .3, 1., [Tg(.2, 'RECONSTRUCTION', .05, .12)], 'punch', sfx='slam')), ('Before', lambda d, F: Still('pull', d, 'truck_left', [])), ('he', lambda d, F: Still('overturned', d, 'dolly_in', [Dark(.35, .8, .45)], sfx='whoosh_soft'))],
 'L038': [(0, Xbegs)],
 'L039': [(0, Xorig), (('The', 2), lambda d, F: Arch('rost', d, 'SHAKKO' + BY4, (1.02, 1.14), (.62, .3), [Tg(F('Count'), 'COUNT ROSTOPCHIN', .023, .86)], 'THE ONLY SOURCE')), (('a', 1), Xtimeline('WHEN DID THE COPY APPEAR?', [(.1, '1762', 'PETER DIES', RED), ('decades', 'LATER', 'DECADES LATER: A COPY', Y)])), ('Some', lambda d, F: Still('copyist', d, 'dolly_in', [St(F('doubt'), 'DOUBTED', .82, .22)]))],
 'L040': [(0, FA('L040', L, [('letter', 1, 'ONE LETTER COULD', 'answer it.', Y), ('nobody', 1, 'AND NOBODY CAN', 'prove it.', RED)], 'cold', prop=qchip, pev=(('nobody', 'question', 'type_short'),), size=112))],
 'L041': [(0, 'CONT'), ('hard', lambda d, F: Still('catrule', d, 'dolly_in', [Tg(F('ten'), 'TEN YEARS LATER', .05, .12)])), ('Russia', lambda d, F: Still('whisper', d, 'truck_right', [Tg(F('rumour'), 'A RUMOR', .05, .12, 'red')])), ('Peter', lambda d, F: statement(d, 'Peter III is ', 'alive.', 'THE RUMOR', .05, UP + 'whisper.jpg', 190, 'boom', .2))],
 'L042': [(0, lambda d, F: Mv('pugspeak', d, .3, 1., [Tg(F('Yemelyan'), 'YEMELYAN PUGACHEV', .05, .12, 'red')])), ('announced', lambda d, F: Seal(Arch('pug', d, SW, (1.02, 1.12), (.5, .28), [], '_CLAIMED TO BE PETER III'))), ('Peter', lambda d, F: Still('pugthrone', d, 'crane_up', [Tg(.2, 'A FALSE EMPEROR', .05, .12, 'red')])), (('he', 2), lambda d, F: Still('escaped', d, 'truck_left', [Tg(F('escaped'), 'HIS STORY: HE ESCAPED', .05, .12)]))],
 'L043': [(0, lambda d, F: Mv('serfs', d, .3, 1., [bigk(F('freedom'), 'He promised ', 'freedom', .88)], 'crane_up')), ('tens', Mrebels)],
 'L044': [(0, lambda d, F: Still('court', d, 'dolly_in', [Tg(F('court'), 'HIS OWN COURT', .05, .12)])), ('and', Xnames)],
 'L045': [(0, lambda d, F: Mv('torches', d, .3, 1., [Tg(F('Volga') - .4, 'ALONG THE VOLGA, 1774', .05, .12, 'red')], 'truck_right'))],
 'L046': [(0, FA('L046', RT, [('crown', 1, 'SHE TOOK', 'his crown.', Y), ('name', 1, 'NOW HIS NAME', 'comes back.', RED)], 'red', punch=(('take', 1),), size=112))],
 'L047': [(0, lambda d, F: statement(d, 'Betrayed by ', 'his own men', '1774', .5, 'grid', 150, 'boom')), ('Cossacks', lambda d, F: Still('handed', d, 'truck_left', [Tg(F('handed'), 'HANDED OVER', .05, .12, 'red')])), (('In', 2), lambda d, F: Still('cage', d, 'dolly_in', [Tg(F('January'), 'JANUARY 1775', .05, .12)], sfx='cage')), ('he', lambda d, F: Arch('pugexec', d, SW, (1.05, 1.18), (.5, .45), [], 'MOSCOW, 1775: OLD PRINT'))],
 'L048': [(0, FA('L048', L, [('alive', 1, 'ONE MAN IS', 'still alive', Y), ('secret', 1, 'AND CARRYING', 'a secret.', RED)], size=120)), ('Subscribe', FA('L048', RT, [('Subscribe', 1, 'NEW TO YOU?', 'subscribe', Y)], prop=subbtn, pev=(('Subscribe', 'sub', 'pop'),)))],
 'L049': [(0, 'CONT'), ('thirty', Mgrow), ('She', lambda d, F: Arch('catold', d, SW, (1.02, 1.14), (.5, .27), [Tg(F('November'), 'SHE DIES IN 1796', .023, .86, 'red')], 'CATHERINE, 1794'))],
 'L050': [(0, lambda d, F: person_card(d, 'paul', F('Paul'), 'HER SON', 'Emperor ', 'Paul', [(F('emperor') + .1, 'EMPEROR FROM 1796')], SW, side=1, cy=.12)), ('and', lambda d, F: Still('pauldesk', d, 'dolly_in', [Tg(F('honoured'), "HIS FATHER'S MEMORY", .05, .12)])), ('father', Xpaul)],
 'L051': [(0, lambda d, F: statement(d, 'Within ', 'days', 'NOVEMBER 1796', .02, 'grid', 210, 'boom')), ('his', lambda d, F: Mv('dig', d, 2.6, 1., [Tg(F('body') - .3, 'THE MONASTERY GRAVE', .05, .12)], 'crane_down')), ('from', lambda d, F: Seal(Still('opentomb', d, 'dolly_in', [Tg(.8, 'AFTER 34 YEARS', .05, .12, 'red')])))],
 'L052': [(0, lambda d, F: Mv('crowncoffin', d, .3, 1., [Tg(F('crowned'), 'CROWNED AFTER DEATH', .05, .12)])), ('set', lambda d, F: Still('twocoffins', d, 'truck_right', [])), ('then', lambda d, F: Arch('tomb3', d, 'DEROR AVI' + BY3, (1.04, 1.18), (.5, .55), [Tg(.5, 'PETER AND PAUL CATHEDRAL', .023, .86)], 'THEIR REAL TOMBS'))],
 'L053': [(0, FA('L053', RT, [('Side', 1, 'SIDE BY SIDE', 'forever.', Y), ('son', 1, 'BY ORDER OF', 'their son.', RED)], 'cold', size=124))],
 'L054': [(0, Xquestion)],
 'L055': [(0, Xboard(0))], 'L056': [(0, Xboard(1))], 'L057': [(0, Xboard(2))],
 'L058': [(0, lambda d, F: Mv('procession', d, .3, 1., [Tg(F('funeral'), 'THE FUNERAL, DECEMBER 1796', .05, .12)], 'truck_left')), ('Paul', lambda d, F: Arch('burialdet', d, SW, (1.03, 1.2), (.45, .55), [], 'A REAL DRAWING OF IT')), ('one', lambda d, F: Still('oldman', d, 'dolly_in', [Tg(F('job') - .2, 'ONE OLD MAN', .05, .12, 'red')]))],
 'L059': [(0, lambda d, F: Seal(Still('orlovcrown', d, 'dolly_in', [bigk(max(.75, F('Orlov')), 'Alexei ', 'Orlov', .60, 110, .19, 420), Susp(1.05, 9, 10)]))), ('guarded', Xguard), ('was', lambda d, F: Mv('walkbehind', d, .3, 1., [], 'dolly_out')), (('the', 2), lambda d, F: Still('crownclose', d, 'dolly_in', [bigk(F('crown') - .1, 'The dead man\u2019s ', 'crown', .88)]))],
 'L060': [(0, FA('L060', L, [('never', 1, 'PAUL NEVER', 'charged him.', Y)], 'red', size=112)), ('He', Xpunish), (('in', 1), FA('L060', RT, [('front', 1, 'IN FRONT OF', 'everyone.', RED)], 'red', punch=('everyone',), size=112))],
 'L061': [(0, FA('L061', RT, [('who', 1, 'WHO KILLED', 'Peter III?', Y)], prop=poll, pev=(("Catherine's", 'btn', 'pop'), ('Orlov', 'btn', 'pop'), ('drunken', 'btn', 'pop')), size=100)), ('Tell', FA('L061', L, [('Tell', 1, 'YOUR VERDICT?', 'Tell me below', Y)], 'cold', size=104))],
 'L062': [(0, FA('L062', L, [('verdict', 1, 'SO, THE', 'verdict.', Y)], 'red', size=150))],
 'L063': [(0, Xindex), ('twenty-two', Xscore), ('But', Xproof)],
 'L064': [(0, FA('L064', RT, [('scientist', 1, 'NEXT CASE', 'the quiet scientist', Y)], size=92)), ('gave', FA('L064', L, [('atomic', 1, 'HE GAVE STALIN', 'the bomb', RED), ('betrayed', 1, 'AND THE FRIENDS', 'he betrayed.', Y)], 'red', size=112))],
}
