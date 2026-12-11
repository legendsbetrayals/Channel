"""Ultra-HD face-cam key (production skill 5.8b).
Full-4K processing: HLG -> BT.2390 tone map (numpy), RVM core matte (internal 960 px), MediaPipe protected zone
(face + glasses + ears forced opaque), full-res chroma edge matte refined with a guided filter, temporal edge
stabilisation, lens despill, edge colour decontamination, channel face grade. Scale once to the output size, lossless out.
"""
import cv2, numpy as np, onnxruntime as ort, subprocess, json, os, sys, time

# ---------- tone map (BT.2390 EETF on PQ-encoded luminance) ----------
m1, m2, c1, c2, c3 = 2610 / 16384, 2523 / 4096 * 128, 3424 / 4096, 2413 / 4096 * 32, 2392 / 4096 * 32
def pq_enc(L):  # nits -> PQ
    y = np.clip(L / 10000.0, 0, 1) ** m1; return ((c1 + c2 * y) / (1 + c3 * y)) ** m2
def pq_dec(E):
    e = np.clip(E, 0, 1) ** (1 / m2); return 10000.0 * (np.maximum(e - c1, 0) / (c2 - c3 * e)) ** (1 / m1)
def eetf(E, src_max=1000.0, dst_max=203.0):
    """BT.2390 EETF in PQ space: maps 0..src_max nits into 0..dst_max with a soft knee."""
    Lw = pq_enc(src_max); Lmax = pq_enc(dst_max) / Lw; KS = 1.5 * Lmax - 0.5
    e = E / Lw; t = (e - KS) / (1 - KS)
    p = (2 * t ** 3 - 3 * t ** 2 + 1) * KS + (t ** 3 - 2 * t ** 2 + t) * (1 - KS) + (-2 * t ** 3 + 3 * t ** 2) * Lmax
    e2 = np.where(e < KS, e, p); return e2 * Lw
_LUT = None
def _hable(x):
    A, B, C, D, E, F = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return (x * (A * x + C * B) + D * E) / (x * (A * x + B) + D * F) - E / F
def tonemap(lin):
    """lin: linear light, 1.0 = 1000 nits (HLG nominal peak) -> SDR Rec.709 0..1.
    Same maths as ffmpeg zscale(npl=203) + tonemap=hable:desat=0 (max-channel, hue preserving): the natural look that
    matched the phone's own SDR rendering in the 11 Dec test. (The BT.2390 EETF version looked harsh and yellow.)"""
    x = np.maximum(lin, 0) * (1000.0 / 203.0); peak = 1000.0 / 203.0
    sig = np.max(x, axis=-1, keepdims=True); m = _hable(sig) / _hable(peak)
    y = np.clip(x * (m / np.maximum(sig, 1e-6)), 0, 1)
    return np.where(y < 0.018, 4.5 * y, 1.099 * np.power(y, 0.45) - 0.099).astype(np.float32)

# ---------- core matte ----------
class RVM:
    def __init__(self, ds=0.5):
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        self.s = ort.InferenceSession('/home/claude/models/rvm_mb3_fp32.onnx', so); self.ds = ds
        self.rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    def __call__(self, rgb):
        h, w = rgb.shape[:2]; x = cv2.resize(rgb, (1920, int(1920 * h / w) // 4 * 4), interpolation=cv2.INTER_AREA)
        src = np.ascontiguousarray(x.transpose(2, 0, 1)[None]).astype(np.float32)
        fgr, pha, *self.rec = self.s.run(None, {'src': src, 'r1i': self.rec[0], 'r2i': self.rec[1], 'r3i': self.rec[2], 'r4i': self.rec[3],
                                                'downsample_ratio': np.array([self.ds], np.float32)})
        return cv2.resize(pha[0, 0], (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)

# ---------- protected zone (face, glasses, ears) ----------
_FD = None
def protected_zone(rgb, prev=None):
    """YuNet face box + eye landmarks -> face ellipse widened for temples/ears + a band across the eyes that covers the
    whole glasses frame. 0/1 mask at full res. Keeps the last mask if the face is not found in a frame."""
    global _FD
    h, w = rgb.shape[:2]; sw = 960; sh = int(h * sw / w); sc = w / sw
    if _FD is None: _FD = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (sw, sh), 0.6, 0.3, 5)
    _FD.setInputSize((sw, sh))
    small = (np.clip(cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8)
    _, faces = _FD.detect(cv2.cvtColor(small, cv2.COLOR_RGB2BGR))
    if faces is None or len(faces) == 0: return prev
    f = faces[np.argmax(faces[:, 2] * faces[:, 3])] * sc
    x, y, fw, fh = f[:4]; (rex, rey), (lex, ley) = f[4:6], f[6:8]
    m = np.zeros((h, w), np.uint8)
    ey = (rey + ley) / 2
    cv2.rectangle(m, (int(x - 0.14 * fw), int(ey - 0.24 * fh)), (int(x + fw + 0.14 * fw), int(ey + 0.20 * fh)), 2, -1)
    cv2.ellipse(m, (int(x + fw / 2), int(y + fh * 0.52)), (int(fw * 0.56), int(fh * 0.66)), 0, 0, 360, 1, -1)
    return m   # 1 = face (forced opaque inside the person), 2 = glasses band beside the face (colour key decides)

# ---------- edge matte ----------
def chroma_alpha(rgb, ai):
    """Green dominance against a LOCAL screen strength (clean-plate estimate), so shadows on the screen near the body
    still read as screen (no dark ring)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; d = g - np.maximum(r, b)
    h, w = d.shape; sw, sh = w // 8, h // 8
    ds = cv2.resize(d, (sw, sh), interpolation=cv2.INTER_AREA); bgm = (cv2.resize(ai, (sw, sh)) < 0.03).astype(np.float32)
    num = cv2.GaussianBlur(ds * bgm, (0, 0), 25); den = cv2.GaussianBlur(bgm, (0, 0), 25) + 1e-4
    gs = cv2.resize(np.maximum(num / den, 0.06), (w, h), interpolation=cv2.INTER_LINEAR)
    return (1.0 - np.clip((d - 0.03) / np.maximum(gs * 0.70 - 0.03, 1e-3), 0, 1)).astype(np.float32)

class Keyer:
    """Call with LINEAR light (1.0 = 1000 nits). Keys on an unclipped version, unmixes the screen colour from edge pixels in
    linear light, then tone-maps once. Returns display rgb (0..1), alpha, protected mask."""
    def __init__(self):
        self.rvm = RVM(); self.prev_a = None; self.prot = None
    def __call__(self, lin):
        h, w = lin.shape[:2]; s = w / 3840.0
        keyimg = tonemap(lin * 0.45)                                   # screen not clipped
        ai = self.rvm(keyimg)
        self.prot = protected_zone(tonemap(lin), self.prot)
        zone = self.prot if self.prot is not None else np.zeros((h, w), np.uint8)
        prot = ((zone == 1) & (ai > 0.45)).astype(np.uint8)          # face: forced opaque only inside the person (no rim)
        eyeband = ((zone == 2) & (cv2.dilate((ai > 0.3).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0)).astype(np.uint8)
        hard = (ai > 0.5).astype(np.uint8)
        deep = cv2.erode(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(24 * s) * 2 + 1,) * 2)) | prot   # surely person
        outer = cv2.dilate((ai > 0.02).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(41 * s) | 1,) * 2))
        ca = chroma_alpha(keyimg, ai)
        edge = (outer > 0) & (deep == 0)                               # everything near the outline, inside and out
        a = np.zeros((h, w), np.float32); a[deep > 0] = 1.0
        a[edge] = np.minimum(ca[edge], np.clip((ai[edge] - 0.04) / 0.56, 0, 1) ** 0.8)
        guide = cv2.cvtColor(keyimg.astype(np.float32), cv2.COLOR_RGB2GRAY)
        ag = cv2.ximgproc.guidedFilter(guide, a, int(6 * s * 2), 1e-4).clip(0, 1)
        a = np.where(edge, np.minimum(ag, np.minimum(ca, np.clip((ai - 0.04) / 0.56, 0, 1) ** 0.8)), a)
        a[deep > 0] = 1.0; a[outer == 0] = 0.0
        eb = eyeband > 0; a[eb & (deep == 0)] = np.maximum(a[eb & (deep == 0)], ca[eb & (deep == 0)])   # clear glasses frames over green: colour key keeps them
        if self.prev_a is not None: a[edge] = 0.65 * a[edge] + 0.35 * self.prev_a[edge]
        self.prev_a = a.copy()
        # local screen colour (clean plate) in linear light, then unmix: F = (I - (1-a) B) / a
        sw, sh = w // 8, h // 8; bgm = (cv2.resize(ai, (sw, sh)) < 0.03).astype(np.float32)[..., None]
        ls = cv2.resize(lin, (sw, sh), interpolation=cv2.INTER_AREA)
        Bg = cv2.GaussianBlur(ls * bgm, (0, 0), 20) / (cv2.GaussianBlur(bgm[..., 0], (0, 0), 20)[..., None] + 1e-4)
        Bg = cv2.resize(Bg, (w, h), interpolation=cv2.INTER_LINEAR)
        am = np.maximum(a, 0.25)[..., None]
        F = np.where((edge & (a > 0.25))[..., None], (lin - (1 - a[..., None]) * Bg) / am, lin)
        F = np.maximum(F, 0)
        rgb = tonemap(F)
        # residual spill: green limited by red/blue; lenses neutralised
        r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        lim = 0.5 * (r_ + b_) * 0.5 + 0.5 * np.maximum(r_, b_)
        rgb[..., 1] = np.minimum(g_, lim)
        pz = (prot > 0) | (eyeband > 0); rgb[..., 1][pz] = np.minimum(rgb[..., 1][pz], np.maximum(r_, b_)[pz])
        ebs = ((eyeband > 0) & (deep == 0) & (a < 0.98))[..., None]                    # frame pixels over the screen: neutral, not yellow
        lum0 = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]; rgb = np.where(ebs, lum0 * 0.92 + rgb * 0.08, rgb)
        # fringe colour: soft-edge pixels lose most of their saturation (no magenta or green rim)
        fr_ = (edge & (a < 0.985)).astype(np.float32); fr_ = cv2.GaussianBlur(fr_, (0, 0), 2 * s)[..., None] * 0.7
        lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        rgb = rgb * (1 - fr_) + lum * fr_
        return rgb, a, prot

def edge_clean(rgb, a):
    h, w = a.shape; s = w / 3840.0
    inner = cv2.erode((a > 0.98).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * s) | 1,) * 2))
    sig = 10 * s
    num = cv2.GaussianBlur(rgb * inner[..., None], (0, 0), sig); den = cv2.GaussianBlur(inner, (0, 0), sig)[..., None] + 1e-4
    ext = num / den; wv = np.array([0.2126, 0.7152, 0.0722], np.float32)
    fixed = ext * ((rgb @ wv)[..., None] / ((ext @ wv)[..., None] + 1e-4))
    edge = cv2.dilate(((a < 0.999) & (a > 0.001)).astype(np.float32), np.ones((3, 3), np.uint8)) * (1 - inner)
    wgt = cv2.GaussianBlur(edge, (0, 0), 1.5 * s)[..., None].clip(0, 1)
    return rgb * (1 - wgt) + fixed.clip(0, 1) * wgt

def grade(rgb):
    """light channel grade only: slightly less saturation, tiny warm-neutral balance. No lift, no contrast change."""
    x = rgb.clip(0, 1); lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = lum + (x - lum) * 0.92; x = x * np.array([0.985, 1.0, 1.005], np.float32)
    return x.clip(0, 1)

def halo_kill(rgb, a):
    """v2 (11 Dec): edge colour decontamination at output size. Every soft-edge pixel (a < 0.93, including wide
    motion-blur bands on fast hands) takes its colour from the person's own interior, found by multi-scale
    normalised blur (sigma 4/12/32 px), never from the screen. Luminance is the interior's (no light rim);
    a 1 px matte choke follows. Fixes the grey hand halo and the yellow ear rim seen in the reel test."""
    h, w = a.shape; s = w / 1760.0
    inner = cv2.erode((a > 0.97).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(5 * s) | 1,) * 2))
    ext = np.zeros_like(rgb); got = np.zeros((h, w), np.float32)
    for sig in (4, 12, 32):
        q = 1 if sig < 10 else 4
        I = cv2.resize(inner, (w // q, h // q), interpolation=cv2.INTER_AREA) if q > 1 else inner
        R = cv2.resize(rgb * inner[..., None], (w // q, h // q), interpolation=cv2.INTER_AREA) if q > 1 else rgb * inner[..., None]
        num = cv2.GaussianBlur(R, (0, 0), sig * s / q); den = cv2.GaussianBlur(I, (0, 0), sig * s / q)
        if q > 1: num = cv2.resize(num, (w, h)); den = cv2.resize(den, (w, h))
        e = num / (den[..., None] + 1e-5); take = ((den > 0.03) & (got == 0)).astype(np.float32)
        ext += e * take[..., None]; got += take
    band = ((a < 0.93) & (a > 0.0)).astype(np.float32)
    band = cv2.dilate(band, np.ones((3, 3), np.uint8)) * (1 - inner)
    wgt = cv2.GaussianBlur(band * (got > 0), (0, 0), 0.8 * s)[..., None].clip(0, 1)
    out = rgb * (1 - wgt) + ext.clip(0, 1) * wgt
    a2 = np.clip((a - 0.12) / 0.88, 0, 1)
    a2 = np.minimum(a2, cv2.erode(a2, np.ones((3, 3), np.uint8)) * 0.5 + a2 * 0.5)
    return out.astype(np.float32), a2.astype(np.float32)

def sharp_ratio(out_rgb, src_rgb, mask):
    """face-region sharpness of the output vs the source scaled the same way (G10)."""
    lap = lambda im: cv2.Laplacian(cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.CV_32F)
    m = mask > 0
    return float(lap(out_rgb)[m].var() / max(lap(src_rgb)[m].var(), 1e-6)) if m.any() else 1.0
