"""Case-file room, board items, chips tracker, question board, explainers, kinetic text, captions, stills, face."""
import math, os, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFilter
from core import *

# ---------------------------------------------------------------- case-file room (built once)
RW, RH = 4200, 2400
_room = None
def room():
    global _room
    if _room is not None: return _room
    rng = np.random.default_rng(7)
    base = np.zeros((RH, RW, 3), np.float32); yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    base[:] = np.array([30, 24, 20])  # dark charcoal wall (BGR)
    # soft fabric/cork texture, large scale only (no grain)
    n = cv2.resize(rng.random((RH // 24, RW // 24)).astype(np.float32), (RW, RH), interpolation=cv2.INTER_CUBIC)
    base *= (0.85 + 0.3 * n[..., None])
    # warm desk-lamp pools + cool rim from a window
    for cx, cy, r, col, a in [(1300, 700, 1300, (40, 70, 110), 0.9), (3100, 1500, 1200, (40, 62, 95), 0.7), (2100, 200, 1600, (90, 60, 30), 0.35)]:
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r; base += np.array(col) * a * np.clip(1 - d, 0, 1)[..., None] ** 2
    # faint grid of an evidence wall
    for x in range(0, RW, 300): base[:, x:x + 2] *= 0.82
    for y in range(0, RH, 300): base[y:y + 2] *= 0.82
    _room = base; return _room

STAMP_LOG = []
def card_img(kind, w, h, img=None, title=None, lines=(), stamp=None, tag=None):
    """board item sprite (BGRA). kinds: photo, doc, note"""
    pad = 18 if kind == 'photo' else 0
    st = None
    if stamp:   # stamp is built first so the card can make room for it: it must never cover text or a face (QA S-STAMP)
        f = font('mont', 54, 900); tmp = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = tmp.textbbox((0, 0), stamp, font=f)
        st = Image.new('RGBA', (b[2] + 60, b[3] + 60), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rectangle([8, 8, b[2] + 50, b[3] + 50], outline=(200, 30, 30, 235), width=7); sd.text((28, 22), stamp, font=f, fill=(200, 30, 30, 235))
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
        if kind != 'photo': h = max(h, 34 + (70 if title else 0) + 44 * len(lines) + st.height + 30)
    extra_w = (st.width + 30) if (st is not None and kind == 'photo') else 0
    im = Image.new('RGBA', (w + 80 + extra_w, h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([46, 56, 46 + w, 56 + h], fill=(0, 0, 0, 170)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
    x0, y0 = 40, 40
    if kind == 'photo':
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(236, 232, 222, 255))
        if img is not None:
            ph = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); iw, ih = w - 2 * pad, h - 2 * pad - (54 if title else 0)
            r = max(iw / ph.width, ih / ph.height); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
            ph = ph.crop(((ph.width - iw) // 2, max(0, (ph.height - ih) // 4), (ph.width - iw) // 2 + iw, max(0, (ph.height - ih) // 4) + ih)); im.paste(ph, (x0 + pad, y0 + pad))
        if title: d.text((x0 + pad, y0 + h - 58), title.upper(), font=font('type', 34), fill=(30, 30, 30, 255))
    else:
        paper = (226, 214, 188, 255) if kind == 'doc' else (244, 220, 120, 255)
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=paper)
        yy = y0 + 34
        if title: d.text((x0 + 34, yy), title, font=font('type', 40), fill=(25, 25, 25, 255)); yy += 70
        for ln in lines: d.text((x0 + 34, yy), ln, font=font('type', 30), fill=(40, 40, 40, 255)); yy += 44
    STAMP_LOG.append(dict(stamp=stamp, kind=kind, text_box=(x0, y0, x0 + w, yy if kind != 'photo' else y0 + h), stamp_box=None)) if st is not None else None
    if st is not None:
        if kind == 'photo': sx, sy = x0 + w + 20, y0 + h - st.height - 10      # beside the photo, in empty space
        else: sx, sy = x0 + w - st.width - 24, y0 + h - st.height - 18          # under the last text line, bottom-right
        im.alpha_composite(st, (int(sx), int(sy))); STAMP_LOG[-1]['stamp_box'] = (int(sx), int(sy), int(sx) + st.width, int(sy) + st.height)
    d.ellipse([x0 + w // 2 - 13, y0 - 10, x0 + w // 2 + 13, y0 + 16], fill=(200, 35, 35, 255), outline=(90, 10, 10, 255), width=3)  # pin
    if tag:
        f = font('barlow', 40); b = d.textbbox((0, 0), tag.upper(), font=f)
        d.rectangle([x0, y0 + h + 14, x0 + b[2] + 30, y0 + h + 14 + b[3] + 20], fill=(255, 214, 0, 255)); d.text((x0 + 15, y0 + h + 22), tag.upper(), font=f, fill=(10, 10, 10, 255))
    return pil2(im)

class BoardShot:
    """camera glides over the room; items pin in at time t (drop + pin sfx); strings connect items; string can turn red (snap)."""
    def __init__(s, dur, items, keys, strings=(), presenter=None):
        s.dur, s.items, s.keys, s.strings = dur, items, keys, list(strings); s.presenter = presenter
        s.ev = [(0.0, 'board_in', 'whoosh_soft')]
        for it in items:
            it['spr'] = card_img(it['kind'], it['w'], it['h'], it.get('img'), it.get('title'), it.get('lines', ()), it.get('stamp'), it.get('tag'))
            if it.get('t', 0) > 0.05: s.ev.append((it['t'], 'item:' + (it.get('title') or it.get('tag') or it['kind']), 'paper_pin'))
            if it.get('stamp_t'): s.ev.append((it['stamp_t'], 'stamp', 'stamp'))
        for st in s.strings:
            s.ev.append((st['t'], 'string', 'string'))
            if st.get('red_t'): s.ev.append((st['red_t'], 'string_red', 'snap'))
    def cam(s, t):
        k = s.keys
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if a[0] <= t <= b[0]:
                u = ease((t - a[0]) / max(b[0] - a[0], 1e-6)); return tuple(lerp(a[i], b[i], u) for i in (1, 2, 3))
        return k[-1][1:]
    def frame(s, t):
        cx, cy, z = s.cam(t); z *= 1 + 0.015 * math.sin(t * 0.6)  # never fully still
        A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
        out = cv2.warpAffine(room(), A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        pos = {}
        for it in s.items:
            t0 = it.get('t', 0); u = ramp(t, t0, 0.35)
            if u <= 0: continue
            spr = it['spr']; drop = (1 - eout(u)) * -60; sc = z * (1.08 - 0.08 * eout(u)) * it.get('scale', 1.0)
            x, y = it['x'], it['y'] + drop
            ang = it.get('rot', 0)
            M = cv2.getRotationMatrix2D((spr.shape[1] / 2, spr.shape[0] / 2), ang, sc)
            px, py = (x - cx) * z + W / 2, (y - cy) * z + H / 2
            M[0, 2] += px - spr.shape[1] / 2; M[1, 2] += py - spr.shape[0] / 2
            lay = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            al = lay[..., 3:4] / 255 * u; out = out * (1 - al) + lay[..., :3] * al
            pos[it['id']] = (px, py - it['h'] / 2 * sc + 10 * sc)
        for st in s.strings:
            u = ramp(t, st['t'], 0.6)
            if u <= 0 or st['a'] not in pos or st['b'] not in pos: continue
            (x1, y1), (x2, y2) = pos[st['a']], pos[st['b']]; xe, ye = lerp(x1, x2, eout(u)), lerp(y1, y2, eout(u))
            red = st.get('red_t') and t >= st['red_t']
            col = (40, 40, 230) if (red or st.get('red')) else (200, 200, 200)
            sag = 30 * z; pts = np.array([[lerp(x1, xe, k), lerp(y1, ye, k) + math.sin(math.pi * k) * sag] for k in np.linspace(0, 1, 30)], np.int32)
            cv2.polylines(out, [pts], False, col, max(2, int(5 * z)), cv2.LINE_AA)
        return out

# ---------------------------------------------------------------- stills / clips (Ken Burns, always moving)
_imc = {}
def load(p):
    if p not in _imc: _imc[p] = cv2.imread(p).astype(np.float32)
    return _imc[p]
class StillShot:
    def __init__(s, path, dur, z0=1.04, z1=1.14, pan=(0, 0), focus=(0.5, 0.45), sfx='whoosh_cut', tag=None):
        s.p, s.dur, s.z0, s.z1, s.pan, s.f = path, dur, z0, z1, pan, focus; s.ev = [(0.0, 'cut:' + os.path.basename(path), sfx)]; s.tag = tag
    def frame(s, t):
        im = load(s.p); h, w = im.shape[:2]; u = t / s.dur
        z = lerp(s.z0, s.z1, ease(u) * 0.6 + u * 0.4); base = max(W / w, H / h) * z
        cx = w * s.f[0] + s.pan[0] * w * (u - 0.5); cy = h * s.f[1] + s.pan[1] * h * (u - 0.5)
        A = np.float32([[base, 0, W / 2 - cx * base], [0, base, H / 2 - cy * base]])
        return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class Reader:
    """sequential video frame reader (ffmpeg pipe) at 1920x1080 30fps"""
    def __init__(s, path, start=0.0, w=W, h=H):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-vf', f'scale={w}:{h},fps=30', '-'], stdout=subprocess.PIPE)
        s.w, s.h, s.last = w, h, None
    def next(s):
        b = s.p.stdout.read(s.w * s.h * 3)
        if len(b) == s.w * s.h * 3: s.last = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3).astype(np.float32)
        return s.last
    def close(s):
        try: s.p.kill()
        except Exception: pass

class ClipShot:
    def __init__(s, path, dur, start=0.0, speed=1.0, z=1.0, sfx='whoosh_cut'):
        s.path, s.dur, s.start, s.speed, s.z = path, dur, start, speed, z; s.ev = [(0.0, 'cut:' + os.path.basename(path), sfx)]; s.r = None; s.n = 0
    def frame(s, t):
        if s.r is None: s.r = Reader(s.path, s.start)
        want = int(t * s.speed * FPS) + 1
        while s.n < want: s.r.next(); s.n += 1
        f = s.r.last
        if s.z != 1.0:
            zz = s.z + 0.04 * t / s.dur; A = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zz); f = cv2.warpAffine(f, A, (W, H))
        return f
    def close(s):
        if s.r: s.r.close()

# ---------------------------------------------------------------- face (full screen, jump zoom per sentence, words captioned)
class FaceShot:
    def __init__(s, path, src_start, dur, words, zooms=(), pres=False):
        """words: [(t_rel, t_end_rel, word)], zooms: [t_rel] where jump zoom toggles"""
        s.path, s.ss, s.dur, s.words, s.zooms = path, src_start, dur, words, list(zooms); s.r = None; s.n = 0
        s.ev = [(0.0, 'face_in', 'whoosh_cut')] + [(z, 'jump_zoom', 'tick_soft') for z in s.zooms]
    def frame(s, t):
        if s.r is None: s.r = Reader(s.path, s.ss)
        want = int(t * FPS) + 1
        while s.n < want: s.r.next(); s.n += 1
        f = s.r.last; k = sum(1 for z in s.zooms if z <= t) % 2
        zz = (1.15 if k else 1.0) + 0.012 * (t % 4)
        A = cv2.getRotationMatrix2D((W / 2, H * 0.42), 0, zz); f = cv2.warpAffine(f, A, (W, H), borderMode=cv2.BORDER_REPLICATE)
        return key_green(f, presenter_bg(t, s.ss))

_pbg = {}
def presenter_bg(t, seed=0):
    """case-file room behind the presenter: blurred wall + pinned case photo, slow parallax drift"""
    if 'base' not in _pbg:
        z = 0.62; cx, cy = 2300, 1150; A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
        b = cv2.warpAffine(room(), A, (W + 120, H + 60), borderMode=cv2.BORDER_REFLECT)
        ana = cv2.imread('/home/claude/v43/ana.jpg'); spr = card_img('photo', 300, 380, ana, 'CASE 44', tag='Ana Montes')
        al = spr[..., 3:4] / 255; x0, y0 = 1420, 180; h_, w_ = spr.shape[:2]
        b[y0:y0 + h_, x0:x0 + w_] = b[y0:y0 + h_, x0:x0 + w_] * (1 - al) + spr[..., :3] * al
        spr2 = card_img('doc', 280, 200, None, 'TOP SECRET', lines=['DIA · CUBA']); al = spr2[..., 3:4] / 255; x0, y0 = 160, 260; h_, w_ = spr2.shape[:2]
        b[y0:y0 + h_, x0:x0 + w_] = b[y0:y0 + h_, x0:x0 + w_] * (1 - al) + spr2[..., :3] * al
        _pbg['base'] = cv2.GaussianBlur(b, (0, 0), 5) * 0.85
    b = _pbg['base']; ox = int(60 + 50 * math.sin(t * 0.25 + seed)); oy = int(30 + 20 * math.cos(t * 0.2))
    return b[oy:oy + H, ox:ox + W]

def key_green(f, bg):
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    d = g - np.maximum(r, b)                       # green dominance
    a = 1 - np.clip((d - 18) / 40, 0, 1)            # alpha of subject
    a = cv2.GaussianBlur(a, (0, 0), 1.2)[..., None]
    sp = f.copy(); sp[..., 1] = np.minimum(g, np.maximum(r, b) * 1.02)   # despill
    # light wrap: a little room colour on the subject edge
    edge = np.clip(a * (1 - a) * 4, 0, 1)
    out = sp * a + bg * (1 - a); return out * (1 - 0.25 * edge) + bg * 0.25 * edge
    def close(s):
        if s.r: s.r.close()

# ---------------------------------------------------------------- overlays
def chip_img(name, role, img=None, col=CYAN, d=150, cracked=0.0):
    im = Image.new('RGBA', (d + 40, d + 96), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    c = Image.new('RGBA', (d, d), (0, 0, 0, 0)); m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    if img is not None:
        ph = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); r = d / min(ph.size); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
        ph = ph.crop(((ph.width - d) // 2, int((ph.height - d) * 0.2), (ph.width - d) // 2 + d, int((ph.height - d) * 0.2) + d)); c.paste(ph, (0, 0))
    else:  # silhouette (living people without a public photo)
        cd = ImageDraw.Draw(c); cd.rectangle([0, 0, d, d], fill=(40, 46, 56, 255)); cd.ellipse([d * .33, d * .18, d * .67, d * .52], fill=(14, 16, 20, 255)); cd.ellipse([d * .15, d * .55, d * .85, d * 1.25], fill=(14, 16, 20, 255))
    im.paste(c, (20, 6), m); col8 = tuple(int(v) for v in (RED if cracked > 0 else col))
    dr.ellipse([18, 4, 22 + d, 8 + d], outline=col8 + (255,), width=6)
    if cracked > 0:
        cx, cy = 20 + d / 2, 6 + d / 2; pts = [(cx - d * .1, 6), (cx + d * .05, cy - d * .15), (cx - d * .08, cy + d * .05), (cx + d * .1, cy + d * .3), (cx, 6 + d)]
        n = max(2, int(len(pts) * cracked)); dr.line(pts[:n], fill=(255, 60, 40, 255), width=5)
    f = font('barlow', 34); b = dr.textbbox((0, 0), name.upper(), font=f); dr.text((20 + d / 2 - b[2] / 2, d + 14), name.upper(), font=f, fill=(255, 255, 255, 255))
    f2 = font('barlow', 26); b = dr.textbbox((0, 0), role.upper(), font=f2); dr.text((20 + d / 2 - b[2] / 2, d + 52), role.upper(), font=f2, fill=col8 + (255,))
    return pil2(im)

CAP_NAMES = set()
def _tc(w): return w if (w.isupper() and len(w) <= 4 and w.isalpha() and w in ('FBI', 'CIA', 'DIA', 'US', 'USA', 'DC', 'KGB', 'DGI')) else w[:1].upper() + w[1:].lower()
def caption_img(txt, size=92, col=WHITE, hl=None, box=False, hlc=YEL):
    """Curiosity-Unleashed caption: Space Grotesk Bold, Title Case, white gradient; spoken/key word gold; numbers and names cyan; depth, no box"""
    hl = {h.upper() for h in (hl or ())}; out = []
    for w_ in txt.split():
        k = w_.strip('.,?!:"').upper(); g = GOLDG if k in hl else CYANG if (k[:1].isdigit() or k in CAP_NAMES) else (GOLDG if col == YEL and not hl else WHITEG)
        out.append((_tc(w_), 'cap', g))
    return fx_words(out, int(size * 0.85))
