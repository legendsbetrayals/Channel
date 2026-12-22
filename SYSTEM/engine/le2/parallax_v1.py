"""Cinematic 2.5D camera moves on stills (v2, 21 Dec 2026).
Rules learned from video 45 review:
 - never rotate, never mirror edges, image always covers the frame (scale >= 1.07)
 - a character layer is a RIGID solid cut-out (holes filled, hands kept whole) -> no warping limbs
 - the character separates from the background by only a few pixels (real dolly feel); the fill band stays hidden
 - landscapes/objects: one rigid plane, slow camera move + drifting haze for depth
 - every scene gets a different move (dolly in/out, truck L/R, crane up/down, rack focus; dolly-zoom only on dramatic beats)"""
import os, cv2, numpy as np
from core import W, H
_S = None
def _sess():
    global _S
    if _S is None:
        from rembg import new_session
        _S = new_session('isnet-general-use')
    return _S

def build(path):
    d = os.path.join(os.path.dirname(path), '.px2'); os.makedirs(d, exist_ok=True)
    nm = os.path.splitext(os.path.basename(path))[0]; fgp, bgp = f'{d}/{nm}_fg.png', f'{d}/{nm}_bg.jpg'
    if os.path.exists(fgp) and os.path.exists(bgp): return fgp, bgp
    from rembg import remove
    im = cv2.resize(cv2.imread(path), (W, H), interpolation=cv2.INTER_AREA)
    m = remove(cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA), session=_sess(), only_mask=True)
    m = (m > 110).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 1280 * 720 * 0.006: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); solid = np.zeros_like(keep)
    cv2.drawContours(solid, cnts, -1, 1, -1)
    cover = solid.mean()
    if cover < 0.03 or cover > 0.55: solid[:] = 0
    a = cv2.GaussianBlur(cv2.resize(solid.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.4)
    band = (cv2.dilate((a > 0.05).astype(np.uint8), np.ones((23, 23), np.uint8)) * 255)
    fill = cv2.inpaint(im, band, 5, cv2.INPAINT_NS)
    hb = cv2.GaussianBlur(band.astype(np.float32) / 255, (0, 0), 3)[..., None]
    bg = (im * (1 - hb) + fill * hb).astype(np.uint8)
    cv2.imwrite(fgp, np.dstack([im, (a * 255).astype(np.uint8)])); cv2.imwrite(bgp, bg, [cv2.IMWRITE_JPEG_QUALITY, 94]); return fgp, bgp

# (name, zoom start, zoom end, pan x, pan y, subject extra zoom, subject slide, rack focus)
MOVES = [('dolly_in', 1.08, 1.15, 0, 0, 0.018, 0, 0),
         ('truck_right', 1.12, 1.12, -1, 0, 0.005, 1, 0),
         ('crane_up', 1.12, 1.14, 0, 1, 0.008, 0, 0),
         ('dolly_out', 1.17, 1.09, 0, 0, -0.010, 0, 0),
         ('rack_focus', 1.10, 1.13, 0, 0, 0.010, 0, 1),
         ('truck_left', 1.12, 1.12, 1, 0, 0.005, -1, 0),
         ('crane_down', 1.13, 1.12, 0, -1, 0.006, 0, 0),
         ('push_diag', 1.09, 1.15, -1, -1, 0.014, 0, 0)]
DOLLY_ZOOM = ('dolly_zoom', 1.16, 1.08, 0, 0, 0.085, 0, 0)
_fog = {}
def haze(t, seed):
    if seed not in _fog:
        r = np.random.RandomState(seed); n = r.rand(10, 36).astype(np.float32)
        _fog[seed] = cv2.GaussianBlur(cv2.resize(n, (W * 2, H), interpolation=cv2.INTER_CUBIC), (0, 0), 60)
    f = _fog[seed]; x = int((t * 30) % W); return f[:, x:x + W][..., None]

class Parallax:
    def __init__(s, path, dur, k=0, ev=None, dramatic=False):
        s.path, s.dur, s.k = path, dur, k; s.mv = DOLLY_ZOOM if dramatic else MOVES[k % len(MOVES)]
        s.ev = ev or [(0.0, 'scene', 'whoosh_cut')]; s.ok = False
    def _load(s):
        fgp, bgp = build(s.path); s.fg = cv2.imread(fgp, cv2.IMREAD_UNCHANGED).astype(np.float32); s.bg = cv2.imread(bgp).astype(np.float32)
        s.has = s.fg[..., 3].max() > 10
        if s.has:
            ys, xs = np.where(s.fg[..., 3] > 128); s.anchor = (float(xs.mean()), float(ys.max()))
        else: s.bg = s.fg[..., :3].copy()
        s.ok = True
    def frame(s, t):
        if not s.ok: s._load()
        u = min(1.0, max(0.0, t / max(s.dur, 0.1))); e = u * u * (3 - 2 * u)
        name, z0, z1, px, py, fz, fpx, rack = s.mv
        z = z0 + (z1 - z0) * e; ox = px * 30 * (e - 0.5); oy = py * 20 * (e - 0.5)
        Mb = np.float32([[z, 0, W / 2 * (1 - z) + ox], [0, z, H / 2 * (1 - z) + oy]])
        bg = cv2.warpAffine(s.bg, Mb, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if not s.has:
            f = haze(t, s.k); return bg * (1 - 0.08 * f) + 210 * 0.08 * f
        if rack: bg = cv2.GaussianBlur(bg, (0, 0), 0.3 + 2.8 * e)
        fzz = 1.0 + fz * e; ax, ay = s.anchor
        bx, by = Mb[0, 0] * ax + Mb[0, 2], Mb[1, 1] * ay + Mb[1, 2]          # subject base on screen
        Mf = np.float32([[z * fzz, 0, bx - z * fzz * ax + fpx * 9 * (e - 0.5)], [0, z * fzz, by - z * fzz * ay]])
        fg = cv2.warpAffine(s.fg, Mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        a = fg[..., 3:4] / 255.0
        return bg * (1 - a) + fg[..., :3] * a
