"""Legends Engine v5 core: resolution-independent drawing (production skill 5.7: native 2560x1440 master).
All layout is written in LOGICAL units of a 1920x1080 frame; every pixel is drawn at the PHYSICAL size (default 2560x1440),
so text, lines and shapes are drawn natively sharp at the master resolution. Pictures (clips, stills, face) are scaled once
from their source straight to the physical size."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LW, LH = 1920, 1080                       # logical layout frame
PW, PH = int(os.environ.get('LB_W', 2560)), int(os.environ.get('LB_H', 1440))
S = PW / LW                               # logical -> physical
W, H = LW, LH                             # layout code uses W, H (logical)
FPS = 30
FONTDIR = os.environ.get('LB_FONTS', '/home/claude/fonts/lb/')
GOLD = (226, 182, 92); RED = (214, 38, 48); YEL = (255, 230, 0); CREAM = (245, 236, 215); INK = (12, 13, 18); WHITE = (255, 255, 255)

def P(v): return v * S
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3

# ---------------- fonts with logical metrics ----------------
class LFont:
    """A real font at size*S; its metrics are reported in logical units."""
    def __init__(self, real, size): self.real = real; self.size = size
    def getlength(self, txt): return self.real.getlength(txt) / S
    def getbbox(self, txt, **k):
        if 'stroke_width' in k: k['stroke_width'] = int(round(k['stroke_width'] * S))
        b = self.real.getbbox(txt, **k); return tuple(v / S for v in b)
_FC = {}
def font(name, size, wght=None):
    k = (name, int(size), wght)
    if k not in _FC:
        f = ImageFont.truetype(FONTDIR + name, max(1, int(round(size * S))))
        if wght is not None:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        _FC[k] = LFont(f, size)
    return _FC[k]
def MS(size, w=600): return font('Montserrat-VF.ttf', size, w)
def CZ(size, w=700): return font('Cinzel-VF.ttf', size, w)
def SE(size): return font('SpecialElite-Regular.ttf', size)
def PF(size): return font('PlayfairDisplay-Italic-VF.ttf', size, 500)
def BC(size): return font('BarlowCondensed-SemiBold.ttf', size)

# ---------------- canvas: PIL image at physical size, drawing API in logical units ----------------
def _xy(xy):
    if isinstance(xy, (list, tuple)) and xy and isinstance(xy[0], (list, tuple)): return [(x * S, y * S) for x, y in xy]
    return tuple(v * S for v in xy)
class Canvas:
    def __init__(self, w=LW, h=LH, img=None):
        self.w, self.h = w, h
        self.img = img if img is not None else Image.new('RGBA', (max(1, int(round(w * S))), max(1, int(round(h * S)))), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
    @property
    def width(self): return self.w
    @property
    def height(self): return self.h
    def text(self, xy, txt, font=None, fill=None, anchor=None, stroke_width=0, stroke_fill=None, **k):
        self.d.text(_xy(xy), txt, font=font.real, fill=fill, anchor=anchor, stroke_width=int(round(stroke_width * S)), stroke_fill=stroke_fill)
    def line(self, xy, fill=None, width=1, **k): self.d.line(_xy(xy), fill=fill, width=max(1, int(round(width * S))))
    def rectangle(self, xy, fill=None, outline=None, width=1): self.d.rectangle(_xy(xy), fill=fill, outline=outline, width=max(1, int(round(width * S))))
    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(_xy(xy), radius * S, fill=fill, outline=outline, width=max(1, int(round(width * S))))
    def ellipse(self, xy, fill=None, outline=None, width=1): self.d.ellipse(_xy(xy), fill=fill, outline=outline, width=max(1, int(round(width * S))))
    def polygon(self, xy, fill=None, outline=None, width=1): self.d.polygon(_xy(xy), fill=fill, outline=outline, width=max(1, int(round(width * S))))
    def arc(self, xy, start, end, fill=None, width=1): self.d.arc(_xy(xy), start, end, fill=fill, width=max(1, int(round(width * S))))
    def chord(self, xy, start, end, fill=None, outline=None, width=1): self.d.chord(_xy(xy), start, end, fill=fill, outline=outline, width=max(1, int(round(width * S))))
    def paste(self, sprite, cx, cy, a=1.0, sc=1.0, rot=0.0):
        """paste a Sprite/Canvas or a physical PIL image centred at logical (cx, cy)"""
        im = sprite.img if isinstance(sprite, Canvas) else sprite
        if a <= 0: return
        if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
        if a < 0.999:
            A = np.asarray(im).copy(); A[..., 3] = (A[..., 3] * a).astype(np.uint8); im = Image.fromarray(A)
        self.img.alpha_composite(im, (int(round(cx * S - im.width / 2)), int(round(cy * S - im.height / 2))))
    def paste_tl(self, sprite, x, y):
        im = sprite.img if isinstance(sprite, Canvas) else sprite
        self.img.alpha_composite(im, (int(round(x * S)), int(round(y * S))))
    def blur(self, r): self.img = self.img.filter(ImageFilter.GaussianBlur(r * S)); self.d = ImageDraw.Draw(self.img); return self
def shadow_text(d, xy, txt, f, fill, anchor='la', sh=3, sa=170):
    if len(fill) == 4: sa = int(sa * fill[3] / 255)
    if sa > 0: d.text((xy[0] + sh, xy[1] + sh), txt, font=f, fill=(0, 0, 0, sa), anchor=anchor)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)
def label(d, xy, txt, f, col, a=1.0, anchor='mm', sh=3):
    if a > 0: shadow_text(d, xy, txt, f, col[:3] + (int(255 * a),), anchor=anchor, sh=sh)
def typed(txt, u): return txt[:int(len(txt) * cl(u))]

def comp(fr, cv):
    """composite a Canvas (physical RGBA) over a physical float frame"""
    O = np.asarray(cv.img if isinstance(cv, Canvas) else cv).astype(np.float32); A = O[..., 3:] / 255
    return fr * (1 - A) + O[..., :3] * A

# ---------------- pictures (physical) ----------------
def warp_cover(src, z=1.0, fx=0.5, fy=0.45, out=(None, None)):
    """cover-fit src into the physical frame, zoom z about focus (fx, fy); one resample only"""
    ow, oh = out[0] or PW, out[1] or PH
    h, w = src.shape[:2]; base = max(ow / w, oh / h); s = base * z
    cw, ch = ow / s, oh / s; cx, cy = w * fx, h * fy
    x0 = min(max(cx - cw / 2, 0), w - cw); y0 = min(max(cy - ch / 2, 0), h - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(src, M, (ow, oh), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def sharpen(fr8, amt=0.45, sig=1.4):
    bl = cv2.GaussianBlur(fr8, (0, 0), sig * S); return cv2.addWeighted(fr8, 1 + amt, bl, -amt, 0)
def zoom_frame(fr, z, cx=0.5, cy=0.5):
    Mz = cv2.getRotationMatrix2D((PW * cx, PH * cy), 0, z)
    return cv2.warpAffine(np.asarray(fr, np.float32), Mz, (PW, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
_IMG = {}
def load_rgb(path):
    if path not in _IMG:
        im = cv2.imread(path)
        if im is None: raise SystemExit('missing image ' + path)
        _IMG[path] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _IMG[path]
_VIG = None
def vignette(fr, k=0.55):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:PH, 0:PW]; r = np.hypot((xx - PW / 2) / (PW * 0.62), (yy - PH / 2) / (PH * 0.62))
        _VIG = np.clip(1 - 0.9 * np.clip(r - 0.35, 0, 1) ** 1.4, 0, 1).astype(np.float32)[..., None]
    return fr * (1 - k + k * _VIG)
def letterbox(fr, k):
    h = int(PH * 0.10 * k); fr[:h] = 0; fr[PH - h:] = 0 if h else fr[PH - h:]; return fr

class Reader:
    def __init__(self, p):
        self.cap = cv2.VideoCapture(p); self.i = -1; self.last = None
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
    def get(self, idx, rgba=False):
        idx = max(0, min(self.n - 1, idx))
        if idx < self.i or idx - self.i > 40: self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx); self.i = idx - 1
        while self.i < idx:
            ok, fr = self.cap.read()
            if not ok: break
            self.i += 1; self.last = fr
        return self.last
_RD = {}
def reader(p):
    if p not in _RD:
        if len(_RD) > 6: k = next(iter(_RD)); _RD.pop(k).cap.release()
        _RD[p] = Reader(p)
    return _RD[p]
class RGBAReader:
    """lossless FFV1 RGBA face layers (5.8b) via ffmpeg pipe, sequential with seek"""
    def __init__(self, p, w, h):
        import subprocess
        self.p, self.w, self.h = p, w, h; self.i = -1; self.proc = None; self.last = None; self.sp = subprocess
    def _open(self, idx):
        if self.proc: self.proc.kill()
        self.proc = self.sp.Popen(['ffmpeg', '-v', 'error', '-i', self.p, '-vf', f'select=gte(n\\,{idx})', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'],
                                  stdout=self.sp.PIPE, bufsize=10 ** 8)
        self.i = idx - 1
    def get(self, idx):
        if self.proc is None or idx < self.i or idx - self.i > 30: self._open(idx)
        while self.i < idx:
            b = self.proc.stdout.read(self.w * self.h * 4)
            if len(b) < self.w * self.h * 4: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 4); self.i += 1
        return self.last

# ---------------- common sprites ----------------
def stamp_sprite(txt, col=(200, 30, 36), size=64, rot=-8):
    f = MS(size, 900); tw = f.getlength(txt); sp = Canvas(tw + 70, size * 1.7)
    sp.rounded_rectangle((5, 5, sp.w - 5, sp.h - 5), 10, outline=col + (235,), width=7)
    sp.text((sp.w / 2, sp.h / 2), txt, font=f, fill=col + (235,), anchor='mm')
    sp.img = sp.img.rotate(rot, expand=True, resample=Image.BICUBIC); return sp
def stamp_at(cv, t, t0, txt, cx, cy, size=64, col=(200, 30, 36), rot=-8):
    if t < t0: return
    k = eout((t - t0) / 0.16); cv.paste(stamp_sprite(txt, col, size, rot), cx, cy, k, 1.7 - 0.7 * k)
_FD = None; _FC_CROP = {}
def face_crop(img, aspect=1.0, head=0.42):
    """Crop a real portrait around its face (YuNet). aspect = h/w of the crop; head = face height as a share of the crop
    height. Falls back to a top-centre crop when no face is found. Used by coins, vintage cards and character intros."""
    global _FD
    k = (id(img), aspect, head)
    if k in _FC_CROP: return _FC_CROP[k]
    H_, W_ = img.shape[:2]; sc = 960 / max(H_, W_); sm = cv2.resize(img, (int(W_ * sc), int(H_ * sc)), interpolation=cv2.INTER_AREA)
    if _FD is None: _FD = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (320, 320), 0.6)
    _FD.setInputSize((sm.shape[1], sm.shape[0])); _, f = _FD.detect(cv2.cvtColor(sm, cv2.COLOR_RGB2BGR))
    if f is not None and len(f):
        x, y, w, h = (f[np.argmax(f[:, 2] * f[:, 3])][:4] / sc)
        ch = min(H_, h / head); cw = min(W_, ch / aspect); ch = cw * aspect
        cx, cy = x + w / 2, y + h * 0.45
        x0 = int(np.clip(cx - cw / 2, 0, W_ - cw)); y0 = int(np.clip(cy - ch * 0.42, 0, H_ - ch))
    else:
        cw = min(W_, H_ / aspect); ch = cw * aspect; x0 = int((W_ - cw) / 2); y0 = 0
    out = img[y0:y0 + int(ch), x0:x0 + int(cw)]; _FC_CROP[k] = out; return out

_COIN = {}
def coin(name, r, state='gold', portrait=None):
    """medallion: a portrait (physical RGB array) or a struck name coin; states gold/red/white/dark"""
    k = (name, r, state, id(portrait) if portrait is not None else None)
    if k in _COIN: return _COIN[k]
    rim = {'gold': GOLD, 'red': RED, 'white': (235, 235, 240), 'dark': (90, 80, 70)}[state]
    sp = Canvas(2 * r + 12, 2 * r + 12); c = sp.w / 2
    if portrait is not None:
        pr = int(round(2 * r * S)); im = cv2.resize(face_crop(portrait, 1.0, 0.50), (pr, pr), interpolation=cv2.INTER_AREA)
        if state == 'dark': im = (im * 0.45).astype(np.uint8)
        pim = Image.fromarray(im).convert('RGBA'); mk = Image.new('L', (pr, pr), 0); ImageDraw.Draw(mk).ellipse((0, 0, pr - 1, pr - 1), fill=255)
        pim.putalpha(mk); sp.img.alpha_composite(pim, (int(round((c - r) * S)), int(round((c - r) * S))))
        sp.ellipse((c - r, c - r, c + r, c + r), outline=rim + (255,), width=5)
    else:
        base = {'gold': (176, 136, 62), 'red': (150, 40, 40), 'white': (205, 205, 210), 'dark': (70, 64, 56)}[state]
        for i in range(int(r), 0, -2):
            f_ = 0.75 + 0.45 * (1 - i / r); sp.ellipse((c - i, c - i, c + i, c + i), fill=tuple(int(min(255, v * f_)) for v in base) + (255,))
        sp.ellipse((c - r, c - r, c + r, c + r), outline=rim + (255,), width=4)
        sp.ellipse((c - r * 0.78, c - r * 0.78, c + r * 0.78, c + r * 0.78), outline=(60, 40, 20, 140), width=1)
        f = CZ(r * 0.30, 700); nm = name[:10]
        while f.getlength(nm) > r * 1.4 and f.size > 6: f = CZ(f.size * 0.9, 700)
        sp.text((c, c), nm, font=f, fill=(40, 26, 12, 255), anchor='mm')
    _COIN[k] = sp; return sp

def encoder(out, w=None, h=None, crf=14):
    import subprocess
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w or PW}x{h or PH}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)

def clear_x(img, card_w_frac=0.20, xs=(0.74, 0.26, 0.50)):
    """Where a card can sit without covering a face in the picture behind it (6.9a: never over a face).
    img: the base picture as RGB; returns the first x (share of width) whose card band misses every face, else the one farthest away."""
    global _FD
    H_, W_ = img.shape[:2]; sc = 960 / max(H_, W_); sm = cv2.resize(img, (int(W_ * sc), int(H_ * sc)), interpolation=cv2.INTER_AREA)
    if _FD is None: _FD = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (320, 320), 0.6)
    _FD.setInputSize((sm.shape[1], sm.shape[0])); _, f = _FD.detect(cv2.cvtColor(sm, cv2.COLOR_RGB2BGR))
    if f is None or not len(f): return xs[0]
    faces = [((x + w / 2) / sm.shape[1], w / sm.shape[1]) for x, y, w, h in f[:, :4]]
    def gap(cx): return min(abs(cx - fx) - (card_w_frac + fw) / 2 for fx, fw in faces)
    for cx in xs:
        if gap(cx) > 0.02: return cx
    return max(xs, key=gap)
