# scenes of video 53, Anne Boleyn (exec'd inside plan53). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter shot carries on under the first words
L, RT = -330, 300
INK = (44, 30, 20); DRED = (176, 26, 30); PD = 'PUBLIC DOMAIN'; EMB = (255, 140, 40); IRON = (120, 126, 136)
def bgp(n): return UP + n + '.jpg'
def FA(lid, sh, caps, tint='warm', prop=None, pev=(), punch=(), size=104):
    """face shot: caps = [(word, n, small, big, colour)], the newest one replaces the last"""
    x = 1530 if sh < 0 else 450
    if 1: caps = [(*c[:4], Y) for c in caps]
    def mk(d, F):
        cs = [(max(.05, min(F(w, n), d - 1.0)), s, b, c) for w, n, s, b, c in caps]; sz = size
        while cs and max(max(CT.run([(b, 'key', Y)], sz)[1], CT.kw(q)) for _, q, b, _ in cs) > 2 * (min(x, W - x) - 60) and sz > 60: sz -= 2
        def el(fr, t):
            cur = [c for c in cs if t >= c[0]]
            if prop: prop(fr, t, F, 1590 if sh < 0 else x)
            if cur: cap(fr, t, cur[-1][0], cur[-1][1], cur[-1][2], x, 215, cur[-1][3], sz)
        ev = [(c[0], 'face_caption', 'tick_big') for c in cs] + [(F(*(w if isinstance(w, tuple) else (w,))), n, s) for w, n, s in pev]
        return Face(lid, d, sh, el, ev, tint, 0., [F(*(p if isinstance(p, tuple) else (p,))) for p in punch])
    return mk
def Cnt(kick, num, lab, w, pre='', suf='', bg='grid', dc=.9, col=WH, start=0, size=300, extra=None, dim=.30, w2=None):
    """a big number that counts up on its word and lands"""
    def mk(d, F):
        a = max(0., F(*(w if isinstance(w, tuple) else (w,))) - .15); b = F(*(w2 if isinstance(w2, tuple) else (w2,))) if w2 else a + .1
        def fn(fr, t):
            CT.kicker(fr, kick, W / 2, 170, t, .05); v = int(round(lerp(start, num, eout(ramp(t, a, dc)))))
            if t >= a: s = pre + (f'{v:,}' if num >= 1000 else str(v)) + (suf if v == num else ''); z = size * (1 + .10 * max(0, 1 - abs(t - a - dc) / .12)); bign(fr, s, W / 2, 620, int(z), col if v < num else Y)
            mono(fr, lab, W / 2, 770, 58, WH, ramp(t, b, .3), 'c', 6)
            if extra: extra(fr, t, F, a)
        return Ex(d, fn, [(.05, 'kicker', 'type_short'), (a, 'counter', 'counter', dc), (a + dc, 'counter_land', 'hit'), (b, 'label', 'tick_big')], bg, dim)
    return mk
Tg0 = lambda t, s, c='yellow': Tg(t, s, .05, .12, c)
def Kstat(a, kw, **k): return lambda d, F: statement(d, a, kw, **k)
w_ = lambda w: w if isinstance(w, tuple) else (w,)
class Det:
    """a slow move over one part of a still: the closer second look at a picture inside its own line. z0 -> z1 around (cx, cy)"""
    def __init__(s, n, d, cx=.5, cy=.5, z0=1.5, z1=1.65, an=(), sfx='whoosh_cut', dx=.0, br=1.): s.n, s.dur, s.a, s.an, s.br = n, d, (cx, cy, z0, z1, dx), [a[0] for a in an], br; s.im = None; s.ev = [(0., 'cut:' + n, sfx)] + [e for a in an for e in a[1]]
    def frame(s, t):
        if s.im is None: s.im = cv2.imread(bgp(s.n))
        cx, cy, z0, z1, dx = s.a; u = t / max(s.dur, .1); z = lerp(z0, z1, u); cx = cx + dx * (u - .5); tx = min(0, max(W - W * z, W / 2 - cx * W * z)); ty = min(0, max(H - H * z, H / 2 - cy * H * z)); M = np.float32([[z, 0, tx], [0, z, ty]]); A = M.copy(); A[:, :2] *= W / s.im.shape[1]; fr = cv2.warpAffine(s.im, A, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) * s.br
        for a in s.an: a(fr, t, M, None)
        return fr
_an = lambda an, F: [a(F) if callable(a) else a for a in an]
def M_(n, *an, **k):
    """moving clip with its still as stand-in; z, cx, cy = a closer framing of the same clip"""
    def mk(d, F):
        z = k.get('z')
        if z and not os.path.exists(CL + n + '.mp4'): return Det(n, d, k.get('cx', .5), k.get('cy', .5), z, z * 1.07, _an(an, F), k.get('sfx', 'whoosh_cut'))
        q = dict(z=z, cx=k.get('cx', .5), cy=k.get('cy', .5)) if z else {}
        return Mv(n, d, k.get('st', .05), k.get('sp', 1.), _an(an, F), mv=k.get('mv', 'dolly_in'), focus=k.get('focus', (.5, .5)), sfx=k.get('sfx', 'whoosh_cut'), **q)
    return mk
def P_(n, *an, **k): return lambda d, F: Still(n, d, k.get('mv', 'dolly_in'), _an(an, F), k.get('focus', (.5, .5)), k.get('sfx', 'whoosh_cut'))
def D_(n, cx, cy, z, *an, **k): return lambda d, F: Det(n, d, cx, cy, z, z * k.get('g', 1.09), _an(an, F), k.get('sfx', 'whoosh_cut'), k.get('dx', 0.), k.get('br', 1.))
def A_(n, src, *an, **k): return lambda d, F: Arch(n, d, src, k.get('z', (1.02, 1.12)), k.get('f', (.5, .3)), _an(an, F), k.get('tag', 'REAL PORTRAIT'))
TG = lambda w, s, c='yellow', off=0.: (lambda F: Tg0(max(.1, min(F(*w_(w)) + off, getattr(F, 'd', 99) - 1.0)), s, c))
BK = lambda w, a, kw, y=.88, sz=130, off=-.05: (lambda F: bigk(max(.05, min(F(*w_(w)) + off, getattr(F, 'd', 99) - 1.15)), a, kw, y, sz))
PLC = lambda name, sub, w=0: (lambda F: Place(.12 if w == 0 else max(.1, F(*w_(w))), name, sub))
CHP = lambda img, name, sub: (lambda F: Chip(.1, img, name, sub))
CARD = lambda n, w, kick, a, kw, facts, src, **k: (lambda d, F: person_card(d, n, max(.05, F(*w_(w))), kick, a, kw, [(F(*w_(x)), s) for x, s in facts], src, **k))
PIC = lambda n, w, cap_=None, ww=440, h=300, rot=-2, y=700, off=-.1: (lambda fr, t, F, x: put(fr, photo(bgp(n), ww, h, .5, '', cap_), x, y, ramp(t, F(*w_(w)) + off, .3), rot))
def spr(fr, s, x, y, sc=1., rot=0., a=1.):
    h, w = s.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); c, q = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(w * c + h * q) + 2, int(h * c + w * q) + 2; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2; im = cv2.warpAffine(s, M, (nw, nh), flags=cv2.INTER_AREA if sc < .6 else cv2.INTER_LINEAR); CT.over(fr, im, x - nw / 2, y - nh / 2, a)
# ---------------------------------------------------------------- the motif: a pearl necklace with a gold B. One pearl falls for each person who leaves her
_pl = {}
GOLD = (222, 176, 84)
def pearl(r=22, warm=0.):
    k = (r, round(warm, 1))
    if k in _pl: return _pl[k]
    p = int(r * .7) + 4; n = 2 * (r + p); yy, xx = np.mgrid[:n, :n].astype(np.float32); x, y = (xx - n / 2) / r, (yy - n / 2) / r; q = np.hypot(x, y); nz = np.sqrt(np.clip(1 - q * q, 0, 1)); m = np.clip((1 - q) * r / 1.4, 0, 1)
    li = np.clip(-.42 * x - .58 * y + .70 * nz, 0, 1); rim = np.clip(q - .72, 0, 1) * 1.6; sp_ = np.clip(1 - np.hypot(x + .34, y + .40) / .30, 0, 1) ** 1.6; c = np.float32([196, 214, 226]) * (.24 + .86 * li)[..., None] + rim[..., None] * np.float32([60, 72, 104]) * np.clip(.4 + .5 * y, 0, 1)[..., None] + sp_[..., None] * 170
    if warm: c = c * (1 - .4 * warm) + np.float32([40, 60, 240]) * .4 * warm * (.4 + li)[..., None]
    sh = np.exp(-((x - .12) ** 2 + (y - .30) ** 2) * 1.5) * .55; a = np.maximum(m, sh * (q > .9)); c = c * m[..., None]; o = np.dstack([np.clip(np.where(a[..., None] > 0, c / np.maximum(a, 1e-3)[..., None], 0), 0, 255), a * 255]).astype(np.float32); _pl[k] = o; return o
def bee(s=1.):
    """the gold B with three drop pearls"""
    k = ('B', round(s, 2))
    if k in _pl: return _pl[k]
    im, p, b, w = CT.word('B', 'serif', int(150 * s), GOLD); h, ww = im.shape[:2]; q = 60; o = np.zeros((h + 2 * q + int(60 * s), ww + 2 * q, 4), np.float32); a = im[..., 3].astype(np.float32); y = np.linspace(1.25, .62, h)[:, None]; hl = np.clip(cv2.GaussianBlur(a, (0, 0), 1.2) - cv2.GaussianBlur(np.roll(a, (3, 3), (0, 1)), (0, 0), 1.6), 0, 255) / 255
    o[q:q + h, q:q + ww, :3] = np.clip(np.float32(GOLD[::-1]) * y[..., None] + hl[..., None] * 200, 0, 255); o[q:q + h, q:q + ww, 3] = a; _pl[k] = o; return o
def necklace(fr, cx, cy, sc, lost=0, fall=None, a=1., n=17, sway=0.):
    """pearls on a hanging curve; `lost` are already gone, `fall` = 0..1.2 the next one drops away"""
    if a <= 0: return
    s = np.linspace(-1, 1, n); X_ = cx + s * 430 * sc + sway * (1 - s * s) * 24; Y_ = cy + (1 - np.abs(s) ** 2.1) * 250 * sc; od = [8 + v for v in (4, -5, 6, -3, 7, -7, 2, -2, 5)]
    p = np.round(np.stack([X_, Y_], 1) * 8).astype(np.int32); o = fr if a >= 1 else fr.copy(); cv2.polylines(o, [p], False, (60, 74, 92), max(1, int(3 * sc)), cv2.LINE_AA, 3)
    for i in range(n):
        if i in od[:lost]: continue
        x, y = X_[i], Y_[i]
        if fall is not None and lost < len(od) and i == od[lost]: y += 1100 * fall * fall; x += 40 * fall
        if y < H + 60: spr(o, pearl(int(22 * sc)), x, y)
    spr(o, bee(sc), cx + sway * 24, cy + 336 * sc); [spr(o, pearl(max(7, int(12 * sc))), cx + sway * 26 + d * sc, cy + (412 + 14 * (d == 0)) * sc) for d in (-34, 0, 34)]
    if a < 1: fr[:] = fr * (1 - a) + o * a
def PRL(k, w, y=470, sc=.62):
    """side stage of a face line: the necklace, and the pearl that falls on the word"""
    def f(fr, t, F, x): tf = F(*w_(w)); necklace(fr, x, y, sc, k, max(0, t - tf) if t >= tf else None, ramp(t, .05, .3), sway=math.sin(t * 1.1) * .5)
    return f
def candle(fr, v, x, y, h=150, a=1., t=0.):
    """HER CANDLE: nineteen rings, it burns down a little in every chapter. It shows the mood of the story, not a measured fact"""
    if a <= 0: return
    o = fr if a >= 1 else fr.copy(); w = h * .26; k = clamp(v / 19.); top = y - h / 2 + (h - 10) * k; cv2.rectangle(o, (int(x - w * 1.5), int(y + h / 2)), (int(x + w * 1.5), int(y + h / 2 + 9)), (70, 110, 150), -1, cv2.LINE_AA); cv2.rectangle(o, (int(x - w / 2), int(top)), (int(x + w / 2), int(y + h / 2)), (150, 200, 232), -1, cv2.LINE_AA); cv2.rectangle(o, (int(x + w * .18), int(top)), (int(x + w / 2), int(y + h / 2)), (96, 142, 184), -1, cv2.LINE_AA)
    for i in range(1, 19): yy = y - h / 2 + (h - 10) * i / 19.; cv2.line(o, (int(x - w / 2), int(yy)), (int(x + w / 2), int(yy)), (40, 40, 190) if yy > top else (60, 60, 66), 1, cv2.LINE_AA) if yy > top else None
    if v < 18.9: j = 1 + .12 * math.sin(t * 17) + .08 * math.sin(t * 29); g = np.exp(-(((XX[:300, :300] - 150) / 62) ** 2 + ((YY[:300, :300] - 150) / 62) ** 2))[..., None] * np.float32([20, 110, 230]) * .8 * j; x0, y0 = int(x) - 150, int(top) - 166; r = o[max(0, y0):y0 + 300, x0:x0 + 300]; r += g[:r.shape[0], :r.shape[1]]; cv2.ellipse(o, (int(x), int(top - 15 * j)), (int(w * .22), int(17 * j)), 0, 0, 360, (60, 190, 255), -1, cv2.LINE_AA); cv2.ellipse(o, (int(x), int(top - 10 * j)), (int(w * .11), int(9 * j)), 0, 0, 360, (210, 250, 255), -1, cv2.LINE_AA)
    mono(o, 'HER CANDLE', x - w * 1.5 - 24, y + 14, 36, WH, 1, 'r', 7)
    if a < 1: fr[:] = fr * (1 - a) + o * a
BURN = (0, 2, 4, 7, 10, 12, 15, 17, 19)
CMV = {1: ('ballroom', 2.0), 2: ('tiltyard', 0), 3: ('lute_body', 0), 4: ('mist_river', 0), 5: ('calendar_wheel', 0), 6: ('hall_doors', 0), 7: ('night_barge', 0), 8: ('last_mark', 0)}
class Chapter:
    """the next story is already moving; the necklace swings in, one pearl snaps off on the hit, and the title stands in the shot"""
    def __init__(s, d, num, a, kw, im, kick=''):
        s.dur, s.x, s.n = d, (num, a, kw, kick), im; i = num - 1; s.sh = Mv(im, d, CMV[num][1], 1., z=1.02, mv=('truck_right', 'dolly_in', 'push_diag', 'truck_left', 'dolly_in', 'dolly_in', 'truck_right', 'dolly_in')[i]); s.mt = BURN[i:i + 2]; c = ('braam c_hheavy', 'c_hdeep c_hheavy', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep')[i % 5]
        s.ev = [(0., 'motif:necklace', 'rustle'), (LEAD, 'cine_hit:' + c, 'cine'), (LEAD, 'pearl_snap', 'pearl_snap'), (LEAD + .2, 'chapter_text', 'whoosh_soft'), (LEAD + .42, 'pearl_bounce', 'pearl'), (LEAD + .55, 'meter:%d>%d' % s.mt, 'fizz', .5), (LEAD + 1.0, 'meter_land', 'tick_big')]
    def frame(s, t):
        u = t - LEAD; num, a, kw, kick = s.x; out = ease(ramp(t, CHD - .28, .35)); fr = np.array(s.sh.frame(t), np.float32); fr = np.array(thump(fr, u, .05, 10), np.float32) if u >= 0 else fr * (.70 - .30 * ease(t / LEAD))
        if 0 <= u < .30: fr += np.float32([40, 90, 150]) * (1 - u / .30) ** 2
        if u >= 0: leak(fr, u / 1.6, (170, 90, 30))
        al = (1 - out) * eout(ramp(t, LEAD + .10, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .42) / .30, 0, 1)[:, None, None]; fr *= 1 - .86 * g * al; bars(fr, 70 * eout(ramp(u, 0, .4)) * (1 - out)); e = ease(clamp(t / LEAD)); k = 1 - ramp(u, .75, .35)
        if k > 0: necklace(fr, W / 2, 60 - 420 * (1 - e), 1.25, num - 1, max(0, u) if u >= 0 else None, k, sway=(1 - e) * 6 + 1.2 * math.exp(-max(0, u) * 3) * math.sin(u * 14) if u >= 0 else (1 - e) * 6)
        if al > 0: o = fr.copy(); mono(o, kick, W / 2, 672, 42, (255, 190, 110), ramp(u, .12, .25), 'c', 10); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150 if len(a + kw) < 24 else 128, W / 2, 822, u, .16, 'c', .04); candle(o, lerp(*s.mt, eout(ramp(u, .55, .5))), W / 2 + 160, 950, 92, ramp(u, .3, .25), t); q = 1 - out; fr = fr * (1 - q) + o * q
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """her silhouette at the window of the Tower: hit, first line, second hit with the name"""
    K = 1.25; n = 'title_tower'
    def __init__(s, d): s.dur = d; s.sh = Mv('title_tower', d, .05, 1., z=1.03); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.02, 'motif:pearl', 'pearl_snap'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .46) / .24, 0, 1)[:, None, None]; fr *= 1 - .82 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 70, EMB, (.03, .08), .01, 2, .7)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 100, 40), .8, .3); leak(fr, u / 2., (200, 50, 20), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('Who killed', 'serif', WH)], 104, W / 2, 740, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Anne Boleyn?', 'key', Y, (RED, 34, 7))], int(200 * z), W / 2, 930, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def trailer(d):
    it = [('t_letter', 0), ('t_crown', 0), ('t_ribbon', 0), ('t_string', .2), ('t_handkerchief', .2), ('t_barge', 0), ('t_lords', 0), ('t_straw', 0)]; n = len(it); B_ = [fq(TRAIL * (i / n) ** .93) for i in range(n + 1)]; r = []
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1., [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
def bright(k): return (lambda fr, t, M, px: fr.__imul__(k)), []
def silent(l, d):
    if l == '~gate': return [(0, d, Mv('a_gate', d, .05, 1., [Snd(1.6, 'breath', 'hush')], sfx='hush'))]
    if l == '~ledge': return [(0, d, Still('ledge', d, 'dolly_in', [Snd(.6, 'pearls', 'pearl'), Snd(2.4, 'heart', 'heartbeat'), Snd(3.6, 'heart', 'heartbeat')], (.6, .6), 'hush'))]
    return [(0, d, Still('crowd_backs', d, 'crane_up', [Snd(1.6, 'crows', 'crow'), Snd(3.3, 'heart', 'heartbeat')], (.6, .4), 'hush'))]
class HeroDet(Hero):
    """a breathing pause on one part of a still"""
    def __init__(s, n, d, mood, cx, cy, z0, z1, bar=96): Hero.__init__(s, n, d, mood); s.bar = bar; s.sh = Det(n, d, cx, cy, z0, z1)
class End:
    BL, BR, SU = (132, 339, 630, 354), (1158, 339, 630, 354), (960, 516, 112)
    def __init__(s, d): s.dur = d; s.im = None; s.ev = [(0., 'end_in', 'whoosh_soft'), (.4, 'box_l', 'paper_pin'), (.7, 'box_r', 'paper_pin'), (1.1, 'subscribe', 'pop'), (1.4, 'name', 'type_short'), (4.5, 'motif:pearl', 'pearl'), (8.5, 'pearl', 'pearl'), (12, 'pearl', 'pearl')]
    def frame(s, t):
        if s.im is None: s.im = [np.full((354, 630, 3), (24, 20, 18), np.float32)] * 2; s.bg = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.imread(bgp('pearl_roll')), (W // 2, H // 2)), (0, 0), 5), (W + 160, H + 90)).astype(np.float32) * .34
        x, y = int(80 + 70 * math.sin(t * .21)), int(45 + 40 * math.sin(t * .3)); fr = s.bg[y:y + H, x:x + W].copy(); sparks(fr, t, 12, 70, EMB, (.015, .035), .01, 2, .7); text(fr, [('More ', 'serif', WH), ('betrayals', 'key', Y, (Y, 18, 3))], 92, W / 2, 210, t, .1)
        for (x, y, w, h), im, sg, t0, c in ((s.BL, s.im[0], -1, .35, 'WATCH NEXT'), (s.BR, s.im[1], 1, .65, 'MORE BETRAYALS')):
            u = eout(ramp(t, t0, .5)); q = int(x + sg * 900 * (1 - u)); a, b = max(0, q), min(W, q + w)
            if b > a: fr[y:y + h, a:b] = im[:, a - q:b - q]; cv2.rectangle(fr, (q - 8, y - 8), (q + w + 8, y + h + 8), Y[::-1], 3, cv2.LINE_AA)
            mono(fr, c, x + w / 2, y + h + 64, 36, WH, u, 'c', 4)
        if t > 1.1: cv2.circle(fr, s.SU[:2], int(s.SU[2] * eback(ramp(t, 1.1, .4))), (18, 16, 16), -1, cv2.LINE_AA); cv2.circle(fr, s.SU[:2], int(s.SU[2] + 8 + 5 * math.sin(t * 3)), RED[::-1], 5, cv2.LINE_AA)
        mono(fr, 'LEGENDS & BETRAYALS', W / 2, 930, 40, WH, ramp(t, 1.4, .4), 'c', 10); return fr
HMAKE = {'%dread': lambda d: HeroDet('two_riders', d, 'dread', .5, .55, 1.0, 1.10), '%shock': lambda d: HeroDet('red_column', d, 'justice', .50, .5, 1.02, 1.16), '%truth': lambda d: HeroDet('sword_table', d, 'dread', .355, .5, 1.95, 2.1), '%grief': lambda d: Hero('last_pearl', d, 'grief')}
# ---------------------------------------------------------------- one unbroken move up the Thames: her barge, the silent bank, the arch of the Tower
class LongShot:
    """the camera slides along the river without a cut; the first part is the moving clip of the barge, then the faces on the bank and the water gate"""
    n = 'barge_long'; N = ('barge_long', 'bank_faces', 'water_gate'); OV = 520
    def __init__(s, d, F): s.dur = d; s.im = None; s.r = None; s.k = 0; st = W - s.OV; s.cam = [(0, 0), (d * .22, 120), (d * .42, st - 60), (d * .60, st + 170), (d * .80, 2 * st - 20), (d, 2 * st + 40)]; s.ev = [(0., 'cut:barge', 'whoosh_cut'), (.1, 'oars', 'oars'), (F('daylight'), 'crowd', 'hush'), (d * .33, 'oars', 'oars'), (d * .50, 'motif:pearl', 'pearl'), (d * .64, 'oars', 'oars'), (d * .78, 'gate', 'gate'), (d * .90, 'place:Tower of London', 'pin')]
    def pos(s, t):
        from scipy.interpolate import PchipInterpolator
        if not hasattr(s, 'f'): s.f = PchipInterpolator([c[0] for c in s.cam], [c[1] for c in s.cam])
        return float(s.f(clamp(t, 0, s.dur)))
    def frame(s, t):
        st = W - s.OV; HH = 1130
        if s.im is None: s.im = [cv2.resize(cv2.imread(bgp(n)), (W + 90, HH), interpolation=cv2.INTER_AREA).astype(np.float32) for n in s.N]; r = np.linspace(0, 1, s.OV, dtype=np.float32); s.rp = r * r * (3 - 2 * r); s.im[2] *= 1.12; s.fog = cv2.resize(np.random.RandomState(2).rand(7, 16).astype(np.float32), (W + 800, HH), interpolation=cv2.INTER_CUBIC)
        clip = os.path.exists(CL + 'barge_long.mp4')
        if clip:
            want = min(int(t * FPS * .98) + 1, int((cliplen('barge_long') - .1) * FPS))
            if s.r is None or want < s.k: s.close(); s.r = Reader(CL + 'barge_long.mp4', .02); s.k = 0
            while s.k < want: s.r.next(); s.k += 1
        x0 = s.pos(t); fr = np.zeros((HH, W, 3), np.float32); wt = np.zeros((1, W, 1), np.float32)
        for i in range(3):
            a = np.ones(W + 90, np.float32); a[:s.OV] = s.rp if i else 1; k = 2 * st + 200
            if i < 2: a[st:st + s.OV] = 1 - s.rp; a[st + s.OV:] = 0
            xs = int(round(i * st - x0)); l, r = max(0, xs), min(W, xs + W + 90)
            if r <= l: continue
            im = cv2.resize(s.r.last.astype(np.uint8), (W + 90, HH), interpolation=cv2.INTER_LINEAR).astype(np.float32) if i == 0 and clip else s.im[i]; q = a[l - xs:r - xs][None, :, None]; fr[:, l:r] += im[:, l - xs:r - xs] * q; wt[:, l:r] += q
        fr /= np.maximum(wt, 1e-3); y0 = int(25 + 14 * math.sin(t * 1.1)); fr = fr[y0:y0 + H]
        for i in (1, 2):                                                        # river mist where one part of the bank becomes the next
            xc = i * st + s.OV / 2 - x0; e = np.exp(-((np.arange(W) - xc) / 360.) ** 2)[None, :] * np.clip(.35 + np.arange(H) / H, 0, 1)[:, None]; f = s.fog[:H, int(40 + 46 * t) % 700:][:, :W]; m = np.clip(f * e * .95, 0, .72)[..., None]; fr = fr * (1 - m) + np.float32([196, 190, 180]) * m
        for t0, a, b, x in ((.3, 'Greenwich', 'ON THE THAMES, ENGLAND', 0), (s.dur * .88, 'Tower of London', 'LONDON, ENGLAND', 0)):
            u = ramp(t, t0, .3) * (1 - ramp(t, t0 + 2.6, .4))
            if u > 0: o = fr.copy(); Place(t0, a, b)[0](o, t, None, None); fr = fr * (1 - u) + o * u
        fr *= 1 - .4 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.5 - .4, 0, 1)[..., None]; return fr
    def close(s):
        if s.r: s.r.close(); s.r = None
# ---------------------------------------------------------------- explainers, one for its own line
def sheet(w, h, title, rows, key, col=(228, 214, 184)):
    """an old sheet of paper with a title and lines of text; a line that starts with ~ is only ink strokes"""
    def dr(q):
        r = np.random.RandomState(len(title) + w)
        for _ in range(260): x, y = r.randint(0, w), r.randint(0, h); c = r.randint(-9, 6); q.ellipse((x, y, x + r.randint(3, 26), y + r.randint(2, 14)), fill=tuple(int(v + c) for v in col))
        if title: q.text((w / 2, 62), title, font=CT.font('serif', 56), fill=INK, anchor='mm'); q.line((70, 108, w - 70, 108), fill=(120, 92, 60), width=2)
        y = 170 if title else 80
        for s_ in rows:
            if s_[:1] == '~':
                for k in range(int(s_[1:] or 1)): q.line((80, y, w - 80 - r.randint(0, 160), y + r.randint(-2, 3)), fill=(126, 104, 78), width=5); y += 34
            else: q.text((80, y), s_, font=CT.font('serif', 50), fill=INK, anchor='lm'); y += 74
    return paper(w, h, dr, col, key)
def cross(fr, x, y, r, u, c=RED, w=16):
    e = eout(clamp(u))
    if u > 0: cv2.line(fr, (int(x - r), int(y - r)), (int(x - r + 2 * r * min(1, e * 2)), int(y - r + 2 * r * min(1, e * 2))), c[::-1], w, cv2.LINE_AA)
    if u > .5: k = (e - .5) * 2; cv2.line(fr, (int(x + r), int(y - r)), (int(x + r - 2 * r * k), int(y - r + 2 * r * k)), c[::-1], w, cv2.LINE_AA)
def Xq(d, F):
    """two names, one order"""
    a = F('who')
    def fn(fr, t):
        CT.kicker(fr, 'WHO DECIDED?', W / 2, 96, t, 0)
        for i, (n, s) in enumerate((('henry_holbein', 'THE KING'), ('cromwell_holbein', 'THE MINISTER'))): port(fr, n, 560 + i * 800, 520, 400, 500, ramp(t, .05 + .2 * i, .25), -2 + 4 * i, s)
        k = eback(ramp(t, .4, .25)); bign(fr, '?', W / 2, 640, max(8, int(330 * k)), RED) if k > .05 else None
    return Ex(d, fn, [(.05, 'one', 'paper_pin'), (.25, 'two', 'paper_pin'), (.4, 'ask', 'hit')], bgp('chess_two'), .4)
def Xjan(d, F):
    """January 1536 on one line: two blows in three weeks"""
    a, b = F('Old'), F('Henry')
    def fn(fr, t):
        CT.kicker(fr, 'JANUARY 1536', W / 2, 90, t, 0); u = eout(ramp(t, .05, 1.)); cv2.line(fr, (260, 560), (int(260 + 1400 * u), 560), (170, 176, 186), 6, cv2.LINE_AA)
        for i in range(31): x = 260 + 1400 * i / 30.; cv2.line(fr, (int(x), 545), (int(x), 575), (130, 136, 146), 3, cv2.LINE_AA) if u > i / 30. else None
        for dy, t0, s1, up in ((7, a, 'CATHERINE DIES', 1), (24, min(b, d - .7), "THE KING'S FALL", 0)):
            x = int(260 + 1400 * (dy - 1) / 30.); q = ramp(t, t0, .25)
            if q > 0: cv2.circle(fr, (x, 560), int(26 * eback(q)), RED[::-1], -1, cv2.LINE_AA); yy = 330 if up else 760; cv2.line(fr, (x, 560), (x, yy + (30 if up else -90)), RED[::-1], 4, cv2.LINE_AA); bign(fr, dy, x, yy, 130, Y, q); mono(fr, s1, x, yy + 60 if not up else yy + 0 * 1 - 126, 46, WH, q, 'c', 5)
    return Ex(d, fn, [(.05, 'line', 'route', 1.), (a, 'one', 'hit')] + ([(b, 'two', 'hit')] if b < d - .8 else [(d - .7, 'two', 'hit')]), bgp('tiltyard'), .28)
def Xneed(d, F):
    a, b = F('crime'), F('somebody')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT CROMWELL NEEDS', W / 2, 120, t, 0)
        for i, (s_, t0) in enumerate((('A CRIME', a), ('A CONFESSION', b))): u = ramp(t, max(0, t0 - .1), .3); put(fr, sheet(620, 420, s_, ['~5'], ('need', i)), 520 + i * 880, 540, u, -3 + 6 * i); bign(fr, '?', 520 + i * 880, 660, 260, RED, ramp(t, t0 + .15, .25)) if t > t0 + .15 else None
    return Ex(d, fn, [(max(0, a - .1), 'crime', 'paper_pin'), (a + .15, 'q', 'hit'), (max(0, b - .1), 'confess', 'paper_pin'), (b + .15, 'q', 'hit')], bgp('charge_empty'), .26)
def Xcourt(d, F):
    a = F('no')
    def fn(fr, t): CT.kicker(fr, '24 APRIL 1536', W / 2, 96, t, 0); put(fr, sheet(900, 700, 'A SPECIAL COURT', ['CRIME:  TREASON', 'SUSPECTS:', '~3'], 'court'), W / 2, 560, ramp(t, 0, .3), -1.5); AN.stamp(fr, t, a, 'NO NAMES', .56, .62, 'red', -9)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a, 'stamp', 'stamp')], bgp('commission'), .26)
TH = [(-.30, 51.462), (-.213, 51.466), (-.17, 51.483), (-.125, 51.486), (-.122, 51.501), (-.113, 51.508), (-.10, 51.5095), (-.088, 51.508), (-.074, 51.5055), (-.058, 51.5025), (-.045, 51.507), (-.030, 51.507), (-.027, 51.498), (-.022, 51.487), (-.008, 51.4835), (.002, 51.489), (.003, 51.502), (.012, 51.507), (.03, 51.500), (.075, 51.498)]
_tp = {}
def thames(lon0=-.165, lon1=.045):
    k = (lon0, lon1)
    if k not in _tp:
        from map53 import bez
        sc = W / (lon1 - lon0); f = lambda p: np.stack([(np.asarray(p, float).reshape(-1, 2)[:, 0] - lon0) * sc, 560 - (np.asarray(p, float).reshape(-1, 2)[:, 1] - 51.4955) * sc * 1.607], 1); r = f(bez(TH, 400)); b = np.zeros((H, W, 3), np.float32); from map53 import tex; b[:] = np.float32([62, 74, 84]); b *= tex(H, W)[..., None]; q = np.round(r * 8).astype(np.int32)
        for w, c in ((118, (40, 48, 56)), (104, (74, 60, 36)), (88, (92, 72, 40))): cv2.polylines(b, [q], False, c, w, cv2.LINE_AA, 3)
        b *= 1 - .45 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.5 - .3, 0, 1)[..., None]; _tp[k] = (b, r, f)
    return _tp[k]
WM, TW, GW = (-.1245, 51.4995), (-.0759, 51.5085), (-.0065, 51.4815)
def Thames(d, kick, pins, route=None, fn2=None, ev=()):
    """close map of the Thames in London, drawn for the story (approximate). pins: (name, sub, lonlat, t, dx, dy, colour)"""
    b, r, f = thames()
    def fn(fr, t):
        fr[:] = b
        if route:
            p, t0, dd, c = route; P_ = f(p) if not isinstance(p, str) else None
            if P_ is None: x = r; i0, i1 = np.argmin(np.hypot(*(x - f(GW)[0]).T)), np.argmin(np.hypot(*(x - f(TW)[0]).T)); P_ = x[min(i0, i1):max(i0, i1) + 1]; P_ = P_[::-1] if i0 > i1 else P_
            u = ease(ramp(t, t0, dd)); n = max(2, int(len(P_) * u)); q = np.round(P_[:n] * 8).astype(np.int32); g = np.zeros((H // 2, W // 2), np.uint8); cv2.polylines(g, [q // 2], False, 255, 10, cv2.LINE_AA, 3); fr += cv2.resize(cv2.GaussianBlur(g, (0, 0), 9), (W, H))[..., None] / 255. * np.float32(c[::-1]) * .9; cv2.polylines(fr, [q], False, c[::-1], 9, cv2.LINE_AA, 3)
            if u > 0: cv2.circle(fr, tuple(int(v) for v in P_[n - 1]), 17, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(fr, tuple(int(v) for v in P_[n - 1]), 11, c[::-1], -1, cv2.LINE_AA)
        for nm, sub, ll, t0, dx, dy, c in pins:
            x, y = f(ll)[0]; u = ramp(t, t0, .3)
            if u > 0: cv2.circle(fr, (int(x), int(y)), int(18 * eback(u)), c[::-1], -1, cv2.LINE_AA); cv2.circle(fr, (int(x), int(y)), int(30 + 6 * math.sin(t * 4)), c[::-1], 3, cv2.LINE_AA); cv2.line(fr, (int(x), int(y)), (int(x + dx * .72), int(y + dy * .72)), c[::-1], 3, cv2.LINE_AA); w = CT.word(nm, 'mono', 46, WH, 5)[3]; CT.panel(fr, (int((x + dx - w / 2 - 30) / .75), int((y + dy - 60) / .75), int((x + dx + w / 2 + 30) / .75), int((y + dy + 64) / .75)), r=70, feather=44, a=.8 * u); mono(fr, nm, x + dx, y + dy, 46, WH, u, 'c', 5); mono(fr, sub, x + dx, y + dy + 46, 32, c, u, 'c', 3) if sub else None
        mono(fr, 'THAMES', 1210, 236, 34, (150, 190, 220), 1, 'c', 14)
        if fn2: fn2(fr, t, f)
        if kick: CT.panel(fr, (int((W / 2 - CT.kw(kick) / 2 - 80) / .75), 0, int((W / 2 + CT.kw(kick) / 2 + 80) / .75), 190), r=80, feather=60, a=.8); CT.kicker(fr, kick, W / 2, 70, t, 0)
    return Ex(d, fn, [(0, 'map_in', 'whoosh_soft')] + [(p[3], 'place:' + p[0], 'pin') for p in pins] + ([(route[1], 'route', 'route', route[2])] if route else []) + list(ev), 'grid', .3)
def Xride(d, F): return Thames(d, 'MAY DAY, 1536', [('GREENWICH', 'QUEEN LEFT BEHIND', GW, .05, -40, 190, Y), ('LONDON', 'THE KING', WM, max(.4, d * .5), 40, -190, RED)], ([GW, (-.03, 51.476), (-.07, 51.482), (-.10, 51.492), WM], .15, max(.8, d - .5), RED))
FIVE = [('MARK SMEATON', 'MUSICIAN', 'ref_smeaton'), ('HENRY NORRIS', "KING'S FRIEND", 'ai_norris'), ('GEORGE BOLEYN', 'HER BROTHER', 'ai_george'), ('FRANCIS WESTON', 'COURTIER', 'ai_weston'), ('WILLIAM BRERETON', 'COURTIER', 'ai_brereton')]
def five(fr, t, t0, step, y=500, gone=None):
    for i, (n, s_, im) in enumerate(FIVE):
        u = ramp(t, t0 + i * step, .25); x = 240 + i * 360
        if u <= 0: continue
        put(fr, photo(im, 270, 320, .12, '', cap=n, src=s_) if im else silcard(270, 320, n, s_), x, y, u, (-2, 1.5, -1, 2, -1.5)[i])
        if gone and t >= gone: cross(fr, x, y - 30, 90, (t - gone - i * .12) / .3)
def Xfive(d, F):
    a = F('five'); b = F('kill')
    def fn(fr, t): CT.kicker(fr, 'ACCUSED WITH THE QUEEN', W / 2, 90, t, 0); five(fr, t, max(0, a - .5), .16); text(fr, [('and a plot to ', 'serif', WH), ('kill the king', 'key', Y, (RED, 26, 5))], 104, W / 2, 940, t, b - .2)
    return Ex(d, fn, [(max(0, a - .5) + i * .16, 'card', 'paper_pin') for i in range(5)] + [(b - .2, 'plot', 'hit')], bgp('indict'), .22)
def Xmail(d, F):
    """every word travels from the Tower to Cromwell's desk"""
    a = F('sent')
    def fn(fr, t):
        CT.kicker(fr, 'EVERY WORD WAS PASSED ON', W / 2, 96, t, 0); put(fr, photo('ref_kingston', 300, 370, .1, '', cap='KINGSTON', src='THE TOWER'), 330, 520, ramp(t, 0, .25), -2); port(fr, 'cromwell_holbein', 1590, 520, 300, 370, ramp(t, .15, .25), 2, 'CROMWELL')
        for i in range(6):
            u = ramp(t, a + i * .22, .7)
            if 0 < u < 1: e = ease(u); x, y = lerp(540, 1370, e), 540 - 170 * math.sin(math.pi * e) + (i % 2) * 36; put(fr, sheet(210, 130, '', ['~2'], ('ltr', i % 2), (236, 222, 190)), x, y, 1, -10 + 20 * e, .8); cv2.circle(fr, (int(x), int(y)), 15, (36, 30, 170), -1, cv2.LINE_AA)
        text(fr, [("Her words, on ", 'serif', WH), ("his desk", 'key', Y, (Y, 26, 5))], 104, W / 2, 940, t, a + .5)
    return Ex(d, fn, [(0, 'one', 'paper_pin'), (.15, 'two', 'paper_pin')] + [(a + i * .22, 'letter', 'paper') for i in range(0, 6, 2)] + [(a + .5, 'text', 'tick_big')], bgp('letters_desk'), .24)
def Xd1(d, F):
    """date check 1: the charge says Westminster, she was in Greenwich"""
    a, b, c = F('Westminster'), F('she', 2), F('Greenwich')
    def f2(fr, t, f):
        x, y = f(WM)[0]; cross(fr, x, y, 46, (t - c - .1) / .3); mono(fr, 'OCTOBER 1533', 330, 250, 50, Y, ramp(t, max(.2, F('fifteen')), .3), 'c', 5); mono(fr, 'THE CHARGE SAYS', 330, 196, 34, WH, ramp(t, .1, .3), 'c', 3)
        AN.stamp(fr, t, c + .55, 'IMPOSSIBLE', .30, .80, 'red', -7)
    return Thames(d, 'DATE CHECK', [('WESTMINSTER', 'THE CHARGE', WM, max(.1, a - .1), 90, 200, RED), ('GREENWICH', 'WHERE SHE WAS', GW, max(.2, c - .1), -60, 190, GN)], None, f2, [(max(.2, F('fifteen')), 'date', 'type_short'), (c + .1, 'cross', 'marker'), (c + .55, 'stamp', 'stamp')])
def Xd2(d, F):

    def fn(fr, t):
        CT.kicker(fr, 'DATE CHECK', W / 2, 96, t, 0); put(fr, sheet(1000, 640, 'THE CHARGE SHEET', ['DATE AND PLACE', '~2', 'DATE AND PLACE', '~2', 'DATE AND PLACE', '~2'], 'cs'), W / 2, 560, ramp(t, 0, .25), -1)
        for i in range(3): cross(fr, 1330, 440 + i * 142, 36, (t - .15 - i * .35) / .3, w=12)
    return Ex(d, fn, [(0, 'paper', 'paper_pin')] + [(.15 + i * .35, 'cross', 'marker') for i in range(3)], bgp('empty_palace'), .28)
def Xthree(d, F):
    """twenty dates, about three quarters turn red"""
    a = F('three-quarters')
    def fn(fr, t):
        CT.kicker(fr, 'ERIC IVES, HISTORIAN', W / 2, 96, t, 0); n = int(round(15 * ramp(t, a - .5, .9)))
        for i in range(20): x, y = 510 + (i % 10) * 100, 330 + (i // 10) * 150; red = i < n; u = eback(ramp(t, .1 + i * .035, .2)); k = 40 * u; cv2.rectangle(fr, (int(x - k), int(y - k * 1.3)), (int(x + k), int(y + k * 1.3)), (RED if red else (206, 196, 172))[::-1], -1) if u > .05 else None; cross(fr, x, y, 22, 1, WH, 7) if red else None
        text(fr, [('About ', 'serif', WH), ('3 in 4', 'inter', Y), (" can't be true", 'serif', WH)], 130, W / 2, 800, t, a)
    return Ex(d, fn, [(.1, 'dates', 'counter', .7), (a - .5, 'red', 'counter', .9), (a + .4, 'land', 'hit')], 'grid')
def X26(d, F):
    """twenty-six seats in a half circle, and the chair above them"""
    a, b = F('Twenty-six'), F("judge's")
    def fn(fr, t):
        CT.kicker(fr, 'HER JURY', W / 2, 84, t, 0)
        for i in range(26): u = ramp(t, a + i * .035, .2); th = math.pi * (1 + (i + .5) / 26.); x, y = W / 2 + 760 * math.cos(th), 860 + 560 * math.sin(th); person(fr, x, y, 96 * max(.1, eback(u)), (205, 52, 46)) if u > 0 else None
        if t >= b: port(fr, 'norfolk_holbein', W / 2, 600, 250, 300, ramp(t, b, .25), 0, 'HER UNCLE: THE JUDGE')
        else: bign(fr, 26, W / 2, 720, 300, Y, ramp(t, a + .3, .3)); mono(fr, 'LORDS', W / 2, 800, 54, WH, ramp(t, a + .4, .3), 'c', 8)
        person(fr, W / 2, 930, 150, (236, 226, 206)); mono(fr, 'ANNE', W / 2, 1048, 36, Y, 1, 'c', 6)
    return Ex(d, fn, [(a, 'seats', 'counter', .9), (a + .3, 'number', 'hit')] + ([(b, 'judge', 'paper_pin')] if b < d else []), bgp('lords_curve'), .2)
def Xodds(d, F):
    a, b = F('ten'), F('lost')
    def fn(fr, t):
        CT.kicker(fr, 'THE BET ON GEORGE', W / 2, 120, t, 0); r = np.random.RandomState(2)
        for i in range(10): u = ramp(t, a + i * .05, .2); coin(fr, 520, 800 - i * 30 - 60 * (1 - eout(u)), 90) if u > 0 else None
        coin(fr, 1400, 800, 90) if t > a + .5 else None; mono(fr, 'GOES FREE', 520, 910, 48, WH, ramp(t, a, .3), 'c', 5); mono(fr, 'DIES', 1400, 910, 48, WH, ramp(t, a + .5, .3), 'c', 5); bign(fr, '10', 800, 640, 260, Y, ramp(t, a, .2)); bign(fr, ':', 985, 620, 200, WH, ramp(t, a + .3, .2)); bign(fr, '1', 1110, 640, 260, Y, ramp(t, a + .4, .2)); AN.stamp(fr, t, b, 'THEY LOST', .5, .77, 'red', -5)
    return Ex(d, fn, [(a, 'coins', 'coins'), (a + .5, 'coin', 'coins'), (b, 'stamp', 'stamp')], bgp('coins'), .22)
def coin(fr, x, y, r=34, c=(84, 176, 222)): cv2.ellipse(fr, (int(x), int(y)), (r, int(r * .42)), 0, 0, 360, tuple(int(v * .45) for v in c), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y - 10)), (r, int(r * .42)), 0, 0, 360, c, -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y - 10)), (int(r * .7), int(r * .28)), 0, 0, 360, tuple(int(v * .75) for v in c), 2, cv2.LINE_AA)
def Xfork(d, F):
    a, b, c = F('Fire'), F('blade'), F('Henry')
    def fn(fr, t):
        for i, (im, s_, t0, fx_) in enumerate((('two_shadows', 'FIRE', a, .12), ('sword_case', 'THE BLADE', b, .5))): u = ramp(t, max(0, t0 - .05), .25); put(fr, photo(bgp(im), 560, 420, .5, '', s_), 440 + i * 1040, 480, u, -2 + 4 * i)
        k = ramp(t, c - .3, .3); port(fr, 'henry_holbein', W / 2, 560, 330, 420, k, 0, 'HIS CHOICE')
    return Ex(d, fn, [(max(0, a - .05), 'fire', 'fire_on'), (max(0, b - .05), 'blade', 'sword'), (max(0, c - .3), 'henry', 'hit')], 'room')
def Xwrit(d, F):
    a = F('spared')
    def fn(fr, t):
        CT.kicker(fr, "THE KING'S ORDER, 18 MAY 1536", W / 2, 90, t, 0); put(fr, sheet(1000, 700, 'MOVED BY PITY', ['BURNING', 'BEHEADING', '~4'], 'writ'), W / 2, 570, ramp(t, 0, .25), -1); x0 = W / 2 - 430; u = eout(ramp(t, a, .4)); cv2.line(fr, (int(x0), 392), (int(x0 + 300 * u), 388), RED[::-1], 12, cv2.LINE_AA) if u > 0 else None
        mono(fr, 'RECREATED FROM THE RECORD', W - 120, H - 70, 24, (225, 230, 236), 1, 'r', 1)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a, 'strike', 'marker')], bgp('henry_sign'), .22)
CA, LO = (1.853, 50.955), (-.09, 51.508)
def Mcalais(d, F): (p, l), (q, m) = pin('Calais', CA, .05, (110, 90), 'yellow'), pin('London', LO, .3, (-120, -80), 'red'); return Map50(d, 'channel', [(0, .7, 51.2, 6.4, 4), (d, .85, 51.2, 4.4, 9)], {}, pins=[p, q], labels=[l, m, LS('ENGLAND', (-1.6, 52.1), .1, kind='country'), LS('FRANCE', (2.6, 50.1), .2, kind='country')], arrows=[dict(pts=[CA, (1.35, 51.12), (.6, 51.3), LO], t=min(.6, d * .3), d=max(.7, d * .5), col='red')])
def Xback(d, F):
    """count back from the execution: the call must have left before the verdict"""
    b, a = F('probably'), F('Calais'); X0 = lambda dy: 250 + (dy - 9) * 142
    def fn(fr, t):
        CT.kicker(fr, 'MAY 1536: COUNT IT BACK', W / 2, 100, t, 0); cv2.line(fr, (200, 600), (1760, 600), (170, 176, 186), 6, cv2.LINE_AA)
        for dy in range(9, 20): x = X0(dy); cv2.line(fr, (int(x), 584), (int(x), 616), (150, 156, 166), 4, cv2.LINE_AA); mono(fr, str(dy), x, 668, 40, WH, ramp(t, .02 * (dy - 9), .2), 'c', 1)
        for dy, s_, t0, c, y in ((15, 'GUILTY', .3, RED, 420), (18, 'THE SWORD IS READY', .6, Y, 300)): u = ramp(t, t0, .25); x = X0(dy); cv2.line(fr, (int(x), 600), (int(x), y + 30), c[::-1], 5, cv2.LINE_AA) if u > 0 else None; cv2.circle(fr, (int(x), 600), int(20 * eback(u)), c[::-1], -1, cv2.LINE_AA) if u > 0 else None; mono(fr, s_, min(x, W - 330), y, 46, c, u, 'c', 4)
        u = ease(ramp(t, max(.9, a), max(1., (b if b < d else d) - max(.9, a) - .2))); x1, x2 = X0(18), lerp(X0(18), X0(12.5), u); cv2.arrowedLine(fr, (int(x1), 770), (int(x2), 770), CY[::-1], 14, cv2.LINE_AA, tipLength=.05) if u > .03 else None; mono(fr, 'DAYS BY HORSE AND BOAT', (x1 + X0(12.5)) / 2, 850, 42, CY, ramp(t, max(.9, a) + .2, .3), 'c', 4); text(fr, [('Sent for ', 'serif', WH), ('before the verdict?', 'key', Y, (RED, 24, 5))], 104, W / 2, 985, t, min(b, d - .7))
    return Ex(d, fn, [(0, 'line', 'type_short'), (.3, 'guilty', 'hit'), (.6, 'sword', 'sword'), (max(.9, a), 'back', 'route', 1.4), (max(.9, a) + max(.5, (min(b, d) - max(.9, a)) * .55), 'mark:15 MAY', 'tick_big'), (min(b, d - .7), 'text', 'hit')], 'grid')
def Xwed(d, F):
    a = F('married') if 'married' in TXT['L108'] else .5
    def fn(fr, t):
        CT.kicker(fr, 'MAY 1536', W / 2, 110, t, 0); cv2.line(fr, (260, 560), (1660, 560), (170, 176, 186), 6, cv2.LINE_AA)
        for dy, s_, t0, c, y in ((19, 'ANNE DIES', .05, RED, 380), (20, 'ENGAGED TO JANE', .3, Y, 760), (30, 'MARRIED', max(.55, a), Y, 380)): x = 260 + 1400 * (dy - 18.) / 13; u = ramp(t, t0, .25); up = y < 560; cv2.circle(fr, (int(x), 560), int(26 * eback(u)), c[::-1], -1, cv2.LINE_AA) if u > 0 else None; bign(fr, dy, x, y + (0 if up else 60), 130, c, u); mono(fr, s_, x, y + (56 if up else 120), 44, WH, u, 'c', 4)
    return Ex(d, fn, [(.05, 'one', 'hit'), (.3, 'two', 'pop'), (max(.55, a), 'bell', 'bell')], bgp('jane_ring'), .26)
CASE = ((('HE SAID HE PLANNED IT', 'CHAPUYS'), ('THE MUSICIAN: HIS HOUSE', 'MARK SMEATON'), ('THE GOSSIP: HIS DESK', 'KINGSTON')), (("THE KING'S AUTHORITY", 'CHAPUYS'), ("THE SWORDSMAN", 'SENT FOR ABROAD'), ("THE UNCLE AS JUDGE", 'CHOSEN BY WHOM?')))
def board(n0, n1, times):
    """the evidence board: Cromwell on the left, Henry on the right; it fills up as the case is made"""
    def mk(d, F):
        ts = [F(*w_(w)) if not isinstance(w, float) else w for w in times]
        def fn(fr, t):
            CT.kicker(fr, 'THE CASE', W / 2, 70, t, 0); port(fr, 'cromwell_holbein', 330, 400, 250, 300, 1, -2, 'CROMWELL'); port(fr, 'henry_holbein', 1590, 400, 250, 300, 1, 2, 'HENRY VIII'); k = 0
            for s_, n in ((0, n0), (1, n1)):
                for i in range(n):
                    new = (s_ == 0 and i >= n - len(ts)) if n1 == 0 else (s_ == 1 and i >= n - len(ts)); t0 = ts[i - n + len(ts)] if new else -1; u = ramp(t, t0, .25) if new else 1.; a, b = CASE[s_][i]; x = 720 if s_ == 0 else 1200; y = 290 + i * 230
                    if u > 0: thread(fr, (470, 400) if s_ == 0 else (1450, 400), (x - 200 if s_ == 0 else x + 200, y), u, RED, 4, 10); put(fr, sheet(430, 170, '', [], ('cb', s_, i), (232, 220, 194)), x, y, u, (-1.5, 1.2, -1)[i]); sz = 34 if len(a) < 20 else 28; q = eout(u); mono(fr, a, x, y + 2, sz, INK, q, 'c', 0); mono(fr, b, x, y + 48, 26, DRED, q, 'c', 0)
        return Ex(d, fn, [(0, 'board', 'paper_pin')] + [(t0, 'evidence', 'string') for t0 in ts], bgp('two_chairs'), .3)
    return mk
def Xtwo(d, F):
    a = F('trial') if 'trial' in TXT['L116'] else .4
    def fn(fr, t): CT.kicker(fr, 'THOMAS CROMWELL, 1540', W / 2, 96, t, 0); put(fr, sheet(860, 560, 'TREASON', ['TRIAL:', '~4'], 'tr2'), W / 2, 540, ramp(t, 0, .25), -1.5); AN.stamp(fr, t, max(.35, a - .2), 'NONE', .55, .48, 'red', -9)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (max(.35, a - .2), 'stamp', 'stamp')], bgp('crom_fall'), .24)
def Xindex(d, F):
    """the verdict: three bars, then the ladder beside earlier videos"""
    a = F('twenty-eight') - .1; R_ = [('TRUST', 10, F('trust') - .1), ('DAMAGE', 8, F('damage') - .1), ('COLDNESS', 10, F('coldness') - .1)]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX: HENRY VIII', W / 2, 80, t, 0)
        for j, (s, v, t0) in enumerate(R_):
            y = 230 + j * 130; u = ramp(t, t0, .5); mono(fr, s, 180, y + 16, 48, WH, ramp(t, .3 + j * .12, .2), 'l', 3)
            for i in range(10): q = clamp(u * 10 - i) if i < v else 0; c = lerp3((52, 50, 50), lerp3((255, 196, 40), (235, 40, 45), i / 9.), q); cv2.rectangle(fr, (640 + i * 96, y - 34), (640 + i * 96 + 82, y + 34), c[::-1], -1)
            bign(fr, int(round(v * eout(u))), 1720, y + 36, 100, Y, 1) if u > 0 else None
        for j, (s, v, t0) in enumerate((('CHARLES VII', 28, a + .9), ('HENRY VIII', 28, a), ('ALDRICH AMES', 29, a + 1.2))):
            x = 420 + j * 540; u = ramp(t, t0, .3); hot = j == 1
            if u > 0: h = 40 + (v - 24) * 34 * eout(u); cv2.rectangle(fr, (x - 170, int(880 - h)), (x + 170, 880), (RED if hot else (96, 104, 118))[::-1], -1); bign(fr, v, x, int(880 - h - 22), 150 if hot else 96, Y if hot else WH, u); mono(fr, s, x, 932, 40, Y if hot else WH, u, 'c', 3); mono(fr, 'THIS EPISODE: OUT OF 30' if hot else 'EARLIER EPISODE', x, 980, 28, (190, 196, 204), u, 'c', 3)
    return Ex(d, fn, [(.3, 'names', 'type_short')] + [(t0, 'bar', 'counter', .5) for _, _, t0 in R_] + [(a, 'score', 'boom'), (a + .9, 'charles', 'pop'), (a + 1.2, 'ames', 'pop')])
def subside(fr, t, F, x): subbtn(fr, t, F, x)
def Mfr(d, F): (p, l), (q, m) = pin('Paris', (2.35, 48.86), .05, (110, 70), 'yellow'), pin('London', LO, .35, (-120, -80), 'red'); return Map50(d, 'channel', [(0, .9, 50.3, 9.6, 4), (d, .6, 50.6, 7.4, 9)], {}, pins=[p, q], labels=[l, m, LS('ENGLAND', (-1.6, 52.0), .1, kind='country'), LS('FRANCE', (.6, 48.6), .1, kind='country')], arrows=[dict(pts=[(2.35, 48.86), (1.7, 50.7), (1.2, 51.15), LO], t=.35, d=max(.6, d - .8), col='yellow')])
def Mrome(d, F): (p, l), (q, m) = pin('London', LO, .05, (-110, -80), 'red'), pin('Rome', (12.48, 41.9), max(.6, d * .5), (110, 70), 'yellow'); return Map50(d, 'europe', [(0, 5., 47.4, 24, 4), (d, 6.2, 46.8, 21, 9)], {}, pins=[p, q], labels=[l, m, LS('ENGLAND', (-2.4, 53.2), .1, kind='country'), LS('FRANCE', (1.6, 46.6), .15, kind='country'), LS('ITALY', (11.2, 44.2), .4, kind='country')], arrows=[dict(pts=[LO, (3, 49), (8, 45.6), (12.3, 42.1)], t=.2, d=max(.7, d - .7), col='yellow')])
AIC, AIP = 'AI PICTURE: NO SURE PORTRAIT SURVIVES', 'AI PICTURE'
WC = 'WIKIMEDIA COMMONS'
AV = lambda who, sub, im='ref_anne': CHP(im, who, sub + '. AI VOICE')
SAY = lambda *q: (lambda F: Say(list(q), None, '', F, 99))
TG_ = lambda y, s, w, c='yellow': (lambda F: Tg(max(.1, F(*w_(w))), s, .05, y, c))
TG0_ = lambda s, y: (lambda F: Tg(.5, s, .05, y))
BKn = lambda w, a, kw, sz: (lambda F: bigk(max(.02, F(*w)), a, kw, .88, sz))
SC = {
 'L001': [(0, FA('L001', L, [('queen', 1, 'IN UNDER 3 WEEKS', 'a queen of England', Y)])), ('went', FA('L001', RT, [('royal', 1, 'FROM', 'the royal box', Y), ('executioner', 1, 'TO', 'the executioner', RED)], 'red', punch=('executioner',))), (6.80, M_('sword_case', st=.05, sfx='sword'))],
 'L002': [(0, M_('tower_wide', PLC('Tower of London', 'London, England'), TG0_('MAY 1536', .84), sfx='waves')), ('Queen', M_('neck_window', st=.05, sfx='hush'))],
 'L003': [(0, P_('a_neck', SAY((0, 'I heard say the executioner was ', 'very good,'), ('and', 'and I have ', 'a little neck.')), AV('ANNE BOLEYN', 'QUEEN OF ENGLAND'), focus=(.55, .4), sfx='hush'))],
 'L004': [(0, M_('thrones_sun', PLC('Greenwich', 'On the Thames, near London'), BK('beside', 'Beside ', 'the king'), sfx='flag')), ('tournament', D_('thrones_sun', .5, .62, 1.9, TG('tournament', '1 MAY 1536'), sfx='f_neigh'))],
 'L005': [(0, CARD('henry_holbein', .35, 'KING OF ENGLAND', '', 'Henry VIII', [('Pope', 'BROKE WITH THE POPE IN ROME')], 'HANS HOLBEIN, ' + WC, cy=.1)), ('split', P_('christendom', BK('split', 'He split ', 'his own country'), sfx='paper')), ('marry', M_('henry_stare', BK('marry', 'To marry ', 'her'), sfx='hush'))],
 'L006': [(0, FA('L006', L, [('thousand', 1, 'HE TORE UP', '1,000 years', Y)])), ('So', FA('L006', RT, [('who', 1, 'SO WHO DECIDED', 'she had to die?', RED)], 'red', PRL(0, 'who'), [('who', 'motif:pearl', 'pearl')], ('who',))), ('had', Xq)],
 'L007': [('French', 'CONT'), ('French', Mfr), ('clever', CARD('anne_hever', .1, 'BACK FROM FRANCE', '', 'Anne Boleyn', [(.5, "A DIPLOMAT'S DAUGHTER"), ('hard', 'CLEVER. STYLISH. PROUD.')], 'HEVER CASTLE, ' + WC, cy=.1))],
 'L008': [(0, P_('catherine', sfx='steps_soft')), ('Catherine', CARD('catherine_horenbout', .1, "HENRY'S WIFE", 'Catherine ', 'of Aragon', [(.7, 'QUEEN FROM SPAIN')], 'LUCAS HORENBOUT, ' + WC, side=1, cy=.1)), ('What', P_('cradles', sfx='f_wind', mv='crane_up')), ('twenty', D_('cradles', .28, .72, 1.75, BK('living', 'No living ', 'son'), sfx='hush'))],
 'L009': [(0, P_('letter_back', BK('mistress', 'He wanted ', 'a mistress'), sfx='paper')), ('She', M_('a_no', BK('said', 'She said ', 'no', off=.15), sfx='hush'))],
 'L010': [(0, M_('t_crown', BK('crown', 'He promised ', 'the crown'), st=1.6, z=1.2, cx=.5, cy=.45, sfx='glow')), ('asked', Mrome), ('marriage', P_('riders_rome', PLC('Rome', 'Italy, the home of the Pope'), sfx='horse', mv='truck_right')), ("wouldn't", P_('pope_desk', BK("wouldn't", 'The Pope: ', 'no', off=.2), sfx='paper'))],
 'L011': [(0, FA('L011', L, [('stopped', 1, 'MOST KINGS', 'would stop', Y)])), ('Henry', FA('L011', RT, [('Pope', 1, 'HENRY DECIDED', 'the Pope must go', RED)], 'red', punch=('Pope',))), ('thing', M_('key_bend', st=.4, sfx='knife'))],
 'L012': [(0, P_('henry_head', PLC('England', 'The new Church of England'), BK('head', 'Head of ', 'the Church'), sfx='walla')), ('took', Kstat('He took ', 'their power', bg=bgp('abbey_ruin'), dim=.22)), ('and', P_('abbey_ruin', BK('land', 'Then he took ', 'their land'), sfx='fire_on', mv='truck_right'))],
 'L013': [(0, P_('more_candle', sfx='blow')), ('One', CARD('more_holbein', .35, "HENRY'S OLD FRIEND", 'Thomas ', 'More', [('own', 'HE HAD BEEN LORD CHANCELLOR'), ('friend', 'BEHEADED IN JULY 1535')], 'HANS HOLBEIN, ' + WC, col=RED, cy=.1))],
 'L014': [(0, M_('crowning', PLC('Westminster Abbey', 'London, England'), TG_(.84, '1 JUNE 1533', 'Anne'), sfx='bell')), ('She', M_('a_belly', sfx='hush')), ('everyone', Kstat('Everyone promised ', 'a boy', bg=bgp('crowning'), dim=.24))],
 'L015': [(0, P_('banner_down', BK('girl', "It's ", 'a girl'), sfx='flag'))],
 'L016': [(0, P_('pearl_hand', BK('Elizabeth', "Anne's daughter: ", 'Elizabeth'), sfx='pearl', focus=(.45, .5)))],
 'L017': [(0, D_('henry_window', .62, .4, 1.8, sfx='hush')), ('for', Kstat('Rome, for a son. ', 'He got a girl.', bg=bgp('henry_window'), dim=.22, size=120))],
 'L018': [('everything', 'CONT'), ('everything', Xjan), ('Henry', M_('horse_fall', PLC('Greenwich', 'On the Thames, near London'), st=.05, sfx='f_neigh'))],
 'L019': [(0, P_('funeral', PLC('Peterborough', 'England, 29 January 1536'), sfx='bell', mv='truck_left')), ('Anne', P_('closed_door', BK('lost', 'The same day: ', 'a lost baby'), sfx='door')), ('It', D_('closed_door', .72, .5, 1.8, sfx='hush'))],
 'L020': [(0, CARD('chapuys', .3, "THE EMPEROR'S AMBASSADOR", 'Eustace ', 'Chapuys', [('secret', 'HIS LETTERS TELL US MUCH OF THIS')], 'UNKNOWN ARTIST, ' + WC, cy=.1)), ('Henry', P_('whisper', BK('confidence', 'In ', 'confidence'), sfx='hush')), ("he'd", P_('chapuys_write', sfx='quill')), ('marriage', Kstat('Tricked by ', 'witchcraft?', bg=bgp('whisper'), dim=.22))],
 'L021': [(0, FA('L021', L, [('same', 1, 'THE REPORT IS DATED', 'the same day', Y)])), ('If', P_('pearl_roll', sfx='pearl', focus=(.7, .55))), ('already', FA('L021', RT, [('already', 1, 'WAS HE ALREADY', 'looking for a way out?', RED)], 'red', PRL(1, 'out'), [('out', 'motif:pearl', 'pearl')]))],
 'L022': [(0, P_('henry_jane', BK('eye', 'His eye had ', 'moved on'), sfx='steps_soft')), ('ladies', M_('jane_mirror', sfx='glass_soft')), ('Her', CARD('jane_holbein', .45, "ANNE'S OWN LADY", 'Jane ', 'Seymour', [(1.0, 'SHE SERVED THE QUEEN')], 'HANS HOLBEIN, ' + WC, side=1, cy=.08))],
 'L023': [(0, M_('crom_enter', sfx='door')), ('Thomas', CARD('cromwell_holbein', .1, 'ANOTHER ENEMY', 'Thomas ', 'Cromwell', [('chief', "THE KING'S CHIEF MINISTER"), ('got', 'HE GETS THINGS DONE')], 'HANS HOLBEIN, ' + WC, cy=.1))],
 'L024': [(0, P_('chess_face', BK('allies', 'Once ', 'allies'), sfx='chess')), ('fighting', D_('chess_face', .62, .62, 1.8, BK('money', 'Money and ', 'power'), sfx='coins'))],
 'L025': [(0, M_('a_angry', st=1.8, sfx='drum')), ('head', Kstat('His head off ', 'his shoulders', bg=bgp('a_angry'), dim=.2, kick='WHAT SHE TOLD HIM')), ('that', M_('crom_smile', TG('story', 'CROMWELL TOLD IT HIMSELF'), st=.05, sfx='hush'))],
 'L026': [(0, FA('L026', L, [('threaten', 1, "YOU DON'T THREATEN", 'Thomas Cromwell', RED)], 'red')), ('then', FA('L026', RT, [('leave', 1, 'AND THEN', 'leave him in his job', Y)], 'red', PIC('candle_lit', 'leave'), [('leave', 'photo', 'paper_pin')], ('job',)))],
 'L027': [(0, P_('charge_empty', sfx='paper')), ("he'd", Xneed)],
 'L028': [('government', 'CONT'), ('government', P_('commission', BK('special', 'A special ', 'court'), sfx='stamp')), ('treason', Xcourt)],
 'L029': [(0, M_('smeaton_door', PLC("Cromwell's house", 'London, England'), sfx='steps')), ('young', M_('smeaton_door', st=1.3, z=1.7, cx=.24, cy=.55, sfx='door')), ('Mark', CARD('ref_smeaton', .1, 'COURT MUSICIAN', 'Mark ', 'Smeaton', [(.6, 'YOUNG. POOR. NO TITLE.')], AIC, cy=.05)), ('thought', P_('sm_hope', BK('play', 'He came ', 'to play'), sfx='lute'))],
 'L030': [(0, P_('lute_floor', BK('day', 'About ', 'a day'), sfx='lute_snap')), ('One', P_('rope', TG('later', 'UNPROVEN STORY', 'red', .1), sfx='rope', mv='truck_left')), ('may', Kstat('It may ', 'not be true', bg=bgp('rope'), dim=.24))],
 'L031': [(0, M_('sm_break', st=.05, sfx='hush')), ("he'd", Kstat("He said he'd slept ", 'with the queen', bg=bgp('sm_break'), dim=.22, size=130))],
 'L032': [(0, FA('L032', L, [('frightened', 1, 'ONE', 'frightened musician', Y)])), ('That', FA('L032', RT, [('only', 1, 'THE ONLY', 'confession', RED)], 'red', PIC('plates_five', 'confession'), [('confession', 'photo', 'paper_pin')]))],
 'L033': [(0, M_('joust_wide', TG('May', 'MAY DAY, 1 MAY 1536'), st=.05, sfx='gallop')), ('Henry', P_('royal_box', PLC('Greenwich', 'The palace on the Thames, England'), sfx='cheer', mv='dolly_in')), ('jousting', M_('t_handkerchief', st=1.0, sfx='flag'))],
 'L034': [(0, P_('throne_empty', sfx='steps_run')), ('left', Kstat('He left ', 'without a word', bg=bgp('throne_empty'), dim=.24)), ('rode', Xride), ('knew', D_('royal_box', .28, .55, 1.8, sfx='walla'))],
 'L035': [(0, P_('one_dot', sfx='f_wind', mv='dolly_out'))],
 'L036': [(0, CARD('ai_norris', .45, 'ONE OF HIS OLDEST FRIENDS', 'Henry ', 'Norris', [('Norris', 'HE RUNS THE PRIVATE ROOMS')], AIC, cy=.1)), ('The', D_('norris_stop', .42, .32, 1.75, sfx='horse')), ('sleeping', Kstat('Are you sleeping ', 'with the queen?', bg=bgp('two_riders'), dim=.26, size=130, kick='WHAT HENRY ASKED HIM'))],
 'L037': [(0, P_('norris_stop', TG('account', 'BY ONE ACCOUNT'), BK('pardon', 'A pardon, ', 'if he confessed'), sfx='horse')), (('Norris', 2), Kstat('He swore ', 'she was innocent', bg=bgp('norris_stop'), dim=.22, size=130))],
 'L038': [(0, P_('norris_gate', PLC('Tower of London', 'London, England'), sfx='gate'))],
 'L039': [('they', 'CONT'), ('they', M_('a_arrest', st=1.4, sfx='door')), ('Her', CARD('norfolk_holbein', .1, "ANNE'S OWN UNCLE", 'The Duke ', 'of Norfolk', [], 'HANS HOLBEIN, ' + WC, col=RED, cy=.08))],
 'L040': [(0, FA('L040', L, [('helped', 1, 'HE HELPED PUT HER', 'on the throne', Y)])), ('Now', P_('norfolk_door', sfx='steps')), ('take', FA('L040', RT, [('off', 1, 'NOW HE COMES TO', 'take her off it', RED)], 'red', PRL(3, 'off'), [('off', 'motif:pearl', 'pearl')]))],
 'L041': [(0, lambda d, F: LongShot(d, F))],
 'L042': [('charge', 'CONT'), ('charge', CARD('ref_kingston', 'Sir', 'CONSTABLE OF THE TOWER', 'Sir William ', 'Kingston', [('He', 'HE HOLDS THE KEYS')], AIC, cy=.05)), ('wrote', M_('kingston_write', BK('everything', 'He wrote down almost ', 'everything'), st=2.0, sfx='quill'))],
 'L043': [(0, P_('ink_glow', sfx='quill')), ('She', D_('candle_mid', .76, .38, 2.0, sfx='hush'))],
 'L044': [(0, P_('a_dungeon', SAY((0, 'Mr. Kingston, ', ''), ('shall', 'shall I go into ', 'a dungeon?')), AV('ANNE', 'TO KINGSTON, 1536'), focus=(.5, .4), sfx='hush'))],
 'L045': [(0, P_('royal_room', sfx='fire_on')), ('before', M_('crowning', st=1.6, z=1.35, cx=.5, cy=.55, sfx='bell'))],
 'L046': [(0, P_('a_kneel', SAY((0, 'It is ', 'too good for me.'), ('Jesu', '', 'Jesu have mercy on me.')), AV('ANNE', 'TO KINGSTON, 1536'), mv='truck_left', focus=(.6, .45), sfx='hush'))],
 'L047': [(0, P_('shake_back', sfx='rustle')), ('And', D_('shake_back', .5, .42, 1.75, sfx='hush'))],
 'L048': [(0, D_('candle_mid', .78, .36, 1.7, Snd(2.6, 'heart', 'heartbeat'), sfx='hush'))],
 'L049': [(0, D_('a_justice2', .5, .5, 1.0, SAY((0, 'Mr. Kingston, ', ''), ('shall', 'shall I die ', 'without justice?')), AV('ANNE', 'TO KINGSTON, 1536'), sfx='hush'))],
 'L050': [(0, P_('k_answer', SAY((0, 'The poorest subject the King hath, ', ''), (('hath', 2), '', 'hath justice.')), AV('KINGSTON', 'HIS OWN LETTERS, 1536', 'ref_kingston'), mv='truck_right', focus=(.55, .4), sfx='hush'))],
 'L051': [(0, P_('k_floor', sfx='hush'))],
 'L052': [(0, P_('women_sew', BK('talked', 'And she ', 'talked'), sfx='rustle')), ('Alone', M_('a_pace', st=.8, sfx='steps_soft')), ('jokes', Kstat('Old jokes. ', 'Flirtations.', bg=bgp('women_sew'), dim=.24)), ('guess', D_('women_sew', .3, .36, 2.0, BK('they', 'What did they ', 'have on her?', off=-.6), sfx='hush'))],
 'L053': [(0, D_('windowseat', .27, .42, 1.95, BK('joke', 'Only ', 'a joke'), sfx='hush')), ('Henry', D_('windowseat', .87, .45, 2.0, BK('few', 'Somebody ', 'was listening'), sfx='hush'))],
 'L054': [(0, P_('a_tease', SAY((0, 'You look for ', "dead men's shoes.")), AV('ANNE', 'TO HENRY NORRIS'), focus=(.6, .4), sfx='hush')), (('For', 2), D_('a_tease', .60, .335, 1.75, SAY((0, 'For if aught came to the King ', 'but good,'), ('you', 'you would look ', 'to have me.')), AV('ANNE', 'TO HENRY NORRIS'), sfx='hush'))],
 'L055': [(0, P_('letters_desk', sfx='paper')), ('imagining', Kstat("Imagining the king's death: ", 'treason', bg=bgp('letters_desk'), dim=.22, size=118, hit='boom')), ('And', Xmail)],
 'L056': [(0, FA('L056', L, [('explaining', 1, 'SHE THOUGHT SHE WAS', 'explaining', Y)])), (('She', 2), M_('a_pace', st=2.1, z=1.55, cx=.55, cy=.42, sfx='steps_soft')), ('writing', P_('thread_noose', BK('against', 'The case ', 'against herself'), sfx='string', focus=(.65, .5)))],
 'L057': [(0, P_('finger_date', sfx='paper', focus=(.45, .5))), ('calendar', Kstat('The ', 'calendar', bg=bgp('calendar_wheel'), dim=.3, size=190))],
 'L058': [('five', 'CONT'), ('five', P_('five_cells', BK('locked', 'Five men ', 'locked up'), sfx='gate')), ('One', M_('george', sfx='steps_run')), ('brother', CARD('ai_george', 'George', "ANNE'S BROTHER", 'George ', 'Boleyn', [], AIC, cy=.1))],
 'L059': [(0, P_('indict', sfx='paper')), ("she'd", Xfive)],
 'L060': [(0, Cnt('THE CHARGE SHEET', 20, 'DATES AND PLACES', 'twenty', pre='~', bg=bgp('finger_date'), dim=.24, dc=.8))],
 'L061': [(0, P_('magnifier', BK('check', "Let's ", 'check'), sfx='slide', focus=(.5, .5)))],
 'L062': [(0, D_('finger_date', .42, .5, 1.7, sfx='rustle')), ('fifteen', Xd1), ('still', P_('a_bed', BK('recovering', 'Still ', 'recovering'), sfx='hush', focus=(.6, .45))), ("Elizabeth's", P_('greenwich', PLC('Greenwich', 'The palace on the Thames, England'), sfx='waves'))],
 'L063': [(0, P_('empty_palace', sfx='f_wind')), ('whole', M_('ballroom', BK('somewhere', 'The court was ', 'elsewhere', off=-.2), st=1.6, z=1.3, cx=.45, cy=.55, sfx='walla')), ('And', Xd2)],
 'L064': [(0, Xthree)],
 'L065': [(0, FA('L065', L, [('kill', 1, 'ABOUT TO', 'kill a queen', Y)])), ('they', Kstat("They didn't ", 'even bother', bg=bgp('red_column'), dim=.24)), ('get', FA('L065', RT, [('lies', 1, "THEY DIDN'T EVEN GET", 'the lies right', RED)], 'red', PRL(4, 'lies'), [('lies', 'motif:pearl', 'pearl')], ('lies',)))],
 'L066': [(0, FA('L066', L, [('planned', 1, 'SOMEBODY', 'planned this', Y), ])), ('gave', M_('crom_smile', BK('order', 'Who gave ', 'the order?', off=-.2), st=.05, z=1.35, cx=.5, cy=.35, sfx='hush')), ('Subscribe', FA('L066', RT, [], 'warm', subside, [('subscribe', 'subscribe', 'pop')])), ('find', FA('L066', L, [('same', 1, 'WAS IT', 'the same man?', RED)], 'red', PIC('ink_close', 'find'), [('find', 'photo', 'paper_pin')]))],
 'L067': [('Archbishop', 'CONT'), ('Archbishop', CARD('ai_cranmer', .1, 'ARCHBISHOP OF CANTERBURY', 'Thomas ', 'Cranmer', [('owed', "HE OWES THE BOLEYNS EVERYTHING")], AIP, cy=.05)), ('He', P_('cranmer', TG('amazed', 'HIS LETTER TO HENRY, 3 MAY'), BK('amazed', 'He was ', 'amazed', off=-.5), sfx='quill')), ('must', Kstat('But the king must have ', 'a good reason', bg=bgp('cranmer'), dim=.22, size=118))],
 'L068': [(0, P_('four_backs', PLC('Westminster Hall', 'London, England'), TG_(.84, '12 MAY 1536', 'twelfth'), sfx='walla')), ('Smeaton', M_('sm_break', BK('pleaded', 'Smeaton: ', 'guilty', off=.25), st=1.7, z=1.3, cx=.48, cy=.42, sfx='hush')), ('others', D_('four_backs', .62, .42, 1.6, BK("they'd", 'The others: ', 'not guilty'), sfx='walla')), ('All', D_('axe_turn', .36, .30, 1.7, BK('condemned', 'All four ', 'condemned'), sfx='swordring'))],
 'L069': [(0, FA('L069', L, [('formality', 1, 'HER TRIAL WAS NOW', 'a formality', Y)])), ('How', P_('pawns_fall', sfx='chess')), ('and', Kstat('How could she be ', 'innocent?', bg=bgp('pawns_fall'), dim=.24))],
 'L070': [(0, M_('hall_above', PLC('The great hall', 'Tower of London, England'), TG_(.84, '15 MAY 1536', 'fifteenth'), sfx='walla')), ('Around', Cnt('PEOPLE WATCHING', 2000, 'IN ONE HALL', 'two', pre='~', bg=bgp('hall_above'), dim=.2, dc=.8))],
 'L071': [(0, X26), ('same', P_('lords_curve', BK('arrested', 'The man who ', 'arrested her'), sfx='walla'))],
 'L072': [(0, M_('a_deny', BK('denied', 'She ', 'denied it all'), sfx='hush')), ('and', P_('crowd_lean', sfx='walla')), ('answer', Kstat('An answer for ', 'every charge', bg=bgp('crowd_lean'), dim=.24))],
 'L073': [(0, P_('lord_stands', sfx='hush')), ('Guilty', D_('seats_red', .16, .55, 1.7, BK('Guilty', '', 'Guilty.', off=.0, sz=190), sfx='drum')), (('Guilty', 2), D_('seats_red', .42, .5, 1.5, BKn(('Guilty', 2), '', 'Guilty.', 190), sfx='drum')), (('Guilty', 3), D_('seats_red', .5, .5, 1.02, BKn(('Guilty', 3), '', 'Guilty.', 230), sfx='drum'))],
 'L074': [(0, FA('L074', L, [('Twenty-six', 1, 'GUILTY', '26 times', RED)], 'red')), ('one', FA('L074', RT, [('one', 1, 'ONE OF THEM', 'nearly married her', Y)])), ('married', P_('young_hands', sfx='hush', focus=(.5, .5)))],
 'L075': [(0, CARD('ai_percy', .3, 'SHE NEARLY MARRIED HIM', 'Henry ', 'Percy', [(.6, 'EARL OF NORTHUMBERLAND')], 'AI PICTURE: HIS SEAT', cy=.5)), ('Then', D_('glove_seat', .55, .60, 1.35, BK('ill', 'Suddenly ', 'taken ill'), sfx='rustle'))],
 'L076': [(0, M_('uncle_sentence', sfx='paper')), ('fire', D_('two_shadows', .28, .55, 1.7, BK('fire', 'By ', 'fire', off=.0), sfx='fire_on')), ('blade', D_('two_shadows', .76, .5, 1.7, BK('blade', 'Or by ', 'the blade', off=.0), sfx='sword'))],
 'L077': [(0, P_('george_trial', CHP('ai_george', 'GEORGE BOLEYN', 'HER BROTHER'), sfx='walla')), ('People', P_('coins', sfx='coins')), ('ten', Xodds)],
 'L078': [(0, Xfork)],
 'L079': [('enjoying', 'CONT'), ('enjoying', M_('night_barge', PLC('The Thames', 'London, England'), z=1.4, cx=.45, cy=.4, st=1.4, sfx='waves')), ('ambassador', D_('chapuys_write', .47, .78, 2.2, CHP('chapuys', 'CHAPUYS', 'THE AMBASSADOR'), sfx='quill')), ('river', P_('henry_laugh', BK('music', 'Music and ', 'ladies'), sfx='cheer'))],
 'L080': [(0, P_('antlers', sfx='fire_on')), ('look', Kstat('He looked so ', 'cheerful', bg=bgp('antlers'), dim=.24))],
 'L081': [(0, P_('hats', TG(.2, '17 MAY 1536'), sfx='f_wind')), ('executed', M_('tower_hill', PLC('Tower Hill', 'Outside the Tower, London'), sfx='drum')), ('Her', D_('hats', .3, .62, 1.9, BK('first', 'Her brother ', 'first'), sfx='bell'))],
 'L082': [(0, P_('lute_rain', BK('last', 'One last ', 'chance'), sfx='rain_on')), ('This', D_('lute_rain', .42, .5, 1.8, TG('reported', 'AS REPORTED AT THE TIME'), sfx='hush'))],
 'L083': [(0, P_('sm_scaffold', SAY((0, 'Masters, ', 'I pray you all pray for me,'), (3.95, 'for I have ', 'deserved the death.')), AV('MARK SMEATON', 'HIS REPORTED LAST WORDS', 'ref_smeaton'), mv='dolly_out', focus=(.5, .4), sfx='hush'))],
 'L084': [(0, M_('a_glass', sfx='glass_soft')), ("Hasn't", Kstat("Hasn't he ", 'cleared my name?', bg=bgp('a_glass'), dim=.24, size=130, kick='WHAT SHE ASKED'))],
 'L085': [(0, P_('ring_off', sfx='pearl', focus=(.55, .6))), ('marriage', Kstat('The marriage: ', 'never valid', bg=bgp('ring_off'), dim=.24))],
 'L086': [(0, FA('L086', L, [('never', 1, 'IF SHE WAS', 'never his wife', Y)])), ('how', FA('L086', RT, [('cheated', 1, 'HOW COULD SHE', 'cheat on him?', RED)], 'warm', PRL(6, 'cheated'), [('cheated', 'motif:pearl', 'pearl')], ('cheated',)))],
 'L087': [(0, P_('courtiers_floor', sfx='walla')), ("there's", Kstat('No record of ', 'a protest', bg=bgp('courtiers_floor'), dim=.3, hit='hush'))],
 'L088': [(0, M_('henry_sign', BK('gift', "The king's ", 'gift', off=-.1), sfx='quill')), ('moved', Xwrit)],
 'L089': [(0, M_('swordsman_wait', BK('sword', 'By ', 'the sword'), sfx='sword')), ('A', M_('swordsman_road', TG('swordsman', 'THE SWORDSMAN: NAME NOT CERTAIN'), sfx='horse')), ('across', P_('ship_channel', PLC('The English Channel', 'Between France and England'), sfx='waves', mv='truck_right')), ('Most', Mcalais)],
 'L090': [(0, D_('calendar_wheel', .5, .5, 1.5, sfx='tick_big')), ('Calais', Xback), ('before', M_('swordsman_wait', st=2.4, z=1.5, cx=.6, cy=.6, sfx='sword'))],
 'L091': [(0, FA('L091', L, [('first', 1, 'FIRST', 'the death', RED)], 'red')), ('The', FA('L091', RT, [('verdict', 1, 'THEN', 'the verdict', Y)], 'red', punch=('catch',)))],
 'L092': [(0, Kstat('She had ', 'two days', bg=bgp('door_dawn'), dim=.24)), ('to', P_('door_dawn', sfx='door')), ('say', D_('door_dawn', .62, .45, 1.7, sfx='hush'))],
 'L093': [('They', 'CONT'), ('They', M_('a_wait', BK('wait', 'Wait ', 'another day'), sfx='hush'))],
 'L094': [(0, P_('sacrament', BK('sworn', 'She had ', 'sworn it'), sfx='bell')), ('twice', D_('sacrament', .6, .45, 1.8, BK('twice', '', 'Twice.', off=.0), sfx='hush')), ("she'd", Kstat('Never once ', 'unfaithful', bg=bgp('sacrament'), dim=.24, kick='WHAT SHE SWORE'))],
 'L095': [(0, FA('L095', L, [('hell', 1, 'A LIE THERE MEANT', 'hell', RED)], 'cold', PIC('silver_plate', 'meant'), [('meant', 'photo', 'paper_pin')])), ('I', FA('L095', RT, [], 'cold'))],
 'L096': [(0, M_('walk_out', PLC('Inside the Tower', 'London, 19 May 1536'), sfx='steps_soft')), ('in', M_('walk_out', st=1.2, z=1.9, cx=.50, cy=.62, sfx='hush')), ('About', P_('crowd_green', BK('thousand', 'About ', '1,000 people'), sfx='walla', mv='truck_right'))],
 'L097': [(0, P_('a_speech_wide', SAY((0, 'Good Christian people, ... ', ''), ('I', 'I am come hither ', 'to accuse no man.')), AV('ANNE', "HALL'S CHRONICLE, SHORTENED"), mv='crane_up', focus=(.62, .4), sfx='hush'))],
 'L098': [(0, Kstat('She could have ', 'cursed him', bg=bgp('crowd_green'), dim=.26)), ('But', P_('child_pearl', BK('two', 'Elizabeth: ', 'two years old'), sfx='pearl')), ('So', D_('a_speech_wide', .64, .34, 1.9, BK('praised', 'So she ', 'praised him'), sfx='hush'))],
 'L099': [(0, P_('a_mercy', SAY((0, 'I pray God save the king,', '')), AV('ANNE', "HALL'S CHRONICLE, SHORTENED"), sfx='hush')), ('for', P_('king_alone', SAY((0, 'for a gentler nor a more merciful prince ', ''), ('was', '', 'was there never.')), AV('ANNE', "HALL'S CHRONICLE, SHORTENED"), sfx='hush'))],
 'L100': [(0, P_('straw_boards', sfx='f_wind')), ('She', P_('hem', sfx='rustle')), ('and', M_('blindfold', sfx='hush'))],
 'L101': [(0, P_('prayer_hands', sfx='hush')), ('over', M_('crowd_kneel', sfx='rustle'))],
 'L102': [(0, M_('steel_straw', TG(.5, 'ONE OLD CHRONICLE'), st=.05, sfx='rustle')), ('hidden', D_('steel_straw', .70, .72, 1.8, sfx='swordring'))],
 'L103': [(0, D_('straw_boards', .5, .62, 1.7, sfx='f_wind')), ('sword', M_('turn_head', st=.5, sfx='hush'))],
 'L104': [(0, M_('birds', st=.05, sfx='crow'))],
 'L105': [(0, P_('prayer_book', sfx='f_wind')), ('Her', P_('arrow_chest', sfx='wood_thud', focus=(.5, .55))), ('old', D_('arrow_chest', .42, .55, 1.6, BK('chest', 'An old ', 'arrow chest'), sfx='hush'))],
 'L106': [(0, FA('L106', L, [('sword', 1, 'HE REMEMBERED', 'the sword', Y)], 'cold')), ('Nobody', FA('L106', RT, [('this', 1, 'NOBODY REMEMBERED', 'a coffin', RED)], 'cold', PIC('candle_out', 'Nobody'), [('Nobody', 'photo', 'paper_pin')]))],
 'L107': [(0, P_('two_chairs', BK('wanted', 'Who ', 'wanted this?'), sfx='f_wind')), ('And', D_('two_chairs', .72, .55, 1.8, BK('pen', 'Who only held ', 'the pen?'), sfx='hush'))],
 'L108': [(0, P_('jane_ring', TG('next', 'THE NEXT DAY', 'red'), sfx='pearl')), ('They', Xwed)],
 'L109': [(0, M_('crom_enter', BK('against', 'The case against ', 'Cromwell'), st=2.4, z=1.6, cx=.52, cy=.30, sfx='chess'))],
 'L110': [(0, P_('crom_chapuys', CHP('chapuys', 'CHAPUYS', 'THE AMBASSADOR'), sfx='hush')), ('thought', board(1, 0, ['planned']))],
 'L111': [(0, P_('letter_stack', sfx='paper')), ('house', board(3, 0, ['house', 'desk']))],
 'L112': [(0, P_('king_shadow', BK('else', 'But he said ', 'more'), sfx='chess')), ('king', board(3, 1, ['given']))],
 'L113': [(0, M_('swordsman_road', st=.9, z=1.45, cx=.55, cy=.5, sfx='horse')), ('on', P_('three_objects', BK('own', 'On ', 'his own?'), sfx='sword')), (('Would', 2), D_('three_objects', .35, .62, 1.8, sfx='hush')), ('uncle', board(3, 3, [.05, 'judge']))],
 'L114': [(0, P_('red_paper', BK('wrong', 'Nobody seemed ', 'worried'), sfx='paper')), ('The', Kstat('The reader who mattered: ', 'the king', bg=bgp('red_paper'), dim=.22, size=116))],
 'L115': [(0, FA('L115', L, [('argue', 1, 'HISTORIANS', 'still argue', Y)])), ('My', FA('L115', RT, [('trap', 1, 'CROMWELL', 'built the trap', Y)], 'warm', PIC('king_alone', 'trap'), [('trap', 'photo', 'paper_pin')])), ('but', FA('L115', L, [('ordered', 1, 'HENRY', 'ordered her death', RED)], 'red', punch=('ordered',)))],
 'L116': [(0, M_('crom_fall', BK('lost', 'Cromwell ', 'falls too'), sfx='gate')), ('Same', Xtwo)],
 'L117': [(0, P_('wedding_bells', TG(.2, '28 JULY 1540'), BK('another', 'Yet another ', 'wife', off=-.2), sfx='bell'))],
 'L118': [(0, D_('jane_ring', .42, .45, 1.7, BK('son', 'The son he ', 'wanted'), sfx='hush')), ('Jane', CARD('ai_edward', .25, "JANE'S SON", 'Edward ', 'the Sixth', [('nine', 'KING AT 9'), ('fifteen', 'DEAD AT 15')], AIP, cy=.05)), ('dead', P_('edward', sfx='blow'))],
 'L119': [(0, P_('pearl_open', BK('girl', 'The crown came to ', 'the girl'), sfx='pearl')), ('been', D_('pearl_open', .5, .58, 1.8, BK('disappointment', 'The ', 'disappointment'), sfx='glow'))],
 'L120': [(0, Cnt('ELIZABETH RULED ENGLAND', 44, 'YEARS', 'forty-four', bg=bgp('elizabeth_back'), dim=.26, dc=.8)), ('Elizabeth', A_('armada', 'THE ARMADA PORTRAIT, ' + WC, BK('First', '', 'Elizabeth the First', off=-.3), f=(.5, .28), sfx='glow'))],
 'L121': [(0, FA('L121', L, [])), ('because', Kstat('Because he wanted ', 'a son', bg=bgp('cradles'), dim=.24)), ("She'd", FA('L121', RT, [('greatest', 1, 'SHE GAVE HIM', 'his greatest heir', RED)], 'red', PIC('necklace', 'already'), [('already', 'motif:pearl', 'pearl')], ('greatest',)))],
 'L122': [(0, FA('L122', L, [('verdict', 1, 'SO,', 'the verdict', Y)], punch=('verdict',)))],
 'L123': [(0, Xindex), ('She', M_('henry_stare', BK('wife', 'She was ', 'his wife'), st=2.0, z=1.4, cx=.46, cy=.40, sfx='hush')), ('sent', D_('sword_case', .40, .40, 1.45, BK('swordsman', 'He had sent for ', 'the swordsman', off=-.4), sfx='sword'))],
 'L124': [(0, FA('L124', L, [('twenty-six', 1, 'YOU ARE ONE OF', 'the 26 lords', Y)], 'warm', PIC('scale', 'Henry'), [('Henry', 'photo', 'paper_pin')])), ('waiting', Kstat('The king ', 'is waiting', bg=bgp('scale'), dim=.24)), ('would', FA('L124', RT, [('guilty', 1, 'WOULD YOU HAVE SAID', 'guilty?', RED), ('Tell', 1, 'TELL ME', 'in the comments', Y)], 'red', punch=('guilty',)))],
 'L125': [(0, FA('L125', L, [('feared', 1, 'NEXT: THE MOST', 'feared man', Y)])), ('dies', M_('tease_attila', BK('wedding', 'His ', 'wedding night'), sfx='fire_on')), ('Attila', FA('L125', RT, [('Attila', 1, 'NEXT', 'Attila the Hun', RED)], 'red', punch=('Attila',)))],
}
