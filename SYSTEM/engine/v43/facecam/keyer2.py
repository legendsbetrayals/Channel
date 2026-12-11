"""Two-matte keyer (skill 5.8): AI core matte (RVM) forced solid + chroma edge matte for hair.
Input: float32 RGB 0..1 (Rec.709, already tone-mapped). Output: rgb (despilled), alpha float32."""
import cv2, numpy as np, onnxruntime as ort

_S = None
def rvm_session():
    global _S
    if _S is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        _S = ort.InferenceSession('/home/claude/models/rvm_mb3_fp32.onnx', so)
    return _S

class RVM:
    """Stateful (temporal) RVM run at 1920x1080 with downsample 0.25."""
    def __init__(self):
        self.s = rvm_session(); self.rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    def __call__(self, rgb):
        h, w = rgb.shape[:2]
        x = cv2.resize(rgb, (1920, 1080), interpolation=cv2.INTER_AREA)
        src = np.ascontiguousarray(x.transpose(2, 0, 1)[None]).astype(np.float32)
        out = self.s.run(None, {'src': src, 'r1i': self.rec[0], 'r2i': self.rec[1], 'r3i': self.rec[2],
                                'r4i': self.rec[3], 'downsample_ratio': np.array([0.25], np.float32)})
        fgr, pha, *self.rec = out
        return cv2.resize(pha[0, 0], (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)

def chroma_alpha(rgb, gs=None):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = g - np.maximum(r, b)                     # green dominance
    if gs is None: gs = np.percentile(d, 95)     # screen strength
    a = 1.0 - np.clip((d - 0.04) / max(gs * 0.75 - 0.04, 1e-3), 0, 1)
    return a.astype(np.float32)

def key(rgb, ai, k=None):
    """rgb float 0..1 at full res, ai = RVM alpha. Returns despilled rgb, alpha."""
    h, w = rgb.shape[:2]; s = w / 3840.0
    ca = chroma_alpha(rgb)
    hard = (ai > 0.5).astype(np.uint8)
    core = cv2.erode(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(25 * s) | 1,) * 2))
    outer = cv2.dilate((ai > 0.02).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(41 * s) | 1,) * 2))
    a = np.where(core > 0, 1.0, np.minimum(ca, np.maximum(ai, ca * 0.0 + ai * 0 + ca)))
    a = np.where(outer > 0, a, 0.0)
    # edge band: trust chroma for fine hair, but never exceed AI where AI says clearly background
    band = (outer > 0) & (core == 0)
    a[band] = np.clip(ca[band] * np.clip(ai[band] * 1.6, 0, 1) ** 0.5, 0, 1)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8 * s * 2)
    a[core > 0] = 1.0
    # despill: limit green to the average of red/blue blended toward max for skin
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lim = 0.5 * (r + b) * 0.5 + 0.5 * np.maximum(r, b)
    out = rgb.copy(); out[..., 1] = np.minimum(g, lim)
    return out, a.astype(np.float32)

def edge_clean(rgb, a, ai):
    """Replace fringe colour in the soft edge with colour pulled from inside the body (no yellow/green rim)."""
    h, w = a.shape; s = w / 3840.0
    inner = cv2.erode((a > 0.98).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * s) | 1,) * 2))
    sig = 10 * s
    num = cv2.GaussianBlur(rgb * inner[..., None], (0, 0), sig); den = cv2.GaussianBlur(inner, (0, 0), sig)[..., None] + 1e-4
    ext = num / den
    lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    elum = (ext @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None] + 1e-4
    fixed = ext * (lum / elum)
    edge = ((a < 0.999) & (a > 0.001)).astype(np.float32)
    edge = cv2.dilate(edge, np.ones((3, 3), np.uint8)) * (1 - inner)
    wgt = cv2.GaussianBlur(edge, (0, 0), 1.5 * s)[..., None].clip(0, 1)
    return rgb * (1 - wgt) + fixed.clip(0, 1) * wgt

def grade(rgb):
    """Natural premium skin: tame iPhone over-saturation and red push, soft filmic contrast."""
    x = rgb.clip(0, 1)
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = lum + (x - lum) * 0.82                         # -18% saturation
    x = x * np.array([0.985, 1.0, 1.0], np.float32)    # ease the red push
    x = x + 0.012 * (1 - x)                            # tiny shadow lift (no crushed blacks)
    x = 0.5 + (x - 0.5) * 1.04                         # gentle contrast
    return x.clip(0, 1)
