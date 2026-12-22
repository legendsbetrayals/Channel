"""On-image annotations that stick to the parallax plate (Video 45 template, fixes from Video 46).
glow (WHOLE-body neon outline + tag), hand-drawn ring, arrow, dotted path, evidence stamp,
focus (desaturate the rest), paper tear, counter. Coordinates are 0-1 of the source still.
M is the 2x3 background transform of the Parallax shot this frame (Parallax.frame stores it as self.Mb)."""
import os, math, cv2, numpy as np
from core import W, H, eout, ramp
import cutext as CT

COL = {'red': (235, 40, 45), 'cyan': (90, 215, 255), 'yellow': (255, 214, 10), 'orange': (255, 140, 30), 'white': (246, 247, 250)}
_mk = {}

def mask(path):
    """Solid whole-person mask at W x H: rembg mask merged with the parallax fg alpha, closed and filled (no half bodies)."""
    if path in _mk: return _mk[path]
    d = os.path.join(os.path.dirname(path), '.px2'); nm = os.path.splitext(os.path.basename(path))[0]; os.makedirs(d, exist_ok=True)
    p = f'{d}/{nm}_m.png'
    if not os.path.exists(p):
        from rembg import remove, new_session
        im = cv2.resize(cv2.imread(path), (1280, 720), interpolation=cv2.INTER_AREA)
        m = remove(im, session=new_session('isnet-general-use'), only_mask=True); cv2.imwrite(p, cv2.resize(m, (W, H)))
    m = cv2.imread(p, 0).astype(np.float32) / 255
    fgp = f'{d}/{nm}_fg.png'
    if os.path.exists(fgp):
        a = cv2.imread(fgp, cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255
        if a.max() > 0.5: m = np.maximum(m, cv2.resize(a, (W, H)))
    m = (m > 0.3).astype(np.uint8)
    cnts, _ = cv2.findContours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros_like(m); cv2.drawContours(m, [c for c in cnts if cv2.contourArea(c) > 0.002 * W * H], -1, 1, -1)
    _mk[path] = m.astype(np.float32); return _mk[path]

def P(M, x, y): return (M[0, 0] * x * W + M[0, 2], M[1, 1] * y * H + M[1, 2])

def tag(fr, txt, x, y, col, a):
    """Mono label on a dark pill with a colour bar; (x, y) = left-centre."""
    if a <= 0: return
    img, pad, base, adv = CT.word(txt, 'mono', 44, COL['white'], 4)
    w, h = int(adv + 70), 72; x, y = int(x), int(y)
    x = min(max(x, 20), W - w - 20); y = min(max(y, 40), H - 40)
    sub = fr[y - h // 2:y + h // 2, x:x + w]
    if sub.size == 0: return
    sub[:] = sub * (1 - 0.72 * a) + np.array([14, 12, 12], np.float32) * 0.72 * a
    cv2.rectangle(fr, (x, y - h // 2), (x + 9, y + h // 2), COL[col][::-1], -1)
    CT.over(fr, img, x + 26 - pad, y - base + 16, a)

def glow(fr, t, t0, M, path, box, col, label=None, side='top'):
    """Neon outline + soft tint on every whole person whose centroid is inside box (never clipped by the box)."""
    u = eout(ramp(t, t0, 0.35))
    if u <= 0: return
    m = mask(path).copy(); x0, y0, x1, y1 = box
    n_, lab, st_, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    keep = [i for i in range(1, n_) if x0 * W <= cen[i][0] <= x1 * W and y0 * H <= cen[i][1] <= y1 * H]
    m = np.isin(lab, keep).astype(np.float32)
    m = cv2.warpAffine(m, M, (W, H)); m = (m > 0.35).astype(np.float32)
    if m.max() == 0: return
    c = np.array(COL[col][::-1], np.float32); pulse = 0.85 + 0.15 * math.sin((t - t0) * 5)
    edge = cv2.dilate(m, np.ones((7, 7), np.uint8)) - cv2.erode(m, np.ones((3, 3), np.uint8))
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(edge, (W // 4, H // 4)), (0, 0), 5), (W, H)) * 2.2
    a = (np.clip(m * 0.22 + edge * 0.9 + g * 0.6, 0, 1) * u * pulse)[..., None]
    fr[:] = fr * (1 - a * 0.85) + (fr * 0.3 + c * 0.9) * a * 0.85
    if label:
        ys, xs = np.where(m > 0); cx = xs.mean(); top = ys.min(); bot = ys.max()
        ly = top - 60 if side == 'top' else bot + 60
        if ly < 150: ly = min(bot + 60, H - 90)
        tag(fr, label, cx - 14 * len(label), ly, col, eout(ramp(t, t0 + 0.2, 0.3)))

def ring(fr, t, t0, M, cx, cy, rx, ry, col='red', label=None, lpos=(1, -1)):
    u = ramp(t, t0, 0.5)
    if u <= 0: return
    (px, py) = P(M, cx, cy); RX, RY = rx * W * M[0, 0], ry * H * M[1, 1]
    n = int(80 * eout(u)) + 2; th = np.linspace(-2.2, -2.2 + 2 * math.pi * 1.08 * eout(u), n)
    pts = np.stack([px + RX * (1 + 0.04 * np.sin(th * 3)) * np.cos(th), py + RY * (1 + 0.04 * np.cos(th * 2)) * np.sin(th)], 1).astype(np.int32)
    cv2.polylines(fr, [pts], False, (10, 10, 10), 11, cv2.LINE_AA); cv2.polylines(fr, [pts], False, COL[col][::-1], 6, cv2.LINE_AA)
    if label:
        lx, ly = px + lpos[0] * (RX + 40), py + lpos[1] * (RY + 30)
        if lpos[0] < 0: lx -= 20 * len(label) + 40
        tag(fr, label, lx, ly, col, eout(ramp(t, t0 + 0.35, 0.3)))

def arrow(fr, t, t0, M, a, b, col='red', label=None):
    u = eout(ramp(t, t0, 0.4))
    if u <= 0: return
    (ax, ay), (bx, by) = P(M, *a), P(M, *b); mx, my = (ax + bx) / 2 - (by - ay) * 0.2, (ay + by) / 2 + (bx - ax) * 0.2
    s = np.linspace(0, u, 40)[:, None]; pts = ((1 - s) ** 2 * [ax, ay] + 2 * (1 - s) * s * [mx, my] + s ** 2 * [bx, by]).astype(np.int32)
    cv2.polylines(fr, [pts], False, (10, 10, 10), 10, cv2.LINE_AA); cv2.polylines(fr, [pts], False, COL[col][::-1], 5, cv2.LINE_AA)
    if u > 0.95:
        d = pts[-1] - pts[-4]; ang = math.atan2(d[1], d[0])
        for s_ in (2.6, -2.6):
            q = (int(pts[-1][0] + 34 * math.cos(ang + s_)), int(pts[-1][1] + 34 * math.sin(ang + s_)))
            cv2.line(fr, tuple(int(v) for v in pts[-1]), q, COL[col][::-1], 6, cv2.LINE_AA)
    if label: tag(fr, label, ax - 10 * len(label), ay - 40, col, eout(ramp(t, t0, 0.3)))

def path(fr, t, t0, M, pts, col='red', dur=1.6):
    u = ramp(t, t0, dur)
    if u <= 0: return
    q = np.array([P(M, *p) for p in pts]); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = seg[-1]
    for d in np.arange(0, L * u, 26):
        i = max(min(np.searchsorted(seg, d) - 1, len(q) - 2), 0); f = (d - seg[i]) / max(seg[i + 1] - seg[i], 1)
        x, y = q[i] + (q[i + 1] - q[i]) * f; cv2.circle(fr, (int(x), int(y)), 6, COL[col][::-1], -1, cv2.LINE_AA)

def stamp(fr, t, t0, txt, cx, cy, col='red', rot=-8):
    u = ramp(t, t0, 0.18)
    if u <= 0: return
    img, pad, base, adv = CT.word(txt, 'inter', 64, COL[col], 4)
    bw, bh = int(adv + 80), 132; card = np.zeros((bh, bw, 4), np.float32)
    cv2.rectangle(card, (5, 5), (bw - 6, bh - 6), (*COL[col][::-1], 255), 8)
    tm = np.zeros((bh, bw, 4), np.float32); x0, y0 = 40 - pad, bh // 2 + 22 - base
    h, w = img.shape[:2]; xa, ya = max(0, x0), max(0, y0); xb, yb = min(bw, x0 + w), min(bh, y0 + h)
    s_ = img[ya - y0:yb - y0, xa - x0:xb - x0]; core_ = (s_[..., :3].max(2, keepdims=True) > 60) * s_[..., 3:4]
    tm[ya:yb, xa:xb, :3] = s_[..., :3]; tm[ya:yb, xa:xb, 3:4] = core_
    al = tm[..., 3:4] / 255; card[..., :3] = card[..., :3] * (1 - al) + tm[..., :3] * al; card[..., 3:4] = np.maximum(card[..., 3:4], tm[..., 3:4])
    sc = 1.7 - 0.7 * eout(u); A = cv2.getRotationMatrix2D((bw / 2, bh / 2), rot, sc); A[0, 2] += cx * W - bw / 2; A[1, 2] += cy * H - bh / 2
    out = cv2.warpAffine(card, A, (W, H)); a = out[..., 3:4] / 255 * 0.93 * min(1, u * 2)
    fr[:] = fr * (1 - a) + out[..., :3] * a

def focus(fr, t, t0, M, cx, cy, rx, ry):
    u = eout(ramp(t, t0, 0.4))
    if u <= 0: return
    (px, py) = P(M, cx, cy); yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - px) / (rx * W)) ** 2 + ((yy - py) / (ry * H)) ** 2).astype(np.float32); k = (np.clip(r - 0.8, 0, 0.5) / 0.5 * u)[..., None]
    gray = fr.mean(2, keepdims=True); fr[:] = fr * (1 - k) + gray * 0.55 * k

def tear(fr, t, t0):
    u = eout(ramp(t, t0, 0.7))
    if u <= 0: return
    rng = np.random.RandomState(7); xs = (W / 2 + np.cumsum(rng.randn(H // 12 + 1) * 9)).astype(np.float32)
    xl = cv2.resize(xs[None], (H, 1), interpolation=cv2.INTER_LINEAR)[0]; g = 55 * u
    left = cv2.warpAffine(fr, np.float32([[1, 0, -g], [0, 1, 0]]), (W, H)); right = cv2.warpAffine(fr, np.float32([[1, 0, g], [0, 1, 0]]), (W, H))
    xx = np.arange(W, dtype=np.float32)[None]; ml = (xx < (xl[:, None] - g)).astype(np.float32)[..., None]; mr = (xx > (xl[:, None] + g)).astype(np.float32)[..., None]
    out = left * ml + right * mr + np.array([10, 10, 12], np.float32) * (1 - ml - mr)
    for m in (ml, mr):
        e = (cv2.dilate(m[..., 0], np.ones((1, 9), np.uint8)) - m[..., 0])[..., None]; out = out * (1 - e) + 235 * e
    fr[:] = out

def counter(fr, t, t0, n, label, x, y, col='red', dur=0.9):
    u = ramp(t, t0, dur)
    if u <= 0: return
    v = int(round(n * eout(u))); img, pad, base, adv = CT.word(f'{v:,}', 'inter', 120, COL[col]); CT.over(fr, img, x * W - pad, y * H - base, eout(ramp(t, t0, 0.2)))
    tag(fr, label, x * W + adv + 20, y * H - 40, col, eout(ramp(t, t0 + 0.2, 0.3)))
