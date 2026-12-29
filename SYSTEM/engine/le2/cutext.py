"""Curiosity Unleashed LOCKED text system (STYLE_GUIDE.md, owner 2026-12-17), ported to the L&B engine.
Rendered at 1920x1080 (= 0.75 x the 2560 reference sizes). Flat colours + soft drop shadow (no gradient, no extrude).
White #F6F7FA, yellow keyword #FFD60A (Playfair Bold Italic, same size as the sentence, thin yellow underline),
kicker = JetBrains Mono ExtraBold, wide tracking, RED #EB282D underline. Big numbers Inter Black. Words rise from a mask."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
FD = '/home/claude/fonts/cu2/'
FONT = {'inter': FD + 'inter-latin-900-normal.woff', 'serif': FD + 'instrument-serif-latin-400-normal.woff',
        'serif_i': FD + 'instrument-serif-latin-400-italic.woff', 'key': FD + 'playfair-display-latin-700-italic.woff',
        'mono': FD + 'jetbrains-mono-latin-800-normal.woff', 'mono_m': FD + 'jetbrains-mono-latin-500-normal.woff'}
S = 0.75
Y = (255, 214, 10); WH = (246, 247, 250); G = (130, 138, 150); RED = (235, 40, 45); CY = (90, 215, 255)
@lru_cache(None)
def font(k, size): return ImageFont.truetype(FONT[k], int(size))

@lru_cache(4096)
def word(txt, k, size, col, track=0, underline=None):
    """one word/run as BGRA float32 with soft drop shadow baked in. returns (img, pad, baseline_y, advance)"""
    f = font(k, size); asc, desc = f.getmetrics(); pad = int(size * 0.35) + 20
    adv = (sum(f.getlength(c) + track for c in txt) - track) if track else f.getlength(txt)
    w = int(adv) + 2 * pad; h = asc + desc + 2 * pad
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    if track:
        x = pad
        for c in txt: d.text((x, pad), c, font=f, fill=255); x += f.getlength(c) + track
    else: d.text((pad, pad), txt, font=f, fill=255)
    if underline:
        uc, uy, uw = underline   # colour, y offset below baseline, thickness
        d.rectangle((pad, pad + asc + uy, pad + adv * (0.92 if k == 'key' else 1.0), pad + asc + uy + uw), fill=255)
    sh = m.filter(ImageFilter.GaussianBlur(18 * S)).point(lambda v: int(v * 0.6))
    out = np.zeros((h, w, 4), np.float32); a = np.asarray(m, np.float32) / 255; s = np.zeros_like(a)
    o = int(16 * S); s[o:, :] = np.asarray(sh, np.float32)[:-o, :] / 255
    col_img = np.zeros((h, w, 3), np.float32); col_img[:] = col[::-1]
    if underline:  # underline in its own colour
        ul = np.zeros_like(a); y0 = pad + asc + underline[1]; ul[y0:y0 + underline[2] + 1, :] = a[y0:y0 + underline[2] + 1, :]
        col_img[ul > 0] = underline[0][::-1]
    al = np.clip(a + s * (1 - a), 0, 1)
    out[..., :3] = (col_img * a[..., None]) / np.maximum(al[..., None], 1e-4)
    out[..., 3] = al * 255
    return out, pad, pad + asc, adv

def run(parts, size, gap=None):
    """parts: list of (text, fontkey, colour[, underline]). Words laid on one baseline.
    returns list of (img, x, y) relative to (0, baseline) plus total width"""
    gap = gap if gap is not None else font('serif', size).getlength(' ')
    items = []; x = 0
    for p in parts:
        txt, k, col = p[:3]; ul = p[3] if len(p) > 3 else None
        for i, w in enumerate(txt.split(' ')):
            if not w: x += gap; continue
            sz = size * (p[4] if len(p) > 4 else 1)
            img, pad, base, adv = word(w, k, sz, col, 0, ul)
            items.append((img, x - pad, -base)); x += adv + gap
    return items, x - gap

def over(fr, im, x, y, a=1.0):
    x, y = int(round(x)), int(round(y)); h, w = im.shape[:2]; H, W = fr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * a
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al

def eout(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def draw_run(fr, items, x, y, t=10, t0=0.0, stagger=0.08, rise=26):
    """words rise from a mask one by one (CU motion rule)"""
    for i, (img, dx, dy) in enumerate(items):
        u = eout((t - t0 - i * stagger) / 0.35)
        if u <= 0: continue
        h = img.shape[0]; off = (1 - u) * rise
        vis = int(h * u) if u < 1 else h
        sub = img.copy(); 
        if u < 1: sub[:, :, 3] *= np.clip(np.linspace(0, 1, h)[:, None] * 0 + u, 0, 1)
        over(fr, sub, x + dx, y + dy + off, 1.0)

def kicker(fr, txt, cx, y, t=10, t0=0.0, col=WH):
    """JetBrains Mono ExtraBold, wide tracking, red underline that draws itself"""
    img, pad, base, adv = word(txt, 'mono', 38 * S, col, int(12 * S))
    u = eout((t - t0) / 0.4)
    over(fr, img, cx - adv / 2 - pad, y - pad + (1 - u) * 14, u)
    uw = eout((t - t0 - 0.2) / 0.4)
    if uw > 0:
        yy = int(y + 58 * S); x0 = int(cx - adv / 2); cv2.rectangle(fr, (x0, yy), (int(x0 + adv * uw), yy + 3), RED[::-1], -1)
    return adv

_pm = {}
def panel(fr, box, r=200, feather=90, a=0.62):
    """feathered blurred dark panel around text only (Story Overlay / Chapter); the mask is cached and the blur runs at quarter size"""
    H, W = fr.shape[:2]; x0, y0, x1, y1 = [int(v * S) for v in box]; k = (H, W, x0, y0, x1, y1, feather)
    if k not in _pm:
        m = np.zeros((H // 4, W // 4), np.float32); cv2.rectangle(m, (x0 // 4, y0 // 4), (x1 // 4, y1 // 4), 1, -1)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), feather * S / 4), (W, H)); q = np.where(m.max(1) > .004)[0]; p = np.where(m.max(0) > .004)[0]; b = (q[0], q[-1] + 1, p[0], p[-1] + 1); _pm[k] = (b, m[b[0]:b[1], b[2]:b[3], None])
    (a0, a1, b0, b1), m = _pm[k]; R = fr[a0:a1, b0:b1]; h, w = R.shape[:2]
    bl = cv2.resize(cv2.GaussianBlur(cv2.resize(R, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA), (0, 0), 3.5), (w, h))
    fr[a0:a1, b0:b1] = R * (1 - m * .8) * (1 - m * a) + bl * m * .8 * (1 - m * a) + np.array([14, 8, 6], np.float32) * m * a

def letterbox(fr, h=130):
    hh = int(h * S); fr[:hh] = 0; fr[-hh:] = 0

def grid_bg(W=1920, H=1080):
    im = np.zeros((H, W, 3), np.float32); im[:] = (13, 9, 7)
    g = np.zeros((H, W), np.float32)
    for i, x in enumerate(range(0, W, 30)): g[:, x] = 34 if i % 5 == 0 else 16
    for i, y in enumerate(range(0, H, 30)): g[y, :] = np.maximum(g[y, :], 34 if i % 5 == 0 else 16)
    m = np.zeros((H // 8, W // 8), np.float32); cv2.ellipse(m, (W // 16, H // 16), (W // 16 - 15, H // 16 - 8), 0, 0, 360, 1, -1)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 18), (W, H))
    im += (g * m)[..., None] / 255 * np.array([200, 170, 150], np.float32)
    return im

# ---------------- templates ----------------
def story_overlay(fr, t, date, a, kw, rest='', t0=0.0):
    """2. Story Overlay: letterbox, feathered panel low-centre, mono date + red underline, Instrument Serif sentence,
    Playfair Bold Italic yellow keyword same size with thin yellow underline"""
    letterbox(fr); panel(fr, (420, 880, 2140, 1270))
    W = fr.shape[1]; size = 135 * S
    parts = [(a, 'serif', WH), (kw, 'key', Y, (Y, int(28 * S), 2))] + ([(rest, 'serif', WH)] if rest else [])
    items, w = run(parts, size); kicker(fr, date, W / 2, 905 * S, t, t0)
    draw_run(fr, items, (W - w) / 2, 1150 * S, t, t0 + 0.25)

def big_number(fr, t, title_a, title_kw, label, num, sub_parts, t0=0.0, numcol=WH):
    """1. Big Number on the faint grid: Inter title + yellow italic keyword, 'D A Y' mono label, huge Inter number,
    yellow bar, Inter sub-line with yellow italic word"""
    W = fr.shape[1]
    items, w = run([(title_a, 'inter', WH), (title_kw, 'serif_i', Y, None, 1.3)], 78 * S); draw_run(fr, items, (W - w) / 2, 330 * S, t, t0)
    if label:
        img, pad, base, adv = word(label, 'mono_m', 40 * S, G, int(30 * S)); over(fr, img, W / 2 - adv / 2 - pad, 400 * S - pad, eout((t - t0 - 0.2) / 0.3))
    img, pad, base, adv = word(str(num), 'inter', 520 * S, numcol); u = eout((t - t0 - 0.3) / 0.4)
    over(fr, img, W / 2 - adv / 2 - pad, 1000 * S - base + (1 - u) * 30, u)
    bw = eout((t - t0 - 0.6) / 0.3) * 60 * S; cv2.rectangle(fr, (int(W / 2 - bw), int(1048 * S)), (int(W / 2 + bw), int(1056 * S)), Y[::-1], -1)
    if sub_parts:
        items, w = run(sub_parts, 84 * S); draw_run(fr, items, (W - w) / 2, 1150 * S + 40, t, t0 + 0.8)

def quote_centre(fr, t, lines, who, t0=0.0):
    """4A Centred Quote: yellow Playfair quote mark, Instrument Serif lines with yellow Playfair keyword, mono kicker attribution"""
    W = fr.shape[1]
    img, pad, base, adv = word('\u201c', 'key', 360 * S, Y); over(fr, img, W / 2 - adv / 2 - pad, 420 * S - pad, eout((t - t0) / 0.3))
    y = 820 * S; k = 0
    for parts in lines:
        items, w = run(parts, 120 * S); draw_run(fr, items, (W - w) / 2, y, t, t0 + 0.2 + k * 0.5); y += 140 * S; k += 1
    kicker(fr, who, W / 2, y - 20 * S, t, t0 + 0.4 + k * 0.5)

def chapter_title(fr, t, n, a, kw, names, cur, t0=0.0):
    """6 Chapter Title: thick letterbox, feathered panel, CHAPTER 0N mono + red underline, serif title + yellow Playfair keyword
    with underline, chapter timeline in the bottom letterbox"""
    W, H = fr.shape[1], fr.shape[0]
    fr[:int(180 * S)] = 0; fr[-int(220 * S):] = 0; panel(fr, (500, 480, 2060, 920), r=220, feather=110, a=0.7)
    kicker(fr, f'CHAPTER  {n:02d}', W / 2, 520 * S, t, t0)
    items, w = run([(a, 'serif', WH), (kw, 'key', Y, (Y, int(30 * S), 3))], 150 * S); draw_run(fr, items, (W - w) / 2, 800 * S, t, t0 + 0.25)
    seg = (W - 2 * 300 * S) / len(names)
    for i, nm in enumerate(names):
        x0 = int(300 * S + i * seg); c = Y if i == cur else ((150, 158, 170) if i < cur else (55, 62, 74))
        fill = eout((t - t0 - 0.3) / 0.6) if i == cur else 1
        cv2.rectangle(fr, (x0, int(H - 160 * S)), (int(x0 + (seg - 20 * S) * fill), int(H - 154 * S)), c[::-1], -1)
        img, pad, base, adv = word(f'{i + 1:02d}  {nm.upper()}', 'mono_m', 32 * S, c if i <= cur else (100, 108, 120))
        over(fr, img, x0 - pad, H - 130 * S - pad)

def vs_split(fr, t, kick, la, lnum, lunit, ra, rnum, runit, t0=0.0, rcol=Y):
    """3A Split: mono kicker, serif labels, huge Inter numbers (left white, right yellow), mono units, italic 'vs'"""
    W = fr.shape[1]; kicker(fr, kick, W / 2, 300 * S, t, t0)
    for side, (lab, num, unit, col) in enumerate([(la, lnum, lunit, WH), (ra, rnum, runit, rcol)]):
        cx = W / 2 + (-1 if side == 0 else 1) * 400 * S; tt = t0 + 0.3 + side * 0.5
        items, w = run([(lab, 'serif', WH)], 90 * S); draw_run(fr, items, cx - w / 2, 860 * S, t, tt)
        img, pad, base, adv = word(str(num), 'inter', 320 * S, col); u = eout((t - tt - 0.2) / 0.4)
        over(fr, img, cx - adv / 2 - pad, 1200 * S - base + (1 - u) * 30, u)
        img, pad, base, adv = word(unit, 'mono_m', 40 * S, G, int(20 * S)); over(fr, img, cx - adv / 2 - pad, 1280 * S - pad, u)
    u = eout((t - t0 - 0.5) / 0.3)
    if u > 0:
        cv2.line(fr, (W // 2, int(820 * S)), (W // 2, int(820 * S + 500 * S * u)), (60, 56, 50), 2, cv2.LINE_AA)
        cv2.circle(fr, (W // 2, int(1145 * S)), int(42 * S), Y[::-1], 2, cv2.LINE_AA)
        img, pad, base, adv = word('vs', 'serif_i', 56 * S, Y); over(fr, img, W / 2 - adv / 2 - pad, 1145 * S - base + 18 * S, u)

def leader_label(fr, t, px, py, head, desc, val=None, t0=0.0, side=1):
    """5A Leader Line: yellow dot + ring on the target, 3 px white line with one bend, mono heading, serif description, yellow Playfair value"""
    u = eout((t - t0) / 0.25)
    if u <= 0: return
    cv2.circle(fr, (int(px), int(py)), int(26 * S * u), Y[::-1], 2, cv2.LINE_AA); cv2.circle(fr, (int(px), int(py)), int(9 * S), Y[::-1], -1, cv2.LINE_AA)
    bx, by = px + side * 220 * S, py - 140 * S; ex = bx + side * 330 * S; ul = eout((t - t0 - 0.15) / 0.35)
    p1 = (px + (bx - px) * min(1, ul * 2), py + (by - py) * min(1, ul * 2)); cv2.line(fr, (int(px), int(py)), (int(p1[0]), int(p1[1])), WH[::-1], 2, cv2.LINE_AA)
    if ul > 0.5: cv2.line(fr, (int(bx), int(by)), (int(bx + (ex - bx) * (ul - 0.5) * 2), int(by)), WH[::-1], 2, cv2.LINE_AA)
    tx = bx if side > 0 else ex
    img, pad, base, adv = word(head, 'mono', 40 * S, WH, int(10 * S)); over(fr, img, tx - pad, by - 80 * S - pad, eout((t - t0 - 0.35) / 0.3))
    items, w = run([(desc, 'serif', WH)], 80 * S); draw_run(fr, items, tx, by + 90 * S, t, t0 + 0.45)
    if val:
        items, w = run([(val, 'key', Y)], 72 * S); draw_run(fr, items, tx, by + 180 * S, t, t0 + 0.65)
