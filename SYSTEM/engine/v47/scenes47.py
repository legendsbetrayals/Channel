# scene list for plan47 (exec'd inside it). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
POSTGAP = {'L001': .30, 'L005': .35, 'L008': .2, 'L037': .3, 'L043': .45, 'L046': .45, 'L062': .35, 'L063': .3, 'L066': .35, 'L073': .3, 'L078': .15}
L, RT = -330, 300                                                                 # presenter shift: L = he sits left, text on the right
GOLD = (240, 190, 60); OG = (255, 150, 50)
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
def shadows(fr, t, F, x):                                                          # L009: four suspects, no names yet
    t0 = F('who')
    for i in range(4): put(fr, silcard(118, 150, 'WHO?'), x - 238 + i * 146, 720, ramp(t, t0 + i * .13, .3), (-3, 2, -2, 3)[i])
def pawn(fr, t, F, x):
    u = ramp(t, F('teenage') + .05, .35)
    if u > 0:
        k = eback(u); y = 860; poly(fr, _smooth([(x - 130, y), (x - 120, y - 46), (x - 60, y - 80), (x - 40, y - 210), (x + 40, y - 210), (x + 60, y - 80), (x + 120, y - 46), (x + 130, y)], 2), GOLD, min(1, u * 2)); cv2.circle(fr, (x, int(y - 270 * k)), 74, GOLD[::-1], -1, cv2.LINE_AA); cv2.rectangle(fr, (x - 74, y - 216), (x + 74, y - 194), (30, 130, 180), -1)
        v = ramp(t, F('army'), .4)
        for i in range(4): person(fr, x + (-250, -180, 180, 250)[i], 810, 120, lerp3((40, 40, 46), CY, eout(v))) if v > 0 else None
def believe(fr, t, F, x):
    t0 = F('soldiers')
    for i in range(10): u = eout(ramp(t, t0 + i * .11, .3)); person(fr, x - 220 + (i % 5) * 110, 640 + (i // 5) * 190, 150, lerp3((96, 100, 110), Y, u))
def debt(fr, t, F, x):                                                            # L029: the crown, tied to her
    a, b = (x - 190, 690), (x + 190, 720); crown(fr, a[0], a[1], 250 * eback(ramp(t, F('king'), .35)) + 1); put(fr, photo('mini', 230, 270, .08, cap='JOAN', src='15TH C. MINIATURE'), b[0], b[1], ramp(t, F('her') - .1, .3), 3); thread(fr, (a[0] + 110, a[1] + 60), (b[0] - 120, b[1]), ramp(t, F('owes'), .5), GOLD, 7, 40)
def gate(fr, t, F, x):
    y0, y1 = 520, 900; u = ramp(t, .1, .3)
    if u <= 0: return
    cv2.rectangle(fr, (x - 250, y0 - 60), (x + 250, y1), (70, 74, 84), -1); [cv2.rectangle(fr, (x - 250 + i * 100, y0 - 110), (x - 190 + i * 100, y0 - 60), (70, 74, 84), -1) for i in range(5)]; cv2.rectangle(fr, (x - 150, y0 + 20), (x + 150, y1), (12, 10, 10), -1); v = eout(ramp(t, F('shut') - .25, .3)); w = int(150 * v)
    for a, b in ((x - 150, x - 150 + w), (x + 150 - w, x + 150)):
        if b > a: cv2.rectangle(fr, (a, y0 + 20), (b, y1), (34, 62, 104), -1); [cv2.line(fr, (a, yy), (b, yy), (20, 34, 58), 8) for yy in range(y0 + 80, y1, 90)]
def target(fr, t, F, x):                                                           # L050: his crown is the real target
    t0 = F('attack'); crown(fr, x, 720, 330 * eback(ramp(t, max(0., F('It') + .05), .35)) + 1)
    for i in range(3):
        u = eout(ramp(t, t0 + i * .1, .3)); r = int(lerp(420, 300 - i * 75, u))
        if u > 0: cv2.circle(fr, (x, 720), r, RED[::-1], 7, cv2.LINE_AA)
def clothes(fr, t, F, x):
    u = ramp(t, F('about'), .35)
    if u > 0: tunic(fr, x, 735, 400 * eback(u) + 1, (150, 120, 92))
def noes(fr, t, F, x):                                                             # L068: three things the king did not do
    for i, (w, s) in enumerate((('ransom', 'RANSOM'), ('rescue', 'RESCUE'), (('word', 1), 'ONE WORD'))):
        t0 = F(*w) if isinstance(w, tuple) else F(w); u = ramp(t, t0 - .2, .25); y = 590 + i * 125
        if u > 0: cv2.rectangle(fr, (x - 290, y - 50), (x + 290, y + 50), (26, 20, 16), -1); cv2.rectangle(fr, (x - 290, y - 50), (x - 278, y + 50), RED[::-1], -1); mono(fr, s, x - 240, y + 17, 48, WH, u, 'l', 4); v = eout(ramp(t, t0 + .1, .2)); cv2.line(fr, (x + 190, y - 28), (int(x + 190 + 56 * v), int(y - 28 + 56 * v)), RED[::-1], 12, cv2.LINE_AA); cv2.line(fr, (x + 246, y - 28), (int(x + 246 - 56 * v), int(y - 28 + 56 * v)), RED[::-1], 12, cv2.LINE_AA)
def poll(fr, t, F, x):
    for i, (w, s, c) in enumerate((('cowardice', 'COWARDICE', CY), ('cold', 'COLD POLITICS', Y))):
        u = ramp(t, F(w), .3); y = 600 + i * 150
        if u > 0: cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), (24, 18, 14), -1); cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, y + 17, 50, c, u, 'c', 5)
def penk(fr, t, F, x): put(fr, photo('penk', 300, 320, .1, cap='OLEG PENKOVSKY', src='SOURCE: CIA'), x, 720, ramp(t, F('Soviet'), .3), 3)
# ---- explainer bodies
def Xgrace(d, F):
    t1 = F('God')
    def fn(fr, t):
        put(fr, parch(1240, 640, 'THE QUESTION', ()), W / 2, 540, 1, -1.5, 1.02 + .01 * t); INK = (44, 30, 20); text(fr, [('Is she in', 'serif', INK)], 170, W / 2, 520, t, F('is', 2) if False else 0.55); text(fr, [("God's grace?", 'key', (176, 26, 30), (RED, 34, 5))], 210, W / 2, 740, t, t1)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (.55, 'line', 'type_short'), (t1, 'keyword', 'boom')], 'room')
def Xtrap(d, F):
    a, b = F('arrogant'), F('confessed')
    def fn(fr, t):
        CT.kicker(fr, 'A TRAP WITH NO WAY OUT', W / 2, 110, t, 0)
        for x, s, k, c, t0, t1 in ((520, 'YES', 'arrogant.', OR, F('yes'), a), (1400, 'NO', 'guilty.', RED, F('no'), b)):
            u = ramp(t, t0, .3)
            if u > 0:
                cv2.line(fr, (960, 215), (int(lerp(960, x, eout(u))), int(lerp(215, 340, eout(u)))), WH[::-1], 6, cv2.LINE_AA); q = 340 * eback(u); cv2.rectangle(fr, (int(x - q), 340), (int(x + q), 880), (26, 20, 16), -1); cv2.rectangle(fr, (int(x - q), 340), (int(x + q), 880), c[::-1], 5, cv2.LINE_AA); im, p, bs, adv = CT.word(s, 'inter', 220, WH); CT.over(fr, im, x - adv / 2 - p, 590 - bs, eout(u)); text(fr, [(k, 'key', c, (c, 24, 4))], 120, x, 780, t, t1)
        cv2.circle(fr, (960, 215), 16, Y[::-1], -1, cv2.LINE_AA)
    return Ex(d, fn, [(F('yes'), 'door1', 'hit'), (a, 'kw1', 'tick_big'), (F('no'), 'door2', 'hit'), (b, 'kw2', 'thud')])
def Xwar(d, F):
    t1 = F('hundred') - .2
    def fn(fr, t):
        CT.kicker(fr, "THE HUNDRED YEARS' WAR", W / 2, 120, t, 0); u = eout(ramp(t, .05, 1.0)); x0, x1 = 300, 1620; cv2.line(fr, (x0, 760), (x1, 760), (70, 64, 60), 10, cv2.LINE_AA); xe = int(lerp(x0, x1, u)); cv2.line(fr, (x0, 760), (xe, 760), RED[::-1], 14, cv2.LINE_AA)
        for i in range(0, 93, 10): x = int(lerp(x0, x1, i / 92)); cv2.line(fr, (x, 735), (x, 785), (RED if x <= xe else (90, 84, 80))[::-1], 5, cv2.LINE_AA)
        im, p, b, a = CT.word(str(int(round(92 * u))), 'inter', 330, WH); CT.over(fr, im, W / 2 - a / 2 - p, 520 - b, 1); text(fr, [('years of ', 'serif', WH), ('war', 'key', Y, (Y, 24, 3))], 110, W / 2, 660, t, .15); mono(fr, '1337', x0, 870, 60, WH, 1); mono(fr, '1429', x1, 870, 60, Y, ramp(t, .9, .3))
    return Ex(d, fn, [(.05, 'counter', 'counter', 1.), (1.05, 'land', 'boom')])
def Xorders(d, F):
    a, b = F('drive'), F('crown')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT THE VOICES ORDERED', W / 2, 110, t, 0); put(fr, parch(700, 560, 'ORDER 1', ()), 520, 560, ramp(t, .05, .3), -3); put(fr, parch(700, 560, 'ORDER 2', ()), 1400, 560, ramp(t, .3, .3), 3); INK = (44, 30, 20)
        if t > a: text(fr, [('Drive out', 'serif', INK)], 100, 520, 560, t, a + .1); text(fr, [('the English', 'key', (176, 26, 30), (RED, 20, 3))], 100, 520, 700, t, a + .2)
        if t > b: text(fr, [('Crown the', 'serif', INK)], 100, 1400, 510, t, b + .1); text(fr, [('king', 'key', (176, 26, 30), (RED, 20, 3))], 110, 1400, 630, t, b + .2); crown(fr, 1400, 735, 130 * eback(ramp(t, b + .3, .3)) + 1)
    return Ex(d, fn, [(.05, 'order1', 'paper_pin'), (.3, 'order2', 'paper_pin'), (a + .2, 'kw', 'tick_big'), (b + .2, 'kw2', 'tick_big'), (b + .3, 'crown', 'glow')], UP + '089.jpg', .25)
def Xhide(d, F):
    t1 = F('test'); K_ = 6
    def fn(fr, t):
        CT.kicker(fr, 'FEBRUARY 1429 · CHINON', W / 2, 100, t, 0); rs = np.random.RandomState(3)
        for r_ in range(2):
            for i in range(9):
                n = r_ * 9 + i; u = ramp(t, .02 * n, .25); x = 240 + i * 180; y = 430 + r_ * 230; c = [(150, 60, 60), (70, 90, 150), (90, 120, 80), (150, 120, 60)][rs.randint(4)]
                if u > 0: person(fr, x, y + 40 * (1 - eout(u)), 190, c if n != 12 or t < t1 + .7 else GOLD)
        if t > t1 - .5: sx = lerp(300, 780, ease(ramp(t, t1 - .5, 1.1))); sy = lerp(420, 640, ease(ramp(t, t1 - .5, 1.1))); m = np.zeros((H // 4, W // 4), np.uint8); cv2.circle(m, (int(sx) // 4, int(sy) // 4), 34, 255, -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5), (W, H))[..., None] / 255.; k = eout(ramp(t, t1 - .5, .3)); fr *= 1 - .6 * k * (1 - m)
        if t > t1 + .7: crown(fr, 780, 540, 90 * eback(ramp(t, t1 + .7, .3)) + 1)
        text(fr, [('Which one is ', 'serif', WH), ('the king?', 'key', Y, (Y, 24, 4))], 120, W / 2, 930, t, .35)
    return Ex(d, fn, [(0, 'crowd', 'whoosh_soft'), (.35, 'question', 'type_short'), (max(0, t1 - .5), 'search', 'data', 1.1), (t1 + .7, 'found', 'glow')])
def plan_river(fr, y, th, t, col=(120, 78, 34)):
    xs = np.arange(-20, W + 41, 20); up = np.stack([xs, y + 22 * np.sin(xs / 260.) - th / 2], 1); dn = np.stack([xs, y + 22 * np.sin(xs / 260. + .3) + th / 2], 1); cv2.fillPoly(fr, [np.round(np.vstack([up, dn[::-1]]) * 8).astype(np.int32)], col, cv2.LINE_AA, 3)
    for i in range(16): x = (i * 137 + t * 46) % (W + 200) - 100; yy = y + 22 * math.sin(x / 260.) + (i % 5 - 2) * th * .16; cv2.line(fr, (int(x), int(yy)), (int(x + 70), int(yy)), (170, 124, 66), 3, cv2.LINE_AA)
def town(fr, x0, y0, x1, y1, col=(96, 104, 118)):
    cv2.rectangle(fr, (x0, y0), (x1, y1), (46, 50, 60), -1); rs = np.random.RandomState(1)
    for i in range(int((x1 - x0) * (y1 - y0) / 5200)): x, y = rs.randint(x0 + 30, x1 - 60), rs.randint(y0 + 30, y1 - 50); cv2.rectangle(fr, (x, y), (x + rs.randint(20, 44), y + rs.randint(16, 32)), (74, 84, 104), -1)
    cv2.rectangle(fr, (x0, y0), (x1, y1), col, 14, cv2.LINE_AA); [cv2.circle(fr, (int(x), int(y)), 24, col, -1, cv2.LINE_AA) for x in np.linspace(x0, x1, 5) for y in (y0, y1)]
def flag(fr, x, y, u, kind='eng'):
    if u <= 0: return
    y = int(y - 60 * (1 - eout(u))); x = int(x); cv2.circle(fr, (x, y), 44, (30, 26, 24), -1, cv2.LINE_AA); c = (240, 240, 244) if kind == 'eng' else (40, 120, 230); cv2.circle(fr, (x, y), 36, c, -1, cv2.LINE_AA); k = RED[::-1]
    if kind == 'eng': cv2.rectangle(fr, (x - 7, y - 30), (x + 7, y + 30), k, -1); cv2.rectangle(fr, (x - 30, y - 7), (x + 30, y + 7), k, -1)
    else: cv2.line(fr, (x - 24, y - 24), (x + 24, y + 24), k, 10, cv2.LINE_AA); cv2.line(fr, (x - 24, y + 24), (x + 24, y - 24), k, 10, cv2.LINE_AA)
FORTS = [(560, 640), (470, 480), (520, 310), (690, 190), (900, 140), (1130, 180), (1400, 330), (860, 905), (1060, 905)]
def siege(fr, t, t0, gone=None):
    plan_river(fr, 740, 130, t); town(fr, 700, 330, 1220, 640); cv2.rectangle(fr, (944, 640), (976, 880), (110, 118, 130), -1); mono(fr, 'ORLÉANS', 960, 500, 64, Y, 1, 'c', 4); mono(fr, 'LOIRE', 1640, 756, 44, (190, 214, 245), 1, 'c', 8)
    for i, (x, y) in enumerate(FORTS): u = ramp(t, t0 + i * .07, .25); flag(fr, x, y, u)
def Xsiege(d, F):
    t1 = max(.3, F('six') - .35)
    def fn(fr, t):
        siege(fr, t, .05); CT.panel(fr, (0, 0, 1200, 190), r=60, feather=60, a=.8); CT.kicker(fr, 'THE SIEGE', 60 + CT.kw('THE SIEGE') / 2, 60, t, 0)
        if t > t1 - .1: n = int(math.ceil(6 * eout(ramp(t, t1 - .1, .4)))); im, p, b, a = CT.word(str(n), 'inter', 260, WH); CT.over(fr, im, 1650 - a / 2 - p, 480 - b, 1); mono(fr, 'MONTHS', 1650, 570, 60, Y, 1, 'c', 6)
    return Ex(d, fn, [(.05 + i * .14, 'fort', 'thud') for i in range(4)] + [(max(0, t1 - .1), 'counter', 'counter', .4), (t1 + .3, 'land', 'hit')])
def Xnine(d, F):
    def fn(fr, t):
        CT.kicker(fr, '29 APRIL \u2013 8 MAY 1429', W / 2, 110, t, 0); u = eout(ramp(t, 0., 1.0)); n = max(1, int(round(9 * u)))
        for i in range(9):
            x = 330 + i * 158; on = i < n; cv2.rectangle(fr, (x - 64, 660), (x + 64, 800), (GOLD if on else (52, 50, 54))[::-1], -1); cv2.rectangle(fr, (x - 64, 660), (x + 64, 690), ((190, 40, 40) if on else (80, 76, 80))[::-1], -1); mono(fr, str(i + 1), x, 770, 60, (24, 20, 18) if on else (110, 106, 110), 1, 'c', 0)
        im, p, b, a = CT.word(str(n), 'inter', 340, WH); CT.over(fr, im, 760 - a / 2 - p, 540 - b, 1); text(fr, [('days', 'key', Y, (Y, 34, 5))], 230, 1130, 530, t, .1)
    return Ex(d, fn, [(0., 'counter', 'counter', 1.), (1., 'land', 'boom')], UP + '115.jpg', .2)
def Xarms(d, F):
    t1 = F('noble')
    def fn(fr, t):
        k = eback(ramp(t, 0., .35)); cx, cy, w, h = 560, 560, 270 * k + 1, 340 * k + 1; S_ = np.array([(-1, -1), (1, -1), (1, .1), (.82, .52), (.45, .82), (0, 1), (-.45, .82), (-.82, .52), (-1, .1)]); poly(fr, S_ * (w + 16, h + 16) + (cx, cy), GOLD); poly(fr, S_ * (w, h) + (cx, cy), (34, 70, 170))
        if t > .2:
            u = eout(ramp(t, .2, .35)); y = lambda q: int(cy + q * h); cv2.line(fr, (cx, y(.72)), (cx, int(lerp(y(.72), y(-.5), u))), (236, 232, 226), 30, cv2.LINE_AA); cv2.line(fr, (cx - 84, y(.5)), (cx + 84, y(.5)), GOLD[::-1], 24, cv2.LINE_AA); cv2.circle(fr, (cx, y(.78)), 24, GOLD[::-1], -1, cv2.LINE_AA)
        if t > .45: crown(fr, cx, cy - .60 * h, 200 * eback(ramp(t, .45, .3)) + 1); [fleur(fr, cx + q * 160, cy - .02 * h, 170 * eback(ramp(t, .6, .3)) + 1) for q in (-1, 1)]
        CT.kicker(fr, 'DECEMBER 1429', 1360, 330, t, .1); text(fr, [('A farmer\u2019s family', 'serif', WH)], 104, 1360, 530, t, .3); text(fr, [('made noble', 'key', Y, (Y, 28, 4))], 150, 1370, 700, t, t1); mono(fr, 'THE ARMS GIVEN TO HER FAMILY', 1360, 830, 34, GR, eout(ramp(t, .6, .3)), 'c', 3)
    return Ex(d, fn, [(0, 'shield', 'hit'), (.2, 'sword', 'whoosh_soft'), (.45, 'crown', 'glow'), (t1, 'keyword', 'boom')])
def Xfewer(d, F):
    def fn(fr, t):
        CT.kicker(fr, "JOAN'S ARMY · 1429 TO 1430", W / 2, 110, t, 0); left = int(round(lerp(48, 9, ease(ramp(t, .1, max(.6, d - .7)))))); o = np.random.RandomState(6).permutation(48); keep = set(o[:left].tolist())
        for i in range(48): person(fr, 300 + (i % 12) * 120, 330 + (i // 12) * 165, 140, Y if i in keep else (50, 50, 56))
    return Ex(d, fn, [(.1, 'vanish', 'counter', max(.6, d - .7)), (max(.7, d - .6), 'left', 'thud')])
def Xtact(d, F):
    tc = F('town') if d > 1.6 else .8
    def fn(fr, t):
        fr[:] = fr * .8; plan_river(fr, 600, 150, t); town(fr, 660, 760, 1260, 1130); cv2.rectangle(fr, (930, 500), (990, 770), (110, 118, 130), -1); mono(fr, 'COMPIÈGNE', 960, 960, 60, Y, 1, 'c', 4); mono(fr, 'OISE', 1660, 616, 44, (190, 214, 245), 1, 'c', 8)
        AR_ = lambda a, b, c, u: cv2.arrowedLine(fr, a, (int(lerp(a[0], b[0], u)), int(lerp(a[1], b[1], u))), c[::-1], 34, cv2.LINE_AA, tipLength=.22) if u > .05 else None
        a = eout(ramp(t, .1, .6)); b = eout(ramp(t, .35, .6)); AR_((330, 300), (890, 440), RED, a); AR_((1600, 280), (1030, 440), OG, b); flag(fr, 290, 270, a); flag(fr, 1650, 250, b, 'bur'); mono(fr, 'ENGLISH', 290, 370, 42, WH, a, 'c', 3); mono(fr, 'BURGUNDIANS', 1710, 356, 42, WH, b, 'c', 3)
        cv2.circle(fr, (960, 330), 46, (20, 18, 18), -1, cv2.LINE_AA); cv2.circle(fr, (960, 330), 38, Y[::-1], -1, cv2.LINE_AA); mono(fr, 'JOAN', 960, 260, 50, Y, 1, 'c', 4); v = eout(ramp(t, .95, .3))
        if v > 0: cv2.line(fr, (int(960 - 120 * v), 470), (int(960 + 120 * v), 470), RED[::-1], 20, cv2.LINE_AA); mono(fr, 'CUT OFF', 1470, 880, 72, RED, v, 'c', 4)
        CT.panel(fr, (0, 0, 900, 190), r=60, feather=60, a=.8); CT.kicker(fr, 'THE TRAP CLOSES', 60 + CT.kw('THE TRAP CLOSES') / 2, 60, t, 0)
    return Ex(d, fn, [(.1, 'arrow', 'route', .6), (.35, 'arrow2', 'route', .6), (.95, 'cut', 'boom')])
def Xbal(d, F):
    t2 = F('getting'); t3 = F('still')
    def fn(fr, t):
        CT.kicker(fr, 'WHY DID THE GATE CLOSE?', W / 2, 100, t, 0); a = math.radians(7 * (eout(ramp(t, .1, .5)) - 2 * ease(ramp(t, t2, .6)) + ease(ramp(t, t3 - .2, .6))) + 1.2 * math.sin(t * 2.2)); c = (960, 360); dx, dy = 560 * math.cos(a), 560 * math.sin(a); L_, R_ = (int(c[0] - dx), int(c[1] + dy)), (int(c[0] + dx), int(c[1] - dy)); cv2.line(fr, (960, 360), (960, 800), (150, 150, 155), 12, cv2.LINE_AA); cv2.line(fr, L_, R_, (190, 190, 195), 12, cv2.LINE_AA); cv2.circle(fr, c, 22, Y[::-1], -1, cv2.LINE_AA)
        for (x, y), s1, s2, col, t0 in ((L_, 'PROTECTING', 'THE TOWN', GN, .05), (R_, 'GETTING RID', 'OF HER', OR, t2)):
            u = eout(ramp(t, t0, .3))
            if u > 0: [cv2.line(fr, (x, y), (x + q, y + 150), (150, 150, 155), 3, cv2.LINE_AA) for q in (-200, 200)]; cv2.rectangle(fr, (x - 270, y + 150), (x + 270, y + 330), (28, 21, 17), -1); cv2.rectangle(fr, (x - 270, y + 150), (x + 270, y + 330), col[::-1], 4, cv2.LINE_AA); mono(fr, s1, x, y + 220, 42, WH, u, 'c', 2); mono(fr, s2, x, y + 288, 48, col, u, 'c', 3)
        stamp(fr, t, t3, 'DISPUTED', .5, .86, 'yellow', -5)
    return Ex(d, fn, [(.05, 'scale', 'hit'), (t2, 'scale2', 'hit'), (t3, 'stamp', 'stamp')])
def Xdrop(d, F):
    t1 = F('sixty')
    def fn(fr, t):
        gy = 960; top = 170; cv2.rectangle(fr, (0, gy), (W, H), (30, 42, 34), -1); cv2.rectangle(fr, (420, top), (760, gy), (76, 82, 94), -1); [cv2.rectangle(fr, (400 + i * 84, top - 50), (448 + i * 84, top), (76, 82, 94), -1) for i in range(5)]; rs = np.random.RandomState(2)
        for i in range(60): x, y = rs.randint(425, 700), rs.randint(top + 10, gy - 30); cv2.rectangle(fr, (x, y), (x + 50, y + 20), (62, 68, 78), 2)
        cv2.rectangle(fr, (560, 260), (620, 360), (20, 18, 20), -1); u = ramp(t, .1, max(.5, t1 - .1)); y = lerp(210, gy - 60, u * u); person(fr, 860, y, 120, Y); k = eout(ramp(t, .15, max(.5, t1 - .1))); ye = int(lerp(top, gy, k)); cv2.line(fr, (1010, top), (1010, ye), WH[::-1], 5, cv2.LINE_AA); [cv2.line(fr, (985, q), (1035, q), WH[::-1], 5, cv2.LINE_AA) for q in (top, ye)]
        n = int(round(60 * k)); im, p, b, a = CT.word(f'{n}+', 'inter', 330, WH); CT.over(fr, im, 1440 - a / 2 - p, 560 - b, 1); text(fr, [('feet ', 'key', Y, (Y, 24, 4)), ('down', 'serif', WH)], 130, 1440, 720, t, t1); CT.kicker(fr, 'BEAUREVOIR CASTLE', 1440, 170, t, 0)
    return Ex(d, fn, [(.15, 'counter', 'counter', max(.5, t1 - .1)), (.1, 'fall', 'whoosh_soft'), (t1 + .1, 'land', 'boom')])
def Xransom(d, F):
    t1 = F('home') if d < 9 else .8; t0 = F('ransomed'); g = F('gold')
    def fn(fr, t):
        CT.kicker(fr, 'HOW IT USUALLY WORKED', W / 2, 110, t, 0); N = [(330, 'CAPTURED', RED), (960, 'GOLD PAID', GOLD), (1590, 'HOME', GN)]
        for i, (x, s, c) in enumerate(N):
            u = ramp(t, (0., t0, t1)[i], .3)
            if u > 0:
                cv2.circle(fr, (x, 500), int(170 * eback(u)), (28, 22, 18), -1, cv2.LINE_AA); cv2.circle(fr, (x, 500), int(170 * eback(u)), c[::-1], 6, cv2.LINE_AA); mono(fr, s, x, 760, 54, WH, u, 'c', 4)
                if i == 0: person(fr, x, 500, 200, (190, 196, 205)); [cv2.line(fr, (x + q, 380), (x + q, 620), (70, 74, 84), 10) for q in (-80, -27, 27, 80)]
                elif i == 1: [cv2.ellipse(fr, (x + (j % 3 - 1) * 80, 560 - (j // 3) * 26), (42, 16), 0, 0, 360, (GOLD if (j // 3) % 2 else (200, 150, 40))[::-1], -1, cv2.LINE_AA) for j in range(15)]
                else: person(fr, x, 510, 200, GN)
            if i: v = eout(ramp(t, (0, t0, t1)[i] - .15, .3)); a = N[i - 1][0] + 200; b = x - 200; cv2.arrowedLine(fr, (a, 500), (int(lerp(a, b, v)), 500), WH[::-1], 9, cv2.LINE_AA, tipLength=.15) if v > .05 else None
    return Ex(d, fn, [(0, 'node', 'hit'), (t0, 'coins', 'coins'), (t1, 'home', 'glow')])
def Xbuyer(d, F):
    a, b = F('buyer'), F('king')
    def fn(fr, t):
        put(fr, silcard(480, 580, '?'), 560, 540, ramp(t, 0, .3), 2); put(fr, photo('karl', 480, 580, .12, cap='CHARLES VII', src='SOURCE: JEAN FOUQUET, PUBLIC DOMAIN'), 560, 540, ramp(t, b - .5, .3), -3, 1 + .02 * t); CT.kicker(fr, 'WHO SHOULD PAY?', 1340, 255, t, 0); text(fr, [('The obvious', 'serif', WH)], 130, 1340, 480, t, .1); text(fr, [('buyer', 'key', Y, (Y, 34, 5))], 210, 1340, 670, t, a); text(fr, [('the king she crowned', 'serif_i', WH)], 84, 1340, 830, t, F('crowned') - .3)
    return Ex(d, fn, [(max(0, b - .5), 'photo', 'paper_pin'), (.1, 'text', 'type_short'), (a, 'keyword', 'hit'), (F('crowned') - .3, 'line', 'tick_big')], 'room')
def Xlivres(d, F):
    t1 = F('ten'); t2 = F('price')
    def fn(fr, t):
        CT.kicker(fr, 'THE ENGLISH PAY', W / 2, 90, t, 0); u = eout(ramp(t, t1, .8)); im, p, b, a = CT.word(f'{int(round(10000 * u)):,}', 'inter', 300, WH); CT.over(fr, im, W / 2 - a / 2 - p, 420 - b, 1); text(fr, [('livres', 'key', Y, (Y, 28, 4))], 130, W / 2, 590, t, F('livres'))
        n = int(60 * u)
        for i in range(n): x = 200 + (i % 20) * 80; y = 880 - (i // 20) * 34 + 5 * math.sin(i * 7.); cv2.ellipse(fr, (int(x), int(y + 6)), (36, 14), 0, 0, 360, (20, 70, 110), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y)), (36, 14), 0, 0, 360, GOLD[::-1], -1, cv2.LINE_AA)
        if t > t2: text(fr, [('the price of ', 'serif', WH), ('a royal prince', 'key', Y, (Y, 20, 3))], 92, W / 2, 735, t, t2)
    return Ex(d, fn, [(0, 'card', 'paper_pin'), (t1, 'counter', 'counter', .8), (t1 + .1, 'coins', 'coins'), (t1 + .8, 'land', 'boom'), (t2, 'text', 'tick_big')])
def Xlogic(d, F):
    t1 = F('devil')
    def fn(fr, t):
        CT.kicker(fr, 'THE ENGLISH LOGIC', W / 2, 120, t, 0); u = ramp(t, F('voices') - .2, .3); v = ramp(t, t1, .3)
        for x, s, k, c, q in ((520, 'HER VOICES', 'from God', Y, u), (1400, 'HER VOICES', 'from the devil', RED, v)):
            if q > 0: e = eback(q); cv2.rectangle(fr, (int(x - 360 * e), 380), (int(x + 360 * e), 740), (26, 20, 16), -1); cv2.rectangle(fr, (int(x - 360 * e), 380), (int(x + 360 * e), 740), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, 500, 52, WH, q, 'c', 4); text(fr, [(k, 'key', c, (c, 22, 4))], 100, x, 650, t, F('voices') if x < 900 else t1)
        if v > 0: cv2.line(fr, (180, 360), (int(lerp(180, 860, eout(v))), int(lerp(360, 760, eout(v)))), RED[::-1], 14, cv2.LINE_AA); cv2.arrowedLine(fr, (900, 560), (int(lerp(900, 1025, eout(v))), 560), WH[::-1], 10, cv2.LINE_AA, tipLength=.4)
    return Ex(d, fn, [(max(0, F('voices') - .2), 'card', 'hit'), (t1, 'devil', 'boom')])
def Xchairs(d, F):
    t0 = F('dozens'); t1 = F('one') if False else F('illiterate')
    def fn(fr, t):
        CT.kicker(fr, 'ROUEN · JANUARY TO MAY 1431', W / 2, 80, t, 0); P_ = [(r, k) for r in range(3) for k in range(11 + 4 * r)]; n = int(len(P_) * ramp(t, max(0, t0 - .4), 1.1))
        for i, (r, k) in enumerate(P_):
            m = 11 + 4 * r; a = math.pi * (1.03 - 1.06 * k / (m - 1)); R_ = 430 + 175 * r; x, y = 960 + R_ * 1.12 * math.cos(a), 880 - R_ * .82 * math.sin(a); person(fr, x, y, 112, (168, 44, 50) if i < n else (46, 46, 54))
        person(fr, 960, 800, 190, Y); text(fr, [('one ', 'serif', WH), ('girl', 'key', Y, (Y, 20, 3))], 90, 960, 1000, t, t1)
        if n: mono(fr, 'DOZENS OF CHURCHMEN', 960, 672, 42, WH, ramp(t, t0, .3), 'c', 3)
    return Ex(d, fn, [(max(0, t0 - .4), 'fill', 'counter', 1.1), (t0 + .7, 'full', 'thud'), (t1, 'girl', 'glow')])
def Xadvise(d, F):
    a, b = F('advisers'), F("judges'")
    def fn(fr, t):
        CT.kicker(fr, 'WHO WOULD HELP HER?', W / 2, 90, t, 0); person(fr, 430, 560, 300, Y); mono(fr, 'JOAN', 430, 740, 50, Y, 1, 'c', 4)
        for i in range(3):
            x = 960; y = 330 + i * 210; u = ramp(t, a + i * .15, .3)
            if u > 0: c = lerp3((190, 196, 205), RED, eout(ramp(t, b + i * .1, .3))); person(fr, x, y, 170, c); thread(fr, (560, 540), (870, y), u, (205, 205, 210), 4)
        u = ramp(t, b - .1, .35)
        if u > 0:
            put(fr, photo('cauchon', 460, 400, .4, cap='THE JUDGES', src='SOURCE: BNF, PUBLIC DOMAIN'), 1530, 540, u, 2); [thread(fr, (1050, 330 + i * 210), (1290, 540), ramp(t, b + i * .1, .35), RED, 6) for i in range(3)]
        if t > a: mono(fr, 'HER "ADVISERS"', 960, 900, 44, WH, ramp(t, a, .3), 'c', 3)
    return Ex(d, fn, [(a, 'advisers', 'hit'), (max(0, b - .1), 'judges', 'paper_pin'), (b, 'string', 'string'), (b + .2, 'string2', 'string')])
def Xcharges(d, F):
    g, h = F('gone'), F('heresy')
    def fn(fr, t):
        put(fr, parch(1040, 860, 'THE CHARGES · 1431', ()), W / 2, 550, 1, -1, 1.); INK = (44, 30, 20); text(fr, [('Sorcery', 'serif', INK)], 170, W / 2, 480, t, 0); u = eout(ramp(t, g, .3))
        if u > 0: cv2.line(fr, (640, 430), (int(lerp(640, 1280, u)), 424), RED[::-1], 16, cv2.LINE_AA)
        text(fr, [('Heresy', 'key', (176, 26, 30), (RED, 34, 5))], 200, W / 2, 760, t, h)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (g, 'strike', 'marker', .4), (h, 'heresy', 'boom')], 'room')
def Xsign(d, F):
    t1 = F('obey')
    def fn(fr, t):
        CT.kicker(fr, '24 MAY 1431', W / 2, 60, t, 0); put(fr, parch(1000, 780, 'ABJURATION', ('She submits to the Church.',), sz=64), W / 2, 560, ramp(t, 0, .25), -2); a = ramp(t, .5, .3); b = ramp(t, .85, .3); c = (30, 22, 40)
        if a > 0: cv2.line(fr, (880, 720), (int(lerp(880, 1060, eout(a))), int(lerp(720, 700, eout(a)))), c, 16, cv2.LINE_AA)
        if b > 0: cv2.line(fr, (972, 610), (int(lerp(972, 966, eout(b))), int(lerp(610, 820, eout(b)))), c, 16, cv2.LINE_AA)
        text(fr, [('She signs to ', 'serif', (44, 30, 20)), ('stay alive', 'key', (176, 26, 30), (RED, 20, 3))], 76, W / 2, 540, t, t1)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (.5, 'stroke', 'marker', .3), (.85, 'stroke2', 'marker', .3), (t1, 'text', 'tick_big')], 'room')
SHD = [('102', 'THE CAPTAIN', 'his gate shut', 1), ('jean', 'THE LORD', 'sold her', 0), ('cauchon', 'THE BISHOP', 'needed her guilty', 0), ('karl', 'THE KING', 'never paid', 0)]
def Xwall(k):
    """the four suspects; card k is turned over on this line"""
    def mk(d, F):
        t1 = {-1: F('betrayed') if k < 0 else 0, 0: .25, 1: .1, 2: .1, 3: .25}[k]
        def fn(fr, t):
            CT.kicker(fr, 'WHO BETRAYED JOAN OF ARC?', W / 2, 90, t, -1 if k >= 0 else 0)
            for i, (im, s, q, up) in enumerate(SHD):
                x = 270 + i * 460; on = i < k or (i == k and t >= t1); hot = i == k and t >= t1; sp = photo(UP + im + '.jpg' if up else im, 360, 420, (.5 if up else .06, .06, .3, .1)[i] if not up else .3, cap=s) if on else silcard(360, 420, 'SUSPECT ' + str(i + 1)); put(fr, sp, x, 470, ramp(t, i * .12, .3) if k < 0 else 1, (-2, 1.5, -1.5, 2)[i], 1 + (.05 * eout(ramp(t, t1, .3)) if hot else 0))
                if on: text(fr, [(q, 'key', RED if hot else Y)], 62, x, 850, t if hot else 9, t1 if hot else 0)
                if hot: glowbox(fr, x - 215, 210, x + 215, 765, RED, eout(ramp(t, t1, .25)))
        return Ex(d, fn, [(i * .12, 'card', 'paper_pin') for i in range(4)] if k < 0 else [(t1, 'turn', 'braam' if k == 3 else 'hit'), (t1 + .1, 'text', 'tick_big')], 'room')
    return mk
def Xgold(d, F):
    t1 = max(.9, F('really') - 1.0)
    def fn(fr, t):
        CT.kicker(fr, 'WHY REOPEN THE CASE?', W / 2, 100, t, 0); u = eout(ramp(t, t1 - .4, .8)); col = lerp3((70, 66, 70), GOLD, u); put(fr, photo('mini', 380, 460, .08, cap='HER NAME', src='SOURCE: 15TH C. MINIATURE, WIKIMEDIA'), 420, 520, ramp(t, 0, .3), -3); thread(fr, (640, 520), (1290, 520), ramp(t, .1, .5), col, 10, 50); crown(fr, 1480, 500, 380, lerp3((90, 84, 84), GOLD, u)); mono(fr, 'HIS CROWN', 1480, 745, 50, lerp3((150, 150, 155), Y, u), 1, 'c', 4); text(fr, [('Clear one, ', 'serif', WH), ('clear the other', 'key', Y, (Y, 24, 3))], 110, W / 2, 930, t, t1)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.1, 'string', 'string'), (max(0, t1 - .4), 'gold', 'riser'), (t1 + .3, 'land', 'hit')])
def Xnowhere(d, F):
    """the girl on trial, and the king who is not there: his card empties on the word"""
    t1 = F('nowhere')
    def fn(fr, t):
        CT.kicker(fr, 'WHO STOOD BY HER?', W / 2, 90, t, 0); put(fr, photo('mini', 420, 500, .08, cap='JOAN', src='SOURCE: 15TH C. MINIATURE, WIKIMEDIA'), 560, 470, ramp(t, 0, .25), -2); mono(fr, 'ON TRIAL', 560, 880, 56, RED, ramp(t, .3, .25), 'c', 5)
        thread(fr, (790, 470), (1130, 470), ramp(t, .25, .4), (120, 116, 118) if t >= t1 else Y, 10, 40)
        gone = t >= t1; put(fr, silcard(420, 500, 'THE KING') if gone else photo('karl', 420, 500, .1, cap='THE KING'), 1360, 470, ramp(t, .12, .25), 2, 1 + (.06 * (1 - ramp(t, t1, .3)) if gone else 0))
        if gone: text(fr, [('Nowhere.', 'key', Y, (Y, 24, 4))], 120, 1360, 900, t, t1)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (.12, 'photo2', 'paper_pin'), (.25, 'string', 'string'), (t1, 'gone', 'hit')], UP + '128.jpg', .3)
def Xaim(d, F):
    """who was the trial really aimed at? the sight slides from her card to the crown"""
    t1 = F('only')
    def fn(fr, t):
        CT.kicker(fr, 'THE REAL TARGET', W / 2, 90, t, -1); u = ease(ramp(t, t1 - .15, .45)); put(fr, photo(V + 'arch/joan138.jpg', 460, 560, .3, cap='JOAN'), 560, 540, ramp(t, 0, .2), -2); crown(fr, 1360, 510, 430, lerp3((96, 88, 84), GOLD, u)); mono(fr, 'HIS CROWN', 1360, 850, 56, lerp3((150, 150, 155), Y, u), ramp(t, .1, .2), 'c', 5)
        x, y, r = lerp(560, 1360, u), 500, 250 + 60 * np.sin(np.pi * u)
        for q, w in ((r, 10), (r * .62, 5)): cv2.circle(fr, (int(x), y), int(q), RED[::-1], w, cv2.LINE_AA)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): cv2.line(fr, (int(x + a * r * .78), int(y + b * r * .78)), (int(x + a * r * 1.18), int(y + b * r * 1.18)), RED[::-1], 10, cv2.LINE_AA)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (max(0, t1 - .15), 'slide', 'whoosh_cut'), (t1 + .3, 'lock', 'hit')], 'room')
def Xindex(d, F):
    """first half: the three scores fill on their words"""
    B_ = [('TRUST BROKEN', 10, 'trust'), ('DAMAGE', 10, 'damage'), ('COLDNESS', 8, 'coldness')]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX', W / 2, 90, t, 0); put(fr, photo('karl', 430, 560, .1, cap='CHARLES VII', src='SOURCE: PUBLIC DOMAIN'), 400, 560, ramp(t, .1, .3), -2)
        for i, (s, v, w) in enumerate(B_):
            u = eout(ramp(t, F(w) - .1, .5)); y = 340 + i * 190; mono(fr, s, 760, y, 50, WH, ramp(t, .2 + i * .15, .3), 'l', 3); cv2.rectangle(fr, (760, y + 28), (1600, y + 80), (44, 38, 34), -1); cv2.rectangle(fr, (760, y + 28), (int(760 + 84 * v * u), y + 80), RED[::-1], -1); mono(fr, str(int(round(v * u))) if u > 0 else '', 1635, y + 78, 66, Y, u, 'l', 0)
    return Ex(d, fn, [(.1, 'photo', 'paper_pin')] + [(F(w) - .1, 'bar', 'counter', .5) for _, _, w in B_], rate=.006)
def Xscore(d, F):
    """second half: the total and the ranking"""
    tn = F('twenty-eight'); th = F('highest')
    def fn(fr, t):
        CT.kicker(fr, 'TOTAL SCORE', W / 2, 90, t, -1); put(fr, photo('karl', 330, 420, .1, cap='CHARLES VII', src='SOURCE: PUBLIC DOMAIN'), 420, 380, 1, 2, 1 + .04 * eout(ramp(t, tn, .3)))
        for i, (s, v) in enumerate((('TRUST', 10), ('DAMAGE', 10), ('COLDNESS', 8))): a = ramp(t, .1 + i * .12, .25); mono(fr, s, 730, 260 + i * 110, 44, WH, a, 'l', 3); mono(fr, str(v), 1090, 262 + i * 110, 56, Y, a, 'r', 0)
        u = ramp(t, tn, .6)
        if u > 0: im, p, b, a = CT.word(str(int(round(28 * eout(u)))), 'inter', 400, Y); CT.over(fr, im, 1500 - a / 2 - p, 490 - b, 1); mono(fr, 'OUT OF 30', 1500, 590, 54, WH, eout(ramp(t, tn + .4, .3)), 'c', 5)
        for i, (s, v) in enumerate((('CHARLES VII / JOAN', 28), ('STALIN / SORGE', 27), ('ANA MONTES', 26))):
            u = eout(ramp(t, th - .3 + i * .15, .35)); y = 690 + i * 104
            if u > 0: cv2.rectangle(fr, (340, y), (int(340 + 1300 * v / 30 * u), y + 82), (Y if i == 0 else (92, 98, 110))[::-1], -1); mono(fr, f'{i + 1}  {s}', 368, y + 57, 48, (18, 16, 14) if i == 0 else WH, u, 'l', 2); mono(fr, str(v), 340 + 1300 * v / 30 - 28, y + 58, 50, (18, 16, 14) if i == 0 else WH, u, 'r', 0)
    return Ex(d, fn, [(.1 + i * .12, 'part', 'tick_big') for i in range(3)] + [(tn, 'score', 'counter', .6), (tn + .6, 'score_land', 'boom')] + [(th - .3 + i * .15, 'rank', 'hit') for i in range(3)], rate=.006)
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
def Vq(n, mv, lines_, who, focus=(.5, .5)):
    """character voice: slow still + quote caption typed in time with the voice"""
    def mk(d, F):
        s = Still(n, d, mv, (), focus, 'whoosh_soft', .8); k = [d * .93 * i / len(lines_) + .15 for i in range(len(lines_))]
        def q(fr, t, M, px):
            CT.letterbox(fr, 110); CT.panel(fr, (240, 960, 2320, 1330), r=170, feather=80, a=.85); CT.kicker(fr, who, W / 2, 720, t, 0); cur = [i for i in range(len(lines_)) if t >= k[i]]
            if cur: i = cur[-1]; a, b, c = lines_[i]; text(fr, [(a, 'serif', WH)] * bool(a) + [(b, 'key', Y, (Y, 18, 3))] + ([(c, 'serif', WH)] if c else []), 84, W / 2, 900, t, k[i])
        s.an.append(q); s.ev += [(0, 'kicker', 'type_short')] + [(x, 'quote', 'type_short') for x in k]; return s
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
    """picture alone while the riser climbs, then hit + title, music plays, out"""
    def __init__(s, d, n, a, kw, cur, im, ld=.9): s.dur, s.x, s.ld, s.im = d, (n, a, kw, cur), ld, im; s.px = px2.Px(UP + im + '.jpg', d, 'dolly_in'); s.ev = [(0., 'chapter', 'whoosh_soft'), (ld, 'cine_hit:' + ('braam c_hheavy', 'c_hdeep', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep')[cur], 'cine'), (ld + .25, 'chapter_text', 'whoosh_soft'), (d - .35, 'out', 'whoosh_cut')]
    def frame(s, t):
        u = t - s.ld; n, a, kw, cur = s.x; fr = thump(s.px.frame(t), u) * (lerp(.72, 1., ease(t / max(s.ld, .1))) if u < 0 else .60 + .40 * math.exp(-u * 5)); sparks(fr, t, 20 + n, 60, (255, 170, 80) if cur in (2, 4) else (225, 215, 190), (.05, .10), .01, 2, .55)
        if 0 <= u < .30: fr = fr + 55 * (1 - u / .30) ** 2
        leak(fr, u / 1.6, (150, 95, 45))
        if u >= 0:  # the shade behind the words is wide and soft and grows in, never a dark box that pops on
            fr = fr * (1 - .52 * SHADE * ease(u / .45)); k = CT.panel; CT.panel = lambda *a, **q: None
            try: CT.chapter_title(fr, u, n, a, kw, CHN, cur, .06)
            finally: CT.panel = k
        else: bars(fr, 135 * eout(t / .5))
        return fr
class Title:
    """the name of the video over the strongest picture: hit, first line, second hit on LET HER BURN, room for the music"""
    K = 1.25
    def __init__(s, d): s.dur = d; s.sh = Mv('302', d, .1, 1., z=1.02, sfx='whoosh_cut'); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = thump(fr, u, .05, 12); fr = np.array(fr, np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .46) / .30, 0, 1)[:, None, None]; fr *= 1 - .86 * g * eout(ramp(t, .1, .5))
        sparks(fr, t, 5, 90 if u > 0 else 45, (255, 130, 40), (.10, .18), .0, 3, .9)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 100, 40), .8, .3); leak(fr, u / 2., (200, 60, 30), .1, .7); bars(fr, 70 * eout(t / .4))
        text(fr, [('The King She Crowned', 'serif', WH)], 112, W / 2, 745, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Let Her Burn', 'key', Y, (Y, 30, 5))], int(196 * z), W / 2, 930, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Hero:
    """a breathing pause in the story: one strong picture, no words, light and particles that fit its mood"""
    MOOD = {'dawn': ((255, 170, 70), (255, 190, 90), 'c_hheavy boom1', 'cheer', .55), 'crown': ((255, 215, 120), (255, 235, 180), 'c_hdeep c_hheavy', 'bells', .6), 'storm': ((120, 150, 255), (150, 180, 255), 'c_hheavy c_hrev', 'f_wind', .8), 'throne': ((90, 130, 220), (190, 210, 255), 'c_hdeep', 'f_wind', .5), 'ash': ((255, 140, 70), (200, 195, 190), 'c_hrev', 'f_wind', .5), 'mercy': ((255, 200, 110), (255, 230, 180), 'c_hdeep', 'bells', .55)}
    def __init__(s, n, d, mood): s.n, s.dur, s.mood = n, d, mood; s.sh = Mv(n, d, .15, 1., z=1.02, mv='crane_up' if mood == 'ash' else 'dolly_in', sfx='whoosh_cut'); s.c = s.MOOD[mood]; s.ev = [(0., 'cine_hit:' + s.c[2], 'cine')]
    def frame(s, t):
        lk, pc, *_ = s.c; soft = s.mood in ('ash', 'mercy', 'throne'); fr = np.array(thump(s.sh.frame(t), t, .025 if soft else .055, 4 if soft else 11), np.float32)
        if s.mood == 'ash': sparks(fr, t + 5, 31, 90, (150, 146, 142), (-.04, -.07), .03, 1, .5, 1.); sparks(fr, t + 9, 35, 60, (70, 68, 66), (-.06, -.09), .05, 2, .6, 2.); sparks(fr, t, 32, 40, (255, 120, 40), (.04, .10), .03, 2, .8)
        elif s.mood == 'dawn': sparks(fr, t, 33, 80, pc, (.10, .18), .03, 3, .8)
        elif s.mood == 'storm': fr += np.float32([255, 190, 170]) * .42 * max([0.] + [1 - (t - q) / w for q, w in ((.0, .16), (.22, .10), (1.35, .14)) if 0 <= t - q < w])
        else: sparks(fr, t, 34, 90, pc, (.015, .035), .01, 2, .5)
        if s.mood == 'throne': fr *= 1 - .25 * ease(t / s.dur)
        if s.mood == 'mercy': fr *= np.float32([.94, 1.02, 1.08]) * (1 + .22 * ease(t / s.dur))
        if t < .30 and s.mood != 'storm': fr += np.float32(lk[::-1]) * (.25 if soft else .45) * (1 - t / .30) ** 2
        leak(fr, t / 2.4, tuple(v * (.45 if soft else .6) for v in lk), .1 if s.mood != 'crown' else .55, .15); bars(fr, 96 * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3))); return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def Snd(t0, n, sfx): return (lambda fr, t, M, px: None), [(t0, n, sfx)]   # a sound tied to an action inside a clip
def Slam(t0): return (lambda fr, t, M, px: None), [(t0, 'gate_shuts', 'door'), (t0 + .03, 'gate_thud', 'thud')]   # the clip's doors meet on this frame
def trailer(d):
    it = [('029', 1.), ('092', 2.4), ('014', 1.), ('101', 1.35), ('010', 1.), ('006', 1.), ('034', 1.), ('030', 1.), ('055', 1.), ('051', 1.)]; n = len(it); T1 = d - TITLE; r = []
    B_ = [T1 * (i / n) ** .93 for i in range(n + 1)]; B_ = [round(b * FPS) / FPS for b in B_]
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1.4, z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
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
DOM, CHI, ORL, REI, PAR, CMP, ROU = (5.67, 48.44), (.24, 47.17), (1.91, 47.90), (4.03, 49.26), (2.35, 48.86), (2.83, 49.42), (1.10, 49.44); Z3 = dict(ENG=0., BUR=0., CHA=0., BRI=0.)
def Mdom(d, F): p, l = pin('Domrémy', DOM, .1, (-80, 90)); return Map47(d, 'france', [(0, 2.6, 47.2, 13.5, 0), (d, 4.3, 48.0, 7.6, 12)], dict(Z3), pins=[p], labels=[l], kick='EASTERN FRANCE')
def Mhalf(d, F): p, l = pin('Paris', PAR, F('Paris'), (90, 80)); return Map47(d, 'france', [(0, 2.0, 47.0, 14.4, 0), (d, 2.0, 47.3, 12.4, 10)], dict(ENG=.02, BUR=.25, CHA=0., BRI=0.), pins=[p], labels=[l, LS('ENGLAND', (-.1, 49.0), .15), LS('BURGUNDY', (4.6, 47.2), .35), LS('CHARLES', (1.6, 45.8), .5)], kick='FRANCE · 1429')
def Mride(d, F): (p, l), (q, m) = pin('Vaucouleurs', (5.66, 48.6), 0., (-120, -80)), pin('Chinon', CHI, F('castle') - .3, (-90, 90)); return Map47(d, 'france', [(0, 3.6, 47.8, 9.5, 8), (d, 2.6, 47.6, 9.0, 12)], dict(Z3), pins=[p, q], labels=[l, m], dots=[dict(t=.05, d=max(.9, d - .7), pts=[(5.66, 48.6), (4.6, 48.1), (3.57, 47.8), (2.63, 47.69), (1.5, 47.1), CHI], n=3, col='yellow')], kick='11 DAYS THROUGH ENEMY LAND')
def Mreims(d, F): (p, l), (q, m) = pin('Orléans', ORL, 0., (-90, 90)), pin('Reims', REI, F('Reims') - .1, (80, -70)); return Map47(d, 'north', [(0, 2.9, 48.4, 6.2, 8), (d, 3.2, 48.6, 5.4, 14)], dict(ENG=0., BUR=0., CHA=0.), pins=[p, q], labels=[l, m], arrows=[dict(t=.1, d=max(.8, F('Reims') - .1), pts=[ORL, (2.63, 47.69), (3.57, 47.9), (4.07, 48.35), (4.36, 48.96), REI], w=24, col='yellow')], kick='JUNE TO JULY 1429')
def Mcomp(d, F): p, l = pin('Compiègne', CMP, F('town'), (80, -80)); return Map47(d, 'north1430', [(0, 2.9, 48.7, 6.4, 6), (d, 2.83, 49.2, 3.6, 14)], dict(ENG=0., BUR=0., CHA=0.), pins=[p], labels=[l, LS('PARIS', PAR, 0., size=34)], arrows=[dict(t=.1, d=max(.8, F('Compiègne') - .2), pts=[(2.35, 47.75), (3.0, 48.3), (3.15, 48.95), (2.9, 49.32)], w=24, col='yellow')], kick='SPRING 1430')
def big(t0, s, x=.5, y=.62, size=230, col=WH): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - 760, int(y * 1440) - 270, int(x * 2560) + 760, int(y * 1440) + 70), r=200, feather=100, a=.55), text(fr, [(s, 'inter', col)], size, x * W, y * H, t, t0)) if t >= t0 else None), [(t0, 'big:' + s, 'boom')]
def bigk(t0, a, kw, y=.86, size=120): return (lambda fr, t, M, px: (CT.panel(fr, (520, int(y * 1440) - 170, 2040, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W / 2, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
SW = 'WIKIMEDIA COMMONS, PUBLIC DOMAIN'
SC = {
 'L001': [(0, FA('L001', L, [('saved', 1, 'SHE SAVED', 'France.', Y)], punch=('France',), size=140)),
          ('Then', lambda d, F: Still('126', d, 'punch', [big(.35, 'SOLD', .5, .30, 260, RED)], (.5, .5), 'coins')),
          ('sold', FA('L001', RT, [('sold', 1, 'SOLD TO', 'the English.', RED)], 'red', punch=('sold', 'English'), size=116))],
 'L002': [(0, lambda d, F: Still('134', d, 'dolly_in', [So('ROUEN · 1431', 'The trial of ', 'Joan of Arc')])), ('nineteen', lambda d, F: Mv('097', d, .3, 1., [Tg(.15, '19 YEARS OLD', .05, .12)])), ('trial', lambda d, F: Still('140', d, 'dolly_in', [bigk(F('her'), 'On trial for ', 'her life', .86, 120)], (.5, .6), 'cage'))],
 'L003': [(0, lambda d, F: Still('132', d, 'truck_right', [Tg(.15, 'THE JUDGES', .05, .12, 'red')])), ('trap', lambda d, F: Still('141', d, 'punch', [], (.5, .4), 'whoosh_soft')), ('question', Xgrace)],
 'L004': [(0, Xtrap)],
 'L005': [(0, Vq('095', 'dolly_in', [('\u201cIf I am not, may ', 'God put me there;', '')], 'JOAN, AT HER TRIAL · TRANSLATION', (.8, .4))), (3.55 - VT['L005'][0], Vq('142', 'crane_up', [('and if I am, may ', 'God so keep me.', '\u201d')], 'JOAN, AT HER TRIAL · TRANSLATION', (.5, .5)))],
 'L006': [(0, lambda d, F: Still('130', d, 'dolly_in', [Tg(F('notaries'), 'A COURT NOTARY', .05, .12)], (.7, .4))), ('later', lambda d, F: Still('143', d, 'truck_left', [Tg(.15, 'YEARS LATER', .05, .12)], (.5, .4))), ('answer', lambda d, F: statement(d, 'Her answer left them ', 'stunned.', 'THE NOTARY REMEMBERS', .05, UP + '132.jpg', 150))],
 'L007': [(0, lambda d, F: Mv('092', d, .3, 1., [So('TWO YEARS EARLIER', 'She had ', 'saved France', .4)])), ('saved', lambda d, F: Still('144', d, 'crane_up', [], (.5, .5), 'whoosh_soft')), ('put', lambda d, F: Mv('110', d, .5, 1., [Tg(F('king'), 'SHE MADE HIM KING', .05, .12)]))],
 'L008': [(0, Xnowhere)],
 'L009': [(0, FA('L009', L, [('gave', 1, 'SHE GAVE FRANCE', 'its king.', Y), ('who', 1, 'SO WHO HANDED HER', 'to her enemies?', RED)], prop=shadows, pev=((('who',), 'cards', 'paper_pin'), (('who', 1, .26), 'cards', 'paper_pin')), size=100))],
 'L010': [(0, lambda d, F: Still('091', d, 'truck_right', [So('JOAN OF ARC', 'A farmer\u2019s ', 'daughter', .3)])), ('village', Mdom)],
 'L011': [(0, lambda d, F: Still('124', d, 'crane_up', [Tg(F('losing'), 'FRANCE IS LOSING', .05, .12, 'red')])), ('war', lambda d, F: Mv('038', d, 1.35, 1., [Snd(1.0, 'bows_release', 'volley'), Tg(.15, 'ENGLISH LONGBOWMEN', .05, .12)], 'truck_left')), ('almost', Xwar)],
 'L012': [(0, Mhalf), ('ruled', lambda d, F: Still('036', d, 'dolly_in', [Tg(.15, 'PARIS · UNDER ENGLISH RULE', .05, .12, 'red')])), ('its', lambda d, F: Still('118', d, 'push_diag', [Tg(F('Burgundians'), 'THE BURGUNDIANS', .05, .12, 'orange')]))],
 'L013': [(0, lambda d, F: Still('088', d, 'dolly_in', [So('AGE 13', 'She hears ', 'voices', .3)], (.6, .4)))],
 'L014': [(0, Xorders)],
 'L015': [(0, lambda d, F: person_card(d, 'karl', F('Charles'), 'THE KING', 'Charles ', 'VII', [(F('prince'), 'A PRINCE'), (F('without'), 'WITHOUT A CROWN')], 'JEAN FOUQUET, PUBLIC DOMAIN', cy=.12)), ('holding', lambda d, F: Still('122', d, 'truck_left', [Tg(F('south'), 'SOUTH OF THE LOIRE', .05, .12, 'cyan')]))],
 'L016': [(0, lambda d, F: Mv('034', d, .5, 1.2, [Tg(F('seventeen'), 'THE RIDE TO CHINON', .05, .12)])), ('rode', Mride), ('told', lambda d, F: Still('087', d, 'dolly_in', [bigk(F('God'), '\u201cGod ', 'sent me.\u201d', .88)]))],
 'L017': [(0, lambda d, F: Still('121', d, 'truck_right', [Tg(F('chronicles'), 'AS THE CHRONICLES TELL IT', .05, .12)])), ('hid', Xhide), (('she', 1), lambda d, F: Still('085', d, 'dolly_in', [R(F('to'), .60, .42, .06, .26, 'yellow', 'THE KING', (1, -1))]))],
 'L018': [(0, lambda d, F: Mv('046', d, .3, 1., [Tg(F('armour'), 'ARMOUR', .05, .12)])), (('and', 1), lambda d, F: Still('032', d, 'crane_up', [Tg(F('army'), 'AN ARMY', .05, .12, 'cyan')]))],
 'L019': [(0, FA('L019', L, [('teenage', 1, 'A TEENAGE GIRL', 'no training', Y), ('last', 1, 'HIS', 'last bet.', RED)], prop=pawn, pev=(('teenage', 'pawn', 'chess'), ('army', 'men', 'thud'))))],
 'L020': [(0, lambda d, F: Still('116', d, 'crane_down', [Tg(F('English'), 'OUTSIDE ORLÉANS', .05, .12)])), ('besieging', lambda d, F: Mv('030', d, .05, 1., sfx='boom')), ('of', Xsiege)],
 'L021': [(0, lambda d, F: Still('115', d, 'dolly_in', [Tg(F('arrived'), 'JOAN ARRIVES', .05, .12)])), ('in', Xnine), ('was', lambda d, F: Mv('029', d, .5, 1.1, [big(F('broken'), 'BROKEN', .5, .5, 200)], sfx='boom'))],
 'L022': [(0, lambda d, F: Doc(d, 'doodle', [(0, .5, .5, 1.9), (d, .34, .45, 1.35)], (), [(.2, 'The only drawing ', 'from her lifetime'), (1.25, 'by a clerk who ', 'never saw her')], 'PARIS · 10 MAY 1429', src=SW)), ('Later', lambda d, F: Arch('scherrer', d, 'J.-J. SCHERRER, 1887, PUBLIC DOMAIN', (1.02, 1.14), (.5, .5), [bigk(F('Maid'), 'The Maid of ', 'Orléans', .24)], 'PAINTING, 1887'))],
 'L023': [(0, lambda d, F: Still('082', d, 'punch', [R(F('arrow'), .66, .575, .065, .085, 'red', 'ARROW WOUND', (1, 1))], (.55, .4), 'hit')), ('went', lambda d, F: Still('044', d, 'push_diag', [Tg(F('fight'), 'BACK IN THE FIGHT', .05, .12)]))],
 'L024': [(0, FA('L024', L, [('Wounded', 1, 'WOUNDED', 'back the same day', Y), ('soldiers', 1, 'THE SOLDIERS', 'start to believe', Y)], prop=believe, pev=(('soldiers', 'light', 'counter'),), size=92))],
 'L025': [(0, lambda d, F: Still('027', d, 'truck_left', [Tg(F('Charles'), 'THE ROAD TO REIMS', .05, .12)])), ('through', Mreims), ('where', lambda d, F: Mv('112', d, .0, 1., [Tg(F('kings'), 'WHERE KINGS ARE CROWNED', .05, .12)], 'crane_up'))],
 'L026': [(0, lambda d, F: Arch('couro', d, 'BNF, PUBLIC DOMAIN', (1.02, 1.15), (.5, .35), [big(F('17th'), '17 JULY 1429', .5, .82, 170)], 'A FRENCH CORONATION, MANUSCRIPT')), ('Charles', lambda d, F: Still('108', d, 'dolly_in', [bigk(F('King'), 'King of ', 'France', .88)]))],
 'L027': [(0, lambda d, F: Still('080', d, 'truck_right', [Tg(F('banner'), 'HER BANNER', .05, .12)]))],
 'L028': [(0, lambda d, F: Still('024', d, 'dolly_in', [Tg(F('Charles'), 'A LETTER FROM THE KING', .05, .12)])), ('whole', Xarms)],
 'L029': [(0, FA('L029', RT, [('Remember', 1, 'REMEMBER', 'this moment.', Y), ('owes', 1, 'THE KING OWES HER', 'his crown', Y)], prop=debt, pev=(('king', 'crown', 'glow'), ('owes', 'string', 'string')), size=100))],
 'L030': [(0, lambda d, F: Still('106', d, 'dolly_in', [Tg(F('wanted'), "THE KING'S COUNCIL", .05, .12)])), ('peace', lambda d, F: person_card(d, 'philip', .05, 'PEACE TALKS WITH', 'Philip ', 'the Good', [(.35, 'DUKE OF BURGUNDY')], 'AFTER R. VAN DER WEYDEN, PUBLIC DOMAIN', 1, cy=.05))],
 'L031': [(0, lambda d, F: Mv('018', d, .3, 1., [Tg(F('year'), 'SEPTEMBER 1429', .05, .12)], 'truck_right')), ('failed', lambda d, F: Arch('paris', d, 'VIGILES DE CHARLES VII, BNF, PUBLIC DOMAIN', (1.02, 1.12), (.4, .5), [Tg(F('Paris') - .3, 'THE ATTACK ON PARIS', .023, .16)], 'MEDIEVAL MANUSCRIPT')), (('the', 2), lambda d, F: Still('105', d, 'punch', [St(F('off'), 'CALLED OFF', .24, .83)], (.5, .4)))],
 'L032': [(0, lambda d, F: Still('016', d, 'dolly_out', [Tg(F('fighting'), 'SHE KEEPS FIGHTING', .05, .12)])), ('with', Xfewer)],
 'L033': [(0, Mcomp)],
 'L034': [(0, lambda d, F: Mv('014', d, .2, 1., [So('23 MAY 1430', 'One last ', 'charge', .3)]))],
 'L035': [(0, lambda d, F: Still('013', d, 'dolly_in', [Tg(F('Burgundian'), 'ENGLISH + BURGUNDIAN TROOPS', .05, .12, 'red')])), ('cut', Xtact)],
 'L036': [(0, lambda d, F: Mv('101', d, .3, 1., [Tg(F('gate'), 'THE GATE', .05, .12, 'red'), Slam(1.62)], 'push_diag'))],
 'L037': [(0, lambda d, F: Still('078', d, 'punch', [St(F('outside'), 'SHUT OUTSIDE', .5, .86)], (.55, .4)))],
 'L038': [(0, lambda d, F: Arch('vig45', d, 'VIGILES DE CHARLES VII, BNF, PUBLIC DOMAIN', (1.02, 1.15), (.5, .4), [Tg(.4, 'COMPIÈGNE', .023, .16)], 'MEDIEVAL MANUSCRIPT')), (('the', 2), lambda d, F: Still('102', d, 'dolly_in', [Tg(F('captain'), "THE TOWN'S CAPTAIN", .05, .12), bigk(F('Guillaume'), 'Guillaume ', 'de Flavy', .88)])), ('Was', Xbal)],
 'L039': [(0, lambda d, F: Mv('010', d, .5, 1., [Tg(F('pulled'), 'PULLED BY HER CLOAK', .05, .12, 'red')], 'truck_left')), ('horse', lambda d, F: Arch('capture', d, 'J. E. LENEPVEU, WIKIMEDIA COMMONS', (1.03, 1.2), (.5, .4), [Tg(F('cloak') - .2, 'THE CAPTURE OF JOAN', .023, .16)], 'PAINTING, 1880s'))],
 'L040': [(0, FA('L040', L, [('Captured', 1, 'CAPTURED', 'at a French town', Y), ('gate', 1, 'THE GATE', 'shut behind her', RED)], 'red', prop=gate, pev=(('shut', 'gate', 'door'),), size=96))],
 'L041': [(0, lambda d, F: Still('098', d, 'dolly_in', [Tg(F('now'), 'HER NEW OWNER', .05, .12, 'orange')], (.6, .3))), ('Burgundian', lambda d, F: person_card(d, 'jean', F('John'), 'A BURGUNDIAN LORD', 'John of ', 'Luxembourg', [(F('Luxembourg') + .25, 'JOAN IS HIS PRISONER')], SW, 1, cy=.12))],
 'L042': [(0, lambda d, F: Still('077', d, 'dolly_in', [Tg(F('escape'), 'ESCAPE ATTEMPT', .05, .12)], (.6, .4))), (('a', 2), Xdrop)],
 'L043': [(0, lambda d, F: Still('041', d, 'punch', [bigk(F('survived'), 'She ', 'survived.', .16)], (.4, .7), 'thud'))],
 'L044': [(0, lambda d, F: Still('200', d, 'dolly_in', [Tg(F('captured'), 'A CAPTURED COMMANDER', .05, .12)], (.4, .5))), ('be', Xransom)],
 'L045': [(0, lambda d, F: Still('008', d, 'truck_right', [Tg(F('expected'), 'WAITING FOR THE MONEY', .05, .12)])), ('The', Xbuyer)],
 'L046': [(0, lambda d, F: Still('136', d, 'dolly_in', [bigk(F('never'), 'He never ', 'paid.', .86, 170)], (.6, .4), 'whoosh_soft'))],
 'L047': [(0, lambda d, F: Mv('006', d, .4, 1., [Tg(F('English'), 'ENGLISH MONEY', .05, .12)], sfx='coins')), ('ten', Xlivres)],
 'L048': [(0, lambda d, F: Still('004', d, 'truck_left', [Tg(F('want'), 'THE ENGLISH PLAN', .05, .86, 'red')])), (('They', 2), lambda d, F: Still('066', d, 'punch', [St(F('condemned'), 'CONDEMNED', .24, .8)], (.5, .5)))],
 'L049': [(0, Xlogic), ('crown', lambda d, F: Still('002', d, 'dolly_in', [bigk(F("Charles's"), 'His crown would be ', 'cursed', .90)]))],
 'L050': [(0, Xaim), ('It', FA('L050', RT, [('attack', 1, 'AN ATTACK ON', 'his crown.', RED)], 'red', prop=target, pev=(('attack', 'target', 'hit'),), punch=('crown',)))],
 'L051': [(0, FA('L051', L, [('history', 1, 'NEW TO YOU?', 'subscribe', Y), ("There's", 1, 'THERE IS A LOT MORE', 'they left out.', Y)], prop=subbtn, pev=(('subscribe', 'sub', 'pop'),)))],
 'L052': [(0, lambda d, F: Mv('065', d, .3, 1., [Tg(F('Pierre'), 'PIERRE CAUCHON · THE JUDGE', .04, .88, 'red')], 'dolly_in', (.5, .35))), (('a', 1), lambda d, F: Arch('cauchon', d, 'BNF LATIN 5969, PUBLIC DOMAIN', (1.0, 1.08), (.45, .42), [R(F('bishop'), .505, .33, .06, .15, 'red', 'CAUCHON', (1, -1)), R(F('English') - .1, .637, .53, .05, .13, 'yellow', 'JOAN', (-1, 1))], 'MEDIEVAL MANUSCRIPT'))],
 'L053': [(0, Xchairs)],
 'L054': [(0, lambda d, F: Still('001', d, 'truck_right', [Tg(F('record'), 'THE TRIAL RECORD', .05, .12)])), ('we', lambda d, F: Doc(d, 'dicta', [(0, .27, .5, .54), (max(.8, F('close') - .3), .80, .5, .54), (d, .80, .5, .52)], [(max(.6, F('close') - .6), .745, .28, .99, .9)], [(.1, 'Joan of Arc, ', 'called the Maid'), (F('close'), 'Close to ', 'her own words')], 'A REAL MANUSCRIPT', src=SW))],
 'L055': [(0, lambda d, F: Still('074', d, 'dolly_in', [Ar(F('lawyer') - .1, (.80, .24), (.63, .50), 'yellow', 'NO LAWYER')])), ('The', Xadvise), (('and', 1), lambda d, F: statement(d, 'She turned them ', 'down.', '', .1, UP + '074.jpg', 180))],
 'L056': [(0, lambda d, F: Still('022', d, 'truck_right', [Tg(F('charges'), 'EARLY CHARGES', .05, .12)])), ('her', lambda d, F: Mv('062', d, .3, 1., [Tg(F('sorcery'), 'SORCERY', .05, .12, 'red')], 'dolly_in', (.6, .4))), ('By', Xcharges)],
 'L057': [(0, lambda d, F: Still('021', d, 'crane_down', [bigk(F("men's"), "Men's ", 'clothes', .90)]))],
 'L058': [(0, FA('L058', RT, [('charge', 1, 'THE CHARGE THAT', 'killed her', RED), ('about', 1, 'WAS ABOUT', 'her clothes.', Y)], 'red', prop=clothes, pev=(('about', 'tunic', 'paper_pin'),)))],
 'L059': [(0, lambda d, F: Still('060', d, 'dolly_in', [Tg(F('fire'), 'THREATENED WITH THE FIRE', .05, .12, 'red')])), ('signed', Xsign)],
 'L060': [(0, lambda d, F: Still('072', d, 'dolly_in', [So('DAYS LATER', "Back in men's ", 'clothes', .3)]))],
 'L061': [(0, lambda d, F: Mv('058', d, .3, .9, [Tg(F('English'), 'ENGLISH GUARDS', .05, .12, 'red'), bigk(F('day'), 'On guard ', 'day and night', .90)]))],
 'L062': [(0, Vq('070', 'truck_left', [('\u201cIt is more ', 'lawful and suitable', ''), ('for me to wear ', 'man\u2019s dress,', ''), ('being ', 'with men,', ''), ('than to have a ', 'woman\u2019s dress.', '\u201d')], 'JOAN · TRIAL RECORD, TRANSLATION', (.7, .4)))],
 'L063': [(0, lambda d, F: Still('214', d, 'dolly_in', [St(F('relapsed'), 'RELAPSED HERETIC', .57, .17)])), (('The', 1), lambda d, F: statement(d, 'The sentence: ', 'death.', 'ROUEN · MAY 1431', .05, UP + '214.jpg', 190, 'braam', .22))],
 'L064': [(0, lambda d, F: Mv('042', d, .3, 1., [So('30 MAY 1431', 'Rouen, ', 'the last morning', .3)], 'truck_right')), ('the', lambda d, F: Mv('056', d, .4, 1., [Tg(F('Old'), 'THE OLD MARKET', .05, .12)]))],
 'L065': [(0, lambda d, F: Arch('vig10', d, 'VIGILES DE CHARLES VII, BNF, PUBLIC DOMAIN', (1.02, 1.12), (.35, .4), [], 'MEDIEVAL MANUSCRIPT')), ('An', lambda d, F: Mv('055', d, .4, .9, [Tg(F('Englishman'), 'AN ENGLISHMAN IN THE CROWD', .05, .12)])), (('a', 4), lambda d, F: Still('068', d, 'dolly_in', [], (.5, .5)))],
 'L066': [(0, Xtimeline('HER WHOLE LIFE', [(.05, '13', 'HEARS VOICES', WH), (.55, '17', 'LEADS AN ARMY', WH), ('nineteen', '19', 'BURNED IN ROUEN', RED)], UP + '052.jpg', .42))],
 'L067': [(0, lambda d, F: Mv('051', d, .3, 1., [Dark(9, .5)], 'crane_up')), ('thrown', lambda d, F: Still('048', d, 'truck_left', [Tg(F('Seine'), 'THE SEINE · ROUEN', .05, .12)]))],
 'L068': [(0, FA('L068', L, [('king', 1, 'THE KING SHE CROWNED', 'did nothing.', RED)], 'cold', prop=noes, pev=(('ransom', 'no1', 'thud'), ('rescue', 'no2', 'thud'), ('word', 'no3', 'thud'))))],
 'L069': [(0, Xwall(-1))],
 'L070': [(0, Xwall(0)), (('and', 1), lambda d, F: Still('079', d, 'dolly_in', [Tg(F('never'), 'MAYBE NOT ON PURPOSE', .05, .12)]))],
 'L071': [(0, Xwall(1))], 'L072': [(0, Xwall(2))], 'L073': [(0, Xwall(3))],
 'L074': [(0, lambda d, F: Mv('210', d, .3, 1., [So('ROUEN · 1449', 'He takes the ', 'city back', .4)])), (('the', 1), lambda d, F: Still('052', d, 'dolly_in', [Tg(max(.1, F('condemned') - .3), 'ROUEN CONDEMNED HER', .05, .12)], (.5, .35)))],
 'L075': [(0, Xtimeline('NINETEEN YEARS LATER', [('Nineteen', '1431', 'HER DEATH', WH), ('Charles', '1450', 'CASE REOPENED', Y)], UP + '208.jpg')), (('her', 2), lambda d, F: Still('208', d, 'dolly_in', [Tg(.3, 'HER MOTHER DEMANDS JUSTICE', .05, .12)])), ('1456', lambda d, F: Arch('romee', d, SW, (1.0, 1.12), (.55, .34), [Tg(.3, 'THE 1456 RETRIAL', .023, .16)], 'MEDIEVAL MANUSCRIPT')), (('her', 3), lambda d, F: Still('206', d, 'punch', [St(F('null') if d > 1.5 else .5, 'NULL AND VOID', .5, .87)], (.5, .4)))],
 'L076': [(0, Xgold), (('clearing', 2), lambda d, F: Still('204', d, 'dolly_in', [bigk(F('crown'), 'Clearing ', 'his crown', .90)], (.6, .4)))],
 'L077': [(0, FA('L077', RT, [("didn't", 1, "HE DIDN'T SAVE", 'her life.', RED)])), ('But', lambda d, F: Mv('212', d, .4, 1., [bigk(F('save'), 'He saved ', 'his crown.', .88)]))],
 'L078': [(0, FA('L078', L, [('verdict', 1, 'SO, THE', 'verdict.', Y)], 'red', size=150))],
 'L079': [(0, Xindex), ('King', Xscore)],
 'L080': [(0, FA('L080', L, [('cowardice', 1, 'TELL ME IN THE COMMENTS', 'which one?', Y)], prop=poll, pev=(('cowardice', 'btn', 'pop'), ('cold', 'btn', 'pop')), size=100))],
 'L081': [(0, FA('L081', RT, [('Next', 1, 'NEXT CASE', 'Penkovsky', Y)], prop=penk, pev=(('Soviet', 'photo', 'paper_pin'),), size=110)), ('helped', lambda d, F: Mv('202', d, .3, 1., [Tg(F('Cuban'), 'THE CUBAN MISSILE CRISIS', .05, .12, 'red')]))],
}
