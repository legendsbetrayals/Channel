"""effects for heavy moments (Hassan, 29 Dec 2026): red light over the whole picture, blood on the lens, a blade across the frame, a blow, a heartbeat.
Stylised only: no wounds, no bodies. Each one is a (function(t, frame), events) pair, t is whole-video time."""
import math, numpy as np, cv2
from plan54 import W, H, ramp, eout, ease
_S = {}
_yy, _xx = np.mgrid[:H, :W].astype(np.float32)
CAPW = np.clip((.40 - np.abs(_xx / W - .5)) / .10, 0, 1) * np.clip((_yy / H - .72) / .07, 0, 1) * np.clip((.985 - _yy / H) / .04, 0, 1)      # the place of the captions: ice and fire stay out of it
def words_of(un):
    """the caption letters (white or yellow) inside a picture, so an effect can go behind them"""
    b, g, r = un[..., 0], un[..., 1], un[..., 2]; return np.clip(np.maximum(np.minimum(np.minimum(b, g), r) - 205, (np.minimum(r, g) - b - 95) * (g > 120)) / 30, 0, 1) * CAPW
def splat(seed, big=1.):
    """a splash seen on the lens: a torn core, fingers and drops thrown outwards, fine spray. returns colour (BGR) and alpha"""
    if (seed, big) in _S: return _S[(seed, big)]
    r = np.random.RandomState(seed); m = np.zeros((H, W), np.uint8); side = seed % 2; cx, cy = (W * (.20 if side else .80), H * r.uniform(.24, .44)); A = r.uniform(.1, .5) if side else math.pi - r.uniform(.1, .5)
    drop = lambda x, y, q, an=0, st=1.: cv2.ellipse(m, (int(x * 8), int(y * 8)), (int(max(1, q * st) * 8), int(max(1, q) * 8)), math.degrees(an), 0, 360, 255, -1, cv2.LINE_AA, 3)
    for _ in range(70): a = r.uniform(0, 6.283); d = abs(r.normal(0, 62)) * big; drop(cx + d * 1.25 * math.cos(a), cy + d * math.sin(a), r.uniform(6, 34) * big, a, r.uniform(1, 1.7))                # the core: many small torn pieces, holes stay open
    for _ in range(64):                                                                             # fingers: a tapering line that breaks into drops
        a = r.uniform(0, 6.283) if r.rand() < .35 else A + r.normal(0, .55); L = big * (r.uniform(60, 240) if r.rand() < .5 else r.uniform(200, 1050)); w = r.uniform(3, 12) * big; g = r.uniform(20, 130); n = max(8, int(L / 7))
        for u in np.linspace(.05, 1, n):
            if u > .45 and r.rand() < .45 + .4 * u: continue
            drop(cx + L * u * math.cos(a), cy + L * u * math.sin(a) + g * u * u, w * (1 - .75 * u) * r.uniform(.6, 1.15), a, 1.6)
        drop(cx + L * math.cos(a), cy + L * math.sin(a) + g, w * r.uniform(.5, 1.25), a, r.uniform(1, 2.2))
    for _ in range(int(420 * big)): a = A + r.normal(0, .95); L = 60 + abs(r.normal(0, 640)) * big; drop(cx + L * math.cos(a), cy + L * math.sin(a), r.choice([.8, 1.2, 1.6, 2.2, 3.2, 5.]), a, 1.4)
    for x in cx + r.normal(0, 55, 4): L = r.uniform(120, 330) * big; [drop(x + 3 * math.sin(k * 5), cy + L * k, (7 - 4 * k) * big) for k in np.linspace(0, 1, 60)]; drop(x, cy + L, 7 * big)      # drips
    f = cv2.GaussianBlur(m, (0, 0), .9).astype(np.float32) / 255; q = cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32) / 255; no = cv2.resize(r.rand(H // 40, W // 40).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); th = np.clip(q * 1.1 + (no - .5) * .35, 0, 1)
    gy = cv2.GaussianBlur(np.roll(m, 4, 0), (0, 0), 2.5).astype(np.float32) / 255; hl = np.clip(f - gy, 0, 1) * np.clip(q * 1.6 - .5, 0, 1) * (no > .55)                       # a thin wet glint here and there
    c = np.float32([16, 10, 150]) * (1 - th)[..., None] + np.float32([8, 4, 62]) * th[..., None] + np.float32([90, 80, 150]) * (hl * .5)[..., None]; _S[(seed, big)] = (c, (f * (.80 + .20 * th))[..., None]); return _S[(seed, big)]
def blood(t0, seed=3, big=1., hold=1.15):
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > hold + .6: return
        c, a = splat(seed, big); k = min(1, .45 + u / .07) if u < .07 else 1; g = 1 - ease(max(0, (u - hold) / .6)); z = 1.10 - .10 * eout(min(1, u / .10)); dy = 26 * max(0, u - .1)
        if z > 1.001: M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]); c, a = cv2.warpAffine(c, M, (W, H)), cv2.warpAffine(a, M, (W, H))[..., None]
        M = np.float32([[1, 0, 0], [0, 1, dy]]); d = cv2.warpAffine(a, M, (W, H))[..., None] * .9 if dy > 1 else a; a = np.maximum(a, d) * k * g * .93; c = np.where(c.max(2, keepdims=True) < 40, np.float32([12, 8, 100]), c); fr[:] = fr * (1 - a) + c * a
    return fn, [(t0, 'fx:blood', 'blood')], t0 - .01, t0 + hold + .62
def red(t0, d=1.1, k=.62, hit='subdrop'):
    """the whole screen turns light red on the blow and falls back"""
    def fn(t, fr):
        u = (t - t0) / d
        if u < 0 or u > 1: return
        a = k * min(1, (t - t0) / .05) * (1 - ease(u)); g = fr.mean(2, keepdims=True); fr[:] = fr * (1 - a) + (g * np.float32([.22, .20, .95]) + np.float32([26, 22, 120])) * a
    return fn, [(t0, 'fx:red', hit)], t0 - .01, t0 + d + .02
def slash(t0, sg=1, spray=True):
    """a blade crosses the frame: a bright thin line, then a thrown red line"""
    r = np.random.RandomState(int(t0 * 10) % 997); n = 90; P = r.rand(n, 3)
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > .75: return
        a, b = np.array([W * (.08 if sg > 0 else .92), H * .92]), np.array([W * (.92 if sg > 0 else .08), H * .06]); e = eout(min(1, u / .10)); p = a + (b - a) * e; s = a + (b - a) * max(0, (u - .05) / .12 if u < .17 else 1); nrm = np.array([-(b - a)[1], (b - a)[0]]); nrm = nrm / np.hypot(*nrm)
        if u < .22: g = np.zeros((H // 2, W // 2, 3), np.uint8); w = max(1, int(5 * (1 - u / .22))); cv2.line(g, tuple(int(v / 2) for v in s), tuple(int(v / 2) for v in p), (255, 250, 245), w, cv2.LINE_AA); fr += cv2.resize(cv2.addWeighted(g, 1, cv2.GaussianBlur(g, (0, 0), 7), 1.6, 0), (W, H)).astype(np.float32) * (1 - u / .22)
        if spray and u > .06:
            o = np.zeros((H, W), np.uint8); v = u - .06
            for q, w, z in P: c = a + (b - a) * q + nrm * (z - .5) * 60 + nrm * (z - .5) * 900 * v * (1 - v * .6); cv2.circle(o, (int(c[0]), int(c[1] + 420 * v * v)), int(2 + 8 * w * w), 255, -1, cv2.LINE_AA)
            m = o[..., None].astype(np.float32) / 255 * (1 - ease(max(0, (u - .3) / .45))) * .9; fr[:] = fr * (1 - m) + np.float32([16, 12, 128]) * m
    return fn, [(t0, 'fx:slash', 'slash')], t0 - .01, t0 + .77
def shake(t0, k=22, d=.45, snd='blowhit'):
    def fn(t, fr):
        u = t - t0
        if 0 <= u < d: q = k * (1 - u / d) ** 2; z = 1 + 2.2 * q / W * 2; fr[:] = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z) + q * math.sin(u * 88)], [0, z, H / 2 * (1 - z) + q * .8 * math.cos(u * 71)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return fn, ([(t0, 'fx:shake', snd)] if snd else []), t0 - .01, t0 + d + .02
def dread(t0, t1, beat=.84):
    """the edges close in red with a heartbeat"""
    yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); D = np.sqrt(((xx * 8 - W / 2) / (W * .62)) ** 2 + ((yy * 8 - H / 2) / (H * .72)) ** 2)
    def fn(t, fr):
        if not t0 <= t <= t1: return
        p = math.exp(-(((t - t0) % beat) / .26) ** 2); m = cv2.resize(np.clip((D - .52 + .12 * p) * 1.7, 0, 1), (W, H))[..., None] * eout(ramp(t, t0, .4)) * min(1, (t1 - t) / .25) * .85; fr[:] = fr * (1 - m) + np.float32([16, 10, 124]) * m
    return fn, [(t0 + beat * i, 'fx:heartbeat', 'heartbeat') for i in range(max(1, int((t1 - t0) / beat)))], t0, t1
def drain(t0, t1):
    """the colour leaves the picture"""
    def fn(t, fr):
        if t0 <= t <= t1: a = .85 * ease(ramp(t, t0, .7)) * min(1, (t1 - t) / .2); fr[:] = fr * (1 - a) + fr.mean(2, keepdims=True) * np.float32([.98, .92, .90]) * a
    return fn, [(t0, 'fx:drain', 'subdrop')], t0, t1

# ---- big moments that are not killings (Hassan, 30 Dec 2026): each one is made for its own line and has its own real sound
def _edge(seed, amp=1., n=H + 40):
    """a torn vertical edge: several sizes of steps on top of each other"""
    r = np.random.RandomState(seed); y = np.zeros(n)
    for wl, a in ((420, 60), (170, 30), (60, 14), (22, 7), (7, 3)): k = n // wl + 3; y += np.interp(np.arange(n), np.arange(k) * wl, r.uniform(-a, a, k))
    return y * amp
def tear(t0, t1, under, seed=4):
    """the picture is ripped in two from top to bottom, and the next picture is already behind it"""
    e = _edge(seed); fib = np.abs(_edge(seed + 1, .16)) + 5; yy, xx = np.mgrid[:H, :W].astype(np.float32); E = (W * .5 + e[:H]).astype(np.float32)[:, None]; Fb = fib[:H].astype(np.float32)[:, None]; N = np.random.RandomState(9).uniform(205, 250, (H, W, 1)).astype(np.float32)
    def fn(t, fr):
        u = t - t0
        if u < 0 or t >= t1: return
        D_ = t1 - t0; run = eout(min(1, u / (D_ * .55))) * (H + 260); v = min(1, u / D_); g = 90 * eout(min(1, v * 1.8)) + (W * .5 + 160) * max(0, (v - .45) / .55) ** 2.2; o = np.clip((run - yy[:, :1]) / 260, 0, 1) * g                            # half the gap at every height
        s = fr.copy(); L = cv2.remap(s, xx + o, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); R = cv2.remap(s, xx - o, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = np.clip(E - o - xx, 0, 1)[..., None]; b = np.clip(xx - E - o, 0, 1)[..., None]
        back = under(u) * (.55 + .45 * v); fr[:] = back * (1 - a - b) + L * a + R * b
        w = np.minimum(Fb, o * .5); p = (np.clip(xx - (E - o - w * 1.3), 0, 1) * a[..., 0])[..., None]; q = (np.clip((E + o + w) - xx, 0, 1) * b[..., 0])[..., None]; m = p + q; fr[:] = fr * (1 - m) + N * m                                                    # white paper fibre on both edges
    return fn, [(t0, 'hero:tear', 'riphero')], t0 - .01, t1
def lens(t0, col, seed, big, hold, snd, dark=.4):
    """something wet hits the lens (mud, ink): same drops as the blood, in the colour of the scene"""
    c0 = np.float32(col)
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > hold + .6: return
        c, a = splat(seed, big); k = min(1, .45 + u / .07); g = 1 - ease(max(0, (u - hold) / .6)); z = 1.12 - .12 * eout(min(1, u / .10)); M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z) + 22 * max(0, u - .1)]]); a = cv2.warpAffine(a, M, (W, H))[..., None] * k * g * .95; sh = np.clip(cv2.warpAffine(c, M, (W, H)).max(2, keepdims=True) / 150, dark, 1.25); fr[:] = fr * (1 - a) + c0 * sh * a
    return fn, [(t0, 'hero:' + snd, snd)], t0 - .01, t0 + hold + .62
def frost(t0, t1, hole=None):
    """ice grows over the glass from the edges: feathers of frost, cold blue light"""
    yy, xx = np.mgrid[:H, :W].astype(np.float32); r = np.random.RandomState(12); m = np.zeros((H, W), np.uint8)
    def fern(x, y, a, L, k):
        n = int(L / 9)
        for i in range(n):
            x2, y2 = x + 9 * math.cos(a), y + 9 * math.sin(a); cv2.line(m, (int(x * 8), int(y * 8)), (int(x2 * 8), int(y2 * 8)), int(150 + 105 * r.rand()), max(1, int(3 * (1 - i / n) * (.5 if k else 1)) + 1), cv2.LINE_AA, 3); x, y = x2, y2; a += r.normal(0, .035)
            if k < 2 and i > 1 and i % 2 == 0: [fern(x, y, a + s * r.uniform(.7, 1.0), (L - i * 9) * r.uniform(.28, .42), k + 1) for s in (-1, 1)]
    for _ in range(58): s = r.randint(4); q = r.rand(); x, y = ((q * W, -5), (q * W, H + 5), (-5, q * H), (W + 5, q * H))[s]; fern(x, y, math.atan2(H / 2 - y, W / 2 - x) + r.normal(0, .5), r.uniform(200, 480), 0)
    if hole: m = (m * (1 - cv2.GaussianBlur((((xx / W - hole[0]) / hole[2]) ** 2 + ((yy / H - hole[1]) / hole[3]) ** 2 < 1).astype(np.float32), (0, 0), 24))).astype(np.uint8)      # the face stays free of ice
    if hole and len(hole) > 4: m[int(.02 * H):int(.24 * H), :int(.40 * W)] = (m[int(.02 * H):int(.24 * H), :int(.40 * W)] * .12).astype(np.uint8)      # nor the name chip
    f = m.astype(np.float32) / 255; hz = cv2.GaussianBlur(f, (0, 0), 14); D = np.maximum(np.abs(xx - W / 2) / (W / 2), np.abs(yy - H / 2) / (H / 2)) + cv2.resize(r.rand(14, 24).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .16
    def fn(t, fr):
        if not t0 <= t <= t1: return
        u = eout(min(1, (t - t0) / 1.3)); fr_ = 1.12 - .74 * u; k = min(1, (t1 - t) / .3); a = np.clip((D - fr_) / .10, 0, 1); al = np.clip(f * .95 + hz * .75, 0, .92) * a * k * (1 - .93 * CAPW); cold = .55 * u * k; g = fr.mean(2, keepdims=True); fr[:] = fr * (1 - cold) + g * np.float32([1.18, 1.0, .82]) * cold; fr[:] = fr * (1 - al[..., None]) + np.float32([252, 240, 224]) * al[..., None]
    return fn, [(t0, 'hero:frost', 'freeze')], t0 - .01, t1
def burn(t0, t1):
    """the frame burns from the edges inward: black char, a glowing rim, sparks"""
    r = np.random.RandomState(31); yy, xx = np.mgrid[:H, :W].astype(np.float32); no = sum(cv2.resize(r.rand(int(9 * q) + 2, int(16 * q) + 2).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / q for q in (1, 2.2, 5, 11)); no = (no - no.mean()) / no.std(); D = np.minimum(np.minimum(xx, W - xx) / (W * .5), np.minimum(yy, H - yy) / (H * .5)) + no * .07; P_ = r.rand(130, 5)
    D = D + CAPW * .5
    def fn(t, fr):
        if not t0 <= t <= t1: return
        u = t - t0; k = min(1, (t1 - t) / .22); e = (-.12 + .52 * eout(min(1, u / max(.6, t1 - t0)))) * k - .12 * (1 - k); q = (D - e) * 1.; ch = np.clip(1 - q / .02, 0, 1)[..., None]; fl = 1 + .18 * math.sin(u * 31) + .12 * math.sin(u * 53); rim = np.exp(-(q / .018) ** 2) * fl; glow = np.exp(-np.clip(q, 0, None) / .10) * .8 * fl
        fr[:] = fr * (1 - ch) + np.float32([6, 7, 10]) * ch; fr += (np.float32([20, 120, 255]) * rim[..., None] * 1.1 + np.float32([4, 58, 210]) * (glow * (1 - ch[..., 0]))[..., None])
        o = np.zeros((H // 2, W // 2, 3), np.uint8)
        for a, b, c, d, z in P_: v = (u * (.5 + c) + d) % 1.2; x = (a * W + 60 * math.sin(v * 6 + z * 9)) / 2; y = (H - v * H * 1.05) / 2; cv2.circle(o, (int(x), int(y)), 1 + int(2.4 * z * z), (60, 170, 255), -1, cv2.LINE_AA)
        fr += cv2.resize(cv2.addWeighted(o, 1, cv2.GaussianBlur(o, (0, 0), 4), 1.5, 0), (W, H)).astype(np.float32) * min(1, u / .3) * k
    return fn, [(t0, 'hero:burn', 'burnhero')], t0 - .01, t1
def shatter(t0, hold=.35, fall=.85, seed=6):
    """the picture cracks like glass, holds one breath, then the pieces fall"""
    r = np.random.RandomState(seed); cx, cy = W * .5, H * .48; A = np.sort(np.linspace(0, 6.283, 15)[:-1] + r.uniform(-.14, .14, 14)); R_ = (0, 130, 330, 640, 1300); J = r.uniform(.82, 1.18, (14, 5)); pt = lambda i, j: (cx + R_[j] * J[i % 14, j] * math.cos(A[i % 14]), cy + R_[j] * J[i % 14, j] * math.sin(A[i % 14])); poly = []
    for i in range(14):
        for j in range(4): poly.append(np.float32([pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]))
    V_ = [(r.uniform(-1, 1), r.uniform(.6, 1.4), r.uniform(-.5, .5), r.uniform(0, .18)) for _ in poly]; lay_ = {}
    def cracks(u):
        m = np.zeros((H, W), np.uint8)
        for k, p in enumerate(poly):
            if u > .02 + .022 * (k % 4): cv2.polylines(m, [np.int32(p * 8)], True, 255, 2, cv2.LINE_AA, 3)
        return m.astype(np.float32)[..., None] / 255
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > hold + fall: return
        c = cracks(u); s = fr.copy()
        if u < hold: k = np.roll(c, 3, 1); fr[:] = np.clip(s * (1 - .35 * k) + c * 190, 0, 255); f = math.exp(-u / .05); fr += 60 * f; return
        v = u - hold; out = np.zeros_like(fr) + np.float32([10, 8, 12]); g = 1 - v / fall; new = s                                 # the same shot goes on underneath, darker
        out = new * (.30 + .70 * ease(min(1, v / fall)))
        for (vx, vy, w, d), p in zip(V_, poly):
            q = max(0, v - d); ce = p.mean(0); an = w * q * 1.6; zc = 1 - .25 * q; M = np.float32([[zc * math.cos(an), -zc * math.sin(an), 0], [zc * math.sin(an), zc * math.cos(an), 0]]); M[:, 2] = ce + [vx * 120 * q, 60 * vy * q + 1500 * vy * q * q] - M[:, :2] @ ce; pp = p @ M[:, :2].T + M[:, 2]; x0, y0 = np.maximum(0, np.floor(pp.min(0))).astype(int); x1, y1 = np.minimum((W, H), np.ceil(pp.max(0)) + 1).astype(int)
            if x1 <= x0 or y1 <= y0: continue
            Mo = M.copy(); Mo[:, 2] -= (x0, y0); mk = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(mk, [np.int32((pp - (x0, y0)) * 8)], 255, cv2.LINE_AA, 3); im = cv2.warpAffine(s, Mo, (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REFLECT); cv2.polylines(im, [np.int32((pp - (x0, y0)) * 8)], True, (255, 250, 245), 3, cv2.LINE_AA, 3); a = mk[..., None].astype(np.float32) / 255 * min(1, g * 2.5); out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + im * (.9 + .25 * abs(w)) * a
        fr[:] = np.clip(out, 0, 255)
    return fn, [(t0, 'hero:shatter', 'shatter')], t0 - .01, t0 + hold + fall
def gold(t0, d=2.2, c=(.5, .5)):
    """a burst of gold light and dust for a triumph"""
    r = np.random.RandomState(44); n = 420; A = r.uniform(0, 6.283, n); S_ = r.gamma(2.2, 260, n); Z = r.rand(n); yy, xx = np.mgrid[:H // 4, :W // 4].astype(np.float32); cx, cy = W * c[0], H * c[1]; R2 = np.hypot(xx * 4 - cx, yy * 4 - cy); th = np.arctan2(yy * 4 - cy, xx * 4 - cx); ray = (np.cos(th * 13 + 1) * np.cos(th * 7 - 2) + 1) / 2
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > d: return
        k = math.exp(-u / .42); L = cv2.resize(np.exp(-R2 / (260 + 900 * eout(min(1, u / .5)))) * (.55 + .45 * ray), (W, H))[..., None]; fr += np.float32([60, 170, 250]) * L * k * .9; o = np.zeros((H // 2, W // 2, 3), np.uint8); q = 1 - math.exp(-u * 2.6); fd = 1 - ease(max(0, (u - d * .55) / (d * .45)))
        for a, s, z in zip(A, S_, Z): x, y = cx + s * q * 1.5 * math.cos(a), cy + s * q * math.sin(a) + 70 * u * u * (.4 + z); tw = .45 + .55 * abs(math.sin(u * (5 + 9 * z) + z * 30)); cv2.circle(o, (int(x * 4), int(y * 4)), int(8 * (1 + 2.6 * z ** 4)), (int(70 * tw), int(190 * tw), int(255 * tw)), -1, cv2.LINE_AA, 3)
        fr += cv2.resize(cv2.addWeighted(o, 1, cv2.GaussianBlur(o, (0, 0), 5), 1.3, 0), (W, H)).astype(np.float32) * fd
    return fn, [(t0, 'hero:gold', 'goldhero')], t0 - .01, t0 + d

# ---- video 54, Attila: made for this story
def splinters(t0, d=.95, c=(.50, .46), seed=5):
    """the door breaks: shards of dark wood fly past the lens, dust behind them"""
    r = np.random.RandomState(seed); n = 74; A = r.uniform(0, 6.283, n); S_ = r.uniform(500, 2300, n); L = r.uniform(26, 210, n) * r.uniform(.4, 1, n); w = r.uniform(5, 26, n); sp = r.uniform(-9, 9, n); z = r.uniform(.6, 2.2, n); col = [np.float32([28, 44, 70]) * r.uniform(.5, 1.7) for _ in range(n)]
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > d: return
        k = 1 - ease(max(0, (u - d * .6) / (d * .4))); o = np.zeros((H, W, 3), np.uint8); m = np.zeros((H, W), np.uint8)
        for a, s, l, q, v, g, cl in zip(A, S_, L, w, sp, z, col):
            x, y = W * c[0] + s * u * math.cos(a) * 1.3, H * c[1] + s * u * math.sin(a) * .8 + 620 * u * u; b = a + v * u; e = 1 + g * u; dx, dy = np.array([math.cos(b), math.sin(b)]) * l * e, np.array([-math.sin(b), math.cos(b)]) * q * e * .5; p = np.array([x, y]); pts = np.int32((np.array([p - dx - dy * .3, p - dx * .2 - dy, p + dx, p + dx * .4 + dy, p - dx * .7 + dy * .8])) * 8); cv2.fillPoly(o, [pts], cl.tolist(), cv2.LINE_AA, 3); cv2.fillPoly(m, [pts], 255, cv2.LINE_AA, 3); cv2.polylines(o, [pts[1:3]], False, (cl * 1.9 + 14).tolist(), 2, cv2.LINE_AA, 3)
        f = cv2.GaussianBlur(m, (0, 0), 1.6).astype(np.float32)[..., None] / 255 * k; fr[:] = fr * (1 - f) + cv2.GaussianBlur(o, (0, 0), 1.2).astype(np.float32) * f
    return fn, [(t0, 'hero:splinters', 'splinter')], t0 - .01, t0 + d
def arrows(t0, d=2.0, seed=8):
    """a storm of arrows crosses the frame; the near ones are long dark shafts out of focus"""
    r = np.random.RandomState(seed); P_ = [(r.uniform(0, d - .55), r.uniform(-.45, .6), r.uniform(-.25, .5), r.uniform(1.4, 2.2) if r.rand() < .7 else r.uniform(2.4, 3.6)) for _ in range(80)]
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > d: return
        far, near = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        for a, x0, y0, z in P_:
            v = (u - a) / (.55 / (.7 + .3 * z))
            if not 0 <= v <= 1: continue
            x, y = (x0 + 1.15 * v) * W, (y0 - .20 + .75 * v * (.55 + .45 * v)) * H; an = math.atan2(.75 * H * (.55 + .9 * v), 1.15 * W); L = 120 * z; dx, dy = math.cos(an), math.sin(an); m = near if z > 2.3 else far; q = lambda k, s=0: (int((x - dx * k - dy * s) * 8), int((y - dy * k + dx * s) * 8))
            cv2.line(m, q(0), q(L), 255, max(2, int(3 * z)), cv2.LINE_AA, 3); cv2.fillPoly(m, [np.int32([q(-16 * z), q(4 * z, 6 * z), q(4 * z, -6 * z)])], 255, cv2.LINE_AA, 3); [cv2.line(m, q(L - 4 * z), q(L + 14 * z, s * 8 * z), 255, max(1, int(2 * z)), cv2.LINE_AA, 3) for s in (-1, 1)]
        for m, b, k in ((far, .8, .88), (near, 4.5, .92)): f = cv2.GaussianBlur(m, (0, 0), b).astype(np.float32)[..., None] / 255 * k; fr[:] = fr * (1 - f) + np.float32([14, 16, 20]) * f; fr += np.clip(np.roll(f, (-4, 0), (0, 1)) - f, 0, 1) * np.float32([120, 160, 190]) * .8
    return fn, [(t0, 'hero:arrows', 'arrowstorm')], t0 - .01, t0 + d
def crack(t0, t1, seed=3, c=(.5, .42), keep=None):
    """stone cracks run across the picture from one point, with a thin light in them; the marble throne world of the emperor splits"""
    r = np.random.RandomState(seed); br = []
    def grow(x, y, a, L, k, st):
        p = [(x, y)]; n = int(L / 26)
        for i in range(n):
            b = a + r.uniform(-.75, .75); a += r.normal(0, .10); x, y = x + 26 * math.cos(b), y + 26 * math.sin(b); p.append((x, y))
            if k < 2 and r.rand() < .10: grow(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.1), (L - i * 26) * .55, k + 1, st + i * .012)
        br.append((np.float32(p), 6.5 - 2.2 * k, st))
    if keep is not None: K = np.ones((H, W), np.float32); cv2.fillPoly(K, [np.int32(np.float32(keep) * [W, H])], 0.); K = cv2.GaussianBlur(K, (0, 0), 7)      # the person stands in front of the cracks
    for a in np.linspace(0, 6.283, 9)[:-1]: grow(W * c[0], H * c[1], a + r.uniform(-.3, .3), r.uniform(700, 1250), 0, 0.)
    def fn(t, fr):
        u = t - t0
        if u < 0 or t > t1: return
        k = min(1, (t1 - t) / .2); m = np.zeros((H, W), np.uint8)
        for p, w, st in br:
            n = int(np.clip((u - st) / .30, 0, 1) * (len(p) - 1))
            if n > 0: [cv2.line(m, tuple(np.int32(p[i] * 8)), tuple(np.int32(p[i + 1] * 8)), 255, max(1, int(w * (1 - .7 * i / len(p)) + .5)), cv2.LINE_AA, 3) for i in range(n)]
        if keep is not None: m = (m * K).astype(np.uint8)
        f = m.astype(np.float32)[..., None] / 255; hi = np.roll(np.roll(f, 3, 0), 2, 1); sh = cv2.GaussianBlur(m, (0, 0), 9).astype(np.float32)[..., None] / 255; fr[:] = fr * (1 - .5 * sh * k); fr += np.float32([90, 170, 235]) * np.clip(hi - f, 0, 1) * k + np.float32([30, 95, 190]) * sh * k * (.8 + .2 * math.sin(u * 9)); fr[:] = fr * (1 - .94 * f * k) + np.float32([8, 8, 10]) * f * k; fr += 40 * math.exp(-u / .05)
    return fn, [(t0, 'hero:crack', 'stonehit')], t0 - .01, t1
def liquid(t0, t1, top=.40, col=(14, 8, 96)):
    """dark red liquid rises from the bottom of the frame, like a glass being filled"""
    xx = np.arange(W, dtype=np.float32); yy = np.arange(H, dtype=np.float32)[:, None]; c = np.float32(col)
    def fn(t, fr):
        u = t - t0
        if u < 0 or t > t1: return
        k = min(1, (t1 - t) / .07); lv = H * (1 + .04 - (1.04 - top) * ease(min(1, u / max(.6, (t1 - t0) * .8)))); s = lv + 13 * np.sin(xx * .006 + t * 3.1) + 7 * np.sin(xx * .017 - t * 4.3) + 3 * np.sin(xx * .041 + t * 6); d = yy - s[None]; a = np.clip(d / 2., 0, 1) * k; de = np.clip(d / 420, 0, 1)
        i = np.clip(np.arange(H)[:, None] + (6 * np.sin(yy * .03 + t * 2.4)).astype(int), 0, H - 1)[:, 0]; un = fr[i]; tx = words_of(fr.copy())[..., None]; keep = fr.copy(); body = un * (.42 - .30 * de)[..., None] * np.float32([.35, .30, 1.25]) + c * (.55 + .25 * (1 - de))[..., None]; fr[:] = fr * (1 - a[..., None]) + body * a[..., None]; rim = np.exp(-((d - 3) / 3.2) ** 2) * k; fr += np.float32([70, 60, 190]) * rim[..., None] * .8; fr[:] = fr * (1 - tx) + keep * tx
    return fn, [(t0, 'hero:liquid', 'liquid')], t0 - .01, t1
