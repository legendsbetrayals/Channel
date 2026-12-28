# scenes of video 51 (exec'd inside plan51). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter shot carries on under the first words
L, RT = -330, 300
INK = (44, 30, 20); DRED = (176, 26, 30); BRASS = (214, 170, 92)
S_ = lambda s: 'WIKIMEDIA COMMONS, ' + s
PD = 'PUBLIC DOMAIN'; FBI = 'FBI, PUBLIC DOMAIN'; CIA = 'CIA, PUBLIC DOMAIN'
def FA(lid, sh, caps, tint='warm', prop=None, pev=(), punch=(), size=104):
    """face shot: caps = [(word, n, small, big, colour)], the newest one replaces the last"""
    x = 1530 if sh < 0 else 450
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
# ---------------------------------------------------------------- the motif: a steel drawer with a brass number plate, and a red thread
_dr = {}
def drawer(num, w=1920, h=1080, lit=0.):
    """steel drawer front, drawn once per number and size (uint8 BGR)"""
    k = (num, w, h, lit)
    if k in _dr: return _dr[k]
    if ('base',) not in _dr:
        r = np.random.RandomState(7); n = cv2.resize(r.rand(1080, 40).astype(np.float32), (1920, 1080), interpolation=cv2.INTER_CUBIC) * .5 + cv2.GaussianBlur(r.rand(1080, 1920).astype(np.float32), (0, 0), 1.2) * .5; c = cv2.resize(r.rand(6, 9).astype(np.float32), (1920, 1080), interpolation=cv2.INTER_CUBIC)
        yy, xx = np.mgrid[:1080, :1920].astype(np.float32); li = 1.25 - .75 * np.clip(np.hypot((xx - 820) / 1250, (yy - 330) / 800), 0, 1.25); b = np.float32([74, 60, 50]) * ((.78 + .30 * n + .24 * c) * li)[..., None]
        for i in range(70): x, y, a, q = r.randint(1920), r.randint(1080), r.uniform(-.5, .5), r.randint(30, 260); cv2.line(b, (x, y), (int(x + q * math.cos(a)), int(y + q * math.sin(a))), tuple(float(v) for v in np.float32([118, 100, 88]) * r.uniform(.6, 1)), 1, cv2.LINE_AA)
        for o, c0, c1 in ((26, 30, 150), (60, 120, 26)): cv2.line(b, (o, o), (1920 - o, o), (c1,) * 3, 5); cv2.line(b, (o, o), (o, 1080 - o), (c1 * .8,) * 3, 5); cv2.line(b, (o, 1080 - o), (1920 - o, 1080 - o), (c0,) * 3, 5); cv2.line(b, (1920 - o, o), (1920 - o, 1080 - o), (c0,) * 3, 5)
        for x in (110, 1810):
            for y in (110, 970): cv2.circle(b, (x + 3, y + 5), 19, (14, 12, 10), -1, cv2.LINE_AA); cv2.circle(b, (x, y), 17, (96, 84, 74), -1, cv2.LINE_AA); cv2.circle(b, (x - 5, y - 6), 6, (170, 158, 146), -1, cv2.LINE_AA)
        s = np.zeros((1080, 1920), np.uint8); cv2.rectangle(s, (640, 200), (1300, 540), 255, -1); cv2.rectangle(s, (690, 740), (1250, 850), 255, -1); b *= 1 - .75 * cv2.GaussianBlur(s, (0, 0), 22)[..., None] / 255.      # shadows of the plate and the handle
        def brass(x0, y0, x1, y1): g = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]; m = .55 + .55 * np.abs(np.sin(g * 4.4 + .5)); b[y0:y1, x0:x1] = np.float32(BRASS[::-1]) * m * (.88 + .2 * n[y0:y1, x0:x1, None])
        brass(630, 180, 1290, 510); cv2.rectangle(b, (630, 180), (1290, 510), (40, 60, 80), 3); b[214:476, 664:1256] = np.float32([196, 222, 232]) * (.93 + .08 * n[214:476, 664:1256, None]); cv2.rectangle(b, (664, 214), (1256, 476), (30, 40, 52), 6)
        for x in (648, 1272): cv2.circle(b, (x, 345), 9, (50, 80, 104), -1, cv2.LINE_AA)
        brass(700, 716, 760, 830); brass(1160, 716, 1220, 830); brass(690, 756, 1230, 806); cv2.line(b, (696, 766), (1224, 766), (190, 226, 246), 5, cv2.LINE_AA); _dr[('base',)] = np.clip(b, 0, 255)
    b = _dr[('base',)].copy(); s = str(num); sz = 250; im, p, bs, a = CT.word(s, 'inter', sz, (34, 26, 22)); CT.over(b, im, 960 - a / 2 - p, 435 - bs, 1)
    if lit: b *= np.float32([.8, .95, 1.25]); b += 12 * lit
    b = np.clip(b, 0, 255).astype(np.uint8); _dr[k] = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA) if (w, h) != (1920, 1080) else b; return _dr[k]
def mini(fr, num, cx, cy, w, u=1., lit=0., sh=True):
    """small drawer front placed on the frame, u = entrance"""
    if u <= 0: return
    k = eback(clamp(u)); w1 = max(8, int(w * k)); h1 = int(w1 * .5625); d = cv2.resize(drawer(num, lit=lit), (w1, h1), interpolation=cv2.INTER_AREA); x0, y0 = int(cx - w1 / 2), int(cy - h1 / 2); fr[max(0, y0 + 12):max(0, y0 + h1 + 14), max(0, x0 + 10):max(0, x0 + w1 + 12)] *= .45
    a, b, c, e = max(0, y0), min(fr.shape[0], y0 + h1), max(0, x0), min(fr.shape[1], x0 + w1)
    if b > a and e > c: fr[a:b, c:e] = d[a - y0:b - y0, c - x0:e - x0]
def redthread(fr, a, b, u, w=7, sag=34, tight=0.):
    """the red thread of this video, with a soft glow"""
    if u <= 0: return
    s = np.linspace(0, eout(clamp(u)), 50)[:, None]; p = np.array(a, float) + (np.array(b, float) - np.array(a, float)) * s; p[:, 1] += sag * (1 - tight) * np.sin(np.pi * s[:, 0]); q = np.round(p * 8).astype(np.int32)
    x0, y0 = np.maximum(p.min(0).astype(int) - 60, 0); x1, y1 = np.minimum(p.max(0).astype(int) + 60, (fr.shape[1], fr.shape[0]))
    if x1 > x0 and y1 > y0: m = np.zeros((int(y1 - y0) // 4 + 1, int(x1 - x0) // 4 + 1), np.uint8); cv2.polylines(m, [np.round((p - (x0, y0)) * 2).astype(np.int32)], False, 255, 4, cv2.LINE_AA, 3); g = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5), (int(x1 - x0), int(y1 - y0))); r = fr[y0:y1, x0:x1]; r[:] = np.clip(r.astype(np.float32) + g[..., None] / 255. * np.float32([30, 24, 190]), 0, 255) if fr.dtype == np.uint8 else r + g[..., None] / 255. * np.float32([30, 24, 190])
    cv2.polylines(fr, [q + 28], False, (6, 4, 10), w + 3, cv2.LINE_AA, 3); cv2.polylines(fr, [q], False, (44, 34, 226), w, cv2.LINE_AA, 3); cv2.polylines(fr, [q - 10], False, (120, 110, 255), max(1, w // 3), cv2.LINE_AA, 3)
    for z in (0, -1): cv2.circle(fr, (int(p[z][0]), int(p[z][1])), w + 3, (30, 24, 170), -1, cv2.LINE_AA)
def meter(fr, a, b, u, y, al=1., x0=None, sc=1.):
    """the damage meter: ten small drawers that light up red, one more in every chapter. It shows the mood of the ranking, not a measured fact"""
    if al <= 0: return
    v = a + (b - a) * u; w, h, g = int(62 * sc), int(40 * sc), int(10 * sc); n = CT.word('DAMAGE', 'mono', int(44 * sc), WH, 6)[3]; tot = n + 34 * sc + 10 * (w + g); x0 = W / 2 - tot / 2 if x0 is None else x0; o = fr if al >= 1 else fr.copy(); mono(o, 'DAMAGE', x0, y + 15 * sc, int(44 * sc), lerp3(WH, (255, 90, 80), clamp((v - 4) / 6)), 1, 'l', 6); x = x0 + n + 34 * sc
    for i in range(10):
        q = clamp(v - i); c = lerp3((66, 62, 60), lerp3((255, 196, 40), (235, 40, 45), i / 9.), q); k = 1 + .16 * math.sin(math.pi * q) ; ww, hh = w * k / 2, h * k / 2; cx, cy = x + i * (w + g) + w / 2, y; cv2.rectangle(o, (int(cx - ww), int(cy - hh)), (int(cx + ww), int(cy + hh)), c[::-1], -1); cv2.rectangle(o, (int(cx - ww), int(cy - hh)), (int(cx + ww), int(cy + hh)), (18, 16, 16), 2); cv2.line(o, (int(cx - w * .2), int(cy + h * .12)), (int(cx + w * .2), int(cy + h * .12)), (20, 18, 18), max(2, int(4 * sc)))
    if al < 1: fr[:] = fr * (1 - al) + o * al
class Chapter:
    """the drawer with the number slams in front of the story; on the hit it runs out and the next story is already moving behind it"""
    def __init__(s, d, num, a, kw, im):
        s.dur, s.x, s.n = d, (num, a, kw), im; i = 10 - num; s.sh = Mv(im, d, .05, 1., z=1.02, mv=('truck_right', 'dolly_in', 'crane_up', 'push_diag', 'truck_left')[i % 5]); s.mt = (i, i + 1); c = ('braam c_hheavy', 'c_hdeep c_hheavy', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep')[i % 5]
        s.ev = [(0., 'motif:drawer', 'drawer_in'), (LEAD, 'cine_hit:' + c, 'cine'), (LEAD, 'drawer_out', 'drawer_out'), (LEAD + .2, 'chapter_text', 'whoosh_soft'), (LEAD + .55, 'meter:%d>%d' % s.mt, 'counter', .5), (LEAD + 1.0, 'meter_land', 'thud')]
    def frame(s, t):
        u = t - LEAD; num, a, kw = s.x; out = ease(ramp(t, CHD - .28, .35)); D = drawer(num)
        if u < .36:
            zz = 1.02 + .05 * t + (.0 if u < 0 else .25 * u); y = -W * .62 * (1 - eout(t / .13)) if t < .13 else 0; y += 0 if u < 0 else 1250 * (u / .36) ** 1.8
        if u >= 0: fr = np.array(thump(s.sh.frame(t), u, .05, 10), np.float32)
        else: fr = np.zeros((H, W, 3), np.float32) + 6
        if 0 <= u < .30: fr += np.float32([40, 60, 90]) * (1 - u / .30) ** 2
        if u >= 0: leak(fr, u / 1.6, (150, 90, 40))
        al = (1 - out) * eout(ramp(t, LEAD + .10, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .42) / .30, 0, 1)[:, None, None]; fr *= 1 - .88 * g * al; bars(fr, 80 * eout(ramp(u, 0, .4)) * (1 - out))
        if al > 0: o = fr.copy(); mono(o, f'NUMBER {num}', W / 2, 668, 44, (255, 120, 110), ramp(u, .12, .25), 'c', 12); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150 if len(a + kw) < 24 else 130, W / 2, 818, u, .16, 'c', .04); meter(o, *s.mt, eout(ramp(u, .55, .5)), 940, ramp(u, .3, .25)); k = 1 - out; fr = fr * (1 - k) + o * k
        if u < .36:
            M = np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, 400 * (1 - zz) + y]]); f = cv2.warpAffine(D, M, (W, H)); m = np.zeros((H, 1), np.float32); y0, y1 = clamp(M[1, 2], 0, H), clamp(M[1, 2] + H * zz, 0, H); m[int(y0):int(y1)] = 1; f = f.astype(np.float32); sw = np.exp(-((XX - (t / .75 * 2500 - 300) - YY * .3) / 170) ** 2)[..., None] * 60 if t < .75 else 0; f += sw
            if abs(y) > 20: f = cv2.blur(f, (1, 41))
            if 0 <= u: fr[max(0, int(y0) - 60):int(y0)] *= .5
            fr = fr * (1 - m[..., None]) + f * m[..., None]
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """ten spies in a row, one red thread: hit, first line, second hit"""
    K = 1.25
    def __init__(s, d): s.dur = d; s.n = 'title'; s.sh = Still('title', d, 'dolly_in', []); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom'), (s.K, 'motif:thread', 'string')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .56) / .24, 0, 1)[:, None, None]; fr *= 1 - .90 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 50, (255, 90, 80), (.02, .05), .01, 2, .6)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (60, 110, 190), .8, .3); leak(fr, u / 2., (200, 40, 30), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('Ten Spies Who', 'serif', WH)], 104, W / 2, 770, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Betrayed Their Countries', 'key', Y, (RED, 30, 6))], int(138 * z), W / 2, 930, 9, 0)
        return fr
    def close(s): pass
def trailer(d):
    it = [('ow_cell', .3), ('tr_moto', .3), ('tr_boot', 0), ('pe_film', 0), ('tr_run', .3), ('b_fu_steppeblast', .1), ('mo_static', 0), ('tr_ship', 0), ('tr_bridge', 0), ('cab_glide', .2)]; n = len(it); B_ = [fq(TRAIL * (i / n) ** .93) for i in range(n + 1)]; r = []
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1., [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
def silent(l, d):
    if l == '~two': return [(0, d, Still('drw_two', d, 'truck_right', [(lambda fr, t, M, px: fr[:, :1010].__imul__(1 - .85 * ease(ramp(t, 1.0, 1.3))) if t > 1. else None, [(1.0, 'drawer_close', 'drawer_soft')])], sfx='hush'))]
    return [(0, 2.9, Mv('bs_glass', 2.9, .05, 1., [Snd(.6, 'glass', 'glass_soft')], sfx='hush')), (2.9, d, Mv('bs_silent', d - 2.9, .05, 1., [Snd(.4, 'heart', 'heartbeat'), Snd(1.4, 'heart', 'heartbeat')], sfx='hush'))]
class AmesShot:
    """the empty chair from the opening comes back; on his name his photograph lands on it. ph 0 = the line, ph 1 = the hit after it"""
    n = 'op_chair_ames'
    def __init__(s, d, t0=0., ph=0): s.dur, s.t0, s.ph = d, t0, ph; s.im = None; s.ev = [(0., 'cut:chair', 'hush'), (t0, 'photo_lands', 'paper_pin')] if not ph else [(0., 'cine_hit:braam c_hdeep c_hheavy', 'cine')]
    def frame(s, t):
        if s.im is None: s.im = cv2.imread(UP + 'op_chair.jpg')
        if s.ph: z = 2.05 + .50 * eout(t / .5) + .10 * t; sh = 14 * math.exp(-t * 9) * math.sin(t * 80)
        else: z = 1.25 + .80 * ease(t / s.dur); sh = 0
        fx, fy = .392, .685; A = np.float32([[z * W / s.im.shape[1], 0, W * (.5 - fx * z) + sh], [0, z * H / s.im.shape[0], H * (.52 - fy * z)]]); A[0, 2] = min(0, A[0, 2]); fr = cv2.warpAffine(s.im, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        u = 1. if s.ph else ramp(t, s.t0 - .06, .26)
        if u > 0: e = ease(u); px, py = W * (.394 * z + .5 - fx * z), H * (.672 * z + .52 - fy * z); spr = photo('am_mug', 300, 382, .1, cap='', src='FBI, PUBLIC DOMAIN'); q = z * .36; put(fr, spr, px, lerp(-260, py, e), 1, lerp(-24, -5, e), lerp(q * 1.7, q, e), 1, 'none')
        if s.ph:
            v = np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.7 - .30, 0, 1)[..., None]; p = .5 + .5 * math.sin(t * 7); fr = fr * (1 - .85 * v) + np.float32([14, 8, 90]) * v * (.35 + .25 * p); fr += np.float32([60, 60, 120]) * max(0, 1 - t / .3) ** 2; bars(fr, 96 * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3)))
        return fr
HMAKE = {'%ames': lambda d: AmesShot(d, 0, 1)}
Hero.MOOD['storm'] = ((255, 90, 80), (255, 120, 100), 'c_hheavy c_hrev', 'f_wind', .6)
# ---------------------------------------------------------------- one unbroken move along the drawers
class LongShot:
    """the camera runs along the ten drawers, 10 to 1: five are open, five are dark; the thread links 9 and 5, and from 8 it runs on to a question mark"""
    n = 'longshot'; WW, HH = 6900, 1300
    def __init__(s, d, F):
        o = lambda l: lines_off(l); f = lambda l, w, n=1: o(l) + T_(l, 0)(w, n); s.dur = d; s.k = dict(five=f('L048', 'Five'), go=f('L048', 'five', 2), conn=f('L048', 'connect'), nxt=f('L049', 'next'), help=f('L049', 'helper'), sor=f('L049', 'Sorge'), who=f('L050', 'whoever'), gor=f('L050', 'Gordievsky'), ah=f('L050', 'ahead')); k = s.k; X_ = s.X_ = lambda n: 520 + (10 - n) * 650
        s.cam = [(0, X_(9) - 80, 640, .82), (k['go'], X_(6), 640, .74), (k['conn'], X_(4), 650, .80), (k['help'], X_(5) - 60, 640, .92), (k['sor'] + .25, X_(8) + 150, 650, .62), (k['who'] + .2, X_(8), 640, 1.02), (k['gor'] + .55, X_(8) + 80, 640, .98), (k['ah'], X_(4), 640, .72), (d, X_(3), 640, .84)]
        s.ev = [(0., 'cut:drawers', 'whoosh_cut'), (0., 'motif:drawers', 'drawer_in')] + [(k['five'] + i * .12, 'drawer_mark', 'type_short') for i in range(5)] + [(k['go'] + i * .1, 'drawer_q', 'tick_big') for i in range(3)] + [(k['conn'], 'thread', 'string'), (k['nxt'], 'pan', 'whoosh_soft'), (k['help'], 'thread59', 'string'), (k['sor'], 'sorge', 'hit'), (k['who'], 'pan2', 'whoosh_soft'), (k['gor'], 'gord', 'hit'), (k['gor'] + .5, 'thread8', 'route', max(.4, k['ah'] - k['gor'] - .4)), (k['ah'], 'question', 'boom'), (min(d - .3, k['ah'] + .9), 'heart', 'heartbeat')]; s.base = None
    def world(s):
        r = np.random.RandomState(4); g = cv2.resize(r.rand(14, 80).astype(np.float32), (s.WW, s.HH), interpolation=cv2.INTER_CUBIC); w = np.float32([30, 24, 20]) * (.7 + .6 * g)[..., None]; w[1090:] *= .45
        P = {10: (UP + 'ow_two.jpg', 'A. OWENS', 'RECONSTRUCTION'), 9: ('sorge_r', 'R. SORGE', PD), 8: ('gor07', 'O. GORDIEVSKY', PD), 7: ('penk63', 'O. PENKOVSKY', PD), 6: ('arn_port', 'B. ARNOLD', PD)}
        for n in range(10, 0, -1):
            x = s.X_(n); d = cv2.resize(drawer(n, lit=.6 if n > 5 else 0.), (590, 332), interpolation=cv2.INTER_AREA).astype(np.float32); w[92:424, x - 285:x + 305] *= .4; w[80:412, x - 295:x + 295] = d
            if n > 5: a, b, c = P[n]; put(w, photo(a, 380, 460, .15, cap=b, src='SOURCE: ' + c), x, 770, 1, (-2, 1.5, -1, 2, -1.5)[10 - n])
            else: put(w, silcard(380, 460, f'NUMBER {n}', 'NOT YET'), x, 770, 1, (1.5, -1, 2, -2, 1)[5 - n])
        s.base = np.clip(w, 0, 255).astype(np.uint8)
    def frame(s, t):
        if s.base is None: s.world()
        k = s.k
        for c, b in zip(s.cam, s.cam[1:]):
            if t <= b[0]: u = ease((t - c[0]) / max(b[0] - c[0], 1e-6)); cx, cy, z = (lerp(c[i], b[i], u) for i in (1, 2, 3)); break
        else: cx, cy, z = s.cam[-1][1:]
        hw = W / 2 / z; x0, x1 = int(max(0, cx - hw - 60)), int(min(s.WW, cx + hw + 60)); w = s.base[:, x0:x1].copy(); X_ = lambda n: s.X_(n) - x0
        for i in range(5): u = ramp(t, k['five'] + i * .12, .2); tick(w, X_(10 - i) + 150, 330, u, GN, 1.3)
        for i in range(5):
            u = ramp(t, k['go'] + i * .08, .2)
            if u > 0 and -300 < X_(5 - i) < w.shape[1] + 300: q = w[600:900, max(0, X_(5 - i) - 150):X_(5 - i) + 150].astype(np.float32); bign(q, '?', min(150, X_(5 - i)), 250, int(230 * (1.4 - .4 * eout(u))), (235, 40, 45), u) if q.shape[1] > 60 else None; w[600:900, max(0, X_(5 - i) - 150):X_(5 - i) + 150] = np.clip(q, 0, 255)
        redthread(w, (X_(5), 520), (X_(9), 520), ramp(t, k['help'], max(.5, k['sor'] - k['help'] + .1)), 9, 70); redthread(w, (X_(8), 560), (X_(3), 560), ramp(t, k['gor'] + .5, max(.4, k['ah'] - k['gor'] - .3)), 11, 60, eout(ramp(t, k['ah'], .2)))
        for n, a in ((9, 'sor'), (5, 'help'), (8, 'gor')):
            u = ramp(t, k[a], .3)
            if u > 0: cv2.rectangle(w, (X_(n) - 230, 512), (X_(n) + 230, 1066), (20, 214, 255), int(10 * u), cv2.LINE_AA)
        A = np.float32([[z, 0, W / 2 - (cx - x0) * z], [0, z, H / 2 - cy * z]]); fr = cv2.warpAffine(w, A, (W, H), flags=cv2.INTER_AREA if z < .8 else cv2.INTER_LINEAR, borderValue=(20, 16, 14)).astype(np.float32); return fr * (1 - .62 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.4 - .25, 0, 1))[..., None]
def lines_off(l):
    """start of a line inside the long shot"""
    o = 0.
    for q in ('L048', 'L049', 'L050'):
        if q == l: return o + .07 * 0
        o += dur(q) + GAP
class End:
    BL, BR, SU = (132, 339, 630, 354), (1158, 339, 630, 354), (960, 516, 112); X = 7.3
    def __init__(s, d): s.dur = d; s.c = Clip('card_V11', s.X + .1, 0., 1., z=1.0, sfx='whoosh_soft'); s.ev = [(0., 'end_in', 'whoosh_soft')] + [(.35 + i * .16, 'card', 'paper_pin') for i in range(10)] + [(2., 'pill', 'pop'), (s.X, 'box_l', 'paper_pin'), (s.X + .4, 'subscribe', 'pop')]; s.im = None; s.last = None
    def frame(s, t):
        t0 = t - .3
        if t < s.X: s.last = s.c.frame(clamp(t0, 0, cliplen('card_V11') - .1)); fr = s.last.copy(); return fr
        if s.last is None: s.last = s.c.frame(cliplen('card_V11') - .1)
        if s.im is None: s.im = [cv2.resize(cv2.imread(V + f'cards/thumbs/{n}.jpg'), (630, 354), interpolation=3) for n in ('01-ames', '08-gordievsky')]; c4 = [cv2.resize(cv2.imread(V + f'cards/thumbs/{n}.jpg'), (312, 174), interpolation=3) for n in ('08-gordievsky', '02-hanssen', '04-montes', '06-arnold')]; g = np.full((354, 630, 3), 14, np.uint8); [g.__setitem__((slice(i // 2 * 180, i // 2 * 180 + 174), slice(i % 2 * 318, i % 2 * 318 + 312)), q) for i, q in enumerate(c4)]; s.im[1] = g
        u = eout(ramp(t, s.X, .5)); fr = _bg_room(t) * .5; text(fr, [('Keep watching ', 'serif', WH), ('the next case', 'key', Y, (Y, 18, 3))], 80, W / 2, 210, t, s.X + .1)
        x, y, w, h = s.BR; cv2.rectangle(fr, (x - 8, y - 8), (x + w + 8, y + h + 8), Y[::-1], 3, cv2.LINE_AA); fr[y:y + h, x:x + w] = s.im[1][:h, :w]; mono(fr, 'ALL TEN SPIES', x + w / 2, y + h + 64, 36, WH, 1, 'c', 4)
        x, y, w, h = s.BL; q = int(lerp(-760, x, u)); a = max(0, q); fr[y:y + h, a:q + w] = s.im[0][:, a - q:] if q + w > 0 else 0; cv2.rectangle(fr, (q - 8, y - 8), (q + w + 8, y + h + 8), Y[::-1], 3, cv2.LINE_AA) if q > 0 else None; mono(fr, 'THE HUNT FOR AMES', x + w / 2, y + h + 64, 36, WH, u, 'c', 4)
        if t > s.X + .4: cv2.circle(fr, s.SU[:2], int(s.SU[2] * eback(ramp(t, s.X + .4, .4))), (18, 16, 16), -1, cv2.LINE_AA); cv2.circle(fr, s.SU[:2], int(s.SU[2] + 8 + 5 * math.sin(t * 3)), RED[::-1], 5, cv2.LINE_AA)
        mono(fr, 'LEGENDS & BETRAYALS', W / 2, 930, 40, WH, ramp(t, s.X + .6, .4), 'c', 10); return fr
def VCARD(l): return [(0, lambda d, F: Clip('card_' + l, d, 0., 1., [Snd(.12, 'thumb', 'drawer_soft'), Snd(.32, 'thumb_up', 'hit'), Snd(.9, 'name', 'type_short'), Snd(1.95, 'arrow_link', 'pop')], z=1.0, sfx='whoosh_cut'))]
# ---------------------------------------------------------------- explainers, one for its own line
def Cnt(kick, num, lab, w, pre='', suf='', bg='grid', dc=.9, col=WH, start=0, size=300, extra=None, dim=.30, w2=None):
    """a big number that counts up on its word and lands"""
    def mk(d, F):
        a = max(0., F(*(w if isinstance(w, tuple) else (w,))) - .15); b = F(*(w2 if isinstance(w2, tuple) else (w2,))) if w2 else a + .1
        def fn(fr, t):
            CT.kicker(fr, kick, W / 2, 170, t, .05); v = int(round(lerp(start, num, eout(ramp(t, a, dc)))))
            if t >= a: s = pre + (f'{v:,}' if num > 3000 else str(v)) + (suf if v == num else ''); z = size * (1 + .10 * max(0, 1 - abs(t - a - dc) / .12)); bign(fr, s, W / 2, 620, int(z), col if v < num else Y)
            mono(fr, lab, W / 2, 770, 58, WH, ramp(t, b, .3), 'c', 6)
            if extra: extra(fr, t, F, a)
        return Ex(d, fn, [(.05, 'kicker', 'type_short'), (a, 'counter', 'counter', dc), (a + dc, 'counter_land', 'hit'), (b, 'label', 'tick_big')], bg, dim)
    return mk
def bgp(n): return UP + n + '.jpg'
def X11(d, F):
    """the years tick by from the first frame and land on eleven with his word"""
    a = F('eleven') - .1; t1 = a + .35
    def fn(fr, t):
        CT.kicker(fr, 'A SPY FOR BRITAIN', W / 2, 150, t, 0); q = clamp((t + .12) / (t1 + .12)); v = max(1, int(11 * q + 1e-6))
        for i in range(11): u = clamp((11 * q - i) * 1.6); x = W / 2 + (i - 5) * 128; cv2.line(fr, (int(x), 830), (int(x), int(830 - 90 * eout(u))), RED[::-1] if i == 10 else (200, 200, 205), 26, cv2.LINE_AA) if u > 0 else None
        z = 360 * (1 + .10 * max(0, 1 - abs(t - t1) / .12)); bign(fr, v, W / 2 - 230, 620, int(z), Y if v == 11 else WH); text(fr, [('years', 'serif', WH)], 210, W / 2 + 230, 610, t, .05)
    return Ex(d, fn, [(0, 'kicker', 'type_short'), (0, 'counter', 'counter', t1), (t1, 'land', 'hit')], bgp('go_embassy'), .30)
def Xwall(d, F):
    """the ranking: numbers land on the ten drawers, then the empty meter"""
    a = .25; b = F('much'); ps = [(.213, .397), (.356, .397), (.5, .397), (.644, .397), (.787, .397), (.213, .612), (.356, .612), (.5, .612), (.644, .612), (.787, .612)]
    def nums(fr, t, M, px):
        for i, (x, y) in enumerate(ps):
            u = ramp(t, a + i * .10, .18)
            if u > 0: X0, Y0 = AN.P(M, x, y); s = int(112 * (1.5 - .5 * eout(u))); bign(fr, 10 - i, X0, Y0 + 36, s, Y if i == 9 else WH, u)
    def met(fr, t, M, px): al = ramp(t, b - .25, .3); (CT.panel(fr, (500, 1190, 2060, 1420), r=90, feather=70, a=.85 * al), meter(fr, 0, .0, 0, 975, al, None, 1.25)) if al > 0 else None
    return Still('cab_wide', d, 'dolly_in', [(nums, [(a + i * .10, 'plate', 'tick_big' if i % 3 == 0 else 'type_short') for i in range(10)]), (met, [(max(0, b - .25), 'meter:0', 'counter', .4)])])
def Xturn(d, F):
    """German spies one after the other turn to the British side"""
    a = F('turned') - .5
    def fn(fr, t):
        CT.kicker(fr, 'GERMAN SPIES IN BRITAIN', W / 2, 110, t, 0)
        for i in range(14): x, y = 330 + (i % 7) * 210, 400 + (i // 7) * 330; u = ramp(t, a + i * .09, .25); u0 = ramp(t, .04 * i, .2); c = lerp3((205, 50, 48), CY, u); person(fr, x, y, 250 * (1 + .15 * math.sin(math.pi * u)) * eback(u0), c) if u0 > 0 else None
        mono(fr, 'SNOW', 330, 560, 40, Y, ramp(t, .2, .2), 'c', 4); text(fr, [('Turned ', 'serif', WH), ('against Germany', 'key', Y, (Y, 26, 4))], 110, W / 2, 985, t, F('turned'))
    return Ex(d, fn, [(0, 'row', 'type_short')] + [(a + i * .18, 'flip', 'pin') for i in range(7)] + [(F('turned'), 'text', 'hit')])
def Xtf(d, F):
    a, b = max(.2, F("couldn't")), F('true')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT MI5 HAD TO DECIDE', W / 2, 150, t, 0); q = math.sin(t * 5.5) * 6 * (1 - ramp(t, b + .4, .6)); cv2.line(fr, (W // 2, 330), (W // 2, 830), (150, 158, 170), 6, cv2.LINE_AA); dy = q * 6; cv2.line(fr, (460, int(430 + dy)), (1460, int(430 - dy)), (190, 196, 206), 9, cv2.LINE_AA)
        for x, y, s, c, t0 in ((460, 430 + dy, 'TRUE', CY, a), (1460, 430 - dy, 'A LIE', RED, a + .25)):
            u = ramp(t, t0, .25); cv2.line(fr, (x, int(y)), (x, int(y + 120)), (150, 158, 170), 4); box(fr, x, y + 230, 520, 220, c, u); mono(fr, s, x, y + 258, 100, c, u, 'c', 6)
        bign(fr, '?', W / 2, 970, 230, Y, ramp(t, b, .2)) if t > b else None
    return Ex(d, fn, [(0, 'scale', 'string'), (a, 'true', 'hit'), (a + .25, 'lie', 'hit'), (b, 'q', 'boom')], bgp('ow_doubt'), .25)
def paid(fr, t, F, x):
    for i, (w, s, c, dy) in enumerate((('Both', 'BERLIN', RED, 0), ('paid', 'LONDON', CY, 150))): u = ramp(t, F(w) + i * .1, .25); box(fr, 1662, 520 + dy, 440, 124, c, u); mono(fr, s, 1662 - 190, 536 + dy, 46, c, u, 'l', 3); mono(fr, 'PAID', 1662 + 190, 534 + dy, 40, Y, u, 'r', 3)
def Xmoscow(d, F):
    a = max(.35, F('Moscow') - .18)
    def fn(fr, t):
        u = clamp((t - a) / .34); k = abs(math.cos(math.pi * u)); s = photo('presspass', 620, 700, .3, cap='GERMAN REPORTER', src='SOURCE: ' + PD) if u < .5 else silmos(); z = cv2.resize(s, (max(4, int(s.shape[1] * k)), s.shape[0])) if k < .995 else s; put(fr, z, W / 2, 540, 1, 0, 1 + .02 * t + .05 * math.sin(math.pi * u), how='none')
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (a, 'flip', 'whoosh2'), (a + .22, 'moscow', 'boom')], 'room')
def silmos():
    def q(z): z.rectangle((18, 18, 633, 813), outline=(140, 30, 30), width=6); f = CT.font('inter', 114); z.text(((652 - f.getlength('MOSCOW')) / 2, 320), 'MOSCOW', font=f, fill=(176, 26, 30)); f = CT.font('mono', 40); z.text(((652 - f.getlength('HIS REAL BOSS')) / 2, 220), 'HIS REAL BOSS', font=f, fill=INK); [z.line((90, 560 + i * 44, 562 - (i % 3) * 70, 560 + i * 44), fill=(160, 130, 100), width=5) for i in range(5)]
    return paper(652, 832, q, (232, 214, 184), ('silmos',))
def Xkgb(d, F):
    """a KGB family: three files, one stamp each"""
    a = F('KGB')
    def fn(fr, t):
        CT.kicker(fr, 'A KGB FAMILY', W / 2, 130, t, 0)
        for i, s in enumerate(('HIS FATHER', 'HIS BROTHER', 'OLEG')): x = 420 + i * 540; put(fr, silcard(380, 460, s) if i < 2 else photo('gor07', 380, 460, .1, cap='OLEG', src='SOURCE: ' + PD), x, 560, ramp(t, .05 + i * .16, .3), (-2, 1.5, 2)[i]); AN.stamp(fr, t, a + .05 + i * .16, 'KGB', x / W, 905 / H, 'red', -7)
    return Ex(d, fn, [(.05 + i * .16, 'file', 'paper_pin') for i in range(3)] + [(a + .05 + i * .16, 'stamp', 'stamp') for i in range(3)], 'room')
def Xladder(d, F):
    """he is about to reach the top of the KGB's London station; under the table a thread runs to MI6"""
    a, b = F('station') - .3, F('MI6') - .1
    def fn(fr, t):
        CT.kicker(fr, "THE KGB'S LONDON STATION", W / 2, 90, t, 0); P = [(W / 2, 260, 620, 'HEAD OF STATION')] + [(560 + i * 800, 500, 480, s) for i, s in enumerate(('DEPUTY', 'SECURITY'))] + [(400 + i * 373, 720, 300, 'OFFICER') for i in range(4)]
        for x, y, w, s in P[1:]: cv2.line(fr, (int(x), int(y - 45)), (int(W / 2), 310), (110, 116, 126), 4, cv2.LINE_AA)
        for i, (x, y, w, s) in enumerate(P): u = ramp(t, .05 + i * .05, .25); hot = i == 0 and t > a; box(fr, x, y, w, 96, Y if hot else (150, 158, 170), u); mono(fr, s, x, y + 14, 42 if i else 48, Y if hot else WH, u, 'c', 3)
        u = ease(ramp(t, a - .1, .6)); x, y = lerp(560, W / 2 - 440, u), lerp(400, 250, u); put(fr, photo('gor07', 150, 180, .1), x, y, ramp(t, .2, .25), -3); redthread(fr, (x, y + 90), (300, 950), ramp(t, b - .25, .45), 9, 40); v = ramp(t, b, .2); box(fr, 330, 960, 330, 130, CY, v); mono(fr, 'MI6', 330, 990, 84, CY, v, 'c', 8)
    return Ex(d, fn, [(0, 'org', 'type_short'), (a, 'climb', 'hit'), (max(0, b - .25), 'motif:thread', 'string'), (b, 'mi6', 'boom')])
def Xpages(d, F):
    """page after page under the spy camera"""
    a = F('thousands')
    def fn(fr, t):
        n = int(clamp((t + .1) / max(a + .5, .5)) * 60)
        for i in range(min(60, n)): x, y = 160 + (i % 12) * 146, 170 + (i // 12) * 185; r = np.random.RandomState(i); cv2.rectangle(fr, (x - 58, y - 78), (x + 58, y + 78), (196, 214, 220), -1); [cv2.line(fr, (x - 44, y - 58 + j * 17), (x + int(r.randint(0, 44)), y - 58 + j * 17), (120, 128, 132), 4) for j in range(7)]
        f = .5 - abs((t * 9) % 1 - .5); fr += 22 * f if t < a + .5 else 0; CT.panel(fr, (300, 480, 2260, 900), r=160, feather=110, a=.85 * ramp(t, a - .1, .25)); text(fr, [('Thousands ', 'key', Y, (Y, 30, 5)), ('of pages', 'serif', WH)], 170, W / 2, 560, t, a)
    return Ex(d, fn, [(i * .16, 'shutter', 'shutter') for i in range(int((a + .5) / .16))] + [(a, 'text', 'hit')])
def Xsignal(d, F):
    """what a plastic bag on a street corner meant: the message and the man who carries it"""
    a = max(.25, F('get') - .1)
    def fn(fr, t):
        CT.kicker(fr, 'HIS ESCAPE SIGNAL', W / 2, 110, t, 0); x, y = 1370, 520; person(fr, x, y, 420, Y); u = eout(ramp(t, .1, .3))
        if u > 0: bx, by = x + 205, y + 40; cv2.ellipse(fr, (bx, by - 10), (34, int(52 * u)), 0, 180, 360, WH[::-1], 8, 16); poly(fr, [(bx - 62, by - 10), (bx + 62, by - 10), (bx + 78, by + int(150 * u)), (bx - 78, by + int(150 * u))], WH)
        text(fr, [('Get me ', 'serif', WH), ('out', 'key', Y, (Y, 30, 5))], 170, 600, 470, t, a); v = eout(ramp(t, a + .3, .4))
        if v > 0: cv2.line(fr, (880, 560), (int(880 + 230 * v), 560), RED[::-1], 9, 16)
        if v >= 1: cv2.line(fr, (1110, 560), (1075, 532), RED[::-1], 9, 16); cv2.line(fr, (1110, 560), (1075, 588), RED[::-1], 9, 16)
    return Ex(d, fn, [(0, 'signal', 'whoosh_soft'), (.1, 'bag', 'paper'), (a, 'text', 'hit'), (a + .3, 'line', 'marker', .4)])
def Xreceipt(d, F):
    """a store receipt: what she bought stays blacked out until the next line"""
    a, b = F('bought'), F('give')
    def dr(q):
        f = lambda n: CT.font('mono', n)
        q.text((330, 60), 'RECEIPT', font=f(54), fill=(30, 28, 26), anchor='mm'); q.line((50, 110, 610, 110), fill=(90, 84, 74), width=3)
        for i, (l, r) in enumerate((('ITEM', ''), ('QUANTITY', '1'), ('PAID', 'YES'))): q.text((50, 190 + i * 95), l, font=f(38), fill=(60, 56, 50), anchor='lm'); q.text((610, 190 + i * 95), r, font=f(38), fill=(30, 28, 26), anchor='rm')
        q.line((50, 450, 610, 450), fill=(90, 84, 74), width=3)
    def fn(fr, t):
        put(fr, paper(660, 500, dr, key='rcpt51'), W / 2, 420, ramp(t, -.1, .3), 0); u = eout(ramp(t, .35, .35))
        if u > 0: cv2.rectangle(fr, (W // 2 - 90, 330), (int(W // 2 - 90 + 370 * u), 390), (14, 12, 12), -1)
        AN.stamp(fr, t, b, 'EVIDENCE', .825, .38, 'red', -9)
        if t >= a: text(fr, [('Something she ', 'serif', WH), ('bought', 'key', Y, (Y, 30, 5))], 110, W / 2, 850, t, a)
    return Ex(d, fn, [(0, 'receipt', 'paper_pin'), (.35, 'black', 'marker', .3), (a, 'text', 'tick_big'), (b, 'stamp', 'stamp')], 'room')
def Xcode(d, F):
    """one call from Moscow to MI6: the code travels down the line and turns into its meaning"""
    a, b = max(.5, F('Soviet') - .15), F('attack')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT THE CODE MEANT', W / 2, 110, t, 0); x0, x1, y = 400, 1520, 420; u = eout(ramp(t, .1, a))
        for x, c, s in ((x0, Y, 'A CALL IN MOSCOW'), (x1, CY if 'CY' in globals() else (255, 215, 90), 'MI6')): person(fr, x, y + 10, 250, c); mono(fr, s, x, y + 210, 32, WH)
        cv2.line(fr, (x0 + 150, y), (x1 - 150, y), (70, 70, 76), 4, 16); xe = int(x0 + 150 + (x1 - x0 - 300) * u); cv2.line(fr, (x0 + 150, y), (xe, y), (60, 60, 235), 7, 16); cv2.circle(fr, (xe, y), 13, (90, 90, 255), -1, 16)
        if t >= a: text(fr, [('A Soviet ', 'serif', WH), ('attack', 'key', Y, (Y, 30, 5))], 150, W / 2, 860, t, a)
    return Ex(d, fn, [(0, 'call', 'type_short'), (.1, 'line', 'data', a - .1), (a, 'text', 'hit')])
def Xmatch(d, F):
    a = F('helped') if 'helped' in TXT['L033'] else .8
    def fn(fr, t):
        CT.kicker(fr, 'THE MANUAL AND THE PHOTO', W / 2, 110, t, 0); put(fr, photo('ciaminox', 660, 470, .5, cap="PENKOVSKY'S FILM", src='SOURCE: ' + CIA), 520, 520, ramp(t, -.1, .3), -2.5); put(fr, photo('u2a', 660, 470, .45, cap='CUBA FROM ABOVE', src='SOURCE: ' + PD), 1400, 520, ramp(t, .15, .3), 2.5); redthread(fr, (800, 470), (1130, 470), ramp(t, .5, .4), 10, 50); u = eout(ramp(t, .8, .4)); cv2.ellipse(fr, (1400, 500), (190, 130), 0, -90, -90 + 360 * u, RED[::-1], 10, cv2.LINE_AA) if u > 0 else None; text(fr, [('Now they knew ', 'serif', WH), ('what it was', 'key', Y, (Y, 24, 4))], 100, W / 2, 965, t, min(d - .9, 1.0))
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.15, 'photo2', 'paper_pin'), (.5, 'motif:thread', 'string'), (.8, 'ring', 'marker', .4), (min(d - .9, 1.0), 'text', 'tick_big')], 'room')
def Xearly(d, F):
    a, b = F('year'), F('two')
    def fn(fr, t):
        CT.kicker(fr, "STALIN'S FIRST ATOMIC BOMB", W / 2, 150, t, 0); u = eout(ramp(t, a - .15, .6)); x0 = 1560; x1 = lerp(x0, 900, u); cv2.line(fr, (240, 560), (1700, 560), (120, 126, 136), 8, cv2.LINE_AA)
        for i in range(8): cv2.line(fr, (240 + i * 208, 540), (240 + i * 208, 580), (120, 126, 136), 5)
        cv2.circle(fr, (x0, 560), 26, (110, 110, 118), 5, cv2.LINE_AA); mono(fr, 'WITHOUT SPIES', x0, 660, 40, GR, 1, 'c', 3); cv2.line(fr, (int(x1), 560), (x0, 560), (45, 40, 235), 12, cv2.LINE_AA); cv2.circle(fr, (int(x1), 560), 34, Y[::-1], -1, cv2.LINE_AA); mono(fr, 'WITH THEM', x1, 480, 46, Y, u, 'c', 4); text(fr, [('Perhaps ', 'serif', WH), ('1 to 2 years', 'key', Y, (Y, 28, 5)), (' early', 'serif', WH)], 130, W / 2, 880, t, a)
    return Ex(d, fn, [(0, 'line', 'type_short'), (max(0, a - .15), 'slide', 'route', .6), (a, 'text', 'hit')])
def Xsonya(d, F):
    a = F('Sorge') - .1
    def fn(fr, t):
        put(fr, silcard(380, 460, 'SONYA', 'THE COURIER'), W / 2, 420, ramp(t, -.1, .25), 0); put(fr, photo('fu_police', 380, 460, .15, cap='FUCHS: No. 5', src='SOURCE: NATIONAL ARCHIVES UK'), 380, 600, ramp(t, .05, .25), -3); put(fr, photo('sorge40', 380, 460, .1, cap='SORGE: No. 9', src='SOURCE: CC BY-SA 3.0 DE'), 1540, 600, ramp(t, a, .25), 3); redthread(fr, (560, 420), (780, 330), ramp(t, .2, .3), 9, 20); redthread(fr, (1140, 330), (1370, 420), ramp(t, a + .1, .3), 9, 20); text(fr, [('One helper, ', 'serif', WH), ('two spies', 'key', Y, (Y, 26, 4))], 110, W / 2, 1000, t, a + .35)
    return Ex(d, fn, [(0, 'photos', 'paper_pin'), (.2, 'motif:thread', 'string'), (a, 'sorge', 'paper_pin'), (a + .1, 'thread2', 'string'), (a + .35, 'text', 'tick_big')], 'room')
def Xdecode(d, F):
    a = F('was') if 'was' in TXT['L056'] else .6; r = np.random.RandomState(3); D = r.randint(0, 10, (7, 9, 5)); nm = 'KLAUS FUCHS'
    def fn(fr, t):
        g = np.zeros((H, W, 3), np.uint8)
        for j in range(7):
            for i in range(9): s = ''.join(str((int(q) + (int(t * 14) if (i * 3 + j) % 4 == 0 else 0)) % 10) for q in D[j, i]); cv2.putText(g, s, (110 + i * 196, 170 + j * 130), cv2.FONT_HERSHEY_DUPLEX, 1.5, (84, 104, 74), 2, cv2.LINE_AA)
        fr += g; cv2.rectangle(fr, (0, 420), (W, 660), (16, 12, 10), -1); k = int(clamp((t - .15) / max(.4, min(1.0, d * .5))) * len(nm)); mono(fr, ''.join(c if i < k or c == ' ' else str(int(t * 30 + i * 3) % 10) for i, c in enumerate(nm)), W / 2, 590, 150, Y, 1, 'c', 12)
    return Ex(d, fn, [(0, 'decode', 'decode', min(1.1, d * .6)), (.15 + min(1.0, d * .5), 'name', 'hit')])
def Xhead(d, F):
    a = F('memorised'); b = F('work')
    def fn(fr, t):
        CT.kicker(fr, 'HER METHOD', W / 2, 110, t, 0); person(fr, 1390, 600, 640, (62, 74, 96)); g = clamp((t - .2) / 1.6)
        for i in range(9):
            u = (t - .1 - i * .19) / .75
            if 0 < u < 1: e = ease(u); x, y = lerp(330, 1390, e), lerp(620, 395, e) - 220 * math.sin(math.pi * e); s = lerp(1, .22, e); w, h = int(120 * s), int(160 * s); cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), (206, 222, 228), -1); [cv2.line(fr, (int(x - w * .75), int(y - h * .7 + j * h * .28)), (int(x + w * .6), int(y - h * .7 + j * h * .28)), (130, 136, 142), max(1, int(6 * s))) for j in range(6)]
        put(fr, paper(300, 400, lambda q: (q.text((40, 30), 'SECRET', font=CT.font('mono', 46), fill=(176, 26, 30)), [q.line((40, 120 + i * 36, 260 - (i % 3) * 40, 120 + i * 36), fill=(120, 104, 84), width=5) for i in range(7)]), key=('sec',)), 330, 640, ramp(t, -.1, .2), -3); cv2.circle(fr, (1390, 395), int(120 + 8 * math.sin(t * 9)), Y[::-1], int(3 + 5 * g), cv2.LINE_AA); text(fr, [('Nothing ', 'key', Y, (Y, 24, 4)), ('on paper', 'serif', WH)], 110, 620, 985, t, a)
    return Ex(d, fn, [(0, 'page', 'paper_pin')] + [(.1 + i * .38, 'page_fly', 'whoosh_soft') for i in range(5)] + [(a, 'text', 'tick_big')], bgp('mo_memo'), .16)
def Xfamily(d, F):
    a, b, c = F('brother'), F('sister'), F('helped') if 'helped' in TXT['L062'] else F('catch')
    def fn(fr, t):
        CT.kicker(fr, 'THE MONTES FAMILY', W / 2, 100, t, 0); cv2.line(fr, (420, 300), (1500, 300), (150, 158, 170), 6); [cv2.line(fr, (x, 300), (x, 380), (150, 158, 170), 6) for x in (420, 960, 1500)]
        put(fr, photo('mon', 380, 420, .2, cap='ANA', src='SOURCE: ' + FBI), 960, 600, ramp(t, -.1, .2)); put(fr, silcard(380, 420, 'HER BROTHER'), 420, 600, ramp(t, a - .1, .25), -2); put(fr, silcard(380, 420, 'HER SISTER'), 1500, 600, ramp(t, b - .1, .25), 2); AN.stamp(fr, t, F('FBI') - .05, 'FBI', 420 / W, 958 / H, 'cyan', -6); AN.stamp(fr, t, b + .4, 'FBI', 1500 / W, 958 / H, 'cyan', -6); AN.stamp(fr, t, c + .1, 'SPY FOR CUBA', 960 / W, 978 / H, 'red', -4)
    return Ex(d, fn, [(0, 'tree', 'type_short'), (max(0, a - .1), 'brother', 'paper_pin'), (F('FBI') - .05, 'fbi', 'stamp'), (b - .1, 'sister', 'paper_pin'), (b + .4, 'fbi2', 'stamp'), (c + .1, 'spy', 'stamp')], 'room')
def Xring(d, F):
    a = F('ring') - .2
    def fn(fr, t):
        CT.kicker(fr, 'A CUBAN SPY RING, 1998', W / 2, 110, t, 0); n = 8; br = ramp(t, a, .4); P = [(W / 2 + 330 * (1 + .25 * eout(br)) * math.cos(i * 2 * math.pi / n + .1 * t), 600 + 310 * (1 + .12 * eout(br)) * math.sin(i * 2 * math.pi / n + .1 * t)) for i in range(n)]
        for i in range(n):
            q = P[(i + 1) % n]; redthread(fr, P[i], q, ramp(t, .05 + i * .06, .2), 7, 0) if t < a else None
            person(fr, P[i][0], P[i][1], 170 * eback(ramp(t, i * .05, .2)), lerp3((210, 60, 55), (90, 92, 98), br))
        AN.stamp(fr, t, a, 'BROKEN', .5, .555, 'yellow', -7)
    return Ex(d, fn, [(i * .1, 'node', 'pin') for i in range(4)] + [(.05, 'motif:thread', 'string'), (a, 'break', 'snap'), (a + .02, 'stamp', 'stamp')])
def laptop(fr, x, y, s, c, u, lab):
    if u <= 0: return
    k = eback(u) * s; p = lambda a, b: (int(x + a * k), int(y + b * k)); cv2.rectangle(fr, p(-120, -130), p(120, 30), (34, 30, 28), -1); cv2.rectangle(fr, p(-104, -116), p(104, 16), (118, 96, 44), -1); cv2.rectangle(fr, p(-120, -130), p(120, 30), c[::-1], 5, cv2.LINE_AA); poly(fr, [p(-120, 34), p(120, 34), p(158, 84), p(-158, 84)], (66, 62, 60)); mono(fr, lab, x, y + 130 * s, int(32 * s), WH, u, 'c', 2)
def laptops(fr, t, F, x): laptop(fr, x, 560, 1.05, RED, ramp(t, F('spy') - .1, .25), "THE SPY'S LAPTOP")
def laptops2(fr, t, F, x): laptop(fr, x, 560, 1.05, Y, ramp(t, F('Montes') - .1, .25), "ANA'S LAPTOP"); tick(fr, x, 545, ramp(t, F('one'), .2), GN, 1.6)
def Xnobody(d, F):
    a = F('man')
    def fn(fr, t):
        for i in range(7): person(fr, 270 + i * 230, 560, 420, lerp3((74, 80, 92), RED, ramp(t, a, .3)) if i == 3 else (74, 80, 92)); 
        x = lerp(200, 1720, clamp(t / max(a, .5))); fr += np.exp(-((XX - x) / 150) ** 2)[..., None] * np.float32([50, 60, 66]) * (1 - ramp(t, a, .3)); text(fr, [('Nobody ', 'key', Y, (Y, 28, 5)), ('looks twice', 'serif', WH)], 130, W / 2, 960, t, .15)
    return Ex(d, fn, [(0, 'row', 'whoosh_soft'), (.15, 'text', 'tick_big'), (a, 'red', 'hit')], bgp('ph_smoke'), .2)
def Xfive(d, F):
    a = F('British'); B = ['MI6', 'MI5', 'FOREIGN OFFICE', 'THE TREASURY', 'THE BBC']
    def fn(fr, t):
        CT.kicker(fr, 'INSIDE THE BRITISH ESTABLISHMENT', W / 2, 90, t, 0)
        for i, s in enumerate(B): x = 280 + i * 340; u = ramp(t, .05 + i * .07, .2); person(fr, x, 790, 300 * eback(u), RED if i == 0 else (120, 60, 58)) if u > 0 else None; v = ramp(t, .25 + i * .10, .3); redthread(fr, (x, 690), (x, 360), v, 8, 0); q = ramp(t, .45 + i * .10, .2); box(fr, x, 300, 310, 116, CY, q); mono(fr, s, x, 314, 32 if len(s) > 5 else 60, CY, q, 'c', 2)
        mono(fr, 'PHILBY', 280, 990, 40, Y, ramp(t, .3, .2), 'c', 4)
    return Ex(d, fn, [(.05 + i * .14, 'man', 'pin') for i in range(3)] + [(.25, 'motif:thread', 'string'), (.45, 'box', 'tick_big'), (.75, 'box', 'tick_big')])
def Xhunter(d, F):
    a, b = F('hunting') if 'hunting' in TXT['L069'] else F('charge'), F('charge')
    def d_(q): q.rectangle((16, 16, 1183, 703), outline=(120, 92, 54), width=5); f = CT.font('mono', 44); q.text(((1200 - f.getlength('BRITISH INTELLIGENCE')) / 2, 70), 'BRITISH INTELLIGENCE', font=f, fill=INK); f = CT.font('serif', 104); q.text(((1200 - f.getlength('Anti-Soviet Section')) / 2, 190), 'Anti-Soviet Section', font=f, fill=INK); f = CT.font('mono', 48); q.text((150, 440), 'HEAD:', font=f, fill=INK); q.line((330, 500, 1050, 500), fill=INK, width=4); q.text((150, 570), 'TASK: FIND SOVIET SPIES', font=f, fill=INK)
    def fn(fr, t): put(fr, paper(1200, 720, d_, (226, 206, 168), ('sect',)), W / 2, 540, ramp(t, -.1, .3), -1.2, 1 + .012 * t); text(fr, [('Kim Philby', 'key', DRED)], 92, 1060, 655, t, b); u = eout(ramp(t, a, .5)); cv2.line(fr, (505, 838), (int(505 + 740 * u), 822), RED[::-1], 9, cv2.LINE_AA) if u > 0 else None
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (b, 'name', 'type_short'), (a, 'line', 'marker', .5)], 'room')
def Xbook(d, F):
    a = F('started')
    def fn(fr, t): mini(fr, 3, 480, 500, 620, ramp(t, 0, .25)); mini(fr, 2, 1440, 500, 620, ramp(t, .1, .25), .6); redthread(fr, (700, 640), (1220, 640), ramp(t, a - .45, .5), 12, 80, eout(ramp(t, a + .1, .2))); text(fr, [('One book ', 'serif', WH), ('started it', 'key', Y, (Y, 26, 4))], 120, W / 2, 930, t, a)
    return Ex(d, fn, [(0, 'motif:drawers', 'drawer_in'), (a - .45, 'thread', 'string'), (a, 'text', 'hit')], bgp('ha_book'), .2)
def Xanon(d, F):
    a = F('name')
    def d_(q): q.text((70, 60), 'DEAR FRIENDS,', font=CT.font('mono', 44), fill=INK); [q.line((70, 170 + i * 52, 830 - (i % 3) * 110, 170 + i * 52), fill=(150, 128, 98), width=6) for i in range(6)]; q.text((70, 545), 'SIGNED:', font=CT.font('mono', 44), fill=INK); q.line((300, 595, 830, 595), fill=INK, width=4)
    def fn(fr, t):
        put(fr, paper(900, 680, d_, (230, 212, 178), ('anon',)), W / 2, 500, ramp(t, -.1, .25), -1.5, 1 + .012 * t); u = ramp(t, a - .1, .2)
        if u > 0: cv2.rectangle(fr, (800, 690), (int(lerp(800, 1330, eout(u))), 770), (14, 12, 12), -1)
        text(fr, [('No name. ', 'key', Y, (Y, 24, 4)), ('Ever.', 'serif', WH)], 120, W / 2, 985, t, a)
    return Ex(d, fn, [(0, 'letter', 'paper_pin'), (max(0, a - .1), 'black', 'marker', .3), (a, 'text', 'tick_big')], 'room')
def Xthree(d, F):
    a = F('three')
    def d_(q): q.text((80, 60), 'TO THE KGB', font=CT.font('mono', 48), fill=INK); [q.text((150, 220 + i * 130), f'KGB OFFICER No. {i + 1}', font=CT.font('mono', 54), fill=INK) for i in range(3)]; [q.line((80, 640 + i * 44, 1000 - (i % 2) * 180, 640 + i * 44), fill=(150, 128, 98), width=6) for i in range(3)]
    def fn(fr, t):
        put(fr, paper(1100, 800, d_, (230, 212, 178), ('three',)), W / 2, 540, ramp(t, -.1, .25), 0, 1.); 
        for i in range(3): u = eout(ramp(t, a + i * .22, .35)); cv2.ellipse(fr, (W // 2 - 30, 385 + i * 130), (420, 62), -1, -100, -100 + 360 * u, RED[::-1], 10, cv2.LINE_AA) if u > 0 else None
        AN.stamp(fr, t, F('working'), 'WORKING FOR AMERICA', .60, .84, 'red', -5)
    return Ex(d, fn, [(0, 'letter', 'paper_pin')] + [(a + i * .22, 'ring', 'marker', .35) for i in range(3)] + [(F('working'), 'stamp', 'stamp')], 'room')
def lamps(F):
    """three portraits: all lit, then two lamps go dark"""
    b = F('Two'); c = F('executed') - .1
    def f(fr, t, M, px):
        for x, off in ((.503, b + .15), (.77, c)):
            k = 1 - ramp(t, off, .12); k *= .55 + .45 * (math.sin(t * 60) > -.6) if off - .25 < t < off else 1
            if k > 0: X0, Y0 = AN.P(M, x, .43); g = np.exp(-(((XX - X0) / 170) ** 2 + ((YY - Y0) / 260) ** 2) * 1.1); fr += g[..., None] * np.float32([34, 70, 112]) * k; X1, Y1 = AN.P(M, x - .003, .225); fr += np.exp(-(((XX - X1) / 34) ** 2 + ((YY - Y1) / 12) ** 2))[..., None] * np.float32([150, 215, 255]) * k
    return f, [(b + .15, 'lamp_off', 'slam'), (c, 'lamp_off', 'slam')]
def tenlamps(F):
    a = F('ten'); X0 = [.35, .385, .418, .452, .487, .521, .555, .588, .623, .657]
    def f(fr, t, M, px):
        for i, x in enumerate(X0):
            k = 1 - ramp(t, a + i * .20, .08); cx, cy = AN.P(M, x, .447); r = .0135 * W * M[0, 0]
            if k > 0 and i < 7: cv2.circle(fr, (int(cx), int(cy)), int(r), (90, 210, 120), -1, cv2.LINE_AA)
            if k > 0: fr[max(0, int(cy - 90)):int(cy + 90), max(0, int(cx - 90)):int(cx + 90)] += np.exp(-((XX[:180, :180] - 90) ** 2 + (YY[:180, :180] - 90) ** 2) / 1500)[..., None][:fr[max(0, int(cy - 90)):int(cy + 90)].shape[0]] * np.float32([40, 110, 55]) * k
            elif i >= 7: cv2.circle(fr, (int(cx), int(cy)), int(r * 1.35), (18, 24, 20), -1, cv2.LINE_AA)
    return f, [(a + i * .20, 'lamp', 'click_off') for i in range(10)]
def Xlist3(d, F):
    a = F('three')
    def d_(q): q.text((60, 40), 'THE LIST', font=CT.font('mono', 50), fill=DRED); [q.text((60, 150 + i * 92), s, font=CT.font('mono', 46), fill=INK) for i, s in enumerate(('KGB OFFICER No. 1', 'KGB OFFICER No. 2', 'KGB OFFICER No. 3'))]; [q.line((60, 460 + i * 44, 620 - (i % 3) * 90, 460 + i * 44), fill=(150, 128, 98), width=6) for i in range(5)]
    def f(fr, t, M, px):
        put(fr, paper(760, 720, d_, (232, 214, 180), ('l3',)), 1400, 540, ramp(t, .05, .3), 2, how='right')
        for i in range(3): tick(fr, 1690, 385 + i * 92, ramp(t, a + i * .22, .2), DRED, .9)
        AN.stamp(fr, t, F('Hanssen'), 'NAMED TWICE', .73, .72, 'red', -7)
    return Still('am_list', d, 'dolly_in', [(f, [(.05, 'list', 'paper_pin')] + [(a + i * .22, 'tick', 'marker', .2) for i in range(3)] + [(F('Hanssen'), 'stamp', 'stamp')])])
def Xthread18(d, F):
    """the ten drawers; the red thread runs from 1 to 8"""
    a = F('spying') if 'spying' in TXT['L087'] else F('been'); P = {n: (240 + ((10 - n) % 5) * 360, 330 if n > 5 else 720) for n in range(1, 11)}
    def fn(fr, t):
        for n in range(10, 0, -1): mini(fr, n, *P[n], 320, 1, .7 if n in (1, 8) and t > a - .1 else 0.)
        fr *= 1 if t < a else 1; redthread(fr, (P[1][0], P[1][1] + 10), (P[8][0], P[8][1] + 60), ramp(t, a - .4, .7), 13, -60)
        for n in (1, 8): u = ramp(t, a + (.25 if n == 8 else -.4), .25); glowbox(fr, P[n][0] - 168, P[n][1] - 98, P[n][0] + 168, P[n][1] + 98, Y if n == 8 else RED, u)
        text(fr, [('Drawer 1 ', 'key', RED), ('leads to ', 'serif', WH), ('drawer 8', 'key', Y, (Y, 24, 4))], 110, W / 2, 1000, t, a + .3)
    return Ex(d, fn, [(0, 'motif:drawers', 'drawer_in'), (max(0, a - .4), 'thread', 'route', .7), (a + .25, 'eight', 'boom'), (a + .3, 'text', 'tick_big')], 'grid', rate=.02)
def d18(fr, t, F, x): mini(fr, 1, x, 560, 430, ramp(t, F('one') - .1, .2), .6); mini(fr, 8, x, 900, 430, ramp(t, F('eight') - .1, .2), .6); redthread(fr, (x, 640), (x, 850), ramp(t, F('sold'), .3), 12, 0)
def Xslips(d, F):
    a = F('thousands') if 'thousands' in TXT['L090'] else .4; b = F('bank')
    def mk(ttl, rows, c): return lambda q: (q.text((50, 40), ttl, font=CT.font('mono', 50), fill=c), [q.text((50, 170 + i * 96), s, font=CT.font('mono', 40), fill=INK) for i, s in enumerate(rows)], q.line((50, 120, 550, 120), fill=c, width=5))
    def fn(fr, t): CT.kicker(fr, 'LUNCH, THEN MONEY', W / 2, 110, t, 0); u = eout(ramp(t, a, .5)); put(fr, paper(600, 560, mk('LUNCH', ('WITH A SOVIET', 'DIPLOMAT', '', 'REPORTED TO CIA'), DRED), key=('lunch',)), lerp(W / 2, 560, u), 560, ramp(t, -.1, .25), -2); put(fr, paper(600, 560, mk('BANK DEPOSIT', ('A. AMES', 'IN CASH', '', 'THOUSANDS OF $'), (30, 90, 50)), (214, 226, 206), ('bank',)), 1360, 560, ramp(t, a, .3), 2); redthread(fr, (800, 500), (1120, 500), ramp(t, b - .1, .35), 10, 40)
    return Ex(d, fn, [(0, 'lunch', 'paper_pin'), (a, 'deposit', 'paper_pin'), (b - .1, 'motif:thread', 'string'), (b, 'coins', 'coins')], bgp('am_dates'), .22)
def Xweeks(d, F):
    a, b = F('weeks'), F('named')
    def fn(fr, t):
        CT.kicker(fr, '1985', W / 2, 130, t, 0); cv2.line(fr, (260, 560), (int(lerp(260, 1660, eout(ramp(t, 0, .5)))), 560), (150, 158, 170), 8, cv2.LINE_AA)
        for x, s, s2, c, t0 in ((520, '17 MAY', 'MOSCOW CALLS HIM HOME', CY, .25), (1400, '13 JUNE', 'AMES SAYS HE NAMED HIM', RED, b - .2)): u = ramp(t, t0, .25); cv2.circle(fr, (x, 560), int(28 * eback(u)), c[::-1], -1, cv2.LINE_AA) if u > 0 else None; mono(fr, s, x, 470, 84, c, u, 'c', 4); mono(fr, s2, x, 660, 38, WH, u, 'c', 2)
        v = ramp(t, a - .1, max(.5, b - a - .2)); X0 = 520; x1 = int(lerp(X0, 1400, v))
        if v > 0: cv2.line(fr, (X0, 560), (x1, 560), Y[::-1], 12, cv2.LINE_AA); [cv2.line(fr, (int(X0 + 880 * i / 27), 536), (int(X0 + 880 * i / 27), 584), (Y if i / 27 <= v else (90, 96, 106))[::-1], 4, cv2.LINE_AA) for i in range(1, 27)]; cv2.circle(fr, (x1, 560), 18, WH[::-1], -1, cv2.LINE_AA)
        if v > 0 and t < b + .3: k = 1 - ramp(t, b + .1, .2); bign(fr, str(int(round(27 * v))), 960, 880, 190, Y if v >= 1 else WH, ramp(t, a - .1, .2) * k); mono(fr, 'DAYS EARLIER', 960, 960, 44, WH, ramp(t, a, .25) * k, 'c', 6)
        u = ramp(t, b + .3, .25); bign(fr, '?', 960, 900, int(300 * (1.4 - .4 * eout(u))), Y, u) if u > 0 else None; redthread(fr, (560, 560), (1360, 560), ramp(t, b + .1, .4), 9, 60)
    return Ex(d, fn, [(0, 'line', 'type_short'), (.25, 'may', 'hit'), (a - .1, 'days', 'counter', max(.5, b - a - .2)), (b - .2, 'june', 'hit'), (b + .1, 'thread', 'string'), (b + .3, 'q', 'boom')])
def Xscore(d, F):
    a = F('everyone') if 'everyone' in TXT['L101'] else .5; R_ = [('TRUST BROKEN', 10, .15), ('DAMAGE DONE', 10, a), ('COLDNESS', 9, F('died'))]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX: ALDRICH AMES', W / 2, 120, t, 0)
        for j, (s, v, t0) in enumerate(R_):
            y = 360 + j * 210; u = ramp(t, t0, .6); mono(fr, s, 150, y + 18, 50, WH, ramp(t, t0 - .1, .2), 'l', 3)
            for i in range(10): q = clamp(u * 10 - i) if i < v else 0; c = lerp3((52, 50, 50), lerp3((255, 196, 40), (235, 40, 45), i / 9.), q); cv2.rectangle(fr, (700 + i * 92, y - 40), (700 + i * 92 + 78, y + 40), c[::-1], -1)
            bign(fr, int(round(v * eout(u))), 1755, y + 40, 120, Y, 1) if u > 0 else None
    return Ex(d, fn, [(0, 'kicker', 'type_short')] + [(t0, 'bar', 'counter', .6) for _, _, t0 in R_] + [(t0 + .6, 'bar_land', 'hit') for _, _, t0 in R_])
def Xindex(d, F):
    a = F('twenty-nine') - .1; T = [('AMES', 29), ('HANSSEN', 28), ('PHILBY', 27), ('MONTES', 26), ('FUCHS', 25), ('ARNOLD', 24), ('PENKOVSKY', 20), ('GORDIEVSKY', 19), ('SORGE', 17), ('SNOW', 16)]
    def fn(fr, t):
        CT.kicker(fr, 'MY BETRAYAL INDEX, OUT OF 30', W / 2, 60, t, 0)
        for i in range(9, -1, -1):
            n, v = T[i]; t0 = .15 + (9 - i) * .10 if i else a; u = ramp(t, t0, .35); y = 188 + i * 85
            if u <= 0: continue
            e = eout(u); c = RED if i == 0 else (112, 120, 136); cv2.rectangle(fr, (560, y - 32), (int(560 + 1080 * v / 30 * e), y + 32), c[::-1], -1); mono(fr, f'{i + 1}', 90, y + 16, 46, Y if i == 0 else GR, u, 'l', 2); mono(fr, n, 520, y + 15, 42, Y if i == 0 else WH, u, 'r', 2); bign(fr, int(round(v * e)), 1740, y + 24, 70 if i else 88, Y if i == 0 else WH)
    return Ex(d, fn, [(.15 + i * .10, 'row', 'type_short') for i in range(9)] + [(a, 'ames', 'boom'), (a + .35, 'score', 'hit')])
def Kstat(a, kw, **k): return lambda d, F: statement(d, a, kw, **k)
# ---------------------------------------------------------------- maps
HAM, LON, LIS, TOK, MOS, LEN, HEL, IST, WAS = (10, 53.55), (-.1, 51.5), (-9.14, 38.7), (139.7, 35.7), (37.6, 55.75), (30.3, 59.9), (24.9, 60.2), (29, 41), (-77, 38.9)
def Mham(d, F): (p, l), (q, m) = pin('Hamburg', HAM, .02, (80, -70), 'red'), pin('London', LON, max(.6, d - .8), (-70, 80), 'cyan'); return Map50(d, 'germany', [(0, 6, 52.8, 22, 2), (d, 4.6, 52.4, 16, 6)], dict(DE33=0., GBR=.2), pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.6, d - .9), pts=[HAM, (7.2, 54.1), (3, 52.8), LON])], kick="GERMANY'S MAN IN BRITAIN")
def Mlis(d, F): (p, l), (q, m) = pin('London', LON, .02, (80, -70), 'cyan'), pin('Lisbon', LIS, max(.6, F('Lisbon') - .2), (80, 60), 'yellow'); return Map50(d, 'west', [(0, -4.5, 45.8, 42, 2), (d, -5, 45.4, 38, 6)], dict(GBR=0., PRT=.4), pins=[p, q], labels=[l, m], dots=[dict(t=.4, d=max(.7, F('Lisbon') - .3), pts=[LON, (-7, 49), (-12, 44), LIS])], kick='1941')
def Mback(d, F): (p, l), (q, m) = pin('Lisbon', LIS, .02, (80, 60), 'yellow'), pin('London', LON, max(.6, d - .8), (80, -70), 'cyan'); return Map50(d, 'west', [(0, -5, 45.4, 38, 2), (d, -4.5, 45.8, 41, 6)], dict(GBR=0., PRT=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.05, d=max(.6, d - .9), pts=[LIS, (-12, 44), (-7, 49), LON], col='red')], kick='HE COMES BACK')
def Mtok(d, F):
    a = F('then') - .1; (p, l), (q, m) = pin('Tokyo', TOK, .02, (70, 80), 'orange'), pin('Moscow', MOS, .1, (-70, -70), 'red')
    return Map50(d, 'asia', [(0, 89, 47, 134, 2), (d, 88.5, 47.5, 126, 6)], dict(USSR=0., JPN=0.), pins=[p, q], labels=[l, m], dots=[dict(t=a + i * .5, d=.7, pts=[TOK, MOS], arc=True, bend=(-.10, 0., .10)[i], col=('yellow', 'orange', 'red')[i]) for i in range(3)], marks=[dict(text=str(i + 1), ll=(88, (62.5, 48, 31)[i]), t=a + i * .5 + .3, size=100, col=('yellow', 'orange', 'red')[i]) for i in range(3)], kick='A TRADE, OFFERED THREE TIMES')
def Mfin(d, F): (p, l), (q, m) = pin('Leningrad', LEN, .02, (80, 70), 'red'), pin('Finland', (26.5, 61.3), max(.7, d - .8), (-80, -80), 'cyan'); return Map50(d, 'finland', [(0, 28.8, 60.4, 12, 2), (d, 28.2, 60.7, 8.6, 6)], dict(USSR=0., FIN=.3), pins=[p, q], labels=[l, m, LS('SOVIET UNION', (30.9, 60.95), .1, size=40, col='white')], dots=[dict(t=.1, d=max(.7, d - .8), pts=[LEN, (28.9, 60.7), (27.7, 60.55), (26.9, 60.9)])], kick='THE SOVIET BORDER, 1985')
def Mist(d, F): (p, l), (q, m) = pin('Istanbul', IST, .02, (70, 80), 'yellow'), pin('London', LON, max(.6, d - 1.), (-60, -80), 'cyan'); return Map50(d, 'istan', [(0, 15, 47, 54, 2), (d, 13.5, 47.2, 50, 5)], dict(GBR=.2, TUR=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.2, d=max(.7, d - 1.1), pts=[IST, (20, 45), (8, 49), LON])], marks=[dict(text='MOLES?', ll=(-5, 45.8), t=max(.7, d - .8), size=90, col='red', sfx='hit')], kick='AN OFFER FROM ISTANBUL')
def Mvan(d, F): (p, l), (q, m) = pin('Istanbul', IST, .02, (-70, 80), 'yellow'), pin('Moscow', MOS, max(.6, F('Moscow') - .1), (-70, -80), 'red'); return Map50(d, 'istan', [(0, 31, 48.6, 60, 2), (d, 32, 48.8, 55, 5)], dict(USSR=0., TUR=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.1, d=max(.6, F('Moscow') - .1), pts=[IST, (33, 46), (37, 51), MOS], col='red')], kick='A PLANE TO MOSCOW')
def Mwas(d, F): (p, l), (q, m) = pin('London', LON, .02, (70, -80), 'cyan'), pin('Washington', WAS, max(.7, F('Washington') - .15), (-70, 80), 'yellow'); return Map50(d, 'atlantic', [(0, -36, 47, 98, 2), (d, -42, 46, 90, 6)], dict(GBR=0., USA=.3), pins=[p, q], labels=[l, m], dots=[dict(t=.2, d=max(.8, F('Washington') - .2), pts=[LON, (-30, 54), (-58, 47), WAS])], kick='AFTER THE ESCAPE')
Tg0 = lambda t, s, c='yellow': Tg(t, s, .05, .12, c)
RP = 'REAL PHOTO'
CARD = lambda n, w, kick, a, kw, facts, src, **k: (lambda d, F: person_card(d, n, max(.05, F(*(w if isinstance(w, tuple) else (w,)))), kick, a, kw, [(F(*(x if isinstance(x, tuple) else (x,))), s) for x, s in facts], src, **k))
M_ = lambda n, *an, **k: (lambda d, F: Mv(n, d, k.get('st', .05), k.get('sp', 1.), [a(F) if callable(a) else a for a in an], mv=k.get('mv', 'dolly_in'), focus=k.get('focus', (.5, .5)), sfx=k.get('sfx', 'whoosh_cut')))
P_ = lambda n, *an, **k: (lambda d, F: Still(n, d, k.get('mv', 'dolly_in'), [a(F) if callable(a) else a for a in an], k.get('focus', (.5, .5)), k.get('sfx', 'whoosh_cut')))
A_ = lambda n, src, *an, **k: (lambda d, F: Arch(n, d, src, k.get('z', (1.04, 1.15)), k.get('f', (.5, .4)), [a(F) if callable(a) else a for a in an], k.get('tag', RP)))
TG = lambda w, s, c='yellow', off=0.: (lambda F: Tg0(max(.1, F(*(w if isinstance(w, tuple) else (w,))) + off), s, c))
BK = lambda w, a, kw, y=.88, sz=130, off=-.05: (lambda F: bigk(max(.05, F(*(w if isinstance(w, tuple) else (w,))) + off), a, kw, y, sz))
def tenq(fr, t, F, x):
    for i in range(10): u = ramp(t, F('which') + i * .05, .2); X0, Y0 = x - 260 + (i % 5) * 130, 600 + (i // 5) * 190; box(fr, X0, Y0, 112, 160, RED if i == int(t * 8) % 10 else (150, 158, 170), u); bign(fr, '?', X0, Y0 + 38, 104, WH, u) if u > 0 else None
def slip(fr, t, F, x): put(fr, paper(560, 330, lambda q: (q.text((40, 34), 'TELEGRAM FROM MOSCOW', font=CT.font('mono', 36), fill=DRED), q.line((40, 90, 520, 90), fill=DRED, width=4), q.text((40, 120), 'SORGE?', font=CT.font('inter', 92), fill=INK), q.text((40, 250), 'UNKNOWN TO US', font=CT.font('mono', 40), fill=INK)), key=('slip',)), x, 760, ramp(t, F('know'), .3), -3)
def noname(d, F):
    a = F('never')
    def d_(q): q.rectangle((20, 20, 1179, 479), outline=(70, 60, 48), width=8); f = CT.font('serif', 70); s = 'the most brilliant soldier'; q.text(((1200 - f.getlength(s)) / 2, 90), s, font=f, fill=INK); s = 'of the Continental Army'; q.text(((1200 - f.getlength(s)) / 2, 180), s, font=f, fill=INK); q.line((260, 400, 940, 400), fill=INK, width=5)
    def fn(fr, t): put(fr, paper(1200, 500, d_, (178, 182, 180), ('stone',)), W / 2, 460, ramp(t, -.1, .3), 0, 1 + .012 * t); u = ramp(t, a, .25); cv2.ellipse(fr, (W // 2, 580), (400, 70), 0, -90, -90 + 360 * eout(u), RED[::-1], 10, cv2.LINE_AA) if u > 0 else None; text(fr, [('No ', 'serif', WH), ('name', 'key', Y, (Y, 28, 5))], 170, W / 2, 960, t, F('name') - .1)
    return Ex(d, fn, [(0, 'stone', 'thud'), (a, 'ring', 'marker', .4), (F('name') - .1, 'text', 'hit')], bgp('ar_hang'), .2)
def frames(fr, t, M, px):
    """view through the watcher's camera"""
    k = 1 if (t * 1.6) % 1 < .5 else .4; [(cv2.line(fr, (x, y), (x + dx, y), (240, 240, 240), 6), cv2.line(fr, (x, y), (x, y + dy), (240, 240, 240), 6)) for x, y, dx, dy in ((180, 215, 120, 90), (1740, 215, -120, 90), (180, 950, 120, -90), (1740, 950, -120, -90))]; cv2.circle(fr, (1660, 275), 14, (45, 40, 235) if k == 1 else (50, 40, 60), -1, cv2.LINE_AA)
def heart(t0, n=3, gap=.85): return (lambda fr, t, M, px: None), [(t0 + i * gap, 'heart', 'heartbeat') for i in range(n)]
WASHSAY = lambda ln, who: (lambda F, d: Say(ln, who, '' if not who else 'AI VOICE. HIS WORDS AS LAFAYETTE REMEMBERED THEM', F, d))
SC = {
 'L001': [(0, FA('L001', L, [('spies', 1, 'THE COUNTDOWN', 'Ten spies.', Y)], size=150)), ('And', FA('L001', RT, [('sold', 1, 'ONE OF THEM', 'sold out', Y), ('another', 1, 'ANOTHER ONE', 'on this list.', RED)], 'red', punch=('sold',), size=130)), (4.60, M_('cab_slam', sfx='slam'))],
 'L002': [(0, M_('op_plane', lambda F: Tg0(.15, 'MOSCOW, 1985'), sfx='jet')), ('A', M_('op_steps', TG('colonel', 'A KGB COLONEL'))), ('called', P_('op_file', BK('promotion', 'Called home for a ', 'promotion', sz=110)))],
 'L003': [(0, X11), ('somebody', P_('op_chair', lambda F: R(max(.2, F('given') - .1), .405, .68, .085, .20, 'red'), lambda F: heart(max(.2, F('given')), 2), focus=(.42, .6)))],
 'L004': [(0, FA('L004', L, [('count', 1, 'AS WE COUNT DOWN', 'ask yourself', Y)], size=130)), ('which', FA('L004', RT, [('which', 1, 'WHICH OF THEM', 'sold the other?', Y)], 'cold', prop=tenq, pev=(('which', 'cards', 'pin'),), size=112))],
 'L005': [(0, Xwall)],
 'L006': [(0, 'CONT'), ('Arthur', M_('ow_two', TG('Owens', 'ARTHUR OWENS', off=-.1))), (('a', 1), M_('ow_pub', BK('taste', 'A taste for ', 'money')))],
 'L007': [(0, P_('ow_hamb', TG('war', 'BEFORE THE WAR'), mv='truck_left')), ('hired', Mham)],
 'L008': [(0, P_('ow_lock', TG('MI5', 'MI5 LOCKS HIM UP', 'red'), mv='truck_right', sfx='door')), ('Then', M_('ow_cell', TG('radio', 'HE RADIOS GERMANY'))), ('from', P_('ow_morse', BK('nothing', 'As if ', 'nothing had happened', sz=110)))],
 'L009': [(0, lambda d, F: statement(d, 'Code name: ', 'Snow', '', .05, bgp('ow_batt'), 190)), ('He', M_('ow_spies', TG('first', 'THE FIRST OF MANY'))), ('that', Xturn)],
 'L010': [(0, Mlis), ('meet', P_('ow_lisbon', TG('German', 'HIS GERMAN BOSS', 'red'))), (('He', 1), Mback), ('knew', P_('ow_doubt', TG('worked', 'DID THEY REALLY KNOW?'), mv='push_diag')), (('MI5', 2), Xtf)],
 'L011': [(0, P_('ow_moor', BK('without', 'Without ', 'a trial'), mv='dolly_out')), ('for', M_('b_fu_cell', TG('rest', 'UNTIL THE END OF THE WAR'), sfx='door'))],
 'L012': [(0, FA('L012', L, [('paid', 1, 'PAID BY', 'both sides.', Y)], prop=paid, pev=(('Both', 'berlin', 'paper_pin'), ('paid', 'london', 'coins')), size=130)), ('And', FA('L012', RT, [('nobody', 1, 'NOBODY EVER', 'proved it.', Y), ('which', 1, 'WHICH SIDE', 'was he on?', RED)], 'cold', size=130))],
 'L013': [(0, 'CONT'), ('and', M_('so_face', BK('listened', 'Nobody ', 'listened'))), ('Richard', CARD('sorge_r', 'Sorge', "STALIN'S BEST SOURCE", 'Richard ', 'Sorge', [], PD, cy=.1))],
 'L014': [(0, A_('presspass', PD, lambda F: Tg(max(.1, F('German')), 'A GERMAN REPORTER', .023, .145), f=(.5, .3))), ('with', P_('so_desk', TG('Nazi', 'NAZI PARTY CARD', 'red'))), ('desk', M_('so_party', TG('embassy', 'THE GERMAN EMBASSY, TOKYO', off=-.3)))],
 'L015': [(0, Xmoscow)],
 'L016': [(0, P_('so_radio', TG('1941', 'SPRING 1941'))), ('warned', lambda d, F: Doc(d, 'telegram', [(0, .5, .30, 1.05), (d, .5, .42, .80)], src=PD, kick='THE WARNING', stamps=[(max(.6, F('invade') - .1), 'HITLER WILL ATTACK', .56, .72)])), (('Stalin', 2), P_('so_stalin', BK('believe', "He didn't ", 'believe it'), sfx='marker'))],
 'L017': [(0, lambda d, F: Mv('so_tanks', d, .02, 1., [Tg0(F('22nd') if '22nd' in TXT['L017'] else .3, '22 JUNE 1941', 'red')])), ('more', Cnt('GERMAN SOLDIERS', 3000000, 'CROSS THE BORDER', 'three', suf='+', dc=.8, size=250, bg=bgp('so_tanks'), dim=.2)), ('crossed', M_('b_so_V_invasion', sfx='boom'))],
 'L018': [(0, M_('so_arrest', TG('caught', 'TOKYO, OCTOBER 1941', 'red'), sfx='door')), ('According', Mtok)],
 'L019': [(0, FA('L019', L, [('general', 1, 'IF THE GENERAL', 'was right', Y), ('same', 1, 'MOSCOW GAVE', 'one answer', Y)], size=130)), ('We', FA('L019', RT, [('know', 1, "WE DON'T KNOW", 'anybody', RED), ('called', 1, 'NOBODY CALLED', 'Sorge.', RED)], 'cold', prop=slip, pev=(('know', 'slip', 'paper_pin'),), punch=('Sorge',), size=140))],
 'L020': [(0, P_('so_dawn', mv='crane_up', sfx='hush'))],
 'L021': [(0, 'CONT'), ('Oleg', CARD('gor07', 'Gordievsky', 'THE MAN ON THE PLANE', 'Oleg ', 'Gordievsky', [], PD, cy=.1, side=1))],
 'L022': [(0, Xkgb), ('But', P_('go_wall', TG('Berlin', 'BERLIN, 1961'), mv='truck_right')), ('Then', M_('go_tanks', TG('Prague', 'PRAGUE, 1968', 'red'), sfx='boom')), (('and', 1), Kstat('It ', 'disgusted him.', size=170, bg=bgp('go_tanks')))],
 'L023': [(0, P_('go_park', BK('yes', 'He said ', 'yes', sz=150))), ('By', P_('go_embassy', TG('1985', 'LONDON, 1985'), mv='dolly_out')), ('run', Xladder)],
 'L024': [(0, P_('go_telegram', BK('home', 'Come ', 'home', sz=150), sfx='paper_pin')), ('In', P_('go_brandy', lambda F: Dark(max(.2, F('drugged') - .1), .7, .45))), ('questioned', P_('go_drug', TG('questioned', 'FIVE HOURS OF QUESTIONS', 'red') if False else TG('questioned', 'QUESTIONED', 'red'), mv='truck_left')), ('just', M_('b_pe_dread', BK('watch', 'Just to ', 'watch him')))],
 'L025': [(0, Xsignal), ('had', P_('go_bag', mv='dolly_in')), ('holding', P_('go_baghand', lambda F: R(max(.1, F('bag') - .2), .50, .62, .19, .36, 'yellow'), sfx='whoosh_soft'))],
 'L026': [(0, Mfin), ('boot', M_('go_boot', TG('boot', 'INSIDE THE BOOT'))), ('with', M_('go_dogs', TG('dogs', 'SNIFFER DOGS', 'red'), lambda F: heart(max(.2, F('dogs')), 2, .7)))],
 'L027': [(0, FA('L027', L, [('dogs', 1, 'WHAT THREW OFF', 'the dogs?', Y), ('nappy', 1, 'A DIRTY', 'nappy.', Y)], punch=('nappy',), size=140)), ('One', P_('go_nappy', TG('baby', 'ON THE BOOT', off=-.2))), ('right', FA('L027', RT, [('above', 1, 'RIGHT ABOVE', 'his head.', Y)], size=140))],
 'L028': [(0, P_('drw_thread8', BK('sold', 'Somebody ', 'sold him'), mv='crane_down', sfx='string'))],
 'L029': [(0, 'CONT'), ('hands', M_('pe_give', TG('box', 'A BOX OF SWEETS'))), ('with', M_('b_pe_kids'))],
 'L030': [(0, P_('pe_film', lambda F: R(max(.1, F('film') - .3), .50, .72, .17, .17, 'red'), focus=(.5, .65)))],
 'L031': [(0, P_('pe_colonel', TG('Soviet', 'A SOVIET COLONEL', 'red'))), ('Oleg', CARD('penk63', 'Penkovsky', 'NUMBER SEVEN', 'Oleg ', 'Penkovsky', [], PD, cy=.05)), ('Nobody', lambda d, F: Mv('pe_volunteer', d, .02, 1.)), (('He', 1), A_('ciapass', CIA, BK('volunteered', 'He ', 'volunteered'), tag='HIS REAL PASS', f=(.5, .3)))],
 'L032': [(0, P_('pe_minox', TG('photographed', 'A SPY CAMERA'), sfx='shutter')), ('thousands', Xpages), ('Among', A_('r12', CIA, TG('manuals', 'THE MISSILE IN THE MANUALS', off=-.1) if False else (lambda F: Tg(max(.1, F('missiles') - .1), 'THE R-12 MISSILE', .023, .86, 'red')), f=(.5, .5))), ('Moscow', M_('pe_missile', TG('Cuba', 'BOUND FOR CUBA', 'red', -.2)))],
 'L033': [(0, M_('b_pe_missdawn2', TG('1962', 'OCTOBER 1962'))), ('with', lambda d, F: Film('b_pe_film_fleet', d, 'REAL FILM: CUBA, 1962', 'U.S. GOVERNMENT, PUBLIC DOMAIN')), ('those', Xmatch), ('experts', A_('excomm', 'CECIL STOUGHTON, WHITE HOUSE', lambda F: Tg(.2, "KENNEDY'S EXPERTS", .023, .86)))],
 'L034': [(0, P_('pe_follow', (frames, []), TG('closing', 'THE KGB IS WATCHING', 'red'), sfx='shutter'))],
 'L035': [(0, P_('pe_phone', TG('emergency', 'AN EMERGENCY CODE'))), ('that', Xcode), ('After', M_('b_pe_booth', BK('used', 'Somebody ', 'used it')))],
 'L036': [(0, FA('L036', RT, [('code', 1, 'ONE WRONG CALL', 'one code', Y), ('war', 1, 'IT COULD HAVE STARTED', 'a war.', RED)], 'cold', punch=('war',), size=140)), (('the', 2) if False else 'Luckily', P_('pe_agent', TG('MI6', 'THE MI6 MAN'), sfx='tick_big')), ("didn't", FA('L036', L, [('trust', 1, "HE DIDN'T", 'trust it.', Y)], size=150))],
 'L037': [(0, M_('pe_trial', TG('1963', 'MAY 1963'))), ('Penkovsky', P_('pe_end', lambda F: Dark(max(.2, F('shot')), .9, .25), sfx='hush', mv='dolly_in'))],
 'L038': [(0, 'CONT'), ('back', Cnt('BACK IN TIME', 1780, 'THE AMERICAN REVOLUTION', '1780' if '1780' in TXT['L038'] else 'seventeen', start=1963, dc=.9, size=330, bg=bgp('ar_gate'), w2='American')), ('Benedict', CARD('arn_port', 'Arnold', 'NUMBER SIX', 'Benedict ', 'Arnold', [], PD, cy=.1, side=1))],
 'L039': [(0, M_('ar_sara', TG('boldest', 'ONE OF THE BOLDEST'), sfx='volley')), ('badly', M_('ar_fall', TG('Saratoga', 'SARATOGA, 1777', off=-.2), st=.8))],
 'L040': [(0, P_('ar_bitter', TG('debt', 'IN DEBT', 'red'))), ('passed', P_('ar_face', TG('bitter', 'BITTER', 'red'), mv='push_diag')), ('So', P_('ar_letter', TG('sell', 'HE OFFERS TO SELL'), sfx='marker')), ('fort', P_('ar_west', BK('West', '', 'West Point', sz=150), mv='dolly_out'))],
 'L041': [(0, Cnt('THE PRICE', 20000, 'AND A BRITISH COMMAND', 'twenty', pre='£', bg=bgp('ar_west'), dim=.18, w2='command'))],
 'L042': [(0, M_('ar_andre', TG('officer', 'A BRITISH OFFICER', 'red'))), ('with', P_('ar_boot', lambda F: R(max(.2, F('stockings') - .3), .55, .55, .16, .30, 'red')))],
 'L043': [(0, P_('ar_break', TG('breakfast', 'AT BREAKFAST'))), ('with', A_('wash', 'GILBERT STUART, 1803', TG('Washington', 'WASHINGTON IS COMING'), tag='', f=(.5, .3))), ('He', M_('tr_run', sfx='steps_run')), ('boat', M_('ar_barge', TG('boat', 'DOWN THE HUDSON'), sfx='whoosh_soft'))],
 'L044': [(0, P_('wa_papers', mv='dolly_in', sfx='hush'))],
 'L045': [(0, lambda d, F: Clip('wa_t1', d, 0., 1., [WASHSAY([(0, 'Arnold has ', 'betrayed us!')], 'GEORGE WASHINGTON|25 SEPTEMBER 1780')(F, d)], z=1.0, sfx='hush')), (1.78, lambda d, F: Still('wa_talk', d, 'dolly_in', [], (.64, .72), 'hush')), (2.62, lambda d, F: Clip('wa_t2', d, 0., 1., [WASHSAY([(0, 'Whom can we ', 'trust now?')], '')(F, d)], z=1.42, cx=.66, cy=.22, sfx='hush'))],
 'L046': [(0, A_('arn_boot', 'AMERICASROOF, PUBLIC DOMAIN', TG('wounded', 'HIS WOUNDED LEG', off=-.1) if False else (lambda F: Tg(max(.2, F('wounded')), 'HIS WOUNDED LEG', .023, .86)), f=(.5, .42))), ('It', A_('arn_boot2', 'NATIONAL PARK SERVICE', BK('brilliant', 'The most ', 'brilliant soldier', .62, 110), f=(.5, .45))), ('and', noname)],
 'L047': [(0, FA('L047', L, [('escaped', 1, 'ARNOLD', 'escaped.', Y)], size=150)), (('the', 1), P_('ar_red', BK('general', 'A British ', 'general'))), (('The', 2), FA('L047', RT, [('officer', 1, 'THE MAN THEY CAUGHT', 'the officer', Y)], 'cold', size=120)), ('was', P_('ar_hang', lambda F: Dark(max(.2, F('hanged')), .8, .35), mv='crane_up', sfx='drum'))],
 'L048': [(0, LongShot)], 'L049': None, 'L050': None,
 'L051': [(0, FA('L051', L, [('Subscribe', 1, 'STAY WITH ME', 'subscribe', Y), ('connect', 1, 'THESE STORIES', 'connect.', Y)], prop=subbtn, pev=(('Subscribe', 'sub', 'pop'),), size=120))],
 'L052': [(0, 'CONT'), ('helped', P_('fu_early', TG('Stalin', "STALIN'S BOMB", 'red'))), ('perhaps', Xearly), ('Klaus', CARD('fu_e', 'Fuchs', 'NUMBER FIVE', 'Klaus ', 'Fuchs', [], 'LOS ALAMOS NATIONAL LABORATORY', cy=.1))],
 'L053': [(0, A_('fu_police', 'THE NATIONAL ARCHIVES UK', lambda F: Tg(max(.2, F('refugee')), 'A REFUGEE FROM HITLER', .023, .86), z=(1.0, 1.10), f=(.5, .30))), ('and', P_('fu_lab', TG('physicists', 'A PHYSICIST'))), ('helped', M_('b_fu_sphere', TG('bomb', "AMERICA'S BOMB", off=-.3)))],
 'L054': [(0, P_('fu_mesa', TG('Mexico', 'NEW MEXICO, 1945'), mv='truck_right')), ('passed', P_('fu_shadow', BK('design', "The bomb's ", 'design', off=-.1)))],
 'L055': [(0, P_('fu_sonya', TG('Sonya', 'CODE NAME: SONYA'))), ('carried', M_('b_fu_bikes')), ('Years', M_('fu_china', TG('China', 'CHINA, YEARS BEFORE', off=-.3))), (('with', 1), Xsonya)],
 'L056': [(0, P_('fu_code', TG('Codebreakers', 'THE CODEBREAKERS', off=.1))), ('worked', Xdecode), ('But', P_('fu_shutter', BK('never', 'Too secret ', 'for court'), sfx='door'))],
 'L057': [(0, P_('fu_chairs', TG('convict', 'ONE MAN CAN CONVICT HIM', off=.1))), (('Klaus', 2), Kstat('Only ', 'Klaus Fuchs.', size=170, bg=bgp('fu_talk')))],
 'L058': [(0, FA('L058', RT, [('quiet', 1, 'MI5 SENT', 'a quiet man', Y)], size=130)), ('again', M_('fu_talk')), ('until', FA('L058', L, [('confessed', 1, 'UNTIL FUCHS', 'confessed.', Y)], 'red', punch=('confessed',), size=140))],
 'L059': [(0, 'CONT'), ('Cuba', P_('mo_base', TG('spy', 'A SPY WALKS IN', 'red'))), ("Pentagon's", A_('mon_tenet', 'DEFENSE INTELLIGENCE AGENCY', lambda F: Tg(.3, 'HER AWARD PHOTO, 1997', .023, .86), f=(.5, .35), z=(1.02, 1.1))), ('Ana', CARD('mon', 'Montes', 'NUMBER FOUR', 'Ana ', 'Montes', [], FBI, cy=.2, side=1))],
 'L060': [(0, P_('mo_brief', TG('Cuba', 'HER JOB: CUBA'))), ('top', A_('mon_dia', PD, lambda F: Tg(max(.1, F('expert') - .1), 'THE TOP EXPERT', .023, .86))), ('colleagues', P_('mo_crown', BK('Queen', 'The ', 'Queen of Cuba')))],
 'L061': [(0, P_('mo_memo', TG('never', 'NO DOCUMENTS', off=-.05))), (('She', 2), Xhead), ('typed', P_('mo_type', TG('home', 'AT HOME', off=-.2)))],
 'L062': [(0, Xfamily)],
 'L063': [(0, M_('mo_ring', TG('1998', '1998'), sfx='jet')), ('helped', Xring), ('She', P_('mo_dinner', lambda F: R(max(.3, F('own') - .2), .49, .135, .06, .10, 'red'), mv='crane_down'))],
 'L064': [(0, P_('mo_receipt')), ('Something', Xreceipt)],
 'L065': [(0, FA('L065', L, [('laptop', 1, 'IT WAS', 'a laptop.', Y)], size=150)), ('The', FA('L065', RT, [('FBI', 1, 'WHAT THE FBI KNEW', 'one laptop', Y)], 'cold', prop=laptops, pev=(('spy', 'laptop', 'pin'),), size=110)), ('Ana', FA('L065', L, [('Ana', 1, 'ANA BOUGHT ONE', 'too.', Y), ('own', 1, 'IN HER OWN', 'name.', RED)], 'red', prop=laptops2, pev=(('Montes', 'laptop2', 'pin'), ('one', 'match', 'hit')), punch=('name',), size=140))],
 'L066': [(0, M_('mo_arrest', TG('September', 'SEPTEMBER 2001', 'red'))), ('ten', P_('mo_empty', mv='dolly_out', sfx='hush'))],
 'L067': [(0, 'CONT'), ('right', lambda d, F: Mv('ph_club', d, .02, 1., [Tg0(.1, 'THE RIGHT SCHOOL')])), ('clubs', CARD('phil55', .2, 'NUMBER THREE', 'Kim ', 'Philby', [('clubs', 'THE RIGHT CLUBS'), ('accent', 'THE RIGHT ACCENT')], PD, cy=.1)), ('Nobody', Xnobody)],
 'L068': [(0, P_('ph_five', TG('five', 'FIVE CAMBRIDGE MEN'), mv='dolly_out')), ('from', Xfive)],
 'L069': [(0, Xhunter)],
 'L070': [(0, P_('ph_istan', TG('1945', 'ISTANBUL, 1945'), mv='truck_right')), ('offered', Mist), ('landed', P_('ph_blot', BK('desk', "On Philby's ", 'desk', off=-.3), sfx='paper_pin'))],
 'L071': [(0, P_('ph_phone', TG('Moscow', 'HE WARNS MOSCOW', 'red'))), ('Then', P_('ph_boss', BK('time', 'He took his ', 'time', off=-.1), mv='dolly_out'))],
 'L072': [(0, M_('ph_stretch', TG('bandaged', 'THE OFFICER', off=-.1))), ('hurried', Mvan)],
 'L073': [(0, Cnt('PHILBY GETS AWAY WITH IT', 1963, 'STILL FREE', 'away', start=1945, dc=1.5, size=330, bg=bgp('ph_boss'), dim=.18, w2='years')), ('Then', P_('ph_beirut', TG('friends', 'BEIRUT, 1963')))],
 'L074': [(0, FA('L074', L, [('face', 1, 'TO HIS FACE', 'I despise', Y), ('despise', 1, 'I DESPISE', 'you.', RED)], 'cold', punch=('despise',), size=150)), ('Within', P_('tr_ship', TG('weeks', 'WITHIN TWO WEEKS'), mv='truck_left')), ('slipped', P_('ph_gone', BK('good', 'Gone ', 'for good')))],
 'L075': [(0, 'CONT'), ("Philby's", P_('ha_book', sfx='paper_pin')), ('what', Xbook), ('Robert', CARD('ha', 'Hanssen', 'NUMBER TWO', 'Robert ', 'Hanssen', [], FBI, cy=.05))],
 'L076': [(0, P_('ha_badge', TG('FBI', 'AN FBI AGENT'))), ('catch', M_('b_ha_20', TG('catch', 'HIS JOB: CATCH SPIES'))), (('He', 2), M_('ha_tape', TG('Moscow', 'SOLD TO MOSCOW', 'red'))), ('than', A_('ha_drop', FBI, BK('twenty', 'More than ', '20 years', .60, 130), tag='HIS REAL DROP SITE', f=(.5, .5)))],
 'L077': [(0, P_('ha_diam', TG('diamonds', 'CASH AND DIAMONDS', off=-.2), sfx='coins')), ('He', Xanon)],
 'L078': [(0, Xthree), ('But', P_('ha_lamps', lamps, mv='truck_right', sfx='whoosh_soft'))],
 'L079': [(0, M_('b_ha_03', TG('mole', 'FIND THE MOLE'))), ('He', P_('ha_mirror', BK('himself', 'He hunts ', 'himself', off=-.1)))],
 'L080': [(0, P_('ha_wrong', TG('wrong', 'THE WRONG MAN', 'red'), mv='truck_left')), ('Finally', P_('ha_deal', TG('file', "THE MOLE'S SECRET FILE", off=-.2))), (('for', 2), Cnt("THE PRICE OF ONE FILE", 7000000, 'DOLLARS', 'seven', pre='$', bg=bgp('ha_deal'), dim=.2, size=260, w2='dollars'))],
 'L081': [(0, FA('L081', RT, [('tape', 1, 'INSIDE THE FILE', 'his voice', Y)], size=150)), ('bin', P_('ha_dust', BK('fingerprints', 'His ', 'fingerprints'))), ('After', FA('L081', L, [('years', 1, 'AFTER ALL', 'those years', Y)], size=140)), ('they', M_('ha_caught', TG('who', 'FEBRUARY 2001', 'red', -.1), sfx='jet'))],
 'L082': [(0, P_('drw_one', mv='dolly_in', sfx='hush'))],
 'L083': [(0, 'CONT'), ('worked', M_('am_hall', TG('CIA', 'INSIDE THE CIA'))), ("America's", M_('b_ha_19')), ('Aldrich', CARD('am_mug', 'Ames', 'NUMBER ONE', 'Aldrich ', 'Ames', [], FBI, cy=.1, side=1))],
 'L084': [(0, P_('am_bills', TG('debt', 'IN DEBT, 1985', 'red'))), ('So', P_('am_sold', TG('names', 'A FEW NAMES'), sfx='chess')), ('fifty', Cnt('THE FIRST PAYMENT', 50000, 'FOR A FEW NAMES', 'fifty', pre='$', bg=bgp('am_cash'), dim=.42, dc=.7))],
 'L085': [(0, M_('am_lunch', BK('everyone', 'Nearly ', 'everyone'))), ('The', Xlist3)],
 'L086': [(0, P_('am_ten', tenlamps, sfx='hush'))],
 'L087': [(0, P_('drw_fly', sfx='string')), ('colonel', Xthread18)],
 'L088': [(0, FA('L088', L, [('Oleg', 1, 'NUMBER EIGHT', 'Gordievsky', Y)], size=130)), ('Number', FA('L088', RT, [('one', 1, 'NUMBER ONE SOLD', 'number eight.', RED)], 'red', prop=d18, pev=(('one', 'motif:drawer', 'drawer_in'), ('sold', 'thread', 'string'), ('eight', 'drawer', 'boom')), punch=('eight',), size=112))],
 'L089': [(0, M_('am_jag', TG('Jaguar', 'A HOUSE AND A JAGUAR', off=-.3))), ('It', P_('am_arrest', BK('nine', 'Nearly ', 'nine years')))],
 'L090': [(0, FA('L090', L, [('lunch', 1, 'FIRST', 'lunch', Y), ('diplomat', 1, 'WITH A SOVIET', 'diplomat', Y)], size=140)), ('Then', Xslips), ('Somebody', A_('am_team', CIA, lambda F: Tg(.2, 'THE CIA MOLE HUNTERS', .023, .86), f=(.5, .45))), ('dates', P_('am_dates', BK('side', 'Side ', 'by side', off=-.05)))],
 'L091': [(0, P_('cab_all', BK('strangest', 'One more ', 'link', off=-.2), sfx='string'))],
 'L092': [(0, Mwas), (('to', 2), P_('fi_dc', mv='truck_right', sfx='jet')), ('intelligence', A_('gor_reagan', 'MARY ANNE FACKELMAN, WHITE HOUSE', lambda F: Tg(.2, 'WITH PRESIDENT REAGAN, 1987', .023, .80), f=(.5, .3), z=(1.0, 1.08)))],
 'L093': [(0, P_('bs_room', sfx='hush', mv='truck_right')), ('starts', M_('bs_tape', sfx='whoosh_soft')), ('This', P_('bs_hands1', sfx='hush', mv='dolly_in'))],
 'L094': [(0, P_('bs_over', sfx='hush', mv='push_diag')), ('He', P_('bs_hands2', sfx='hush', mv='truck_left'))],
 'L095': [(0, P_('bs_relax', sfx='hush', mv='dolly_in')), ('likes', M_('bs_push', sfx='hush'))],
 'L096': [(0, lambda d, F: AmesShot(d, F('Aldrich')))],
 'L097': [(0, FA('L097', L, [('sold', 1, 'FACE TO FACE WITH', 'the man he sold', Y)], 'cold', size=100)), ('and', FA('L097', RT, [('never', 1, 'HE NEVER', 'showed a thing.', RED)], 'red', punch=('never',), size=112))],
 'L098': [(0, A_('am_mail2', FBI, lambda F: Tg(max(.2, F('himself') - .3), 'HIS REAL SIGNAL BOX', .023, .86), f=(.5, .45), z=(1.0, 1.1))), ('But', P_('bs_empty', BK('first', 'Was he ', 'the first?'))), ('Moscow', Xweeks)],
 'L099': [(0, P_('fi_cal', TG('wrong', 'WRONG DATES?', off=-.2))), ('Or', P_('cab_thread', BK('traitor', 'Another ', 'traitor?', off=-.1), mv='truck_right', sfx='string')), ('If', P_('drw_line', BK('eleven', 'Number ', 'eleven', off=-.1), mv='dolly_in')), ('nobody', lambda d, F: Mv('fi_eleven', d, .05, 1., [Dark(max(.3, F('found') + .3), .9, .10)], sfx='hush'))],
 'L100': [(0, FA('L100', L, [], 'red'))],
 'L101': [(0, lambda d, F: statement(d, 'Why ', 'number one?', '', .1, bgp('am_hall'), 190)), ('He', Xscore), ('On', Xindex)],
 'L102': [(0, FA('L102', RT, [('number', 1, 'IN THE COMMENTS', 'Your number one?', Y), ('full', 1, 'ALL TEN STORIES', 'linked below', Y)], size=100))],
 'L103': [(0, FA('L103', L, [('slave', 1, 'NEXT', 'a slave', Y)], size=150)), ('and', M_('fi_spart', sfx='whoosh_soft')), ('Spartacus', FA('L103', L, [('Spartacus', 1, 'COMING NEXT', 'Spartacus.', RED)], 'red', punch=('Spartacus',), size=140))],
}
