# scene list for plan48 (exec'd inside it). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
# SC[line] = None: the long shot of the line before carries on; first maker 'CONT': the moving chapter title carries on under the first words
POSTGAP = {'L001': .30, 'L007': .35, 'L008': .2, 'L031': .3, 'L039': .45, 'L048': .45, 'L060': .35, 'L064': .35, 'L066': .35}
L, RT = -330, 300                                                                 # presenter shift: L = he sits left, text on the right
GOLD = (240, 190, 60); OG = (255, 150, 50); INK = (44, 30, 20); DRED = (176, 26, 30)
QUESTION = 'HOW DID THE KGB FIND HIM?'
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
    u = ramp(t, F('watched') + .15, .3); w = CT.word(QUESTION, 'mono', 40, WH, 2)[3] / 2 + 34; x = min(x, W - 50 - w)
    if u > 0: y = 690; cv2.rectangle(fr, (int(x - w), y - 48), (int(x + w), y + 48), (24, 18, 14), -1); cv2.rectangle(fr, (int(x - w), y - 48), (int(x + w), y + 48), Y[::-1], 4, cv2.LINE_AA); mono(fr, QUESTION, x, y + 14, 40, Y, u, 'c', 2)
def poll(fr, t, F, x):
    for i, (w, s, c) in enumerate((('traitor', 'TRAITOR', RED), ('saved', 'HERO', Y))):
        u = ramp(t, F(w), .3); y = 600 + i * 150
        if u > 0: cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), (24, 18, 14), -1); cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, y + 17, 50, c, u, 'c', 5)
def letterprop(fr, t, F, x):
    u = ramp(t, .5, .35)
    if u > 0: y = 720; k = eback(u); w, h = int(250 * k), int(150 * k); cv2.rectangle(fr, (x - w, y - h), (x + w, y + h), (188, 214, 226), -1); cv2.line(fr, (x - w, y - h), (x, y + 20), (120, 150, 165), 6, cv2.LINE_AA); cv2.line(fr, (x + w, y - h), (x, y + 20), (120, 150, 165), 6, cv2.LINE_AA); v = F('nobody'); AN.stamp(fr, t, v, 'NO ANSWER', x / W, y / H + .02, 'red', -8)
# ---- the danger meter: comes back in every chapter and only climbs until the arrest
def meter(fr, a, b, u, y, al=1., x0=None):
    """10 segments; filled from a to b as u goes 0..1"""
    v = a + (b - a) * u; w, g = 78, 10; tw = 10 * (w + g) + 250; x0 = (W - tw) // 2 if x0 is None else x0
    if al <= 0: return
    mono(fr, 'DANGER', x0, y + 31, 42, RED if v > 5.5 else WH, al, 'l', 5)
    for i in range(10):
        q = clamp(v - i); x = x0 + 250 + i * (w + g); c = lerp3((255, 205, 40), (235, 40, 45), i / 9.); cv2.rectangle(fr, (x, y), (x + w, y + 36), (46, 40, 38), -1)
        if q > 0: cv2.rectangle(fr, (x, y), (x + int(w * q), y + 36), c[::-1], -1)
def Danger(t0, a, b):
    """meter over a story shot (the arrest)"""
    def f(fr, t, M, px):
        al = ramp(t, t0 - .3, .25)
        if al > 0: CT.panel(fr, (300, 1260, 2260, 1420), r=60, feather=40, a=.8 * al); meter(fr, a, b, eout(ramp(t, t0, .5)), 988, al)
    return f, [(max(0, t0 - .3), 'meter:%d>%d' % (a, b), 'counter', .7), (t0 + .5, 'meter_full', 'boom')]
# ---- spy-camera motif: a reveal starts as a tiny Minox negative, one click, then the real picture
class Neg:
    NO = 0
    def __init__(s, sh, d0=.40): s.sh, s.dur, s.n, s.d0 = sh, sh.dur, sh.n, d0; Neg.NO += 1; s.k = 11 + Neg.NO * 3; s.ev = [(0., 'motif:minox', 'minox')] + [e for e in sh.ev if not (e[0] == 0. and e[1].startswith('cut:'))]
    def frame(s, t):
        fr = s.sh.frame(t)
        if t < s.d0:
            z = .80 + .10 * t / s.d0; g = 255 - np.clip(np.asarray(fr, np.float32).mean(2) * 1.35 + 14, 0, 255); q = cv2.resize(g, (int(W * z), int(H * z))); fr = np.zeros((H, W, 3), np.float32) + np.float32([10, 14, 20]); y, x = (H - q.shape[0]) // 2, (W - q.shape[1]) // 2; fr[y:y + q.shape[0], x:x + q.shape[1]] = q[..., None] * np.float32([.62, .84, .98]) + 6
            mono(fr, 'FILM NEGATIVE   %d' % s.k, x, y - 22, 34, (240, 170, 70), 1, 'l', 6); b = max(0., 1 - t / .10); h = int(H / 2 * b); fr[:h] = 0; fr[H - h:] = 0
        elif t < s.d0 + .18: fr = fr + 150 * (1 - (t - s.d0) / .18) ** 2
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
# ---- one unbroken move: the park, the hands, the box, under the sweets, the film
class LongShot:
    n = 'longshot'
    def __init__(s, d, F):
        o = dur('L025') + GAP; w = lambda x: next(q for q, y in WT['L026'] if y.lower().startswith(x)) + o; s.dur = d; s.a, s.b, s.c, s.e = F('handed') - .25, F('sweets') - .30, w('under') - .1, w('film') - .15; s.f = [cv2.imread(UP + q + '.jpg') for q in ('chat', 'handoff', 'sweets', 'filmbox')]
        s.ev = [(0., 'cut:chat', 'whoosh_cut'), (F('chatted') - .1, 'tag:A PUBLIC PARK', 'tick_big'), (s.a, 'long:through', 'whoosh_soft'), (s.b, 'long:box_opens', 'pop'), (s.b + .25, 'tag:A BOX OF SWEETS', 'tick_big'), (s.c, 'long:sweets_part', 'string'), (w('were') - .1, 'long:closer', 'whoosh_soft'), (s.e, 'motif:minox', 'minox'), (s.e + .45, 'text', 'tick_big')]; s.tt = F('chatted') - .1
    def im(s, i, z, cx=.5, cy=.5, ox=.5, oy=.5):
        k = W / s.f[i].shape[1]; A = np.float32([[z * k, 0, ox * W - z * cx * W], [0, z * k, oy * H - z * cy * H]]); return cv2.warpAffine(s.f[i], A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    def frame(s, t):
        E = lambda x, y, u: math.exp(lerp(math.log(x), math.log(y), u)); mix = lambda a, b, u: a * (1 - u) + b * u
        circ = lambda r, soft=.12: np.clip((r - np.sqrt(((XX - W / 2)) ** 2 + ((YY - H / 2)) ** 2)) / (r * soft + 1), 0, 1)[..., None]
        if t < s.a + .5:
            u = ramp(t, 0, s.a + .5); q = ease(u) * .35 + u ** 3 * .65; fr = s.im(0, E(1.04, 3.2, q), .60, .52, lerp(.60, .5, q), lerp(.52, .5, q))
            if t > s.tt: AN.tag(fr, 'A PUBLIC PARK', .05 * W, .90 * H, 'yellow', eout(ramp(t, s.tt, .3)) * (1 - ramp(t, s.a, .2)))
        if t >= s.a and t < s.b + .6:
            u = ramp(t, s.a, s.b + .6 - s.a); g = s.im(1, E(1.0, 3.6, u ** 1.6), .505, .50); fr = g if t >= s.a + .5 else mix(fr, g, ease(ramp(t, s.a, .5)))
        if t >= s.b:
            u = ramp(t, s.b, s.e - s.b); z = E(.40, 1.0, eout(ramp(t, s.b, .9))) * E(1., 1.55, u); g = s.im(2, z)
            if t >= s.c: r = 1400 * ease(ramp(t, s.c, .9)) + 1; g = mix(g, s.im(3, z), circ(r, .25))
            fr = g if t >= s.b + .6 else mix(fr, g, circ(560 * z, .06) * eout(ramp(t, s.b, .3)) if t < s.b + .25 else np.maximum(circ(560 * z, .06), ease(ramp(t, s.b + .25, .35))))
            if t < s.c: AN.tag(fr, 'A BOX OF SWEETS', .05 * W, .12 * H, 'yellow', eout(ramp(t, s.b + .25, .3)) * (1 - ramp(t, s.c - .2, .2)))
        if t >= s.e:
            u = ramp(t, s.e, .45); fr *= 1 - .62 * eout(u); put(fr, strip(), W / 2, 520, 1, -3, E(.16, 1.0, eout(u)) * (1 + .02 * (t - s.e))); fr += 120 * max(0., 1 - (t - s.e) / .15); text(fr, [('Under the sweets: ', 'serif', WH), ('film', 'key', Y, (Y, 24, 4))], 110, W / 2, 960, t, s.e + .45)
        return fr
YY, XX = np.mgrid[:H, :W].astype(np.float32)
_st = {}
def strip():
    """a drawn strip of Minox negatives (no perforations on this film) with three pages on it"""
    if 'a' not in _st:
        w, h = 1500, 470; o = np.zeros((h, w, 4), np.float32); o[..., :3] = (18, 26, 40); o[..., 3] = 255; r = np.random.RandomState(4)
        for i in range(3):
            x = 40 + i * 490; o[50:420, x:x + 440, :3] = (70, 96, 118)
            for j in range(11): a = int(r.uniform(.45, .92) * 380); cv2.rectangle(o, (x + 30, 84 + j * 29), (x + 30 + a, 95 + j * 29), (196, 222, 238, 255), -1)
            mono_ = CT.word(str(24 + i), 'mono', 30, (240, 170, 70), 2); CT_over(o, mono_[0], x, 6)
        _st['a'] = o
    return _st['a']
def CT_over(o, im, x, y):
    h, w = min(im.shape[0], o.shape[0] - y), min(im.shape[1], o.shape[1] - x); a = im[:h, :w, 3:4] / 255.; o[y:y + h, x:x + w, :3] = o[y:y + h, x:x + w, :3] * (1 - a) + im[:h, :w, :3] * a
# ---- explainer bodies
def box(fr, x, y, w, h, c, u=1., fill=(26, 20, 16)):
    if u <= 0: return
    k = eback(u); w, h = w / 2 * k, h / 2 * k; cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), fill, -1); cv2.rectangle(fr, (int(x - w), int(y - h)), (int(x + w), int(y + h)), c[::-1], 5, cv2.LINE_AA)
def bign(fr, s, x, y, size=330, col=WH, a=1.): im, p, b, w = CT.word(str(s), 'inter', size, col); CT.over(fr, im, x - w / 2 - p, y - b, a); return w
def rocket(fr, x, y, l, col=(196, 190, 176), a=1.):
    """a missile lying on its side, drawn (length l)"""
    r = l * .055; P_ = [(x - l / 2, y - r), (x + l * .28, y - r), (x + l * .42, y - r * .55), (x + l * .5, y), (x + l * .42, y + r * .55), (x + l * .28, y + r), (x - l / 2, y + r)]; poly(fr, P_, col, a); poly(fr, [(x - l / 2, y - r), (x - l * .40, y - r), (x - l / 2, y - r * 2.6)], col, a); poly(fr, [(x - l / 2, y + r), (x - l * .40, y + r), (x - l / 2, y + r * 2.6)], col, a); cv2.line(fr, (int(x + l * .28), int(y - r)), (int(x + l * .28), int(y + r)), (60, 60, 66), 5, cv2.LINE_AA)
def Xmanual(d, F):
    """what the manuals told them: a drawn page, no invented numbers"""
    a, b, c = .35, F('what'), F('can')
    def fn(fr, t):
        put(fr, parch(1240, 800, 'SECRET MISSILE MANUAL', ()), W / 2, 560, ramp(t, -.1, .3), -1.5, 1 + .012 * t); u = eout(ramp(t, a, .5)); rocket(fr, 960, 480, 860 * u + 1, (90, 74, 52)); text(fr, [('R-12', 'inter', INK)], 130, 610, 700, t, .5)
        for i, (s, q) in enumerate((('HOW FAR IT FLIES', b), ('HOW FAST IT IS READY', (b + c) / 2), ('HOW TO SPOT IT', c))): v = ramp(t, q, .25); mono(fr, s, 850, 660 + i * 76, 44, DRED, v, 'l', 2); cv2.rectangle(fr, (800, 630 + i * 76), (830, 660 + i * 76), DRED[::-1], -1 if v > 0 else 3)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (a, 'rocket', 'route', .5), (b, 'fact1', 'tick_big'), ((b + c) / 2, 'fact2', 'tick_big'), (c, 'fact3', 'tick_big')], 'room')
def Xdate(d, F):
    a, b = F('very'), F('Kennedy')
    def fn(fr, t):
        CT.kicker(fr, '22 OCTOBER 1962', W / 2, 110, t, 0); cv2.line(fr, (960, 230), (960, int(lerp(230, 930, eout(ramp(t, .05, .4))))), (90, 84, 80), 6, cv2.LINE_AA)
        for x, s1, k, c, q in ((500, 'MOSCOW', 'Arrested', RED, .15), (1420, 'WASHINGTON', 'He tells the world', Y, b)): box(fr, x, 560, 780, 420, c, ramp(t, q, .3)); mono(fr, s1, x, 480, 56, WH, ramp(t, q, .3), 'c', 6); text(fr, [(k, 'key', c, (c, 24, 4))], 84 if x > 900 else 130, x, 640, t, q + .1)
        text(fr, [('the very ', 'serif', WH), ('same day', 'key', Y, (Y, 20, 3))], 96, W / 2, 930, t, a)
    return Ex(d, fn, [(.15, 'moscow', 'hit'), (a, 'same', 'tick_big'), (b, 'washington', 'hit')])
def Xbait(d, F):
    a, b = F('might') if d > 2 else .2, F('KGB')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT THE AMERICANS SAW', W / 2, 110, t, 0)
        for x, s1, k, c, q in ((520, 'A VOLUNTEER?', 'Real spy', GN, .2), (1400, 'A TRAP?', 'KGB bait', RED, b)): box(fr, x, 540, 760, 460, c, ramp(t, q, .3)); person(fr, x, 460, 190, c if t > q else (60, 60, 66)); mono(fr, s1, x, 610, 44, WH, ramp(t, q, .3), 'c', 3); text(fr, [(k, 'key', c, (c, 22, 4))], 110, x, 725, t, q + .1)
        text(fr, [('or', 'serif_i', WH)], 110, W / 2, 570, t, b)
    return Ex(d, fn, [(.2, 'real', 'hit'), (b, 'bait', 'thud')])
def sil_card(name, big, kw, facts, kick, wd):
    """character without a free photo: a silhouette, never an AI face"""
    def mk(d, F):
        T_n = F(wd); fc = [(F(*q) if isinstance(q, tuple) else q, s) for q, s in facts]
        def fn(fr, t):
            put(fr, silcard(480, 600, name), 550, 545, ramp(t, -.1, .3), -2.5, 1 + .01 * t); a = CT.kw(kick); CT.kicker(fr, kick, 1000 + a / 2, 300, t, .1); sz = 112
            while CT.run([(big, 'serif', WH), (kw, 'key', Y)], sz)[1] > 840: sz -= 4
            text(fr, [(big, 'serif', WH), (kw, 'key', Y, (Y, 22, 3))], sz, 1000, 480, t, T_n, 'l')
            for i, (q, s) in enumerate(fc):
                u = ramp(t, q, .3)
                if u > 0: cv2.rectangle(fr, (1000, 560 + i * 86), (1008, 560 + i * 86 + int(56 * eout(u))), Y[::-1], -1); mono(fr, s, 1030, 602 + i * 86, 36, WH, u, 'l', 2)
        return Ex(d, fn, [(0., 'card_in', 'paper_pin'), (T_n, 'name', 'hit')] + [(q, 'fact', 'tick_big') for q, _ in fc], 'room')
    return mk
def Xcover(d, F):
    a, b = F('secretly'), F('MI6')
    def fn(fr, t):
        CT.kicker(fr, 'ONE MAN, TWO JOBS', W / 2, 100, t, 0); u = eout(ramp(t, a, .45)); x2 = lerp(960, 1370, u); x1 = lerp(960, 550, u)
        if u > 0: box(fr, x2, 560, 700, 620, RED, 1); mono(fr, 'SECRETLY', x2, 330, 44, WH, u, 'c', 6); person(fr, x2, 520, 230, (60, 60, 68)); text(fr, [('MI6', 'inter', RED)], 170, x2, 830, t, b)
        box(fr, x1, 560, 700, 620, Y, ramp(t, -.1, .3)); mono(fr, 'OPENLY', x1, 330, 44, WH, 1, 'c', 6); person(fr, x1, 520, 230, Y); text(fr, [('Salesman', 'key', Y, (Y, 22, 4))], 120, x1, 820, t, 0)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (a, 'slides_out', 'whoosh_soft'), (b, 'mi6', 'boom')])
def Xtrips(d, F):
    q = [.15, F('London'), F('Paris')]
    def fn(fr, t):
        CT.kicker(fr, '1961 · THREE TRIPS WEST', W / 2, 130, t, 0)
        for i, (n, s, m) in enumerate((('1', 'LONDON', 'SPRING'), ('2', 'LONDON', 'SUMMER'), ('3', 'PARIS', 'AUTUMN'))):
            t0 = (q[0], q[1], q[2])[i]; u = ramp(t, t0, .3); x = 400 + i * 560
            if u > 0: box(fr, x, 560, 460, 520, Y if i == 2 else WH, u); bign(fr, n, x, 570, 220, Y); mono(fr, s, x, 690, 64, WH, u, 'c', 5); mono(fr, m, x, 760, 40, GR, u, 'c', 5)
            if i: v = ramp(t, t0 - .2, .25); cv2.arrowedLine(fr, (x - 320, 560), (int(lerp(x - 320, x - 242, v)), 560), WH[::-1], 8, cv2.LINE_AA, tipLength=.4) if v > .1 else None
    return Ex(d, fn, [(x, 'trip', 'hit') for x in q])
def Xhero(d, F):
    a = F('HERO')
    def fn(fr, t):
        put(fr, parch(1160, 760, 'CIA · AGENT FILE', ()), W / 2, 560, ramp(t, -.1, .3), -2, 1 + .012 * t); put(fr, photo('penkcia', 300, 340, .1, cap='PENKOVSKY', src='SOURCE: CIA'), 640, 600, ramp(t, .25, .3), -4); mono(fr, 'CODE NAME', 1180, 480, 50, INK, ramp(t, F('code'), .25), 'c', 6); text(fr, [('HERO', 'inter', DRED)], 230, 1180, 730, t, a)
        if t > a: fr += 60 * max(0., 1 - (t - a) / .2)
    return Ex(d, fn, [(0, 'file', 'paper_pin'), (.25, 'photo', 'paper_pin'), (F('code'), 'label', 'type_short'), (a, 'hero', 'boom')], 'room')
def Xpick(d, F):
    a = F('chose')
    def fn(fr, t):
        CT.kicker(fr, 'WHO COLLECTS THE FILM?', W / 2, 110, t, 0); u = eout(ramp(t, a, .4))
        for i in range(5): x = 360 + i * 300; hot = i == 2; k = 1 - .75 * u * (not hot); person(fr, x, 540 - 30 * u * hot, 300 * (1 + .2 * u * hot), lerp3((150, 156, 168), Y if hot else (40, 40, 46), u)) if ramp(t, i * .07, .2) > 0 else None
        text(fr, [('Someone ', 'serif', WH), ('nobody suspects', 'key', Y, (Y, 22, 3))], 104, W / 2, 890, t, a + .1)
    return Ex(d, fn, [(i * .14, 'person', 'thud') for i in range(3)] + [(a, 'chosen', 'glow'), (a + .1, 'text', 'tick_big')])
def Xwife(d, F):
    a, b = F('station'), F('chief')
    def fn(fr, t):
        CT.kicker(fr, 'THE CHISHOLMS', W / 2, 100, t, 0); put(fr, silcard(380, 460, 'JANET'), 520, 500, ramp(t, -.1, .3), -2); thread(fr, (760, 500), (1160, 500), ramp(t, .2, .4), Y, 8, 40); put(fr, silcard(380, 460, 'HER HUSBAND'), 1400, 500, ramp(t, .25, .3), 2); text(fr, [("MI6's chief ", 'serif', WH), ('in Moscow', 'key', Y, (Y, 22, 3))], 110, W / 2, 940, t, a)
        glowbox(fr, 1190, 230, 1610, 800, RED, eout(ramp(t, b, .3)))
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (.2, 'string', 'string'), (.25, 'card2', 'paper_pin'), (a, 'text', 'tick_big'), (b, 'ring', 'glow')], 'room')
def Xdrop48(d, F):
    a, b = F('set'), F('dead')
    def fn(fr, t):
        CT.kicker(fr, 'THE DEAD DROP', W / 2, 110, t, 0); N = ((400, 'SPY', Y, .15), (960, 'HIDING PLACE', WH, a), (1520, 'CIA MAN', CY, b))
        for i, (x, s, c, q) in enumerate(N):
            u = ramp(t, q, .3); box(fr, x, 510, 380, 380, c, u)
            if u > 0:
                if i == 1: [cv2.rectangle(fr, (x - 120 + k * 50, 420), (x - 86 + k * 50, 610), (110, 128, 118), -1) for k in range(5)]; cv2.rectangle(fr, (x + 20, 585), (x + 90, 625), Y[::-1], -1)
                else: person(fr, x, 520, 250, c)
                mono(fr, s, x, 780, 50, WH, u, 'c', 4)
            if i: v = ramp(t, q + .05, .3); cv2.arrowedLine(fr, (x - 350, 510), (int(lerp(x - 350, x - 205, v)), 510), WH[::-1], 9, cv2.LINE_AA, tipLength=.3) if v > .1 else None
        text(fr, [('They ', 'serif', WH), ('never meet', 'key', Y, (Y, 22, 3))], 110, W / 2, 940, t, b + .5)
    return Ex(d, fn, [(.15, 'spy', 'hit'), (a, 'place', 'hit'), (b, 'cia', 'hit'), (b + .5, 'text', 'tick_big')])
def Xfive(d, F):
    t1 = F('five'); D_ = t1 + .35
    def fn(fr, t):
        u = eout(ramp(t, .05, D_)); r = np.random.RandomState(6)
        for i in range(int(90 * u)): x, y, q = r.randint(40, 1880), r.randint(40, 1040), r.uniform(-9, 9); c = cv2.boxPoints(((float(x), float(y)), (92., 122.), q)); cv2.fillPoly(fr, [np.round(c * 8).astype(np.int32)], (84, 98, 106), cv2.LINE_AA, 3); cv2.polylines(fr, [np.round(c * 8).astype(np.int32)], True, (30, 34, 38), 2, cv2.LINE_AA, 3)
        CT.panel(fr, (430, 330, 2130, 1130), r=200, feather=120, a=.9); CT.kicker(fr, 'IN ABOUT 16 MONTHS', W / 2, 300, t, 0); bign(fr, f'{int(round(5000 * u)):,}' + ('+' if u > .995 else ''), W / 2, 640, 330, WH, 1); text(fr, [('secret ', 'serif', WH), ('photographs', 'key', Y, (Y, 24, 4))], 120, W / 2, 800, t, F('photographs'))
    return Ex(d, fn, [(.05, 'counter', 'counter', D_), (.05 + D_, 'land', 'boom'), (F('photographs'), 'text', 'tick_big')])
def Xfear(d, F):
    a, b = F('fewer'), F('America')
    def fn(fr, t):
        CT.kicker(fr, 'SOVIET LONG-RANGE MISSILES', W / 2, 110, t, 0); base = 850; g = eout(ramp(t, .1, .7)); h1 = 560 * g; h2 = 90 * eout(ramp(t, a, .5)); cv2.line(fr, (380, base), (1540, base), (150, 150, 155), 6, cv2.LINE_AA)
        cv2.rectangle(fr, (520, int(base - h1)), (820, base), (150, 156, 168), -1); cv2.rectangle(fr, (1100, int(base - h2)), (1400, base), RED[::-1], -1) if h2 > 1 else None
        mono(fr, 'WHAT AMERICA FEARED', 670, 930, 42, WH, ramp(t, .1, .3), 'c', 2); mono(fr, 'WHAT THEY HAD', 1250, 930, 42, RED, ramp(t, a, .3), 'c', 2); text(fr, [('far fewer', 'key', RED, (RED, 24, 4))], 130, 1250, 660, t, a + .15); mono(fr, 'NOT TO SCALE', 1700, 1000, 28, GR, 1, 'c', 2)
    return Ex(d, fn, [(.1, 'bar', 'counter', .7), (a, 'bar2', 'thud'), (a + .15, 'text', 'tick_big')])
def Xblake(d, F):
    """the betrayal: hit on the first frame, his real photo, the name on the word"""
    def fn(fr, t):
        put(fr, photo('blakespy', 640, 800, .1, tone='none', src='SOURCE: WIKIMEDIA COMMONS, PUBLIC DOMAIN'), 560, 530, 1, -2, 1.12 - .10 * eout(t / .18) + .02 * t); text(fr, [('George', 'serif', WH)], 190, 1360, 480, t, HUSH); text(fr, [('Blake', 'key', RED, (RED, 40, 6))], 290, 1360, 740, t, HUSH + .12); mono(fr, 'MI6 OFFICER', 1360, 880, 50, WH, ramp(t, HUSH + .5, .3), 'c', 6); fr += 190 * max(0., 1 - t / .16) ** 2
    return Ex(d, fn, [(0., 'cine_hit:c_hheavy c_hdeep', 'cine'), (0., 'betrayal_hit', 'boom'), (.01, 'betrayal_braam', 'braam'), (HUSH, 'name', 'tick_big'), (HUSH + .5, 'label', 'type_short')], 'room')
def Xorder48(d, F):
    a, b = F('whole'), F('battle')
    P_ = [(960, 250), (560, 480), (960, 480), (1360, 480)] + [(360 + i * 240, 740) for i in range(6)]; E_ = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (2, 6), (2, 7), (3, 8), (3, 9)]
    def fn(fr, t):
        v = ramp(t, F('KGB'), max(.5, b - F('KGB')))
        for i, j in E_: thread(fr, P_[i], P_[j], ramp(t, .05 + .04 * j, .3), lerp3((150, 150, 158), RED, clamp(v * 10 - j)), 5, 0)
        for i, (x, y) in enumerate(P_):
            if ramp(t, .03 * i, .2) > 0: on = v * 10 > i; box(fr, x, y, 190, 170, RED if on else (150, 156, 168)); person(fr, x, y + 4, 120, RED if on else (190, 196, 205))
        CT.kicker(fr, "MI6'S SECRET STRUCTURE", W / 2, 60, t, 0); text(fr, [('Every post. ', 'serif', WH), ('Handed to the KGB.', 'key', RED, (RED, 22, 3))], 96, W / 2, 960, t, b)
    return Ex(d, fn, [(0, 'web', 'string'), (F('KGB'), 'burn', 'counter', max(.5, b - F('KGB'))), (b, 'text', 'boom')])
def Xwatch(d, F):
    a = F('everywhere') if d < 2.6 else .5
    def fn(fr, t):
        CT.kicker(fr, 'THE KGB WATCH', W / 2, 110, t, 0); person(fr, 960, 560, 270, Y); person(fr, 840, 640, 160, Y); person(fr, 1085, 640, 160, Y)
        for i in range(8):
            q = .1 + i * .11; u = ramp(t, q, .3); g = math.tau * i / 8 + .06 * t; x, y = 960 + 620 * math.cos(g), 560 + 330 * math.sin(g)
            if u > 0: thread(fr, (x, y), (960 + 150 * math.cos(g), 560 + 150 * math.sin(g)), u, RED, 5, 0); cv2.ellipse(fr, (int(x), int(y)), (62, 36), 0, 0, 360, (236, 236, 240), -1, cv2.LINE_AA); cv2.circle(fr, (int(x), int(y)), 27, RED[::-1], -1, cv2.LINE_AA); cv2.circle(fr, (int(x), int(y)), 11, (10, 10, 12), -1, cv2.LINE_AA)
    return Ex(d, fn, [(.1 + i * .22, 'eye', 'tick_big') for i in range(4)])
def Xwho(d, F):
    a, b = F('who'), F('lead')
    def fn(fr, t):
        CT.kicker(fr, 'LET HIM RUN', W / 2, 100, t, 0); put(fr, photo('penkcia', 340, 390, .1, cap='PENKOVSKY', src='SOURCE: CIA'), 960, 480, 1, -2)
        for i, (x, y) in enumerate(((380, 330), (380, 720), (1540, 330), (1540, 720))): q = a + i * .16; u = ramp(t, q, .3); thread(fr, (960 + (-200 if x < 900 else 200), 480), (x + (110 if x < 900 else -110), y), u, RED, 6, 20); put(fr, silcard(210, 240, 'WHO?'), x, y, u, (-3, 2, 3, -2)[i])
        text(fr, [('Who else will he ', 'serif', WH), ('lead us to?', 'key', Y, (Y, 22, 3))], 100, W / 2, 980, t, b)
    return Ex(d, fn, [(a, 'card', 'paper_pin'), (a + .16, 'string', 'string'), (a + .32, 'card2', 'paper_pin'), (a + .48, 'string2', 'string'), (b, 'text', 'tick_big')], 'room')
def Xmatch(d, F):
    a = F('Penkovsky')
    def fn(fr, t):
        CT.kicker(fr, 'THE MATCH', W / 2, 80, t, 0); put(fr, photo('u2a', 700, 560, .55, tone='none', cap='FROM THE U-2', src='SOURCE: WIKIMEDIA COMMONS, PUBLIC DOMAIN'), 500, 540, ramp(t, -.1, .3), -2); u = ramp(t, a, .3); put(fr, parch(700, 600, 'FROM HIS MANUALS', ()), 1420, 540, u, 2)
        if u > .5: rocket(fr, 1420, 520, 520, (90, 74, 52)); mono(fr, 'R-12', 1420, 680, 60, INK, 1, 'c', 4)
        for i, y in enumerate((420, 540, 660)): thread(fr, (720, y), (1160, 480 + i * 40), ramp(t, a + .25 + i * .1, .25), Y, 6, 0)
        AN.stamp(fr, t, a + .6, 'MATCH', .5, .88, 'yellow', -5)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (a, 'manual', 'paper_pin'), (a + .25, 'line', 'string'), (a + .6, 'stamp', 'stamp')], 'room')
def Xready(d, F):
    a = F('ready')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT KENNEDY NOW KNEW', W / 2, 90, t, 0)
        for i, (s, q) in enumerate((('WHAT THEY ARE', -1), ('HOW FAR THEY FLY', -1), ('HOW LONG UNTIL READY', F('long')))): v = ramp(t, q, .25) if q >= 0 else 1; y = 330 + i * 190; cv2.rectangle(fr, (330, y - 50), (430, y + 50), GN[::-1] if v > 0 else (90, 90, 96), 6, cv2.LINE_AA); mono(fr, s, 480, y + 18, 60, WH if i < 2 else Y, 1, 'l', 3); (cv2.line(fr, (350, y), (372, y + 28), GN[::-1], 14, cv2.LINE_AA), cv2.line(fr, (372, y + 28), (416, y - 34), GN[::-1], 14, cv2.LINE_AA)) if v > .3 else None
        u = clamp(t / max(.4, a)); cv2.circle(fr, (1580, 520), 170, (60, 56, 54), 26, cv2.LINE_AA); cv2.ellipse(fr, (1580, 520), (170, 170), -90, 0, 360 * u, RED[::-1], 26, cv2.LINE_AA); g = math.tau * u - math.pi / 2; cv2.line(fr, (1580, 520), (int(1580 + 120 * math.cos(g)), int(520 + 120 * math.sin(g))), WH[::-1], 10, cv2.LINE_AA)
    return Ex(d, fn, [(F('long'), 'tick', 'tick_big'), (.05, 'clock', 'counter', max(.4, a)), (a + .05, 'ready', 'hit')])
def Xfork(d, F):
    a, b, c = F('naval'), F('instead'), F('air')
    def fn(fr, t):
        CT.kicker(fr, "KENNEDY'S CHOICE", W / 2, 90, t, 0); person(fr, 960, 380, 260, CY); mono(fr, 'KENNEDY', 960, 560, 50, WH, 1, 'c', 5)
        for x, s, k, col, q in ((480, 'A NAVAL', 'blockade', Y, a), (1440, 'AN AIR', 'strike', RED, c)):
            u = ramp(t, q, .3); v = eout(ramp(t, .15, .4)); cv2.line(fr, (960 + (-190 if x < 900 else 190), 430), (int(lerp(960 + (-190 if x < 900 else 190), x, v)), int(lerp(430, 610, v))), WH[::-1], 7, cv2.LINE_AA); box(fr, x, 770, 640, 320, col if u > 0 else (90, 90, 96), max(.8, u) if t > .4 else 0)
            if u > 0: mono(fr, s, x, 710, 50, WH, u, 'c', 5); text(fr, [(k, 'key', col, (col, 24, 4))], 140, x, 860, t, q)
        u = eout(ramp(t, c + .35, .25))
        if u > 0: cv2.line(fr, (1160, 640), (int(lerp(1160, 1720, u)), int(lerp(640, 900, u))), RED[::-1], 16, cv2.LINE_AA)
    return Ex(d, fn, [(.15, 'fork', 'string'), (a, 'blockade', 'hit'), (c, 'strike', 'hit'), (c + .35, 'cross', 'marker', .25)])
def Xrecord(d, F):
    a = min(F('record'), .8)
    def fn(fr, t):
        put(fr, parch(980, 780, 'THE KGB RECORD', ()), W / 2, 560, ramp(t, -.1, .3), -2, 1 + .012 * t)
        for i in range(6): u = ramp(t, .25 + i * .12, .3); cv2.line(fr, (620, 400 + i * 62), (int(620 + (660 - (i * 97) % 210) * u), 398 + i * 62), (110, 130, 140), 10, cv2.LINE_AA) if u > 0 else None
        text(fr, [('its ', 'serif', INK), ('own version', 'key', DRED, (RED, 20, 3))], 104, W / 2, 860, t, a); AN.stamp(fr, t, a + .45, 'SECRET', .72, .24, 'red', 9)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (.25, 'typing', 'type_short'), (a, 'text', 'tick_big'), (a + .45, 'stamp', 'stamp')], 'room')
def Xeleven(d, F):
    t1 = F('later')
    def fn(fr, t):
        CT.kicker(fr, '22 OCTOBER TO 2 NOVEMBER 1962', W / 2, 110, t, 0); u = eout(ramp(t, 0., 1.0)); n = max(1, int(round(11 * u)))
        for i in range(12): x = 255 + i * 128; on = i <= n; lab = str(22 + i) if i < 10 else str(i - 9); cv2.rectangle(fr, (x - 54, 680), (x + 54, 810), ((RED if i in (0, 11) else GOLD) if on else (52, 50, 54))[::-1], -1); mono(fr, lab, x, 768, 52, (WH if i in (0, 11) else (24, 20, 18)) if on else (110, 106, 110), 1, 'c', 0)
        bign(fr, n, 600, 540, 340); text(fr, [('days', 'key', Y, (Y, 34, 5)), (' later', 'serif', WH)], 190, 1240, 530, t, t1); mono(fr, 'PENKOVSKY', 255, 890, 32, RED, 1, 'c', 2); mono(fr, 'WYNNE', 1663, 890, 36, RED, ramp(t, 1., .3), 'c', 2)
    return Ex(d, fn, [(0., 'counter', 'counter', 1.), (1., 'land', 'boom'), (t1, 'text', 'tick_big')])
def Xaccounts(d, F):
    a = F('tell')
    def fn(fr, t):
        CT.kicker(fr, 'HOW DID HE DIE?', W / 2, 100, t, 0); put(fr, parch(640, 560, 'OFFICIAL', ()), 520, 560, 1, -2); text(fr, [('Executed', 'serif', INK)], 100, 520, 560, 9, 0); text(fr, [('16 May 1963', 'key', DRED, (RED, 18, 3))], 84, 520, 690, 9, 0)
        for i in range(3): put(fr, silcard(250, 300, 'ACCOUNT ?'), 1080 + i * 290, 500 + (i % 2) * 60, ramp(t, .1 + i * .15, .3), (-4, 3, -2)[i])
        text(fr, [('different ', 'serif', WH), ('stories', 'key', Y, (Y, 22, 3))], 104, 1380, 940, t, a)
    return Ex(d, fn, [(.1 + i * .15, 'card', 'paper_pin') for i in range(3)] + [(a, 'text', 'tick_big')], 'room')
def Xswap(d, F):
    a = F('Soviet')
    def fn(fr, t):
        CT.kicker(fr, 'BERLIN · APRIL 1964', W / 2, 100, t, 0); u = ease(ramp(t, .5, 1.0)); x1, x2 = lerp(520, 1400, u), lerp(1400, 520, u); cv2.line(fr, (960, 220), (960, 880), (80, 76, 78), 8, cv2.LINE_AA); q = math.sin(math.pi * u) * 130
        put(fr, silcard(360, 430, 'WYNNE'), x1, 520 - q, 1, -2); put(fr, photo('molody', 360, 430, .1, cap='SOVIET SPY', src='SOURCE: WIKIMEDIA COMMONS'), x2, 520 + q * .7, ramp(t, 0, .25), 2); text(fr, [('one spy ', 'serif', WH), ('for another', 'key', Y, (Y, 22, 3))], 110, W / 2, 960, t, a)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (.5, 'swap', 'route', 1.0), (a, 'text', 'tick_big')])
def Xdoubt(d, F):
    a, b = F('claims'), F('doubted')
    def fn(fr, t):
        for i in range(2): x = 640 + i * 640; u = ramp(t, i * .15, .3); cv2.rectangle(fr, (x - 220, 300), (x + 220, 860), ((44, 60, 120), (70, 74, 40))[i], -1) if u > .3 else None; cv2.rectangle(fr, (x - 220, 300), (x - 180, 860), (24, 26, 40), -1) if u > .3 else None; mono(fr, 'G. WYNNE', x + 15, 800, 44, WH, u, 'c', 3); mono(fr, 'HIS STORY', x + 15, 450, 52, Y, u, 'c', 3)
        CT.kicker(fr, "WYNNE'S OWN CLAIMS", W / 2, 110, t, 0); AN.stamp(fr, t, b, 'DOUBTED', .5, .56, 'red', -8)
    return Ex(d, fn, [(0, 'book', 'paper_pin'), (.15, 'book2', 'paper_pin'), (b, 'stamp', 'stamp')], 'room')
def Xquestion(d, F):
    a, b = F('how'), F('stop')
    def fn(fr, t):
        CT.kicker(fr, 'THE QUESTION WE STARTED WITH', W / 2, 160, t, 0); text(fr, [('How did the KGB', 'serif', WH)], 170, W / 2, 480, t, a); text(fr, [('catch the spy?', 'key', Y, (Y, 40, 6))], 230, W / 2, 740, t, F('catch')); text(fr, [('the one who helped stop a nuclear war', 'serif_i', WH)], 72, W / 2, 890, t, b)
    return Ex(d, fn, [(a, 'question', 'type_short'), (F('catch'), 'keyword', 'boom'), (b, 'line', 'tick_big')], UP + 'title2.jpg', .22)
CLUES = [('blakespy', 'BLAKE', 330, 420), (None, 'THE CHISHOLMS', 960, 420), ('penkcia', 'PENKOVSKY', 1590, 420)]
def Xboard(k):
    """the clue board: 0 traitor -> couriers -> spy, 1 the watchers, 2 the net closes"""
    def mk(d, F):
        T0 = {0: (F('traitor'), F('people'), F('Penkovsky')), 1: (-9, -9, -9), 2: (-9, -9, -9)}[k] if k == 0 else (-9, -9, -9); e = {0: F('trusted') if k == 0 else 0, 1: F('watched') if k == 1 else 0, 2: F('finally') if k == 2 else 0}[k]
        def fn(fr, t):
            CT.kicker(fr, ('CLUE 1: THE TRAITOR', 'CLUE 2: THE WATCHERS', 'CLUE 3: THE NET')[k], W / 2, 70, t, 0)
            for i in (0, 1): thread(fr, (CLUES[i][2] + 180, 440), (CLUES[i + 1][2] - 180, 440), ramp(t, T0[i + 1] - .1, .35), RED, 8, 40)
            for (n, s, x, y), q in zip(CLUES, T0): put(fr, photo(n, 330, 400, .1, cap=s, src='SOURCE: ' + ('CIA' if n == 'penkcia' else 'WIKIMEDIA COMMONS')) if n else silcard(330, 400, s), x, y, ramp(t, q, .3), (-2, 1.5, 2)[(x - 330) // 630])
            if k == 0: text(fr, [('He exposed ', 'serif', WH), ('the people around him', 'key', Y, (Y, 22, 3))], 96, W / 2, 940, t, e)
            if k == 1:
                for i in range(6): u = ramp(t, e + i * .1, .25); x = 710 + i * 100; (cv2.ellipse(fr, (x, 760), (42, 25), 0, 0, 360, (236, 236, 240), -1, cv2.LINE_AA), cv2.circle(fr, (x, 760), 18, RED[::-1], -1, cv2.LINE_AA)) if u > 0 else None
                text(fr, [('They watched her. ', 'serif', WH), ('And waited.', 'key', Y, (Y, 22, 3))], 96, W / 2, 940, t, F('waited'))
            if k == 2:
                u = ease(ramp(t, e - .3, 1.0)); r = lerp(900, 296, u); cv2.circle(fr, (1590, 450), int(r), RED[::-1], 14, cv2.LINE_AA); cv2.circle(fr, (1590, 450), int(r + 22), (30, 30, 130), 6, cv2.LINE_AA); text(fr, [('Then the net ', 'serif', WH), ('closed.', 'key', RED, (RED, 22, 3))], 110, W / 2, 940, t, F('closed'))
        ev = [(T0[0], 'photo', 'paper_pin'), (T0[1], 'photo2', 'paper_pin'), (T0[2], 'photo3', 'paper_pin'), (T0[1] - .1, 'string', 'string'), (e, 'text', 'tick_big')] if k == 0 else [(0, 'board', 'whoosh_soft'), (e, 'eyes', 'data'), (F('waited'), 'text', 'tick_big')] if k == 1 else [(0, 'board', 'whoosh_soft'), (max(0, e - .3), 'net', 'riser'), (F('closed'), 'closed', 'boom')]
        return Ex(d, fn, ev, 'room')
    return mk
def breath(fr, y, t, n, col, amp=120):
    """n breaths drawn as a sound wave"""
    xs = np.arange(260, 1661, 4); e = sum(np.exp(-((xs - (260 + 1400 * (i + .5) / n)) / 120.) ** 2) for i in range(n)); lim = 260 + 1400 * clamp(t); r = np.random.RandomState(2).rand(len(xs)); h = amp * e * (.35 + .65 * r) + 3
    for x, q in zip(xs, h):
        if x < lim: cv2.line(fr, (int(x), int(y - q)), (int(x), int(y + q)), col[::-1], 2, cv2.LINE_AA)
def Xcode(d, F):
    a, b, c = F('phone'), F('no'), F('breaths')
    def fn(fr, t):
        CT.kicker(fr, 'THE EMERGENCY CODE', W / 2, 90, t, 0)
        for i, (s, k, q) in enumerate((('A PHONE', 'call', a), ('NO', 'words', b), ('JUST', 'breaths', c))): x = 400 + i * 560; box(fr, x, 340, 480, 300, Y if i == 2 else WH, ramp(t, q, .3)); mono(fr, s, x, 290, 46, WH, ramp(t, q, .3), 'c', 5); text(fr, [(k, 'key', Y if i == 2 else WH, ((Y if i == 2 else WH), 20, 3))], 118, x, 420, t, q)
        breath(fr, 760, (t - c) / 1.3, 3, RED) if t > c else None; cv2.line(fr, (260, 760), (1660, 760), (80, 76, 78), 3, cv2.LINE_AA)
    return Ex(d, fn, [(a, 'call', 'hit'), (b, 'words', 'hit'), (c, 'breaths', 'breath', 1.3), (c + .1, 'kw', 'tick_big')])
def Xused(d, F):
    def fn(fr, t):
        CT.kicker(fr, 'THE CODE FOR WAR', W / 2, 150, t, 0); breath(fr, 480, t / .9, 3, RED, 190); text(fr, [('Someone ', 'serif', WH), ('used it.', 'key', RED, (RED, 30, 5))], 170, W / 2, 870, t, F('used'))
    return Ex(d, fn, [(0, 'breaths', 'breath', .9), (F('used'), 'text', 'boom')])
def Xcaught(d, F):
    a = F('caught')
    def fn(fr, t): CT.kicker(fr, "THE MI6 MAN'S CONCLUSION", W / 2, 110, t, 0); put(fr, photo('penkcia', 460, 520, .1, cap='PENKOVSKY', src='SOURCE: CIA'), 700, 560, 1, -2, 1 + .02 * t); text(fr, [('It is not', 'serif', WH)], 120, 1330, 480, t, .1); text(fr, [('a warning', 'key', Y, (Y, 24, 4))], 150, 1330, 650, t, .35); AN.stamp(fr, t, a, 'CAUGHT', .69, .76, 'red', -7)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.35, 'text', 'tick_big'), (a, 'stamp', 'stamp')], 'room')
def Xindex(d, F):
    B_ = [('TRUST BROKEN', 9, F('Betrayal') + .1), ('DAMAGE', 9, F('Blake')), ('COLDNESS', 8, F('scores'))]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX', W / 2, 90, t, 0); put(fr, photo('blake53', 430, 560, .12, cap='GEORGE BLAKE', src='SOURCE: WIKIMEDIA COMMONS'), 400, 560, ramp(t, .1, .3), -2)
        for i, (s, v, w) in enumerate(B_): u = eout(ramp(t, w - .1, .5)); y = 340 + i * 190; mono(fr, s, 760, y, 50, WH, ramp(t, .2 + i * .15, .3), 'l', 3); cv2.rectangle(fr, (760, y + 28), (1600, y + 80), (44, 38, 34), -1); cv2.rectangle(fr, (760, y + 28), (int(760 + 84 * v * u), y + 80), RED[::-1], -1); mono(fr, str(int(round(v * u))) if u > 0 else '', 1635, y + 78, 66, Y, u, 'l', 0)
    return Ex(d, fn, [(.1, 'photo', 'paper_pin')] + [(w - .1, 'bar', 'counter', .5) for _, _, w in B_], rate=.006)
def Xscore(d, F):
    tn = F('twenty-six'); th = F('thirty')
    def fn(fr, t):
        CT.kicker(fr, 'TOTAL SCORE', W / 2, 80, t, -1); u = ramp(t, tn, .6); bign(fr, int(round(26 * eout(u))) if u > 0 else 0, 960, 500, 420, Y); mono(fr, 'OUT OF 30', 960, 600, 54, WH, eout(ramp(t, tn + .4, .3)), 'c', 5)
        for i, (s, v) in enumerate((('CHARLES VII / JOAN OF ARC', 28), ('STALIN / SORGE', 27), ('BLAKE, LEVEL WITH ANA MONTES', 26))):
            q = eout(ramp(t, th - .1 + i * .15, .35)); y = 690 + i * 104; hot = i == 2
            if q > 0: cv2.rectangle(fr, (340, y), (int(340 + 1300 * v / 30 * q), y + 82), (Y if hot else (110, 98, 92)[::-1])[::-1], -1); mono(fr, f'{i + 1}  {s}', 368, y + 57, 46, (18, 16, 14) if hot else WH, q, 'l', 1); mono(fr, str(v), 340 + 1300 * v / 30 - 28, y + 58, 50, (18, 16, 14) if hot else WH, q, 'r', 0)
    return Ex(d, fn, [(tn, 'score', 'counter', .6), (tn + .6, 'score_land', 'boom')] + [(th - .1 + i * .15, 'rank', 'hit') for i in range(3)], rate=.006)
def Xagents(d, F):
    a, b = F('trusted'), F('executed')
    def fn(fr, t):
        CT.kicker(fr, 'THE PRICE OF HIS SECRETS', W / 2, 110, t, 0)
        for i in range(7): u = eout(ramp(t, b - .1 + i * .06, .3)); person(fr, 330 + i * 210, 520, 250, lerp3((196, 202, 212), (120, 20, 24), u)) if ramp(t, i * .06, .2) > 0 else None
        text(fr, [('They trusted Britain. ', 'serif', WH), ('They were executed.', 'key', RED, (RED, 22, 3))] if t >= b else [('Agents who ', 'serif', WH), ('trusted Britain', 'key', Y, (Y, 22, 3))], 96, W / 2, 890, t, b if t >= b else a)
    return Ex(d, fn, [(0, 'row', 'thud'), (a, 'text', 'tick_big'), (b, 'red', 'boom')])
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
SHADE = np.exp(-(((_XY[1] / (W / 8) - .5) / .34) ** 2 + ((_XY[0] / (H / 8) - .47) / .27) ** 2)); SHADE = cv2.resize(SHADE, (W, H))[..., None]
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
    def __init__(s, d): s.dur = d; s.n = 'title2'; s.sh = Mv('title2', d, .1, 1., z=1.02, sfx='whoosh_cut'); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.02, 'motif:minox', 'minox'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .50) / .28, 0, 1)[:, None, None]; fr *= 1 - .88 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 50, (190, 215, 255), (.02, .05), .01, 2, .6)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 110, 50), .8, .3); leak(fr, u / 2., (200, 60, 30), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('The Spy Who Stopped a Nuclear War', 'serif', WH)], 96, W / 2, 775, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Oleg Penkovsky', 'key', Y, (Y, 30, 5))], int(180 * z), W / 2, 945, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def Vline(k=0): return (lambda fr, t, M, px: (CT.panel(fr, (240, 1110, 2320, 1400), r=150, feather=70, a=.85), mono(fr, 'PENKOVSKY, HIS OWN WORDS, TRANSLATION', W / 2, 1010, 30, GR, 1, 'c', 4), text(fr, [('\u201cI ask you to consider me ', 'serif', WH), ('as your soldier.\u201d', 'key', Y, (Y, 18, 3))], 84, W / 2, 940, 9, 0))), []
def bigk(t0, a, kw, y=.86, size=120): return (lambda fr, t, M, px: (CT.panel(fr, (520, int(y * 1440) - 170, 2040, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W / 2, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
def Snd(t0, n, sfx): return (lambda fr, t, M, px: None), [(t0, n, sfx)]   # a sound tied to an action inside a clip
def trailer(d):
    it = [('convoy', 1.), ('letter', 1.), ('binoc', 1.), ('handoff', 1.), ('longlens', 1.), ('boots', 1.), ('launcher2', 1.), ('ringing', 1.), ('ambush', 1.), ('arrest', 1.)]; n = len(it); T1 = d - TITLE; r = []
    B_ = [T1 * (i / n) ** .93 for i in range(n + 1)]; B_ = [round(b * FPS) / FPS for b in B_]
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1.4, [Vline()] if .5 < B_[i] < 3.6 or i == 1 else [], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
class Hero:
    """a breathing pause in the story: one strong picture, no words, light and particles that fit its mood"""
    MOOD = {'pride': ((255, 200, 110), (255, 225, 170), 'c_hdeep c_hheavy', 'bells', .5), 'dread': ((90, 130, 220), (190, 210, 255), 'c_hdeep', 'f_wind', .5), 'storm': ((120, 150, 255), (150, 180, 255), 'c_hheavy c_hrev', 'f_wind', .8), 'grief': ((190, 200, 220), (200, 205, 215), 'c_hrev', 'f_wind', .5), 'terror': ((255, 60, 50), (255, 90, 70), 'braam c_hdeep', 'f_wind', .5)}
    def __init__(s, n, d, mood): s.n, s.dur, s.mood = n, d, mood; s.sh = Mv(n, d, .15, 1., z=1.02, mv='crane_up' if mood == 'grief' else 'dolly_in', sfx='whoosh_cut'); s.c = s.MOOD[mood]; s.ev = [(0., 'cine_hit:' + s.c[2], 'cine')]
    def frame(s, t):
        lk, pc, *_ = s.c; soft = s.mood in ('dread', 'grief'); fr = np.array(thump(s.sh.frame(t), t, .025 if soft else .055, 4 if soft else 11), np.float32)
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
MOS, LON, PAR, BUD, BER, WAS, HAV, SCR = (37.62, 55.75), (-.13, 51.5), (2.35, 48.86), (19.04, 47.5), (13.4, 52.52), (-77.04, 38.9), (-82.36, 23.1), (-83.0, 22.7)
def Mcuba(d, F): p, l = pin('Cuba', SCR, .1, (90, 80), 'red'); q, m = pin('Washington', WAS, .45, (90, -60), 'cyan'); return Map48(d, 'cuba', [(0, -81, 31, 56, 0), (d, -80.5, 30.5, 48, 4)], dict(CUB=0., USA=0.), pins=[p, q], labels=[l, m], kick='SOVIET MISSILES IN CUBA')
def Mmosc(d, F): p, l = pin('Moscow', MOS, .1, (80, -70)); return Map48(d, 'europe', [(0, 24, 53, 46, 4), (d, 35, 55, 26, 12)], dict(USSR=0.), pins=[p], labels=[l, LS('SOVIET UNION', (36, 51.5), .2, size=48)], kick='MOSCOW · AUGUST 1960')
def Mlon(d, F): (p, l), (q, m) = pin('Moscow', MOS, .0, (80, -70)), pin('London', LON, max(.8, d - .7), (-80, 80), 'cyan'); return Map48(d, 'europe', [(0, 22, 52.5, 48, 4), (d, 16, 53, 50, 10)], dict(USSR=0., GBR=.1), pins=[p, q], labels=[l, m], dots=[dict(t=.1, d=max(.8, d - .7), pts=[MOS, LON], arc=1, bend=-.16, col='yellow')], kick='APRIL 1961')
def Mussr(d, F): return Map48(d, 'europe', [(0, 30, 53, 44, 0), (d, 36, 55, 34, 8)], dict(USSR=.05), labels=[LS('SOVIET UNION', (40, 58), .1, size=48)], marks=[dict(text='?', ll=(41, 52.5), t=.5, size=260)], kick='HOW MANY LONG-RANGE MISSILES?')
def Mber(d, F): p, l = pin('Berlin', BER, max(.1, F('Berlin') - .5), (90, -70)); return Map48(d, 'europe', [(0, 12, 51, 26, 4), (d, 13, 52, 15, 12)], {}, pins=[p], labels=[l, LS('WEST', (9.2, 50.2), .1), LS('EAST', (12.6, 51.0), .1)], kick='BLAKE KNEW THEM FROM BERLIN')
def Mship(d, F): p, l = pin('Cuba', HAV, max(.6, F('missiles')), (-80, 80), 'red'); return Map48(d, 'atlantic', [(0, -24, 40, 128, 4), (d, -42, 36, 112, 10)], dict(USSR=0., CUB=.1), pins=[p], labels=[l], dots=[dict(t=.05, d=max(1., d - .5), pts=[(30.0, 59.9), (19, 57), (10.5, 57.6), (2, 58), (-8, 59.5), (-30, 48), (-58, 34), (-75, 25.5), (-81.5, 23.6)], n=4, col='red')], kick='SUMMER AND AUTUMN 1962')
def Mrange(d, F): p, l = pin('Washington', WAS, .55, (90, -60), 'cyan'); return Map48(d, 'cuba', [(0, -83, 27, 34, 0), (d * .6, -82, 30.5, 56, 0), (d, -82, 30.5, 55, 0)], dict(CUB=0., USA=0.), pins=[dict(name='Cuba', ll=SCR, t=0., col='red'), p], labels=[l], front=dict(t=.1, d=.7, pts=circle(SCR, 1890), col='red'), kick='IN RANGE: WASHINGTON')
def Mbud(d, F): p, l = pin('Budapest', BUD, .15, (90, -70), 'orange'); return Map48(d, 'europe', [(0, 26, 51, 40, 4), (d, 19.5, 47.8, 12, 14)], dict(HUN=.05, USSR=0.), pins=[p], labels=[l], kick='2 NOVEMBER 1962')
def Mattack(d, F): a = F('Soviet'); return Map48(d, 'atlantic', [(0, -22, 42, 134, 0), (d, -24, 41, 126, 6)], dict(USSR=0., USA=.2, ), dots=[dict(t=a + i * .15, d=1.0, pts=[(38 + 4 * i, 56 - 3 * i), q], arc=1, bend=-.08, col='red') for i, q in enumerate((WAS, (-87.6, 41.9), (-95, 36)))], marks=[dict(text='ATTACK', ll=(-26, 34), t=F('attack'), size=150, col='red', sfx='boom')], kick='WHAT THE CODE MEANT')
from map48 import circle
SW = 'WIKIMEDIA COMMONS, PUBLIC DOMAIN'; WHS = 'C. STOUGHTON, WHITE HOUSE, PUBLIC DOMAIN'; CIA = 'CIA, PUBLIC DOMAIN'
BLK = next(t for t, w in WT['L033'] if w.startswith('George')) - HUSH            # the hit, just before his name
SC = {
 'L001': [(0, FA('L001', L, [('One', 1, 'ONE COLONEL', 'his secrets', Y)], size=130)),
          ('stop', lambda d, F: Still('washington', d, 'dolly_in', [big(F('war'), 'WAR', .5, .60, 250, RED)], sfx='boom')),
          ('It', FA('L001', RT, [('cost', 1, 'IT COST HIM', 'everything.', RED)], 'red', punch=('everything',), size=124))],
 'L002': [(0, lambda d, F: Neg(Arch('u2c', d, 'U.S. AIR FORCE, PUBLIC DOMAIN', (1.05, 1.2), (.5, .55), [Tg(.6, 'OCTOBER 1962', .023, .16)], 'REAL SPY PHOTO'))), ('thirteen', lambda d, F: Mv('tvshop', d, .3, 1., [big(F('thirteen'), '13 DAYS', .36, .30, 200, Y)])), ('stands', lambda d, F: Mv('missdawn2', d, .2, 1., [bigk(F('nuclear'), 'On the edge of ', 'nuclear war', .88)], 'dolly_in'))],
 'L003': [(0, lambda d, F: Arch('excomm', d, WHS, (1.03, 1.18), (.45, .6), [Tg(.2, 'THE WHITE HOUSE', .023, .16)])), ('studying', lambda d, F: Still('advisers', d, 'dolly_in', [Tg(F('photos'), 'THE PHOTOS', .05, .12)], (.55, .7))), ('Soviet', Mcuba)],
 'L004': [(0, Xmanual)],
 'L005': [(0, lambda d, F: Still('archive2', d, 'truck_right', [Tg(F('colonel'), 'A SOVIET COLONEL', .05, .12)])), ('photographed', lambda d, F: Neg(Still('minoxdoc', d, 'dolly_in', [Tg(.7, 'HIS SPY CAMERA', .05, .12)], (.45, .5)))), ('smuggled', lambda d, F: Still('smuggle', d, 'truck_left', [], (.5, .4)))],
 'L006': [(0, lambda d, F: person_card(d, 'penkcia', F('Oleg'), 'HIS NAME WAS', 'Oleg ', 'Penkovsky', [(F('Penkovsky') + .35, 'SOVIET COLONEL'), (F('Penkovsky') + .6, 'THE WEST\u2019S SPY')], 'CIA', cy=.1))],
 'L007': [(0, lambda d, F: statement(d, 'According to ', 'the KGB\u2026', 'THE OFFICIAL VERSION', F('according'), UP + 'door.jpg', 150, 'hit', .18)), ('they', lambda d, F: Still('door', d, 'punch', [Tg(F('arrested'), 'ARRESTED', .05, .12, 'red')], (.5, .4), 'door')), ('October', Xdate)],
 'L008': [(0, FA('L008', L, [('helped', 1, 'HE HELPED STOP', 'a nuclear war', Y)], size=100)), ('by', lambda d, F: Still('cellpenk_1', d, 'dolly_in', [bigk(F('KGB'), 'In a ', 'KGB cell', .88)], (.65, .4), 'cage')), ('So', FA('L008', RT, [('So', 1, 'THE BIG QUESTION', 'How did the', Y), ('KGB', 2, 'HOW DID THE KGB', 'find him?', RED)], 'red', punch=('find',), size=110))],
 'L009': [(0, 'CONT'), ('very', lambda d, F: Neg(Arch('ciafront', d, CIA, (1.02, 1.14), (.7, .5), [R(.55, .80, .44, .045, .24, 'yellow', 'PENKOVSKY', (1, -1)), R(min(F('army'), .85), .685, .44, .045, .24, 'red', 'GEN. VARENTSOV', (-1, 1))], 'REAL PHOTO, WORLD WAR II')))],
 'L010': [(0, lambda d, F: Still('medals2', d, 'dolly_in', [Tg(F('war'), 'WAR HERO', .05, .12)], (.45, .35))), ('GRU', lambda d, F: Arch('ciapass', d, CIA, (1.02, 1.15), (.5, .5), [Tg(.3, 'GRU = MILITARY INTELLIGENCE', .023, .86)], '_HIS REAL PASSES')), ('had', lambda d, F: Still('window', d, 'truck_left', [Tg(F('hate'), 'HE COMES TO HATE THEM', .05, .12, 'red')])), ('Khrushchev', lambda d, F: Film('film_khr', d, 'REAL FILM: KHRUSHCHEV, 1961', 'U.S. INFORMATION AGENCY, PUBLIC DOMAIN'))],
 'L011': [(0, lambda d, F: Mv('bridgewalk', d, .3, 1., [So('AUGUST 1960', 'Almost ', 'suicidal', .4)], 'truck_right')), ('looking', Mmosc), ('volunteer', lambda d, F: statement(d, 'To volunteer as a ', 'spy.', '', .05, UP + 'bridgewalk.jpg', 180, 'boom', .2))],
 'L012': [(0, lambda d, F: Still('students', d, 'truck_left', [Tg(F('American'), 'TWO AMERICAN STUDENTS', .05, .12, 'cyan')])), ('pushed', lambda d, F: Still('letter', d, 'dolly_in', [Tg(F('letter'), 'THE LETTER', .05, .12)], (.5, .5), 'paper'))],
 'L013': [(0, Xbait), ('and', lambda d, F: Still('embassy', d, 'dolly_in', [], (.6, .4))), ('nobody', lambda d, F: Mv('waiting', d, .4, 1., [bigk(F('nobody'), 'Nobody ', 'answered.', .88)], 'dolly_in'))],
 'L014': [(0, FA('L014', L, [('risking', 1, 'YOU RISK', 'your life', Y), ('nobody', 1, 'AND NOBODY', 'believes you.', RED)], prop=letterprop, pev=(('risking', 'letter', 'paper_pin'), ('nobody', 'stamp', 'stamp')), size=100))],
 'L015': [(0, 'CONT'), ('British', sil_card('G. WYNNE', 'Greville ', 'Wynne', [(('named',), 'BRITISH SALESMAN'), (('Wynne',), 'FILM: THE COURIER (2020)')], 'THE COURIER', 'Greville'))],
 'L016': [(0, lambda d, F: Still('fair', d, 'truck_right', [Tg(F('Moscow'), 'A MOSCOW TRADE FAIR', .05, .12)])), ('selling', lambda d, F: Still('briefcase', d, 'dolly_in', [Tg(.2, 'THE SALES PAPERS', .05, .12)])), ('and', Xcover)],
 'L017': [(0, Mlon), ('went', lambda d, F: Film('film_london', d, 'REAL FILM: LONDON, 1961', 'U.S. INFORMATION AGENCY, PUBLIC DOMAIN')), ('Soviet', lambda d, F: Neg(Arch('ciapassport', d, CIA, (1.02, 1.18), (.35, .55), [], 'HIS REAL PASSPORT, 1960')))],
 'L018': [(0, Xtrips), ('he', lambda d, F: Mv('hotel', d, .3, 1., [Tg(F('British'), 'BRITISH + AMERICAN OFFICERS', .05, .12, 'cyan')])), ('hotel', lambda d, F: Still('paris', d, 'truck_right', []))],
 'L019': [(0, lambda d, F: Still('tape', d, 'dolly_in', [Tg(F('hours'), 'HE TALKED FOR HOURS', .05, .12)])), (('for', 2), lambda d, F: Still('uniforms', d, 'crane_up', [Tg(F('British'), 'BRITISH', .14, .88, 'yellow'), Tg(F('American'), 'AMERICAN', .62, .88, 'cyan'), Snd(F('photographed'), 'flash', 'shutter')]))],
 'L020': [(0, Xhero)],
 'L021': [(0, FA('L021', RT, [('Soviet', 1, 'A SOVIET COLONEL', 'in their uniform', Y), ('chosen', 1, 'HE HAD CHOSEN', 'a side.', RED)], punch=('chosen',), size=92))],
 'L022': [(0, 'CONT'), ('needed', lambda d, F: Arch('ciaminox', d, CIA, (1.04, 1.2), (.5, .3), [Tg(F('film') - .4, 'FILM FOUND IN HIS DESK', .023, .16)]))],
 'L023': [(0, Xpick), ('Janet', sil_card('J. CHISHOLM', 'Janet ', 'Chisholm', [(.8, 'MI6 COURIER')], 'THE NEW COURIER', 'Janet')), ('young', lambda d, F: Still('mother', d, 'dolly_in', [])), ('wife', Xwife)],
 'L024': [(0, lambda d, F: Mv('kids', d, .3, 1., [Tg(F('Moscow'), 'A MOSCOW PARK', .05, .12)]))],
 'L025': [(0, LongShot)], 'L026': None,
 'L027': [(0, Xdrop48), ('hiding', lambda d, F: Still('radiator', d, 'dolly_in', [R(F('radiator') - .3, .47, .52, .09, .16, 'yellow', 'THE DROP', (-1, -1))], (.5, .5))), ('apartment', lambda d, F: Still('hallway', d, 'truck_left', [So('PUSHKINSKAYA STREET', 'An ordinary ', 'hallway', F('Pushkinskaya') - .4)]))],
 'L028': [(0, lambda d, F: Still('prints', d, 'crane_up', [Tg(F('sixteen'), 'ABOUT 16 MONTHS', .05, .12)])), ('passed', Xfive), ('secret', lambda d, F: Neg(Arch('minoxiii', d, 'HUSTVEDT, WIKIMEDIA COMMONS, CC BY-SA 3.0', (1.04, 1.16), (.45, .5), [], 'A MINOX SPY CAMERA')))],
 'L029': [(0, lambda d, F: Arch('r12', d, SW, (1.03, 1.18), (.5, .6), [Tg(F('manuals'), 'THE R-12 MISSILE', .023, .16)])), ('Khrushchev', lambda d, F: Mv('convoy', d, .3, 1., [Tg(F('Cuba') - .3, 'A SOVIET MISSILE CONVOY', .05, .12, 'red')], 'truck_left'))],
 'L030': [(0, Mussr), ('far', Xfear)],
 'L031': [(0, FA('L031', L, [('secret', 1, 'THE SECRET', 'Kennedy needed', Y)], size=96)), ('Khrushchev', lambda d, F: Film('film_shake', d, 'REAL FILM: KENNEDY AND KHRUSHCHEV, 1961', 'U.S. INFORMATION AGENCY, PUBLIC DOMAIN', [Tg(F('bluffing') - .1, 'A BLUFF', .023, .86, 'red')])), ('how', FA('L031', RT, [('how', 1, 'HE WAS NOT', 'that strong.', RED)], 'red', punch=('strong',), size=112))],
 'L032': [(0, 'CONT'), ('learned', lambda d, F: Still('mi6room', d, 'dolly_in', [Tg(F('own'), 'INSIDE MI6', .05, .12, 'red')]))],
 'L033': [(0, lambda d, F: Still('mole2', d, 'dolly_in', [(lambda fr, t, M, px, a=F('officers') + .35: fr.__imul__(1 - .72 * ease(ramp(t, a, 1.3))), [(BLK - .95, 'hush', 'hush')])], (.5, .4), 'whoosh_soft')), (BLK, Xblake), ('Soviet', lambda d, F: Neg(Arch('blake53', d, SW, (1.0, 1.08), (.5, .36), [St(.75, 'KGB SPY', .16, .78)], 'GEORGE BLAKE')))],
 'L034': [(0, Xorder48), (('he', 2), Mber)],
 'L035': [(0, lambda d, F: Still('binoc', d, 'truck_right', [Tg(F('British'), 'KGB SURVEILLANCE', .05, .12, 'red')])), ('their', Xwatch), ('They', lambda d, F: Mv('emptybench', d, .3, 1., [Tg(F('missed') - .2, 'THEY MISS THIS ONE', .05, .12)])), ('not', lambda d, F: Still('volga', d, 'dolly_in', [Tg(F('ones'), 'BUT NOT THE NEXT ONES', .05, .12, 'red')]))],
 'L036': [(0, FA('L036', RT, [('safest', 1, 'THE SAFEST CONTACT', 'in Moscow', Y)], prop=sidephoto(None, 260, 300, 'contact', cap='JANET', y=770), pev=(('contact', 'card', 'paper_pin'),), size=100)), (('one', 1), FA('L036', L, [('most', 1, 'ONE OF THE', 'most watched', RED)], 'red', prop=sidephoto(None, 260, 300, 'one', cap='JANET', ring='watched', y=770), pev=(('watched', 'ring', 'marker'),), punch=('most',), size=100))],
 'L037': [(0, Xtimeline('PENKOVSKY MEETS JANET', [(.1, 'JULY', '1961: MISSED', GN), ('1962', 'JAN', '1962: CAUGHT', RED)])), ('KGB', lambda d, F: Still('telephoto', d, 'dolly_in', [Tg(.15, 'A CAMERA IN THE WINDOW', .05, .12, 'red')], (.55, .4))), ('caught', lambda d, F: Neg(Still('longlens', d, 'dolly_in', [Tg(.65, 'RECONSTRUCTION', .05, .12), R(.8, .62, .52, .06, .20, 'red')], (.62, .5))))],
 'L038': [(0, lambda d, F: Mv('followed', d, .3, 1., [Tg(F('months'), 'FOLLOWED FOR MONTHS', .05, .12, 'red')], 'dolly_out')), ('see', Xwho)],
 'L039': [(0, FA('L039', L, [('arrest', 1, 'NO ARREST', 'They watched.', RED)], 'cold', prop=qchip, pev=(('watched', 'question', 'type_short'),), size=112))],
 'L040': [(0, 'CONT'), ('autumn', lambda d, F: Mv('port', d, .3, 1., [Tg(.2, 'LOADED AT NIGHT', .05, .12, 'red')], 'truck_right')), ('Soviet', Mship), ('in', lambda d, F: Arch('krasno', d, SW, (1.0, 1.1), (.5, .5), [], 'SOVIET SHIP, 1962'))],
 'L041': [(0, lambda d, F: Mv('u2', d, .2, 1., [So('14 OCTOBER 1962', 'An American ', 'spy plane', .3)], 'truck_left')), ('photographed', lambda d, F: Neg(Arch('u2a', d, SW, (1.05, 1.3), (.5, .5), [Tg(.6, 'LAUNCH SITES IN CUBA', .023, .16)], 'THE REAL U-2 PHOTO')))],
 'L042': [(0, lambda d, F: Still('analysts', d, 'dolly_in', [Tg(.2, 'CIA ANALYSTS', .05, .12, 'cyan')])), ('photos', Xmatch)],
 'L043': [(0, lambda d, F: Mv('launcher2', d, .3, 1., [bigk(F('what'), 'What ', 'they are', .88)])), ('how', Mrange), (('and', 1), Xready)],
 'L044': [(0, lambda d, F: Arch('jfkmac', d, WHS, (1.05, 1.18), (.45, .45), [Tg(F('champions'), 'HIS CHAMPIONS ARGUE', .023, .16)], 'KENNEDY, OCTOBER 1962')), ('gave', lambda d, F: statement(d, 'It gave Kennedy ', 'time.', 'HIS CHAMPIONS SAY', .05, UP + 'dawn.jpg', 180, 'hit', .3)), ('helped', Xfork)],
 'L045': [(0, Xrecord), ('it', lambda d, F: Mv('boots', d, .3, 1.1, [Tg(F('Penkovsky'), 'THEY COME FOR HIM', .05, .12, 'red')], 'crane_up', sfx='steps_run')), ('October', lambda d, F: Mv('arrest', d, .3, 1., [Tg(.15, '22 OCTOBER', .05, .12, 'red'), Danger(.45, 8, 10)], 'punch', (.6, .35), 'door')), ('Kennedy', lambda d, F: Film('film_fleet', d, 'REAL FILM: THE BLOCKADE, 1962', 'UNIVERSAL NEWSREEL, PUBLIC DOMAIN'))],
 'L046': [(0, Xeleven), ('Greville', Mbud), ('was', lambda d, F: Still('budapest', d, 'dolly_in', [Tg(.2, 'WYNNE ARRESTED', .05, .12, 'red')], (.4, .5), 'hit'))],
 'L047': [(0, FA('L047', RT, [('Two', 1, 'TWO MEN, TWO COUNTRIES', '11 days.', Y), ('net', 1, 'THE NET', 'closed.', RED)], 'red', punch=('closed',), size=124))],
 'L048': [(0, FA('L048', L, [('new', 1, 'NEW TO YOU?', 'subscribe', Y), ("There's", 1, 'THERE IS MORE', 'they left out.', Y)], prop=subbtn, pev=(('subscribe', 'sub', 'pop'),)))],
 'L049': [(0, 'CONT'), ('stood', lambda d, F: Neg(Arch('penk63', d, 'WIKIMEDIA COMMONS, PUBLIC DOMAIN', (1.0, 1.12), (.6, .25), [Tg(.6, 'PENKOVSKY ON TRIAL', .023, .86)], '_REAL PHOTO, 1963')))],
 'L050': [(0, lambda d, F: Still('guilty', d, 'dolly_in', [bigk(F('guilty'), 'He pleads ', 'guilty.', .88)], (.55, .35)))],
 'L051': [(0, lambda d, F: Still('cellwynne', d, 'truck_right', [big(F('eight'), '8 YEARS', .5, .86, 190, Y)], sfx='cage'))],
 'L052': [(0, lambda d, F: Still('verdict', d, 'crane_down', [bigk(F('death'), 'Penkovsky: ', 'death.', .88, 150)], (.5, .4)))],
 'L053': [(0, lambda d, F: Still('cellpenk', d, 'dolly_in', [Tg(F('government'), 'THE OFFICIAL STORY', .56, .12)], (.4, .4))), ('executed', lambda d, F: statement(d, 'Executed ', '16 May 1963', 'THE SOVIET ANNOUNCEMENT', .05, UP + 'cellpenk.jpg', 150, 'boom', .2)), ('Other', Xaccounts)],
 'L054': [(0, lambda d, F: Mv('swap', d, .3, 1., [Tg(F('freed'), 'WYNNE IS FREED', .05, .12)])), ('traded', Xswap)],
 'L055': [(0, lambda d, F: Still('books', d, 'truck_left', [Tg(F('wrote'), 'HIS BOOKS', .05, .12)])), ('Some', Xdoubt)],
 'L056': [(0, FA('L056', RT, [('went', 1, 'ONE MAN', 'went home.', Y), ('never', 1, 'THE OTHER ONE', 'never did.', RED)], 'cold', size=112))],
 'L057': [(0, Xquestion)],
 'L058': [(0, Xboard(0)), ('That', lambda d, F: statement(d, 'The likeliest ', 'answer.', QUESTION, F('likeliest'), UP + 'followed.jpg', 180, 'boom', .2)), ('though', lambda d, F: Still('evidence2', d, 'dolly_in', [Tg(F('never'), 'THE KGB FILES: STILL CLOSED', .05, .90, 'red')], (.5, .5)))],
 'L059': [(0, Xboard(1))], 'L060': [(0, Xboard(2))],
 'L061': [(0, lambda d, F: Still('phonedesk', d, 'dolly_in', [bigk(F('one'), 'One more ', 'secret', .92)], (.55, .7)))],
 'L062': [(0, lambda d, F: Mv('booth', d, 0., 1., [Tg(F('emergency'), 'AN EMERGENCY CODE', .05, .12, 'red')])), ('phone', Xcode), ('It', Mattack)],
 'L063': [(0, Xtimeline('AUTUMN 1962', [(.1, '22 OCT', 'KGB: ARRESTED', RED), ('November', '2 NOV', 'THE CODE IS USED', Y)], UP + 'booth.jpg', .2)), ('that', Xused)],
 'L064': [(0, lambda d, F: Still('receiver', d, 'dolly_in', [Tg(F('officer'), 'THE MI6 OFFICER', .05, .12)])), ('judged', Xcaught), ('He', lambda d, F: statement(d, 'He told ', 'no one.', '', .1, UP + 'receiver.jpg', 210, 'boom', .16)), ('CIA', lambda d, F: Mv('approach', d, .3, 1., [Tg(F('man'), 'THE CIA MAN', .05, .12, 'cyan')])), ('dead', lambda d, F: Neg(Arch('ciapole', d, CIA, (1.03, 1.18), (.6, .5), [], 'REAL PHOTO: HIS SIGNAL POLE'))), ('KGB', lambda d, F: Mv('ambush', d, .3, 1., [bigk(F('waiting'), 'The KGB was ', 'waiting.', .88)], 'punch', sfx='door'))],
 'L065': [(0, FA('L065', L, [('stop', 1, 'HE HELPED STOP', 'a nuclear war', Y)], size=100)), ('left', lambda d, F: statement(d, 'Three breaths = ', 'war.', '', .1, UP + 'offhook.jpg', 180, 'boom', .3)), ('in', FA('L065', RT, [('wrong', 1, 'IN THE', 'wrong hands', Y)], 'red', size=112)), ('could', lambda d, F: Film('film_ships', d, 'REAL FILM: THE U.S. NAVY AT SEA', 'UNIVERSAL NEWSREEL, PUBLIC DOMAIN', [So('OCTOBER 1962', 'It could have ', 'started one.', .25)], 96))],
 'L066': [(0, FA('L066', L, [('Penkovsky', 1, 'OLEG PENKOVSKY', 'traitor or hero?', Y)], prop=poll, pev=(('traitor', 'btn', 'pop'), ('saved', 'btn', 'pop')), size=92)), ('Tell', FA('L066', RT, [('Tell', 1, 'YOUR VERDICT?', 'Tell me below', Y)], 'cold', size=104))],
 'L067': [(0, FA('L067', RT, [('verdict', 1, 'SO, THE', 'verdict.', Y)], 'red', size=150))],
 'L068': [(0, Xindex), ('twenty-six', Xscore), ('and', Xagents)],
 'L069': [(0, FA('L069', L, [('another', 1, 'NEXT CASE', 'another spy', Y)], prop=sidephoto(None, 280, 330, 'spy', cap='WHO?', y=760), pev=(('spy', 'card', 'paper_pin'),), size=100)), ('and', FA('L069', RT, [('friend', 1, 'THE FRIEND WHO', 'gave him away', RED)], 'red', size=100))],
}
