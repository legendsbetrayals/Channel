"""Signature scenes (Hassan, 30 Dec 2026): one story object or movement carries the viewer from scene to scene without a cut.
First one: the vine ladder on Vesuvius in Video 52 (class LongShot in v52/scenes52.py), "this was an awesome effect".
These are only the camera moves. The object, the pictures, the thing close to the lens and the sounds are designed new for each video (SYSTEM/SIGNATURE-SCENES.md).

   Travel(d, pics, keys, axis='down', near=fn)      the camera follows something along a world made of several pictures (ladder, river, road, letter carried through a palace)
   Through(d, pics, gates)                          the camera goes into something in the picture and comes out in the next scene (keyhole, eye, seal, window, cup)
   Carry(d, pics, times, obj, path)                 one object stays in view while the world changes behind it (ring, sword, coin, crown)

All: frame(t) -> float32 BGR frame; .dur, .kind 'Sig', .n name, .ev events. ev = your own [(t, what, sfx)], at least three sounds that belong to the object, spread over the move.
The first event is always 'sig:<name>', the others 'sigev:<what>': check C13 finds and measures the scene by them."""
import math, numpy as np, cv2
W, H = 1920, 1080
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
def load(p, w=W, h=H):
    """picture (path or array) cropped to fill w x h"""
    im = cv2.imread(p) if isinstance(p, str) else p; k = max(w / im.shape[1], h / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2; return im[y:y + h, x:x + w].astype(np.float32)
def over(fr, rgba, x, y, a=1.):
    """an object with alpha (BGRA) on the frame, centre at x, y"""
    h, w = rgba.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a1 <= a0 or b1 <= b0: return
    q = rgba[b0 - y0:b1 - y0, a0 - x0:a1 - x0].astype(np.float32); m = q[..., 3:] / 255 * a; fr[b0:b1, a0:a1] = fr[b0:b1, a0:a1] * (1 - m) + q[..., :3] * m
def path(keys):
    """smooth path through (t, value...) keys, never overshooting"""
    from scipy.interpolate import PchipInterpolator
    k = np.array(keys, float); f = PchipInterpolator(k[:, 0], k[:, 1:]); return lambda t: f(min(max(t, k[0, 0]), k[-1, 0]))
class Sig:
    kind = 'Sig'; clip = True
    def __init__(s, d, name, ev, sfx): s.dur, s.n = d, 'sig_' + name; s.ev = [(0., 'sig:' + name, sfx)] + [(t, 'sigev:' + k, x) for t, k, x in ev]; s.w = None
class Travel(Sig):
    """keys = [(t, i)]: the camera stands on picture i (fractions are between two pictures) at time t. axis down | up | right | left.
    tone = one BGR factor per picture, so all pictures share one light. near(fr, t, px) draws what runs past the lens (ropes, reeds, pillars); px = pixels travelled.
    seam: mist, smoke, water or dust colour that hides the joins."""
    def __init__(s, d, pics, keys, axis='down', name='travel', ev=(), sfx='whoosh_soft', near=None, tone=None, seam=(150, 160, 170), fog=.55, ov=300): Sig.__init__(s, d, name, ev, sfx); s.p, s.f, s.ax, s.near, s.tone, s.seam, s.fog, s.ov = pics, path(keys), axis, near, tone or [None] * len(pics), np.float32(seam), fog, ov
    def world(s):
        v = s.ax in ('down', 'up'); L = H if v else W; s.st = L - s.ov; n = len(s.p); r = np.linspace(0, 1, s.ov, dtype=np.float32); r = r * r * (3 - 2 * r); tot = s.st * (n - 1) + L; cross = (W if v else H) + 60
        w = np.zeros((tot, cross, 3) if v else (cross, tot, 3), np.float32); sm = np.zeros(tot, np.float32); order = list(range(n)) if s.ax in ('down', 'right') else list(range(n))[::-1]
        for j, i in enumerate(order):
            im = load(s.p[i], *((cross, L) if v else (L, cross))); a = np.ones(L, np.float32); y = j * s.st
            if j: a[:s.ov] = r
            if j < n - 1: a[-s.ov:] = np.minimum(a[-s.ov:], 1 - r)
            if s.tone[i] is not None: im *= np.float32(s.tone[i])
            if v: w[y:y + L] += im * a[:, None, None]
            else: w[:, y:y + L] += im * a[None, :, None]
            sm[y:y + L] += a
        w /= np.maximum(sm, 1e-3)[:, None, None] if v else np.maximum(sm, 1e-3)[None, :, None]; s.w = np.clip(w, 0, 255).astype(np.uint8); s.mist = cv2.GaussianBlur(cv2.resize(np.random.RandomState(2).rand(12, 30).astype(np.float32), (2 * W, 2 * W), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
    def frame(s, t):
        if s.w is None: s.world()
        v = s.ax in ('down', 'up'); L = H if v else W; n = len(s.p); i = float(s.f(t)[0]); p = (i if s.ax in ('down', 'right') else n - 1 - i) * s.st; p = min(max(p, 0), s.st * (n - 1)); c = 30 + 24 * math.sin(t * .7); M = np.float32([[1, 0, -c], [0, 1, -p]] if v else [[1, 0, -p], [0, 1, -c]]); k = int(p); q = s.w[k:k + L + 2] if v else s.w[:, k:k + L + 2]; M[1 if v else 0, 2] += k
        fr = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); x = np.arange(L, dtype=np.float32)
        for j in range(1, n):                                                        # the joins sink into drifting mist
            e = np.exp(-((x - (j * s.st + s.ov / 2 - p)) / 170.) ** 2)
            if e.max() < .02: continue
            o = int(50 * t) % W; m = s.mist[:H, o:o + W]; m = m * (e[:, None] if v else e[None]) * s.fog; fr = fr * (1 - m[..., None]) + s.seam * m[..., None] * .5
        if s.near: s.near(fr, t, i * s.st)
        return fr
class Through(Sig):
    """gates = [(t0, t1, x, y, r)] one per join: from t0 to t1 the camera flies into the opening at x, y (0..1) with half-width r (0..1 of the width) of picture i and lands in picture i+1, which is seen inside the opening from the start.
    mask = optional list of grey pictures (white = opening, same framing as picture i) for openings that are not round (r is then the half-width of the widest part)."""
    def __init__(s, d, pics, gates, name='through', ev=(), sfx='riser_soft', mask=None, glow=(40, 120, 230)): Sig.__init__(s, d, name, ev, sfx); s.p, s.g, s.mask, s.glow = pics, gates, mask or [None] * len(gates), np.float32(glow)
    def frame(s, t):
        if s.w is None: s.w = [load(p) for p in s.p]; s.m = [None if m is None else load(m)[..., 0] / 255 for m in s.mask]
        i = sum(t >= g[1] for g in s.g); fr = s.w[i]; lz = 1.03 + .012 * (t - (s.g[i - 1][1] if i else 0))
        z0 = lambda im, z, x=W / 2, y=H / 2, X=None, Y=None: cv2.warpAffine(im, np.float32([[z, 0, (X if X is not None else x) - x * z], [0, z, (Y if Y is not None else y) - y * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if i == len(s.g): return z0(fr, lz).astype(np.float32)
        a, b, gx, gy, r = s.g[i]; x, y, R = gx * W, gy * H, r * W; u = min(1, max(0, (t - a) / (b - a))); e = u * u * (3 - 2 * u); z = lz * (1.25 * W / 2 * 1.2 / R / lz) ** e; X, Y = x + (W / 2 - x) * e, y + (H / 2 - y) * e; A = z0(fr, z, x, y, X, Y); q = R * z
        if s.m[i] is not None: m = z0(s.m[i], z, x, y, X, Y)
        else: yy, xx = np.ogrid[:H, :W]; m = np.clip((q - np.hypot(xx - X, yy - Y)) / max(3., q * .07), 0, 1).astype(np.float32)
        nx = s.w[i + 1]; k = min(1.03, max(.05, 2 * q / H * 1.02)); B = cv2.warpAffine(nx, np.float32([[k, 0, X - W / 2 * k], [0, k, Y - H / 2 * k]]), (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = m[..., None]; edge = np.clip(m * (1 - m) * 4, 0, 1) * (1 - e); return (A * (1 - m) + B * m * (.55 + .45 * ease(u * 1.6)) + s.glow * edge * .5).astype(np.float32)
class Carry(Sig):
    """obj = BGRA cut-out of the object. times = [t] when each next world starts to come in; the wave of the new world leaves from the object. path = [(t, x, y, size, angle)] of the object (x, y 0..1, size = height 0..1)."""
    def __init__(s, d, pics, times, obj, path_, name='carry', ev=(), sfx='whoosh_soft', wave=.9, glow=(60, 170, 255)): Sig.__init__(s, d, name, ev, sfx); s.p, s.t, s.o, s.f, s.wave, s.glow = pics, times, obj, path(path_), wave, np.float32(glow)
    def frame(s, t):
        if s.w is None: s.w = [load(p, W + 120, H + 68) for p in s.p]; r = np.random.RandomState(5); s.no = cv2.resize(r.rand(14, 24).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); s.yy, s.xx = np.mgrid[:H, :W].astype(np.float32); s.o = cv2.imread(s.o, -1) if isinstance(s.o, str) else s.o
        x, y, z, an = map(float, s.f(t)); X, Y = x * W, y * H; px, py = int(np.clip(60 - 80 * (x - .5), 0, 120)), int(np.clip(34 - 48 * (y - .5), 0, 68)); cut = lambda im: im[py:py + H, px:px + W]; i = sum(t >= q for q in s.t); fr = cut(s.w[max(0, i - 1)]) if i else cut(s.w[0]); fr = fr.copy()
        if i:
            u = min(1, (t - s.t[i - 1]) / s.wave)
            if u < 1: R = 2300 * u ** 1.4; m = np.clip((R - np.hypot(s.xx - X, s.yy - Y) + (s.no - .5) * 260) / 110, 0, 1)[..., None]; fr = fr * (1 - m) + cut(s.w[i]) * m + s.glow * (m * (1 - m) * 4) * .55
            else: fr = cut(s.w[i]).copy()
        h = max(8, int(z * H)); o = cv2.resize(s.o, (max(8, int(h * s.o.shape[1] / s.o.shape[0])), h), interpolation=cv2.INTER_AREA); D = int(math.hypot(*o.shape[:2])) + 60; P = np.zeros((D, D, 4), np.uint8); a, b = (D - o.shape[0]) // 2, (D - o.shape[1]) // 2; P[a:a + o.shape[0], b:b + o.shape[1]] = o; P = cv2.warpAffine(P, cv2.getRotationMatrix2D((D / 2, D / 2), an, 1), (D, D), flags=cv2.INTER_LINEAR)
        S = np.zeros_like(P); S[..., 3] = cv2.GaussianBlur(P[..., 3], (0, 0), 22); over(fr, S, X + 14, Y + 26, .75); over(fr, P, X, Y); return fr
