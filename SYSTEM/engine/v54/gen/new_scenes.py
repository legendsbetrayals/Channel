AIC = 'AI PICTURE: NO PORTRAIT FROM LIFE EXISTS'
AV = lambda who, sub, im='ai_attila': CHP(im, who, sub + '. AI VOICE')
GOLD = (236, 190, 92); STEEL = (150, 156, 166)
# ---------------------------------------------------------------- the motif: a fold of the red wedding veil that is lifted at every reveal
_vl = {}
def silk():
    if 'v' not in _vl: im = cv2.resize(cv2.imread(bgp('veil_fold')), (W + 500, H + 280), interpolation=cv2.INTER_AREA).astype(np.float32); _vl['v'] = im * np.float32([.8, .8, 1.12])
    return _vl['v']
def veil(fr, t, a, b, soft=70.):
    """red silk between two moving edges a..b (0..1 of the width), its folds and both hems wave"""
    if b - a < .004: return
    v = silk(); y = YY[:, :1]; w1 = 46 * np.sin(y / 170 + t * 6.2) + 22 * np.sin(y / 61 - t * 9); w2 = 40 * np.sin(y / 150 - t * 5.4 + 1) + 18 * np.sin(y / 57 + t * 8); x0, x1 = a * W + w1, b * W + w2; m = np.clip((XX - x0) / 5, 0, 1) * np.clip((x1 - XX) / 5, 0, 1); sh = np.clip(1 - np.abs(XX - x0 + 26) / soft, 0, 1) * (XX < x0) * .55 + np.clip(1 - np.abs(XX - x1 - 26) / soft, 0, 1) * (XX > x1) * .55
    mx = (XX - a * W * .55 + 60 * np.sin(YY / 210 + t * 5)) % (W + 480); my = YY + 120 + 40 * np.sin(XX / 260 + t * 4); tx = cv2.remap(v, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); lit = .82 + .30 * np.sin(XX / 130 + t * 5 + YY / 400); fr *= (1 - sh)[..., None]; fr[:] = fr * (1 - m[..., None]) + tx * (m * lit)[..., None]
# ---------------------------------------------------------------- the meter: the real sums, in pounds of gold a year
def bar3(fr, x, y, w, h, k=1.):
    """one gold bar in three quarter view"""
    d = h * .55; p = lambda *q: [(x + a * w, y + b * h) for a, b in q]; poly(fr, p((-.5, .5), (.5, .5), (.42, -.2), (-.42, -.2)), tuple(int(v * .80 * k) for v in GOLD)); poly(fr, p((-.42, -.2), (.42, -.2), (.34, -.62), (-.34, -.62)), tuple(min(255, int(v * 1.08 * k)) for v in GOLD)); poly(fr, p((-.36, .30), (.30, .30), (.27, .02), (-.33, .02)), tuple(int(v * .66 * k) for v in GOLD))
METER = (0, 350, 2100, 2100, 2100, 2100, 0, 0)
def meter(fr, v, x, y, a=1.):
    if a <= 0: return
    o = fr if a >= 1 else fr.copy(); mono(o, 'GOLD PAID TO ATTILA', x - 40, y + 14, 36, WH, 1, 'r', 6); n = int(round(v / 350.))
    for i in range(6): bar3(o, x + 40 + i * 74, y, 62, 42, 1.) if i < n else cv2.rectangle(o, (int(x + 12 + i * 74), int(y - 12)), (int(x + 68 + i * 74), int(y + 18)), (74, 78, 84), 2, cv2.LINE_AA)
    mono(o, f'{int(round(v)):,} LB A YEAR', x + 490, y + 14, 36, Y, 1, 'l', 4)
    if a < 1: fr[:] = fr * (1 - a) + o * a
CMV = {1: ('ch_scale', 0), 2: ('ch_riders', 0), 3: ('ch_tent', 0), 4: ('ch_ring', 0), 5: ('ch_wedding', 0), 6: ('ch_scales', 0), 7: ('ch_funeral', 0)}
class Chapter:
    """the red veil is drawn across the frame; on the hit it is pulled away and the next story is already moving behind it, with the title standing in the shot"""
    def __init__(s, d, num, a, kw, im, kick=''):
        s.dur, s.x, s.n = d, (num, a, kw, kick), im; i = num - 1; s.sh = Mv(im, d, CMV[num][1], 1., z=1.02, mv=('truck_right', 'dolly_in', 'push_diag', 'truck_left', 'dolly_in', 'dolly_in', 'crane_up')[i]); s.mt = METER[i:i + 2]; c = ('braam c_hheavy', 'c_hdeep c_hheavy', 'c_hrev c_hheavy', 'braam c_hdeep', 'c_hheavy c_hdeep')[i % 5]
        s.ev = [(0., 'motif:veil', 'cloth'), (LEAD, 'cine_hit:' + c, 'cine'), (LEAD, 'veil_pull', 'whoosh_cut'), (LEAD + .2, 'chapter_text', 'whoosh_soft'), (LEAD + .55, 'meter:%d>%d' % s.mt, 'coins', .5), (LEAD + 1.0, 'meter_land', 'tick_big')]
    def frame(s, t):
        u = t - LEAD; num, a, kw, kick = s.x; out = ease(ramp(t, CHD - .28, .35)); fr = np.array(s.sh.frame(t), np.float32); fr = np.array(thump(fr, u, .05, 10), np.float32) if u >= 0 else fr * .75
        if 0 <= u < .30: fr += np.float32([40, 60, 150]) * (1 - u / .30) ** 2
        if u >= 0: leak(fr, u / 1.6, (170, 70, 30))
        al = (1 - out) * eout(ramp(t, LEAD + .10, .2)); g = np.clip((np.arange(H, dtype=np.float32) / H - .42) / .30, 0, 1)[:, None, None]; fr *= 1 - .86 * g * al; bars(fr, 70 * eout(ramp(u, 0, .4)) * (1 - out)); sg = 1 if num % 2 else -1
        e = ease(clamp(t / (LEAD - .04))); q = ease(clamp(u / .42)) if u > 0 else 0; lo, hi = (-.1 + 1.3 * q, -.1 + 1.25 * e) if sg > 0 else (1.1 - 1.25 * e, 1.1 - 1.3 * q)
        if q < 1: veil(fr, t, lo, hi)
        if al > 0: o = fr.copy(); mono(o, kick, W / 2, 672, 42, (255, 190, 110), ramp(u, .12, .25), 'c', 10); text(o, [(a, 'serif', WH), (kw, 'key', Y, (Y, 28, 5))], 150 if len(a + kw) < 24 else 128, W / 2, 822, u, .16, 'c', .04); meter(o, lerp(*s.mt, eout(ramp(u, .55, .5))), W / 2 - 120, 950, ramp(u, .3, .25)); q = 1 - out; fr = fr * (1 - q) + o * q
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
class Title:
    """the king on his wooden seat in front of the fire: hit, first line, second hit with the name"""
    K = 1.25; n = 'title_throne'
    def __init__(s, d): s.dur = d; s.sh = Mv('title_throne', d, .05, 1., z=1.03); s.ev = [(0., 'cine_hit:braam c_hheavy', 'cine'), (.02, 'motif:veil', 'cloth'), (.35, 'title', 'whoosh_soft'), (s.K, 'cine_hit:c_hdeep c_hrev', 'cine'), (s.K + .02, 'title2', 'boom')]
    def frame(s, t):
        fr = thump(s.sh.frame(t), t, .06, 10); u = t - s.K; fr = np.array(thump(fr, u, .05, 12), np.float32); g = np.clip((np.arange(H, dtype=np.float32) / H - .46) / .24, 0, 1)[:, None, None]; fr *= 1 - .82 * g * eout(ramp(t, .1, .5)); sparks(fr, t, 5, 110, EMB, (.03, .10), .01, 2, .8)
        if t < .5: q = ease(clamp(t / .45)); veil(fr, t, -.1 + 1.3 * q, 1.2)
        for v, k in ((t, 150), (u, 95)):
            if 0 <= v < .30: fr += k * (1 - v / .30) ** 2
        leak(fr, t / 2.2, (190, 100, 40), .8, .3); leak(fr, u / 2., (200, 50, 20), .1, .7); bars(fr, 70 * eout(t / .4)); text(fr, [('Who killed', 'serif', WH)], 104, W / 2, 740, t, .35)
        if u > 0: z = 1 + .35 * (1 - eout(u / .16)); text(fr, [('Attila?', 'key', Y, (RED, 34, 7))], int(230 * z), W / 2, 940, 9, 0)
        return fr
    def close(s): getattr(s.sh, 'close', lambda: 0)()
def trailer(d):
    it = [('t_cavalry', 0), ('t_wall', .2), ('t_gold', 0), ('t_ring', 0), ('t_whisper', .2), ('t_bag', 0), ('t_cup', .2), ('t_veil', 0)]; n = len(it); B_ = [fq(TRAIL * (i / n) ** .93) for i in range(n + 1)]; r = []; sn = ('gallop', 'slam', 'coins', 'cage', 'hush', 'rope', 'cheer', 'cloth')
    for i, (c, s) in enumerate(it): r.append((B_[i], B_[i + 1], Mv(c, B_[i + 1] - B_[i], s, 1., [Snd(.02, 'act:' + c, sn[i])], z=1.1, mv='punch' if i % 2 else 'push_diag', sfx='hit' if i % 2 else 'whoosh_cut')))
    return r + [(B_[-1], d, Title(d - B_[-1]))]
def silent(l, d):
    if l == '~wait': return [(0, d, Mv('tent_wait', d, .05, 1., [Snd(1.4, 'horse', 'horse')], sfx='hush'))]
    if l == '~silence': return [(0, d, Mv('b_silence', d, .05, 1., [Snd(1.2, 'rope', 'rope'), Snd(2.6, 'heart', 'heartbeat'), Snd(4.2, 'heart', 'heartbeat')], focus=(.75, .4), sfx='hush'))]
    return [(0, d, Nightfall(d))]
class Nightfall:
    """the closed bedroom door: the torch dies, the light turns from night to a cold morning, nobody knocks"""
    n = 'door_night'
    def __init__(s, d): s.dur = d; s.sh = Mv('door_night', d, .05, 1., z=1.02, sfx='hush'); s.ev = [(0., 'cut:door_night', 'hush'), (1.2, 'torch', 'blow'), (3.4, 'bird', 'birds')]
    def frame(s, t): fr = np.array(s.sh.frame(t), np.float32); u = ease(ramp(t, 1.0, 2.6)); g = fr.mean(2, keepdims=True); return fr * (1 - u) * (1 - .1 * math.sin(t * 9)) + (g * np.float32([1.30, 1.06, .84]) * .95 + np.float32([10, 6, 2])) * u
    def close(s): getattr(s.sh, 'close', lambda: 0)()
#%%SPLIT
HMAKE = {}
# ---------------------------------------------------------------- signature scenes (SYSTEM/SIGNATURE-SCENES.md)
sys.path.insert(0, '/root/channel/SYSTEM/engine/creator')
import signature as SG
class Slit(SG.Through):
    """the camera flies through the gap in the bedroom door (a real opening in the picture, so it has its own mask); the room behind is there from the start"""
    kmin = .62
    def frame(s, t):
        if s.w is None: s.w = [SG.load(p) for p in s.p]; s.m = [SG.load(m)[..., 0] / 255 for m in s.mask]
        i = sum(t >= g[1] for g in s.g); lz = 1.03 + .012 * (t - (s.g[i - 1][1] if i else 0)); A0 = s.w[i]
        if i == len(s.g): return cv2.warpAffine(A0, np.float32([[lz, 0, W / 2 * (1 - lz)], [0, lz, H / 2 * (1 - lz)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        a, b, gx, gy, r = s.g[i]; x, y, R = gx * W, gy * H, r * W; u = min(1, max(0, (t - a) / (b - a))); e = u ** 2.2; z = lz * (1.5 * W / 2 / R / lz) ** e; X, Y_ = x + (W / 2 - x) * e, y + (H / 2 - y) * e; M = np.float32([[z, 0, X - x * z], [0, z, Y_ - y * z]]); A = cv2.warpAffine(A0, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(s.m[i], M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        k = lerp(s.kmin, 1.03, ease(u)); B = cv2.warpAffine(s.w[i + 1], np.float32([[k, 0, X - W / 2 * k], [0, k, Y_ - H / 2 * k]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); ed = np.clip(m * (1 - m) * 4, 0, 1) * (1 - e); return (A * (1 - m) + B * m * (.70 + .30 * ease(u * 1.4)) + s.glow * ed * .35).astype(np.float32)
def maskpic(name, fn):
    p = V + f'arch/mask_{name}.png'
    if not os.path.exists(p): cv2.imwrite(p, fn())
    return p
def slitmask():
    """the dark almond gap in door_crack: brighter/redder than the wood, inside its known box"""
    m = np.zeros((1440, 2560), np.uint8); q = SLIT; pts = [(q[0] + q[2] * math.sin(math.pi * (i / 40.)) ** .8 * sg, q[1] - q[3] + 2 * q[3] * i / 40.) for sg in (1, -1) for i in (range(41) if sg > 0 else range(40, -1, -1))]; cv2.fillPoly(m, [np.int32([(x * 2560, y * 1440) for x, y in pts])], 255, cv2.LINE_AA); return cv2.GaussianBlur(m, (0, 0), 2)
SLIT = (.505, .45, .030, .285)                                                  # centre x, y, half width, half height of the gap in the picture
def Sdoor(d, F):
    """last night's door: we slip through the gap in the wood into the room where he lies"""
    a = max(.35, d * .10); b = a + 1.6; return Slit(d, [bgp('door_crack'), bgp('bed_foot')], [(a, b, SLIT[0], SLIT[1], SLIT[2])], 'door_gap', [(a, 'wood', 'door_creak'), (a + .8, 'through', 'whoosh_soft'), (b - .1, 'room', 'subdrop'), (b + .5, 'heart', 'heartbeat')], 'hush', [maskpic('slit', slitmask)], (20, 40, 120))
_dust = np.random.RandomState(3).rand(80, 5)
def coins_near(fr, t, px):
    """gold that falls past the lens, out of focus"""
    g = np.zeros((H // 2, W // 2, 3), np.uint8)
    for x, y, v, q, r in _dust[:46]: yy = (y * 1.5 + t * (.35 + .5 * v) + px * .0004) % 1.3 - .15; rr = int(6 + 26 * q ** 3); an = t * 6 * (.5 + r) + r * 9; cv2.ellipse(g, (int(x * W / 2), int(yy * H / 2)), (rr, max(2, int(rr * abs(math.sin(an))))), r * 180, 0, 360, (30, int(130 + 60 * abs(math.sin(an))), 250), -1, cv2.LINE_AA)
    fr += cv2.GaussianBlur(cv2.resize(g, (W, H)), (0, 0), 5).astype(np.float32) * .55
def Sgold(d, F):
    """the gold itself falls from the emperor's treasury, over the river, into the chest in the camp"""
    f = lambda w, z: F(w) if w else z
    def near(fr, t, px): coins_near(fr, t, px)
    ov = [Place(max(.1, F('Constantinople') - .1), 'Constantinople', 'The richer half: Istanbul, Turkey')]; q = F('Huns')
    class T(SG.Travel):
        def frame(s, t):
            fr = SG.Travel.frame(s, t)
            for a, _ in ov: g = fr.copy(); a(g, t, None, None); k = 1 - ease(ramp(t, 2.6, .4)); fr = fr * (1 - k) + g * k
            return fr
    return T(d, [bgp('g_treasury'), bgp('g_river'), bgp('g_chest')], [(0, 0), (d * .30, .12), (d * .52, 1.), (d * .64, 1.12), (d * .90, 2.), (d, 2.)], 'down', 'gold_fall', [(.05, 'gold', 'coins'), (max(.1, F('Constantinople') - .1), 'place:Constantinople', 'pin'), (d * .30, 'fall', 'whoosh_soft'), (d * .55, 'river', 'waves'), (d * .78, 'chest', 'coins'), (d * .92, 'lid', 'slam')], 'coins', near, seam=(40, 70, 90), fog=.6, ov=420)
def pillars(fr, t, px):
    """carved posts of the hall run past the lens"""
    for k, (x0, w) in enumerate(((900, 250), (2700, 300), (4300, 260), (5900, 280))):
        x = x0 * 1.9 - px * 1.9 + 200
        if -w < x < W + w: a = np.clip((XX[0] - x) / 60, 0, 1) * np.clip((x + w - XX[0]) / 60, 0, 1); c = np.sin(np.clip((XX[0] - x) / w, 0, 1) * math.pi); tx = 1 + .18 * np.sin(YY[:, :1] / 34 + 3 * np.sin(YY[:, :1] / 90)); fr[:] = fr * (1 - a[None, :, None]) + (np.float32([10, 18, 34])[None, None] * (.4 + 1.1 * c[None, :, None]) * tx[..., None]) * a[None, :, None]
def Sfeast(d, F):
    """one unbroken ride along the king's table: guards, singers, gold plates, and at the end one cup of wood"""
    return SG.Travel(d, [bgp(n) for n in ('f_gate', 'f_singers', 'f_plates', 'f_cup')], [(0, 0), (d * .14, .10), (d * .34, 1.), (d * .43, 1.12), (d * .60, 2.), (d * .70, 2.12), (d * .88, 3.), (d, 3.)], 'right', 'feast_table', [(.1, 'gate', 'gate'), (d * .20, 'post', 'whoosh_soft'), (d * .32, 'singers', 'lute'), (d * .48, 'post', 'whoosh_soft'), (d * .58, 'plates', 'coins'), (d * .76, 'post', 'whoosh_soft'), (d * .90, 'wooden_cup', 'wood_thud')], 'walla', pillars, seam=(20, 40, 70), fog=.5, ov=420)
def cutbag():
    """the bag of gold cut out of its grey background"""
    p = V + 'arch/bag.png'
    if not os.path.exists(p):
        im = cv2.imread(bgp('bag_cut')); h, w = im.shape[:2]; m = np.full((h, w), cv2.GC_BGD, np.uint8); m[int(.05 * h):int(.93 * h), int(.32 * w):int(.68 * w)] = cv2.GC_PR_BGD; bg = cv2.GaussianBlur(im, (0, 0), 3).astype(np.float32); ref = bg[:, int(.05 * w):int(.2 * w)].mean((0, 1)); d = np.abs(bg - ref).max(2); m[(d > 34) & (m == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD; sm = cv2.resize(im, None, fx=.5, fy=.5); mm = cv2.resize(m, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST); cv2.grabCut(sm, mm, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); a = ((mm == 1) | (mm == 3)).astype(np.uint8) * 255; n, lb, st, _ = cv2.connectedComponentsWithStats(a); k = 1 + np.argmax(st[1:, 4]); a = (lb == k).astype(np.uint8) * 255; a = cv2.GaussianBlur(cv2.erode(cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC), np.ones((5, 5))), (0, 0), 1.6); ys, xs = np.where(a > 40); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); cv2.imwrite(p, np.dstack([im, a])[y0:y1, x0:x1])
    return p
def Sbag(d, F):
    """the bag of gold hangs in front of us while the whole road to Attila goes by behind it"""
    s = F('son'); b = F('bag'); return SG.Carry(d, [bgp('w_road'), bgp('w_river'), bgp('w_steppe')], [d * .34, d * .68], cutbag(), [(0, .5, -.30, .52, 14), (.45, .5, .47, .56, -8), (d * .33, .46, .45, .58, 7), (d * .5, .52, .46, .60, -8), (d * .67, .48, .45, .62, 7), (d * .85, .5, .46, .68, -4), (d, .5, .47, .74, 2)], 'bag_road', [(.1, 'rope', 'rope'), (.5, 'coins', 'coins'), (d * .34, 'river', 'waves'), (d * .5, 'coins2', 'coins'), (d * .68, 'steppe', 'gallop'), (d * .9, 'heavy', 'wood_thud')], 'whoosh_soft', 1.0, (30, 120, 230))
class RingIn(SG.Through):
    def frame(s, t): fr = SG.Through.frame(s, t); return fr
def Sring(d, F): b = min(d - .9, F('invaded') + .15); return RingIn(d, [bgp('ring_big'), bgp('army_dawn')], [(.25, b, .4975, .455, .222)], 'ring_war', [(.2, 'ring', 'pearl'), (max(.4, b - 1.3), 'pull', 'whoosh_soft'), (b - .35, 'horn', 'f_horn'), (b + .1, 'army', 'gallop')], 'glow', glow=(30, 130, 250))
def Swine(d, F): return SG.Through(d, [bgp('wine_top'), bgp('bed_night')], [(.15, d * .62, .4995, .527, .083)], 'wine_dark', [(.1, 'wine', 'splash'), (d * .30, 'sink', 'subdrop'), (d * .60, 'bed', 'blow'), (d * .78, 'heart', 'heartbeat')], 'splash', glow=(20, 20, 120))
def boxmask(cx, cy, hw, hh): return lambda: cv2.GaussianBlur(cv2.rectangle(np.zeros((1440, 2560), np.uint8), (int((cx - hw) * 2560), int((cy - hh) * 1440)), (int((cx + hw) * 2560), int((cy + hh) * 1440)), 255, -1), (0, 0), 7)
class Coffins(Slit):
    """gold, then silver, then iron closes over it: the camera is pulled up and out of the three coffins"""
    kmin = .30
    def frame(s, t): return Slit.frame(s, max(0., s.dur - t))
IR, SI = (.503, .535, .175, .125), (.499, .505, .155, .105)
def Scoffin(d, F):
    g, si, ir = F('gold') + .1, F('silver'), F('iron'); q = lambda a: d - a; return Coffins(d, [bgp('c_iron'), bgp('c_silver'), bgp('c_gold')], [(max(.05, q(ir + 1.0)), q(ir - .1), IR[0], IR[1], IR[2]), (q(ir - .1) + .05, max(q(ir - .1) + .5, q(si - .55)), SI[0], SI[1], SI[2])], 'three_coffins', [(.1, 'gold', 'goldhum'), (si - .5, 'silver', 'cage'), (si + .05, 'lid', 'slam'), (ir - .05, 'iron', 'cage'), (ir + .8, 'lid2', 'drawer_in')], 'glow', [maskpic('iron', boxmask(*IR)), maskpic('silver', boxmask(*SI))], (40, 120, 220))
# ---------------------------------------------------------------- explainers, each one made for its line
def scales3(fr, t, tl, hot=None, x0=W / 2, y0=560, s=1., a=1.):
    """three old scales: BRIDE, EMPIRE, BODY. tl = how far each evidence pan has gone down, -1..1"""
    if a <= 0: return
    o = fr if a >= 1 else fr.copy(); c0 = (196, 170, 120)
    for i, nm in enumerate(('BRIDE', 'EMPIRE', 'BODY')):
        x = x0 + (i - 1) * 560 * s; y = y0; h = hot is not None and i == hot; c = GOLD if h else tuple(int(v * (.72 if hot is not None else .95)) for v in c0); c = c[::-1]; an = -.30 * tl[i] + .012 * math.sin(t * 2 + i); L_ = 178 * s; P0 = np.array([x, y - 200 * s]); lw = max(2, int(9 * s))
        if h: g = np.exp(-(((XX[::8, ::8] - x) / (300 * s)) ** 2 + ((YY[::8, ::8] - y) / (300 * s)) ** 2)); o += cv2.resize(g, (W, H))[..., None] * np.float32([20, 60, 110])
        cv2.line(o, (int(x), int(y - 230 * s)), (int(x), int(y + 180 * s)), c, lw, cv2.LINE_AA); cv2.ellipse(o, (int(x), int(y + 186 * s)), (int(104 * s), int(20 * s)), 0, 180, 360, c, -1, cv2.LINE_AA); cv2.circle(o, (int(x), int(y - 236 * s)), int(15 * s), c, -1, cv2.LINE_AA)
        for sg in (-1, 1):
            e = P0 + sg * L_ * np.array([math.cos(an), math.sin(an)]); cv2.line(o, tuple(int(v) for v in P0), tuple(int(v) for v in e), c, lw, cv2.LINE_AA); py = e[1] + 176 * s; [cv2.line(o, tuple(int(v) for v in e), (int(e[0] + k * 74 * s), int(py)), c, max(1, int(3 * s)), cv2.LINE_AA) for k in (-1, 1)]; cv2.ellipse(o, (int(e[0]), int(py)), (int(84 * s), int(30 * s)), 0, 0, 180, c, -1, cv2.LINE_AA)
        mono(o, nm, x, y + 270 * s, int(54 * s), Y if h else WH, 1, 'c', 6)
    if a < 1: fr[:] = fr * (1 - a) + o * a
def pan(i, tl, s=1., y0=560, x0=W / 2, t=0.):
    """where the evidence pan of scale i hangs"""
    an = -.30 * tl; return x0 + (i - 1) * 560 * s - 178 * s * math.cos(an), y0 - 200 * s - 178 * s * math.sin(an) + 176 * s
def Bscale(which, w, tl0, tl1, load=None, kick='', back=None, words=(), bg='ch_scales'):
    """the suspect board: one scale is judged on its word. load(fr, x, y, t since it landed) draws what lies in the pan"""
    def mk(d, F):
        a = max(.05, F(*w_(w)) - .05); b = F(*w_(back)) if back else None; ws = [(max(.05, F(*w_(q)) - .05), s_) for q, s_ in words]
        def tilt(t):
            k = eback(ramp(t, a + .12, .55)); v = lerp(tl0, tl1, k)
            if b is not None: v = lerp(v, -.0, ease(ramp(t, b, .7)))
            return v
        def fn(fr, t):
            v = tilt(t); q = [0, 0, 0]; q[which] = v; scales3(fr, t, q, which); x, y = pan(which, v)
            if load and t > a - .2 and not (b and t > b + .5): u = clamp((t - a + .2) / .3); load(fr, x, y - 360 * (1 - u * u), t - a)
            if kick: CT.kicker(fr, kick, W / 2, 84, t, 0)
            for i, (tw, s_) in enumerate(ws): u = ramp(t, tw, .25); mono(fr, s_, 420 + i * 540, 985, 50, Y if i % 2 else WH, u, 'c', 4) if u > 0 else None
        return Ex(d, fn, [(0., 'board', 'cage'), (a + .1, 'scale', 'wood_thud'), (a + .2, 'creak', 'rope')] + ([(b, 'rise', 'rope')] if b else []) + [(tw, 'word:' + s_, 'tick_big') for tw, s_ in ws], bgp(bg), .30)
    return mk
def lknife(fr, x, y, t): spr(fr, knife(), x, y - 26, .8, 14)
def lbag(fr, x, y, t): spr(fr, cv2.imread(cutbag(), -1).astype(np.float32), x, y - 104, .19, 0)
def lcup(fr, x, y, t): cup(fr, x, y - 62, .62)
def knife():
    if 'k' not in _vl: o = np.zeros((120, 520, 4), np.float32); cv2.fillPoly(o, [np.int32([(150, 44), (430, 40), (505, 62), (430, 76), (150, 74)])], (226, 222, 214, 255), cv2.LINE_AA); cv2.fillPoly(o, [np.int32([(150, 60), (470, 60), (430, 76), (150, 74)])], (160, 154, 146, 255), cv2.LINE_AA); cv2.rectangle(o, (136, 28), (152, 92), (70, 150, 200, 255), -1, cv2.LINE_AA); cv2.rectangle(o, (20, 44), (136, 76), (40, 56, 84, 255), -1, cv2.LINE_AA); cv2.circle(o, (18, 60), 17, (70, 150, 200, 255), -1, cv2.LINE_AA); _vl['k'] = o
    return _vl['k']
def cup(fr, x, y, s=1., drip=None):
    """the plain wooden cup"""
    c = (150, 104, 62); p = lambda *q: [(x + a * 100 * s, y + b * 100 * s) for a, b in q]; poly(fr, p((-.62, -.9), (.62, -.9), (.46, .85), (-.46, .85)), c); poly(fr, p((.18, -.9), (.62, -.9), (.46, .85), (.10, .85)), (112, 74, 42)); poly(fr, p((-.56, -.9), (-.40, -.9), (-.32, .85), (-.42, .85)), (182, 134, 86)); [cv2.line(fr, (int(x - w * s * 100), int(y + b * 100 * s)), (int(x + w * s * 100), int(y + b * 100 * s)), (38, 62, 96), max(1, int(3 * s)), cv2.LINE_AA) for b, w in ((-.55, .57), (.55, .49))]; cv2.ellipse(fr, (int(x), int(y - 90 * s)), (int(62 * s), int(17 * s)), 0, 0, 360, (44, 74, 116), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(x), int(y - 88 * s)), (int(53 * s), int(12 * s)), 0, 0, 360, (30, 16, 92), -1, cv2.LINE_AA)
    if drip is not None and drip >= 0: yy = y - 70 * s + min(150 * s, 90 * s * drip); fall = max(0, drip - 1.7); cv2.line(fr, (int(x + 54 * s), int(y - 84 * s)), (int(x + 48 * s), int(yy)), (30, 18, 130), max(2, int(6 * s)), cv2.LINE_AA); cv2.circle(fr, (int(x + 48 * s), int(yy + 900 * fall * fall)), int(9 * s), (36, 20, 150), -1, cv2.LINE_AA)
# side stages of the face lines
def PBOARD(w):
    def f(fr, t, F, x): u = ramp(t, F(*w_(w)) - .1, .4); scales3(fr, t, [0, 0, 0], None, x if x > W / 2 else x, 700, .36, u)
    return f
def PBARS(w):
    """gold bars pile up beside him"""
    def f(fr, t, F, x):
        a = F(*w_(w)); n = int(clamp((t - a) / 1.6) * 15 + .99) if t > a else 0; k = 0
        for r in range(5):
            for i in range(5 - r):
                k += 1
                if k <= n: u = clamp((t - a - k * 1.6 / 15 + .1) / .16); bar3(fr, x + (i - (4 - r) / 2) * 136, 900 - r * 74 - 60 * (1 - u), 128, 84)
    return f
def PCUP(w, drip=False):
    def f(fr, t, F, x): u = ramp(t, F(*w_(w)) - .1, .35); cup(fr, x, 700 + 60 * (1 - eout(u)), 1.75, (t - F(*w_(w)) if drip else None)) if u > 0 else None
    return f
def PBAG(w, sw=1.):
    def f(fr, t, F, x): u = ramp(t, F(*w_(w)) - .1, .35); spr(fr, cv2.imread(cutbag(), -1).astype(np.float32), x + 26 * math.sin(t * 2.4) * sw, 730, .50 * max(.2, eback(u)), 7 * math.sin(t * 2.4) * sw, min(1, u * 2)) if u > 0 else None
    return f
def PDATE(w):
    """the year 453 on an old page, ringed in red"""
    def f(fr, t, F, x): a = F(*w_(w)); put(fr, sheet(470, 380, 'THE PLAN', ['~2'], 'plan453'), x, 730, ramp(t, a - .3, .3), -2); bign(fr, '453', x, 830, 170, (60, 40, 30), ramp(t, a, .2)) if t > a else None; v = eout(ramp(t, a + .2, .5)); cv2.ellipse(fr, (int(x), 776), (225, 110), -4, -100, -100 + 360 * v, RED[::-1], 12, cv2.LINE_AA) if v > 0 else None
    return f
def PCHAIN(w):
    """a chain of evidence whose middle link is missing"""
    def f(fr, t, F, x):
        a = F(*w_(w))
        for i in range(5):
            y0 = 610; xx = x + (i - 2) * 128; gone = i == 2 and t > a; dy = 700 * max(0, t - a) ** 2 if gone else 0
            if y0 + dy < H + 80: e = (62, 34) if i % 2 == 0 else (52, 13); cv2.ellipse(fr, (int(xx), int(y0 + 90 + dy)), e, 40 * (t - a) if gone else 0, 0, 360, (150, 146, 140), 14, cv2.LINE_AA); cv2.ellipse(fr, (int(xx), int(y0 + 88 + dy)), e, 40 * (t - a) if gone else 0, 190, 330, (214, 210, 204), 5, cv2.LINE_AA)
        if t > a + .25: bign(fr, '?', x, 760, 190, RED, ramp(t, a + .25, .2))
    return f
def PTRAP(w):
    def f(fr, t, F, x): u = ramp(t, F(*w_(w)) - .1, .3); put(fr, photo(bgp('trap_grass'), 440, 300, .5, ''), x, 730, u, -2)
    return f
def subtrap(fr, t, F, x):
    if t < F('subscribe') - .1: PTRAP('bag')(fr, t, F, x)
    subside(fr, t, F, x)
# maps
CON, HUN_, RAV, ROMA, FRA, NIS, SER, PHI, MCP, ARC = (28.95, 41.01), (20.2, 46.6), (12.2, 44.42), (12.48, 41.9), (4.3, 48.9), (21.9, 43.32), (23.32, 42.7), (24.75, 42.15), (27.58, 43.22), (27.36, 41.40)
def Mhome(d, F):
    p, l = pin('Attila', HUN_, F('Hungary') - .1, (90, -80), 'red', "ATTILA'S HALL"); return Map50(d, 'huns', [(0, 17, 47.0, 34, 4), (d, 20.0, 46.4, 15, 10)], {'HUN': .35}, pins=[p], labels=[l, LS('HUNGARY TODAY', (20.4, 45.2), F('Hungary'), kind='country', col='yellow')], fn=None)
def Msplit(d, F):
    w, e = F('split'), F('richer'); return Map50(d, 'huns', [(0, 17, 44.5, 42, 3), (d, 19, 44, 34, 8)], {'WRE': w, 'ERE': w + .35, 'HUN': .05}, labels=[LS('THE WEST', (6.5, 45.9), w + .1, kind='country'), LS('THE EAST', (26.5, 39.4), w + .45, kind='country', col='yellow'), LS('THE HUNS', (24.5, 47.6), .3, kind='country')], marks=[dict(text='SPLIT IN TWO', ll=(18.2, 51.2), t=max(.6, F('two')), size=96, col='white')])
def Mbalkan(d, F):
    """he tears through the Balkans: the cities go dark one after the other"""
    C_ = [(NIS, 'NAISSUS'), (SER, 'SERDICA'), (PHI, 'PHILIPPOPOLIS'), (MCP, 'MARCIANOPLE'), (ARC, 'ARCADIOPOLIS')]; a = .35; st = max(.25, (d - 1.0) / 5)
    def fn(o, t, S):
        for i, (ll, _) in enumerate(C_):
            x, y = S(ll)[0]; u = t - a - i * st; on = u < .15
            g = np.zeros((H // 4, W // 4), np.float32); cv2.circle(g, (int(x / 4), int(y / 4)), 16 if on else 24, 1., -1); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 7), (W, H))[..., None]; o += g * (np.float32([90, 180, 230]) if on else np.float32([10, 60, 255]) * (.6 + .4 * math.sin(t * 19 + i * 2)) * math.exp(-max(0, u) * .5)) ; cv2.circle(o, (int(x), int(y)), 13, (120, 220, 255) if on else (16, 16, 20), -1, cv2.LINE_AA); cv2.circle(o, (int(x), int(y)), 14, (230, 230, 230) if on else (40, 50, 220), 3, cv2.LINE_AA); mono(o, C_[i][1], x, y - 34, 34, WH if on else (255, 205, 190), 1, 'c', 2)
    return Map50(d, 'huns', [(0, 23.5, 44.2, 20, 5), (d, 24.6, 42.8, 14, 12)], {'HUN': .02}, labels=[LS('THE BALKANS', (21.4, 41.0), .15, kind='country', col='yellow'), dict(text='CONSTANTINOPLE', ll=CON, t=.2, kind='city', off=(-60, 90), col='yellow')], arrows=[dict(pts=[(21.2, 45.4), (21.9, 43.9), (23.2, 43.0), (24.6, 42.5), (26.8, 41.9), (28.0, 41.4)], t=.1, d=max(1., d - .6), col='red', w=30), dict(pts=[(25.5, 45.2), (27.0, 44.0), (27.6, 42.6)], t=.6, d=max(.9, d - 1.2), col='red', w=22)], ev=[(a + i * st + .15, 'city_falls', 'hit' if i % 2 else 'fire_on') for i in range(5)] + [(.1, 'hooves', 'gallop')], fn=fn)
def Mride(d, F): (p, l), (q, m) = pin('Attila', HUN_, .05, (-90, -80), 'red', "ATTILA'S HALL"), pin('Constantinople', CON, max(.6, F('Constantinople') - .2), (-90, 90), 'yellow'); return Map50(d, 'huns', [(0, 21.5, 45.6, 18, 4), (d, 25, 43.8, 22, 9)], {'HUN': .02, 'ERE': .1}, pins=[p, q], labels=[l, m], dots=[dict(pts=[HUN_, (21.6, 44.3), SER, PHI, (27, 41.7), CON], t=.25, d=max(1., d - .5), col='yellow')])
def bagtok(o, x, y, s=.12): spr(o, cv2.imread(cutbag(), -1).astype(np.float32), x, y - 40, s, 0)
ROAD = [CON, (27, 41.7), PHI, SER, (21.6, 44.3), HUN_]
def Mwait(d, F):
    """the gold stays behind in Constantinople; its road is only a dotted plan"""
    p, l = pin('Constantinople', CON, .05, (-90, 100), 'yellow')
    def fn(o, t, S): x, y = S(CON)[0]; bagtok(o, x + 90, y - 10 + 5 * math.sin(t * 3), .15); mono(o, 'THE GOLD WAITS', x + 90, y - 170, 34, Y, ramp(t, .4, .3), 'c', 3)
    return Map50(d, 'huns', [(0, 25.4, 43.4, 17, 6), (d, 26, 43, 15, 10)], {'ERE': .02, 'HUN': .02}, pins=[p], labels=[l], dots=[dict(pts=ROAD, t=.3, d=max(.8, d - .4), col='grey')], fn=fn, ev=[(.35, 'bag', 'coins')])
def Mrew(d, F):
    """the whole secret journey runs backwards, to the man who told"""
    from map54 import bez
    q = bez(ROAD, 200)
    def fn(o, t, S):
        u = ease(clamp(t / max(.6, d - .5))); i = int(u * 199); x, y = S(q[i])[0]; bagtok(o, x, y, .13)
        for k in range(3): yy = int((t * 900 + k * 390) % (H + 80)) - 40; a, b = max(0, yy), min(H, yy + 26); o[a:b] = np.roll(o[a:b], int(40 * math.sin(t * 50 + k)), 1) * 1.15
        mono(o, '<< REWIND', W - 90, 110, 52, WH, 1 if (t * 3) % 1 < .7 else .25, 'r', 5)
    return Map50(d, 'huns', [(0, 26.6, 42.6, 13, 6), (d, 21.4, 45.6, 13, 10)], {'HUN': .02}, labels=[dict(text='CONSTANTINOPLE', ll=CON, t=.02, kind='city', off=(-60, 90), col='yellow'), dict(text="ATTILA'S HALL", ll=HUN_, t=.3, kind='city', off=(80, -80), col='red')], fn=fn, ev=[(0., 'rewind', 'rewind')])
def Mring(d, F): (p, l), (q, m) = pin('Ravenna', RAV, .05, (-90, -80), 'yellow'), pin('Attila', HUN_, max(.5, d * .45), (80, -80), 'red', "ATTILA'S HALL"); return Map50(d, 'huns', [(0, 14.2, 45.2, 16, 5), (d, 16.4, 45.6, 15, 9)], {'WRE': .02, 'HUN': .02}, pins=[p, q], labels=[l, m, LS('ITALY TODAY', (11.6, 42.9), .2, kind='country')], dots=[dict(pts=[RAV, (14.2, 46.0), (17, 46.8), HUN_], t=.2, d=max(.8, d - .5), col='yellow')])
def Mhalf(d, F):
    """the West is cut in half like a cake"""
    a = F('half')
    def fn(o, t, S):
        u = t - a
        if u <= 0: return
        p0, p1 = S((-2.5, 50.2))[0], S((17.5, 39.6))[0]; k = eout(clamp(u / .16)); e = p0 + (p1 - p0) * k; n = np.array([-(p1 - p0)[1], (p1 - p0)[0]]); n = n / np.hypot(*n); g = 26 * eout(clamp((u - .12) / .4))
        if g > 1: s = o.copy(); side = ((XX - p0[0]) * n[0] + (YY - p0[1]) * n[1]); A = cv2.warpAffine(s, np.float32([[1, 0, n[0] * g], [0, 1, n[1] * g]]), (W, H), borderMode=cv2.BORDER_REPLICATE); B = cv2.warpAffine(s, np.float32([[1, 0, -n[0] * g], [0, 1, -n[1] * g]]), (W, H), borderMode=cv2.BORDER_REPLICATE); m1, m2 = np.clip(side - g, 0, 1)[..., None], np.clip(-side - g, 0, 1)[..., None]; o[:] = A * m1 + B * m2 + np.float32([6, 6, 10]) * (1 - m1 - m2)
        if u < .5: cv2.line(o, tuple(int(v) for v in p0), tuple(int(v) for v in e), (255, 255, 255), max(1, int(9 * (1 - u / .5))), cv2.LINE_AA)
        if u > .35: x, y = S((3.5, 46.2))[0]; bign(o, '1/2', x, y + 210, 190, Y, ramp(t, a + .35, .25))
    return Map50(d, 'huns', [(0, 7.5, 45, 30, 3), (d, 7.5, 45, 27, 6)], {'WRE': .02}, labels=[LS('THE WESTERN EMPIRE', (5.2, 47.6), .1, kind='country', out=max(.4, a + .3))], fn=fn, ev=[(a, 'cut', 'slash'), (a + .3, 'half', 'drum')])
def Mfrance(d, F): (p, l), (q, m) = pin('Attila', HUN_, .02, (-60, -80), 'red', "ATTILA'S HALL"), pin('France', FRA, max(.5, F('France') - .15), (-90, -90), 'yellow', 'THE CATALAUNIAN PLAINS'); return Map50(d, 'huns', [(0, 13, 48, 24, 4), (d, 6.4, 48.3, 13, 10)], {'WRE': .02}, pins=[p, q], labels=[l, m, LS('FRANCE TODAY', (3.2, 47.2), max(.4, F('France') - .1), kind='country', col='yellow')], arrows=[dict(pts=[HUN_, (15, 48.4), (10, 49.6), (6.5, 49.4), (4.9, 49.0)], t=.05, d=max(.8, d - .7), col='red', w=30)], marks=[dict(text='451', ll=(6.9, 50.6), t=max(.7, F('France')), size=150)])
def Mitaly(d, F): p, l = pin('Italy', (12.4, 45.6), .5, (90, -60), 'red', 'NORTHERN ITALY'); return Map50(d, 'huns', [(0, 15, 46, 17, 5), (d, 12.6, 44.6, 13, 9)], {'WRE': .02}, pins=[p], labels=[l, LS('ITALY', (12.6, 42.9), .1, kind='country', col='yellow')], arrows=[dict(pts=[HUN_, (16.5, 46.6), (13.8, 45.9), (11.4, 45.3)], t=.05, d=max(.8, d - .4), col='red', w=28)], marks=[dict(text='452', ll=(8.3, 46.9), t=.55, size=130)])
class Msons:
    """the empire of the Huns breaks in three and blows away as dust"""
    n = 'map_break'
    def __init__(s, d, F): s.dur = d; s.m = Map50(d, 'huns', [(0, 25, 47, 34, 4), (d, 25, 47, 31, 7)], {'HUN': .02}, labels=[LS("ATTILA'S EMPIRE", (25, 47.4), .1, kind='country', out=max(.5, F('two')))]); a = max(.35, F('two')); s.a = a; s.ev = s.m.ev + [(a + i * .22, 'crack', 'link_snap') for i in range(3)] + [(min(d - .3, a + .8), 'dust', 'blow')]
    def frame(s, t):
        fr = s.m.frame(t); u = t - s.a
        if u < 0: return fr
        r = np.random.RandomState(8); lay = cv2.warpPerspective(BASE_('huns').lay['HUN'], s.m.hom(BASE_('huns'), t), (W, H)); on = lay.max(2) > 30; x0 = [.44, .62]
        for i in range(2):
            if u > i * .22: k = int(H * eout(clamp((u - i * .22) / .2))); y = np.arange(0, H, 24); p = np.stack([W * x0[i] + 34 * np.sin(y / 60. + i * 3) + r.uniform(-18, 18, len(y)), y], 1).astype(np.int32); p = p[p[:, 1] < k]; m = np.zeros((H, W), np.uint8); cv2.polylines(m, [p], False, 255, 16, cv2.LINE_AA); q = (m.astype(np.float32) / 255 * cv2.GaussianBlur(on.astype(np.float32), (0, 0), 3))[..., None]; fr = fr * (1 - q) + np.float32([10, 10, 14]) * q
        v = clamp((u - .7) / 1.6)
        if v > 0: q = ((.45 * cv2.resize(r.rand(60, 106).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) + .55 * cv2.resize(r.rand(360, 640).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)) < v * 1.1)[..., None] * on[..., None]; fr = fr * (1 - q * .72) + np.float32([70, 78, 84]) * q * .4; sparks(fr, u, 9, 160, (200, 160, 120), (.0, .05), .25, 2, v)
        return fr
def BASE_(k):
    from map54 import base, BASES
    return base(k, **BASES[k])
# paper, words, numbers
def Xfolds(d, F):
    """three folds of the veil, one possible answer in each"""
    A = [(F('loyalty'), 'LOYAL?'), (F('never'), 'LYING?'), (F('scared'), 'AFRAID?')]
    def fn(fr, t):
        fr[:] = cv2.resize(cv2.imread(bgp('veil_fold')), (W, H)).astype(np.float32) * .5 if not hasattr(fn, 'b') else fn.b; fn.b = fr.copy() if not hasattr(fn, 'b') else fn.b
        for i, (a, s_) in enumerate(A):
            x = 400 + i * 560; u = ramp(t, a - .1, .35)
            if u > 0: CT.panel(fr, (int((x - 250) / .75), 440, int((x + 250) / .75), 960), r=90, feather=70, a=.72 * u); bign(fr, s_, x, 580 + 40 * (1 - eout(u)), 118, Y, u)
        CT.kicker(fr, 'WHY DID HE TELL?', W / 2, 90, t, 0)
    return Ex(d, fn, [(.05, 'kicker', 'type_short')] + [(max(0, a - .1), 'motif:veil', 'cloth') for a, _ in A], 'grid')
def Xlaw(d, F):
    a = F('buy'); b = F('food')
    def fn(fr, t):
        CT.kicker(fr, "ATTILA'S NEW RULE", W / 2, 84, t, 0); put(fr, sheet(900, 560, 'ROMANS MAY BUY', ['SLAVES', 'HORSES', 'ANYTHING ELSE', 'FOOD'], 'law', (206, 178, 140)), W / 2, 500, ramp(t, 0, .25), -1)
        for i in range(3):
            u = eout(ramp(t, a + .1 + i * .28, .25)); y = 392 + i * 74 + 0; cv2.line(fr, (560, y), (int(560 + 520 * u), y - 6), RED[::-1], 11, cv2.LINE_AA) if u > 0 else None
        tick(fr, 830, 610, ramp(t, b, .3), GN, 1.2)
        if t > b + .5: text(fr, [('So why bring ', 'serif', WH), ('gold?', 'key', Y, (Y, 24, 4))], 96, W / 2, 1010, t, b + .5)
    return Ex(d, fn, [(0, 'paper', 'paper_pin')] + [(a + .1 + i * .28, 'strike', 'marker', .25) for i in range(3)] + [(b, 'ok', 'tick_big'), (min(d - .3, b + .5), 'why', 'hit')], bgp('market_shut'), .24)
def Xthroat(d, F):
    """bronze line drawing of a sleeping man's head from the side: the blood takes the wrong road (a simple picture, not an anatomy plate)"""
    a = F('ran'); b = F('drowned') if 'drowned' in TXT['L075'] else d; HD = [(1330, 470), (1300, 400), (1235, 350), (1150, 322), (1060, 318), (985, 335), (930, 372), (900, 398), (872, 352), (846, 330), (826, 356), (836, 398), (806, 408), (790, 424), (800, 440), (776, 452), (776, 474), (742, 470), (716, 492), (700, 540), (660, 575), (560, 590), (420, 596)]; BK_ = [(1330, 470), (1348, 560), (1325, 640), (1240, 690), (1100, 700), (980, 690), (880, 700), (740, 712), (560, 716), (420, 718)]; G_ = tuple(int(v) for v in (196, 148, 84))[::-1]
    def sm(p):
        from map54 import bez
        return np.round(bez(p, 160) * 8).astype(np.int32)
    TB = [(868, 392), (900, 440), (890, 500), (820, 560), (700, 612), (560, 640), (430, 648)]
    def fn(fr, t):
        u = eout(ramp(t, 0, .8)); g = np.zeros((H, W, 3), np.uint8)
        for p in (sm(HD), sm(BK_)): cv2.polylines(g, [p[:max(2, int(len(p) * u))]], False, G_, 9, cv2.LINE_AA, 3)
        q = sm([(908, 420), (930, 470), (900, 540), (800, 590), (640, 622), (430, 634)]); cv2.polylines(g, [q[:max(2, int(len(q) * u))]], False, tuple(int(v * .45) for v in G_), 5, cv2.LINE_AA, 3); q = sm([(850, 380), (880, 452), (846, 540), (760, 600), (620, 660), (430, 670)]); cv2.polylines(g, [q[:max(2, int(len(q) * u))]], False, tuple(int(v * .45) for v in G_), 5, cv2.LINE_AA, 3); cv2.line(g, (440, 760), (1500, 760), tuple(int(v * .4) for v in G_), 6, cv2.LINE_AA)
        v = ease(ramp(t, a - .2, max(.9, (b if b < d else d) - a))); r = sm(TB); n = max(2, int(len(r) * v))
        if v > 0: cv2.polylines(g, [r[:n]], False, (40, 30, 225), 20, cv2.LINE_AA, 3); cv2.circle(g, tuple(int(c / 8) for c in r[n - 1]), 15, (70, 60, 255), -1, cv2.LINE_AA)
        o = g.astype(np.float32); fr += o + cv2.GaussianBlur(cv2.resize(o, (W // 4, H // 4)), (0, 0), 6)[..., :].repeat(4, 0).repeat(4, 1)[:H, :W] * 1.1; CT.kicker(fr, 'ON HIS BACK, DEEP ASLEEP', W / 2, 90, t, 0); mono(fr, 'NOSE', 850, 268, 38, WH, ramp(t, .3, .3), 'c', 4); mono(fr, 'THROAT', 560, 830, 38, WH, ramp(t, .5, .3), 'c', 4); mono(fr, 'SIMPLE DRAWING', W - 60, H - 34, 24, (190, 196, 206), 1, 'r', 1)
    return Ex(d, fn, [(0, 'draw', 'quill'), (max(0, a - .2), 'blood', 'drip'), (a + .5, 'heart', 'heartbeat')], bgp('drip'), .12)
def Xindex(d, F):
    """the verdict: three bars, then the ladder beside earlier videos"""
    a = F('twenty') - .05; R_ = [('TRUST', 7, .35), ('DAMAGE', 4, .75), ('COLDNESS', 9, 1.15)]
    def fn(fr, t):
        CT.kicker(fr, 'THE BETRAYAL INDEX: THE PLOT FROM CONSTANTINOPLE', W / 2, 80, t, 0)
        for j, (s, v, t0) in enumerate(R_):
            y = 230 + j * 130; u = ramp(t, t0, .5); mono(fr, s, 180, y + 16, 48, WH, ramp(t, .1 + j * .1, .2), 'l', 3)
            for i in range(10): q = clamp(u * 10 - i) if i < v else 0; c = lerp3((52, 50, 50), lerp3((255, 196, 40), (235, 40, 45), i / 9.), q); cv2.rectangle(fr, (640 + i * 96, y - 34), (640 + i * 96 + 82, y + 34), c[::-1], -1)
            bign(fr, int(round(v * eout(u))), 1720, y + 36, 100, Y, 1) if u > 0 else None
        for j, (s, v, t0) in enumerate((('THE PIRATES', 23, a + .8), ('CONSTANTINOPLE', 20, max(1.7, a)), ('CATHERINE', 22, a + 1.1))):
            x = 420 + j * 540; u = ramp(t, max(t0, 1.7 + (j != 1) * .5), .3); hot = j == 1
            if u > 0: h = 30 + (v - 16) * 21 * eout(u); cv2.rectangle(fr, (x - 170, int(880 - h)), (x + 170, 880), (RED if hot else (96, 104, 118))[::-1], -1); bign(fr, v, x, int(880 - h - 22), 150 if hot else 96, Y if hot else WH, u); mono(fr, s, x, 932, 40, Y if hot else WH, u, 'c', 3); mono(fr, 'THIS EPISODE: OUT OF 30' if hot else 'EARLIER EPISODE', x, 980, 28, (190, 196, 204), u, 'c', 3)
    return Ex(d, fn, [(.1, 'names', 'type_short')] + [(t0, 'bar', 'counter', .5) for _, _, t0 in R_] + [(max(1.7, a), 'score', 'boom'), (max(2.2, a + .8), 'pirates', 'pop'), (max(2.2, a + 1.1), 'catherine', 'pop')])
#%%SPLIT
SC = {
 'L001': [(0, FA('L001', L, [('door', 1, 'THEY BROKE DOWN', 'the door', Y), ('dead', 1, 'THE GROOM WAS', 'dead', RED), ('crying', 1, 'THE BRIDE WAS', 'crying', Y)], 'red')), (6.05, M_('door_burst', st=.05, sfx='door'))],
 'L002': [(0, Mhome), ('early', P_('hall_snow', TG_(.84, 'EARLY 453 AD', .3), PLC("Attila's hall", 'Somewhere in what is now Hungary'), sfx='f_wind')), ("It's", P_('guards_wait', sfx='horse')), ('Attila', CARD('ai_attila', .35, 'KING OF THE HUNS', '', 'Attila', [('come', 'HE HAS NOT COME OUT')], AIC, cy=.05, col=RED))],
 'L003': [(0, P_('feast_floor', BK('married', 'Married ', 'again'), sfx='cup')), ('His', M_('fist_door', sfx='knock')), ('nobody', Sdoor)],
 'L004': [('There', 'CONT'), ('There', P_('hand_edge', BK('wound', 'Not one ', 'wound'), focus=(.55, .6), sfx='hush'))],
 'L005': [(0, M_('veil_bride', sfx='cloth')), ('under', P_('veil_close', sfx='hush', focus=(.5, .4)))],
 'L006': [(0, FA('L006', L, [('wound', 1, 'THERE IS', 'no wound', Y), ('witness', 1, 'ONLY ONE', 'witness', Y)])), ('And', FA('L006', RT, [('empire', 1, 'AND AN EMPIRE THAT HAD', 'already tried', RED)], 'red', PBAG('empire'), [('empire', 'bag', 'coins')])), ('So', FA('L006', L, [('killed', 1, 'SO', 'who killed Attila?', RED)], 'red', PBOARD('who'), [('who', 'motif:veil', 'cloth')], ('killed',)))],
 'L007': [('dead', 'CONT'), ('dead', P_('gold_heap', BK('follow', 'Follow ', 'the gold'), sfx='coins', focus=(.3, .5)))],
 'L008': [(0, Msplit), ('and', Sgold)],
 'L009': [(0, Cnt('GOLD PAID TO ATTILA, EVERY YEAR', 350, 'POUNDS OF GOLD', 'three', bg=bgp('t_gold'), dim=.24, dc=.8)), ('Attila', Cnt('ATTILA DOUBLES IT', 700, 'POUNDS OF GOLD', 'doubled', bg=bgp('t_gold'), dim=.24, dc=.55, start=350))],
 'L010': [(0, M_('horde_ride', TG(.35, 'THE YEAR 447', 'red'), sfx='gallop')), ('Balkans', Mbalkan), ('after', M_('city_burn', BK('went', 'City after ', 'city'), sfx='fire_on')), ('He', Cnt('NOW HE TAKES', 2100, 'POUNDS A YEAR', 'two', bg=bgp('bells_stop'), dim=.26, dc=1.0, start=700))],
 'L011': [(0, FA('L011', L, [('three-quarters', 1, "THAT'S ABOUT", '3/4 of a ton', Y)], 'warm', PBARS('three-quarters'), [('three-quarters', 'bars', 'coins')])), ('every', FA('L011', RT, [('one', 1, 'EVERY YEAR, TO', 'one man', Y), ('for', 1, 'JUST FOR', 'staying home', RED)], 'warm'))],
 'L012': [(0, P_('jewel_monster', TG(.3, 'THE LEGEND', 'red'), BK('covered', 'Covered ', 'in jewels'), sfx='fire_on')), ('But', P_('tablet_hand', BK('witness', 'We have ', 'a witness'), sfx='quill')), ('Greek', CARD('ai_priscus', 'Priscus', 'GREEK DIPLOMAT', '', 'Priscus', [(.25, 'HE WROTE IT ALL DOWN')], 'AI PICTURE', cy=.05)), ('who', Sfeast)],
 'L013': None,
 'L014': [(0, P_('priscus_table', SAY((0, 'His cup was ', 'of wood,')), AV('PRISCUS', 'HE WAS THERE', 'ai_priscus'), focus=(.4, .4), sfx='hush')), ('while', P_('cup_macro', SAY((0, 'while to the guests were given ', ''), ('goblets', '', 'goblets of gold and silver.')), AV('PRISCUS', 'HE WAS THERE', 'ai_priscus'), sfx='wood_thud'))],
 'L015': [(0, P_('attila_plain', BK('plain', 'His clothes: ', 'plain'), sfx='cloth')), ('and', M_('jester', BK('laugh', 'He did not ', 'laugh'), sfx='cheer')), ('softened', D_('son_head', .72, .45, 1.45, sfx='hush')), ('youngest', P_('son_head', BK('youngest', 'His youngest ', 'son'), sfx='lute', mv='dolly_out'))],
 'L016': [(0, P_('oracle', BK('prophet', 'A ', 'prophecy'), sfx='fire_on')), ('this', P_('boy_shadow', BK('save', 'This boy will ', 'save the family', off=-.2), sfx='hush'))],
 'L017': [(0, FA('L017', L, [('gold', 1, 'HE COULD HAVE HAD', 'gold', Y)])), ('and', FA('L017', RT, [('see', 1, 'HE LET THEM ALL SEE', 'the wood', Y)], 'warm', PCUP('see'), [('see', 'cup', 'wood_thud')], ('wood',)))],
 'L018': [(0, P_('knife_plate', sfx='knife')), ('kill', D_('knife_plate', .42, .62, 1.8, BK('kill', 'How do you ', 'kill him?', off=-.1), sfx='swordring'))],
 'L019': [('normal', 'CONT'), ('normal', P_('priscus_ride', BK('normal', 'Just a normal ', 'trip'), sfx='horse')), ('He', Kstat('He was the cover ', 'for a murder', bg=bgp('riders_grass'), dim=.24, size=126))],
 'L020': [(0, Mride), ('One', M_('city_gate', PLC('Constantinople', 'Istanbul, Turkey today'), sfx='gate')), ('guards', CARD('ai_edeco', 'Edeco', "ATTILA'S OWN BODYGUARD", '', 'Edeco', [('envoy', 'SENT TO THE PALACE AS ENVOY')], 'AI PICTURE', cy=.05))],
 'L021': [(0, P_('edeco_stare', sfx='steps_soft')), ('gold', P_('gold_ceiling', BK('gold', 'Everything was ', 'gold'), sfx='glow', mv='crane_up')), ('most', M_('jewel_hand', BK('noticed', 'Somebody ', 'noticed'), sfx='cloth'))],
 'L022': [(0, CARD('ai_chrys', .45, 'RULES FROM THE SHADOWS', '', 'Chrysaphius', [('eunuch', 'A EUNUCH AT THE PALACE'), ('had', "HE HAS THE EMPEROR'S EAR")], 'AI PICTURE', cy=.05, col=RED)), ('He', M_('dinner_three', BK('alone', 'Come to dinner, ', 'alone'), sfx='cup')), ('except', D_('dinner_three', .50, .50, 2.1, TG('interpreter', 'THE INTERPRETER', 'yellow', -.1), sfx='hush'))],
 'L023': [(0, P_('chrys_lean', BK('live', 'You could ', 'live like this'), sfx='hush')), ('Do', P_('two_cups', BK('guard', 'Do you guard ', 'his door?'), sfx='cup'))],
 'L024': [(0, P_('door_guard', sfx='steps_soft')), ('We', D_('two_cups', .5, .55, 1.6, BK('certain', 'On ', 'certain nights'), sfx='hush'))],
 'L025': [(0, P_('chrys_cold', BK('kill', '', 'Kill him.', off=.0), sfx='hush')), ('Come', P_('knife_bread', BK('rich', 'Rich ', 'for life'), sfx='knife'))],
 'L026': [(0, FA('L026', L, [('hired', 1, 'ROME HAD JUST HIRED', 'his bodyguard', RED)], 'red', PIC('knife_bread', 'bodyguard'), [('bodyguard', 'photo', 'paper_pin')], ('murder',))), ('While', FA('L026', RT, [('discussing', 1, 'WHILE IT WAS', 'talking peace', Y)], 'red'))],
 'L027': [(0, P_('purses', BK('agreed', 'He ', 'agreed'), sfx='coins', mv='dolly_out')), ('fifty', Cnt('THE PRICE OF A KING', 50, 'POUNDS OF GOLD', 'fifty', bg=bgp('purses'), dim=.22, dc=.7)), ('to', D_('purses', .52, .72, 1.7, BK('share', 'To share ', 'with his men'), sfx='coins'))],
 'L028': [(0, M_('envoys_bags', sfx='rustle')), ('Attila', P_('attila_count', BK('asked', 'He always ', 'asked'), sfx='pearl')), ('presents', D_('envoys_bags', .38, .72, 1.9, BK('how', 'Who paid you, ', 'and how much?'), sfx='coins'))],
 'L029': [(0, Mwait), ('and', CARD('ai_theo', 'Theodosius', 'THE EMPEROR HIMSELF', 'Theodosius ', 'the Second', [], 'AI PICTURE', cy=.05)), ('approved', P_('emperor_seal', BK('approved', 'He ', 'approved it'), sfx='stamp'))],
 'L030': [(0, M_('riders_grass', TG(.3, 'PRISCUS, IN BLUE'), BK('murderers', 'Riding with ', 'the murderers'), sfx='horse')), ('Nobody', D_('riders_grass', .50, .34, 2.0, BK('told', 'Nobody ', 'told him'), sfx='hush'))],
 'L031': [(0, P_('camp_fires', BK('handful', 'Only ', 'a handful knew'), sfx='drum', mv='dolly_in'))],
 'L032': [('And', 'CONT'), ('And', D_('ch_tent', .50, .52, 1.75, BK('wrong', 'Something ', 'was wrong'), sfx='heartbeat'))],
 'L033': [(0, P_('attila_rage', sfx='roar')), ('in', P_('interp_fear', BK('everyone', 'In front ', 'of everyone'), CHP('ai_interp', 'THE INTERPRETER', "HE WAS AT THAT DINNER"), sfx='hush')), ("I'd", M_('stake_birds', BK('birds', 'He would feed him ', 'to the birds'), sfx='crow')), ('he', D_('stake_birds', .22, .30, 1.8, BK('envoys', 'If envoys ', "weren't protected"), sfx='f_wind'))],
 'L034': [(0, Kstat('He ', 'knew.', bg=bgp('b_shadow'), dim=.30, size=260, hit='boom')), ('As', Mrew), ('told', P_('edeco_kneel', BK('everything', 'He told him ', 'everything', off=-.1), sfx='hush'))],
 'L035': [(0, FA('L035', L, [('offered', 1, 'HE WAS OFFERED', 'a fortune', Y)], 'warm', PBAG('fortune'), [('fortune', 'bag', 'coins')])), ('had', FA('L035', RT, [('given', 1, 'AND HE GAVE', 'the plot away', RED)], 'red', punch=('given',)))],
 'L036': [(0, P_('veil_fold', BK("don't", 'We ', "don't know why"), sfx='cloth')), ('Maybe', Xfolds)],
 'L037': [(0, P_('market_shut', BK('kill', 'He did not ', 'kill anyone'), sfx='f_wind')), ('could', Xlaw), ('Then', M_('interp_leave', sfx='horse')), ('back', P_('trap_grass', BK('gold', 'Go and ', 'fetch the gold', off=-.2), sfx='cage'))],
 'L038': [(0, FA('L038', L, [('bag', 1, 'WHY BRING', 'a bag of gold?', Y)])), ('If', FA('L038', RT, [], 'warm', subtrap, [('trap', 'trap', 'cage'), ('subscribe', 'subscribe', 'pop')]))],
 'L039': [(0, Sbag)],
 'L040': [(0, M_('b_flap', sfx='cloth')), ('They', P_('b_knot', sfx='knife')), ('tip', M_('b_spill', sfx='coins'))],
 'L041': [(0, P_('b_shadow', sfx='hush', focus=(.6, .45))), ('asks', P_('b_coin', sfx='pearl'))],
 'L042': [(0, P_('b_throat', sfx='hush')), (('For', 2), P_('b_son', sfx='horse', focus=(.35, .4)))],
 'L043': [(0, P_('b_rise', SAY((0, 'You will escape justice ', 'no longer')), sfx='cup')), ('with', P_('b_eyes', SAY((0, '', 'with your tricks!')), sfx='hush'))],
 'L044': [(0, P_('b_fist', sfx='coins')), ('Talk', P_('b_shadows', sfx='sword', focus=(.45, .4)))],
 'L045': [(0, M_('b_knees', sfx='rustle')), ('everything', P_('b_hand', sfx='hush'))],
 'L046': [(0, M_('throne_bag', PLC('Constantinople', "The emperor's palace, Istanbul today"), sfx='steps')), ('with', P_('bag_neck', BK('same', 'The same ', 'bag'), sfx='rope')), ('Roman', CARD('ai_orestes', 'Orestes', "ATTILA'S ROMAN SECRETARY", '', 'Orestes', [], 'AI PICTURE', cy=.05)), ('Do', P_('emperor_face', BK('recognise', 'Do you ', 'recognise this?'), sfx='hush'))],
 'L047': [(0, P_('emperor_rings', sfx='steps_soft')), ('Attila', D_('emperor_rings', .42, .42, 1.7, sfx='hush'))],
 'L048': [(0, P_('attila_seat', SAY((0, 'Theodosius is the son of ', 'a nobly born father.'), (('So'), 'So ', 'am I.')), AV('ATTILA', 'HIS MESSAGE'), focus=(.5, .4), sfx='hush')), ('I', P_('emperor_listen', SAY((0, 'I have preserved ', 'my noble lineage,')), AV('ATTILA', 'HIS MESSAGE'), mv='dolly_out', sfx='hush')), ('but', P_('attila_close', SAY((0, 'but Theodosius ', 'has not.')), AV('ATTILA', 'HIS MESSAGE'), sfx='drum'))],
 'L049': [(0, P_('emperor_kneel', BK('tribute', 'He ', 'pays me'), sfx='hush', mv='truck_left')), ("he's", P_('chain_crown', BK('slave', 'So he is ', 'my slave'), sfx='chain_in')), ('slave', D_('emperor_kneel', .5, .62, 1.7, BK('plot', "A slave shouldn't ", 'plot'), sfx='hush'))],
 'L050': [(0, P_('bag_two', BK('buy', 'He ', 'bought his life', off=.2), sfx='coins')), ('for', M_('boy_runs', BK('fifty', 'For another ', '50 pounds', off=-.1), sfx='steps_run'))],
 'L051': [(0, FA('L051', L, [('never', 1, 'HE NEVER DREW', 'his sword', Y)])), ('just', FA('L051', RT, [('own', 1, 'HE SENT HIM BACK', 'his own bag', RED)], 'red', PBAG('own'), [('own', 'bag', 'rope')]))],
 'L052': [(0, P_('bag_empty', BK('missed', 'They ', 'missed'), sfx='rope')), ('But', D_('bag_empty', .66, .45, 1.7, BK('enemies', 'More ', 'enemies'), sfx='door'))],
 'L053': [('sent', 'CONT'), ('sent', D_('ch_ring', .60, .50, 1.6, BK('ring', 'A princess, ', 'a ring', off=-.1), sfx='pearl'))],
 'L054': [(0, CARD('ai_honoria', 'Honoria', 'A PRINCESS OF THE WEST', '', 'Honoria', [('empire', "THE WESTERN EMPEROR'S SISTER")], 'AI PICTURE', cy=.05)), ('She', P_('honoria_push', PLC('Ravenna', 'Italy, the Western court'), BK('forced', 'Forced to ', 'marry'), sfx='steps_soft')), ('and', Mring)],
 'L055': [(0, P_('attila_ring', BK('proposal', 'To him: ', 'a proposal'), sfx='pearl')), ('As', Mhalf)],
 'L056': [(0, Sring), ('On', Mfrance), ('Romans', M_('shieldwall', BK('together', 'Romans and Goths ', 'together'), sfx='f_clash')), ('one', D_('shieldwall', .32, .52, 1.6, BK('bloodiest', 'One of the ', 'bloodiest'), sfx='f_warcry'))],
 'L057': [(0, Mitaly), ('Pope', M_('pope_meets', TG_(.84, 'POPE LEO THE FIRST', .2), PLC('Northern Italy', 'The river Mincio'), sfx='bell')), ('and', D_('pope_meets', .72, .45, 1.6, BK('turned', 'He ', 'turned back'), sfx='gallop')), ('Hunger', M_('hunger_camp', BK('disease', 'Hunger and ', 'disease', off=-.3), sfx='f_wind'))],
 'L058': [(0, Kstat('A new ', 'emperor', bg=bgp('const_night'), dim=.30, kick='CONSTANTINOPLE, 450')), ('tough', CARD('ai_marcian', 'Marcian', 'THE NEW EMPEROR', '', 'Marcian', [(.4, 'A TOUGH OLD SOLDIER')], 'AI PICTURE', cy=.05)), ('He', P_('marcian_stop', BK('stopped', 'He ', 'stopped paying'), sfx='slam')), ('All', M_('scale_crash', BK('All', '', 'All of it.', off=.0), sfx='slam'))],
 'L059': [(0, FA('L059', L, [('threatened', 1, 'HE WOULD COME BACK AND', 'destroy him', RED)], 'red')), ('That', FA('L059', RT, [('453', 1, 'THE PLAN FOR', 'this year', Y)], 'red', PDATE('453'), [('453', 'page', 'paper_pin'), (('453', 1, .2), 'ring', 'marker')]))],
 'L060': [(0, D_('t_veil', .5, .3, 1.3, BK(.1, 'What ', 'stopped him?'), sfx='cloth'))],
 'L061': [('She', 'CONT'), ('She', P_('ildico_look', BK('beautiful', 'Young and ', 'beautiful'), sfx='cloth')), ('and', CARD('ai_ildico', 'Ildico', 'THE BRIDE', '', 'Ildico', [], 'AI PICTURE', cy=.05, col=RED))],
 'L062': [(0, M_('ildico_braid', TG('German', 'THE NAME SOUNDS GERMAN'), sfx='hush')), ('some', P_('burnt_village', TG('people', 'UNPROVEN', 'red'), BK('killed', 'Was it ', 'revenge?'), sfx='f_wind')), ('No', Kstat('No ancient source ', 'says so', bg=bgp('burnt_village'), dim=.26))],
 'L063': [(0, D_('feast_wild', .5, .36, 1.35, sfx='cheer')), ('He', M_('cup_fill', BK('heavy', 'Heavy ', 'with wine'), sfx='pour')), ('when', Swine)],
 'L064': [(0, M_('cup_spill', BK('dead', '', 'Dead.', off=.0, sz=190), sfx='wood_thud'))],
 'L065': [(0, FA('L065', L, [('Three', 1, 'WE HAVE', 'three suspects', Y)], 'warm', PBOARD('Three'), [('Three', 'scales', 'cage')], ('properly',)))],
 'L066': [('Around', 'CONT'), ('Around', P_('page_lamp', TG('seventy', '70 YEARS LATER'), sfx='paper')), ('official', CARD('ai_marcel', 'wrote', 'COURT CHRONICLER', '', 'Marcellinus', [('chronicle', 'CONSTANTINOPLE')], 'AI PICTURE', cy=.1))],
 'L067': [(0, P_('chron_desk', SAY((0, 'Attila, King of the Huns and ', 'ravager of the provinces'), ('Europe', '', 'of Europe,')), AV('MARCELLINUS', 'HIS CHRONICLE', 'ai_marcel'), focus=(.58, .4), sfx='quill')), ('was', M_('veil_knife', SAY((0, 'was ', 'stabbed in the night,')), AV('MARCELLINUS', 'HIS CHRONICLE', 'ai_marcel'), sfx='cloth')), ('by', P_('blade_macro', SAY((0, 'by the hand and blade ', 'of a woman.')), AV('MARCELLINUS', 'HIS CHRONICLE', 'ai_marcel'), sfx='sword'))],
 'L068': [(0, Bscale(0, 'great', 0, 1., lknife, 'SUSPECT ONE: THE BRIDE')), ('same', D_('page_lamp', .68, .50, 1.7, BK('blood', 'Others said: ', 'he vomited blood'), sfx='paper')), ('the', P_('door_men', BK('wound', 'They found ', 'no wound'), sfx='door'))],
 'L069': [(0, M_('cut_hair', BK('faces', 'They cut ', 'their own faces', off=.2), sfx='knife')), ('If', P_('bride_alone', BK('alive', 'She left ', 'alive'), sfx='hush', mv='crane_up')), ('And', Bscale(0, .3, 1., 0., None, 'SUSPECT ONE: THE BRIDE', None, [('nobody', 'NOBODY'), ('wrote', 'WROTE DOWN'), ('she', 'WHAT SHE SAID')]))],
 'L070': [(0, P_('const_night', PLC('Constantinople', 'Istanbul, Turkey today'), sfx='drum')), ('They', Bscale(1, 'gold', 0, 1., lbag, 'SUSPECT TWO: THE EMPIRE', None, [('motive', 'THE MOTIVE'), ('gold', 'THE GOLD'), ('tried', 'TRIED BEFORE')]))],
 'L071': [(0, P_('marcian_shadow', TG('scholar', 'MICHAEL BABCOCK, 2005'), BK('finished', 'Did he ', 'finish the job?'), sfx='steps_soft')), ('and', P_('erased_page', BK('cover-up', 'Was it ', 'a cover-up?', off=-.3), sfx='scrape'))],
 'L072': [(0, FA('L072', L, [('clever', 1, "IT'S A", 'clever idea', Y)])), ('But', FA('L072', RT, [('hard', 1, 'BUT THERE IS', 'no hard proof', RED)], 'warm', PCHAIN('proof'), [('proof', 'link', 'link_snap')]))],
 'L073': [(0, P_('marcian_sleep', TG('dreamed', 'AN OLD STORY'), BK('dreamed', "Marcian's ", 'dream'), sfx='hush')), ("Attila's", M_('bow_snap', st=.05, sfx='rope')), ('As', D_('marcian_sleep', .33, .50, 1.7, BK('knew', 'As if ', 'he knew'), sfx='hush'))],
 'L074': [(0, P_('bed_alone', BK('three', 'Suspect ', 'three', off=-.1), sfx='cloth'))],
 'L075': [(0, P_('priscus_door', TG('Priscus', 'FROM PRISCUS'), sfx='quill')), ('Attila', Kstat('He often had ', 'nosebleeds', bg=bgp('drip'), dim=.30)), ('That', P_('attila_sleep', sfx='hush')), ('blood', Xthroat), ('and', P_('drip', BK('drowned', 'He ', 'drowned in it', off=-.1), sfx='drip'))],
 'L076': [(0, Bscale(2, 'vein', 0, 1., lcup, 'SUSPECT THREE: HIS OWN BODY')), ('after', P_('cups_row', BK('drinking', 'Years of ', 'heavy drinking', off=-.3), sfx='cup')), ('Either', Kstat('Either way: ', 'no killer', bg=bgp('cups_row'), dim=.24))],
 'L077': [(0, FA('L077', L, [('historians', 1, 'WHAT MOST HISTORIANS SAY', 'no murder', Y)])), ('man', FA('L077', RT, [('Rome', 1, 'THE MAN', "Rome couldn't kill", Y), ('wedding', 1, 'KILLED BY HIS OWN', 'wedding wine', RED)], 'red', PCUP('finished', True), [('finished', 'cup', 'wood_thud'), ('wedding', 'drop', 'drip')]))],
 'L078': [(0, M_('riders_gather', sfx='horse')), ('men', D_('riders_gather', .42, .40, 1.6, BK('murder', 'Why mention ', 'murder?'), sfx='drum'))],
 'L079': [('circled', 'CONT'), ('circled', P_('silk_tent', sfx='gallop', focus=(.5, .5)))],
 'L080': [(0, P_('dirge_face', SAY((0, 'He fell, ', 'not by wound of the foe,')), AV('THE FUNERAL SONG', 'AS JORDANES WROTE IT', 'ai_dirge'), focus=(.65, .35), sfx='fire_on')), ('nor', M_('dirge_fire', SAY((0, 'nor by ', 'treachery of friends.')), AV('THE FUNERAL SONG', 'AS JORDANES WROTE IT', 'ai_dirge'), sfx='fire_on'))],
 'L081': [(0, Kstat('Not by the ', 'treachery of friends', bg=bgp('dirge_fire'), dim=.30, size=122)), ('Perhaps', P_('whisper_men', BK('whispers', 'They had heard ', 'whispers'), sfx='walla')), ('You', D_('whisper_men', .56, .42, 1.8, BK('deny', "You don't ", 'deny a murder'), sfx='hush')), ('unless', D_('whisper_men', .22, .42, 1.8, BK('talking', 'Unless somebody ', 'is talking', off=-.3), sfx='hush'))],
 'L082': [(0, Scoffin), ('men', M_('diggers', sfx='dig')), ('so', P_('grass_grave', BK('ever', 'The grave: ', 'never found', off=-.3), sfx='f_wind', mv='dolly_out'))],
 'L083': [(0, D_('boy_shadow', .72, .38, 1.5, BK('right', 'He was right about ', 'the fall'), sfx='fire_on')), ('His', M_('sons_fight', BK('fought', 'His sons ', 'fought'), sfx='sword')), ('subject', M_('empire_dust', sfx='blow')), ('Within', lambda d, F: Msons(d, F))],
 'L084': [(0, FA('L084', L, [('survived', 1, 'HE SURVIVED', 'Rome and assassins', Y)], 'cold')), ('Then', FA('L084', RT, [('own', 1, 'TORN DOWN BY', 'his own sons', RED)], 'cold', PIC('empire_dust', 'tore'), [('tore', 'photo', 'paper_pin')]))],
 'L085': [(0, D_('bag_neck', .5, .35, 1.4, CHP('ai_orestes', 'ORESTES', 'THE SECRETARY'), sfx='hush')), ('with', D_('throne_bag', .37, .62, 2.0, BK('bag', 'The man with ', 'the bag'), sfx='rope'))],
 'L086': [(0, P_('ch_crown', TG_(.84, 'THE YEAR 475', .2), PLC('Ravenna', 'Italy'), sfx='pearl')), ('own', P_('boy_throne', BK('boy', 'His own ', 'boy'), sfx='horn')), ('That', CARD('ai_romulus', .3, 'ORESTES HAD A SON', 'Romulus ', 'Augustulus', [('last', 'THE LAST WESTERN EMPEROR')], 'AI PICTURE', cy=.3))],
 'L087': [(0, M_('odoacer_take', CHP('ai_odoacer', 'ODOACER', 'A SOLDIER'), BK('crown', "The boy's ", 'crown', off=-.1), sfx='slam'))],
 'L088': [(0, P_('helmet_boy', TG('bodyguard', "EDECO'S HELMET"), sfx='cage')), ('Many', CARD('ai_odoacer', 'Odoacer', 'WHO WAS HIS FATHER?', '', 'Odoacer', [('son', "EDECO'S SON?")], 'AI PICTURE', cy=.05)), ('Others', Kstat('Others ', 'doubt it', bg=bgp('helmet_boy'), dim=.26))],
 'L089': [(0, FA('L089', L, [('buy', 1, 'ROME TRIED TO', 'buy a bodyguard', Y)], 'warm', PBAG('bag'), [('bag', 'bag', 'coins')])), ('later', FA('L089', RT, [('son', 1, 'AND THEN', "that bodyguard's son", RED), ('finished', 1, 'MAY HAVE FINISHED', 'the empire', RED)], 'red', PIC('crown_float', 'finished'), [('finished', 'photo', 'paper_pin')], ('son',)))],
 'L090': [(0, FA('L090', L, [('verdict', 1, 'SO,', 'the verdict', Y)], punch=('verdict',)))],
 'L091': [(0, P_('ch_scales', BK('killed', 'Who killed ', 'Attila?'), sfx='cage')), ('say', P_('wine_answer', BK('wine', 'I say: ', 'the wine', off=-.2), sfx='drip')), ('But', P_('chrys_end', BK('coldest', 'The coldest ', 'betrayal'), sfx='hush')), ('It', Xindex)],
 'L092': [(0, FA('L092', L, [('bride', 1, 'YOU MIGHT SAY', 'the bride', Y), ('empire', 1, 'OR MAYBE', 'the empire', Y)], 'warm', PBOARD('bride'), [('bride', 'scales', 'cage')])), ('Tell', FA('L092', RT, [('wrong', 1, 'TELL ME IN THE COMMENTS', "why I'm wrong", Y)], punch=('wrong',)))],
 'L093': [(0, FA('L093', L, [('queen', 1, 'NEXT: ROME WHIPS', 'a queen', Y)], 'red')), ('She', M_('tease_boudica', BK('cities', 'She burns ', 'three cities', off=-.2), sfx='fire_on')), ('Boudica', FA('L093', RT, [('Boudica', 1, 'NEXT', 'Boudica', RED)], 'red', punch=('Boudica',)))],
}
