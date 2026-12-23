# scene list for plan46 (exec'd inside it). SC[line] = [(cut word or 0, maker(duration, F))]; F('word') = time of that word inside the shot
POSTGAP = {'L001': .30, 'L031': .35, 'L034': .3, 'L041': .3, 'L059': .35, 'L064': .5, 'L077': .55, 'L006': .3, 'L070': .3}
L, RT = -330, 300                                                                 # presenter shift: L = he sits left, text on the right
def FA(lid, sh, caps, tint='warm', prop=None, pev=(), punch=(), size=104):
    """face shot: caps = [(word, n, small, big, colour)], the newest one replaces the last"""
    x = 1530 if sh < 0 else 450
    def mk(d, F):
        cs = [(F(w, n), s, b, c) for w, n, s, b, c in caps]
        def el(fr, t):
            cur = [c for c in cs if t >= c[0]]
            if prop: prop(fr, t, F, x)
            if cur: cap(fr, t, cur[-1][0], cur[-1][1], cur[-1][2], x, 215, cur[-1][3], size)
        ev = [(c[0], 'face_caption', 'tick_big') for c in cs] + [(F(*(w if isinstance(w, tuple) else (w,))), n, s) for w, n, s in pev]
        return Face(lid, d, sh, el, ev, tint, 0., [F(*(p if isinstance(p, tuple) else (p,))) for p in punch])
    return mk
def ncards(fr, t, F, x):                                                           # L016: Soviet spy / Nazi card
    put(fr, photo('sorge40', 250, 300, .2, cap='SOVIET SPY'), x - 40, 590, ramp(t, F('spy'), .3), -5); put(fr, ncard(), x + 130, 945, ramp(t, F('Nazi'), .3), 5, .66)
def ears(fr, t, F, x):
    for i, (w, s, c) in enumerate((('both', 'GERMANY', (190, 196, 205)), ('Stalin', 'JAPAN', CY))):
        u = ramp(t, F(w) + .1, .3); y = 560 + i * 150
        if u > 0:
            cv2.rectangle(fr, (x - 250, y - 50), (x + 250, y + 50), (26, 20, 16), -1); cv2.rectangle(fr, (x - 250, y - 50), (x - 238, y + 50), c[::-1], -1); mono(fr, s, x - 200, y + 14, 44, WH, u, 'l', 4)
            for k in range(7): h = 8 + 26 * abs(math.sin(t * 9 + k * 1.3 + i)); cv2.line(fr, (x + 130 + k * 15, int(y - h)), (x + 130 + k * 15, int(y + h)), c[::-1], 6, cv2.LINE_AA)
def subbtn(fr, t, F, x):
    u = ramp(t, F('subscribe'), .35)
    if u > 0: k = eback(u) * (1 - .08 * math.exp(-((t - F('subscribe') - .7) / .08) ** 2)); w, h = int(250 * k), int(48 * k); cv2.rectangle(fr, (x - w, 494 - h), (x + w, 494 + h), (45, 40, 225), -1, cv2.LINE_AA); mono(fr, 'SUBSCRIBE', x, 510, 44, WH, u, 'c', 6)
def domino(fr, t, F, x):
    for i in range(5): u = ramp(t, F('fall', 1, -.45) + i * .12, .35); person(fr, x - 280 + i * 140 + 50 * eout(u), 700 + 34 * eout(u), 170, lerp3((235, 235, 235), RED, eout(u)))
def lerp3(a, b, u): return tuple(int(lerp(p, q, u)) for p, q in zip(a, b))
def cal2(fr, t, F, x):
    put(fr, calpage('18', 'OCT', '1941'), x - 190, 720, ramp(t, F('Seven'), .3), -4, .78); put(fr, calpage('7', 'DEC', '1941'), x + 190, 720, ramp(t, F('Pearl'), .3), 4, .78)
def blankc(fr, t, F, x): put(fr, silcard(300, 360, 'NAME: ------'), x, 720, ramp(t, F('betrayal'), .3), 3)
def phone(fr, t, F, x):
    u = ramp(t, .15, .3)
    if u > 0: put(fr, slip(620, 230, ('NO REPLY.',), 'MOSCOW TO TOKYO'), x, 700, u, -3)
def ringp(fr, t, F, x):
    u = ramp(t, F('woman'), .4)
    if u > 0: c = (x, 730); [cv2.ellipse(fr, c, (int(120 * eback(u)), int(130 * eback(u))), 0, 0, 360, q, w, cv2.LINE_AA) for q, w in (((20, 60, 96), 34), ((60, 160, 226), 24), ((170, 226, 255), 5))]
def poll(fr, t, F, x):
    for i, (w, s, c) in enumerate((('cold', 'COLD', CY), ('just', 'JUST BUSINESS', Y))):
        u = ramp(t, F(w), .3); y = 600 + i * 150
        if u > 0: cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), (24, 18, 14), -1); cv2.rectangle(fr, (x - 290, y - 56), (x + 290, y + 56), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, y + 17, 50, c, u, 'c', 5)
# ---- explainer bodies
def X170(d, F):
    t1 = F('170')
    def fn(fr, t):
        CT.kicker(fr, 'THE WARNING, IN NUMBERS', W / 2, 150, t, 0)
        n = int(round(170 * eout(ramp(t, t1 - .35, .9)))); im, p, b, a = CT.word(f'~{n}', 'inter', 330, WH); CT.over(fr, im, W / 2 - a / 2 - p, 560 - b, 1); text(fr, [('German ', 'serif', WH), ('divisions', 'key', Y, (Y, 24, 3))], 100, W / 2, 690, t, t1)
        k = int(170 * eout(ramp(t, t1 - .35, 1.1)))
        for i in range(k): x = 210 + (i % 57) * 26.6; y = 800 + (i // 57) * 56; cv2.rectangle(fr, (int(x), y), (int(x) + 19, y + 34), RED[::-1], -1)
    return Ex(d, fn, [(max(0, t1 - .35), 'counter', 'counter', .9), (t1 + .55, 'counter_land', 'boom')])
def Xname(d, F):
    t1 = F('Richard')
    def fn(fr, t):
        put(fr, photo('sorge40', 560, 700, .15, src='SOURCE: BUNDESARCHIV, CC BY-SA 3.0 DE'), 560, 540, ramp(t, 0, .3), -3, 1 + .02 * t)
        CT.kicker(fr, "STALIN'S MAN IN TOKYO", 1330, 330, t, .1); text(fr, [('Richard', 'serif', WH)], 190, 960, 600, t, t1, 'l'); text(fr, [('Sorge', 'key', Y, (Y, 34, 5))], 250, 960, 830, t, F('Sorge'), 'l')
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (t1, 'name', 'boom'), (F('Sorge'), 'name2', 'braam')], 'room')
def Xsneer(d, F):
    t1 = F('sneers')
    def fn(fr, t):
        yy = math.exp(-max(0, t - t1) * 5) if t > t1 else 0; put(fr, photo('stalin42', 640, 800, .2, src='SOURCE: WIKIMEDIA COMMONS, PUBLIC DOMAIN'), 560, 545, ramp(t, 0, .25), -3, 1 + .035 * t + .05 * yy); text(fr, [('Stalin', 'serif', WH)], 190, 1010, 500, t, 0., 'l'); text(fr, [('sneers.', 'key', RED, (RED, 34, 5))], 250, 1010, 740, t, t1, 'l')
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (t1, 'keyword', 'boom')], 'room')
def Xquote(d, F):
    t1 = F('most')
    def fn(fr, t):
        im, p, b, a = CT.word('\u201c', 'key', 270, Y); CT.over(fr, im, W / 2 - a / 2 - p, 130, eout(ramp(t, 0, .3))); text(fr, [('the most ', 'serif', WH), ('formidable', 'key', Y, (Y, 24, 4))], 150, W / 2, 560, t, t1); text(fr, [('spy in history', 'serif', WH)], 150, W / 2, 730, t, F('spy')); CT.kicker(fr, 'ATTRIBUTED TO IAN FLEMING', W / 2, 850, t, .1)
    return Ex(d, fn, [(0, 'quote', 'whoosh_soft'), (t1, 'keyword', 'hit'), (F('spy'), 'line2', 'tick_big')], UP + '068.jpg', .22)
def Xladder(d, F):
    t1, t2 = F('became'), F('ambassador')
    def fn(fr, t):
        CT.kicker(fr, 'THE RISE OF EUGEN OTT', 640, 90, t, 0); st = [('MILITARY OBSERVER', 0.05, 0), ('ATTACHÉ', t1, 1), ('AMBASSADOR · 1938', t2, 2)]
        for s, t0, i in st:
            u = eout(ramp(t, t0, .3)); x0, y0 = 300 + i * 440, 820 - i * 150
            if u > 0: cv2.rectangle(fr, (x0, int(y0 + 150 * (1 - u))), (x0 + 440, 960), ((46, 38, 32), (62, 52, 44), (30, 150, 190))[i], -1); cv2.rectangle(fr, (x0, int(y0 + 150 * (1 - u))), (x0 + 440, 960), (150, 150, 155), 2); mono(fr, s, x0 + 220, y0 + 70, 34 if i < 2 else 36, WH, u, 'c', 1)
        k = eout(ramp(t, t1, .4)) + eout(ramp(t, t2, .4)); put(fr, photo('ott', 210, 250, .1), 520 + 440 * k, 640 - 150 * k - 40 * abs(math.sin(math.pi * (k % 1))), ramp(t, .05, .3), 2)
    return Ex(d, fn, [(.05, 'step1', 'paper_pin'), (t1, 'step2', 'thud'), (t2, 'step3', 'hit')])
def Xflow(d, F):
    N = [('GERMAN EMBASSY', 330, 'secret cables', (190, 196, 205), 0.), ('SORGE', 960, 'reads and copies', Y, .3), ('MOSCOW', 1590, 'gets everything', RED, .75)]
    def fn(fr, t):
        CT.kicker(fr, 'ONE DESK. EVERY SECRET.', W / 2, 130, t, 0)
        for a, b, t0 in ((570, 720, .45), (1200, 1350, .95)):
            u = eout(ramp(t, t0, .35))
            if u > 0: cv2.arrowedLine(fr, (a, 520), (int(a + (b - a) * u), 520), RED[::-1], 9, cv2.LINE_AA, tipLength=.25); v = ((t - t0) * .9) % 1; put(fr, slip(260, 130, ('SECRET',), 'CABLE'), lerp(a - 60, b + 60, v), 460, 1, -4, .55)
        for s, x, q, c, t0 in N:
            u = eout(ramp(t, t0, .3))
            if u > 0: cv2.rectangle(fr, (x - 240, 380), (x + 240, 660), (28, 21, 17), -1); cv2.rectangle(fr, (x - 240, 380), (x + 240, 660), c[::-1], 5, cv2.LINE_AA); mono(fr, s, x, 500, 48 if len(s) < 9 else 42, WH, u, 'c', 3); text(fr, [(q, 'serif_i', c)], 58, x, 590, t, t0 + .1)
    return Ex(d, fn, [(0, 'node1', 'hit'), (.3, 'node2', 'hit'), (.45, 'arrow1', 'whoosh_soft'), (.75, 'node3', 'hit'), (.95, 'arrow2', 'whoosh_soft')])
def Xcircle(d, F):
    t1 = F('friends'); t2 = F('prime')
    def fn(fr, t):
        P0, P1, P2 = (330, 540), (900, 540), (1480, 540); thread(fr, P0, P1, ramp(t, .0, .4), RED, 6); thread(fr, P1, P2, ramp(t, t1, .4), RED, 6)
        cv2.circle(fr, P2, int(300 * eback(ramp(t, t2, .4))), (40, 32, 26), -1, cv2.LINE_AA); cv2.circle(fr, P2, int(300 * eback(ramp(t, t2, .4))), Y[::-1], 5, cv2.LINE_AA)
        if t > t2:
            for i in range(6): a = i * math.pi / 3 + t * .15; person(fr, P2[0] + 200 * math.cos(a), P2[1] + 200 * math.sin(a), 110, (170, 176, 186))
            person(fr, P2[0], P2[1] - 10, 170, Y); mono(fr, 'PRIME MINISTER', P2[0], P2[1] + 82, 30, WH, 1, 'c', 1)
        put(fr, photo('sorge40', 270, 330, .15, cap='SORGE'), *P0, 1, -3); put(fr, photo('ozaki', 270, 330, .1, cap='OZAKI'), *P1, 1, 3); CT.kicker(fr, "INSIDE JAPAN'S GOVERNMENT", W / 2, 90, t, .1)
    return Ex(d, fn, [(0, 'string', 'string'), (t1, 'string', 'string'), (t2, 'circle', 'hit')])
def Xrace(d, F):
    t1 = F('police'); end = F('found', 1, .3)
    def fn(fr, t):
        CT.kicker(fr, 'THE RACE FOR HIS POCKET', W / 2, 140, t, 0); cv2.rectangle(fr, (1560, 270), (1740, 850), (60, 52, 46), -1); mono(fr, 'HOSPITAL', 1650, 250, 40, WH, 1, 'c', 3); cv2.rectangle(fr, (1625, 480), (1675, 640), (60, 50, 220), -1); cv2.rectangle(fr, (1570, 535), (1730, 585), (60, 50, 220), -1)
        for y, s, c, v, t0 in ((400, 'HIS RING', Y, eout(ramp(t, 0., 1.3)), 0.), (720, 'THE POLICE', CY, .72 * ease(ramp(t, max(0, t1 - .9), 1.8)), max(0, t1 - .9))):
            cv2.line(fr, (200, y + 80), (1540, y + 80), (80, 74, 68), 4); x = lerp(260, 1480, v); cv2.line(fr, (200, y + 80), (int(x), y + 80), c[::-1], 10, cv2.LINE_AA); person(fr, x, y + 4 * math.sin(t * 22) * (v < .99), 140, c); mono(fr, s, 200, y + 145, 46, c, eout(ramp(t, t0, .3)), 'l', 4)
        if t > 1.25: put(fr, slip(300, 170, ('NOTES',), 'SECRET'), 1290, 330, ramp(t, 1.25, .25), 6, .9)
    return Ex(d, fn, [(0., 'runner', 'steps', 1.2), (1.25, 'notes_saved', 'hit'), (t1, 'police', 'steps', 1.)])
def Xtimeline(ttl, items, bg='grid'):
    def mk(d, F):
        it = [(F(*(w if isinstance(w, tuple) else (w,))), a, b, c) for w, a, b, c in items]; n = len(it); X0 = [lerp(330, W - 330, i / max(1, n - 1)) for i in range(n)]
        def fn(fr, t):
            CT.kicker(fr, ttl, W / 2, 160, t, 0); u = 0
            for i in range(n - 1): u += eout(ramp(t, it[i + 1][0] - .35, .4)) / (n - 1)
            cv2.line(fr, (330, 640), (W - 330, 640), (70, 64, 60), 6, cv2.LINE_AA); cv2.line(fr, (330, 640), (int(lerp(330, W - 330, u)), 640), Y[::-1], 8, cv2.LINE_AA)
            for (t0, a, b, c), x in zip(it, X0):
                k = ramp(t, t0, .3)
                if k > 0: cv2.circle(fr, (int(x), 640), int(24 * eback(k)), c[::-1], -1, cv2.LINE_AA); text(fr, [(a, 'inter', c)], 120 if n < 4 else 80, x, 560, t, t0); mono(fr, b, x, 750, 42 if n < 4 else 32, WH, k, 'c', 3)
        return Ex(d, fn, [(q[0], 'mark:' + q[1], 'hit') for q in it], bg, .22)
    return mk
def Xwarn(d, F):
    t0 = (F('sent'), F('warning'), F('warning', 2)); tp = F('Sorge') - 1.
    def fn(fr, t):
        CT.kicker(fr, 'SPRING 1941 · TOKYO TO MOSCOW', W / 2, 100, t, 0); put(fr, photo('sorge_r', 400, 500, .25, cap='RICHARD SORGE'), 300, 600, ramp(t, tp, .3), -4)
        for i in range(3): put(fr, slip(560, 330, ('GERMANY WILL', 'ATTACK THE', 'SOVIET UNION'), f'WARNING {i + 1}'), 860 + i * 350, 590 + (i % 2) * 40, ramp(t, t0[i], .28), (-6, 3, 6)[i], .92)
    return Ex(d, fn, [(q, 'telegram', 'stamp') for q in t0] + [(max(0., tp), 'photo', 'paper_pin')], 'room')
def Xtrue(d, F):
    def fn(fr, t): put(fr, photo('telegram', 520, 700, .3), 620, 550, 1, -4, 1.02); stamp(fr, t, F('right'), 'HE WAS RIGHT', .66, .5, 'yellow', -8)
    return Ex(d, fn, [(0, 'paper', 'paper_pin'), (F('right'), 'stamp', 'braam')], 'room')
def X3m(d, F):
    t1 = F('three')
    def fn(fr, t):
        CT.kicker(fr, '22 JUNE 1941', W / 2, 200, t, 0); n = int(3000000 * eout(ramp(t, t1, 1.0))); im, p, b, a = CT.word(f'{n:,}+', 'inter', 270, WH); CT.over(fr, im, W / 2 - a / 2 - p, 620 - b, 1); text(fr, [('German ', 'serif', WH), ('soldiers', 'key', Y, (Y, 24, 3))], 110, W / 2, 790, t, F('German'))
    return Ex(d, fn, [(t1, 'counter', 'counter', 1.), (t1 + 1., 'land', 'boom')], UP + '051.jpg', .30)
def X3c(d, F):
    it = [('15', 'DIVISIONS', 0.05), ('1,700', 'TANKS', .25), ('1,500', 'AIRCRAFT', .5)]
    def fn(fr, t):
        CT.kicker(fr, 'MOVED WEST · AUTUMN 1941', W / 2, 170, t, 0)
        for i, (n, s, t0) in enumerate(it):
            v = int(n.replace(',', '')); u = ramp(t, t0, .35); x = 360 + i * 600
            if u > 0: im, p, b, a = CT.word(f'{int(v * eout(u)):,}', 'inter', 165, (WH, Y, CY)[i]); CT.over(fr, im, x - a / 2 - p, 600 - b, min(1, u * 3)); mono(fr, s, x, 700, 54, WH, eout(u), 'c', 5)
        mono(fr, 'HISTORIANS\u2019 ESTIMATE', W / 2, 900, 30, GR, eout(ramp(t, .4, .4)))
    return Ex(d, fn, [(q[2], 'counter:' + q[1], 'counter', .35) for q in it] + [(q[2] + .35, 'land', 'hit') for q in it], UP + '045.jpg', .25)
def Xdebate(d, F):
    t2 = F('Sorge'); t3 = F('exaggerated')
    def fn(fr, t):
        CT.kicker(fr, 'WHAT HISTORIANS SAY', W / 2, 130, t, 0); a = math.radians(6 * (eout(ramp(t, 0, .6)) - 2 * ease(ramp(t, t3 - .2, .6))) + .8 * math.sin(t * 2)); c = (960, 420); dx, dy = 560 * math.cos(a), 560 * math.sin(a); L_, R_ = (int(c[0] - dx), int(c[1] + dy)), (int(c[0] + dx), int(c[1] - dy))
        cv2.line(fr, (960, 420), (960, 880), (150, 150, 155), 12, cv2.LINE_AA); cv2.line(fr, L_, R_, (190, 190, 195), 12, cv2.LINE_AA); cv2.circle(fr, c, 22, Y[::-1], -1, cv2.LINE_AA)
        for (x, y), s1, s2, col, t0 in ((L_, 'HE HELPED SAVE', 'MOSCOW', GN, 0.), (R_, 'HIS ROLE IS', 'EXAGGERATED', OR, t2)):
            u = eout(ramp(t, t0, .3))
            if u > 0: [cv2.line(fr, (x, y), (x + q, y + 150), (150, 150, 155), 3, cv2.LINE_AA) for q in (-200, 200)]; cv2.rectangle(fr, (x - 270, y + 150), (x + 270, y + 330), (28, 21, 17), -1); cv2.rectangle(fr, (x - 270, y + 150), (x + 270, y + 330), col[::-1], 4, cv2.LINE_AA); mono(fr, s1, x, y + 220, 38, WH, u, 'c', 2); mono(fr, s2, x, y + 288, 48, col, u, 'c', 3)
    return Ex(d, fn, [(0, 'scale', 'hit'), (t2, 'scale2', 'hit'), (t3, 'tilt', 'whoosh_soft')])
def Xtwice(d, F):
    a, b = F('once'), F('once', 2)
    def fn(fr, t):
        CT.kicker(fr, 'TWO WARNINGS TO MOSCOW', W / 2, 90, t, 0)
        put(fr, photo('sorge_r', 400, 500, .25, cap='RICHARD SORGE'), W / 2, 500, ramp(t, .05, .3), 2)
        put(fr, slip(590, 340, ('GERMANY WILL ATTACK', 'JUNE 1941'), 'WHAT WAS COMING'), 410, 500, ramp(t, a, .3), -3); put(fr, slip(590, 340, ('JAPAN WILL NOT', 'ATTACK FROM THE EAST'), "WHAT WASN'T"), 1510, 500, ramp(t, b, .3), 3); stamp(fr, t, F('coming') + .1, 'TRUE', .2, .75, 'yellow', -6); stamp(fr, t, F("wasn't") + .15, 'TRUE', .8, .75, 'yellow', 6)
    return Ex(d, fn, [(.05, 'photo', 'paper_pin'), (a, 'slip1', 'paper_pin'), (F('coming') + .1, 'stamp', 'stamp'), (b, 'slip2', 'paper_pin'), (F("wasn't") + .15, 'stamp', 'stamp')], 'room')
def Xpocket(d, F):
    def fn(fr, t):
        CT.kicker(fr, 'IN HIS POCKET', W / 2, 110, t, -1); put(fr, slip(620, 380, ('. . .  . . . .  . .', '. . . .  . .  . . .', '. .  . . . . .'), 'SECRET NOTES'), W / 2, 500, ramp(t, 0, .25), -5 + 2 * t, 1.15)
        text(fr, [('Notes ', 'serif', WH), ('from Ozaki', 'key', Y, (Y, 24, 3))], 100, W / 2, 920, t, .55)
    return Ex(d, fn, [(0, 'notes', 'paper_pin'), (.55, 'caption', 'type_short'), (.9, 'dread', 'subdrop')], UP + '014.jpg', .35)
def Xnorec(d, F):
    def fn(fr, t):
        CT.kicker(fr, 'IN HIS FILE', W / 2, 110, t, -1)
        for i in range(3): put(fr, envelope(i + 1), 420 + i * 540, 480, ramp(t, i * .12, .25), (-4, 2, 5)[i], 1.15, .35); mono(fr, 'NOT FOUND', 420 + i * 540, 760, 54, RED, eout(ramp(t, .35 + i * .2, .2)), 'c', 4)
    return Ex(d, fn, [(i * .12, 'env', 'paper_pin') for i in range(3)] + [(.35 + i * .2, 'miss', 'tick_big') for i in range(3)], UP + '036.jpg', .3)
def Xthread(d, F):
    t1 = F('pulling')
    def fn(fr, t): CT.kicker(fr, 'THE RING · TOKYO', W / 2, 60, t, 0); ring_board(fr, t, 0., (), ('MIYAGI', t1))
    return Ex(d, fn, [(.12 * i, 'card', 'paper_pin') for i in range(5)] + [(t1, 'thread_pull', 'string'), (t1 + .1, 'tension', 'heartbeat')], 'room')
def Xozaki(d, F):
    t1 = F('taken')
    def fn(fr, t): put(fr, photo('ozaki2', 560, 640, .1, cap='HOTSUMI OZAKI', src='SOURCE: WIKIMEDIA COMMONS, PUBLIC DOMAIN'), W / 2, 530, ramp(t, 0, .25), -2, 1.02 + .02 * t); fr *= 1 - np.array([.35, .35, 0], np.float32) * eout(ramp(t, t1, .2)); stamp(fr, t, t1, 'TAKEN', .79, .5, 'red', -8)
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (t1, 'stamp', 'stamp')], 'room')
def X35(d, F):
    t1 = F('police'); dn = F('thirty-five') + .1 - t1
    def fn(fr, t):
        CT.kicker(fr, 'THE ROUND-UP', W / 2, 90, t, 0); n = 35 * ramp(t, t1, dn)
        for i in range(35):
            x, y = 250 + (i % 12) * 86, 330 + (i // 12) * 200; person(fr, x, y, 130, RED if i < n else (74, 78, 88))
        if n >= 1: im, p, b, a = CT.word(f'~{int(round(n))}', 'inter', 300, WH); CT.over(fr, im, 1530 - a / 2 - p, 560 - b, 1)
        text(fr, [('people ', 'serif', WH), ('arrested', 'key', Y, (Y, 20, 3))], 84, 1530, 690, t, F('arrested'))
    return Ex(d, fn, [(t1, 'counter', 'counter', dn), (t1 + dn, 'cell_door', 'thud')])
def Xoffer(d, F):
    t1 = F('no') if False else F('same')
    def fn(fr, t):
        CT.kicker(fr, "MOSCOW'S ANSWERS", W / 2, 110, t, 0)
        for i in range(3):
            v = ramp(t, .1 + i * .3, .3); x = 420 + i * 540; put(fr, envelope(i + 1), x, 520, v, (-4, 2, 5)[i], 1.15, how='left'); stamp(fr, t, t1 + i * .16 - .1, 'UNKNOWN', x / W, .74, 'red', -10 + 6 * i)
    return Ex(d, fn, [(.1 + i * .3, 'envelope', 'paper_pin') for i in range(3)] + [(t1 + i * .16 - .1, 'stamp', 'stamp') for i in range(3)], 'room')
def Xgone(d, F):
    t1 = F('no')
    def fn(fr, t):
        u = ease(ramp(t, t1, 1.1)); put(fr, photo('sorge_r', 460, 580, .25, cap='RICHARD SORGE'), W / 2, 540, 1, 0, 1.05); 
        if u > 0: put(fr, photo('sorge_r', 460, 580, .25, cap='', blank=True) if False else photo('sorge_r', 460, 580, .25, cap=' ', blank=True), W / 2, 540, 1, 0, 1.05, u)
        text(fr, [('No longer ', 'serif', WH), ('existed.', 'key', Y, (Y, 24, 3))], 110, W / 2, 1010, t, F('existed')) if t > F('existed') else None
    return Ex(d, fn, [(0, 'photo', 'paper_pin'), (t1, 'vanish', 'riser'), (F('existed'), 'gone', 'subdrop')], UP + '023.jpg', .4)
def Xcal(d, F):
    def fn(fr, t):
        put(fr, calpage('7', 'NOV', '1917'), 640, 520, ramp(t, 0, .3), -4, 1.25); put(fr, calpage('7', 'NOV', '1944'), 1280, 520, ramp(t, F('anniversary'), .3), 4, 1.25); mono(fr, 'RUSSIAN REVOLUTION', 640, 915, 42, WH, ramp(t, F('Russian'), .3), 'c', 3); mono(fr, "SORGE'S EXECUTION", 1280, 915, 42, Y, ramp(t, F('anniversary') + .2, .3), 'c', 3); text(fr, [('=', 'inter', RED)], 150, 960, 580, t, F('anniversary') + .3)
    return Ex(d, fn, [(0, 'page', 'paper_pin'), (F('anniversary'), 'page2', 'thud')], 'room')
def Xask(d, F):
    t1 = F('why')
    def fn(fr, t): ring_board(fr, t, -.4, ('SORGE',)); fr *= 1 - .8 * eout(ramp(t, t1 - .1, .35)); (put(fr, photo('sorge40', 330, 390, .2, cap='SORGE'), W / 2, 330, 1, -2, 1 + .03 * (t - t1)), text(fr, [('Why did Stalin let him ', 'serif', WH), ('hang?', 'key', Y, (Y, 30, 5))], 150, W / 2, 800, t, t1)) if t > t1 - .1 else None
    return Ex(d, fn, [(0, 'board', 'paper_pin'), (t1, 'question', 'braam')], 'room')
DOTS = [('1', 'SUSPECTED', 'a double agent'), ('2', 'BURNED', 'a caught spy is no use'), ('3', 'ONLY A SOURCE', 'never a man')]
def Xdots(k):
    def mk(d, F):
        t1 = (F('suspected') if k == 0 else F('caught') if k == 1 else F('source') if k == 2 else 0)
        def fn(fr, t):
            CT.kicker(fr, 'CONNECT THE DOTS', W / 2, 110, t, -1); X_ = (380, 960, 1540)
            for i in range(1, k + 1): thread(fr, (X_[i - 1], 430), (X_[i], 430), ramp(t, t1 - .35, .35) if i == k else 1, RED, 7, 0)
            for i in range(k + 1):
                u = ramp(t, t1, .35) if i == k else 1.; c = RED if i == k else Y
                if u > 0:
                    r = int(84 * eback(u)); cv2.circle(fr, (X_[i], 430), r + 14, tuple(int(v * .35) for v in c[::-1]), -1, cv2.LINE_AA); cv2.circle(fr, (X_[i], 430), r, c[::-1], -1, cv2.LINE_AA); im, p, b, a = CT.word(DOTS[i][0], 'inter', 100, (16, 14, 14)); CT.over(fr, im, X_[i] - a / 2 - p, 466 - b, u); mono(fr, DOTS[i][1], X_[i], 610, 46, WH, u, 'c', 2); text(fr, [(DOTS[i][2], 'serif_i', Y)], 54, X_[i], 700, t if i == k else 9, t1 if i == k else 0)
            if k < 2:
                for i in range(k + (t >= t1), 3): cv2.circle(fr, (X_[i], 430), 84, (70, 64, 60), 4, cv2.LINE_AA); mono(fr, '?', X_[i], 456, 80, GR)
        return Ex(d, fn, [(max(0, t1 - .35), 'string', 'string'), (t1, 'dot', 'braam' if k == 2 else 'hit')])
    return mk
def Xhero(d, F): return person_card(d, 'sorge40', 0.05, 'MOSCOW · 1964', 'Hero of the ', 'Soviet Union', [(F('Soviet'), 'TWENTY YEARS TOO LATE')], 'BUNDESARCHIV')
def Xindex(d, F):
    t1 = F('scores'); tn = F('twenty-seven'); th = F('highest'); B_ = [('TRUST BROKEN', 9, RED), ('DAMAGE', 10, RED), ('COLDNESS', 8, RED)]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX', W / 2, 60, t, 0); put(fr, photo('stalin37', 330, 420, .1, cap='STALIN', src='SOURCE: PUBLIC DOMAIN'), 270, 500, ramp(t, .1, .3), -2)
        for i, (s, v, c) in enumerate(B_):
            u = eout(ramp(t, t1 - .5 + i * .3, .5)); y = 280 + i * 130; mono(fr, s, 560, y, 40, WH, ramp(t, .2 + i * .15, .3), 'l', 2); cv2.rectangle(fr, (560, y + 22), (1160, y + 56), (44, 38, 34), -1); cv2.rectangle(fr, (560, y + 22), (int(560 + 60 * v * u), y + 56), c[::-1], -1); mono(fr, str(int(round(v * u))) if u > 0 else '', 1185, y + 54, 46, Y, u, 'l', 0)
        u = ramp(t, tn, .7)
        if u > 0: im, p, b, a = CT.word(str(int(round(27 * eout(u)))), 'inter', 330, Y); CT.over(fr, im, 1560 - a / 2 - p, 500 - b, 1); mono(fr, 'OUT OF 30', 1560, 580, 46, WH, eout(ramp(t, tn + .5, .3)), 'c', 5)
        for i, (s, v) in enumerate((('STALIN / SORGE', 27), ('ANA MONTES', 26), ('MARMONT', 25))):
            u = eout(ramp(t, th - .3 + i * .15, .35)); y = 690 + i * 100
            if u > 0: cv2.rectangle(fr, (560, y), (int(560 + 1160 * v / 30 * u), y + 76), (Y if i == 0 else (92, 98, 110))[::-1], -1); mono(fr, f'{i + 1}  {s}', 584, y + 52, 44, (18, 16, 14) if i == 0 else WH, u, 'l', 2); mono(fr, str(v), 560 + 1160 * v / 30 - 24, y + 53, 46, (18, 16, 14) if i == 0 else WH, u, 'r', 0)
    return Ex(d, fn, [(.1, 'photo', 'paper_pin')] + [(t1 - .5 + i * .3, 'bar', 'counter', .5) for i in range(3)] + [(tn, 'score', 'counter', .7), (tn + .7, 'score_land', 'boom')] + [(th - .3 + i * .15, 'rank', 'hit') for i in range(3)])
def Vq(n, mv, lines_, who, focus=(.5, .5)):
    """character voice: slow still + quote caption typed in time with the voice"""
    def mk(d, F):
        s = Still(n, d, mv, (), focus, 'radio_static', .8); k = [d * .93 * i / len(lines_) + .15 for i in range(len(lines_))]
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
        u = t - s.ld; n, a, kw, cur = s.x; fr = thump(s.px.frame(t), u) * (lerp(.72, 1., ease(t / max(s.ld, .1))) if u < 0 else .60 + .40 * math.exp(-u * 5)); sparks(fr, t, 20 + n, 60, (255, 170, 80) if cur in (2,) else (225, 215, 190), (.05, .10), .01, 2, .55)
        if 0 <= u < .30: fr = fr + 55 * (1 - u / .30) ** 2
        leak(fr, u / 1.6, (150, 95, 45))
        if u >= 0:  # the shade behind the words is wide and soft and grows in, never a dark box that pops on
            fr = fr * (1 - .52 * SHADE * ease(u / .45)); k = CT.panel; CT.panel = lambda *a, **q: None
            try: CT.chapter_title(fr, u, n, a, kw, CHN, cur, .06)
            finally: CT.panel = k
        else: bars(fr, 135 * eout(t / .5))
        return fr
def rain(fr, t, seed=3, n=130, a=.5):
    """falling rain in front of the picture: thin slanted streaks at two depths"""
    r = np.random.RandomState(seed); g = np.zeros((H // 2, W // 2), np.uint8)
    for x, y, v, q in r.rand(n, 4): l = 26 + 46 * v; yy = ((y + t * (1.5 + 1.1 * v)) % 1.15 - .1) * H / 2; xx = (x * 1.1 - .05) * W / 2 - yy * .06; cv2.line(g, (int(xx), int(yy)), (int(xx - l * .06), int(yy + l)), int(60 + 110 * v * q), 1, cv2.LINE_AA)
    fr += cv2.resize(g, (W, H))[..., None].astype(np.float32) * np.float32([1., .94, .86]) * a
class Title:
    """the name of the video over the strongest picture: hit, first line, second hit on WARNED STALIN, room for the music"""
    K = 1.25
    def __init__(s, d): s.dur = d; s.sh = Still('130', d, 'dolly_in', focus=(.5, .7), amt=.25); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = thump(fr, u, .05, 12); fr = np.array(fr, np.float32); rain(fr, t); g = np.clip((np.arange(H, dtype=np.float32) / H - .56) / .24, 0, 1)[:, None, None]; fr *= 1 - .86 * g * eout(ramp(t, .1, .5))
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (90, 120, 190), .8, .3); leak(fr, u / 2., (120, 26, 20), .1, .7); bars(fr, 70 * eout(t / .4))
        text(fr, [('The Spy Who', 'serif', WH)], 104, W / 2, 800, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Warned Stalin', 'key', Y, (Y, 30, 5))], int(184 * z), W / 2, 960, 9, 0)
        return fr
class Hero:
    """a breathing pause in the story: one strong picture, no words, light and particles that fit its mood"""
    MOOD = {'dread': ((230, 70, 50), 'c_hrev c_hheavy'), 'victory': ((255, 205, 120), 'c_hheavy boom1'), 'shock': ((120, 150, 255), 'c_hheavy c_hrev'), 'betrayal': ((90, 130, 220), 'c_hdeep'), 'grief': ((255, 150, 80), 'c_hrev'), 'justice': ((255, 200, 110), 'c_hdeep')}      # light sweep, hits
    MOVE = {'grief': 'dolly_in', 'justice': 'crane_up'}
    def __init__(s, n, d, mood): s.n, s.dur, s.mood = n, d, mood; s.sh = Still(n, d, s.MOVE.get(mood, 'dolly_in'), focus=(.4, .95) if mood == 'grief' else (.5, .5)); s.c = s.MOOD[mood]; s.ev = [(0., 'cine_hit:' + s.c[1], 'cine')]
    def frame(s, t):
        lk = s.c[0]; soft = s.mood in ('betrayal', 'grief', 'justice'); fr = np.array(thump(s.sh.frame(t), t, .025 if soft else .055, 4 if soft else 11), np.float32)
        if s.mood == 'dread': sparks(fr, t + 5, 31, 90, (150, 140, 134), (-.02, -.05), .05, 2, .5, 2.); sparks(fr, t, 32, 34, (255, 110, 50), (.05, .10), .04, 2, .7); fr *= 1 - .18 * ease(t / s.dur)
        elif s.mood == 'victory': sparks(fr, t + 5, 33, 170, (250, 250, 255), (-.16, -.22), .10, 3, .55, 2.); sparks(fr, t + 9, 36, 90, (235, 240, 255), (-.08, -.12), .06, 1, .5, 1.)
        elif s.mood == 'shock': rain(fr, t, 5, 120, .55); fr += np.float32([235, 190, 175]) * .42 * max([0.] + [1 - (t - q) / w for q, w in ((.0, .16), (.22, .10), (1.35, .14)) if 0 <= t - q < w])
        elif s.mood == 'betrayal': sparks(fr, t + 5, 34, 60, (200, 210, 235), (-.015, -.03), .01, 1, .35); fr *= 1 - .38 * ease(t / s.dur)
        elif s.mood == 'grief': sparks(fr, t + 5, 35, 80, (185, 190, 195), (-.012, -.025), .01, 1, .5, 1.); fr *= 1 - .30 * ease(t / s.dur)
        else: sparks(fr, t + 5, 37, 40, (225, 165, 50), (-.07, -.10), .06, 3, .45, 1.); sparks(fr, t, 38, 50, (255, 230, 180), (.01, .03), .01, 1, .45); fr *= 1 + .12 * ease(t / s.dur)
        if t < .30 and s.mood != 'shock': fr += np.float32(lk[::-1]) * (.25 if soft else .45) * (1 - t / .30) ** 2
        leak(fr, t / 2.4, tuple(v * (.22 if s.mood == 'victory' else .30 if s.mood == 'justice' else .45 if soft else .6) for v in lk), .1, .15); bars(fr, 96 * eout(t / .35) * (1 - ease((t - s.dur + .3) / .3))); return fr
def trailer(d):
    it = [('F_embassy', 3.0), ('F_arrests', 4.5), ('A_moto', 2.6), ('V_warships', 3.), ('F_detective', 5.2), ('A_cell', 2.), ('V_invasion', 4.2), ('F_gate', 4.), ('A_radio', 3.), ('F_telegram', 5.)]; n = len(it); T1 = d - TITLE; r = []
    B_ = [T1 * (i / n) ** .93 for i in range(n + 1)]; B_ = [round(b * FPS) / FPS for b in B_]
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Clip(c, B_[i + 1] - B_[i], s, 1.4, z=1.1, sfx='hit' if i % 2 else 'whoosh_cut')))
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
MOS, TOK, BAK, BER = (37.6, 55.75), (139.7, 35.7), (49.9, 40.4), (13.4, 52.5)
def pin(n, ll, t, off=(80, -70), col='yellow', w=None): return dict(name=n, ll=ll, t=t, col=col), dict(text=(w or n).upper(), ll=ll, t=t + .1, kind='city', off=off, col=col)
LS = lambda s, ll, t=0., **k: dict(text=s, ll=ll, t=t, **k)
def Mwest(d, F):
    a = F('invade'); return Map46(d, 'west', [(0, 24, 53, 46, 0), (d, 31, 53, 38, 26)], dict(USSR=.0, GER=.0), labels=[LS('SOVIET UNION', (41, 57.5)), LS('GERMANY', (15.5, 52.2))], front=dict(t=.1, d=.7), arrows=[dict(t=a + .1 * i, d=.8, pts=p, w=w) for i, (p, w) in enumerate((([(21.8, 54.6), (25.5, 56.6), (29.5, 59)], 30), ([(22.8, 52.4), (28, 53.8), (34.5, 55.2)], 36), ([(23, 50.2), (28, 50.2), (33.5, 48.6)], 30)))], kick='JUNE 1941')
def Mbaku(d, F): p, l = pin('Baku', BAK, .15, w='Baku, 1895'); return Map46(d, 'west', [(0, 40, 49, 44, 0), (d, 47, 43, 26, 20)], dict(USSR=0.), pins=[p], labels=[l, LS('RUSSIAN EMPIRE', (43, 52))], kick='WHERE HE WAS BORN')
def Mtokyo(d, F): (p, l), (q, m) = pin('Moscow', MOS, 0.), pin('Tokyo', TOK, F('Tokyo') - .1, (-80, 90)); return Map46(d, 'all', [(0, 78, 53, 88, 10), (d * .85, 96, 50, 122, 12)], dict(USSR=0., JPN=.0, MAN=0.), pins=[p, q], labels=[l, m, LS('1933', (90, 66), .3, size=64, col='yellow')], dots=[dict(t=.2, d=max(.8, F('Tokyo') - .2), pts=(MOS, TOK), arc=True, bend=.18)])
def Mask(d, F):
    p, l = pin('Tokyo', TOK, 0., (70, 70)); return Map46(d, 'east', [(0, 134, 44, 56, 0), (d, 127, 47, 40, 24)], dict(USSR=0., JPN=0., MAN=0.), pins=[p], labels=[l, LS('SOVIET UNION', (113.5, 52.5)), LS('MANCHURIA', (125, 45.6), size=34), LS('JAPAN', (148, 40.6), size=34)], blocks=[dict(ll=(119.5 + i * 3.6, 48.0 - abs(i - 1.5) * .6), t=F('Japan') + i * .1, col='cyan') for i in range(4)], marks=[dict(text='?', ll=(124.5, 53), t=F('attack'), size=260)], kick='HIS MISSION')
def Mkanto(d, F):
    def sweep(fr, t, S):
        c = S(TOK)[0]; g = np.zeros((H // 4, W // 4), np.uint8); a = t * 130; cv2.ellipse(g, (int(c[0]) // 4, int(c[1]) // 4), (190, 190), a, 0, 46, 255, -1, cv2.LINE_AA); fr += cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (W, H))[..., None] / 255. * np.array([60, 110, 20], np.float32); [cv2.circle(fr, (int(c[0]), int(c[1])), r, (120, 190, 60), 2, cv2.LINE_AA) for r in (250, 500, 750)]
        for i, (lo, la) in enumerate(((139.1, 36.4), (140.5, 35.2), (138.6, 35.0), (140.3, 36.5))):
            u = 1 - ((t * .9 - i * .3) % 1.2) / 1.2; x, y = S((lo, la))[0]
            if t > i * .3: cv2.circle(fr, (int(x), int(y)), 12, tuple(int(v * u) for v in (90, 255, 140)), -1, cv2.LINE_AA); mono(fr, '?', x + 30, y + 14, 50, WH, u)
    p, l = pin('Tokyo', TOK, 0.); return Map46(d, 'kanto', [(0, 139.7, 35.6, 7.5, 0), (d, 139.7, 35.6, 6.2, 10)], dict(JPN=0.), pins=[p], labels=[l], fn=sweep, ev=[(.05, 'radar', 'data', d - .1), (F('where'), 'miss', 'tick_big')], kick='SIGNAL FOUND · SOURCE UNKNOWN')
def Mmass(d, F): return Map46(d, 'west', [(0, 24, 51.5, 34, 0), (d, 24, 51.5, 27, 24)], dict(USSR=0., GER=0.), labels=[LS('SOVIET UNION', (33.5, 53.5)), LS('GERMANY', (16, 53.4))], front=dict(t=0., d=.5), blocks=[dict(ll=(x, y), t=.15 + i * .09, col='grey', size=(58, 38), jit=2) for i, (x, y) in enumerate(((20.4, 54.2), (21.2, 53.2), (20.6, 52.2), (22.1, 51.5), (21.6, 50.5), (20.8, 49.6), (23.9, 47.2), (25.8, 47.0), (18.8, 53.1), (19.2, 51.4)))], kick='SPRING 1941')
def Mbarb(d, F): p, l = pin('Moscow', MOS, .2, (70, -60)); return Map46(d, 'west', [(0, 27, 53, 42, 14), (d, 31, 53, 34, 30)], dict(USSR=0., GER=0.), pins=[p], labels=[l, LS('SOVIET UNION', (40, 51.2)), LS('GERMANY', (15.5, 52.2))], front=dict(t=0., d=.2, col='yellow'), arrows=[dict(t=.05 + .12 * i, d=.9, pts=q, w=w, col='grey') for i, (q, w) in enumerate((([(22, 54.8), (25.8, 57), (30, 59.6)], 34), ([(23, 52.6), (28, 53.8), (35.6, 55.4)], 42), ([(23, 50.2), (29, 50.4), (35.5, 48.4)], 34)))], kick='22 JUNE 1941')
def Meast(d, F): return Map46(d, 'east', [(0, 131, 49, 46, 10), (d, 128, 50.5, 40, 22)], dict(USSR=0., JPN=0., MAN=0.), labels=[LS('SOVIET UNION', (118, 58)), LS('MANCHURIA', (125, 45), size=34), LS('JAPAN', (147.8, 41.2), size=34)], arrows=[dict(t=F('attack') + .1 * i, d=.6, pts=q, w=34, col='cyan', hover=1) for i, q in enumerate(([(120.5, 47.6), (118.5, 50.5), (116, 52.6)], [(127, 48.4), (127.4, 51.2), (126.5, 54)], [(131.5, 45.6), (134.5, 47.6), (136, 50.6)]))], marks=[dict(text='?', ll=(137, 56), t=F('east'), size=230)])
def Mtwo(d, F): return Map46(d, 'all', [(0, 84, 52, 128, 12), (d, 84, 52, 146, 16)], dict(USSR=0., JPN=0., MAN=0., GER=0.), labels=[LS('SOVIET UNION', (88, 62), size=56)], arrows=[dict(t=.15, d=.7, pts=[(18, 52.5), (28, 53.6), (39, 55.4)], w=46, col='white'), dict(t=F('two'), d=.7, pts=[(133, 41), (128, 48), (121, 54)], w=46, col='cyan')], marks=[dict(text='1', ll=(26, 60.5), t=.5, size=150), dict(text='2', ll=(134, 57.5), t=F('two') + .3, size=150)], kick='TWO WARS AT ONCE')
def Msib(d, F): return Map46(d, 'east', [(0, 122, 52, 46, 16), (d, 124, 51, 38, 28)], dict(USSR=0., JPN=0., MAN=0.), labels=[LS('MANCHURIA', (125, 45), size=34)], blocks=[dict(ll=q, t=.05 + i * .08, col='red', size=(60, 40), jit=2) for i, q in enumerate(((113.5, 52), (117, 53), (120.5, 54.3), (124, 55), (127.5, 53.4), (130.5, 52), (133.5, 50.6), (136, 48.6)))], kick='LOCKED IN THE FAR EAST')
def Msouth(d, F):
    N_ = [[(131.5, 44), (131, 48.5), (128, 53)]]; S_ = [[(131, 30.5), (124, 20), (113, 8)], [(134, 31), (131, 18), (124, 6)], [(138, 33), (142, 20), (143, 4)]]; t1 = F('south'); ts = F('strike')
    return Map46(d, 'south', [(0, 132, 38, 64, 6), (ts, 126, 15, 70, 14)], dict(USSR=0., JPN=0., MAN=0.), labels=[LS('SOVIET UNION', (118, 54)), LS('JAPAN', (149.5, 37.5), size=36), LS('PHILIPPINES', (135.6, 12), ts + .1, size=30), LS('EAST INDIES', (114, 1.5), ts + .2, size=30)], arrows=[dict(t=0., d=.3, pts=N_[0], w=36, col='cyan', out=max(.3, ts - .4))] + [dict(t=t1 - .5 + i * .1, d=.6, pts=q, w=36, col='yellow') for i, q in enumerate(S_)])
def Mtrain(d, F): p, l = pin('Moscow', MOS, 0., (-60, -70)); return Map46(d, 'all', [(0, 112, 53, 88, 12), (d, 72, 54, 100, 14)], dict(USSR=0., JPN=0., MAN=0.), pins=[p], labels=[l, LS('SIBERIA', (100, 63), size=52)], dots=[dict(t=.1 + j * .35, d=max(1.6, d - .3), pts=RAIL, n=6, col=c) for j, c in enumerate(('yellow', 'white'))], kick='AUTUMN 1941 · 9,000 KM WEST')
def Mdep(d, F): (p, l), (q, m) = pin('Tokyo', TOK, 0., (-80, 90)), pin('Moscow', MOS, F('Moscow'), (60, -80), 'red'); return Map46(d, 'all', [(0, 100, 48, 130, 8), (d, 84, 50, 140, 14)], dict(USSR=0., JPN=0., MAN=0.), pins=[p, q], labels=[l, m], dots=[dict(t=.15, d=max(.8, F('Moscow') - .2), pts=(TOK, MOS), arc=True, bend=-.18, col='white')], kick='ONE CALL COULD SAVE HIM')
SRC = dict(barb='BUNDESARCHIV / PUBLIC DOMAIN', stalin='WIKIMEDIA COMMONS, PUBLIC DOMAIN', hosp='EVA TILDEN, CC BY-SA 4.0', mos='O. KNORRING, CC BY-SA 3.0', grave='MIL.RU, CC BY 4.0', port='YAN.GOREV, CC BY-SA 4.0')
def big(t0, s, x=.5, y=.62, size=230, col=WH): return (lambda fr, t, M, px: (CT.panel(fr, (int(x * 2560) - 760, int(y * 1440) - 270, int(x * 2560) + 760, int(y * 1440) + 70), r=200, feather=100, a=.55), text(fr, [(s, 'inter', col)], size, x * W, y * H, t, t0)) if t >= t0 else None), [(t0, 'big:' + s, 'boom')]
def bigk(t0, a, kw, y=.86, size=120): return (lambda fr, t, M, px: (CT.panel(fr, (520, int(y * 1440) - 170, 2040, int(y * 1440) + 40), r=170, feather=80, a=.7), text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 24, 4))], size, W / 2, y * H, t, t0)) if t >= t0 else None), [(t0, 'text', 'whoosh_soft'), (t0 + .15, 'keyword', 'tick_big')]
SC = {
 'L001': [(0, FA('L001', L, [('told', 1, 'HE TOLD STALIN', 'exactly when', Y)], 'red', punch=(('Stalin', 1),))),
          ('when', lambda d, F: Arch('barb', d, SRC['barb'], (1.02, 1.2), (.42, .55), [big(F('Hitler'), 'JUNE 1941', .5, .6, 250)])),
          (('Stalin', 2), FA('L001', RT, [('laughed', 1, 'STALIN', 'laughed.', RED)], 'red', punch=('laughed',), size=128))],
 'L002': [(0, lambda d, F: Clip('A_morse', d, .3, 1.2, [So('TOKYO · MAY 1941', 'A secret ', 'message')])), ('German', lambda d, F: Still('061', d, 'push_diag', [Tg(.1, 'GERMAN JOURNALIST', .05, .12)], (.55, .45))), ('secret', lambda d, F: Still('025', d, 'punch', [Tg(.15, 'SECRET · BY RADIO', .05, .12, 'red')]))],
 'L003': [(0, Mwest), ('around', X170)],
 'L004': [(0, lambda d, F: Still('078', d, 'crane_up', [Tg(F('Moscow'), 'MOSCOW · THE KREMLIN', .05, .12)])), ('reach', lambda d, F: Still('066', d, 'dolly_in', [K('THE VERY TOP')], (.5, .4)))],
 'L005': [(0, Xsneer), ('man', lambda d, F: Clip('F_telegram', d, 2.0, 1.3))],
 'L006': [(0, Xname)],
 'L007': [(0, lambda d, F: Still('068', d, 'dolly_in', [Tg(F('James'), 'CREATOR OF JAMES BOND', .05, .12)])), ('called', Xquote)],
 'L008': [(0, FA('L008', RT, [('right', 1, 'HE WAS RIGHT ABOUT', 'Hitler.', Y), ('helped', 1, 'HE MAY HAVE SAVED', 'Moscow.', Y), ('why', 1, 'SO WHY DID STALIN', 'let him hang?', RED)], punch=('hang',)))],
 'L009': [(0, Mbaku), ('German', lambda d, F: person_card(d, 'sorge_r', .0, 'RICHARD SORGE', 'Two ', 'worlds', [(max(.12, F('father')), 'FATHER: GERMAN'), (F('Russian'), 'MOTHER: RUSSIAN')], 'WIKIMEDIA COMMONS, PUBLIC DOMAIN'))],
 'L010': [(0, lambda d, F: Still('077', d, 'truck_right', [So('FIRST WORLD WAR', 'He fought for ', 'Germany')])), ('badly', lambda d, F: Arch('hospital', d, SRC['hosp'], (1.05, 1.28), (.565, .3), [R(.35, .565, .21, .06, .13, 'yellow', 'SORGE', (1, 1))])), ('came', lambda d, F: Still('063', d, 'dolly_in', [R(F('communist') - .25, .5, .75, .13, .16, 'red', 'COMMUNIST', (1, -1))], (.5, .6)))],
 'L011': [(0, lambda d, F: Still('076', d, 'truck_left', [K('SOVIET MILITARY INTELLIGENCE')])), ('in', Mtokyo)],
 'L012': [(0, Mask)],
 'L013': [(0, lambda d, F: Doc(d, 'presspass', [(0, .5, .5, 1.5), (1.3, .5, .5, 1.45), (2.3, .38, .55, .95), (d, .38, .57, .9)], [(F('German'), .18, .53, .52, .585), (F('newspaper'), .18, .62, .52, .675)], [(F('cover'), 'His real ', 'press pass'), (F('correspondent'), 'Frankfurter Zeitung ', 'correspondent')], 'THE PERFECT COVER', src='WIKIMEDIA COMMONS, PUBLIC DOMAIN'))],
 'L014': [(0, lambda d, F: Ex(d, lambda fr, t: (put(fr, ncard(), W / 2, 470, ramp(t, 0, .3), -4, 1.5 + .03 * t), CT.panel(fr, (500, 1120, 2060, 1330), r=140, feather=70, a=.8), text(fr, [('He joined the ', 'serif', WH), ('Nazi Party', 'key', Y, (Y, 22, 4))], 110, W / 2, 940, t, F('joined'))), [(0, 'card', 'paper_pin'), (F('Nazi'), 'keyword', 'hit')], 'room'))],
 'L015': [(0, lambda d, F: Clip('F_embassy', d, 1.0, 1.1, [So('GERMAN EMBASSY · TOKYO', 'Asking him for ', 'advice', 1.0)]))],
 'L016': [(0, FA('L016', L, [('Soviet', 1, 'SOVIET SPY', 'Nazi card', Y), ('Remember', 1, 'REMEMBER', 'that card.', RED)], prop=ncards, pev=(('spy', 'card', 'paper_pin'), ('Nazi', 'card', 'paper_pin')), punch=('Remember',)))],
 'L017': [(0, lambda d, F: Still('075', d, 'crane_down', [Tg(F('befriended'), 'SORGE', .05, .12)])), ('German', lambda d, F: person_card(d, 'ott', F('Eugen'), 'GERMAN OFFICER', 'Eugen ', 'Ott', [(F('Ott') + .15, "SORGE'S BEST FRIEND IN TOKYO")], 'WIKIMEDIA COMMONS, PUBLIC DOMAIN', 1))],
 'L018': [(0, Xladder)],
 'L019': [(0, lambda d, F: Still('059', d, 'dolly_in', [Tg(F('desk'), 'A DESK INSIDE', .05, .12)])), ('embassy', lambda d, F: Still('060', d, 'rack_focus', [Tg(F('read'), 'READING SECRET CABLES', .05, .12, 'red')])), ('secret', Xflow)],
 'L020': [(0, lambda d, F: Still('124', d, 'dolly_in', [R(F('ally'), .385, .385, .085, .19, 'cyan', 'JOURNALIST', (1, -1))])), ('named', lambda d, F: person_card(d, 'ozaki', F('Hotsumi'), 'THE JAPANESE ALLY', 'Hotsumi ', 'Ozaki', [(F('Ozaki') + .2, 'JOURNALIST AND ADVISER')], 'LIN JINHAI, CC BY-SA 4.0', cy=.1)), ('had', Xcircle)],
 'L021': [(0, FA('L021', L, [('One', 1, 'ONE MAN', 'listening', Y)], 'cold', prop=ears, pev=(('both', 'node', 'hit'), ('Stalin', 'node', 'hit'))))],
 'L022': [(0, lambda d, F: Clip('A_jazz', d, .2, 1., [So("RICHARD SORGE · BY NIGHT", 'A notorious ', 'drunk', .3)]))],
 'L023': [(0, lambda d, F: Clip('A_moto', d, .2, 1.25, [Tg(F('1938'), 'TOKYO, 1938', .05, .12)], sfx='jet')), ('secret', Xpocket)],
 'L024': [(0, lambda d, F: Still('056', d, 'push_diag', [Tg(F('ring'), 'A MEMBER OF HIS RING', .05, .12)])), ('out', Xrace)],
 'L025': [(0, lambda d, F: statement(d, 'Nobody suspects the ', 'drunk.', 'THE PERFECT DISGUISE', .0, 'room', 150))],
 'L026': [(0, lambda d, F: person_card(d, 'clausen', F('Max'), 'THE RADIO MAN', 'Max ', 'Clausen', [(F('sent'), 'SENDS THE REPORTS')], 'WIKIMEDIA COMMONS, PUBLIC DOMAIN', 1)), ('from', lambda d, F: Clip('A_radio', d, .3, 1.2, [Tg(.2, 'HIDDEN TRANSMITTER', .05, .12, 'red')], sfx='radio_static'))],
 'L027': [(0, lambda d, F: Still('054', d, 'truck_left', [Tg(F('picked'), 'POLICE RADIO VAN', .05, .12, 'cyan')])), ('signals', Mkanto)],
 'L028': [(0, Xwarn), ('Germany', Mmass)],
 'L029': [(0, lambda d, F: Still('053', d, 'punch', [R(.35, .4, .65, .15, .22, 'red', "STALIN'S ANSWER", (1, -1))], (.4, .6)))],
 'L030': [(0, lambda d, F: Doc(d, 'telegram', [(0, .5, .42, 2.0), (1.2, .5, .38, 1.35), (d, .55, .38, 1.15)], [(.45, .38, .362, .99, .425)], [(.3, '\u201cThe attack begins in the ', 'second half of June\u201d'), (F('British'), 'Stalin: a ', 'British trick')], 'REAL TELEGRAM · 30 MAY 1941', [], 'YELTSIN PRESIDENTIAL LIBRARY'))],
 'L031': [(0, Vq('052', 'dolly_in', [('\u201c\u2026a s*** who has ', 'set himself up', ''), ('with some ', 'little factories', ''), ('and ', 'brothels', ' in Japan.\u201d')], 'STALIN, AS REPORTED'))],
 'L032': [(0, FA('L032', RT, [('boss', 1, 'WHAT THE BOSS THOUGHT', 'of his best spy', RED)], 'red', size=96))],
 'L033': [(0, lambda d, F: Clip('V_invasion', d, .8, 1.1, [So('22 JUNE 1941', 'Germany ', 'invades')], sfx='boom')), ('three', X3m), ('crossed', Mbarb)],
 'L034': [(0, Xtrue)],
 'L035': [(0, lambda d, F: Still('073', d, 'dolly_in', [Tg(F('question'), 'ONE TERRIFYING QUESTION', .05, .12, 'red')]))],
 'L036': [(0, lambda d, F: Still('050', d, 'truck_right', [Tg(F('Japan'), 'JAPANESE TROOPS · MANCHURIA', .05, .12, 'cyan')])), ('attack', Meast)], 'L037': [(0, Mtwo)],
 'L038': [(0, lambda d, F: Still('049', d, 'dolly_in', [Tg(F('Moscow'), 'SOVIET FAR EAST', .05, .12)])), ('huge', Msib)],
 'L039': [(0, lambda d, F: Still('048', d, 'crane_up', [Tg(F('answer'), 'OZAKI HAS THE ANSWER', .05, .12, 'cyan')])), ('inside', lambda d, F: Still('074', d, 'dolly_in', [Tg(.15, "JAPAN'S WAR PLANNERS", .05, .12)]))],
 'L040': [(0, lambda d, F: Still('047', d, 'truck_left', [So('SEPTEMBER 1941', 'Sorge sends ', 'one more')])), ('most', lambda d, F: Still('067', d, 'dolly_in', [bigk(F('important'), 'The message of ', 'his life', .88)]))],
 'L041': [(0, Vq('046', 'dolly_out', [('\u201c\u2026the possibility of ', 'an attack\u2026', ''), ('has ', 'disappeared.', '\u201d')], 'SORGE TO MOSCOW · SEPTEMBER 1941'))],
 'L042': [(0, Msouth), ('instead', lambda d, F: Clip('V_warships', d, .5, 1.1, sfx='jet'))],
 'L043': [(0, Mtrain), ('Far', lambda d, F: Clip('V_train', d, .6, 1.1, z=2.1, cx=1., cy=.04)), ('toward', X3c)],
 'L044': [(0, lambda d, F: Arch('siber', d, 'WIKIMEDIA COMMONS, PUBLIC DOMAIN', (1.03, 1.18), (.65, .4), [Tg(F('believe'), 'REAL PHOTO · TROOP TRAIN', .60, .10)], None)), ('helped', lambda d, F: Arch('ski', d, 'ILYA KOPALIN, PUBLIC DOMAIN', (1.02, 1.14), (.45, .3), [bigk(F('Moscow'), 'Moscow ', 'holds.', .88)], 'REAL FOOTAGE, WINTER 1941')), ('some', Xdebate)],
 'L045': [(0, lambda d, F: Arch('moscow', d, SRC['mos'], (1.03, 1.15), (.5, .4), [Tg(F('twice'), 'MOSCOW · 1941', .05, .16)])), ('Sorge', Xtwice)],
 'L046': [(0, FA('L046', RT, [('new', 1, 'NEW TO YOU?', 'subscribe', Y), ('worst', 1, 'THE WORST PART IS', 'still coming.', RED)], prop=subbtn, pev=(('subscribe', 'sub', 'pop'),)))],
 'L047': [(0, Xthread), ('pulling', lambda d, F: Clip('F_detective', d, 1.4, 1.2, [Tg(.2, 'ONE THREAD', .05, .12, 'red')]))],
 'L048': [(0, lambda d, F: Still('072', d, 'dolly_in', [Tg(F('artist'), 'YOTOKU MIYAGI, ARTIST', .05, .12, 'orange')])), ('under', lambda d, F: Still('043', d, 'punch', [Tg(F('names'), 'HE GAVE UP NAMES', .05, .12, 'red')]))],
 'L049': [(0, FA('L049', RT, [('One', 1, 'ONE PAINTER', 'a handful of names', Y), ('whole', 1, 'THE WHOLE RING', 'starts to fall', RED)], 'red', prop=domino, pev=((('fall', 1, -.45), 'domino', 'thud'),), size=88))],
 'L050': [(0, Xozaki)],
 'L051': [(0, lambda d, F: Clip('V_police', d, .5, 1.1, [So('18 OCTOBER 1941', 'The police ', 'come')])), ('Sorge', lambda d, F: Still('041', d, 'punch', [Tg(.15, 'SORGE ARRESTED', .05, .12, 'red')], sfx='thud'))],
 'L052': [(0, X35), (3.0, lambda d, F: Clip('F_arrests', d, 1.5, 1.1))],
 'L053': [(0, FA('L053', L, [('Seven', 1, 'SEVEN WEEKS BEFORE', 'Pearl Harbor', Y), ('most', 1, 'THE MOST IMPORTANT', 'spy in Japan', RED)], prop=cal2, pev=(('Seven', 'page', 'paper_pin'), ('Pearl', 'page', 'paper_pin'))))],
 'L054': [(0, Xtimeline('THE INTERROGATION', [('first', 'DAY 1', 'DENIES EVERYTHING', WH), ('week', '1 WEEK', 'CONFESSES', RED)], UP + '043.jpg')), (('confessed', 1, -.1), lambda d, F: Still('040', d, 'dolly_in', [St(.12, 'CONFESSED', .2, .83)]))],
 'L055': [(0, lambda d, F: Still('039', d, 'crane_down', [bigk(F('whole'), 'His whole ', 'spy career', .88)]))],
 'L056': [(0, Mdep)],
 'L057': [(0, lambda d, F: Still('071', d, 'truck_right', [Tg(F('general'), 'A GENERAL\u2019S LATER ACCOUNT', .05, .12)])), ('three', lambda d, F: Still('038', d, 'dolly_in', [Tg(.1, '3 OFFERS TO TRADE HIM', .05, .12)]))],
 'L058': [(0, Xoffer)],
 'L059': [(0, Vq('037', 'crane_up', [('\u201cThe man called ', 'Richard Sorge', ''), ('is ', 'unknown to us.', '\u201d')], "MOSCOW'S REPLY, AS LATER TOLD"))],
 'L060': [(0, lambda d, F: Still('036', d, 'truck_left', [K("SORGE'S SOVIET FILE")])), ('found', Xnorec)],
 'L061': [(0, lambda d, F: Clip('V_soldiers', d, .0, .85, [K('MOSCOW · WINTER 1941')])), ('Hitler', Xgone)],
 'L062': [(0, FA('L062', RT, [('betrayal', 1, "THAT'S THE", 'betrayal.', RED), ('people', 1, 'BY THE PEOPLE', 'he risked it all for', Y)], 'red', prop=blankc, pev=(('betrayal', 'card', 'paper_pin'),), punch=('betrayal',), size=96))],
 'L063': [(0, lambda d, F: Clip('A_cell', d, .2, 1., [Cn(F('three'), 3, 'YEARS IN SUGAMO PRISON', .06, .2, 'yellow', .4)], sfx='thud'))],
 'L064': [(0, lambda d, F: Still('026', d, 'dolly_in', [So('7 NOVEMBER 1944', 'He was ', 'hanged.', .3), Dark(F('hanged') + .45, .6)], (.6, .45)))],
 'L065': [(0, Xcal), ('Ozaki', lambda d, F: Still('034', d, 'dolly_out', [Tg(.15, 'OZAKI · THE SAME DAY', .05, .12, 'cyan'), Dark(max(.6, d - .75), .6)]))],
 'L066': [(0, FA('L066', L, [('Moscow', 1, 'FROM MOSCOW', 'not one word.', Y)], 'cold', prop=phone, pev=((('And', 1, .15), 'slip', 'paper_pin'),), size=96))],
 'L067': [(0, Xask)], 'L068': [(0, Xdots(0))], 'L069': [(0, Xdots(1))], 'L070': [(0, lambda d, F: Still('019', d, 'dolly_in', [Tg(F('Moscow') - .1, 'IN MOSCOW', .05, .12)])), ('never', lambda d, F: statement(d, 'Never a ', 'man.', 'TO MOSCOW', 0., UP + '019.jpg', 190)), (('He', 2), Xdots(2))],
 'L071': [(0, lambda d, F: Clip('F_gate', d, .8, 1.1, [Tg(F('one'), 'ONE PERSON', .05, .12)]))],
 'L072': [(0, lambda d, F: Still('070', d, 'truck_right', [Tg(F('Hanako'), 'HANAKO ISHII · HIS PARTNER', .05, .12)])), ('searched', lambda d, F: Still('032', d, 'crane_up', [So('A PRISON GRAVEYARD', 'She searched for ', 'his body')]))],
 'L073': [(0, lambda d, F: Still('069', d, 'dolly_in', [Tg(F('teeth'), 'GOLD TEETH', .05, .12)])), ('gave', lambda d, F: Arch('grave1', d, SRC['grave'], (1.02, 1.16), (.5, .45), [Tg(F('proper'), 'HIS GRAVE IN TOKYO', .05, .16)]))],
 'L074': [(0, lambda d, F: statement(d, 'More than ', '50 years', 'SHE NEVER FORGOT', .25, UP + '031.jpg', 190)), ('wore', lambda d, F: Still('031', d, 'dolly_in', [bigk(F('gold'), 'Gold from ', 'his teeth', .9)]))],
 'L075': [(0, FA('L075', RT, [('country', 1, 'THE COUNTRY HE SERVED', 'forgot him.', RED)], size=100)),
          ('had', lambda d, F: Clip('A_harbour', d, .6, 1.1, [bigk(F('never'), 'Never ', 'heard of him', .88)], sfx='boom')),
          (('The', 2), FA('L075', RT, [('woman', 1, 'THE WOMAN WHO LOVED HIM', 'never let go.', Y)], prop=ringp, pev=(('woman', 'ring', 'glow'),), size=100))],
 'L076': [(0, Xtimeline('TWENTY YEARS LATER', [('Twenty', '1944', 'HANGED', WH), ('Moscow', '1964', 'REMEMBERED', Y)], UP + '032.jpg')), ('named', lambda d, F: Doc(d, 'stamp65', [(0, .5, .45, 2.4), (d, .5, .42, 1.9)], (), [(F('Hero'), 'Hero of the ', 'Soviet Union')], 'SOVIET STAMP · 1965', src='PUBLIC DOMAIN')), ('Soviet', lambda d, F: Arch('sorge_port', d, SRC['port'], (1.0, 1.1), (.5, .2), [Tg(.1, 'STATUES, STREETS, A STAMP', .05, .16)]))],
 'L077': [(0, FA('L077', L, [('verdict', 1, 'SO, THE', 'verdict.', Y)], 'red', punch=(), size=150))],
 'L078': [(0, Xindex)],
 'L079': [(0, FA('L079', RT, [('Stalin', 1, 'TELL ME IN THE COMMENTS', 'cold or business?', Y)], prop=poll, pev=(('cold', 'btn', 'pop'), ('just', 'btn', 'pop')), size=92))],
 'L080': [(0, FA('L080', L, [('Next', 1, 'NEXT CASE', 'Joan of Arc', Y), ('king', 1, 'AND THE KING WHO', 'let her burn', RED)], size=100))],
}
