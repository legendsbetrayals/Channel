"""Parallax v2: rigid cut-out over a clean plate (no depth warping, so nothing bends).
build(name, plate=None) caches .px2/<name>_fg.png (BGRA), _bg.jpg, _m.png next to the still; Px(path, dur, move) plays it.
A subject outside 3-45 % of the frame becomes a plane scene: one layer with the same camera moves."""
import os, sys, glob, math, cv2, numpy as np
sys.path.insert(0, '/home/claude/le2')
from core import W, H, clamp, ease
_s = None
def isnet(im):
    global _s
    if _s is None:
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('T', 2)); _s = ort.InferenceSession('/home/claude/models/isnet.onnx', o)
    x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255 - .5
    y = _s.run(None, {_s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; y = (y - y.min()) / (np.ptp(y) + 1e-6)
    return cv2.resize((y * 255).astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)
def paths(p): d = os.path.join(os.path.dirname(p), '.px2'); os.makedirs(d, exist_ok=True); n = os.path.splitext(os.path.basename(p))[0]; return [f'{d}/{n}_{k}' for k in ('fg.png', 'bg.jpg', 'm.png', 'plane')]
def align(plate, im, m):
    """ECC align + colour match of the empty plate to the still, measured outside the subject."""
    s = 4; a = cv2.resize(cv2.cvtColor(im, 6), None, fx=1 / s, fy=1 / s, interpolation=3); b = cv2.resize(cv2.cvtColor(plate, 6), (a.shape[1], a.shape[0]), interpolation=3)
    k = (cv2.resize(m, (a.shape[1], a.shape[0])) < 20).astype(np.uint8); k = cv2.erode(k, np.ones((9, 9), np.uint8)); A = np.eye(2, 3, dtype=np.float32)
    try: cc, A = cv2.findTransformECC(a, b, A, cv2.MOTION_AFFINE, (3, 80, 1e-5), k * 255, 5)
    except cv2.error: return None, 0
    A[:, 2] *= s; p = cv2.warpAffine(plate, A, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    k = cv2.resize(k, (im.shape[1], im.shape[0]), interpolation=0) > 0
    for c in range(3):
        x, y = p[..., c][k].astype(np.float32), im[..., c][k].astype(np.float32); g = np.clip(y.std() / (x.std() + 1e-3), .8, 1.25); p[..., c] = np.clip((p[..., c] - x.mean()) * g + y.mean(), 0, 255)
    return p, cc
def under(im, al, plate=None):
    """background for the sliver that shows when the cut-out moves: filled ONLY under the subject (2 px outside its edge), so nothing around it is smeared"""
    h, w = im.shape[:2]; m = (al > 8).astype(np.uint8); b, how = None, 'inpaint'
    if plate:
        b, cc = align(cv2.imread(plate), im, m * 255); how = f'plate {cc:.3f}'
        if cc < .80: b, how = None, f'inpaint (plate {cc:.2f})'
    d = cv2.dilate(m, np.ones((7, 7), np.uint8))
    if b is None:
        r = 4; sm = cv2.resize(im, (w // r, h // r), interpolation=3); ds = (cv2.resize(d.astype(np.float32), (w // r, h // r), interpolation=3) > .02).astype(np.uint8); b = cv2.resize(cv2.inpaint(sm, ds, 5, cv2.INPAINT_NS), (w, h), interpolation=cv2.INTER_CUBIC)
    k = np.clip(cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.5), 0, 1)[..., None]; return (im * (1 - k) + b * k).astype(np.uint8), how
def build(path, plate=None, force=None):
    fg, bg, mp, pl = paths(path)
    if os.path.exists(mp): return
    im = cv2.imread(path); h, w = im.shape[:2]; raw = isnet(im); m = (raw > 110).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > .006 * h * w]).astype(np.uint8)
    q = cv2.morphologyEx(cv2.resize(m, (w // 4, h // 4), interpolation=0), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); cs, _ = cv2.findContours(q, 0, 2); q[:] = 0; cv2.drawContours(q, cs, -1, 1, -1)
    solid = cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR); cov = float(solid.mean())
    cv2.imwrite(mp, cv2.resize(solid * 255, (W, H)))
    if (force == 'plane') or not .03 < cov < .45: open(pl, 'w').write(f'{cov:.3f}'); print(os.path.basename(path), f'plane {cov:.2f}', flush=True); return
    al = np.maximum(raw, 0).astype(np.float32); al = np.where(solid > 0, np.maximum(al, 0), 0); hard = cv2.erode(solid, np.ones((9, 9), np.uint8)); al = np.where(hard > 0, 255, al)
    al = cv2.GaussianBlur(cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)), (0, 0), 1.4)
    out, how = under(im, al, plate)
    cv2.imwrite(bg, out, [1, 94]); cv2.imwrite(fg, np.dstack([im, al]), [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(os.path.basename(path), how, f'{cov:.2f}', flush=True)
# (zoom start, zoom end, x drift, y drift) of the background; the cut-out adds a little of its own scale / drift
MOVES = {'dolly_in': (1.07, 1.17, 0, -.004, .05), 'truck_right': (1.10, 1.10, .034, 0, .03), 'crane_up': (1.10, 1.12, 0, .030, .03), 'dolly_out': (1.18, 1.07, 0, 0, -.045),
         'rack_focus': (1.08, 1.14, .008, 0, .05), 'truck_left': (1.10, 1.10, -.034, 0, .03), 'crane_down': (1.12, 1.10, 0, -.030, .03), 'push_diag': (1.07, 1.17, .016, -.010, .05), 'punch': (1.24, 1.10, 0, 0, -.05)}
ORDER = ['dolly_in', 'truck_right', 'crane_up', 'dolly_out', 'rack_focus', 'truck_left', 'crane_down', 'push_diag']
_c = {}
def _load(p, f=1):
    if p not in _c:
        if len(_c) > 8: _c.pop(next(iter(_c)))
        _c[p] = cv2.imread(p, f)
    return _c[p]
class Px:
    def __init__(s, path, dur, move='dolly_in', focus=(.5, .5), sfx='whoosh_cut', amt=1.0):
        s.p, s.dur, s.mv, s.f, s.amt = path, dur, move, focus, amt; s.ev = [(0.0, 'cut:' + os.path.basename(path), sfx)]; s.Mb = np.float32([[1, 0, 0], [0, 1, 0]])
    def cam(s, t):
        z0, z1, dx, dy, k = MOVES[s.mv]; u = clamp(t / max(s.dur, .1)); v = u * .55 + ease(u) * .45
        if s.mv == 'punch': v = 1 - (1 - clamp(t / .45)) ** 3 * 1; z = z0 + (z1 - z0) * v + .03 * u
        else: z = z0 + (z1 - z0) * v
        return z, dx * (v - .5) * 2 * s.amt, dy * (v - .5) * 2 * s.amt, k, v
    def frame(s, t):
        fgp, bgp, mp, pl = paths(s.p); z, dx, dy, k, v = s.cam(t); fx, fy = s.f
        # keep the focus point inside while staying covered
        cx, cy = fx * W, fy * H; tx = cx - cx * z - dx * W; ty = cy - cy * z - dy * H; tx = min(0, max(W - W * z, tx)); ty = min(0, max(H - H * z, ty))
        s.Mb = np.float32([[z, 0, tx], [0, z, ty]])
        plane = os.path.exists(pl) or not os.path.exists(fgp); im = _load(s.p if plane else bgp); sc = W / im.shape[1]; A = s.Mb.copy(); A[:, :2] *= sc
        out = cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if s.mv == 'rack_focus' and not plane:
            r = 2.6 * (1 - v)
            if r > .3: out = cv2.GaussianBlur(out, (0, 0), r)
        out = out.astype(np.float32)
        if plane: return out
        fg = _load(fgp, -1); ks = 1 + (k * v if k > 0 else -k * (1 - v)) * s.amt; bx, by = s._base(mp)      # extra scale about the subject's base
        B = s.Mb.copy(); px, py = z * bx * W + tx, z * by * H + ty; B[0, 0] = B[1, 1] = z * ks; B[0, 2] = px - z * ks * bx * W - dx * W * .35; B[1, 2] = py - z * ks * by * H - dy * H * .35
        s.Mf = B.copy(); A = B.copy(); A[:, :2] *= sc; f = cv2.warpAffine(fg, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = f[..., 3:4].astype(np.float32) / 255; return out * (1 - a) + f[..., :3] * a
    def _base(s, mp):
        if not hasattr(s, '_b'):
            m = _load(mp, 0); ys, xs = np.where(m[::4, ::4] > 128); s._b = (xs.mean() * 4 / W, min(1.0, ys.max() * 4 / H)) if len(xs) else (.5, 1.)
        return s._b
PLATE = {}
def match_plates(up):
    """which people-free plate (000-021) belongs to which still: best low-res correlation"""
    f = lambda p: (lambda g: (g - g.mean()) / (g.std() + 1e-6))(cv2.GaussianBlur(cv2.resize(cv2.imread(p, 0), (160, 90), interpolation=3), (0, 0), 1).astype(np.float32))
    P = [f(f'{up}/{i:03d}.jpg') for i in range(22) if os.path.exists(f'{up}/{i:03d}.jpg')]; o = {}
    for i in range(22, 68):
        q = f(glob.glob(f'/home/claude/v46/st/raw/{i:03d}_*')[0]); c = [float((q * p).mean()) for p in P]; j = int(np.argmax(c)); o[i] = (j, round(c[j], 2))
    return o
PLANE = {'132', '134', '133', '050', '059', '077', '072', '064', '074', '073', '049', '027', '060', '069', '078', '124', '047'}                      # crowds and part-masked groups: camera move only
def rebuild(k, m):
    import json; U = '/home/claude/v46/st/up'; PL = json.load(open('/home/claude/v46/plates.json'))
    for f in sorted(glob.glob(U + '/.px2/*_fg.png'))[k::m]:
        n = os.path.basename(f)[:3]; p = f'{U}/{n}.jpg'; fg, bg, mp, pl = paths(p)
        if n in PLANE: open(pl, 'w').write('forced'); continue
        a = cv2.imread(f, -1); j = PL.get(n); o, how = under(a[..., :3], a[..., 3], f'{U}/{j:03d}.jpg' if j is not None else None); cv2.imwrite(bg, o, [1, 94]); print(n, how, flush=True)
if __name__ == '__main__':
    U = '/home/claude/v46/st/up'
    if sys.argv[1] == 'rebuild': rebuild(int(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1] == 'match': print(match_plates(U))
    else:
        k, m = int(sys.argv[1]), int(sys.argv[2]); import json; PL = json.load(open('/home/claude/v46/plates.json'))
        for f in sorted(glob.glob(U + '/0[2-9]*.jpg') + glob.glob(U + '/1*.jpg'))[k::m]:
            if '.tmp' in f or int(os.path.basename(f)[:3]) < 22: continue
            j = PL.get(os.path.basename(f)[:3]); build(f, f'{U}/{j:03d}.jpg' if j is not None else None)
