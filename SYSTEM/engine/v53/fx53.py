"""effects for heavy moments (Hassan, 29 Dec 2026): red light over the whole picture, blood on the lens, a blade across the frame, a blow, a heartbeat.
Stylised only: no wounds, no bodies. Each one is a (function(t, frame), events) pair, t is whole-video time."""
import math, numpy as np, cv2
from plan53 import W, H, ramp, eout, ease
_S = {}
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
    return fn, [(t0, 'fx:blood', 'splat'), (t0, 'fx:blow', 'hit')], t0 - .01, t0 + hold + .62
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
