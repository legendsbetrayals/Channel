# scenes of video 52, Spartacus (exec'd inside plan52). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter shot carries on under the first words
L, RT = -330, 300
INK = (44, 30, 20); DRED = (176, 26, 30); PD = 'PUBLIC DOMAIN'; EMB = (255, 140, 40); IRON = (120, 126, 136)
def bgp(n): return UP + n + '.jpg'
def FA(lid, sh, caps, tint='warm', prop=None, pev=(), punch=(), size=104):
    """face shot: caps = [(word, n, small, big, colour)], the newest one replaces the last"""
    x = 1530 if sh < 0 else 450
    if tint == 'red': caps = [(*c[:4], Y) for c in caps]
    def mk(d, F):
        cs = [(F(w, n), s, b, c) for w, n, s, b, c in caps]; sz = size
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
def A_(n, src, *an, **k): return lambda d, F: Arch(n, d, src, k.get('z', (1.02, 1.12)), k.get('f', (.5, .3)), _an(an, F), k.get('tag', 'REAL BUST'))
TG = lambda w, s, c='yellow', off=0.: (lambda F: Tg0(max(.1, F(*w_(w)) + off), s, c))
BK = lambda w, a, kw, y=.88, sz=130, off=-.05: (lambda F: bigk(max(.05, F(*w_(w)) + off), a, kw, y, sz))
PLC = lambda name, sub, w=0: (lambda F: Place(.12 if w == 0 else max(.1, F(*w_(w))), name, sub))
CHP = lambda img, name, sub: (lambda F: Chip(.1, img, name, sub))
CARD = lambda n, w, kick, a, kw, facts, src, **k: (lambda d, F: person_card(d, n, max(.05, F(*w_(w))), kick, a, kw, [(F(*w_(x)), s) for x, s in facts], src, **k))
PIC = lambda n, w, cap_=None, ww=440, h=300, rot=-2, y=700, off=-.1: (lambda fr, t, F, x: put(fr, photo(bgp(n), ww, h, .5, '', cap_), x, y, ramp(t, F(*w_(w)) + off, .3), rot))
# ---------------------------------------------------------------- the motif: an iron chain, one link for each betrayal
_lk = {}
def link(w=300, h=176, r=30, gap=False, hot=0.):
    """one iron link seen from the front (BGRA float sprite). gap = still open, hot = glows"""
    k = (w, h, r, gap, round(hot, 1))
    if k in _lk: return _lk[k]
    p = 40; yy, xx = np.mgrid[:h + 2 * p, :w + 2 * p].astype(np.float32); x, y = xx - w / 2 - p, yy - h / 2 - p; a, R_ = w / 2 - h / 2, h / 2 - r; ex = np.maximum(np.abs(x) - a, 0) * np.sign(x); q = np.hypot(ex, y) + 1e-5; sd = q - R_; s = np.clip(sd / r, -1, 1); nx, ny, nz = ex / q * s, y / q * s, np.sqrt(np.clip(1 - s * s, 0, 1))
    m = np.clip((r - np.abs(sd)) / 1.6, 0, 1); rs = np.random.RandomState(3); no = cv2.GaussianBlur(rs.rand(*x.shape).astype(np.float32), (0, 0), 2.2); no = (no - no.mean()) / no.std(); ru = cv2.GaussianBlur(rs.rand(*x.shape).astype(np.float32), (0, 0), 14); ru = np.clip((ru - ru.mean()) / ru.std() * .5 + .45, 0, 1)[..., None]
    li = np.clip(-.45 * nx - .68 * ny + .58 * nz + .05 * no, 0, 1); rim = np.clip(.8 * nx + .5 * ny + .1, 0, 1) ** 2 * .35; sp = np.clip(-.32 * nx - .52 * ny + .8 * nz + .03 * no, 0, 1) ** 22; c = (np.float32([92, 96, 104]) * (1 - ru) + np.float32([44, 66, 112]) * ru) * (.16 + 1.15 * li + rim)[..., None] + sp[..., None] * np.float32([150, 165, 185]) * .8
    if gap: j = 9 * np.sin(y * .5) + 5 * np.sin(y * 1.3); m = m * (1 - np.clip((34 - np.abs(x - 30 + j)) / 2, 0, 1) * (y < 0))
    if hot: c = c * (1 - .35 * hot) + np.float32([26, 116, 255]) * hot * (.35 + .75 * li)[..., None]; g = cv2.GaussianBlur(m, (0, 0), 15) * hot
    o = np.dstack([np.clip(c, 0, 255), m * 255])
    if hot: al = np.maximum(m, g * .75); o[..., :3] = (o[..., :3] * m[..., None] + np.float32([20, 90, 255]) * (al - m)[..., None]) / np.maximum(al, 1e-4)[..., None]; o[..., 3] = al * 255
    _lk[k] = o; return o
def bar_(w=150, r=30):
    """a link seen from its edge"""
    k = ('bar', w, r)
    if k in _lk: return _lk[k]
    p = 20; yy, xx = np.mgrid[:2 * r + 2 * p, :w + 2 * p].astype(np.float32); x, y = xx - w / 2 - p, yy - r - p; ex = np.maximum(np.abs(x) - w / 2 + r, 0) * np.sign(x); q = np.hypot(ex, y); s = np.clip(q / r, 0, 1); m = np.clip((r - q) / 1.6, 0, 1); nx, ny, nz = ex / r, y / r, np.sqrt(np.clip(1 - s * s, 0, 1)); li = np.clip(-.45 * nx - .68 * ny + .58 * nz, 0, 1); sp = np.clip(-.32 * nx - .52 * ny + .8 * nz, 0, 1) ** 22; c = np.float32([64, 78, 104]) * (.16 + 1.15 * li)[..., None] + sp[..., None] * 130; _lk[k] = np.dstack([np.clip(c, 0, 255), m * 255]); return _lk[k]
def spr(fr, s, x, y, sc=1., rot=0., a=1.):
    h, w = s.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); c, q = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(w * c + h * q) + 2, int(h * c + w * q) + 2; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2; im = cv2.warpAffine(s, M, (nw, nh), flags=cv2.INTER_AREA if sc < .6 else cv2.INTER_LINEAR); CT.over(fr, im, x - nw / 2, y - nh / 2, a)
def chain(fr, t, cx, cy, sc, ts, q=False, vert=False, a=1.):
    """four links in a row; ts[i] = time link i snaps shut (None = stays open). q: question marks in the open ones"""
    st = 330 * sc; P_ = [((i - 1.5) * st, 0) for i in range(4)]; P_ = [(cx + (y if vert else x), cy + (x if vert else y)) for x, y in P_]
    for i, (x, y) in enumerate(P_):
        u = -1 if ts[i] is None else (t - ts[i]) / .22; hot = 0 if u < 0 else round(1 - .45 * clamp((t - ts[i] - .3) / 1.2), 1); dx = 10 * math.exp(-u * 2.2) * math.sin(u * 22) if 0 <= u < 3 else 0; spr(fr, link(gap=u < 0, hot=hot), x + dx, y, sc * (1 + .14 * math.exp(-u * 1.8) if u >= 0 else 1), 90 if vert else 0, a)
        if q and u < 0: bign(fr, '?', x, y + 34 * sc, int(100 * sc), Y, a)
    for (x0, y0), (x1, y1) in zip(P_, P_[1:]): spr(fr, bar_(), (x0 + x1) / 2, (y0 + y1) / 2, sc, 90 if vert else 0, a)
def net(fr, v, x, y, R_, a=1.):
    """THE NET: seven Roman shields close round one red point, one more in every chapter. It shows the mood of the story, not a measured fact"""
    if a <= 0: return
    from map52 import shield
    o = fr if a >= 1 else fr.copy(); mono(o, "ROME'S NET", x - R_ * 1.7, y + 15, 42, WH, 1, 'r', 7); g = np.exp(-((XX[:240, :240] - 120) ** 2 + (YY[:240, :240] - 120) ** 2) / 900)[..., None] * np.float32([40, 50, 255]) * .8; x0, y0 = int(x) - 120, int(y) - 120; r = o[y0:y0 + 240, x0:x0 + 240]; r += g[:r.shape[0], :r.shape[1]]; cv2.circle(o, (int(x), int(y)), int(R_ * .17), (60, 60, 250), -1, cv2.LINE_AA)
    for i in range(7): q = clamp(v - i); an = -math.pi / 2 + i * 2 * math.pi / 7; rr = R_ * lerp(1.12, .86, ease(q)); shield(o, x + rr * math.cos(an) * 1.0, y + rr * math.sin(an), R_ * .40, R_ * .60, lerp3((70, 74, 80), CY, q)[::-1])
    if a < 1: fr[:] = fr * (1 - a) + o * a
class Chapter:
    """the next story is already moving; two chain halves shoot in, snap shut on the hit, and the title stands in the shot"""
    def __init__(s, d, num, a, kw, im, kick=''):
        s.dur, s.x, s.n = d, (num, a, kw, kick), im; i = num - 1; s.sh = Mv(im, d, .05, 1., z=1.02, mv=('truck_right', 'dolly_in', 'push_diag', 'dolly_in', 'crane_up', 'truck_left', 'dolly_in')[i]); s.mt = (i, i + 1); c = ('braam c_hheavy', 'c_hdeep c_hheavy', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep')[i % 5]
        s.ev = [(0., 'motif:chain', 'chain_in'), (LEAD, 'cine_hit:' + c, 'cine'), (LEAD, 'chain_snap', 'link_snap'), (LEAD + .2, 'chapter_text', 'whoosh_soft'), (LEAD + .55, 'meter:%d>%d' % s.mt, 'counter', .5), (LEAD + 1.0, 'meter_land', 'thud')]
    def frame(s, t):
        u = t - LEAD; num, a, kw, kick = s.x; out = ease(ramp(t, CHD - .28, .35)); fr = np.array(s.sh.frame(t), np.float32); fr = np.array(thump(fr, u, .05, 10), np.float32) if u >= 0 else fr * (.62 - .30 * ease(t / LEAD))
        if 0 <= u < .30: fr += np.float32([40, 90, 150]) * (1 - u / .30) ** 2
        if u >= 0: leak(fr, u / 1.6, (170, 90, 30))
        al = (1 - out) * eout(ramp(t, LEAD + .10, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .42) / .30, 0, 1)[:, None, None]; fr *= 1 - .86 * g * al; bars(fr, 70 * eout(ramp(u, 0, .4)) * (1 - out)); e = ease(clamp(t / LEAD)); k = 1 - ramp(u, .55, .3)
        if k > 0:                                                                # two halves meet in the middle, glow and sink away
            y = 400 + (0 if u < .3 else 500 * (u - .3) ** 2); hot = 0 if u < 0 else round(1 - .6 * clamp(u / .6), 1); x = 0 if u >= 0 else 1150 * (1 - e) ** 1.0 + 40 * (1 - e); j = 8 * math.exp(-u * 9) * math.sin(u * 60) if u >= 0 else 3 * math.sin(t * 40)
            for sg in (-1, 1):
                for i in range(4): spr(fr, link(hot=hot), W / 2 + sg * (190 + i * 380 + x), y + j, 1.15, 0, k)
                for i in range(4): spr(fr, bar_(), W / 2 + sg * (380 + i * 380 + x), y + j, 1.15, 0, k)
            if u >= 0: spr(fr, bar_(), W / 2, y + j, 1.15, 0, k); sparks(fr, u + 1, 77, 60, EMB, (.5, .9), .2, 3, 1.2 * math.exp(-u * 5))
        if al > 0: o = fr.copy(); mono(o, kick, W / 2, 672, 42, (255, 176, 90), ramp(u, .12, .25), 'c', 10); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150 if len(a + kw) < 24 else 128, W / 2, 822, u, .16, 'c', .04); net(o, lerp(*s.mt, eout(ramp(u, .55, .5))), W / 2 + 120, 938, 66, ramp(u, .3, .25)); q = 1 - out; fr = fr * (1 - q) + o * q
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """a chain smashes on stone: hit, first line, second hit with the name"""
    K = 1.25; n = 'chain_break'
    def __init__(s, d): s.dur = d; s.sh = Mv('chain_break', d, .05, 1., z=1.03); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.02, 'motif:chain', 'chain_in'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .46) / .24, 0, 1)[:, None, None]; fr *= 1 - .82 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 80, EMB, (.03, .08), .01, 2, .8)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 100, 40), .8, .3); leak(fr, u / 2., (200, 50, 20), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('Who destroyed', 'serif', WH)], 104, W / 2, 740, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Spartacus?', 'key', Y, (RED, 34, 7))], int(210 * z), W / 2, 930, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def trailer(d):
    it = [('t_knife', .1), ('t_vines', 0), ('camp_burn', 0), ('t_eagle', .3), ('sp_turns', .8), ('t_lots', 0), ('pirates', 1.3), ('snowditch', 1.7), ('t_horse', .2), ('t_road', 0)]; n = len(it); B_ = [fq(TRAIL * (i / n) ** .93) for i in range(n + 1)]; r = []
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1., [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
def bright(k, cx=.60, cy=.47): return (lambda fr, t, M, px: fr.__imul__(k)), []
def silent(l, d):
    if l == '~pass': return [(0, d, Mv('silent_pass', d, .05, .8, [Snd(1.6, 'breath', 'hush')], sfx='hush'))]
    if l == '~beach': return [(0, 3.0, Mv('b_faces', 3.0, .1, 1., [Snd(1.5, 'oars', 'oars')], sfx='hush')), (3.0, d, Mv('b_alone', d - 3.0, .1, 1., [Snd(.9, 'heart', 'heartbeat')], sfx='hush'))]
    if l == '~hand': return [(0, d, Mv('h_hand', d, .05, .8, [Snd(1.2, 'heart', 'heartbeat'), Snd(3.2, 'heart', 'heartbeat')], sfx='hush'))]
    return [(0, d, Mv('h_crowd', d, .05, 1., [], sfx='hush'))]
HMAKE = {'%grief': lambda d: HeroDet('pyre', d, 'pride', .30, .42, 1.45, 1.75), '%end': lambda d: Hero('field_end', d, 'grief'), '%justice': lambda d: HeroDet('caesar', d, 'justice', .44, .40, 1.0, 1.09, 0)}
class HeroDet(Hero):
    """a breathing pause on one part of a still"""
    def __init__(s, n, d, mood, cx, cy, z0, z1, bar=96): Hero.__init__(s, n, d, mood); s.bar = bar; s.sh = Det(n, d, cx, cy, z0, z1)
# ---------------------------------------------------------------- one unbroken move down the cliff of Vesuvius
class LongShot:
    """the camera leaves the men who twist the vines, goes over the edge and down the cliff with them to the ground, where the swords land"""
    n = 'longshot'; N = ('weaving', 'descent1', 'descent2', 'descent3', 'lower_swords'); OV = 300; FH = 1080
    def __init__(s, d, F):
        o = dur('L020') + POSTGAP.get('L020', GAP); th, dn, one = T_('L020', 0)('then'), T_('L020', 0)('down'), T_('L020', 0)('one'); la, lo, he = o + T_('L021', 0)('last'), o + T_('L021', 0)('lowered'), o + T_('L021', 0)('then'); s.dur = d; st = s.FH - s.OV; s.cam = [(0, 40), (th - .5, 150), (dn + .2, st + 40), (one + .55, 2 * st + 20), (la + .35, 3 * st - 60), (lo + .75, 4 * st - 10), (d, 4 * st)]; s.im = None
        s.ev = [(0., 'cut:cliff', 'whoosh_cut'), (.1, 'vines', 'rustle'), (1.5, 'twist', 'rope'), (th - .4, 'over_the_edge', 'whoosh_soft'), (dn, 'rope', 'rope'), (one + .1, 'stone', 'pebble'), (one + .9, 'rope', 'rope'), (la, 'breath', 'whoosh_soft'), (lo + .2, 'motif:iron', 'chain_soft'), (he, 'land', 'thud'), (min(d - .3, he + .9), 'rope', 'rope')]
    def world(s):
        st = s.FH - s.OV; h = st * 4 + s.FH; w = np.zeros((h, W + 160, 3), np.float32); sm = np.zeros((h, 1, 1), np.float32)
        for i, n in enumerate(s.N):
            im = cv2.resize(cv2.imread(bgp(n)), (W + 160, int((W + 160) * 9 / 16)), interpolation=cv2.INTER_AREA)[:s.FH].astype(np.float32); a = np.ones(s.FH, np.float32); r = np.linspace(0, 1, s.OV, dtype=np.float32); r = r * r * (3 - 2 * r)
            if i: a[:s.OV] = r
            if i < 4: a[-s.OV:] = np.minimum(a[-s.OV:], 1 - r)
            if n in ('descent2',): im *= np.float32([.92, 1.12, 1.35])            # one evening light all the way down
            y = i * st; w[y:y + s.FH] += im * a[:, None, None]; sm[y:y + s.FH] += a[:, None, None]
        s.im = np.clip(w / np.maximum(sm, 1e-3), 0, 255).astype(np.uint8); r = np.random.RandomState(2); s.fog = cv2.resize(r.rand(9, 14).astype(np.float32), (W + 400, 700), interpolation=cv2.INTER_CUBIC); rp = np.zeros((1400, 90, 4), np.float32); yy, xx = np.mgrid[:1400, :90].astype(np.float32); x = (xx - 45) / 34; m = np.clip((1 - np.abs(x)) * 34, 0, 1); tw = .5 + .5 * np.sin(yy * 2 * np.pi / 70 + x * 2.6); tw2 = .5 + .5 * np.sin(yy * 2 * np.pi / 35 + x * 5 + 1); li = (.35 + .65 * np.sqrt(np.clip(1 - x * x, 0, 1))) * (.45 + .4 * tw + .2 * tw2); rp[..., :3] = np.float32([34, 62, 92]) * li[..., None] * 1.3; rp[..., 3] = m * 255; s.rope = cv2.GaussianBlur(rp, (0, 0), 3.2)
    def pos(s, t):
        T0 = [c[0] for c in s.cam]; Y0 = [c[1] for c in s.cam]; from scipy.interpolate import PchipInterpolator
        if not hasattr(s, 'f'): s.f = PchipInterpolator(T0, Y0)
        return float(s.f(clamp(t, 0, s.dur)))
    def frame(s, t):
        if s.im is None: s.world()
        y = s.pos(t); v = (s.pos(min(s.dur, t + .05)) - s.pos(max(0, t - .05))) / .1; ox = 80 + 26 * math.sin(t * .7); z = 1.03 + .02 * math.sin(t * .5); A = np.float32([[z, 0, -ox * z], [0, z, -(z - 1) * H / 2]]); y0 = int(clamp(y, 0, s.im.shape[0] - H - 60)); A[1, 2] -= (y - y0) * z; fr = cv2.warpAffine(s.im[y0:y0 + H + 60], A, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); st = s.FH - s.OV
        for i in range(1, 5):                                                    # drifting mist where the rock changes
            yc = i * st + s.OV / 2 - y; a = math.exp(-((yc - H / 2) / 900) ** 2)
            if -340 < yc < H + 340: f = np.zeros((H, W), np.float32); q = s.fog[:, int(60 + 40 * t) % 380:][:, :W]; q = q if q.shape[1] == W else np.pad(q, ((0, 0), (0, W - q.shape[1])), 'edge'); a0, b0 = int(max(0, yc - 350)), int(min(H, yc + 350)); f[a0:b0] = q[int(a0 - yc + 350):int(a0 - yc + 350) + b0 - a0]; e = np.exp(-((np.arange(H) - yc) / 170.) ** 2)[:, None]; f = np.clip(f * e * .95, 0, .8)[..., None] * a; fr = fr * (1 - f) + np.float32([52, 62, 78]) * f
        rv = eout(ramp(y, 120, 420))
        for x, k, sc in ((150, 1.7, 1.25), (1800, 1.5, 1.)):                      # two ropes close to the lens run past
            if rv > 0: yy = (y * k) % 70; r = s.rope[int(yy):int(yy) + H]; r = cv2.resize(r, None, fx=sc, fy=1) if sc != 1 else r; CT.over(fr, r, x - r.shape[1] / 2 + 10 * math.sin(t * 1.3 + x), 0, rv)
        r = np.random.RandomState(9).rand(26, 3)
        for a, b, c in r: yy = ((b * 1.3 + t * (.35 + .5 * c)) % 1.3) * H; cv2.circle(fr, (int(a * W + 20 * math.sin(t + b * 9)), int(yy)), 1 + int(3 * c), (70, 96, 128), -1, cv2.LINE_AA)
        fr *= 1 - .45 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.5 - .35, 0, 1)[..., None]; return fr
# both video boxes stay EMPTY: the videos are chosen on YouTube (Hassan, 29 Dec 2026)
class End:
    BL, BR, SU = (132, 339, 630, 354), (1158, 339, 630, 354), (960, 516, 112)
    def __init__(s, d): s.dur = d; s.im = None; s.ev = [(0., 'end_in', 'whoosh_soft'), (.4, 'box_l', 'paper_pin'), (.7, 'box_r', 'paper_pin'), (1.1, 'subscribe', 'pop'), (1.4, 'name', 'type_short'), (4.5, 'motif:chain', 'chain_soft'), (8.5, 'chain', 'chain_soft'), (12, 'chain', 'chain_soft')]
    def frame(s, t):
        if s.im is None: s.im = [np.full((354, 630, 3), (24, 20, 18), np.float32)] * 2; s.bg = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.imread(bgp('chain_dark')), (W // 2, H // 2)), (0, 0), 5), (W + 160, H + 90)).astype(np.float32) * .34
        x, y = int(80 + 70 * math.sin(t * .21)), int(45 + 40 * math.sin(t * .3)); fr = s.bg[y:y + H, x:x + W].copy(); sparks(fr, t, 12, 70, EMB, (.015, .035), .01, 2, .7); text(fr, [('More ', 'serif', WH), ('betrayals', 'key', Y, (Y, 18, 3))], 92, W / 2, 210, t, .1)
        for (x, y, w, h), im, sg, t0, c in ((s.BL, s.im[0], -1, .35, 'WATCH NEXT'), (s.BR, s.im[1], 1, .65, 'MORE BETRAYALS')):
            u = eout(ramp(t, t0, .5)); q = int(x + sg * 900 * (1 - u)); a, b = max(0, q), min(W, q + w)
            if b > a: fr[y:y + h, a:b] = im[:, a - q:b - q]; cv2.rectangle(fr, (q - 8, y - 8), (q + w + 8, y + h + 8), Y[::-1], 3, cv2.LINE_AA)
            mono(fr, c, x + w / 2, y + h + 64, 36, WH, u, 'c', 4)
        if t > 1.1: cv2.circle(fr, s.SU[:2], int(s.SU[2] * eback(ramp(t, 1.1, .4))), (18, 16, 16), -1, cv2.LINE_AA); cv2.circle(fr, s.SU[:2], int(s.SU[2] + 8 + 5 * math.sin(t * 3)), RED[::-1], 5, cv2.LINE_AA)
        mono(fr, 'LEGENDS & BETRAYALS', W / 2, 930, 40, WH, ramp(t, 1.4, .4), 'c', 10); return fr
# ---------------------------------------------------------------- explainers, one for its own line
def Xpaid(d, F):
    """silver goes out, and the ships it paid for are still only outlines"""
    a = F('paid')
    def ship(fr, x, y, k, u):
        p = np.array([[-150, 0], [150, 0], [110, 60], [-110, 60]]) * k + [x, y]; o = np.array([[-6, -10], [-6, -190], [120, -60], [6, -10]]) * k + [x, y]; q = lambda z: [np.round(z * 8).astype(np.int32)]
        for z in (p, o): cv2.polylines(fr, q(z), True, (150, 140, 120), 5, cv2.LINE_AA, 3)
        bign(fr, '?', x - 60 * k, y - 30 * k, int(130 * k), Y, u)
    def fn(fr, t):
        CT.kicker(fr, 'HIS PLAN', W / 2, 120, t, 0); u = eout(ramp(t, .1, .5))
        for i in range(3): ship(fr, 1080 + i * 300, 560 + (i % 2) * 40 + 8 * math.sin(t * 2 + i), .85, ramp(t, .25 + i * .12, .2))
        for i in range(30):
            x, y = 260 + (i % 6) * 100 + (i // 6 % 2) * 40, 720 - (i // 6) * 62; v = ramp(t, .02 * i, .2)
            if v > 0: coin(fr, x, y - 60 * (1 - eout(v)), 52)
        AN.stamp(fr, t, a, 'PAID', .285, .32, 'red', -8); text(fr, [('Paid for. ', 'serif', WH), ('Not here.', 'key', Y, (Y, 28, 5))], 130, W / 2, 930, t, a + .15)
    return Ex(d, fn, [(0, 'coins', 'coins'), (.25, 'ships', 'pop'), (a, 'stamp', 'stamp'), (a + .15, 'text', 'tick_big')], bgp('emptysea'), .22)
def crowd(fr, n, cols, y0, dy, h, col, x0=None, dx=None, fn=None):
    dx = dx or (W - 300) / cols; x0 = x0 or W / 2 - dx * (cols - 1) / 2
    for i in range(n): c = fn(i) if fn else col; person(fr, x0 + (i % cols) * dx, y0 + (i // cols) * dy, h, c) if c else None
def X200(d, F):
    a = F('two')
    def fn(fr, t):
        CT.kicker(fr, 'CAPUA, 73 BC', W / 2, 90, t, 0); u = clamp((t - a + .5) / .7); crowd(fr, 200, 25, 250, 78, 66, None, fn=lambda i: lerp3((60, 60, 64), (205, 60, 50), clamp(u * 200 - i)))
        CT.panel(fr, (640, 1040, 1920, 1420), r=120, feather=90, a=.85); text(fr, [('About ', 'serif', WH), ('200', 'inter', Y), (' gladiators', 'serif', WH)], 130, W / 2, 965, t, a)
    return Ex(d, fn, [(0, 'crowd', 'type_short'), (max(0, a - .5), 'counter', 'counter', .7), (a, 'text', 'hit')], bgp('whisper'), .22)
def X78(d, F):
    """200 falls to 78"""
    a = .10
    def fn(fr, t):
        u = eout(ramp(t, a, .75)); n = int(round(lerp(200, 78, u))); r = np.random.RandomState(1).permutation(200); on = set(r[:n].tolist()); crowd(fr, 200, 25, 190, 78, 66, None, fn=lambda i: (225, 66, 52) if i in on else (48, 48, 52)); CT.panel(fr, (820, 420, 1740, 900), r=170, feather=110, a=.88); bign(fr, n, W / 2, 610, 300, Y if n == 78 else WH); mono(fr, 'GOT OUT OF THE KITCHEN', W / 2, 960, 48, WH, ramp(t, .9, .25), 'c', 6)
    return Ex(d, fn, [(a, 'counter', 'counter', .75), (a + .75, 'land', 'hit'), (.9, 'label', 'tick_big')], bgp('kitchen'), .18)
def cone(fr, t, back=0., cork=0., men=1., camp=1., rout=0., q=0.):
    """Vesuvius as a simple cone: one path, the camp at its foot, the cliff behind"""
    cx, top, bot = 960, 250, 830; poly(fr, [(cx - 760, bot), (cx - 170, top), (cx + 170, top), (cx + 560, bot)], (58, 74, 50)); poly(fr, [(cx + 170, top), (cx + 250, bot), (cx + 560, bot)], (36, 42, 40)); poly(fr, [(cx + 60, top), (cx + 170, top), (cx + 420, top + 30), (cx + 560, bot), (cx + 250, bot)], (46, 44, 48))
    for i in range(16): x0 = cx + 190 + i * 14; y0 = top + 20 + i * 8; cv2.line(fr, (x0, y0), (x0 + 60 + i * 6, bot - 6), (66, 60, 60), 2, cv2.LINE_AA)
    P = np.array([[cx - 60, top + 6], [cx - 190, top + 100], [cx - 90, top + 190], [cx - 330, top + 300], [cx - 230, top + 410], [cx - 470, bot - 20]], float); s = np.linspace(0, 5, 80); p = np.stack([np.interp(s, range(6), P[:, 0]), np.interp(s, range(6), P[:, 1])], 1); p = cv2.GaussianBlur(p.reshape(-1, 1, 2).astype(np.float32), (1, 9), 2).reshape(-1, 2); cv2.polylines(fr, [np.round(p * 8).astype(np.int32)], False, (150, 190, 210), 15, cv2.LINE_AA, 3)
    for i in range(12): person(fr, cx - 130 + i * 24, top - 22 - (i % 2) * 10, 54, (225, 60, 50), men) if men > 0 else None
    from map52 import shield
    for i in range(9): x, y = cx - 760 + (i % 5) * 84 + (i // 5) * 40, bot + 30 + (i // 5) * 62; shield(fr, x, y, 46, 66, CY[::-1]) if camp > 0 else None
    if cork > 0: e = eback(clamp(cork)); x, y = cx - 455, bot - 60; poly(fr, [(x - 70, y - 60 * e), (x + 70, y - 60 * e), (x + 52, y + 52 * e), (x - 52, y + 52 * e)], (226, 48, 42)); cv2.ellipse(fr, (x, int(y - 60 * e)), (70, 20), 0, 0, 360, (90, 90, 255), -1, cv2.LINE_AA)
    if rout > 0:
        R_ = np.array([[cx + 130, top - 10], [cx + 420, top + 60], [cx + 600, bot - 160], [cx + 620, bot + 70], [cx + 250, bot + 170], [cx - 200, bot + 150], [cx - 330, bot + 90]], float); s = np.linspace(0, 6 * clamp(rout), 90); pr = np.stack([np.interp(s, range(7), R_[:, 0]), np.interp(s, range(7), R_[:, 1])], 1); pr = cv2.GaussianBlur(pr.reshape(-1, 1, 2).astype(np.float32), (1, 21), 5).reshape(-1, 2); cv2.polylines(fr, [np.round(pr * 8).astype(np.int32)], False, (50, 50, 240), 16, cv2.LINE_AA, 3); cv2.circle(fr, (int(pr[-1][0]), int(pr[-1][1])), 22, (255, 255, 255), -1, cv2.LINE_AA)
def Xcork(d, F):
    a, b = F('blocked') if 'blocked' in TXT['L017'] else .4, min(F('waited') if 'waited' in TXT['L017'] else d, d - 1.4)
    def fn(fr, t): CT.kicker(fr, 'ONE PATH', W / 2, 90, t, 0); cone(fr, t, cork=ramp(t, a, .25)); text(fr, [('3,000 men ', 'serif', WH), ('waiting', 'key', Y, (Y, 26, 4))], 110, 1400, 985, t, b - .1)
    return Ex(d, fn, [(0, 'cone', 'whoosh_soft'), (a, 'cork', 'hit'), (b - .1, 'text', 'tick_big')], bgp('vesuvius'), .30)
def Xback(d, F):
    a, b = F('nobody'), F('side')
    def fn(fr, t): CT.kicker(fr, 'THE SIDE NOBODY WATCHED', W / 2, 90, t, 0); cone(fr, t, cork=1., men=1 - ramp(t, b, .5), rout=ramp(t, a, max(1.2, d - a - .3))); mono(fr, 'NO GUARDS', 1690, 470, 44, Y, ramp(t, a, .25), 'c', 4)
    return Ex(d, fn, [(0, 'cone', 'whoosh_soft'), (a, 'route', 'route', max(1.2, d - a - .3)), (a + .1, 'label', 'tick_big'), (b, 'hit', 'thud')], bgp('vesuvius'), .30)
def Xcmd(d, F):
    a = F('lost')
    def fn(fr, t):
        from map52 import shield
        CT.kicker(fr, 'ROMAN COMMANDERS SENT', W / 2, 130, t, 0)
        for i, t0 in enumerate((.05, .35)): u = ramp(t, t0, .25); x = 660 + i * 600; k = eback(u) if u > 0 else 0; c = lerp3(CY, (84, 90, 98), 1 if i == 0 else ramp(t, a, .2)); shield(fr, x, 500, 260 * k, 400 * k, c[::-1]) if k > .05 else None
        for i, t0 in enumerate((.25, a)): u = eout(ramp(t, t0, .25)); x = 660 + i * 600; [cv2.line(fr, (int(x - 150), int(500 - 170 * s)), (int(x - 150 + 300 * u), int(500 - 170 * s + 340 * s * u)), RED[::-1], 22, cv2.LINE_AA) for s in (1, -1)] if u > 0 else None
        text(fr, [('Beaten. ', 'serif', WH), ('Beaten again.', 'key', Y, (Y, 28, 5))], 130, W / 2, 930, t, a)
    return Ex(d, fn, [(.05, 'one', 'pop'), (.25, 'x', 'hit'), (.35, 'two', 'pop'), (a, 'x2', 'hit')], bgp('romans_flee'), .18)
def coin(fr, x, y, r=34, c=(196, 204, 210)): cv2.ellipse(fr, (int(x), int(y)), (r, int(r * .42)), 0, 0, 360, tuple(int(v * .45) for v in c), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y - 6)), (r, int(r * .42)), 0, 0, 360, c, -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y - 6)), (int(r * .7), int(r * .28)), 0, 0, 360, tuple(int(v * .75) for v in c), 2, cv2.LINE_AA)
def Xequal(d, F):
    """one heap of silver becomes seven equal stacks"""
    a = max(.1, F('equal') - .55)
    def fn(fr, t):
        CT.kicker(fr, 'THE CAMP RULE', W / 2, 120, t, 0); r = np.random.RandomState(6).rand(42, 2)
        for i in range(42): u = ease(ramp(t, a + (i % 6) * .05, .4)); x0, y0 = W / 2 + (r[i, 0] - .5) * 520 * (1.1 - i / 60), 740 - i * 4.2 + r[i, 1] * 30; x1, y1 = 420 + (i % 7) * 180, 760 - (i // 7) * 30; coin(fr, lerp(x0, x1, u), lerp(y0, y1, u) - 120 * math.sin(math.pi * u), 46)
        for i in range(7): person(fr, 420 + i * 180, 480, 150, (225, 66, 52) if i == 3 else (150, 88, 70), ramp(t, a + .3, .3))
        mono(fr, 'SPARTACUS', 960, 380, 34, Y, ramp(t, a + .4, .25), 'c', 4); text(fr, [('The same share for ', 'serif', WH), ('everyone', 'key', Y, (Y, 26, 4))], 110, W / 2, 940, t, F('equal'))
    return Ex(d, fn, [(0, 'heap', 'coins'), (a, 'split', 'coins'), (a + .35, 'land', 'tick_big'), (F('equal'), 'text', 'hit')])
def X300(d, F):
    """three hundred small lights, one for each prisoner, go out"""
    a = F('three'); r = np.random.RandomState(4).permutation(300)
    def fn(fr, t):
        u = ramp(t, a + .7, max(.8, d - a - 1.2)); n = int(300 * u)
        for k in range(300):
            if r[k] < n: continue
            x, y = 190 + (k % 30) * 53, 200 + (k // 30) * 58; f = .75 + .25 * math.sin(t * 6 + k * 1.7); cv2.circle(fr, (x, y), 9, (int(40 * f), int(140 * f), int(255 * f)), -1, cv2.LINE_AA)
        fr += cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (W // 4, H // 4)), (0, 0), 5), (W, H)).astype(np.float32) * .6; text(fr, [('300 ', 'inter', WH), ('Roman prisoners', 'serif', WH)], 110, W / 2, 930, t, a); mono(fr, 'ACCORDING TO APPIAN', W / 2, 1010, 34, (220, 225, 232), ramp(t, a + .2, .3), 'c', 6)
    return Ex(d, fn, [(0, 'lights', 'whoosh_soft'), (a, 'text', 'tick_big'), (a + .7, 'go_out', 'subdrop')], bgp('pyre'), .07)
def groups(fr, t, u, red=None, gone=0.):
    """500 men, from one crowd into fifty groups of ten; red = one in each group is chosen"""
    r = np.random.RandomState(3).rand(500, 2); g = np.zeros((H, W, 3), np.uint8)
    for i in range(500):
        k, j = i // 10, i % 10; x1, y1 = 190 + (k % 10) * 171 + (j % 5) * 24, 190 + (k // 10) * 132 + (j // 5) * 36; x0, y0 = 300 + r[i, 0] * 1320, 180 + r[i, 1] * 620; v = ease(clamp(u * 1.6 - (k % 10) * .06)); x, y = lerp(x0, x1, v), lerp(y0, y1, v); c = CY if u < 2 else CY; pick_ = j == (k * 7 + 3) % 10
        if pick_ and red is not None: c = lerp3(CY, (235, 40, 45), red); c = lerp3(c, (26, 26, 30), gone)
        elif gone > 0: c = lerp3(CY, (74, 96, 108), gone)
        cv2.circle(g, (int(x), int(y - 9)), 7, c[::-1], -1, cv2.LINE_AA); cv2.ellipse(g, (int(x), int(y + 12)), (10, 13), 0, 180, 360, c[::-1], -1, cv2.LINE_AA)
    m = g.max(2, keepdims=True) > 20; fr[:] = np.where(m, g, fr)
def X500(d, F):
    a, b = F('five'), F('split')
    def fn(fr, t): groups(fr, t, clamp((t - b) / 1.2) * 1.3); CT.panel(fr, (640, 1130, 1920, 1430), r=100, feather=80, a=.8); text(fr, [('500 men ', 'serif', WH), ('in groups of ten', 'key', Y, (Y, 26, 4))], 110, W / 2, 985, t, a)
    return Ex(d, fn, [(0, 'crowd', 'type_short'), (a, 'text', 'tick_big'), (b, 'sort', 'sticks'), (b + .5, 'sort', 'sticks'), (b + 1., 'land', 'hit')])
def Xten(d, F):
    a = .15; b = F('beaten') if 'beaten' in TXT['L054'] else 1.2
    def fn(fr, t): groups(fr, t, 1.6, ramp(t, a, .3), ramp(t, b, .6)); CT.panel(fr, (640, 1130, 1920, 1430), r=100, feather=80, a=.8); text(fr, [('One man ', 'key', RED, (RED, 24, 4)), ('in every ten', 'serif', WH)], 120, W / 2, 985, t, a)
    return Ex(d, fn, [(a, 'red', 'hit'), (b, 'gone', 'drum')])
def Xq(d, F):
    """two guesses, no answer"""
    a, b = F('Rome'), F('Did', 2)
    def fn(fr, t):
        for x, s, s2, c, t0, r in ((560, 'ROME PAID', 'THEM MORE', CY, a, -2), (1360, 'THEY TOOK IT', 'AND LAUGHED', Y, b, 2)): u = ramp(t, t0, .25); box(fr, x, 470, 660, 400, c, u); mono(fr, s, x, 370, 62, WH, u, 'c', 3); mono(fr, s2, x, 455, 62, c, u, 'c', 3); bign(fr, '?', x, 625, 140, WH, u) if u > 0 else None
        text(fr, [('Two guesses. ', 'serif', WH), ('No witness.', 'key', Y, (Y, 26, 4))], 110, W / 2, 920, t, b + .5)
    return Ex(d, fn, [(a, 'one', 'hit'), (b, 'two', 'hit'), (b + .5, 'text', 'tick_big')], bgp('deal'), .16)
def Xwall(d, F):
    """the ditch is dug, the wall and the stakes rise"""
    a, b = F('ditch'), F('wall')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT CRASSUS BUILT', W / 2, 100, t, 0); u, v = eout(ramp(t, a - .2, .6)), eout(ramp(t, b - .2, .6)); g = 640; poly(fr, [(0, g), (640, g), (640 + 110 * u, g + 230 * u), (900 - 110 * u + 0, g + 230 * u), (900, g), (W, g), (W, H), (0, H)], (72, 58, 44)); cv2.line(fr, (0, g), (640, g), (110, 140, 150), 6); cv2.line(fr, (900, g), (W, g), (110, 140, 150), 6)
        if v > 0: poly(fr, [(930, g), (1010, g - 170 * v), (1170, g - 170 * v), (1270, g)], (104, 84, 62)); [poly(fr, [(1014 + i * 28, g - 170 * v), (1036 + i * 28, g - 170 * v), (1036 + i * 28, g - 170 * v - 120 * v), (1025 + i * 28, g - 170 * v - 150 * v), (1014 + i * 28, g - 170 * v - 120 * v)], (150, 116, 78)) for i in range(6)]
        for i in range(5): person(fr, 130 + i * 90, g - 48, 130, (225, 62, 52))
        from map52 import shield
        for i in range(4): shield(fr, 1420 + i * 110, g - 62, 74, 116, CY[::-1])
        mono(fr, 'SPARTACUS', 310, g - 160, 36, WH, 1, 'c', 3); mono(fr, 'CRASSUS', 1585, g - 160, 36, WH, 1, 'c', 3); mono(fr, 'DITCH', 770, g + 300, 46, Y, ramp(t, a, .2), 'c', 5); mono(fr, 'WALL', 1100, g + 80, 46, Y, ramp(t, b, .2), 'c', 5)
    return Ex(d, fn, [(0, 'ground', 'whoosh_soft'), (a - .2, 'dig', 'dig'), (b - .2, 'wall', 'hammer'), (b + .3, 'land', 'thud')])
def Xthird(d, F):
    """one third of the army is across"""
    a = F('third') - .1
    def fn(fr, t):
        CT.kicker(fr, 'OVER THE DITCH', W / 2, 110, t, 0); cv2.line(fr, (1180, 220), (1180, 860), (150, 158, 170), 14, cv2.LINE_AA); [cv2.line(fr, (1160 + (i % 2) * 40, 250 + i * 62), (1180, 230 + i * 62), (150, 158, 170), 8, cv2.LINE_AA) for i in range(10)]; u = ease(ramp(t, a, .7))
        for k in range(3):
            for i in range(24): x, y = 220 + k * 300 + (i % 6) * 42, 420 + (i // 6) * 92; person(fr, x + (620 - 600 + 560 - 20) * (u if k == 2 else 0), y, 80, (225, 62, 52) if k == 2 else lerp3((225, 62, 52), (110, 62, 58), u))
        text(fr, [('A third ', 'key', Y, (Y, 26, 4)), ('gets across', 'serif', WH)], 120, W / 2, 985, t, a + .1); sparks(fr, t, 8, 160, (220, 226, 236), (-.16, -.2), -.12, 2, .8, 1.)
    return Ex(d, fn, [(0, 'army', 'steps_soft'), (a, 'cross', 'steps_run'), (a + .1, 'text', 'hit')])
def Xcharge(d, F):
    """a red line cuts through the ranks toward the general and stops a few steps short"""
    a, b, c = F('cut') if 'cut' in TXT['L085'].lower().split() else .3, F('centurions'), F('never') if 'never' in TXT['L085'] else d - 1
    def fn(fr, t):
        from map52 import shield
        CT.kicker(fr, 'STRAIGHT FOR CRASSUS', W / 2, 90, t, 0); text(fr, [('Two centurions ', 'serif', WH), ('cut down', 'key', Y, (Y, 24, 4))], 100, W / 2, 1000, t, b - .1); xe = np.interp(t, [0, .5, b, b + .5, c, d], [260, 620, 900, 1180, 1400, 1400])
        for i in range(12):
            for j in range(5):
                x, y = 560 + i * 78, 300 + j * 130
                if j != 2 or x > xe + 70: shield(fr, x, y, 50, 76, CY[::-1])
        for i, t0 in enumerate((b - .1, b + .35)): x = 940 + i * 200; u = ramp(t, t0, .2); person(fr, x, 545, 150, lerp3(CY, (70, 74, 82), u)); None
        cv2.line(fr, (200, 560), (int(xe), 560), (50, 50, 240), 20, cv2.LINE_AA); cv2.circle(fr, (int(xe), 560), 26, (255, 255, 255), -1, cv2.LINE_AA); person(fr, 1660, 540, 260, (150, 60, 170)); mono(fr, 'CRASSUS', 1660, 370, 40, Y, 1, 'c', 4); u = ramp(t, c, .25)
        if u > 0: cv2.line(fr, (1450, 640), (1590, 640), Y[::-1], 6, cv2.LINE_AA); mono(fr, 'A FEW STEPS', 1520, 700, 36, Y, u, 'c', 2)
    return Ex(d, fn, [(0, 'ranks', 'whoosh_soft'), (.05, 'line', 'route', 1.), (b - .1, 'cent', 'blow'), (b + .35, 'cent', 'blow'), (c, 'stop', 'hit')])
LK = [('THE INFORMER', 'informer', 'Capua, 73 BC'), ('CRIXUS', 'crixus', 'left with thousands'), ('HIS OWN ARMY', 'army_no', 'said no at the open door'), ('THE PIRATES', 'pirate_face', 'took the money and sailed')]
def Xlink(i, w, extra=None):
    """the chain board: link i snaps shut under the face it belongs to"""
    def mk(d, F):
        a = max(.15, F(*w_(w)) - .1)
        def fn(fr, t):
            chain(fr, t, W / 2, 800, 1.12, [-9 if k < i else a if k == i else None for k in range(4)])
            for k in range(i + 1): x = W / 2 + (k - 1.5) * 330 * 1.12; u = 1 if k < i else ramp(t, a - .1, .25); put(fr, photo(bgp(LK[k][1]), 300, 330, .3, '' if k == i else 'sepia', LK[k][0]), x, 385, u, (-2, 1.5, -1, 2)[k], 1.12 if k == i else .92, 1. if k == i else .62)
            if extra: extra(fr, t, F, a)
        return Ex(d, fn, [(0, 'motif:chain', 'chain_soft'), (max(0, a - .1), 'photo', 'paper_pin'), (a, 'link', 'link_snap')] + ([(a + .3, 'extra', 'tick_big')] if extra else []), bgp('chain_dark'), .20)
    return mk
def Xtablet(d, F):
    """the letter in wax: one name small, one name big"""
    a, b = F('Crassus'), F("he'd") if "he'd" in TXT['L098'] else d - 1.5
    def d_(q): q.rectangle((0, 0, 1299, 759), fill=(92, 58, 34)); q.rectangle((44, 44, 1255, 715), fill=(44, 38, 34)); [q.line((44, 44 + i * 9, 1255, 44 + i * 9), fill=(48, 42, 38), width=2) for i in range(74)]
    def fn(fr, t):
        put(fr, paper(1300, 760, d_, key=('wax',)), W / 2, 520, ramp(t, -.1, .25), 0, 1 + .01 * t); C_ = (214, 196, 168); mono(fr, 'TO THE SENATE', W / 2, 270, 44, (160, 144, 122), 1, 'c', 6)
        for s, x, y, sz, t0 in (('Crassus beat the slaves.', W / 2, 400, 62, a), ('POMPEY', W / 2, 640, 220, b), ('ended the war.', W / 2, 760, 90, b + .5)):
            if t >= t0: text(fr, [(s, 'serif' if sz < 200 else 'inter', C_ if sz < 200 else Y)], sz, x, y, t, t0)
    return Ex(d, fn, [(0, 'tablet', 'paper_pin'), (a, 'small', 'quill'), (b, 'big', 'hit'), (b + .5, 'ended', 'quill')], bgp('tablet'), .25)
def Xindex(d, F):
    """the verdict: three bars, then the ladder beside the last videos"""
    a = F('twenty-three') - .1; R_ = [('TRUST', 5, .15), ('DAMAGE', 9, .55), ('COLDNESS', 9, .95)]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX: THE PIRATES', W / 2, 80, t, 0)
        for j, (s, v, t0) in enumerate(R_):
            y = 230 + j * 130; u = ramp(t, t0, .5); mono(fr, s, 180, y + 16, 48, WH, ramp(t, t0 - .1, .2), 'l', 3)
            for i in range(10): q = clamp(u * 10 - i) if i < v else 0; c = lerp3((52, 50, 50), lerp3((255, 196, 40), (235, 40, 45), i / 9.), q); cv2.rectangle(fr, (640 + i * 96, y - 34), (640 + i * 96 + 82, y + 34), c[::-1], -1)
            bign(fr, int(round(v * eout(u))), 1720, y + 36, 100, Y, 1) if u > 0 else None
        for j, (s, v, t0) in enumerate((('CATHERINE', 22, a + .35), ('THE PIRATES', 23, a), ('KLAUS FUCHS', 25, a + .5))):
            x = 420 + j * 540; u = ramp(t, t0, .3); hot = j == 1
            if u > 0: h = 40 + (v - 18) * 24 * eout(u); cv2.rectangle(fr, (x - 170, int(930 - h)), (x + 170, 930), (RED if hot else (96, 104, 118))[::-1], -1); bign(fr, v, x, int(930 - h - 22), 150 if hot else 96, Y if hot else WH, u); mono(fr, s, x, 984, 40, Y if hot else WH, u, 'c', 3); mono(fr, 'THIS EPISODE' if hot else 'EARLIER EPISODE', x, 1034, 28, (190, 196, 204), u, 'c', 3)
    return Ex(d, fn, [(t0, 'bar', 'counter', .5) for _, _, t0 in R_] + [(R_[2][2] + .5, 'bars_land', 'tick_big'), (a, 'score', 'boom'), (a + .35, 'cath', 'pop'), (a + .5, 'fuchs', 'pop')])
# ---- side stage of the face lines
def PCH(ts, q=False, y=700, sc=.42): return lambda fr, t, F, x: chain(fr, t, x, y, sc, [None if w is None else -9 if w == 0 else F(*w_(w)) for w in ts], q)
def signs(fr, t, F, x):
    for i, (w, s, y) in enumerate((('first', 'HOME', 560), ('This', 'EVERYTHING', 760))):
        u = ramp(t, F(w), .2); k = eout(ramp(t, F(w) + .55, .25)); r = 16 * k * (1 if i else -1)
        if u > 0: put(fr, paper(420, 110, lambda q, s=s: (q.rectangle((0, 0, 419, 109), fill=(98, 72, 46)), q.text((210, 55), s, font=CT.font('mono', 54), fill=(240, 226, 200), anchor='mm'), q.line((0, 30, 419, 24), fill=(80, 58, 36), width=3), q.line((0, 84, 419, 90), fill=(80, 58, 36), width=3)), key=('sign', s)), x, y + 40 * k, u, r)
# ---------------------------------------------------------------- the campaign map: footprints, armies as crowds of dots, Roman shields
ROM, CAP, VES, THU, RHE, ALP, MUT, GAR, SILA = (12.5, 41.9), (14.25, 41.1), (14.43, 40.82), (16.4, 39.6), (15.95, 38.2), (10.2, 44.82), (10.9, 44.6), (15.85, 41.7), (15.25, 40.6)
NORTH = [(14.6, 40.9), (15.5, 41.4), (14.3, 42.1), (13.1, 43.3), (12.0, 44.1), (10.9, 44.7), ALP]; SOUTH = [ALP, (11.4, 44.4), (13.0, 43.1), (14.5, 41.8), (15.7, 40.7), (16.3, 39.7), (16.3, 39.0), RHE]
def trail(pts, t0, d, col=(240, 60, 50), a=1.):
    from map52 import bez
    B = bez(pts, 200)
    def f(o, t, S):
        u = ease(ramp(t, t0, d))
        if u <= 0: return
        q = S(B); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; e = u * L_[-1]; k = 0
        for v in np.arange(8, e, 25):
            x, y = np.interp(v, L_, q[:, 0]), np.interp(v, L_, q[:, 1]); x2, y2 = np.interp(v + 6, L_, q[:, 0]), np.interp(v + 6, L_, q[:, 1]); n = math.hypot(x2 - x, y2 - y) + 1e-6; dx, dy = (x2 - x) / n, (y2 - y) / n; k += 1; sg = 9 if k % 2 else -9; p = (int(x - dy * sg), int(y + dx * sg)); an = math.degrees(math.atan2(dy, dx)); c = tuple(float(z * a) for z in col[::-1])
            if -20 < p[0] < W + 20 and -20 < p[1] < H + 20: cv2.ellipse(o, p, (11, 6), an, 0, 360, (10, 10, 14), -1, cv2.LINE_AA); cv2.ellipse(o, p, (9, 4), an, 0, 360, c, -1, cv2.LINE_AA); cv2.circle(o, (int(p[0] - dx * 11), int(p[1] - dy * 11)), 4, c, -1, cv2.LINE_AA)
        if u < 1: x, y = np.interp(e, L_, q[:, 0]), np.interp(e, L_, q[:, 1]); cv2.circle(o, (int(x), int(y)), 14, (255, 255, 255), -1, cv2.LINE_AA)
    return f
def mob(ll, n, r, t0=0., col=(235, 58, 48), to=None, grey=None, grow=None, out=None):
    """an army: n dots in a round crowd, r px wide. to = (points, t, dur) it walks; grey = time it dies; grow = (n0, t, dur)"""
    from map52 import bez
    B = bez([ll] + list(to[0]), 80) if to else None; rs = np.random.RandomState(n)
    J = rs.rand(n, 2)
    def f(o, t, S):
        u = ramp(t, t0, .35)
        if u <= 0: return
        p = S(B[int(ease(ramp(t, to[1], to[2])) * (len(B) - 1))] if to else ll)[0]; m = n if not grow else int(lerp(grow[0], n, ease(ramp(t, grow[1], grow[2])))); R_ = r * math.sqrt(m / n) * eback(u); g = 0 if grey is None else ramp(t, grey, .6); c = lerp3(col, (92, 94, 100), g); k = 1 - (ramp(t, out, .6) if out is not None else 0)
        if k <= 0 or not (-300 < p[0] < W + 300 and -300 < p[1] < H + 300): return
        x0, y0 = int(p[0]) - 260, int(p[1]) - 260; a, b, c0, e = max(0, y0), min(H, y0 + 520), max(0, x0), min(W, x0 + 520)
        if b > a and e > c0: gl = np.exp(-((XX[a:b, c0:e] - p[0]) ** 2 + (YY[a:b, c0:e] - p[1]) ** 2) / (R_ * 1.25 + 8) ** 2)[..., None]; o[a:b, c0:e] += gl * np.float32(c[::-1]) * .55 * k * (1 - .7 * g)
        for i in range(m): an = i * 2.39996; rr = R_ * math.sqrt((i + .5) / m); x, y = p[0] + rr * math.cos(an) + 2 * math.sin(t * 3 + J[i, 0] * 9), p[1] + rr * math.sin(an) * .82 + 2 * math.sin(t * 2.6 + J[i, 1] * 9); cv2.circle(o, (int(x) + 1, int(y) + 2), 6, (12, 10, 14), -1, cv2.LINE_AA) if k > .5 else None; cv2.circle(o, (int(x), int(y)), 5, tuple(float(v * (.75 + .5 * J[i, 0]) * k) for v in c[::-1]), -1, cv2.LINE_AA) if k > .15 else None
    return f
fns = lambda *f: (lambda o, t, S: [g(o, t, S) for g in f])
LB = lambda s, ll, t=0., **k: dict(text=s, ll=ll, t=t, **k)
BL_ = lambda ll, t, s=(48, 72), **k: dict(ll=ll, t=t, col='cyan', size=s, **k)
def Mtoe(d, F): return Map50(d, 'south', [(0, 15.6, 39.2, 8.4, 4), (d, 15.7, 38.7, 5.8, 8)], {}, labels=[LB('ITALY', (16.25, 39.7), 0., size=52), LB('SICILY', (14.4, 37.75), .3, size=52, col='yellow')], fn=fns(mob(RHE, 90, 46, max(.3, F('southern')))), kick='THE SOUTHERN TIP OF ITALY', ev=[(max(.3, F('southern')), 'army', 'steps_soft')])
def Mclose(d, F): return Map50(d, 'south', [(0, 16., 38.9, 5.4, 6), (d, 16., 38.7, 4.6, 9)], {}, labels=[LB('SEA', (15.0, 38.8), 0., size=44), LB('SICILY', (14.7, 37.85), .2, size=46, col='yellow'), LB('ITALY', (16.72, 39.08), .1, size=42)], blocks=[BL_((16.15 + i * .16, 39.35 + (i % 2) * .08), .05 + i * .06) for i in range(5)], arrows=[dict(pts=[(16.35, 39.25), (16.25, 38.6)], t=.35, d=.8, col='cyan', w=34)], fn=fns(mob(RHE, 90, 50)), kick='CLOSING IN')
def Mthr(d, F): return Map50(d, 'med', [(0, 20, 42, 34, 3), (d, 24.6, 42.2, 19, 6)], dict(THR=.15), labels=[LB('THRACE', (25.6, 42.75), .3, size=60)], marks=[dict(text='BULGARIA TODAY', ll=(25.6, 41.6), t=max(.5, F('Bulgaria')), size=44, col='white', font='mono', sfx='tick_big')], kick='WHERE HE CAME FROM')
def Mves(d, F): (p, l), (q, m) = pin('Capua', CAP, .02, (90, -80), 'yellow'), pin('Vesuvius', VES, max(.7, d - .9), (90, 80), 'red'); return Map50(d, 'bay', [(0, 14.3, 40.98, 1.7, 3), (d, 14.32, 40.9, 1.35, 8)], {}, pins=[p, q], labels=[l, m], fn=fns(trail([CAP, (14.42, 41.0), VES], .1, max(.8, d - .7))), kick='THE FIRST ESCAPE', ev=[(.1, 'steps', 'steps', max(.8, d - .7))])
def Mnews(d, F):
    r = np.random.RandomState(8); P0 = [(x, y) for x, y in zip(r.uniform(13.2, 17.4, 90), r.uniform(39.4, 41.9, 90))]; P0 = [p for p in P0 if p[1] > 41.9 - (p[0] - 12.6) * .33 - .2 and p[1] < 42.4 - (p[0] - 14) * .42 and not (p[0] > 16.5 and p[1] < 40.75)][:60]; C0 = (15.2, 40.75)
    def f(o, t, S):
        A = S(np.array(P0)); c = S(C0)[0]
        for i, a in enumerate(A): u = ease(clamp((t - .15 - (i % 12) * .05) / 1.3)); x, y = lerp(a[0], c[0], u), lerp(a[1], c[1], u); cv2.circle(o, (int(x), int(y)), 9, (20, 24, 40), -1, cv2.LINE_AA); cv2.circle(o, (int(x), int(y)), 7, (40, int(150 + 60 * (i % 2)), 255), -1, cv2.LINE_AA)
    return Map50(d, 'south', [(0, 15.3, 40.7, 6.0, 3), (d, 15.3, 40.7, 5.0, 7)], {}, fn=fns(f, mob(C0, 110, 60, .5, grow=(10, .6, 1.2))), kick='THE NEWS SPREADS', ev=[(.15, 'dots', 'steps_soft'), (.9, 'army', 'counter', .7)])
def Marmy(d, F): return Map50(d, 'south', [(0, 15.7, 40.2, 6.4, 3), (d, 15.7, 40.1, 5.2, 8)], {}, fn=fns(mob((15.9, 40.35), 240, 120, 0., grow=(90, .1, 1.4))), labels=[LB('THE ARMY OF SPARTACUS', (15.9, 41.0), .4, size=40)], kick='72 BC', ev=[(.1, 'army', 'steps_soft')])
def Mnorth(d, F): return Map50(d, 'italy', [(0, 12.8, 42.6, 19, 4), (d, 12.4, 43.0, 17.5, 7)], {}, labels=[LB('OUT OF ITALY', (14.6, 45.75), .8, size=40, col='yellow')], arrows=[dict(pts=[(15.6, 40.8), (13.6, 42.7), (11.4, 44.5), (9.4, 45.8)], t=.2, d=1.1, col='red', w=46)], fn=fns(mob((15.9, 40.4), 120, 46)), kick='WHAT SPARTACUS WANTED')
def Mstay(d, F):
    c = [(16.0 + 1.15 * math.cos(a), 40.35 + .72 * math.sin(a)) for a in np.linspace(.4, 5.9, 14)]
    return Map50(d, 'italy', [(0, 14.8, 40.9, 9, 4), (d, 15.4, 40.6, 7.2, 8)], {}, arrows=[dict(pts=c, t=.15, d=1.4, col='orange', w=40)], fn=fns(mob((15.95, 40.35), 80, 40, col=(255, 140, 30))), kick='WHAT CRIXUS WANTED', marks=[dict(text='STAY AND PLUNDER', ll=(16.0, 39.3), t=max(.6, F('plunder') - .1) if 'plunder' in TXT['L032'] else .8, size=52, col='orange', font='mono', sfx='tick_big')])
def Mcons(d, F): (p, l) = pin('Rome', ROM, .02, (-90, -80), 'cyan'); return Map50(d, 'italy', [(0, 13.3, 41.9, 10, 4), (d, 13.9, 41.9, 8.4, 8)], {}, pins=[p], labels=[l], arrows=[dict(pts=[ROM, (13.8, 42.0), (15.2, 41.75)], t=.2, d=1.2, col='cyan', w=40), dict(pts=[ROM, (13.0, 42.7), (14.0, 42.6)], t=.5, d=1.2, col='cyan', w=40)], fn=fns(mob((15.6, 40.8), 130, 52)), kick='BOTH CONSULS MARCH')
def Mcrix(d, F):
    a = F('caught') if 'caught' in TXT['L035'] else .5; R_ = [(GAR[0] + .62 * math.cos(k), GAR[1] + .42 * math.sin(k)) for k in np.linspace(2.7, 5.3, 7)]
    return Map50(d, 'south', [(0, 15.6, 41.2, 5.2, 4), (d, 15.7, 41.4, 3.8, 8)], {}, blocks=[BL_(q, a + i * .08, (44, 66)) for i, q in enumerate(R_)], fn=fns(mob(GAR, 60, 34, 0., (255, 140, 30))), labels=[LB('CRIXUS', (GAR[0], GAR[1] - .16), 0., size=38, col='orange')], kick='BY THE ADRIATIC')
def Mbeat(d, F):
    P = [((13.9, 42.3), .25), ((13.2, 43.3), .85)]
    def f(o, t, S):
        from map52 import shield
        for (ll, t0) in P:
            c = S(ll)[0]; u = clamp((t - t0) / .7)
            for i in range(9): a = i * .7; k = 190 * eout(u); shield(o, c[0] + (i % 3 - 1) * 46 + k * math.cos(a), c[1] + (i // 3 - 1) * 52 + k * math.sin(a), 38, 56, lerp3(CY, (60, 66, 74), u)[::-1])
    return Map50(d, 'italy', [(0, 14, 42.2, 9, 4), (d, 13.6, 42.7, 7.6, 8)], {}, fn=fns(f, mob((15.4, 41.1), 130, 52, to=([(14.4, 42.0), (13.9, 42.3), (13.2, 43.3)], 0., 1.0))), kick='ONE, THEN THE OTHER', ev=[(.25, 'hit1', 'hit'), (.85, 'hit2', 'boom')])
def Mmarch(d, F): return Map50(d, 'italy', [(0, 13.6, 42.0, 11, 5), (d, 11.4, 44.0, 11, 14)], {}, labels=[LB('THE ALPS', (11.9, 45.9), .6, size=50), LB('ITALY', (12.6, 42.2), .1, size=50)], fn=fns(trail(NORTH, .1, max(1.2, d - .3))), kick='NORTH', ev=[(.1, 'steps', 'steps', max(1.2, d - .3))])
def Mgov(d, F):
    a = F('tried') if 'tried' in TXT['L040'] else d - .8
    return Map50(d, 'italy', [(0, 11.4, 44.4, 7.6, 6), (d, 11.0, 44.6, 6.4, 12)], {}, blocks=[BL_((10.35 + (i % 5) * .22, 44.75 + (i // 5) * .28), .1 + i * .05) for i in range(10)], marks=[dict(text='10,000 MEN', ll=(10.8, 45.55), t=max(.4, F('ten') - .1), size=80, col='cyan')], fn=fns(mob((13.0, 43.4), 130, 54, to=([(12.0, 44.1), (11.7, 44.3)], .2, max(1., d - .5)))), kick='THE LAST ARMY IN THE WAY')
def Mwhere(d, F): return Map50(d, 'italy', [(0, 10.5, 44.9, 6, 8), (d, 10.2, 45.2, 5, 12)], {}, fn=fns(trail(NORTH, -9, .1), mob(ALP, 130, 56)), labels=[LB('NORTHERN ITALY', (11.9, 44.0), .1, size=40), LB('THE ALPS', (11.4, 46.2), 0., size=54), LB('SPARTACUS', (ALP[0] - .1, ALP[1] - .42), .05, size=44)], ev=[(.05, 'here', 'hit')])
def Mrich(d, F): return Map50(d, 'med', [(0, 11.5, 43.6, 15, 4), (d, 12.8, 42.4, 22, 7)], dict(ITA=.1), labels=[LB('A RICH COUNTRY', (13.6, 42.6), .2, size=64, col='yellow')], fn=fns(mob(ALP, 60, 34)), ev=[(.1, 'rich', 'coins')])
def Mroads(d, F):
    a, b = max(.05, F('Gaul') - .1), F('Thrace') - .1
    return Map50(d, 'med', [(0, 12, 45.2, 30, 5), (d, 13.5, 44.4, 36, 8)], dict(GAU=a, THR=b), labels=[LB('GAUL', (2.0, 47.4), a + .1, size=60, col='orange'), LB('FRANCE TODAY', (1.6, 45.3), a + .2, size=34), LB('BULGARIA TODAY', (26.4, 41.0), b + .2, size=34), LB('ITALY', (13.2, 42.6), 0., size=44), LB('THRACE', (26.0, 42.2), b + .1, size=60)], arrows=[dict(pts=[ALP, (7.4, 46.0), (5.4, 46.3)], t=a, d=.7, col='yellow', w=40), dict(pts=[ALP, (14.2, 46.4), (19.5, 45.0), (22.6, 43.6)], t=b, d=.8, col='yellow', w=40)], fn=fns(mob(ALP, 60, 34)), marks=[dict(text='HOME', ll=(15, 48.6), t=F('home') - .05, size=110, col='yellow')], kick='THE WAY OUT')
def Mwhy(d, F):
    a, b = F('why'), F('when'); return Map50(d, 'italy', [(0, 11.2, 44.4, 8.6, 6), (d, 10.8, 44.8, 7.2, 8)], {}, fn=fns(trail(NORTH, -9, .1, (190, 66, 56), .9), mob(ALP, 130, 52)), marks=[dict(text='WHY?', ll=(9.0, 43.5), t=a - .05, size=120), dict(text='WHEN?', ll=(12.95, 44.2), t=F('exactly') - .05, size=120)], kick='NOBODY KNOWS FOR SURE')
def Mturn(d, F):
    c = F('turned') - .5
    return Map50(d, 'italy', [(0, 11.2, 44.6, 8.6, 6), (max(.5, c), 11.0, 44.7, 8.0, 8), (d, 13.2, 42.9, 11.5, 8)], {}, fn=fns(trail(NORTH, -9, .1, (150, 70, 62), .8), trail(SOUTH[:6], c, max(.9, d - c)), mob(ALP, 130, 52, to=(SOUTH[1:6], c, max(.9, d - c)))), kick='THE TURN SOUTH', ev=[(c, 'steps', 'steps', max(.9, d - c - .1))])
def Mpress(d, F): return Map50(d, 'south', [(0, 16.0, 39.9, 6.4, 5), (d, 16.0, 38.8, 5.0, 9)], {}, blocks=[BL_((15.6 + i * .24, 40.55 + (i % 2) * .1), .03 * i) for i in range(6)], arrows=[dict(pts=[(16.2, 40.4), (16.4, 39.7), (16.3, 38.9)], t=.2, d=max(.9, d - .8), col='cyan', w=52)], fn=fns(mob((16.3, 39.6), 180, 66, to=([(16.35, 39.0), RHE], .1, max(1., d - .5)))), kick='THE TOE OF ITALY', ev=[(.1, 'march', 'steps')])
def fires(P):
    def f(o, t, S):
        for ll, t0, s in P:
            u = ramp(t, t0, .4)
            if u <= 0: continue
            x, y = S(ll)[0]; k = u * (.85 + .15 * math.sin(t * 11 + ll[0])); g = np.exp(-(((XX - x) / (70 * s)) ** 2 + ((YY - y) / (85 * s)) ** 2))[..., None]; o += g * np.float32([20, 110, 255]) * .9 * k
            for w1, h1, c in ((52, 130, (20, 30, 215)), (36, 92, (20, 110, 255)), (18, 50, (150, 235, 255))): wv = 5 * math.sin(t * 9 + w1); poly(o, [(x - w1 * s, y), (x - w1 * .7 * s, y - h1 * .5 * s * k), (x + wv, y - h1 * s * k), (x + w1 * .7 * s, y - h1 * .45 * s * k), (x + w1 * s, y)], c[::-1])
    return f
def Msic(d, F):
    a = F('risen') if 'risen' in TXT['L057'] else F('twice') - .5; b = F('twice')
    return Map50(d, 'south', [(0, 14.6, 38.0, 6.0, 5), (d, 14.4, 37.8, 5.0, 9)], dict(SIC=0.), labels=[LB('SICILY', (14.2, 38.35), 0., size=56, col='yellow'), LB('FIRST SLAVE WAR', (14.75, 37.25), a + .1, size=34), LB('SECOND SLAVE WAR', (13.2, 37.4), b + .1, size=34)], fn=fns(fires([((14.75, 37.45), a, 1.2), ((13.2, 37.6), b, 1.2)]), mob(RHE, 120, 48)), kick='IT HAD RISEN BEFORE', ev=[(a, 'fire', 'fire_on'), (b, 'fire2', 'fire_on')])
def Mcil(d, F):
    r = [[(34, 36.2), (30, 35.4), (24, 34.6), (18, 36.5), RHE], [(34, 36.2), (31, 34), (28, 33), (22, 34)], [(34, 36.2), (28, 36), (25.5, 38), (24.6, 40)], [(24, 34.6), (14, 35.3), (8, 38.5), (4, 41)]]
    return Map50(d, 'med', [(0, 28, 37.5, 24, 4), (d, 22, 38, 38, 6)], dict(CIL=.05), labels=[LB('CILICIA', (34.2, 38.3), .1, size=54, col='yellow')], dots=[dict(pts=q, t=.4 + i * .2, d=1.4, col='yellow') for i, q in enumerate(r)], marks=[dict(text='TURKEY TODAY', ll=(33.6, 40.0), t=.7, size=44, col='white', font='mono', sfx='tick_big')], kick='PIRATE WATERS')
def Mcur(d, F):
    a = F('current') if 'current' in TXT['L067'] else .2
    return Map50(d, 'south', [(0, 15.7, 38.25, 2.4, 4), (d, 15.68, 38.22, 2.0, 8)], dict(SIC=0.), arrows=[dict(pts=[(15.55, 38.75), (15.62, 38.35), (15.62, 38.15), (15.5, 37.75)], t=max(.1, a - .3), d=.8, col='cyan', w=46), dict(pts=[(15.95, 38.2), (15.75, 38.2)], t=.05, d=.5, col='red', w=26, out=a + .3)], labels=[LB('SICILY', (15.1, 38.05), 0., size=48, col='yellow'), LB('ITALY', (16.1, 38.45), 0., size=48)], kick='THE STRAIT', marks=[dict(text='TOO STRONG', ll=(16.28, 37.92), t=F('strong') - .1, size=84, col='yellow')])
def wall(t0, d, th=16):
    A, B = (16.18, 38.90), (16.62, 38.83)
    def f(o, t, S):
        u = eout(ramp(t, t0, d))
        if u <= 0: return
        a, b = S(A)[0], S(B)[0]; b = a + (b - a) * u; n = max(2, int(np.hypot(*(b - a)) / 26)); cv2.line(o, (int(a[0]), int(a[1]) + th // 2), (int(b[0]), int(b[1]) + th // 2), (14, 14, 18), th + 8, cv2.LINE_AA); cv2.line(o, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), CY[::-1], th, cv2.LINE_AA)
        for i in range(n + 1): p = a + (b - a) * i / n; poly(o, [(p[0] - 8, p[1]), (p[0] - 8, p[1] - 34), (p[0], p[1] - 46), (p[0] + 8, p[1] - 34), (p[0] + 8, p[1])], (240, 244, 248))
    return f
def Mwall(d, F): return Map50(d, 'south', [(0, 16.2, 38.8, 3.4, 4), (d, 16.25, 38.7, 2.8, 8)], {}, fn=fns(mob((16.05, 38.35), 150, 60), wall(.15, max(.8, d - .8))), labels=[LB('SEA', (15.45, 38.95), 0., size=44), LB('SEA', (17.0, 38.6), 0., size=44)], blocks=[BL_((16.2 + i * .12, 39.05), .1 + i * .08, (44, 66)) for i in range(4)], kick='FROM SEA TO SEA', ev=[(.15, 'wall', 'hammer', max(.8, d - .8)), (d - .5, 'close', 'thud')])
def Mtrap(d, F): return Map50(d, 'south', [(0, 16.35, 38.62, 2.6, 8), (d, 16.35, 38.6, 2.3, 10)], {}, fn=fns(mob((16.05, 38.35), 150, 62), wall(0., .18, 26)), marks=[dict(text='SHUT IN', ll=(16.85, 38.22), t=max(.4, F('shut') - .05), size=96, col='yellow')], ev=[(.05, 'gate', 'gate')])
def Mtwo(d, F):
    a, b = .2, 1.1
    return Map50(d, 'med', [(0, 14, 41, 34, 4), (d, 12.5, 41, 40, 7)], {}, arrows=[dict(pts=[(24, 41.4), (20.5, 40.9), (17.6, 40.7)], t=a, d=1.1, col='cyan', w=40), dict(pts=[(-3, 41.5), (3, 43.3), (8.5, 44.6), (12.3, 42.6)], t=b, d=1.2, col='cyan', w=40)], labels=[LB('FROM SPAIN', (3.0, 45.6), b, size=42), LB('ITALY', (12.4, 39.6), 0., size=44), LB('FROM THE EAST', (24.5, 43.2), a, size=42)], fn=fns(mob((16.0, 40.2), 90, 36)), kick='ROME CALLS TWO MORE ARMIES', ev=[(a, 'horn', 'horn'), (b, 'horn2', 'horn')])
def Mlose(d, F): a = F('destroyed') - .1; return Map50(d, 'south', [(0, 15.6, 40.3, 4.4, 5), (d, 15.5, 40.3, 3.6, 9)], {}, fn=fns(mob((16.0, 40.2), 150, 62), mob((15.25, 40.4), 80, 44, 0., (255, 140, 30), grey=a)), blocks=[BL_((15.25 + .42 * math.cos(k), 40.4 + .30 * math.sin(k)), .15 + i * .07, (42, 64)) for i, k in enumerate(np.linspace(.6, 5.6, 6))], kick='ANOTHER PIECE GONE', ev=[(a, 'gone', 'boom')])
def Mback(d, F): return Map50(d, 'south', [(0, 15.55, 40.6, 4.6, 5), (d, 15.4, 40.65, 3.8, 8)], {}, labels=[LB('CRASSUS', (15.75, 40.98), .3, size=48, col='cyan'), LB('SPARTACUS', (16.55, 40.42), .4, size=48)], fn=fns(mob((16.25, 40.0), 150, 58, 0., to=([(16.2, 40.2), (15.95, 40.28), (15.75, 40.25)], .15, max(.9, d - .5)))), blocks=[BL_((14.95 + (i % 3) * .17, 40.95 + (i // 3) * .2), .1 + i * .06) for i in range(6)], arrows=[dict(pts=[(15.55, 40.25), (15.42, 40.42), (15.3, 40.58), (15.2, 40.75)], t=.2, d=.9, col='yellow', w=44)], kick='BACK TO FACE CRASSUS', ev=[(.15, 'turn', 'steps', max(.9, d - .6))])
def Mwhere(d, F): return Map50(d, 'italy', [(0, 12.9, 42.6, 9.0, 5), (d, 12.9, 42.7, 8.0, 8)], {}, labels=[LB('ITALY', (14.35, 41.55), 0., size=52)], fn=fns(mob((12.4, 43.3), 130, 52)), marks=[dict(text='?', ll=(10.4, 41.4), t=.25, size=190, col='yellow'), dict(text='?', ll=(15.2, 43.4), t=.5, size=190, col='yellow')], kick='WHERE NOW?')
def Mlast(d, F): (p, l) = pin('Upper Silarus', SILA, max(.4, F('southern') - .1), (100, -90), 'yellow'); return Map50(d, 'south', [(0, 15.4, 40.3, 6, 4), (d, 15.3, 40.5, 4.2, 8)], {}, pins=[p], labels=[l], fn=fns(mob((15.6, 40.25), 150, 58, 0.)), blocks=[BL_((14.95 + (i % 3) * .17, 40.95 + (i // 3) * .2), .3 + i * .06) for i in range(6)], kick='EARLY 71 BC')
def Mapp(d, F):
    P = [ROM, (12.75, 41.65), (13.25, 41.3), (13.6, 41.27), (13.9, 41.17), CAP]; (p, l), (q, m) = pin('Rome', ROM, .02, (-190, 60), 'cyan'), pin('Capua', CAP, .1, (90, 80), 'yellow'); from map52 import bez; B = bez(P, 150)
    def f(o, t, S):
        q_ = S(B); u = ramp(t, .2, max(1.4, d - .8)); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q_, axis=0).T))]; cv2.polylines(o, [np.round(q_ * 8).astype(np.int32)], False, (120, 130, 140), 6, cv2.LINE_AA, 3); g = np.zeros((H // 4, W // 4, 3), np.uint8); D_ = []
        for v in np.arange(0, L_[-1] * u, 21): x, y = np.interp(v, L_, q_[:, 0]), np.interp(v, L_, q_[:, 1]); D_.append((x, y)); cv2.circle(g, (int(x / 4), int(y / 4)), 3, (40, 130, 255), -1)
        o += cv2.resize(cv2.GaussianBlur(g, (0, 0), 5), (W, H)).astype(np.float32) * 1.4; [cv2.circle(o, (int(x), int(y)), 5, (170, 225, 255), -1, cv2.LINE_AA) for x, y in D_]
    return Map50(d, 'italy', [(0, 13.4, 41.5, 3.6, 4), (d, 13.4, 41.48, 3.1, 8)], {}, pins=[p, q], labels=[l, m], fn=f, kick='THE ROAD FROM ROME TO CAPUA', ev=[(.2 + i * .5, 'bell', 'bell') for i in range(max(2, int((d - .8) / .5)))])
def Mpomp(d, F): return Map50(d, 'italy', [(0, 13.0, 42.4, 9, 5), (d, 12.2, 43.0, 7.4, 8)], {}, blocks=[BL_((11.1 + (i % 4) * .28, 43.7 + (i // 4) * .3), .05 * i) for i in range(8)], marks=[dict(text='POMPEY', ll=(9.9, 43.1), t=max(.4, F('Pompey') - .1), size=80, col='cyan')], fn=fns(mob((14.4, 41.6), 60, 36, 0., (200, 92, 84), to=([(13.0, 42.7), (11.8, 43.4)], .1, max(.8, d - .5)), grey=d - .35)), kick='5,000 RUN NORTH', ev=[(.1, 'run', 'steps_run')])
# ---------------------------------------------------------------- the scenes, line by line
OPEN4 = PCH([None] * 4, True)
def subside(fr, t, F, x): subbtn(fr, t, F, x)
VOW = [n if os.path.exists(bgp(n)) else m for n, m in (('vow1', 'sp_speaks'), ('vow2', 'h_breath'))]
SC = {
 'L001': [(0, FA('L001', L, [('kitchen', 1, 'HE BEAT ROME WITH', 'kitchen knives', Y)], punch=('kitchen',))), ('And', FA('L001', RT, [('more', 1, 'IT TOOK', 'more than Rome', RED)], 'red', punch=('more',))), (6.32, M_('waves', st=.05, sfx='waves'))],
 'L002': [(0, Mtoe), ('Tens', M_('beach_wide', PLC('The toe of Italy', 'Southern Italy'), BK('thousands', 'Tens of ', 'thousands'), sfx='steps_soft')), ('stand', M_('beach_wide', TG('freezing', 'WINTER, 72 BC'), z=1.75, cx=.4, cy=.55, st=1.6))],
 'L003': [(0, P_('strait', PLC('Sicily', 'Across the Strait of Messina', 'Sicily'), mv='truck_right')), ('Behind', M_('ridge', sfx='f_horn')), ('closing', Mclose)],
 'L004': [(0, M_('emptysea', PLC('Strait of Messina', 'Between Italy and Sicily'), BK("don't", 'Not one ', 'ship'), sfx='waves')), ('Their', Xpaid)],
 'L005': [(0, M_('knife_hand', PLC('Capua', 'Southern Italy, near Naples'), st=.05, sfx='knife')), ('kitchen', M_('knife_hand', z=1.8, cx=.5, cy=.55, st=2.2, sfx='knife'))],
 'L006': [(0, FA('L006', L, [('army', 1, 'HE BEAT', 'army after army', Y), ('open', 1, 'HE HAD', 'an open road home', Y)])), ('So', FA('L006', RT, [('destroyed', 1, 'SO WHO DESTROYED', 'Spartacus?', RED)], 'red', OPEN4, [('who', 'motif:chain', 'chain_soft')], ('destroyed',)))],
 'L007': [('Thrace', 'CONT'), ('Thrace', Mthr), ('One', CARD('ai_spartacus', 1.0, 'THE MAN ROME FEARED', '', 'Spartacus', [(1.5, 'BORN IN THRACE, BULGARIA TODAY'), ('soldier', 'APPIAN: HE FOUGHT FOR ROME')], 'AI PORTRAIT: NO REAL ONE SURVIVES', cy=.0, bg=bgp('thrace')))],
 'L008': [(0, P_('sold', BK('sold', 'Rome ', 'sold him'), sfx='chain_soft')), ('He', M_('yard', PLC('Capua', 'Southern Italy, near Naples', 'Capua'), sfx='walla')), ('taught', A_('gladiator_mosaic', 'ROMAN MOSAIC, WIKIMEDIA COMMONS', tag='REAL ROMAN MOSAIC', f=(.5, .5))), ('for', D_('yard', .5, .86, 1.9, sfx='walla'))],
 'L009': [(0, A_('spartacus_vogel', 'HERMANN VOGEL, 1882, PUBLIC DOMAIN', tag='A LATER DRAWING', f=(.5, .4))), ('But', CARD('ai_plutarch', 'Greek', 'WHO TELLS US THIS STORY', '', 'Plutarch', [('Plutarch', 'GREEK WRITER, ABOUT 100 AD'), ('smarter', 'OUR MAIN SOURCE ON SPARTACUS')], 'AI PORTRAIT: NO REAL ONE SURVIVES', side=1, cy=.0, bg=bgp('tablet'))), ('smarter', M_('sp_thinks', BK('smarter', 'Smarter than ', 'his luck'), st=1.2)), ('more', D_('sp_thinks', .5, .36, 1.9, BK('more', 'More like ', 'a Greek')))],
 'L010': [(0, X200), ('planned', P_('whisper', PLC('Capua', 'The gladiator school'), sfx='hush')), ('And', P_('informer', BK('talked', 'Somebody ', 'talked'), sfx='hush'))],
 'L011': [(0, FA('L011', L, [('sold', 1, 'BEFORE IT STARTED', 'sold out', RED)], 'red', punch=('sold',))), (4.0, FA('L011', RT, [('last', 1, 'NOT', 'the last time', Y)], 'red', PCH(['wouldn\'t', None, None, None], True), [("wouldn't", 'motif:chain', 'link_snap')]))],
 'L012': [(0, P_('corridor', PLC('Capua', 'The gladiator school'), BK('time', 'No time for ', 'a plan'), sfx='steps_run')), ('They', M_('kitchen', sfx='steps_run'))],
 'L013': [(0, X78), ('their', M_('breakout', sfx='f_clash')), ('cleavers', P_('spit', lambda F: R(max(.1, F('roasting')), .665, .45, .13, .10, 'yellow'), sfx='knife'))],
 'L014': [(0, P_('wagon', PLC('Outside Capua', 'Southern Italy'), BK('weapons', "Gladiators' ", 'weapons'), mv='truck_right', sfx='cart')), ('and', M_('arming', BK('helped', 'They helped ', 'themselves'), sfx='sword'))],
 'L015': [(0, Mves), ('The', M_('vesuvius', PLC('Mount Vesuvius', 'Near Naples, Italy'), sfx='f_wind'))],
 'L016': [(0, P_('path', BK('one', 'One path ', 'up'), mv='crane_up')), ('Which', M_('vesuvius', BK('one', 'One way ', 'down'), z=1.6, cx=.42, cy=.42, st=1.2, sfx='hit'))],
 'L017': [('It', 'CONT'), ('It', P_('camp_below', PLC('Foot of Vesuvius', 'Near Naples, Italy'), BK('three', '3,000 ', 'Romans'), sfx='steps_soft')), ('who', Xcork)],
 'L018': [(0, P_('hunger', PLC('Top of Vesuvius', 'Near Naples, Italy'), BK('no', 'No ', 'food'))), ('behind', P_('cliffstone', sfx='pebble', mv='crane_up'))],
 'L019': [(0, P_('vine_hand', BK('vines', 'Wild ', 'vines'), sfx='rustle'))],
 'L020': [(0, lambda d, F: LongShot(d, F))], 'L021': None,
 'L022': [(0, Xback), ('Why', M_('descent1', BK('cliff', 'Why guard ', 'a cliff?'), st=1.5, sfx='f_wind')), ('came', M_('romans_flee', BK('behind', 'From ', 'behind', off=.0), sfx='f_warcry')), ('took', Kstat('They took ', 'the whole camp', bg=bgp('romans_flee'), dim=.3))],
 'L023': [(0, FA('L023', L, [('arrest', 1, 'SENT TO ARREST', 'some runaways', Y)])), ('The', FA('L023', RT, [('tents', 1, 'THEY GOT', 'the tents', Y)], 'warm', PIC('helmet_spit', 'ended'), [('ended', 'photo', 'paper_pin')], ('tents',)))],
 'L024': [(0, Xcmd), ('they', P_('whitehorse', BK('horse', 'Even his ', 'horse'), sfx='f_neigh'))],
 'L025': [(0, Mnews), ('Farm', P_('fields', PLC('Southern Italy', 'Farms around Vesuvius'), BK('walked', 'Slaves ', 'walked out'), mv='truck_left', sfx='steps_soft')), ('Shepherds', P_('shepherds', BK('hills', 'Shepherds ', 'joined them'), mv='truck_right', sfx='steps_soft'))],
 'L026': [(0, M_('seventy', TG('Appian', 'APPIAN, GREEK HISTORIAN'), sfx='walla')), ('grew', Cnt('ONE ANCIENT WRITER SAYS', 70000, 'MEN, FROM 78', 'grew', bg=bgp('seventy'), dim=.16, start=78, dc=1.3))],
 'L027': [(0, Marmy), ('All', P_('coins', mv='push_diag', sfx='coins')), ('shared', Xequal)],
 'L028': [(0, P_('gold_ban', BK('gold', 'No gold. ', 'No silver.', off=.1), sfx='coins')), ('What', Kstat('Iron and brass, ', 'not gold', bg=bgp('forge'), dim=.3)), ('for', P_('forge', sfx='hammer'))],
 'L029': [(0, FA('L029', L, [('Equal', 1, 'EQUAL PAY, NO GOLD', 'one rule', Y)])), ('For', FA('L029', RT, [('property', 1, 'A YEAR BEFORE', 'property', RED)], 'warm', PIC('collar', 'property'), [('property', 'photo', 'paper_pin')])), ('imagine', FA('L029', L, [], 'warm', punch=('that',)))],
 'L030': [(0, P_('torch_leaves', lambda F: bright(1.9), sfx='hush', mv='dolly_out'))],
 'L031': [('fighter', 'CONT'), ('fighter', CARD('ai_crixus', .55, 'HIS SECOND IN COMMAND', '', 'Crixus', [('Gaul', 'FROM GAUL, FRANCE TODAY'), ('called', 'A GLADIATOR, LIKE SPARTACUS')], 'AI PORTRAIT: NO REAL ONE SURVIVES', col=(255, 140, 40), cy=.0, bg=bgp('crixus'))), ('The', M_('quarrel', sfx='hush'))],
 'L032': [(0, M_('crixus', CHP('ai_crixus', 'CRIXUS', 'WANTS TO STAY'), sfx='sword')), ('Spartacus', Mnorth), ('Crixus', Mstay)],
 'L033': [(0, M_('crixus_leaves', BK('left', 'And ', 'left', off=-.45), sfx='steps'))],
 'L034': [(0, Kstat('Now Rome was ', 'serious', bg=bgp('consuls'), dim=.16)), ('In', P_('consuls', PLC('The road from Rome', 'Central Italy'), BK('consuls', 'Both ', 'consuls'), sfx='f_horn')), ('two', D_('consuls', .5, .38, 1.8, sfx='whoosh_cut')), ('marched', Mcons)],
 'L035': [(0, Mcrix), ('Adriatic', P_('garganus', PLC('Mount Garganus', 'Adriatic coast, Italy'), sfx='f_horn', mv='truck_left')), ('killed', P_('fallen_torch', BK('killed', 'Crixus is ', 'dead'), sfx='f_clash'))],
 'L036': [(0, M_('charge', PLC('Central Italy', '72 BC'), sfx='f_warcry')), ('one', Mbeat), ('beat', M_('clash', sfx='f_clash'))],
 'L037': [(0, P_('sp_pyre', BK('quarrelled', 'They had ', 'quarrelled'), sfx='hush')), ('But', P_('pyre', BK('funeral', 'A funeral ', 'for Crixus'), sfx='fire_on', mv='crane_up')), ('According', X300), ("Crixus's", D_('sp_pyre', .5, .38, 1.9, sfx='hush'))],
 'L038': [(0, FA('L038', L, [('leave', 1, 'THE FILMS', 'leave that out', Y)])), ('He', FA('L038', RT, [('freedom', 1, 'HE FOUGHT FOR', 'freedom', Y), ('terrible', 1, 'AND HE COULD BE', 'terrible', RED)], 'red', PIC('marblemask', 'fighting'), [('fighting', 'photo', 'paper_pin')], ('terrible',)))],
 'L039': [(0, Mmarch), ('with', P_('march_north', PLC('Northern Italy', 'Toward the Alps'), BK('Alps', 'Toward ', 'the Alps'), sfx='steps', mv='crane_up'))],
 'L040': [(0, Mgov), ('tried', M_('river_battle', PLC('Mutina', 'Modena, Northern Italy'), sfx='splash')), ('He', M_('river_battle', BK('too', 'Beaten ', 'too', off=.0), z=1.7, cx=.6, cy=.5, st=2.0, sfx='f_clash'))],
 'L041': [(.5, 'CONT'), (.5, Mwhere)],
 'L042': [(0, D_('pass_wide', .5, .42, 1.6, PLC('The Alps', 'The edge of Italy'), BK('no', 'No army ', 'in front'), sfx='f_wind')), ('Beyond', P_('roads', TG('way', 'THE WAY OUT'), sfx='f_wind')), ('To', Mroads)],
 'L043': [(0, M_('yard', BK('sand', 'A slave ', 'on the sand'), z=1.35, cx=.5, cy=.5, st=1.0, sfx='chain_soft')), ('All', M_('ridge_back', PLC('The Alps', 'The way home'), sfx='f_wind', mv='dolly_in')), ('now', M_('ridge_back', BK('walk', '', 'Walk.', off=.0), z=1.7, cx=.5, cy=.45, st=2.0))],
 'L044': [(0, M_('army_no', sfx='hush'))],
 'L045': [(0, M_('sp_turns', st=.1, sfx='hush')), ('confident', D_('army_no', .3, .42, 1.8, BK('listen', "They wouldn't ", 'listen'), sfx='walla')), ('Italy', Mrich), ('wanted', P_('loot', BK('more', 'They wanted ', 'more'), sfx='coins'))],
 'L046': [(0, Mwhy), ('But', Mturn)],
 'L047': [(0, FA('L047', L, [('wide', 1, 'THE DOOR WAS', 'wide open', Y)])), ('and', FA('L047', RT, [('people', 1, 'TURNED BY', 'his own people', RED)], 'red', PCH([0, 0, 'turned', None]), [('turned', 'motif:chain', 'link_snap')], ('turned',))), ("That's", FA('L047', L, [("can't", 1, 'THE MOMENT', "I can't get past", Y)], 'red'))],
 'L048': [(0, M_('waves', st=.9, z=1.25, cx=.5, cy=.5, sfx='waves')), ('where', Mwhere)],
 'L049': [(0, FA('L049', L, [('films', 1, 'THE PARTS', 'the films skip', Y)], 'warm', subside, [('subscribe', 'subscribe', 'pop')])), ('It', P_('filmburn', BK('darker', 'It gets ', 'darker'), sfx='fire_on'))],
 'L050': [('wanted', 'CONT'), ('wanted', P_('senate', PLC('Rome', 'The Senate'), BK('wanted', 'Nobody ', 'wanted it'), sfx='walla', mv='truck_right')), ('Losing', D_('senate', .5, .5, 1.8, BK('career', 'The end of ', 'a career', off=-.75), sfx='walla'))],
 'L051': [(0, P_('crassus_step', PLC('Rome', 'The Senate'), sfx='steps')), ('Marcus', CARD('crassus_bust', 'Crassus', 'THE RICHEST MAN IN ROME', 'Marcus ', 'Crassus', [('Crassus', 'MONEY: MORE THAN ANYONE'), (3.2, 'HIS TEST OF WEALTH: AN ARMY')], 'FOLLOWING HADRIAN, CC BY-SA 2.0')), ('nobody', M_('crassus', BK('pay', 'Can you ', 'buy an army?'), sfx='coins'))],
 'L052': [(0, Kstat('It began with ', 'a disgrace', bg=bgp('retreat'), dim=.42)), ('One', M_('crassus_angry', TG('against', 'AGAINST ORDERS', 'red'), sfx='flag')), ('some', P_('shields_grass', BK('ran', 'They dropped them and ', 'ran'), sfx='f_slam', mv='truck_left'))],
 'L053': [(0, M_('crassus_angry', BK('punishment', 'An ancient ', 'punishment', off=-1.0), z=1.35, cx=.62, cy=.4, st=2.3, sfx='drum')), ('He', X500), ('groups', P_('tens', sfx='drum', mv='crane_up'))],
 'L054': [(0, P_('lots_pot', BK('drew', 'They drew ', 'lots'), sfx='sticks')), ('One', Xten), ('front', P_('decim_backs', BK('whole', 'The army ', 'watched'), sfx='drum', mv='dolly_out'))],
 'L055': [(0, FA('L055', L, [('afraid', 1, 'HIS OWN MEN', 'were afraid', Y)], 'cold')), ('Crassus', FA('L055', RT, [('Crassus', 1, 'MORE THAN SPARTACUS', 'they feared him', RED)], 'cold', PIC('lots_cup', 'than'), [('than', 'photo', 'paper_pin')], ('Crassus',)))],
 'L056': [(0, M_('ridge', PLC('The toe of Italy', 'Bruttium, Calabria today'), z=1.5, cx=.72, cy=.42, st=1.2, sfx='march')), ('further', P_('retreat', BK('further', 'Further ', 'south'), sfx='steps', mv='truck_left')), ('down', Mpress)],
 'L057': [(0, D_('strait', .5, .45, 1.9, BK('more', 'One more ', 'idea'))), ('Sicily', P_('sicily', PLC('Sicily', 'The big island off Italy'), sfx='waves')), ('and', Msic)],
 'L058': [(0, Cnt('THE PLAN FOR SICILY', 2000, 'MEN', 'two', bg=bgp('sicily'), dim=.18, dc=.6)), ('the', P_('spark', BK('burn', 'One ', 'spark'), sfx='fire_on'))],
 'L059': [(0, P_('gullbeach', PLC('Strait of Messina', 'Between Italy and Sicily'), BK('army', 'An army, ', 'no ship'), sfx='waves', mv='truck_right')), ('when', Kstat('Not a ', 'single ship', bg=bgp('emptysea'), dim=.2))],
 'L060': [('pirates', 'CONT'), ('pirates', M_('pirates', TG('pirates', 'PIRATES OF CILICIA', 'yellow', .1), st=1.25, sfx='waves')), ('Cilicia', Mcil)],
 'L061': [(0, M_('pirate_face', BK('Rome', 'No love for ', 'Rome'), sfx='hush')), ('So', M_('deal', PLC('Strait of Messina', 'Southern Italy'), BK('deal', 'They made ', 'a deal'), sfx='coins')), ('and', D_('deal', .5, .62, 1.9, BK('advance', 'Paid ', 'in advance'), sfx='coins'))],
 'L062': [(0, M_('b_feet', sfx='waves')), ('Behind', P_('b_sleep', sfx='hush', mv='truck_left')), ('In', P_('b_strip', sfx='waves', mv='truck_right')), ('and', D_('b_strip', .5, .40, 1.7, sfx='f_wind'))],
 'L063': [(0, FA('L063', L, [], 'cold')), ('and', M_('b_boats', sfx='oars')), ('For', M_('b_hope', sfx='hush'))],
 'L064': [(0, M_('b_lantern', lambda F: bright(1.7), sfx='hush'))],
 'L065': [(0, M_('pl_pirates', lambda F: Say([(0, 'But the Cilicians, ', 'after coming to terms with him'), ('and', 'and receiving his gifts, ', ''), ('deceived', '', 'deceived him and sailed away.')], None, '', F, 9), CHP('ai_plutarch', 'PLUTARCH, GREEK WRITER', 'LIFE OF CRASSUS, CH. 10. AI VOICE'), sfx='hush')), ('deceived', M_('b_lantern', lambda F: Say([(0, '', 'deceived him and sailed away.')], None, '', F, 9), z=1.5, cx=.6, cy=.45, st=2.0, sfx='oars'))],
 'L066': [(0, Xq), ('Nobody', Kstat('Nobody ', 'wrote it down', bg=bgp('b_strip'), dim=.2))],
 'L067': [(0, P_('raft', PLC('Strait of Messina', 'Between Italy and Sicily'), BK('rafts', 'Rafts of ', 'logs and barrels'), sfx='splash')), ('The', Mcur)],
 'L068': [(0, P_('wall_build', PLC('The toe of Italy', 'Bruttium, Calabria today'), sfx='dig')), ('Plutarch', Xwall), ('right', Mwall)],
 'L069': [(0, Cnt('PLUTARCH SAYS', 30, 'MILES LONG', 'thirty', suf='+', bg=bgp('wall_long'), dim=.18, dc=.7)), ('Some', P_('wall_long', TG('far', 'SOME SAY FAR SHORTER'), mv='truck_left')), ('Either', Mtrap)],
 'L070': [(0, FA('L070', L, [('Sea', 1, 'SEA IN FRONT', 'a wall behind', Y), ('winter', 1, 'AND ALL AROUND', 'winter', CY)], 'cold')), ('Rome', FA('L070', RT, [('over', 1, 'ROME THOUGHT', 'it was over', RED)], 'cold', PIC('trap', 'thought'), [('thought', 'photo', 'paper_pin')], ('over',)))],
 'L071': [(0, M_('snowditch', PLC("Rome's wall", 'The toe of Italy'), BK('snowed', '', 'Snow.'), st=1.65, sfx='f_wind'))],
 'L072': [(0, P_('fill', BK('filled', 'They filled ', 'the ditch'), sfx='dig')), ('ditch', D_('fill', .4, .65, 1.9, sfx='rustle')), ('branches', M_('cross', sfx='steps_soft')), ('third', Xthird)],
 'L073': [(0, D_('wall_long', .5, .5, 1.35, BK('held', "It hadn't ", 'held him'), sfx='f_wind')), ('But', P_('link3', BK('own', 'His ', 'own men'), sfx='chain_soft', mv='dolly_in'))],
 'L074': [('Spartacus', 'CONT'), ('Spartacus', P_('horse_back', PLC('Southern Italy', 'Outside the wall'), BK('again', 'Loose ', 'again'), sfx='f_neigh', mv='truck_right')), ('But', Mtwo), ('and', P_('pompey', BK('young', 'One more ', 'general'), sfx='flag')), ('general', CARD('pompey_bust', 'Pompey', 'ROME SENDS A RIVAL', '', 'Pompey', [(1.3, 'YOUNG. FAMOUS. AMBITIOUS.')], 'DIDIER DESCOUENS, WIKIMEDIA COMMONS'))],
 'L075': [(0, P_('splitcamp', PLC('Lucania', 'Southern Italy'), BK('alone', 'Camped ', 'alone'), sfx='walla', mv='truck_right')), ('and', Mlose)],
 'L076': [(0, Cnt('PLUTARCH SAYS', 12300, 'DEAD', 'twelve', bg=bgp('shield_row'), dim=.18, dc=.8)), ('Plutarch', Cnt('WOUNDS IN THE BACK', 2, 'MEN OUT OF 12,300', 'only', bg=bgp('shield_row'), dim=.12, dc=.2)), ('The', P_('shield_row', BK('facing', 'They fell ', 'facing Rome'), sfx='f_wind'))],
 'L077': [(0, M_('sp_turns', z=1.45, cx=.5, cy=.42, st=2.2, sfx='steps_soft')), ('But', P_('demand', BK('victory', 'One more ', 'victory'), sfx='walla')), ('forced', Mback)],
 'L078': [(0, FA('L078', L, [('second', 1, 'HIS OWN ARMY', 'chose again', Y)])), (4.9, FA('L078', RT, [('home', 1, 'THE FIRST COST', 'home', Y)], 'red', signs, [('first', 'sign', 'wood_thud'), ('This', 'sign', 'wood_thud')])), ('This', FA('L078', L, [('everything', 1, 'THIS ONE COSTS', 'everything', RED)], 'red', punch=('everything',)))],
 'L079': [(0, Mlast), ('two', P_('darkhorse', PLC('Upper Silarus', 'Sele river, Southern Italy'), sfx='horse', mv='truck_left')), ('This', D_('darkhorse', .75, .55, 1.8, sfx='f_wind'))],
 'L080': [(0, P_('h_bridle', sfx='horse')), ("Everyone's", P_('h_line', sfx='hush', mv='truck_right')), ('A', P_('h_breath', sfx='f_neigh'))],
 'L081': [(0, M_('h_sword', st=.05, sfx='sword')), ('And', D_('h_sword', .5, .4, 1.6, sfx='hush'))],
 'L082': [(0, P_(VOW[0], lambda F: Say([(0, 'If I win the day, ', 'I shall have many fine horses'), ('of', '', 'of the enemy\'s.')], None, '', F, 9), CHP('ai_spartacus', 'SPARTACUS', 'HIS WORDS, FROM PLUTARCH. AI VOICE'), sfx='hush')), ('But', P_(VOW[1], lambda F: Say([(0, 'But if I lose it, ', 'I do not want any.')], None, '', F, 9), sfx='hush', mv='truck_left'))],
 'L083': [(0, D_('h_fall', .74, .52, 2.1, sfx='hush'))],
 'L084': [(0, M_('sp_fight', st=.05, sfx='f_warcry')), ('straight', M_('lone_charge', BK('Crassus', 'Straight for ', 'Crassus'), st=.05, sfx='f_clash'))],
 'L085': [(0, Xcharge), ('but', P_('purple', BK('never', 'He never ', 'reached him'), sfx='f_wind'))],
 'L086': [(0, M_('knee', BK('thigh', 'On one ', 'knee', off=.6), sfx='f_clash')), ('held', M_('knee', z=1.7, cx=.5, cy=.42, st=1.2, sfx='shield_hit'))],
 'L087': [(0, M_('ring', lambda F: Say([(0, 'Finally, after his companions ', 'had taken to flight,'), ('he', 'he stood alone, ', 'surrounded by a multitude of foes.')], None, '', F, 9), CHP('ai_plutarch', 'PLUTARCH, GREEK WRITER', 'LIFE OF CRASSUS, CH. 11. AI VOICE'), sfx='hush')), ('stood', M_('ring', lambda F: Say([(0, 'he stood alone, ', 'surrounded by a multitude of foes.')], None, '', F, 9), z=1.7, cx=.5, cy=.45, st=.6, sfx='f_wind'))],
 'L088': [(0, D_('field_end', .3, .62, 1.9, PLC('Upper Silarus', 'Sele river, Southern Italy'), BK('body', 'No ', 'body'), sfx='f_wind'))],
 'L089': [(0, Cnt('TAKEN ALIVE', 6000, 'PEOPLE', 'Six', bg=bgp('appian'), dim=.14, dc=1.1)), ('Crassus', Mapp), ('along', P_('appian', PLC('The Appian Way', 'From Rome to Capua, Italy'), BK('along', 'Six thousand ', 'crosses', off=.15), sfx='bell', mv='dolly_out'))],
 'L090': [(0, P_('old_spit', PLC('Capua', 'Southern Italy, near Naples'), sfx='bell')), ('run', M_('kitchen', BK('kitchen', 'Out of ', 'a kitchen'), z=1.35, cx=.45, cy=.5, st=1.5, sfx='knife'))],
 'L091': [(0, FA('L091', L, [('who', 1, 'SO WHO', 'destroyed him?', Y)])), ('Rome', FA('L091', L, [('killed', 1, 'ROME', 'killed him', CY)], punch=('killed',))), ('But', FA('L091', RT, [('chain', 1, 'LOOK AT', 'the chain', RED)], 'red', OPEN4, [('look', 'motif:chain', 'chain_soft')]))],
 'L092': [(0, Xlink(0, 'talked')), ('so', Cnt('BECAUSE SOMEBODY TALKED', 78, 'GOT OUT, NOT 200', 'seventy-eight', start=200, bg=bgp('informer'), dim=.15, dc=.8, w2='instead'))], 'L093': [(0, Xlink(1, 'left'))], 'L094': [(0, Xlink(2, 'turned')), ('later', M_('clash', BK('fight', 'Made him ', 'fight'), z=1.4, cx=.5, cy=.45, st=.9, sfx='f_clash'))], 'L095': [(0, M_('pirates', z=1.5, cx=.5, cy=.42, st=2.6, sfx='waves')), ('took', Xlink(3, 'sailed'))],
 'L096': [(0, FA('L096', L, [('won', 1, 'ROME WON', 'the last battle', CY)])), ('But', FA('L096', RT, [('people', 1, 'BUT AGAIN AND AGAIN', 'his own people', Y)], 'red', PCH([0, 0, 0, 0]), [('again', 'motif:chain', 'chain_soft')])), ('counting', FA('L096', L, [('broke', 1, 'BROKE HIS ARMY', 'first', RED)], 'red', punch=('first',)))],
 'L097': [(0, P_('survivors', PLC('Heading north', 'Italy, 71 BC'), BK('betrayal', 'One last ', 'betrayal'), sfx='steps_run')), ('Five', Mpomp)],
 'L098': [(0, M_('t_eagle', TG('Senate', 'TO THE SENATE', 'cyan'), st=1.6, sfx='flag')), ('Crassus', Xtablet)],
 'L099': [(0, D_('pompey', .67, .34, 1.7, BK('credit', 'Pompey took ', 'the credit'), sfx='flag')), ('Ten', Cnt('AFTER THE WAR', 10, 'YEARS LATER', 'Ten', dc=.5, bg=bgp('busts'), dim=.3)), ('third', P_('busts', BK('rivals', 'Two ', 'rivals'), mv='truck_right'))],
 'L100': [(0, CARD('caesar_bust', 'Julius', 'THE THIRD POLITICIAN', 'Julius ', 'Caesar', [('Caesar', 'HE NEEDS BOTH OF THEM')], 'WIKIMEDIA COMMONS', side=1)), ('And', P_('marblemask', sfx='f_wind')), ('end', Kstat('The end of ', 'the Republic', bg=bgp('marblemask'), dim=.42))],
 'L101': [(0, FA('L101', L, [('never', 1, 'THE SLAVES', 'never did it', Y)])), ('But', FA('L101', RT, [('crushed', 1, 'BUT THE MEN', 'who crushed them', RED)], 'red', PIC('ring_chain', 'helped'), [('helped', 'photo', 'paper_pin')]))],
 'L102': [(0, FA('L102', L, [('verdict', 1, 'SO,', 'the verdict', Y)], punch=('verdict',)))],
 'L103': [(0, Kstat('His ', 'own army.', kick='WHO DESTROYED HIM?', t0=1.3, bg=bgp('army_no'), dim=.36)), ('But', M_('pirate_face', BK('pirates', 'The coldest: ', 'the pirates'), z=1.35, cx=.5, cy=.4, st=1.2, sfx='waves')), ('On', Xindex)],
 'L104': [(0, FA('L104', L, [('mountains', 1, 'CROSSED THE', 'mountains', Y), ('more', 1, 'OR STAYED FOR', 'more?', RED)], 'warm', PIC('gold_pass', 'stayed'), [('stayed', 'photo', 'paper_pin')])), ('Be', FA('L104', RT, [('comments', 1, 'BE HONEST', 'in the comments', Y)]))],
 'L105': [(0, FA('L105', L, [('queen', 1, 'NEXT', 'a queen of England', Y)])), ('arrested', P_('tease_sword', PLC('Tower of London', 'England, 1536'), BK('dead', 'Dead before ', 'June'), sfx='sword')), ('Anne', FA('L105', RT, [('Anne', 1, 'NEXT', 'Anne Boleyn', RED)], 'red', punch=('Boleyn',)))],
}
