import json, math, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from keyer import key

W, H, FPS = 1920, 1080, 60
LEAKS = []
TL = json.load(open("tl.json"))
DUR = TL["dur"]

FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
def font(sz, w=900):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def eout(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eback(x):
    x = min(max(x, 0), 1); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- images ----------
IMG = {}
def img(n):
    if n not in IMG:
        p = f"img/sc_{n:02d}.webp" if isinstance(n, int) else n
        a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        a = cv2.resize(a, (2560, int(2560 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(a, (0, 0), 2.0)
        a = cv2.addWeighted(a, 1.5, bl, -0.5, 0)
        IMG[n] = a
    return IMG[n]

def kb(a, p, z0, z1, cx0, cy0, cx1, cy1):
    """Ken Burns: zoom z (1 = fit), centre fractions."""
    h, w = a.shape[:2]
    e = ease(p)
    z = z0 + (z1 - z0) * e
    cx = (cx0 + (cx1 - cx0) * e) * w; cy = (cy0 + (cy1 - cy0) * e) * h
    s = max(W / w, H / h) * z
    cw, ch = W / s, H / s
    cx = min(max(cx, cw / 2), w - cw / 2); cy = min(max(cy, ch / 2), h - ch / 2)
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- face video ----------
FACE_CACHE = {}
def face_frames(a, b):
    k = (a, b)
    if k not in FACE_CACHE:
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", "/mnt/user-data/uploads/Test.MOV", "-t", f"{b-a:.3f}",
               "-vf", "scale=1920:1080:flags=lanczos,fps=60", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = subprocess.run(cmd, capture_output=True).stdout
        FACE_CACHE.clear()
        FACE_CACHE[k] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return FACE_CACHE[k]

face_map = []  # (t0,t1,src0,src1,blockidx,pieceidx)
for bi, (kind, b0, b1, segs) in enumerate(TL["blocks"]):
    if kind != "face": continue
    t = b0
    for pi, (a, b) in enumerate(segs):
        face_map.append((t, t + (b - a), a, b, bi, pi)); t += (b - a) + 0.05

FACE_BG = {1: 'closeup', 3: 'party', 5: 'golan', 7: 'transmit', 9: 'portrait'}
BG_CACHE = {}
def face_bg(bi, t):
    n = FACE_BG.get(bi, 'closeup')
    a = clipframe(n, (t * 0.6) % 4.8)
    a = cv2.resize(a, (480, 270)); a = cv2.GaussianBlur(a, (0, 0), 5); a = cv2.resize(a, (W, H))
    return (a.astype(np.float32) * 0.5).astype(np.uint8)

HX, HY = 1218, 300
xg = np.arange(W, dtype=np.float32)[None, :]
KEYG = np.clip(1.06 - 0.16 * (xg - 1120) / 240.0, 0.9, 1.06)          # Rembrandt key from left
WARM = np.stack([KEYG * 1.01, KEYG, KEYG * 0.99], -1)
yg = np.arange(H, dtype=np.float32)[:, None, None]
VFALL = np.ones_like(yg)
COOL = None
_rb = np.random.default_rng(7); BOKEH = np.zeros((H, W, 3), np.float32)
for _ in range(22):
    cx, cy, r = _rb.uniform(0, W), _rb.uniform(150, H - 150), _rb.uniform(18, 70)
    col = [(255, 170, 80), (90, 170, 255), (255, 210, 140)][_rb.integers(0, 3)]
    cv2.circle(BOKEH, (int(cx), int(cy)), int(r), [c * _rb.uniform(0.15, 0.4) for c in col], -1, cv2.LINE_AA)
BOKEH = cv2.GaussianBlur(BOKEH, (0, 0), 9) * 0.45
def face_bg2(bi, t):
    a = clipframe('studio', 4.8 - abs((t * 0.6) % 9.6 - 4.8))
    a = cv2.GaussianBlur(a, (0, 0), 3.0).astype(np.float32) * 1.05 * VIG
    return a

def face_frame(t):
    for (t0, t1, a, b, bi, pi) in face_map:
        if t0 <= t < t1 + 0.05:
            fr = face_frames(a, b)
            i = min(int((t - t0) * FPS), len(fr) - 1)
            rgb, al = key(fr[i])
            f = rgb.astype(np.float32)
            # subject grade: desaturate shirt a bit, contrast, warm key / cool shadow side
            bl = cv2.GaussianBlur(f, (0, 0), 1.4); f = np.clip(f * 1.35 - bl * 0.35, 0, 255)   # crisp detail
            g = f.mean(-1, keepdims=True); f = g + (f - g) * 1.12                            # natural vibrance
            f = np.clip((f - 120) * 1.08 + 128, 0, 255)                                     # bright, punchy
            f = f * WARM * VFALL
            al = al.astype(np.float32) / 255
            # rim light on the shadow (right) edge
            er = cv2.erode(al, np.ones((9, 9), np.uint8))
            edge = np.clip(al - er, 0, 1)
            edge = cv2.GaussianBlur(edge, (0, 0), 2.5) * np.clip((xg - HX - 60) / 250, 0, 1)
            rim = edge[..., None] * np.array([110, 170, 255], np.float32) * 0.5
            bg = face_bg2(bi, t)
            out = f * al[..., None] + bg * (1 - al[..., None]) + rim
            # smooth breathing zoom in/out on the face
            z = 1.0 + 0.07 * (0.5 - 0.5 * math.cos(2 * math.pi * (t - t0) / 7.0))
            M = np.float32([[z, 0, (1 - z) * HX - 120], [0, z, (1 - z) * HY + 95]])
            out = cv2.warpAffine(np.clip(out, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            return out
    return None

# ---------- video clips ----------
CLIPC = {}
import os
def clipframe(name, sec):
    if not os.path.exists(f"clips/{name}.mp4"):
        p = f"stills/{name}.png" if os.path.exists(f"stills/{name}.png") else f"stills/{name}.webp"
        a = img(p)
        return kb(a, min(sec / 6, 1), 1.0, 1.12, .5, .5, .52, .48)
    if name not in CLIPC:
        if len(CLIPC) > 1: CLIPC.pop(next(iter(CLIPC)))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"clips/{name}.mp4", "-vf", "scale=1920:1080:flags=lanczos",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        fps = float(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f"clips/{name}.mp4"], capture_output=True, text=True).stdout.strip()))
        CLIPC[name] = (np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), fps)
    fr, fps = CLIPC[name]
    return fr[min(int(sec * fps), len(fr) - 1)]
def vid(name, off=0.0, z0=1.0, z1=1.06, speed=1.0, c=(.5, .5)):
    def f(p, t, _st={}):
        k = id(f)
        if k not in _st: _st[k] = t
        sec = off + (t - _st[k]) * speed
        a = clipframe(name, sec)
        z = z0 + (z1 - z0) * ease(p)
        if abs(z - 1) < 1e-3: return a
        M = np.float32([[z, 0, (1 - z) * W * c[0]], [0, z, (1 - z) * H * c[1]]])
        return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    return f

# ---------- maps ----------
MAPS = {}
def mp(name):
    if name not in MAPS:
        MAPS[name] = cv2.cvtColor(cv2.imread(f"gfx/{name}.png"), cv2.COLOR_BGR2RGB)
    return MAPS[name]
MAPDEF = {"map_wide": (-80, 55, -50, 50), "map_me": (26, 44, 25.5, 38.5)}
def geo(name, lon, lat):
    l0, l1, a0, a1 = MAPDEF[name]; h, w = mp(name).shape[:2]
    return ((lon - l0) / (l1 - l0) * w, (a1 - lat) / (a1 - a0) * h)
CITY = {"ALEXANDRIA": (29.92, 31.2), "TEL AVIV": (34.78, 32.08), "DAMASCUS": (36.3, 33.51),
        "BUENOS AIRES": (-58.4, -34.6), "GOLAN HEIGHTS": (35.75, 33.0)}

def map_shot(name, p, cam0, cam1, route=None, pins=(), rp=None, waves=None):
    a = mp(name); h, w = a.shape[:2]
    e = ease(p)
    z = cam0[0] + (cam1[0] - cam0[0]) * e
    lon = cam0[1] + (cam1[1] - cam0[1]) * e; lat = cam0[2] + (cam1[2] - cam0[2]) * e
    cx, cy = geo(name, lon, lat)
    s = W / w * z
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    fr = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def S(lo, la):
        x, y = geo(name, lo, la); return (x * s + M[0, 2], y * s + M[1, 2])
    im = Image.fromarray(fr); ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    gl = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(gl)
    if route:
        q = ease(rp if rp is not None else p)
        A = S(*CITY[route[0]]); B = S(*CITY[route[1]])
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - abs(B[0] - A[0]) * 0.25
        pts = []
        for i in range(int(80 * q) + 1):
            u = i / 80
            pts.append(((1 - u) ** 2 * A[0] + 2 * (1 - u) * u * mx + u * u * B[0], (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * my + u * u * B[1]))
        if len(pts) > 1:
            for i in range(0, len(pts) - 1, 2):
                d.line([pts[i], pts[i + 1]], fill=(255, 225, 120, 255), width=6)
            gd.line(pts, fill=(255, 170, 40, 200), width=22)
            hx, hy = pts[-1]; gd.ellipse([hx - 22, hy - 22, hx + 22, hy + 22], fill=(255, 230, 150, 255))
    for (nm, t0) in pins:
        k = min(max((p - t0) * 4, 0), 1)
        if k <= 0: continue
        x, y = S(*CITY[nm]); r = 14 * eback(k)
        pulse = (p * 6) % 1
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 60, 50, 255), outline=(255, 255, 255, 255), width=4)
        rr = 14 + 60 * pulse
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 80, 60, int(255 * (1 - pulse))), width=4)
        f = font(44, 900)
        tw = d.textlength(nm, font=f)
        bx, by = x + 30, y - 70
        d.rounded_rectangle([bx - 16, by - 8, bx + tw + 16, by + 56], 14, fill=(10, 14, 20, int(190 * k)), outline=(255, 255, 255, int(90 * k)), width=2)
        d.text((bx, by), nm, font=f, fill=(255, 255, 255, int(255 * k)))
    if waves:
        x, y = S(*CITY[waves])
        for j in range(4):
            ph = (p * 2.5 + j / 4) % 1; rr = 20 + ph * 380
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(120, 220, 255, int(200 * (1 - ph))), width=5)
    gl = gl.filter(ImageFilter.GaussianBlur(12))
    im = Image.alpha_composite(im.convert("RGBA"), gl); im = Image.alpha_composite(im, ov)
    return np.asarray(im.convert("RGB"))

# ---------- text helpers ----------
def text_rgba(lines, size, colors, stroke=0, glow=None, spacing=10, weight=900):
    f = font(size, weight)
    ws = [int(f.getlength(l)) for l in lines]
    asc, desc = f.getmetrics(); lh = asc + desc
    Wt, Ht = max(ws) + 80, (lh + spacing) * len(lines) + 80
    im = Image.new("RGBA", (Wt, Ht)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (Wt - ws[i]) // 2; y = 40 + i * (lh + spacing)
        d.text((x, y), l, font=f, fill=colors[i % len(colors)], stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    if glow:
        g = im.filter(ImageFilter.GaussianBlur(glow)); im = Image.alpha_composite(g, im)
    sh = Image.new("RGBA", im.size); sh.paste((0, 0, 0, 200), (0, 0), im.split()[3].filter(ImageFilter.GaussianBlur(14)))
    return Image.alpha_composite(sh, im)

TXC = {}
def paste(fr, rgba, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01: return fr
    if scale != 1.0:
        rgba = rgba.resize((max(1, int(rgba.width * scale)), max(1, int(rgba.height * scale))), Image.BICUBIC)
    x0, y0 = int(cx - rgba.width / 2), int(cy - rgba.height / 2)
    a = np.asarray(rgba).astype(np.float32)
    x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + rgba.width, W), min(y0 + rgba.height, H)
    if x2 <= x1 or y2 <= y1: return fr
    sub = a[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    al = sub[..., 3:4] / 255 * alpha
    reg = fr[y1:y2, x1:x2].astype(np.float32)
    fr[y1:y2, x1:x2] = (sub[..., :3] * al + reg * (1 - al)).astype(np.uint8)
    return fr

def glass(fr, x0, y0, x1, y1, alpha=1.0, r=36):
    x0, y0, x1, y1 = map(int, (max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)))
    if x1 <= x0 or y1 <= y0: return fr
    reg = fr[y0:y1, x0:x1]
    bl = cv2.GaussianBlur(reg, (0, 0), 22).astype(np.float32)
    bl = bl * 0.55 + 255 * 0.10
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.rectangle(mask, (r, 0), (x1 - x0 - r, y1 - y0), 255, -1); cv2.rectangle(mask, (0, r), (x1 - x0, y1 - y0 - r), 255, -1)
    for cx, cy in [(r, r), (x1 - x0 - r, r), (r, y1 - y0 - r), (x1 - x0 - r, y1 - y0 - r)]: cv2.circle(mask, (cx, cy), r, 255, -1)
    m = (mask.astype(np.float32) / 255 * alpha)[..., None]
    out = bl * m + reg.astype(np.float32) * (1 - m)
    border = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255 * 0.45 * alpha
    out = out * (1 - border) + 255 * border
    fr[y0:y1, x0:x1] = out.astype(np.uint8)
    return fr

# ---------- captions ----------
Y, Wh = (255, 214, 0, 255), (255, 255, 255, 255)
CAPS = []  # (t0,t1,lines,size,colors,pos,style)
def cap(t0, t1, lines, size=120, colors=(Wh, Y), pos="low", style="glass"):
    CAPS.append((t0, t1, lines, size, colors, pos, style))

def draw_caps(fr, t):
    for (t0, t1, lines, size, colors, pos, style) in CAPS:
        if not (t0 <= t < t1): continue
        k = (tuple(lines), size, str(colors))
        if k not in TXC:
            if style == "none": TXC[k] = text_rgba(list(lines), size, list(colors), stroke=0, glow=10)
            else: TXC[k] = text_rgba([" ".join(lines)], 58, [colors[-1]], stroke=0, glow=None, weight=800)
        im = TXC[k]
        pin = eback((t - t0) / 0.28); pout = 1 - ease((t - (t1 - 0.2)) / 0.2)
        sc = 0.75 + 0.25 * pin
        sc *= 1 + 0.03 * (t - t0)  # slow push
        al = min(1, (t - t0) / 0.12) * pout
        if style == "none":   # statement title: darken frame, big centred text
            fr = (fr.astype(np.float32) * (1 - 0.45 * al)).astype(np.uint8)
            fr = paste(fr, im, 960, 540, sc, al)
        else:                 # lower caption sitting low, above the bottom bar
            fr = paste(fr, im, 960, H - BAR / 2 + 4, 0.8, al)
    return fr

# ---------- grading ----------
lut_r = np.clip(255 * (np.linspace(0, 1, 256) ** 0.95) * 1.04, 0, 255)
x = np.linspace(0, 1, 256); s_curve = x + 0.18 * np.sin(2 * np.pi * x) * -0.5 * (1 - x) * x * 4
s_curve = np.clip(x + (x - 0.5) * 0.18 - 0.02, 0, 1)
LUT = np.zeros((256, 1, 3), np.uint8)
LUT[:, 0, 0] = np.clip(255 * (s_curve + 0.02 * x), 0, 255)          # warm highs
LUT[:, 0, 1] = np.clip(255 * (s_curve * 0.99 + 0.01), 0, 255)
LUT[:, 0, 2] = np.clip(255 * (s_curve * 0.93 + 0.06 * (1 - x) * 0.8 + 0.01), 0, 255)  # teal shadows
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3).clip(0.45, 1).astype(np.float32)[..., None]
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 4, (H, W, 1)).astype(np.float32) for _ in range(8)]
def grade(fr, i, strength=1.0):
    g = cv2.LUT(fr, LUT)
    f = g.astype(np.float32) * 1.1 * VIG + GRAIN[i % 8]
    return np.clip(f, 0, 255).astype(np.uint8)

# ---------- shots ----------
SH = []  # (t0,t1,fn)
def shot(t0, t1, fn): SH.append((t0, t1, fn))
def ims(n, z0=1.05, z1=1.2, c0=(.5, .5), c1=(.5, .5)):
    return lambda p, t: kb(img(n), p, z0, z1, c0[0], c0[1], c1[0], c1[1])

def black(p, t): return np.zeros((H, W, 3), np.uint8)

def date_card(text, sub=None, base=None):
    def f(p, t):
        fr = base(p, t) if base else np.zeros((H, W, 3), np.uint8)
        fr = (fr.astype(np.float32) * 0.45).astype(np.uint8) if base else fr
        n = int(len(text) * min(1, p * 2.2))
        k = (text[:n],)
        if k not in TXC: TXC[k] = text_rgba([text[:n] or " "], 150, [Wh], glow=6)
        fr = paste(fr, TXC[k], 960, 500, 1 + 0.05 * p)
        if sub and p > 0.4:
            k2 = ("sub", sub)
            if k2 not in TXC: TXC[k2] = text_rgba([sub], 56, [Y], weight=700)
            fr = paste(fr, TXC[k2], 960, 640, 1, min(1, (p - 0.4) * 4))
        return fr
    return f

def id_card(p, t):
    fr = kb(img("img2/a18.png"), 0.3, 1.2, 1.25, .5, .5, .5, .5)
    fr = cv2.GaussianBlur(fr, (0, 0), 12); fr = (fr * 0.4).astype(np.uint8)
    k = "idcard"
    if k not in TXC:
        card = Image.new("RGBA", (1100, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([0, 0, 1099, 639], 30, fill=(214, 200, 170, 255), outline=(120, 90, 50, 255), width=6)
        d.rectangle([0, 0, 1099, 110], fill=(30, 90, 60, 255))
        d.text((550, 55), "SYRIAN ARAB REPUBLIC  ·  IDENTITY", font=font(44, 800), fill=(240, 230, 200), anchor="mm")
        ph = Image.fromarray(cv2.resize(img("img2/a19.png")[150:1100, 830:1630], (330, 400))).convert("L").convert("RGBA")
        card.paste(ph, (50, 160))
        d.rectangle([50, 160, 380, 560], outline=(60, 40, 20), width=4)
        for i, (a, b) in enumerate([("NAME", "KAMEL AMIN THAABET"), ("PROFESSION", "BUSINESSMAN"), ("STATUS", "PATRIOT"), ("CONNECTIONS", "ARMY GENERALS")]):
            d.text((420, 170 + i * 100), a, font=font(30, 600), fill=(110, 80, 50))
            d.text((420, 205 + i * 100), b, font=font(48, 900), fill=(30, 25, 20))
        TXC[k] = card
    sc = 0.6 + 0.4 * eback(p / 0.2)
    rot = TXC[k].rotate(-4 + 3 * ease(p), resample=Image.BICUBIC, expand=True)
    fr = paste(fr, rot, 960, 540, sc * (1 + 0.06 * p))
    if p > 0.62:
        k2 = "fake"
        if k2 not in TXC:
            st = text_rgba(["FAKE"], 200, [(230, 30, 30, 255)], weight=900)
            TXC[k2] = st.rotate(14, expand=True, resample=Image.BICUBIC)
        q = min(1, (p - 0.62) * 6)
        fr = paste(fr, TXC[k2], 1180, 500, 2.2 - 1.2 * eout(q), q)
    return fr

def reveal(p, t):
    fr = kb(img(1), p, 1.15, 1.3, .45, .4, .45, .38)
    if p < 0.12:  # glitch
        sh = int(40 * math.sin(t * 90))
        fr = fr.copy(); fr[:, :, 0] = np.roll(fr[:, :, 0], sh, 1); fr[:, :, 2] = np.roll(fr[:, :, 2], -sh, 1)
    return fr

def kinetic(words, base):
    def f(p, t):
        fr = base(p, t); fr = (fr.astype(np.float32) * 0.5).astype(np.uint8)
        n = len(words)
        for i, (w, c) in enumerate(words):
            q = (p * n * 1.15) - i
            if q <= 0: continue
            k = ("kin", w, str(c))
            if k not in TXC: TXC[k] = text_rgba([w], 110, [c], weight=900)
            fr = paste(fr, TXC[k], 960, 330 + i * 170, 0.7 + 0.3 * eback(min(q, 1)), min(1, q * 3))
        return fr
    return f

def morse_fx(base):
    def f(p, t):
        fr = base(p, t)
        ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
        pat = "-- --- ... ... .- -.. -.. .- -- .- ... -.-. ..- ..."
        x = 160; y = 820; shown = int(len(pat) * min(1, p * 1.3))
        for ch in pat[:shown]:
            if ch == ".": d.ellipse([x, y - 12, x + 24, y + 12], fill=(255, 214, 0, 255)); x += 44
            elif ch == "-": d.rounded_rectangle([x, y - 12, x + 70, y + 12], 12, fill=(255, 214, 0, 255)); x += 92
            else: x += 40
        g = ov.filter(ImageFilter.GaussianBlur(10))
        im = Image.alpha_composite(Image.fromarray(fr).convert("RGBA"), g); im = Image.alpha_composite(im, ov)
        return np.asarray(im.convert("RGB"))
    return f

def triang(p, t):
    fr = map_shot("map_me", 0.5, (4.2, 36.0, 33.2), (4.2, 36.0, 33.2))
    fr = (fr.astype(np.float32) * 0.8).astype(np.uint8)
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    tx, ty = 1180, 470
    for (sx, sy) in [(300, 950), (1700, 1000), (420, 120)]:
        q = ease(p * 1.6)
        ex, ey = sx + (tx - sx) * q * 1.1, sy + (ty - sy) * q * 1.1
        d.line([(sx, sy), (ex, ey)], fill=(120, 220, 255, 230), width=6)
        d.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=(120, 220, 255, 255))
    if t >= 91.78:
        r = 60 + 30 * math.sin(t * 12)
        d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=(255, 50, 50, 255), width=8)
        d.text((tx + 90, ty - 30), "SIGNAL FOUND", font=font(56, 900), fill=(255, 60, 60, 255))
    g = ov.filter(ImageFilter.GaussianBlur(8))
    im = Image.alpha_composite(Image.fromarray(fr).convert("RGBA"), g); im = Image.alpha_composite(im, ov)
    return np.asarray(im.convert("RGB"))

def endcard(p, t):
    fr = np.zeros((H, W, 3), np.uint8)
    k = "end"
    if k not in TXC: TXC[k] = text_rgba(["LEGENDS", "& BETRAYALS"], 120, [Wh, Y], glow=8)
    return paste(fr, TXC[k], 960, 540, 0.9 + 0.1 * eout(p), min(1, p * 3))

M = lambda *a, **k: (lambda p, t: map_shot(*a, p=p, **k))
def mapf(name, cam0, cam1, **kw): return lambda p, t: map_shot(name, p, cam0, cam1, **kw)

# ===== TIMELINE (word-synced) =====
B = TL["blocks"]
F1, F2, F3, F4, F5 = [(b[1], b[2]) for b in B if b[0] == "face"]
V = vid
def kinetic2(items, base):
    def f(p, t):
        fr = base(p, t); fr = (fr.astype(np.float32) * 0.5).astype(np.uint8)
        for i, (w, c, ts) in enumerate(items):
            if t < ts: continue
            q = (t - ts) / 0.25
            k = ("kin", w, str(c))
            if k not in TXC: TXC[k] = text_rgba([w], 110, [c], weight=900, glow=8)
            fr = paste(fr, TXC[k], 960, 360 + i * 160, 0.7 + 0.3 * eback(min(q, 1)), min(1, q * 2))
        return fr
    return f
def reveal_at(text, sub, ts, base):
    def f(p, t):
        fr = base(p, t)
        if t < ts: return fr
        q = min(1, (t - ts) / 0.3)
        fr = (fr.astype(np.float32) * (1 - 0.5 * q)).astype(np.uint8)
        for k, (tx, sz, col, y) in enumerate([(text, 150, Wh, 520), (sub, 56, Y, 640)]):
            kk = ("rv", tx)
            if kk not in TXC: TXC[kk] = text_rgba([tx], sz, [col], glow=8 if k == 0 else None, weight=900 if k == 0 else 700)
            fr = paste(fr, TXC[kk], 960, y, 0.8 + 0.2 * eback(q), q)
        return fr
    return f
shot(0.0, 2.85, date_card("MAY 18, 1965", "DAMASCUS, SYRIA"))
shot(2.85, 4.05, V("aerial", 0.3, 1.0, 1.05))
shot(4.05, 5.9, V("square", 0.0, 1.0, 1.1))
shot(5.9, 7.2, V("square", 1.5, 1.3, 1.4, c=(.5, .55)))
shot(7.2, 9.4, V("square", 3.0, 1.5, 1.62, c=(.6, .6)))
shot(9.4, 11.25, V("portrait", 0.0, 1.0, 1.1, c=(.5, .4)))
shot(11.25, 13.25, id_card)
shot(13.25, 15.4, V("party", 0.0, 1.0, 1.06))
shot(15.4, 16.5, V("party", 2.6, 1.25, 1.32, c=(.62, .4)))
shot(16.5, F1[0], V("handshake", 0.4, 1.0, 1.08))
shot(F1[0], F1[1], lambda p, t: face_frame(t))
shot(F1[1], 23.65, V("closeup", 0.0, 1.0, 1.1, c=(.5, .45)))
shot(23.65, F2[0], reveal_at("ELI COHEN", "HIS REAL NAME", 24.72, V("closeup", 2.4, 1.12, 1.25)))
shot(F2[0], F2[1], lambda p, t: face_frame(t))
shot(F2[1], 30.45, V("alex", 0.3, 1.0, 1.08))
shot(30.45, 32.8, mapf("map_me", (1.0, 33, 31), (2.2, 30.2, 31.3), pins=[("ALEXANDRIA", 0.2)]))
shot(32.8, 35.45, V("handler", 0.3, 1.0, 1.08))
shot(35.45, 40.1, kinetic2([("NEW NAME", Wh, 36.4), ("NEW PAST", Wh, 37.48), ("ONE MISSION", Y, 38.94)], V("handler", 2.6, 1.2, 1.28)))
shot(40.1, 42.8, mapf("map_me", (1.6, 34.9, 32.3), (2.4, 35.8, 32.9), route=("TEL AVIV", "DAMASCUS"), pins=[("TEL AVIV", 0.0), ("DAMASCUS", 0.55)]))
shot(42.8, 45.25, mapf("map_wide", (1.0, -15, 0), (1.25, -30, -10), route=("TEL AVIV", "BUENOS AIRES"), pins=[("TEL AVIV", 0.0), ("BUENOS AIRES", 0.45)]))
shot(45.25, 46.7, V("ba", 0.3, 1.0, 1.06))
shot(46.7, 48.1, V("cafe", 0.3, 1.0, 1.06))
shot(48.1, 50.7, mapf("map_wide", (1.25, -30, -10), (1.6, 20, 20), route=("BUENOS AIRES", "DAMASCUS"), pins=[("BUENOS AIRES", 0.0), ("DAMASCUS", 0.85)]))
shot(50.7, 51.95, V("aerial", 2.6, 1.1, 1.18))
shot(51.95, 55.0, V("party", 1.0, 1.0, 1.1))
shot(55.0, 57.55, V("handshake", 2.3, 1.15, 1.25, c=(.6, .45)))
shot(57.55, 58.85, V("maptable", 0.3, 1.0, 1.08))
shot(58.85, 60.05, V("maptable", 2.6, 1.3, 1.4, c=(.45, .6)))
shot(60.05, 62.9, mapf("map_me", (2.0, 35.5, 33.0), (3.4, 35.75, 33.0), pins=[("GOLAN HEIGHTS", 0.75)]))
shot(62.9, F3[0], V("golan", 0.4, 1.0, 1.1))
shot(F3[0], F3[1], lambda p, t: face_frame(t))
shot(F3[1], 74.55, V("transmit", 0.2, 1.0, 1.08))
shot(74.55, 76.0, V("transmit", 2.6, 1.3, 1.4, c=(.6, .5)))
shot(76.0, 77.85, morse_fx(V("morse", 0.3, 1.0, 1.1)))
shot(77.85, F4[0], mapf("map_me", (2.6, 35.6, 32.8), (2.2, 35.5, 32.8), route=("DAMASCUS", "TEL AVIV"), waves="DAMASCUS", pins=[("DAMASCUS", 0), ("TEL AVIV", 0.25)]))
shot(F4[0], F4[1], lambda p, t: face_frame(t))
shot(F4[1], 86.7, date_card("JANUARY 1965", base=V("truck", 0.0, 1.1, 1.15)))
shot(86.7, 88.8, V("truck", 1.9, 1.0, 1.08))
shot(88.8, 90.55, V("van", 0.5, 1.0, 1.08))
shot(90.55, 92.65, triang)
shot(92.65, 94.8, V("raid", 0.0, 1.0, 1.05))
shot(94.8, 95.85, V("raid", 2.4, 1.2, 1.3, c=(.4, .45)))
shot(95.85, 97.9, V("family", 0.0, 1.0, 1.06))
shot(97.9, 100.0, V("family", 2.1, 1.25, 1.35, c=(.55, .7)))
shot(100.0, 103.35, V("family", 3.6, 1.1, 1.18, c=(.4, .45)))
shot(103.35, 105.55, V("prison", 0.0, 1.0, 1.06))
shot(105.55, 107.45, V("prison", 2.4, 1.3, 1.4, c=(.5, .5)))
shot(107.45, 110.4, V("letter", 0.2, 1.0, 1.1))
shot(110.4, 113.25, V("prison", 4.0, 1.5, 1.6, c=(.5, .4)))
shot(113.25, 117.25, V("closeup", 1.0, 1.05, 1.25, c=(.5, .45)))
shot(117.25, F5[0], morse_fx(V("morse", 2.0, 1.25, 1.4, c=(.65, .55))))
shot(F5[0], F5[1], lambda p, t: face_frame(t))
shot(F5[1], DUR + 1, endcard)
LEAKS += [2.85, F1[1], 28.65, 42.8, 60.05, F4[1], 92.65, 103.35, 113.25, F5[1]]

# captions synced to spoken words
cap(4.08, 6.6, ["A MAN IS HANGED IN THE MAIN SQUARE"], 58, (Wh,))
cap(7.24, 9.3, ["THE WHOLE CITY", "COMES TO WATCH"], 120, (Wh, Y), "mid", "none")
cap(11.30, 13.2, ["KAMEL AMIN THAABET"], 58, (Y,))
cap(13.28, 15.4, ["A RICH SYRIAN BUSINESSMAN"], 58, (Wh,))
cap(15.46, 16.5, ["A PATRIOT"], 58, (Y,))
cap(16.54, F1[0] - 0.05, ["A FRIEND OF GENERALS"], 58, (Wh,))
cap(18.16, F1[1], ["THIS MAN FOOLED AN ENTIRE COUNTRY"], 58, (Y,))
cap(21.64, 23.6, ["BUT THAT WAS", "A LIE."], 150, (Wh, Y), "mid", "none")
cap(26.34, F2[1], ["ISRAEL'S GREATEST SPY"], 58, (Y,))
cap(28.70, 32.8, ["BORN IN ALEXANDRIA, EGYPT"], 58, (Wh,))
cap(32.84, 35.4, ["1960 · ISRAELI INTELLIGENCE"], 58, (Y,))
cap(40.14, 42.7, ["MISSION: GET INSIDE THE SYRIAN GOVERNMENT"], 58, (Y,))
cap(42.82, 47.9, ["BUENOS AIRES · CHARMING THE SYRIAN COMMUNITY"], 58, (Wh,))
cap(48.16, 50.7, ["1962 · DAMASCUS"], 58, (Y,))
cap(51.60, 54.9, ["PARTIES FOR OFFICERS AND POLITICIANS"], 58, (Wh,))
cap(55.06, 57.5, ["THEY TRUSTED HIM WITH EVERYTHING"], 58, (Y,))
cap(57.60, 58.85, ["MILITARY", "SECRETS"], 130, (Wh, Y), "mid", "none")
cap(58.90, 60.0, ["ARMY", "PLANS"], 130, (Wh, Y), "mid", "none")
cap(60.12, F3[0] - 0.05, ["TOURS OF THE GOLAN HEIGHTS FORTIFICATIONS"], 58, (Wh,))
cap(65.16, 69.45, ["DEPUTY DEFENCE MINISTER?"], 58, (Y,))
cap(69.52, F3[1], ["HISTORIANS: PROBABLY A LEGEND"], 58, (Wh,))
cap(72.28, 75.2, ["EVERY NIGHT · NEAR ARMY HEADQUARTERS"], 58, (Wh,))
cap(76.02, 80.2, ["MESSAGES TO TEL AVIV IN MORSE CODE"], 58, (Y,))
cap(81.58, 82.8, ["TOO MANY."], 58, (Wh,))
cap(82.82, 83.8, ["TOO OFTEN."], 58, (Wh,))
cap(83.84, F4[1], ["TOO LONG."], 58, (Y,))
cap(86.74, 90.5, ["SOVIET RADIO-TRACKING EQUIPMENT"], 58, (Wh,))
cap(90.60, 92.6, ["THEY FOLLOWED THE SIGNAL"], 58, (Y,))
cap(92.70, 95.8, ["THEY BROKE DOWN HIS DOOR"], 58, (Wh,))
cap(96.64, 97.9, ["HIS WIFE NADIA"], 58, (Wh,))
cap(97.92, 99.9, ["AND THREE SMALL CHILDREN"], 58, (Y,))
cap(100.00, 103.3, ["WAITING FOR A MAN WHO WOULD NEVER COME BACK"], 58, (Wh,))
cap(105.58, 107.9, ["ONE LAST LETTER"], 58, (Y,))
cap(108.34, 113.0, ['"DON\'T CRY OVER THE PAST. LOOK TO THE FUTURE."'], 58, (Wh,))
cap(113.32, 115.9, ["ONE MAN FOOLED AN ENTIRE COUNTRY"], 58, (Wh,))
cap(116.02, 117.2, ["3 YEARS"], 150, (Y,), "mid", "none")
cap(117.28, F5[0] - 0.05, ["ONE SIGNAL", "ENDED IT"], 140, (Wh, Y), "mid", "none")
cap(120.22, 122.5, ["WOULD YOU HAVE TRUSTED HIM?"], 58, (Y,))
cap(122.60, F5[1], ["TELL ME IN THE COMMENTS"], 58, (Wh,))

json.dump([[a, b] for a, b, _ in SH], open("shots.json", "w"))

BAR = 132

def leak(fr, t):
    for t0 in LEAKS:
        d = t - t0
        if -0.25 < d < 0.45:
            k = math.exp(-((d - 0.05) / 0.16) ** 2)
            x = (d + 0.25) / 0.7
            cx = -400 + x * (W + 800)
            g = np.exp(-(((xx - cx) / 420.0) ** 2)).astype(np.float32)[..., None]
            col = np.array([255, 140, 50], np.float32)
            add = g * col * 0.85 * k + 255 * 0.25 * k
            fr = np.clip(fr.astype(np.float32) + add, 0, 255).astype(np.uint8)
    return fr

# ---------- render ----------
def frame_at(t, i):
    for k, (t0, t1, fn) in enumerate(SH):
        if t0 <= t < t1:
            p = (t - t0) / (t1 - t0)
            fr = fn(p, t)
            # cut punch: 4-frame zoom settle at shot start
            q = (t - t0) * FPS
            if q < 5 and k > 0:
                z = 1 + 0.06 * (1 - q / 5)
                Mz = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
                fr = cv2.warpAffine(fr, Mz, (W, H))
                if q < 2: fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), 0.18 * (1 - q / 2), 0)
            break
    else:
        fr = np.zeros((H, W, 3), np.uint8)
    fr = fr if any(t0 <= t < t1 for (t0, t1, *_r) in face_map) else grade(fr, i)
    fr = leak(fr, t)
    fr[:BAR] = 0; fr[H - BAR:] = 0
    fr = draw_caps(np.ascontiguousarray(fr), t)
    # bars fade in/out at very start / end
    if t < 0.3: fr = (fr * (t / 0.3)).astype(np.uint8)
    return fr

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "chunk":
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; fps = FPS; crf = "10"; preset = "fast"
    else:
        t0, t1, out = 0, DUR, "video_noaudio.mp4"; fps = FPS; crf = "17"; preset = "fast"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(round(t0 * fps)), int(round(t1 * fps))):
        enc.stdin.write(frame_at(i / fps, i).tobytes())
    enc.stdin.close(); enc.wait()
