"""Legends Engine 2 — core: canvas, easing, text, compositing, event log (every visual event -> SFX + QA)."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1920, 1080, 30
FD = '/home/claude/fonts/lb/'
_FC = {}
def font(name, size, w=None):
    k = (name, size, w)
    if k in _FC: return _FC[k]
    p = {'mont': FD + 'Montserrat-VF.ttf', 'barlow': FD + 'BarlowCondensed-SemiBold.ttf', 'type': FD + 'SpecialElite-Regular.ttf',
         'cinzel': FD + 'Cinzel-VF.ttf', 'play': FD + 'PlayfairDisplay-Italic-VF.ttf', 'bebas': '/home/claude/fonts/bebas.ttf'}[name]
    f = ImageFont.truetype(p, int(size))
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    _FC[k] = f; return f

# palette (v44): one 3-colour story palette + fixed text colours
INK = (8, 10, 14); WHITE = (245, 245, 240); YEL = (255, 214, 0); CYAN = (63, 208, 255); RED = (255, 74, 42); GOLD = (232, 190, 110); DIM = (150, 160, 175)

def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def ease(u):  # smooth ease in-out (quintic)
    u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def eback(u, s=1.6): u = clamp(u) - 1; return 1 + u * u * ((s + 1) * u + s)
def ramp(t, t0, d): return clamp((t - t0) / max(d, 1e-6))
def lerp(a, b, u): return a + (b - a) * u

class Ev:
    """global event log: (time, kind, sfx, info). QA checks every visual event has an sfx."""
    def __init__(s): s.e = []
    def add(s, t, kind, sfx, info=''): s.e.append(dict(t=round(t, 3), kind=kind, sfx=sfx, info=info))
EV = Ev()

def rgba(w, h): return np.zeros((h, w, 4), np.float32)
def over(dst, src, x=0, y=0, a=1.0):
    """alpha-composite src (h,w,4 float 0..255 premult no) onto dst BGR float at x,y"""
    if a <= 0: return
    h, w = src.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * a
    d = dst[y0:y1, x0:x1]; d[:] = d * (1 - al) + s[..., :3] * al
def add(dst, src, x=0, y=0, a=1.0):
    h, w = src.shape[:2]; x, y = int(x), int(y)
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    dst[y0:y1, x0:x1] += src[y0 - y:y1 - y, x0 - x:x1 - x, :3] * a
def pil2(im):  # PIL RGBA -> float BGRA
    a = np.asarray(im.convert('RGBA'), np.float32); return a[..., [2, 1, 0, 3]].copy()

def text_img(txt, f, fill=WHITE, stroke=0, sfill=(0, 0, 0), shadow=True, pad=None):
    b = f.getbbox(txt, stroke_width=stroke); pad = pad if pad is not None else (24 if shadow else 4)
    w, h = b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((pad - b[0] + 3, pad - b[1] + 5), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), txt, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=sfill + (255,))
    return pil2(im)

def glow(img, k=18, gain=1.0):
    """additive bloom of a BGRA layer (computed at quarter res)"""
    h, w = img.shape[:2]; sm = cv2.resize(img[..., :3] * (img[..., 3:4] / 255), (w // 4 or 1, h // 4 or 1), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), k / 4); return cv2.resize(sm, (w, h)) * gain

def vignette(w=W, h=H, s=0.55):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    return (1 - s * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None]
VIG = vignette()

def grade(fr):
    """final look: vignette only (no grain, ever)"""
    return fr * VIG

# ---------------------------------------------------------------- premium text (locked type system, 19 Dec 2026)
CF = '/mnt/skills/examples/canvas-design/canvas-fonts/'
TFONT = {'head': ('/home/claude/fonts/cu2/inter-latin-900-normal.woff', None), 'key': (FD + 'PlayfairDisplay-Italic-VF.ttf', 800),
         'serif': ('/home/claude/fonts/cu2/instrument-serif-latin-400-normal.woff', None), 'serif_i': ('/home/claude/fonts/cu2/instrument-serif-latin-400-italic.woff', None),
         'mono': ('/home/claude/fonts/cu2/jetbrains-mono-latin-800-normal.woff', None),
         'cap': ('/home/claude/fonts/sg/space-grotesk-latin-700-normal.woff', None)}
def tfont(kind, size):
    p, w = TFONT[kind]; k = ('T', kind, size)
    if k not in _FC:
        f = ImageFont.truetype(p, int(size))
        if w:
            try: f.set_variation_by_axes([w])
            except Exception: pass
        _FC[k] = f
    return _FC[k]
def text_fx(txt, kind='head', size=80, top=(255, 255, 255), bot=(200, 205, 215), depth=None, outline=None, underline=None):
    """gradient fill + dark outline + extruded depth + soft drop shadow. returns BGRA float"""
    f = tfont(kind, size); depth = int(size * 0.06) if depth is None else depth; outline = max(2, int(size * 0.045)) if outline is None else outline
    b = list(f.getbbox(txt, stroke_width=outline)); vb = f.getbbox('HÀgjy|', stroke_width=outline); b[1], b[3] = vb[1], vb[3]; pad = int(size * 0.5) + depth
    w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad + (int(size * 0.25) if underline else 0); ox, oy = pad - b[0], pad - b[1]
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).text((ox, oy), txt, font=f, fill=255)
    omask = Image.new('L', (w, h), 0); ImageDraw.Draw(omask).text((ox, oy), txt, font=f, fill=255, stroke_width=outline, stroke_fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh.paste((0, 0, 0, 190), (0, 0), omask)
    sh = sh.transform(sh.size, Image.AFFINE, (1, 0, -depth * 1.6, 0, 1, -depth * 2.2)).filter(ImageFilter.GaussianBlur(size * 0.09)); out = Image.alpha_composite(out, sh)
    dc = tuple(int(c * 0.28) for c in bot)
    for k in range(depth, 0, -1):  # extrusion
        lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); lay.paste(dc + (255,), (0, 0), omask); out.alpha_composite(lay, (k, k))
    ol = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ol.paste((10, 10, 14, 255), (0, 0), omask); out = Image.alpha_composite(out, ol)
    g = np.zeros((h, w, 4), np.uint8); yy = np.clip((np.arange(h) - oy - b[1]) / max(1, b[3] - b[1]), 0, 1)[:, None]
    for i in range(3): g[..., i] = (top[i] * (1 - yy) + bot[i] * yy).astype(np.uint8)
    g[..., 3] = np.asarray(mask); out = Image.alpha_composite(out, Image.fromarray(g, 'RGBA'))
    if underline:
        d = ImageDraw.Draw(out); y = oy + b[3] + int(size * 0.12); d.rectangle([ox + b[0], y, ox + b[2], y + max(4, int(size * 0.09))], fill=underline + (255,))
    return pil2(out)
GOLDG = ((255, 236, 140), (255, 176, 20)); WHITEG = ((255, 255, 255), (196, 204, 218)); CYANG = ((170, 240, 255), (40, 170, 230))

_FXC = {}; _FXB = {}
def fx(txt, kind='head', size=80, grad=None, underline=None):
    """cached Curiosity-Unleashed styled text (gradient, outline, depth, shadow). returns BGRA float"""
    size = int(size); grad = grad or WHITEG; key = (txt, kind, size, grad, underline)
    if key not in _FXC:
        if len(_FXC) > 3000: _FXC.clear(); _FXB.clear()
        _FXC[key] = text_fx(txt, kind, size, grad[0], grad[1], underline=underline)
        f = tfont(kind, size); ol = max(2, int(size * 0.045)); vb = f.getbbox('HÀgjy|', stroke_width=ol); dp = int(size * 0.06)
        _FXB[key] = (int(size * 0.5) + dp - vb[1]) + f.getmetrics()[0], int(size * 0.5) + dp
    return _FXC[key]
def fx_words(words, size, space=0.26):
    """words: list of (txt, kind, grad). lays them on one baseline. returns BGRA float"""
    ims = [fx(w, k, size, g) for w, k, g in words]; meta = [_FXB[(w, k, int(size), g or WHITEG, None)] for w, k, g in words]
    pad = meta[0][1]; base = max(m[0] for m in meta); h = max(im.shape[0] - m[0] for im, m in zip(ims, meta)) + base
    widths = [im.shape[1] - 2 * m[1] for im, m in zip(ims, meta)]; sp = int(size * space)
    out = np.zeros((h, sum(widths) + sp * (len(ims) - 1) + 2 * pad, 4), np.float32); x = 0
    for im, m, w in zip(ims, meta, widths):
        y = base - m[0]; xs = x + pad - m[1]; reg = out[y:y + im.shape[0], xs:xs + im.shape[1]]
        a = im[..., 3:4] / 255.0; reg[..., :3] = im[..., :3] * a + reg[..., :3] * (1 - a); reg[..., 3:4] = 255 * (a + reg[..., 3:4] / 255 * (1 - a))
        x += w + sp
    return out
