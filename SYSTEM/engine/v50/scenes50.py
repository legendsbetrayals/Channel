# scene list for plan50 (exec'd inside it). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter title carries on under the first words
POSTGAP = {'L001': .30, 'L006': .3, 'L007.5': .2, 'L044.5': .35, 'L052.5': .35, 'L043': .2, 'L056': 1.92, 'L060': .35, 'L061': .35}
L, RT = -330, 300                                                                 # presenter shift: L = he sits left, text on the right
GOLD = (240, 190, 60); OG = (255, 150, 50); INK = (44, 30, 20); DRED = (176, 26, 30); CODE = (140, 214, 170)
YY, XX = np.mgrid[:H, :W].astype(np.float32)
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
def box(fr, x, y, w, h, c, u=1., fill=(26, 20, 16)):
    if u <= 0: return
    k = eback(u); w, h = w / 2 * k, h / 2 * k; cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), fill, -1); cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), c[::-1], 5, cv2.LINE_AA)
def bign(fr, s, x, y, size=330, col=WH, a=1.): im, p, b, w = CT.word(str(s), 'inter', size, col); CT.over(fr, im, x - w / 2 - p, y - b, a); return w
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
def poll(fr, t, F, x):
    for i, (w, s, c) in enumerate((('Would', 'I WOULD FORGIVE', CY), ('have', 'NEVER', RED))):
        u = ramp(t, F(w), .3); y = 560 + i * 150
        if u > 0: cv2.rectangle(fr, (x - 310, y - 58), (x + 310, y + 58), (24, 18, 14), -1); cv2.rectangle(fr, (x - 310, y - 58), (x + 310, y + 58), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, y + 17, 50, c, u, 'c', 3)
def folder(word, stamp_, tw=None):
    """a closed file beside him; the stamp lands on its word"""
    def d(q): q.rectangle((10, 10, 549, 389), outline=(120, 92, 54), width=3); q.text((40, 40), 'FILE: K. FUCHS', font=CT.font('mono', 34), fill=(60, 44, 28)); [q.line((40, 120 + i * 38, 520 - (i % 3) * 60, 120 + i * 38), fill=(150, 122, 82), width=4) for i in range(6)]
    def f(fr, t, F, x):
        put(fr, paper(560, 400, d, (196, 164, 112), ('folder',)), x, 760, ramp(t, F(word), .3), -2.5); t0 = F(tw or word) + (.25 if not tw else 0)
        if t >= t0: AN.stamp(fr, t, t0, stamp_, x / W, 790 / H, 'red', -8)
    return f
# ---- the pressure meter: the core of a bomb; ten blocks close in around it, one step at a time, and never open again
def meter(fr, a, b, u, y, al=1., x0=None, R=46):
    """filled from a to b as u goes 0..1; it shows the mood of the story, not a measured fact"""
    if al <= 0: return
    v = a + (b - a) * u; x0 = W // 2 - 215 if x0 is None else x0; cx, cy = x0 + R, y; o = fr.copy()
    for i in range(10):
        q = clamp(v - i); m = math.radians(-90 + 36 * i + 18); k = R * (1 - .26 * eout(q)); c = lerp3((92, 84, 80), lerp3((255, 205, 40), (235, 40, 45), i / 9.), q); g = np.radians(np.linspace(-14, 14, 7)); p = [(cx + k * math.cos(m + z), cy + k * math.sin(m + z)) for z in g] + [(cx + k * .60 * math.cos(m + z), cy + k * .60 * math.sin(m + z)) for z in g[::-1]]; poly(o, p, c)
    cv2.circle(o, (int(cx), int(cy)), int(R * (.20 + .012 * v)), lerp3((120, 110, 100), (255, 120, 60), v / 10.)[::-1], -1, cv2.LINE_AA); mono(o, 'PRESSURE', x0 + 2 * R + 34, y + 16, 46 if R < 60 else 58, RED if v > 5.5 else WH, 1, 'l', 6); fr[:] = fr * (1 - al) + o * al
def Susp(t0, a, b):
    """meter over a story shot"""
    def f(fr, t, M, px):
        al = ramp(t, t0 - .3, .25)
        if al > 0: CT.panel(fr, (700, 1200, 1860, 1430), r=80, feather=60, a=.8 * al); meter(fr, a, b, eout(ramp(t, t0, .5)), 985, al, W // 2 - 250, 64)
    return f, [(max(0, t0 - .3), 'meter:%d>%d' % (a, b), 'counter', .7), (t0 + .5, 'meter_land', 'thud')]
# ---- the motif of this video: a wall of five-digit code groups; the groups flip over like a departure board and the picture (or a word) is behind them
CW, CHH = 192, 72
_ct = {}
def ctile(i, hot=0):
    """one five-digit group, drawn once; hot 0 dim, 1 bright, 2 yellow"""
    k = (i % 60, hot)
    if k not in _ct:
        r = np.random.RandomState(k[0] * 7 + 3); f = np.zeros((CHH, CW, 3), np.float32) + np.float32([20, 26, 18]); f[:2] = 8; f[-2:] = 8; f[:, :2] = 8; f[:, -2:] = 8; c = ((74, 112, 92), CODE, Y)[hot]; mono(f, ''.join(str(q) for q in r.randint(0, 10, 5)), CW / 2, 52, 44, c, 1, 'c', 2); f[35:37] *= .45; _ct[k] = np.clip(f, 0, 255)
    return _ct[k]
def flip(fr, x, y, tile, u):
    """one group turning over, u 0..1; at 1 it is gone"""
    if u >= 1: return
    h = max(2, int(CHH * math.cos(u * math.pi / 2))); t_ = cv2.resize(tile, (CW, h), interpolation=cv2.INTER_AREA) if h < CHH else tile; y0 = int(y + (CHH - h) / 2); a, b, c, d = max(0, y0), min(fr.shape[0], y0 + h), max(0, int(x)), min(fr.shape[1], int(x) + CW)
    if b > a and d > c: fr[a:b, c:d] = t_[a - y0:b - y0, c - int(x):d - int(x)] * (1 - .55 * u)
def codeword(fr, s, t, x, y, size, col=Y, t0=0., st=.035):
    """a word that comes out of the code: every letter spins through digits and stops"""
    im = ''.join(ch if (t - t0) > i * st + .12 or ch == ' ' else str((int(t * 30) * 7 + i * 3) % 10) for i, ch in enumerate(s)); mono(fr, im, x, y, size, col, clamp((t - t0) / .08), 'c', max(4, size // 14))
class Decode:
    """motif over any shot: the wall of code, a word that resolves in it, then the wall flips away from the middle"""
    def __init__(s, sh, word=None, tc=.26, size=150):
        s.sh, s.dur, s.n, s.word, s.tc, s.size = sh, sh.dur, getattr(sh, 'n', None), word, tc, size; r = np.random.RandomState(len(word or 'x') + int(sh.dur * 30)); s.o = [(i, j, r.randint(60), .30 * math.hypot((i + .5) / 10 - .5, (j + .5) / 15 - .5) / .7 + .10 * r.rand(), r.rand() < .22) for i in range(10) for j in range(15)]
        s.ev = [(0., 'motif:code', 'flip'), (tc, 'code_away', 'decode', .4)] + ([(tc * .5, 'code_word:' + word, 'tick_big')] if word else []) + [e for e in sh.ev if not (e[0] == 0. and e[1].startswith('cut:'))]
    def frame(s, t):
        fr = s.sh.frame(t); e = s.tc + (.35 if s.word else 0)
        if t < e + .60:
            for i, j, k, dl, hot in s.o:
                u = (t - e - dl) / .13
                if u < 1: flip(fr, i * CW, j * CHH, ctile(k + (int(t * 15) if (i * 7 + j) % 5 == int(t * 15) % 5 else 0), int(hot)), max(0., u))
            if s.word:
                a = 1 - ramp(t, e + .30, .25)
                if a > 0: o = fr.copy(); cv2.rectangle(o, (0, 420), (W, 650), (14, 10, 8), -1); codeword(o, s.word, t, W / 2, 588, s.size, Y, .04); fr = fr * (1 - a) + o * a
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def codeband(fr, t, y0, rows, seed=1):
    """rows of code across the lower third that flip away and leave the chapter title; t = time since the hit"""
    r = np.random.RandomState(seed)
    for j in range(rows):
        for i in range(10): u = (t - .04 - abs(i - 4.5) * .035 - .05 * r.rand()) / .14; flip(fr, i * CW, y0 + j * CHH, ctile(r.randint(60) + int(t * 15), int(r.rand() < .3)), max(0., u)) if u < 1 else None
# ---- one unbroken move over the code sheet: the message opens word by word, the line runs to the team, one man is left
class LongShot:
    n = 'longshot'; WW, HH = 5200, 1300
    def __init__(s, d, F):
        o = dur('L032') + GAP - next(q for q, y in WT['L032'] if y == 'cracked') + F('cracked'); w = lambda x, n=1: [q for q, y in WT['L033'] if y.lower().strip('.,') == x][n - 1] + o; s.dur = d
        s.k = dict(crack=.15, msg=F('message'), spy=w('spy'), ins=w('inside'), brit=w('british'), team=w('team'), clues=w('clues'), soon=w('soon'), point=w('pointed'), fuchs=w('fuchs')); k = s.k
        s.ev = [(0., 'cut:code', 'whoosh_cut'), (.12, 'motif:code', 'flip'), (.2, 'long:rows', 'decode', 1.6), (k['msg'], 'long:sheet', 'tick_big'), (k['spy'], 'word:A SPY', 'hit'), (k['ins'], 'word:INSIDE', 'tick_big'), (k['brit'], 'word:THE BRITISH TEAM', 'hit'), (k['team'] + .25, 'long:line', 'string'), (k['clues'], 'long:pan', 'whoosh_soft')] + [(k['clues'] + .25 + i * .19, 'suspect_out', 'type_short') for i in range(6)] + [(k['point'] + .2, 'long:closer', 'whoosh_soft'), (k['fuchs'], 'word:FUCHS', 'boom')]
        s.cam = [(0, 900, 640, 1.30), (k['spy'] - .3, 1000, 640, 1.06), (k['team'] + .15, 1240, 650, 1.12), (k['clues'] + .35, 3120, 650, 1.02), (k['point'] + .1, 3180, 650, 1.06), (k['fuchs'] - .25, 4420, 640, 1.12), (d, 4420, 630, 1.24)]
        s.base = None
    def world(s):
        r = np.random.RandomState(4); w = np.zeros((s.HH, s.WW, 3), np.float32) + np.float32([20, 16, 14]); g = np.arange(0, s.WW, 100); w[:, g] += 9; w[np.arange(0, s.HH, 100)] += 9
        sh = np.zeros((1140, 1960, 3), np.float32) + np.float32([176, 204, 214]); n = cv2.resize(r.rand(60, 100).astype(np.float32), (1960, 1140), interpolation=cv2.INTER_CUBIC); sh *= (.95 + .06 * n)[..., None]; mono(sh, 'INTERCEPTED CABLE   (RECONSTRUCTION)', 60, 92, 40, (150, 40, 36), 1, 'l', 5); w[80:1220, 60:2020] = sh
        mono(w, 'THE BRITISH TEAM', 3120, 210, 64, WH, 1, 'c', 10); s.rt = r.randint(0, 10, (12, 9, 40, 5)); ph = photo('police', 560, 700, .2, cap='KLAUS FUCHS', src='SOURCE: THE NATIONAL ARCHIVES UK'); put(w, ph, 4420, 640, 1, 1.5); s.base = np.clip(w, 0, 255).astype(np.uint8); s.blank = np.float32([20, 16, 14])
    WORDS = {(3, 2): ('A SPY', 'spy', 2), (5, 1): ('INSIDE', 'ins', 2), (7, 3): ('THE BRITISH', 'brit', 3), (7, 6): ('TEAM', 'team', 2)}
    def frame(s, t):
        if s.base is None: s.world()
        w = s.base.copy(); k = s.k
        for c, b in zip(s.cam, s.cam[1:]):
            if t <= b[0]: u = ease((t - c[0]) / max(b[0] - c[0], 1e-6)); cx, cy, z = (lerp(c[i], b[i], u) for i in (1, 2, 3)); break
        else: cx, cy, z = s.cam[-1][1:]
        vis = lambda x0, x1: x1 > cx - W / 2 / z and x0 < cx + W / 2 / z
        if vis(60, 2020):
            skip = {}
            for (j, i), (wd, kk, n) in s.WORDS.items(): skip.update({(j, i + q): (wd, kk, q) for q in range(n)})
            for j in range(12):
                for i in range(9):
                    x, y = 170 + i * 213, 200 + j * 82; q = skip.get((j, i))
                    if q and t >= k[q[1]] - .02: continue
                    spin = t < .35 + (i + j * 9) * .012 or (q and t > k[q[1]] - .5); s_ = ''.join(map(str, s.rt[j, i, int(t * 24) % 40 if spin else 0])); cv2.putText(w, s_, (x - 72, y + 14), cv2.FONT_HERSHEY_DUPLEX, 1.45, (52, 40, 34) if not spin else (60, 70, 170), 2, cv2.LINE_AA)
            for (j, i), (wd, kk, n) in s.WORDS.items():
                u = ramp(t, k[kk], .2)
                if u > 0:
                    x0, x1, y = 170 + i * 213 - 96, 170 + (i + n - 1) * 213 + 96, 200 + j * 82; e = int(lerp(x0, x1, eout(u))); cv2.rectangle(w, (x0, y - 44), (e, y + 44), (20, 214, 255), -1); f = w[y - 60:y + 60, x0:x1].astype(np.float32); codeword(f, wd, t, (x1 - x0) / 2, 82, 66, (24, 16, 12), k[kk], .03); w[y - 60:y + 60, x0:x1] = np.clip(f, 0, 255)
            u = eout(ramp(t, k['team'] + .25, k['clues'] + .35 - k['team'] - .25))
        else: u = 1
        if t > k['team'] + .25: cv2.line(w, (1870, 774), (int(lerp(1870, 2440, u)), int(lerp(774, 700, u))), (45, 40, 235), 9, cv2.LINE_AA)
        if vis(2300, 3950):
            for i in range(7):
                x = 2470 + i * 217; out = ramp(t, k['clues'] + .25 + (i if i < 4 else i - 1) * .19, .2) if i != 4 else 0; c = lerp3((190, 196, 206), (52, 48, 46), out); person(w, x, 690, 350, c)
                if out > 0: e = out; cv2.line(w, (x - 70, 520), (int(x - 70 + 140 * e), int(520 + 300 * e)), (45, 40, 235), 12, cv2.LINE_AA)
            u = ramp(t, k['point'], .3)
            if u > 0: cv2.ellipse(w, (2470 + 4 * 217, 670), (118, 230), 0, -90, -90 + 360 * eout(u), Y[::-1], 10, cv2.LINE_AA); cv2.arrowedLine(w, (3480, 660), (int(lerp(3490, 4010, eout(ramp(t, k['point'] + .2, .5)))), 660), Y[::-1], 12, cv2.LINE_AA, tipLength=.08) if t > k['point'] + .2 else None
        if vis(4050, 4800) and t < k['fuchs'] + .45:                                      # the photo is still behind the code; it flips open on his name
            f = w[250:1080, 4060:4780].astype(np.float32); r = np.random.RandomState(2)
            for j in range(12):
                for i in range(4): u = (t - k['fuchs'] + .30 - .25 * r.rand()) / .13; flip(f, i * CW - 24, j * CHH - 20, ctile(r.randint(60) + int(t * 15), int(r.rand() < .3)), max(0., u)) if u < 1 else None
            w[250:1080, 4060:4780] = np.clip(f, 0, 255)
        A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]); fr = cv2.warpAffine(w, A, (W, H), flags=cv2.INTER_LINEAR, borderValue=(14, 16, 20)).astype(np.float32); fr *= (1 - .5 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.3 - .25, 0, 1))[..., None]; return fr
class Chapter:
    """a moving story shot that carries the chapter title: riser, hit, code flips into the words, the core closes one step, words leave, the shot runs on under his next words"""
    def __init__(s, d, n, a, kw, cur, im, ld, te, mt): s.dur, s.x, s.ld, s.n, s.te, s.mt = d, (n, a, kw, cur), ld, im, te, mt; s.sh = Mv(im, d, .1, 1., z=1.02, mv=('truck_right', 'dolly_in', 'crane_up', 'dolly_in', 'truck_left', 'crane_down')[cur]); s.ev = [(0., 'chapter', 'whoosh_soft'), (ld, 'cine_hit:' + ('braam c_hheavy', 'c_hdeep', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep', 'c_hrev c_hdeep')[cur], 'cine'), (ld + .02, 'motif:code', 'flip'), (ld + .2, 'chapter_text', 'whoosh_soft'), (ld + .55, 'meter:%d>%d' % mt, 'counter', .6), (ld + 1.2, 'meter_land', 'thud')]
    def frame(s, t):
        u = t - s.ld; n, a, kw, cur = s.x; out = ease(ramp(t, s.te - .30, .35)); fr = np.array(thump(s.sh.frame(t), u, .045, 9), np.float32)
        if 0 <= u < .30: fr += 60 * (1 - u / .30) ** 2
        leak(fr, u / 1.6, (120, 130, 60)); al = (1 - out) * eout(ramp(t, s.ld - .05, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .40) / .30, 0, 1)[:, None, None]; fr *= 1 - .88 * g * al; bars(fr, 80 * eout(t / .4) * (1 - out))
        if u >= 0 and al > 0:
            o = fr.copy(); mono(o, f'CHAPTER {n}', W / 2, 668, 44, (255, 120, 110), ramp(u, .02, .25), 'c', 12); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150, W / 2, 818, u, .06, 'c', .04); codeband(o, u, 700, 3, n) if u < .5 else None; meter(o, *s.mt, eout(ramp(u, .55, .6)), 930, ramp(u, .3, .25)); k = 1 - out; fr = fr * (1 - k) + o * k
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """the name of the video over the strongest picture: hit, first line, second hit on the name that comes out of the code, room for the music"""
    K = 1.2
    def __init__(s, d): s.dur = d; s.n = 'title'; s.sh = Mv('title', d, .1, 1., z=1.02, sfx='whoosh_cut'); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.35, 'title', 'whoosh_soft'), (s.K - .3, 'motif:code', 'flip'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .50) / .28, 0, 1)[:, None, None]; fr *= 1 - .88 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 50, (255, 170, 80), (.02, .05), .01, 2, .6)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 110, 50), .8, .3); leak(fr, u / 2., (200, 60, 30), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('The Spy Who Gave Stalin the Bomb', 'serif', WH)], 92, W / 2, 745, t, .35)
        if u > -.3: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Klaus Fuchs', 'key', Y, (Y, 30, 5))], int(200 * z), W / 2, 935, 9, 0) if u > 0 else None; codeband(fr, u, 790, 3, 9) if u < .5 else None
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def trailer(d):
    it = [('ship', .3), ('key', 1.), ('road_', 0), ('hand', .6), ('trinity', 5.6), ('phonebox', .2), ('pub', .4), ('safe', 2.2), ('arrest', .6), ('cell', .4)]; n = len(it); T1 = d - TITLE; r = []
    B_ = [T1 * (i / n) ** .93 for i in range(n + 1)]; B_ = [round(b * FPS) / FPS for b in B_]
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], (Still('road', B_[i + 1] - B_[i], 'push_diag', [], sfx='whoosh_cut') if c == 'road_' else Mv(c, B_[i + 1] - B_[i], s, 1., [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut'))))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
def bigk(t0, a, kw, y=.86, size=120, x=.5, w=760): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - w, int(y * 1440) - 170, int(x * 2560) + w, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W * x, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
def Say(lines, who, src, F, d, x=W / 2, sz=84):
    """a character speaks: their own words come up as film subtitles, with who said it and where the words are from"""
    q = [(max(0., F(*(w if isinstance(w, tuple) else (w,))) - .05) if w else .05, a, k) for w, a, k in lines]
    def f(fr, t, M, px):
        g = np.clip((np.arange(H, dtype=np.float32) / H - .62) / .25, 0, 1)[:, None, None]; fr *= 1 - .72 * g; bars(fr, 64); n = len(q); u_ = min(1., max(0., (d - t) / .12))
        for i, (t0, a, k) in enumerate(q):
            if t >= t0: text(fr, ([(a, 'serif', WH)] if a else []) + ([(k, 'key', Y, (Y, 20, 3))] if k else []), sz, x, 880 - (n - 1 - i) * 104, t, t0)
        if who: a, b = who.split('|'); u = eout(ramp(t, .1, .4)); mono(fr, a, 60, 128, 40, Y, u, 'l', 5); mono(fr, b, 60, 172, 26, (225, 230, 236), u, 'l', 3)
        if src: mono(fr, src, W - 44, H - 24, 24, (220, 225, 232), eout(ramp(t, .2, .4)), 'r', 1)
    return f, [(t0, 'said', 'hush') for t0, *_ in q]
def Snd(t0, n, sfx): return (lambda fr, t, M, px: None), [(t0, n, sfx)]   # a sound tied to an action inside a clip
HSRC = {'tridet': 'REAL PHOTO. SOURCE: US DEPT OF ENERGY'}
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
        leak(fr, t / 2.4, tuple(v * (.45 if soft else .6) for v in lk), .1, .15); bars(fr, 96 * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3)))
        if s.n in HSRC: mono(fr, HSRC[s.n], W - 44, H - 34, 24, (235, 238, 242), 1, 'r', 1)
        return fr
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
def port(fr, n, x, y, w, h, u, rot=0, cap=None, src='WIKIMEDIA COMMONS', cy=.08, sc=1.): put(fr, photo(n, w, h, cy, cap=cap, src='SOURCE: ' + src), x, y, u, rot, sc)
def tick(fr, x, y, u, c=GN, s=1.):
    if u > 0: p = np.round(np.array([[-30, 0], [-6, 26], [38, -34]]) * s + [x, y]).astype(np.int32); cv2.polylines(fr, [p], False, c[::-1], int(13 * s), cv2.LINE_AA)
# ---- explainers, one for its own line
def bombshape(cx, cy, s, tail=1.):
    """outline of a big round 1940s bomb, seen from the side"""
    a = np.linspace(-2.62, 2.62, 60); b = [(cx - s * (.98 * math.cos(q)), cy + s * .62 * math.sin(q)) for q in a]; x = cx + s * .85; return np.array([(x + s * .10, cy - s * .30), (x + s * .62 * tail, cy - s * .52), (x + s * .62 * tail, cy + s * .52), (x + s * .10, cy + s * .30)][::1] + [p for p in b[::-1]], np.float64)
def outline(fr, p, c, a=1., fill=.18, w=7):
    q = [np.round(p * 8).astype(np.int32)]; o = fr.copy(); cv2.fillPoly(o, q, c[::-1], cv2.LINE_AA, 3); fr[:] = fr * (1 - fill * a) + o * fill * a; o = fr.copy(); cv2.polylines(o, q, True, c[::-1], w, cv2.LINE_AA, 3); fr[:] = fr * (1 - a) + o * a
def Xwrong(d, F):
    a, b = F('years'), F('away')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT THE EXPERTS BELIEVED', W / 2, 110, t, 0)
        for i in range(5):
            u = ramp(t, .05 + i * .09, .25); x = 400 + i * 280
            if u > 0: k = eback(u); w, h = int(118 * k), int(140 * k); cv2.rectangle(fr, (x - w, 420 - h), (x + w, 420 + h), (214, 226, 232), -1); cv2.rectangle(fr, (x - w, 420 - h), (x + w, 420 - h + int(64 * k)), RED[::-1], -1); mono(fr, 'YEAR', x, 320, 34, WH, u, 'c', 4); bign(fr, '?', x, 520, 150, (40, 34, 32), u)
        text(fr, [("Stalin's bomb: ", 'serif', WH), ('years away', 'key', Y, (Y, 28, 4))], 140, W / 2, 770, t, a - .25); AN.stamp(fr, t, b + .35, 'WRONG', .5, .40, 'red', -7)
    return Ex(d, fn, [(.05, 'pages', 'counter', .6), (max(0, a - .25), 'text', 'tick_big'), (b + .35, 'stamp', 'stamp')])
def Xtwin(d, F):
    a, b = F('very'), F('copy')
    def fn(fr, t):
        u = ease(ramp(t, b - .15, .55)); CT.kicker(fr, 'TWO BOMBS, SIDE BY SIDE', W / 2, 90, t, 0); x0, x1 = lerp(500, 930, u), lerp(1370, 960, u); outline(fr, bombshape(x0, 460, 290), CY, eout(ramp(t, .05, .3))); outline(fr, bombshape(x1, 460, 284, .96), RED, eout(ramp(t, .30, .3))); mono(fr, 'AMERICAN, 1945', 500, 720, 46, CY, ramp(t, .15, .3), 'c', 4); mono(fr, 'SOVIET, 1949', 1370, 720, 46, RED, ramp(t, .4, .3), 'c', 4); text(fr, [('Very close to ', 'serif', WH), ('a copy', 'key', Y, (Y, 30, 5))], 150, W / 2, 920, t, b - .5)
    return Ex(d, fn, [(.05, 'shape1', 'hit'), (.30, 'shape2', 'hit'), (max(.5, b - .5), 'text', 'tick_big'), (b - .1, 'overlap', 'boom')])
def Xtube(d, F):
    a, b, c = F('atomic'), F('code-named'), F('Tube')
    def d_(q): q.rectangle((14, 14, 1285, 725), outline=(120, 92, 54), width=4); q.rectangle((60, -10, 420, 30), fill=(170, 138, 90)); [q.line((90, 560 + i * 34, 1210 - (i % 3) * 120, 560 + i * 34), fill=(158, 130, 88), width=4) for i in range(4)]
    def fn(fr, t):
        put(fr, paper(1300, 740, d_, (200, 168, 116), ('tube',)), W / 2, 545, ramp(t, -.1, .3), -1, 1 + .010 * t); mono(fr, "BRITAIN'S ATOMIC BOMB PROJECT", W / 2, 330, 52, INK, ramp(t, a - .3, .3), 'c', 4); mono(fr, 'CODE NAME', W / 2, 450, 36, DRED, ramp(t, b, .3), 'c', 8)
        for i in range(5): flip(fr, 480 + i * CW, 520, ctile(i * 9 + int(t * 6), 1), clamp((t - c - i * .06) / .14))
        if t > c: codeword(fr, 'TUBE ALLOYS', t, W / 2, 590, 118, DRED, c, .04)
        AN.stamp(fr, t, c + .85, 'SECRET', .72, .74, 'red', -9)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (max(0, a - .3), 'label', 'type_short'), (b, 'label2', 'type_short'), (c, 'motif:code', 'flip'), (c + .85, 'stamp', 'stamp')], 'room')
def Xsonya(d, F):
    a, b, c = F('Ursula'), F('code'), F('Sonya')
    def fn(fr, t):
        put(fr, silcard(500, 620, 'THE COURIER'), 560, 540, ramp(t, -.1, .3), -2.5, 1 + .01 * t); CT.kicker(fr, 'THE COURIER', 1010 + CT.kw('THE COURIER') / 2, 280, t, .1); text(fr, [('Ursula ', 'serif', WH), ('Kuczynski', 'key', Y, (Y, 22, 3))], 104, 1010, 450, t, a, 'l'); mono(fr, 'CODE NAME', 1010, 590, 40, GR, ramp(t, b, .3), 'l', 6)
        if t > b: [flip(fr, 1010 + i * CW, 640, ctile(i * 11 + int(t * 6), 1), clamp((t - c - i * .06) / .14)) for i in range(4)]
        if t > c: codeword(fr, 'SONYA', t, 1330, 750, 170, RED, c, .05)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (a, 'name', 'hit'), (b, 'label', 'type_short'), (c, 'motif:code', 'flip'), (c + .2, 'codename', 'boom')], 'room')
def Xsorge(d, F):
    a, b = F('another'), F('Richard')
    def fn(fr, t):
        put(fr, silcard(400, 500, 'SONYA'), 480, 470, ramp(t, -.1, .3), -2.5); thread(fr, (700, 430), (1200, 430), ramp(t, .2, .5), RED, 8, 40); mono(fr, 'CHINA', 950, 400, 44, Y, ramp(t, .3, .3), 'c', 6)
        if t < b: put(fr, silcard(400, 500, 'WHO?'), 1430, 470, ramp(t, a - .2, .3), 2.5); bign(fr, '?', 1430, 560, 260, Y, ramp(t, a, .2))
        else: put(fr, photo('sorge', 400, 500, .12, cap='RICHARD SORGE', src='YAN.GOREV, CC BY-SA 4.0'), 1430, 470, ramp(t, b - .02, .25), 2.5); text(fr, [('Remember ', 'serif', WH), ('Sorge?', 'key', Y, (Y, 28, 4))], 130, W / 2, 930, t, b + .1)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (.2, 'string', 'string'), (max(.3, a - .2), 'card2', 'paper_pin'), (b, 'reveal', 'boom'), (b + .1, 'text', 'tick_big')], 'room')
def Xcitizen(d, F):
    a, b = F('1942'), F('British')
    def fn(fr, t):
        put(fr, parch(1240, 800, 'CERTIFICATE', ()), W / 2, 550, ramp(t, -.1, .3), 1, 1 + .012 * t); bign(fr, '1942', W / 2, 460, 200, INK, ramp(t, a, .25)); text(fr, [('A British ', 'serif', INK), ('citizen', 'key', DRED, (RED, 24, 3))], 140, W / 2, 660, t, b); AN.stamp(fr, t, F('citizen') + .25, 'APPROVED', .68, .80, 'red', -8)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a, 'year', 'hit'), (b, 'text', 'tick_big'), (F('citizen') + .25, 'stamp', 'stamp')], 'room')
def Ximplo(d, F):
    a, b, c = F('implosion'), F('set'), F('plutonium')
    def fn(fr, t):
        cx, cy = 700, 560; q = ease(ramp(t, b, 1.1)); CT.kicker(fr, 'THE HARDEST PROBLEM', W / 2, 80, t, 0); R0 = 330
        for i in range(12):
            m = math.radians(i * 30 + 15); u = ramp(t, .1 + i * .035, .25)
            if u <= 0: continue
            g = np.radians(np.linspace(-13, 13, 8)); r1, r2 = R0 - 60 * q, 215 - 78 * q; p = [(cx + r1 * math.cos(m + z), cy + r1 * math.sin(m + z)) for z in g] + [(cx + r2 * math.cos(m + z), cy + r2 * math.sin(m + z)) for z in g[::-1]]; poly(fr, p, lerp3((92, 96, 108), OG, q), u)
            if t > a: k = ((t - a) * 1.3 + i * .0) % 1; r3 = lerp(430, 345, k) - 50 * q; e = (int(cx + r3 * math.cos(m)), int(cy + r3 * math.sin(m))); s = (int(cx + (r3 + 62) * math.cos(m)), int(cy + (r3 + 62) * math.sin(m))); cv2.arrowedLine(fr, s, e, RED[::-1], 9, cv2.LINE_AA, tipLength=.45)
        r = int(lerp(105, 58, q)); gl = np.zeros((H // 4, W // 4), np.uint8); cv2.circle(gl, (cx // 4, cy // 4), int(r / 4 * (1.2 + 1.6 * q)), 255, -1); fr += cv2.resize(cv2.GaussianBlur(gl, (0, 0), 12), (W, H))[..., None] / 255. * np.float32([40, 120, 255]) * (.25 + 1.1 * q); cv2.circle(fr, (cx, cy), r, lerp3((210, 120, 50), (255, 236, 170), q)[::-1], -1, cv2.LINE_AA)
        text(fr, [('Implosion', 'key', Y, (Y, 34, 5))], 140, 1150, 400, t, a, 'l'); mono(fr, 'PRESS FROM EVERY SIDE', 1155, 520, 46, WH, ramp(t, a + .6, .3), 'l', 3); mono(fr, 'AT THE SAME MOMENT', 1155, 600, 46, WH, ramp(t, a + .85, .3), 'l', 3); mono(fr, 'AND THE CORE EXPLODES', 1155, 720, 46, OG, ramp(t, c, .3), 'l', 3)
    return Ex(d, fn, [(.1, 'ring', 'counter', .5), (a + .05, 'text', 'hit'), (a + .6, 'l1', 'type_short'), (a + .85, 'l2', 'type_short'), (b, 'squeeze', 'whoosh_soft'), (b + 1.0, 'core', 'boom'), (c, 'l3', 'type_short')])
def Xplan(d, F):
    a, b = F('design'), F('plutonium')
    def d_(q):
        q.rectangle((16, 16, 1083, 783), outline=(140, 130, 110), width=3); c = (340, 420)
        for r in (240, 170, 96, 40): q.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=(52, 58, 84), width=5)
        for i in range(12): m = math.radians(i * 30); q.line((c[0] + 172 * math.cos(m), c[1] + 172 * math.sin(m), c[0] + 240 * math.cos(m), c[1] + 240 * math.sin(m)), fill=(52, 58, 84), width=5)
    def fn(fr, t):
        put(fr, paper(1100, 800, d_, (232, 224, 200), ('plan',)), W / 2, 560, ramp(t, -.1, .35), -2, 1 + .015 * t, how='up'); text(fr, [('The design', 'serif', INK)], 110, 1205, 470, t, a); text(fr, [('of the', 'serif', INK)], 80, 1205, 580, t, a + .3); text(fr, [('bomb', 'key', DRED, (RED, 30, 4))], 160, 1215, 750, t, b); mono(fr, 'RECONSTRUCTION, SIMPLIFIED', W / 2, 1040, 30, GR, 1, 'c', 3)
    return Ex(d, fn, [(0, 'paper', 'paper'), (a, 'text', 'type_short'), (b, 'keyword', 'boom')], 'room')
def Xproof(d, F):
    a, b = F('its'), F('broken')
    def fn(fr, t):
        CT.kicker(fr, 'THE PROOF', W / 2, 90, t, 0); r = np.random.RandomState(7)
        for j in range(5):
            for i in range(6): x, y = 384 + i * CW, 200 + j * 80; flip(fr, x, y, ctile(r.randint(60), int(r.rand() < .3)), 0)
        fr[190:610] *= 1 - .78 * ramp(t, b - .1, .15); AN.stamp(fr, t, b, "CAN'T BE USED", .5, .37, 'red', -6); text(fr, [('Proof that ', 'serif', WH), ('destroys itself', 'key', Y, (Y, 28, 4))], 130, W / 2, 850, t, F('codes'))
    return Ex(d, fn, [(0, 'sheet', 'flip'), (F('codes'), 'text', 'tick_big'), (b, 'stamp', 'stamp')])
def Xslip(d, F):
    a, b = F('never'), F('once')
    def fn(fr, t):
        CT.kicker(fr, 'MONTHS OF WATCHING', W / 2, 130, t, 0); bign(fr, '0', W / 2, 620, 480, Y, eout(ramp(t, a, .2))); text(fr, [('mistakes', 'serif', WH)], 150, W / 2, 830, t, b)
    return Ex(d, fn, [(0, 'kicker', 'type_short'), (a, 'zero', 'boom'), (b, 'text', 'tick_big')], UP + 'watch.jpg', .30)
def Xskar(d, F):
    a, b = F('policeman'), F('Jim')
    def fn(fr, t):
        put(fr, silcard(500, 620, 'MI5'), W - 560, 540, ramp(t, -.1, .3), 2.5, 1 + .01 * t); CT.kicker(fr, 'MI5 INTERROGATOR', 200 + CT.kw('MI5 INTERROGATOR') / 2, 300, t, .05); cv2.rectangle(fr, (200, 400), (208, 456), Y[::-1], -1) if t > a else None; mono(fr, 'FORMER POLICEMAN', 232, 444, 48, WH, ramp(t, a, .3), 'l', 4); text(fr, [('Jim ', 'serif', WH), ('Skardon', 'key', Y, (Y, 30, 5))], 140, 200, 680, t, b, 'l')
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (a, 'fact', 'type_short'), (b, 'name', 'hit')], 'room')
def Xdate(d, F):
    a = F('January')
    def fn(fr, t):
        for i in range(3):                                                         # pages torn off the calendar
            u = ramp(t, .10 + i * .16, .45); n = 24 + i
            if u < 1: y = 560 + 900 * u ** 2; x = 960 + (i - 1) * 260 * u; leaf(fr, x, y, n, 1 + .1 * u, (i - 1) * 18 * u) if i == 0 or t > .10 + (i - 1) * .16 else None
        if t > .10 + 2 * .16: leaf(fr, 960, 560, 27, 1 + .10 * (1 - eout(ramp(t, .42, .3))), 0, True)
        if t > a: AN.stamp(fr, t, F('27th') + .1, 'SIGNED', .70, .72, 'red', -8)
    def leaf(fr, x, y, n, s, r, back=False):
        def d_(q): q.rectangle((0, 0, 619, 150), fill=(190, 34, 36)); f = CT.font('mono', 58); q.text((310 - f.getlength('JANUARY 1950') / 2, 44), 'JANUARY 1950', font=f, fill=(246, 246, 246)); f = CT.font('inter', 380); q.text((310 - f.getlength(str(n)) / 2, 160), str(n), font=f, fill=(34, 30, 30))
        put(fr, paper(620, 700, d_, (236, 232, 222), ('leaf', n)), x, y, 1, r, s)
    return Ex(d, fn, [(.10, 'tear', 'paper'), (.26, 'tear2', 'paper'), (.42, 'land', 'hit'), (F('27th') + .1, 'stamp', 'stamp')], 'room')
def Xclock(d, F):
    a = F('two')
    def fn(fr, t):
        cx, cy, R = 600, 560, 330; cv2.circle(fr, (cx, cy), R, (222, 232, 238), -1, cv2.LINE_AA); cv2.circle(fr, (cx, cy), R, (60, 50, 44), 14, cv2.LINE_AA); u = ease(ramp(t, .05, max(.6, d - .5))); g = 360 * 1.85 * u
        for i in range(12): m = math.radians(i * 30); cv2.line(fr, (int(cx + 285 * math.cos(m)), int(cy + 285 * math.sin(m))), (int(cx + 310 * math.cos(m)), int(cy + 310 * math.sin(m))), (40, 34, 30), 10, cv2.LINE_AA)
        cv2.ellipse(fr, (cx, cy), (200, 200), -90, 0, g / 12 * 1., RED[::-1], -1, cv2.LINE_AA); hh, mm = math.radians(-90 + g / 12), math.radians(-90 + g); cv2.line(fr, (cx, cy), (int(cx + 190 * math.cos(hh)), int(cy + 190 * math.sin(hh))), (30, 24, 22), 18, cv2.LINE_AA); cv2.line(fr, (cx, cy), (int(cx + 270 * math.cos(mm)), int(cy + 270 * math.sin(mm))), (30, 24, 22), 11, cv2.LINE_AA); cv2.circle(fr, (cx, cy), 18, (30, 24, 22), -1, cv2.LINE_AA)
        text(fr, [('Less than', 'serif', WH)], 130, 1380, 460, t, .02); text(fr, [('two hours', 'key', Y, (Y, 32, 5))], 180, 1380, 670, t, a)
    return Ex(d, fn, [(.02, 'clock', 'counter', max(.6, d - .55)), (a, 'text', 'boom')])
def X14(d, F):
    a, b = F('fourteen'), F('maximum')
    def fn(fr, t):
        u = ramp(t, a, .5); CT.kicker(fr, 'THE SENTENCE', W / 2, 130, t, 0); bign(fr, int(round(14 * eout(u))), 760, 640, 440, Y); text(fr, [('years', 'serif', WH)], 170, 1290, 630, t, F('years')); AN.stamp(fr, t, b, 'THE MAXIMUM', .5, .77, 'red', -4)
    return Ex(d, fn, [(a, 'count', 'counter', .5), (a + .5, 'land', 'boom'), (b, 'stamp', 'stamp')], UP + 'trial.jpg', .28)
def Xenemy(d, F):
    a, b, c = F('Soviets'), F('never'), F('enemy')
    def fn(fr, t):
        CT.kicker(fr, 'WHY IT WAS NOT TREASON', W / 2, 90, t, 0)
        for x, s, s2, col, t0 in ((560, 'NAZI GERMANY', 'ENEMY', RED, .1), (1360, 'SOVIET UNION', 'WARTIME ALLY', CY, a)):
            u = ramp(t, t0, .3); box(fr, x, 430, 640, 330, col, u)
            if u > .5: mono(fr, s, x, 410, 56, WH, u, 'c', 3); mono(fr, s2, x, 500, 46, col, u, 'c', 4)
        text(fr, [('Never ', 'key', Y, (Y, 28, 4)), ("Britain's enemy", 'serif', WH)], 140, W / 2, 830, t, b)
    return Ex(d, fn, [(.1, 'box', 'hit'), (a, 'box2', 'hit'), (b, 'text', 'boom')])
def Xchain(d, F):
    a, b, c = F('Gold'), F('others'), F('finally')
    def fn(fr, t):
        CT.kicker(fr, 'ONE NAME LEADS TO THE NEXT', W / 2, 60, t, 0); P_ = (('badge', 'KLAUS FUCHS', 'LOS ALAMOS NATIONAL LAB', 380, 0, .1), ('goldex', 'HARRY GOLD', 'US NATIONAL ARCHIVES', 960, .12, .05), ('green', 'DAVID GREENGLASS', 'US DEPT OF JUSTICE', 1540, b, .1))
        for i in range(2): thread(fr, (P_[i][3] + 190, 430), (P_[i + 1][3] - 190, 430), ramp(t, (.2, b - .3)[i], .35), RED, 9, 34)
        for n, s, q, x, t0, cy in P_: put(fr, photo(n, 360, 430, cy, cap=s, src='SOURCE: ' + q), x, 480, ramp(t, t0 - (.1 if not t0 else 0), .3), (x - 960) / 260)
        text(fr, [('And finally', 'serif_i', WH), ('\u2026', 'serif', WH)], 120, W / 2, 960, t, c)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (.12, 'card2', 'paper_pin'), (.2, 'string', 'string'), (max(.4, b - .3), 'string2', 'string'), (b, 'card3', 'paper_pin'), (c, 'text', 'tick_big')], 'room')
def Xdomino(d, F):
    a = F('ring') if d > 1.8 else .6
    def fn(fr, t):
        CT.kicker(fr, 'THE SPY RING', W / 2, 90, t, 0); N = ('FUCHS', 'GOLD', 'GREENGLASS', 'ROSENBERGS'); cv2.line(fr, (120, 850), (1800, 850), (90, 80, 74), 8, cv2.LINE_AA)
        for i, s in enumerate(N):
            u = clamp((t - .35 - i * .42) / .42); g = 74 * (u * u); bx = 160 + i * 370; spr = _dom(s); h, w = spr.shape[:2]; M = cv2.getRotationMatrix2D((w - 70, h - 60), -g, 1.); M[0, 2] += bx + 90 - (w - 70); M[1, 2] += 850 - (h - 60); q = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR); al = q[..., 3:4] / 255.; fr[:] = fr * (1 - al) + q[..., :3] * al
    return Ex(d, fn, [(0, 'cards', 'paper_pin')] + [(.35 + i * .42 + .36, 'domino', 'chess') for i in range(4) if .35 + i * .42 + .36 < d])
def _dom(s):
    k = 'dom' + s
    if k not in _ct:
        o = np.zeros((640, 760, 4), np.float32); x0, y0, x1, y1 = 510, 60, 690, 580; cv2.rectangle(o, (x0, y0), (x1, y1), (222, 230, 236, 255), -1); cv2.rectangle(o, (x0, y0), (x1, y1), (40, 40, 200, 255), 10); im = np.zeros((180, 520, 3), np.float32) + np.float32([222, 230, 236]); mono(im, s, 260, 108, 62 if len(s) < 8 else 52, (40, 34, 32), 1, 'c', 3); o[y0 + 10:y1 - 10, x0 + 10:x1 - 10, :3] = cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)[10:510, 10:170]; _ct[k] = o
    return _ct[k]
def Xros(d, F):
    a, b = F('executed'), F('1953')
    def fn(fr, t):
        port(fr, 'julius', 520, 500, 400, 540, ramp(t, -.1, .3), -2.5, 'JULIUS ROSENBERG', 'US NATIONAL ARCHIVES', .06); port(fr, 'ethel', 1400, 500, 400, 540, ramp(t, .08, .3), 2.5, 'ETHEL ROSENBERG', 'US NATIONAL ARCHIVES', .06); bign(fr, '1953', W / 2, 520, 170, WH, ramp(t, b, .25)); AN.stamp(fr, t, a, 'EXECUTED', .5, .62, 'red', -6); v = ramp(t, a, .8); fr *= 1 - .22 * v
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.08, 'photo2', 'paper_pin'), (a, 'stamp', 'stamp'), (b, 'year', 'hit')], 'room')
def Xq1(d, F):
    a = F('convict')
    def fn(fr, t): CT.kicker(fr, 'THE QUESTION WE STARTED WITH', W / 2, 200, t, 0); text(fr, [('How do you ', 'serif', WH)], 150, W / 2, 450, t, F('how')); text(fr, [('convict a spy', 'key', Y, (Y, 38, 6))], 220, W / 2, 700, t, a)
    return Ex(d, fn, [(F('how'), 'question', 'type_short'), (a, 'keyword', 'boom')])
def Xlocked(d, F):
    a, b, c, e = F('proof'), F('secret'), F('never'), F('reveal')
    def fn(fr, t):
        r = np.random.RandomState(12)
        for j in range(15):
            for i in range(10): flip(fr, i * CW, j * CHH, ctile(r.randint(60) + (int(t * 12) if (i * 3 + j) % 7 == int(t * 12) % 7 else 0), int(r.rand() < .12)), 0)
        fr *= .55; cv2.rectangle(fr, (0, 380), (W, 850), (14, 10, 8), -1)
        if a < t: codeword(fr, 'PROOF', t, W / 2, 610, 240, Y, a, .05)
        if t > e: [flip(fr, 480 + i * CW, 408 + j * CHH, ctile(i * 7 + j * 3 + int(t * 8), 1), 1 - clamp((t - e - i * .05) / .14)) for i in range(5) for j in range(3)]
        mono(fr, 'STILL SECRET', W / 2, 785, 56, RED, ramp(t, b, .3), 'c', 8)
    return Ex(d, fn, [(0, 'motif:code', 'flip'), (a, 'word', 'hit'), (b, 'label', 'type_short'), (e, 'word_gone', 'flip'), (e + .3, 'gone', 'thud')])
def Xquote(d, F):
    a, b = F('We'), F('friends')
    def fn(fr, t): CT.kicker(fr, 'GENIA PEIERLS, REMEMBERED BY A FRIEND', W / 2, 150, t, .1); text(fr, [('\u201cWe don\u2019t betray', 'serif', WH)], 190, W / 2, 480, t, a); text(fr, [('our friends.\u201d', 'key', Y, (Y, 40, 6))], 230, W / 2, 730, t, F('our')); mono(fr, 'SOURCE: FREEMAN DYSON, WEB OF STORIES', W / 2, 900, 34, GR, ramp(t, b + .2, .3), 'c', 3)
    return Ex(d, fn, [(.1, 'kicker', 'type_short'), (a, 'quote', 'whoosh_soft'), (F('our'), 'quote2', 'boom'), (b + .2, 'source', 'type_short')], UP + 'comment.jpg', .30)
def Xindex(d, F):
    B_ = [('TRUST BROKEN', 9, F('Betrayal') + .05), ('DAMAGE', 9, F('Klaus') - .1), ('COLDNESS', 7, F('Fuchs') + .15)]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX', W / 2, 90, t, 0); port(fr, 'ex12', 400, 560, 430, 560, ramp(t, .1, .3), -2, 'KLAUS FUCHS', 'US NATIONAL ARCHIVES', .1)
        for i, (s, v, w) in enumerate(B_): u = eout(ramp(t, w - .1, .5)); y = 340 + i * 190; mono(fr, s, 760, y, 50, WH, ramp(t, .1 + i * .1, .3), 'l', 3); cv2.rectangle(fr, (760, y + 28), (1600, y + 80), (44, 38, 34), -1); cv2.rectangle(fr, (760, y + 28), (int(760 + 84 * v * u), y + 80), RED[::-1], -1); mono(fr, str(int(round(v * u))) if u > 0 else '', 1635, y + 78, 66, Y, u, 'l', 0)
    return Ex(d, fn, [(.1, 'photo', 'paper_pin')] + [(w - .1, 'bar', 'counter', .5) for _, _, w in B_], rate=.006)
def Xscore(d, F):
    tn = F('twenty-five'); th = tn + .55
    def fn(fr, t):
        CT.kicker(fr, 'TOTAL SCORE', W / 2, 80, t, -1); u = ramp(t, tn, .5); bign(fr, int(round(25 * eout(u))) if u > 0 else 0, 960, 450, 370, Y); mono(fr, 'OUT OF 30', 960, 535, 54, WH, eout(ramp(t, tn + .4, .3)), 'c', 5)
        for i, (s, v) in enumerate((('CHARLES VII / JOAN OF ARC', 28), ('STALIN / SORGE', 27), ('GEORGE BLAKE', 26), ('KLAUS FUCHS', 25), ('CATHERINE THE GREAT', 22))):
            q = eout(ramp(t, th + i * .09, .3)); y = 590 + i * 82; hot = i == 3
            if q > 0: cv2.rectangle(fr, (340, y), (int(340 + 1300 * v / 30 * q), y + 68), (Y if hot else (110, 98, 92)[::-1])[::-1], -1); mono(fr, s, 368, y + 49, 42, (18, 16, 14) if hot else WH, q, 'l', 1); mono(fr, str(v), 340 + 1300 * v / 30 - 28, y + 50, 46, (18, 16, 14) if hot else WH, q, 'r', 0)
    return Ex(d, fn, [(tn, 'score', 'counter', .5), (tn + .5, 'score_land', 'boom')] + [(th + i * .09, 'rank', 'hit') for i in range(5)], rate=.006)
def Xthree(d, F):
    q = [('waroffice', 'HIS COUNTRY', F('country')), ('socks', 'THE FAMILY', F('family')), ('colloq', 'HIS COLLEAGUES', F('colleagues'))]; q = [q[0], q[2], q[1]]
    def fn(fr, t):
        text(fr, [('He ', 'serif', WH), ('betrayed', 'key', RED, (RED, 30, 5))], 150, W / 2, 210, t, F('betrayed'))
        for i, (n, s, t0) in enumerate(q): u = ramp(t, t0 - .05, .3); x = 380 + i * 580; put(fr, photo(n if n == 'colloq' else UP + n + '.jpg', 480, 440, .4, cap=s), x, 600, u, (-2, 1, 2.5)[i], 1 + .01 * max(0, t - t0)); u = ramp(t, t0 + .3, .25); cv2.line(fr, (x - 190, 420), (int(x - 190 + 380 * u), int(420 + 330 * u)), RED[::-1], 14, cv2.LINE_AA) if u > 0 else None
    return Ex(d, fn, [(F('betrayed'), 'text', 'hit')] + [e for n, s, t0 in q for e in ((t0 - .05, 'photo', 'paper_pin'), (t0 + .3, 'cross', 'marker', .25))], 'room')
# ---- maps
SEM, MOS, KIE, LON, BIR, BAN, HAR = (77.8, 50.4), (37.6, 55.75), (10.1, 54.3), (-.12, 51.5), (-1.9, 52.48), (-1.34, 52.06), (-1.31, 51.6); LAL, SFE, ALB = (-106.3, 35.88), (-105.94, 35.69), (-106.65, 35.08); NAG, LEI, BER_ = (129.87, 32.75), (12.37, 51.34), (13.4, 52.52)
def Msteppe(d, F): p, l = pin('Test site', SEM, F('August') + .3, (80, -70), 'red'); q, m = pin('Moscow', MOS, .1, (-70, -70), 'cyan'); return Map50(d, 'asia', [(0, 62, 53, 74, 4), (d, 74, 51, 42, 10)], dict(USSR=0.), pins=[q, p], labels=[m, l, LS('SOVIET UNION', (62, 54.3), .15, size=56), LS('KAZAKHSTAN', (67.5, 47.6), .3, size=40, col='yellow')], kick='THE STEPPE OF KAZAKHSTAN')
def Mdust(d, F): p, l = pin('Test site', SEM, .02, (-60, 90), 'red'); return Map50(d, 'asia', [(0, 112, 50, 96, 4), (d, 128, 49, 88, 6)], dict(USSR=0.), pins=[p], labels=[l, LS('SOVIET UNION', (112, 60), .05, size=50), LS('NORTH PACIFIC', (154, 40), .1, size=42, col='cyan')], arrows=[dict(t=.12, d=.9, pts=[SEM, (105, 54), (135, 52), (160, 48)], w=38, col='orange')], marks=[dict(text='DUST', ll=(162, 53), t=.85, size=90, sfx='hit')], kick='CARRIED BY THE WIND')
def Mflee(d, F): (p, l), (q, m) = pin('Kiel', KIE, .02, (80, -60), 'yellow', 'Germany'), pin('Britain', LON, max(.7, d - .75), (-70, 80), 'cyan'); return Map50(d, 'germany', [(0, 6, 52.5, 26, 2), (d, 3, 52.3, 21, 6)], dict(DE33=0., GBR=.3), pins=[p, q], labels=[l, m], dots=[dict(t=.1, d=max(.7, d - .8), pts=[KIE, (7.6, 54.3), (3.2, 52.6), LON])], kick='HE FLED, 1933')
def Mcan(d, F): q, m = pin('Canada', (-71.2, 46.8), max(.5, F('Canada') - .25), (-80, -80), 'red'); return Map50(d, 'atlantic', [(0, -32, 50, 92, 2), (d, -46, 49, 78, 6)], dict(GBR=0., CAN=.2), pins=[q], labels=[m, LS('BRITAIN', (3, 58.5), .05, size=44, col='cyan')], dots=[dict(t=.05, d=max(.6, d - .5), pts=[(-3, 53.4), (-30, 54), (-58, 48.6), (-71.2, 46.8)])], kick='ACROSS THE ATLANTIC')
def Mban(d, F): (p, l), (q, m) = pin('Birmingham', BIR, .05, (-60, -80), 'cyan'), pin('Banbury', BAN, max(.35, F('Banbury') - .2), (80, 70), 'red'); return Map50(d, 'england', [(0, -1.7, 52.3, 5.2, 2), (d, -1.5, 52.2, 3.2, 6)], dict(GBR=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.1, d=.8, pts=[BIR, (-1.6, 52.2), BAN])], kick='THE MEETING PLACE')
def Mlos(d, F): (p, l), (q, m) = pin('Britain', LON, .05, (-70, -80), 'cyan'), pin('New Mexico', LAL, max(.8, d - .7), (70, 90), 'red'); return Map50(d, 'atlantic', [(0, -40, 46, 104, 2), (d, -62, 43, 96, 6)], dict(GBR=0., USA=.4), pins=[p, q], labels=[l, m, LS('UNITED STATES', (-97, 45.5), .5, size=46)], dots=[dict(t=.1, d=max(.8, d - .7), pts=[LON, (-40, 52), (-74, 42), LAL])], kick='AUGUST 1944')
def Malb(d, F): (p, l), (q, m) = pin('Los Alamos', LAL, .05, (-80, 70), 'cyan'), pin('Albuquerque', ALB, max(.7, F('Albuquerque') - .1), (80, 80), 'red'); return Map50(d, 'sw', [(0, -106.4, 35.5, 5.6, 2), (d, -106.45, 35.5, 3.5, 6)], {}, pins=[p, q], labels=[l, m, LS('NEW MEXICO', (-105.35, 35.45), .1, size=42)], dots=[dict(t=.2, d=max(.8, F('Albuquerque')), pts=[LAL, (-106.0, 35.7), (-106.2, 35.35), ALB])], kick='THE ROAD TO THE HOSPITAL')
def Msfe(d, F): (p, l), (q, m) = pin('Los Alamos', LAL, .05, (-80, -70), 'cyan'), pin('Santa Fe', SFE, max(.7, F('Santa') - .1), (80, 80), 'red'); return Map50(d, 'sw', [(0, -106.2, 35.8, 2.6, 2), (d, -106.1, 35.77, 1.5, 6)], {}, pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.8, F('Santa')), pts=[LAL, (-106.13, 35.87), (-106.02, 35.80), SFE])], kick='JUNE 1945')
def Mnag(d, F): p, l = pin('Nagasaki', NAG, .25, (80, -80), 'red'); return Map50(d, 'japan', [(0, 134, 34, 24, 2), (d, 131, 33.2, 13, 6)], dict(JPN=0.), pins=[p], labels=[l, LS('JAPAN', (138.5, 37.6), .05, size=56)], kick='9 AUGUST 1945')
def Mhome(d, F): (p, l), (q, m) = pin('New Mexico', LAL, .02, (70, 90), 'yellow'), pin('Britain', LON, max(.8, d - .75), (-70, -80), 'cyan'); return Map50(d, 'atlantic', [(0, -62, 43, 96, 4), (d, -42, 47, 88, 2)], dict(GBR=.3, USA=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.1, d=max(.8, d - .8), pts=[LAL, (-74, 42), (-40, 52), LON])], kick='HOME, 1946')
def Mleip(d, F): p, l = pin('Leipzig', LEI, .1, (-80, 90), 'red'); q, m = pin('Harwell', HAR, .02, (-60, -80), 'cyan'); return Map50(d, 'europe', [(0, 6, 52, 30, 2), (d, 9, 51.6, 21, 6)], dict(GBR=0., GDR=max(.2, F('communist') - .1), USSR=.6), pins=[q, p], labels=[m, l, LS('EAST GERMANY', (13.4, 53.6), max(.3, F('East')), size=40)], kick='HIS FATHER MOVES EAST')
def Mberl(d, F): (p, l), (q, m) = pin('London', LON, .02, (-60, -80), 'cyan'), pin('East Berlin', BER_, max(.6, d - .55), (70, -80), 'red'); return Map50(d, 'europe', [(0, 5, 52.3, 26, 2), (d, 8, 52.3, 20, 6)], dict(GBR=0., GDR=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.05, d=max(.6, d - .6), pts=[LON, BER_], arc=True, bend=.16)], kick='JUNE 1959')
HU = lambda a, dur=1.3, to=.45: ((lambda fr, t, M, px: fr.__imul__(1 - (1 - to) * ease(ramp(t, a, dur)))), [(a, 'hush', 'hush')])
def Xrefuse(d, F):
    """his choice and hers side by side: he visits, she refuses"""
    b = F('refused')
    def fn(fr, t):
        CT.kicker(fr, 'TWO ANSWERS TO ONE BETRAYAL', W / 2, 90, t, -.1); u = ramp(t, -.1, .3); port(fr, 'peierls37', 560, 540, 430, 500, u, -2, 'RUDOLF PEIERLS', 'GFHUND, CC BY 3.0', .1, 1 + .01 * t); mono(fr, 'VISITED HIM', 560, 960, 60, (120, 230, 150), ramp(t, .2, .3), 'c', 5)
        put(fr, silcard(430, 500, 'GENIA PEIERLS'), 1360, 540, ramp(t, .1, .3), 2, 1 + .01 * t); u = ramp(t, b, .15)
        if u > 0: AN.stamp(fr, t, b, 'REFUSED', 1360 / W, .52, 'red', -7); cv2.line(fr, (960, 260), (960, int(260 + 600 * eout(ramp(t, b, .4)))), RED[::-1], 8, cv2.LINE_AA)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.15, 'photo2', 'paper_pin'), (b, 'stamp', 'stamp')], 'room')
def Xgenia(d, F):
    """the biggest betrayal: hit on the first frame, the woman at the window from behind, her name out of the code"""
    a = F('Genia'); sh = Still('genia2', d, 'dolly_in', [])
    class G_:
        n = 'genia2'; dur = d; ev = [(0., 'cine_hit:c_hheavy c_hdeep', 'cine'), (0., 'betrayal_hit', 'boom'), (.01, 'betrayal_braam', 'braam'), (max(0, a - .15), 'motif:code', 'flip'), (a + .1, 'name', 'slam')]
        def frame(s, t):
            fr = np.array(thump(sh.frame(t), t, .06, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .55) / .25, 0, 1)[:, None, None]; fr *= 1 - .85 * g * eout(ramp(t, a - .1, .3))
            if t < .25: fr += 170 * (1 - t / .25) ** 2
            if t > a - .15: text(fr, [('Genia ', 'serif', WH), ('Peierls', 'key', Y, (RED, 34, 5))], 170, W / 2, 940, t, a + .02) if t > a else None; codeband(fr, t - a + .1, 800, 3, 6) if t < a + .5 else None
            return fr
    return G_()
CC = ', WIKIMEDIA COMMONS, '; LA = 'LOS ALAMOS NATIONAL LABORATORY'; NA = 'US NATIONAL ARCHIVES'
def Dc(sh, w=None, **k): return Decode(sh, w, **k)
def Fl(n, d, st, tag, src, an=()): c = Film(n, d, tag, src, an); c.st = st; return c
SC = {
 'L001': [(0, FA('L001', L, [('Stalin', 1, 'HE GAVE STALIN', 'the bomb.', Y)], size=130)), ('atomic', lambda d, F: Arch('fat', d, 'US NAVY, PUBLIC DOMAIN', (1.03, 1.16), (.5, .4))), ('and', FA('L001', RT, [('West', 1, 'AND THE WEST', "couldn't", Y), ('prove', 1, "THEY COULDN'T", 'prove it.', RED)], 'red', punch=('prove',), size=150))],
 'L002': [(0, lambda d, F: Mv('tower', d, .1, 1., [So('29 AUGUST 1949', 'The steppe of ', 'Kazakhstan', .3)])), ('August', Msteppe), ('just', lambda d, F: Still('bunker', d, 'dolly_in', [Tg(F('dawn') - .3, 'JUST BEFORE DAWN', .05, .12)]))],
 'L003': [(0, lambda d, F: Mv('steppeblast', d, .1, 1., [Tg(.2, 'RECONSTRUCTION', .05, .12)], sfx='boom')), ('first', lambda d, F: statement(d, "Stalin's first ", 'atomic bomb', '', .02, 'grid', 150, 'boom'))],
 'L004': [(0, lambda d, F: Still('usmap', d, 'dolly_in', [Tg(F('experts'), 'THE AMERICAN EXPERTS', .05, .12)])), ('Stalin', Xwrong)],
 'L005': [(0, lambda d, F: Mv('b29', d, .1, 1., [Tg(F('American'), 'AN AMERICAN PATROL PLANE', .05, .12)], sfx='jet')), (('the', 1, -.25), Mdust), ('picked', lambda d, F: Still('filter', d, 'dolly_in', [bigk(F('radioactive'), 'Radioactive ', 'dust', .88)]))],
 'L006': [(0, lambda d, F: Still('kremlin', d, 'truck_right', [bigk(F('years'), 'Years ', 'early', .88, 150)])), ('and', Xtwin), ('dropped', lambda d, F: Arch('fat2', d, 'US NAVY, PUBLIC DOMAIN', (1.03, 1.14), (.5, .5), [Tg(.4, 'THE NAGASAKI BOMB', .023, .86, 'red')]))],
 'L007': [(0, lambda d, F: Still('sketch', d, 'dolly_in', [Tg(F('design'), 'THE DESIGN', .05, .12)])), ('one', lambda d, F: Still('quiet', d, 'dolly_in', [Tg(F('quiet'), 'A QUIET PHYSICIST', .05, .12)]))],
 'L007.5': [(0, lambda d, F: Dc(Arch('badge', d, LA, (1.02, 1.12), (.5, .40), [], 'HIS REAL SECURITY BADGE'), 'KLAUS FUCHS', tc=.05))],
 'L008': [(0, FA('L008', L, [('knew', 1, 'THEY KNEW', 'who he was.', Y)], size=130)), ('But', FA('L008', RT, [('proof', 1, 'THEIR ONLY PROOF', 'was a secret', Y), ('never', 1, 'THEY COULD NEVER', 'show a court.', RED)], prop=folder('secret', 'TOP SECRET'), pev=(('secret', 'file', 'paper_pin'), (('secret', 1, .25), 'stamp', 'stamp')), size=112)), ('So', FA('L008', L, [('how', 1, 'THE BIG QUESTION', 'How do you', Y), ('convict', 1, 'HOW DO YOU', 'convict him?', RED)], 'red', pev=(('how', 'question', 'type_short'),), punch=('convict',), size=120))],
 'L009': [(0, 'CONT'), ('and', lambda d, F: Mv('torches', d, .1, 1., [Tg(F('1933'), 'GERMANY, 1933', .05, .12, 'red')])), ('he', Mflee)],
 'L010': [(0, lambda d, F: Mv('camp', d, .2, 1., [Tg(F('enemy'), 'ENEMY ALIEN', .05, .12, 'red')])), ('and', lambda d, F: Mv('ship', d, .1, 1., [])), (('to', 1), Mcan)],
 'L011': [(0, lambda d, F: Still('train', d, 'truck_left', [Tg(F('freed'), 'FREED', .05, .12)])), ('famous', lambda d, F: person_card(d, 'peierls37', F('Rudolf'), 'A FAMOUS PHYSICIST', 'Rudolf ', 'Peierls', [], 'GFHUND, CC BY 3.0', cy=.2)), ('brought', lambda d, F: Arch('poynting', d, 'REXXS' + CC + 'CC BY-SA 3.0', (1.05, 1.15), (.4, .5), [Tg(F('Birmingham') - .3, 'BIRMINGHAM UNIVERSITY', .023, .86)], 'REAL PLACE TODAY'))],
 'L012': [(0, lambda d, F: Still('board2', d, 'dolly_in', [Tg(F('secret'), 'A SECRET PROJECT', .05, .12, 'red')])), ("Britain's", Xtube)],
 'L013': [(0, lambda d, F: Still('door', d, 'dolly_in', [])), ('family', lambda d, F: Still('socks', d, 'truck_right', [Tg(.15, 'ONE OF THE FAMILY', .05, .12)])), ('wife', lambda d, F: Mv('kitchen', d, .1, 1., [Tg(F('Genia'), 'THE PEIERLS HOME', .05, .12)])), ('mothered', lambda d, F: Still('button', d, 'dolly_in', [bigk(F('family'), 'Like one of ', 'the family', .88)]))],
 'L014': [(0, FA('L014', RT, [('family', 1, 'REMEMBER THAT', 'family.', Y), ('end', 1, 'THEY COME BACK', 'at the end.', RED)], prop=lambda fr, t, F, x: put(fr, photo(UP + 'kitchen.jpg', 520, 330, .4), x, 760, ramp(t, F('family') - .1, .3), 2.5), pev=((('family', 1, -.1), 'photo', 'paper_pin'),), size=130))],
 'L015': [(0, 'CONT'), ('Fuchs', lambda d, F: Mv('write', d, .1, 1., [Tg(F('secretly'), '1941', .05, .12, 'red')])), ('bomb', lambda d, F: Still('slide', d, 'dolly_in', [])), ('Soviet', lambda d, F: Still('embassy', d, 'truck_right', [Tg(.15, 'THE SOVIET UNION', .05, .12, 'red')]))],
 'L016': [(0, lambda d, F: Mv('morse', d, .2, 1., [Tg(F('courier'), 'HIS COURIER', .05, .12)])), ('living', lambda d, F: Still('village', d, 'crane_up', [Tg(F('village') - .2, 'AN ENGLISH VILLAGE', .05, .12)])), ('Ursula', Xsonya)],
 'L017': [(0, lambda d, F: Mv('shanghai', d, .3, 1., [Tg(F('China') - .3, 'CHINA, YEARS EARLIER', .05, .12)])), ('another', Xsorge)],
 'L018': [(0, lambda d, F: Mv('bikes', d, .1, 1., [])), ('near', Mban), ('he', lambda d, F: Still('packet', d, 'dolly_in', [Tg(F('papers') - .1, 'SECRET PAPERS', .05, .12, 'red')]))],
 'L019': [(0, Xcitizen), ('and', lambda d, F: Still('oath', d, 'dolly_in', [Tg(F('Official'), 'THE OFFICIAL SECRETS ACT', .05, .12)]))],
 'L020': [(0, FA('L020', L, [('loyalty', 1, 'HE SWORE', 'loyalty.', Y)], size=140)), ('while', FA('L020', RT, [('already', 1, 'ALREADY WORKING', 'for', Y), ('Moscow', 1, 'WORKING FOR', 'Moscow.', RED)], 'red', punch=('Moscow',), size=150))],
 'L021': [(0, 'CONT'), (('the', 1), Mlos), ('Los', lambda d, F: Mv('gate', d, .3, 1., [Tg(F('Alamos'), 'LOS ALAMOS', .05, .12)])), ('secret', lambda d, F: Still('mesa', d, 'crane_up', [bigk(F('city') - .1, 'The secret ', 'city', .88, 150)])), ('where', lambda d, F: Arch('lagate', d, 'US ARMY, PUBLIC DOMAIN', (1.03, 1.13), (.5, .45), [Tg(F('built') - .3, 'THE REAL MAIN GATE', .023, .86)]))],
 'L022': [(0, lambda d, F: Mv('sphere', d, .1, 1., [Tg(F('hardest'), 'THE HARDEST PROBLEM', .05, .12)])), ('implosion', Ximplo)],
 'L023': [(0, lambda d, F: Arch('colloq', d, LA, (1.03, 1.15), (.5, .55), [Tg(F('quiet'), 'QUIET', .023, .86), Tg(F('kind'), 'KIND', .135, .86)], 'LOS ALAMOS COLLEAGUES')), (('a', 1), lambda d, F: Mv('dance', d, .1, 1., [Tg(F('dancer') - .1, 'A GOOD DANCER', .05, .12)])), (('and', 2), lambda d, F: Still('babysit', d, 'dolly_in', [Tg(F('babysitter'), 'A BABYSITTER', .05, .12)]))],
 'L024': [(0, lambda d, F: Dc(Still('buick', d, 'dolly_in', [Tg(.85, 'HIS CAR', .05, .12)]))), ('and', lambda d, F: Still('key', d, 'dolly_in', [bigk(F('lent'), 'He ', 'lent it', .88)])), (('the', 1), lambda d, F: person_card(d, 'feyn', F('Richard'), 'HIS FRIEND', 'Richard ', 'Feynman', [(F('physicist'), 'YOUNG PHYSICIST')], LA, side=1, cy=.25))],
 'L025': [(0, lambda d, F: Still('hospital', d, 'dolly_in', [Tg(F('tuberculosis'), 'TUBERCULOSIS', .05, .12, 'red')])), (('in', 1), Malb), ("Fuchs's", lambda d, F: Still('road', d, 'push_diag', [Tg(.15, "FUCHS'S CAR", .05, .12)], sfx='jet')), ('him', lambda d, F: Still('hosproom', d, 'truck_right', []))],
 'L026': [(0, FA('L026', RT, [('kindest', 1, 'THE KINDEST', 'favor', Y)], size=150)), (2.80, lambda d, F: Portrait('police', d, (.60, .67), (.49, .3125), (.62, .45), -1, 'road'))],
 'L026.5': [(0, FA('L026.5', L, [('car', 1, 'THE SAME CAR', 'carried', Y), ("bomb's", 1, 'IT CARRIED', 'the secrets.', RED)], 'red', punch=('secrets',), size=150))],
 'L027': [(0, lambda d, F: Still('santafe', d, 'truck_right', [Tg(F('June'), 'JUNE 1945', .05, .12)])), ('drove', Msfe), ('met', lambda d, F: Mv('santafe', d, 0., 1., [Tg(F('courier'), 'A COURIER WAITS', .05, .12, 'red')])), ('called', lambda d, F: person_card(d, 'goldex', F('Harry'), 'THE COURIER', 'Harry ', 'Gold', [], NA, cy=.06)), (('a', 2), lambda d, F: Still('waiting', d, 'dolly_in', [Tg(.3, 'A SMALL BRIDGE', .05, .12)]))],
 'L028': [(0, lambda d, F: Mv('hand', d, .1, 1., [Tg(F('envelope'), 'THE ENVELOPE', .05, .12, 'red')])), ('with', Xplan)],
 'L029': [(0, lambda d, F: Still('watchers', d, 'dolly_in', [Tg(.3, '16 JULY 1945', .05, .12)])), ("world's", lambda d, F: Fl('trinity', d, 4.0, 'REAL FILM: TRINITY', 'US DEPT OF ENERGY')), (('in', 1), lambda d, F: Arch('tri16', d, 'BERLYN BRIXNER, ' + LA, (1.03, 1.16), (.5, .5), [], 'REAL PHOTO, 0.016 SECONDS'))],
 'L030': [(0, lambda d, F: Still('bomber', d, 'truck_left', [Tg(.2, 'THREE WEEKS LATER', .05, .12)])), (('the', 1), Mnag), ('destroyed', lambda d, F: Arch('nagcloud', d, 'CHARLES LEVY, PUBLIC DOMAIN', (1.02, 1.14), (.5, .25), [Dark(1.0, .9, .45)], 'NAGASAKI, REAL PHOTO'))],
 'L031': [(0, 'CONT'), ('Fuchs', Mhome), ('as', lambda d, F: Still('office', d, 'dolly_in', [bigk(F('theoretical'), 'Head of ', 'theory', .88)])), ('new', lambda d, F: Arch('har57', d, 'STFC' + CC + 'CC BY-SA 2.0', (1.03, 1.14), (.45, .5), [Tg(F('Harwell'), 'HARWELL', .023, .86)], 'REAL PHOTO, 1957'))],
 'L032': [(0, lambda d, F: Still('redphone', d, 'dolly_in', [Tg(F('Soviet'), 'THE SOVIET BOMB', .05, .12, 'red')])), ('American', lambda d, F: Mv('girls', d, .1, 1., [Tg(F('codebreakers') - .2, 'AMERICAN CODEBREAKERS', .05, .12)])), ('cracked', LongShot)],
 'L033': None,
 'L034': [(0, lambda d, F: Arch('gardner', d, 'US NATIONAL SECURITY AGENCY', (1.03, 1.14), (.5, .5), [], 'THE REAL CODEBREAKERS')), ('Venona', lambda d, F: Dc(Still('digits', d, 'dolly_in', []), 'VENONA', tc=.5, size=170)), ("West's", lambda d, F: Mv('safe', d, .1, 1., [Tg(F('secrets') - .2, 'LOCKED AWAY', .05, .12, 'red')]))],
 'L035': [(0, lambda d, F: Still('court0', d, 'dolly_in', [Tg(F('court') - .1, 'IN COURT', .05, .12)])), ('Moscow', lambda d, F: Still('moscow', d, 'dolly_in', [Tg(.15, 'MOSCOW WOULD KNOW', .05, .12, 'red')])), ('its', Xproof)],
 'L036': [(0, lambda d, F: Mv('tap', d, .1, 1., [Tg(F('phone') - .2, 'HIS PHONE', .05, .12)])), ('and', lambda d, F: Mv('steam', d, .1, 1., [Tg(F('mail') - .1, 'HIS MAIL', .05, .12)])), ('for', lambda d, F: Still('watch', d, 'truck_right', [])), ('He', Xslip)],
 'L037': [(0, FA('L037', L, [('MI5', 1, 'MI5 NEEDED', 'something', Y), ('stranger', 1, 'SOMETHING STRANGER', 'than proof.', Y)], 'cold', prop=folder('proof', 'LOCKED'), pev=(('proof', 'file', 'paper_pin'), (('proof', 1, .25), 'stamp', 'stamp')), size=112)), (('They', 1), FA('L037', RT, [('needed', 2, 'THEY NEEDED HIM', 'to talk.', RED)], 'red', punch=('talk',), size=150))],
 'L038': [(0, 'CONT'), ('gave', lambda d, F: Still('letter', d, 'dolly_in', [Tg(F('opening') - .1, 'AN OPENING', .05, .12)])), ('His', lambda d, F: Still('father', d, 'truck_left', [Tg(F('father'), 'HIS FATHER', .05, .12)])), (('to', 1), Mleip), (('and', 1), lambda d, F: Still('report2', d, 'dolly_in', [Tg(F('reported'), 'HE REPORTED IT HIMSELF', .05, .90)]))],
 'L039': [(0, lambda d, F: Still('skardon', d, 'dolly_in', [])), (('a', 1), Xskar)],
 'L040': [(0, lambda d, F: Still('pipe', d, 'dolly_in', [])), ('He', lambda d, F: Still('two2', d, 'dolly_in', []))],
 # ---- the confession: one moment, about 40 s from L039 to the signature. Slow shots, no labels; the music leaves, a clock ticks, one word, one hit
 'L041': [(0, lambda d, F: Portrait('ex12', d, (.60, .68), (.49, .355), (.64, .44), 1, 'two2')), (3.2, lambda d, F: Still('clock', d, 'dolly_in', []))],
 'L041.3': [(0, lambda d, F: Still('two1', d, 'dolly_in', [])), ('asked', lambda d, F: Mv('shoulder', d, .2, .95, [])), (5.5, lambda d, F: Mv('clasp', d, .3, 1., [])), (8.5, lambda d, F: Portrait('ex12', d, (1.12, 1.32), (.49, .355), (.50, .45), 1, 'two2', [Snd(.25, 'heart', 'heartbeat'), Snd(1.25, 'heart', 'heartbeat')], .30))],
 'L041.6': None,
 'L042': [(0, FA('L042', RT, [('evidence', 1, 'NO EVIDENCE', 'they could use.', Y)], size=112)), ('So', FA('L042', L, [('became', 1, 'SO HE BECAME', 'the evidence', Y), ('against', 1, 'EVIDENCE AGAINST', 'himself.', RED)], 'red', punch=('himself',), size=130))],
 'L043': [(0, lambda d, F: Still('waroffice', d, 'truck_left', [Tg(F('War') + .1, 'THE WAR OFFICE, LONDON', .05, .12)])), ('January', Xdate), ('He', lambda d, F: Mv('arrest', d, 0., 1., [Tg(F('arrested'), 'ARRESTED', .05, .12, 'red')], sfx='door'))],
 'L043.5': [(0, lambda d, F: Mv('cellman', d, .1, 1., [Say([(0, 'What I consider to be the worst', ''), ('worst', 'I have done, ', '')], 'KLAUS FUCHS|HIS SIGNED STATEMENT, 1950', 'AI VOICE. SOURCE: THE NATIONAL ARCHIVES UK', F, d)])), ('namely', lambda d, F: Clip('cellman', d, 3.9, 1., [Say([('namely', 'namely to give ', 'information')], '', '', F, d)], z=1.42, cx=.62, cy=.25)), ('about', lambda d, F: Mv('confess', d, .1, 1., [Say([('about', 'about the principle of the design', ''), ('plutonium', 'of the ', 'plutonium bomb.')], '', 'AI VOICE. SOURCE: THE NATIONAL ARCHIVES UK', F, d, 450, 66)]))],
 'L044': [(0, FA('L044', L, [('subscribe', 1, 'NEW TO YOU?', 'subscribe', Y)], prop=subbtn, pev=(('subscribe', 'sub', 'pop'),), size=120)), (2.60, lambda d, F: Still('mirror', d, 'dolly_in', []))],
 'L044.5': [(0, FA('L044.5', RT, [('one', 1, 'THERE IS ONE MORE', 'twist.', RED)], 'red', punch=('twist',), size=160))],
 'L045': [(0, 'CONT'), ('at', lambda d, F: Arch('ob4', d, 'THE WUB' + CC + 'CC BY-SA 4.0', (1.02, 1.12), (.5, .28), [Tg(F('Old'), 'THE OLD BAILEY', .023, .86)], 'REAL PHOTO')), ('his', lambda d, F: Still('trial', d, 'crane_down', [Tg(F('trial'), 'HIS TRIAL', .05, .12)])), ('less', Xclock)],
 'L046': [(0, X14), ('It', lambda d, F: Mv('cell', d, .2, 1., [bigk(F("wasn't"), 'Not ', 'treason', .88, 150)])), ('because', Xenemy)],
 'L047': [(0, lambda d, F: Still('fbi', d, 'truck_right', [Tg(F('FBI'), 'THE FBI', .05, .12)])), ('Harry', lambda d, F: Arch('gold66', d, 'ASSOCIATED PRESS, PUBLIC DOMAIN', (1.02, 1.12), (.5, .3), [], 'HARRY GOLD, 1966')), (('Gold', 2), Xchain), ('Julius', lambda d, F: Arch('rosen', d, 'ROGER HIGGINS, PUBLIC DOMAIN', (1.02, 1.13), (.5, .35), [Tg(F('Ethel'), 'ETHEL AND JULIUS ROSENBERG', .023, .86, 'red')]))],
 'L048': [(0, FA('L048', RT, [('confession', 1, 'ONE', 'confession.', Y)], size=140)), ('and', Xdomino), ('like', FA('L048', L, [('dominoes', 1, 'THEY FELL LIKE', 'dominoes.', RED)], 'red', size=140))],
 'L049': [(0, Xros), ('Fuchs', lambda d, F: Still('corridor', d, 'dolly_in', [Cn(F('served'), 9, 'YEARS IN PRISON', .5, .62, 'yellow', .6)])), ('and', lambda d, F: Still('release', d, 'dolly_in', [Tg(F('released') - .1, 'RELEASED', .05, .12)]))],
 'L050': [(0, lambda d, F: Mv('airport', d, .1, 1., [], sfx='jet')), ('to', Mberl), ('became', lambda d, F: Arch('ross', d, 'BUNDESARCHIV 183-51829-0004, CC BY-SA 3.0 DE', (1.02, 1.12), (.5, .3), [Tg(F('deputy'), 'DEPUTY DIRECTOR', .023, .86)], 'THE REAL INSTITUTE')), ('its', lambda d, F: Still('institute', d, 'dolly_in', [Tg(F('nuclear'), 'NUCLEAR RESEARCH', .05, .12, 'red')]))],
 'L051': [(0, FA('L051', L, [('couple', 1, 'THE COUPLE', 'the Rosenbergs', Y), ('electric', 1, 'WENT TO', 'the chair.', RED)], 'red', size=130)), (('He', 2), FA('L051', RT, [('home', 1, 'HE WENT HOME', 'a scientist.', Y)], punch=('scientist',), size=130))],
 'L052': [(0, Xq1), ('when', Xlocked)],
 'L052.5': [(0, lambda d, F: statement(d, 'You ', "don't.", '', .05, 'grid', 260, 'boom')), (('You', 2), lambda d, F: Still('confess2', d, 'dolly_in', [bigk(F('himself') - .5, 'He convicts ', 'himself', .88, 140)]))],
 'L053': [(0, lambda d, F: Still('dot1', d, 'dolly_in', [Tg(.1, 'CLUE 1: THE ENVELOPE', .05, .12)], sfx='hit'))],
 'L054': [(0, lambda d, F: Dc(Still('dot2', d, 'dolly_in', [Tg(.65, 'CLUE 2: THE CABLE', .05, .12)])))],
 'L055': [(0, lambda d, F: Still('dot3', d, 'dolly_in', [Tg(.1, 'CLUE 3: THE CONVERSATION', .05, .12)], sfx='hit'))],
 'L056': [(0, lambda d, F: Clip('empty', d, .05, .93, [HU(F('country') + .2)], sfx='whoosh_soft'))],
 'L057': [(0, Xgenia), ('taken', lambda d, F: Still('frame', d, 'dolly_in', [Susp(.45, 9, 10)])), ('never', lambda d, F: statement(d, 'She never ', 'forgave him.', '', .05, 'grid', 170, 'boom'))],
 'L058': [(0, lambda d, F: Still('comment', d, 'dolly_in', [Tg(F('friend'), 'A FRIEND: FREEMAN DYSON', .05, .12)]))],
 'L058.3': [(0, lambda d, F: Mv('woman', d, .05, 1., [Say([(0, 'In Russia we know how to suffer.', ''), (('We', 2), "We don't betray ", 'our friends.')], 'GENIA PEIERLS|AS A FRIEND REMEMBERED HER', 'AI VOICE. SOURCE: FREEMAN DYSON, WEB OF STORIES', F, d)]))],
 'L058.6': [(0, lambda d, F: Still('visit2', d, 'dolly_in', [Tg(F('visited'), 'HER HUSBAND VISITED HIM', .62, .12)])), ('She', Xrefuse)],
 'L059': [(0, FA('L059', RT, [('forgave', 1, 'HER HUSBAND', 'forgave him.', Y), ('never', 1, 'SHE', 'never did.', RED)], 'red', punch=('never',), size=130))],
 'L060': [(0, FA('L060', L, [('never', 1, 'GENIA NEVER', 'forgave him.', RED)], size=120)), ('Would', FA('L060', RT, [('Would', 1, 'YOUR VERDICT?', 'Would you?', Y)], 'cold', prop=poll, pev=(('Would', 'btn', 'pop'), ('have', 'btn', 'pop')), size=120))],
 'L061': [(0, FA('L061', L, [('verdict', 1, 'SO, THE', 'verdict.', Y)], 'red', size=150))],
 'L062': [(0, Xindex), ('twenty-five', Xscore), ('He', Xthree)],
 'L063': [(0, FA('L063', RT, [('ten', 1, 'NEXT CASE', 'ten spies', Y)], size=140)), ('betrayed', lambda d, F: Mv('ten', d, .3, 1., [Tg(F('own'), 'THEIR OWN COUNTRIES', .05, .12, 'red')])), ('and', FA('L063', L, [('how', 1, 'HOW EVERY ONE', 'was caught.', RED)], 'red', size=120))],
}
