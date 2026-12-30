"""Explainers for Video 49 in the locked text style: real documents, photo cards, web of the ring, ladders, timelines, stamps."""
import sys, os, math, random, cv2, numpy as np
sys.path[:0] = ['/home/claude/le2', '/home/claude/v52/code']
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
import cutext as CT, annot as AN
from explain import _bg, alive
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V = '/home/claude/v52/'; AR = V + 'arch/'; UP = V + 'st/up/'
WH, Y, RED, CY, GR = CT.WH, CT.Y, CT.RED, CT.CY, (130, 138, 150); OR = (255, 140, 30); GN = (110, 230, 140)
def ar(n): p = AR + f'up/{n}.jpg'; return p if os.path.exists(p) else AR + n + '.jpg'
KS = 42                                                                          # kicker size (px): readable on a phone
def _kicker(fr, txt, cx, y, t=10, t0=0.0, col=CT.WH):
    img, pad, base, adv = CT.word(txt, 'mono', KS, col, 9); u = eout((t - t0) / .4); CT.over(fr, img, cx - adv / 2 - pad, y - pad + (1 - u) * 14, u); w = eout((t - t0 - .2) / .4)
    if w > 0: x0 = int(cx - adv / 2); cv2.rectangle(fr, (x0, int(y + 58)), (int(x0 + adv * w), int(y + 62)), CT.RED[::-1], -1)
    return adv
CT.kicker = _kicker; CT.kw = lambda s: CT.word(s, 'mono', KS, CT.WH, 9)[3]
_grid = None
def grid():
    global _grid
    if _grid is None: _grid = CT.grid_bg()
    return _grid.copy()
class Ex:
    """fn(fr, t) draws one explainer; bg 'grid', 'room' or a still path (dimmed + blurred). Always breathing (slow push)."""
    def __init__(s, dur, fn, ev, bg='grid', dim=.32, rate=.012): s.dur, s.fn, s.ev, s.bg, s.dim, s.rate = dur, fn, ev, bg, max(dim, .36) if '/' in bg and dim > .1 else dim, rate
    def frame(s, t):
        if s.bg == 'grid': fr = grid()
        elif s.bg == 'room': fr = _bg(t, 1.0) * .8
        else:
            if not hasattr(s, '_b'): im = cv2.resize(cv2.imread(s.bg), (W // 4, H // 4), interpolation=3); s._b = cv2.resize(cv2.GaussianBlur(im, (0, 0), 3), (W + 160, H + 90)).astype(np.float32) * s.dim
            u = t / max(s.dur, .1); x, y = int(160 * u), int(45 + 40 * math.sin(t * .4)); fr = s._b[y:y + H, x:x + W].copy()
        s.fn(fr, t); return alive(fr, t, s.rate)
# ---------------------------------------------------------------- sprites
_sp = {}
def photo(name, w, h, cy=.35, tone='sepia', cap=None, src=None, blank=False):
    """vintage print: cream border, soft shadow, optional caption strip and SOURCE line"""
    k = (name, w, h, cap, src, tone, blank)
    if k in _sp: return _sp[k]
    b = 16; ch = (62 if cap else 0) + (34 if src else 0); im = cv2.imread(name if '/' in name else ar(name)); r = max(w / im.shape[1], h / im.shape[0]); q = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA if r < 1 else cv2.INTER_CUBIC)
    x0 = (q.shape[1] - w) // 2; y0 = int((q.shape[0] - h) * cy); q = q[y0:y0 + h, x0:x0 + w][:h, :w].astype(np.float32)
    if tone == 'sepia': g = q.mean(2, keepdims=True); q = q * .25 + (g * np.array([.80, .93, 1.0], np.float32) + np.array([8, 10, 12])) * .75
    if blank: q[:] = np.array([176, 200, 212], np.float32)
    pad = 50; out = np.zeros((h + 2 * b + ch + 2 * pad, w + 2 * b + 2 * pad, 4), np.float32); sh = np.zeros(out.shape[:2], np.float32); cv2.rectangle(sh, (pad + 6, pad + 12), (pad + w + 2 * b + 6, pad + h + 2 * b + ch + 12), 1, -1); out[..., 3] = cv2.GaussianBlur(sh, (0, 0), 14) * 175
    c = out[pad:-pad, pad:-pad]; c[..., :3] = (206, 224, 234); c[..., 3] = 255; c[b:b + h, b:b + w, :3] = np.clip(q, 0, 255)
    pil = Image.fromarray(np.dstack([c[..., 2::-1], c[..., 3]]).astype(np.uint8), 'RGBA') if False else Image.fromarray(c[..., [2, 1, 0]].astype(np.uint8)); d = ImageDraw.Draw(pil)
    if cap:
        sz = 40
        while CT.font('mono', sz).getlength(cap) > w and sz > 20: sz -= 1
        d.text((b + 2, h + b + 8), cap, font=CT.font('mono', sz), fill=(28, 24, 22))
    ss = 24
    while src and CT.font('mono_m', ss).getlength(src) > w - 4: ss -= 1
    if src: d.text((b + 2, h + b + (58 if cap else 6)), src, font=CT.font('mono_m', ss), fill=(44, 38, 34))
    c[..., :3] = np.asarray(pil)[..., ::-1]; _sp[k] = out; return out
def paper(w, h, draw, col=(226, 214, 188), key=None):
    """paper sheet sprite; draw(d) uses PIL on it"""
    if key and key in _sp: return _sp[key]
    pad = 50; im = Image.new('RGB', (w, h), col); draw(ImageDraw.Draw(im)); out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32); sh = np.zeros(out.shape[:2], np.float32); cv2.rectangle(sh, (pad + 6, pad + 12), (pad + w + 6, pad + h + 12), 1, -1); out[..., 3] = cv2.GaussianBlur(sh, (0, 0), 14) * 175
    out[pad:-pad, pad:-pad, :3] = np.asarray(im)[..., ::-1]; out[pad:-pad, pad:-pad, 3] = 255
    if key: _sp[key] = out
    return out
def put(fr, spr, cx, cy, u=1.0, rot=0, sc=1.0, a=1.0, how='drop'):
    """place a sprite, u = 0..1 entrance"""
    if u <= 0 or a <= 0: return
    e = eout(u); dx = dy = 0
    if how == 'drop': sc *= 1.18 - .18 * e; dy = -50 * (1 - e)
    elif how == 'left': dx = -500 * (1 - e)
    elif how == 'right': dx = 500 * (1 - e)
    elif how == 'up': dy = 300 * (1 - e)
    elif how == 'pop': sc *= max(.05, eback(u))
    h, w = spr.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(w * c + h * s) + 2, int(h * c + w * s) + 2; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    CT.over(fr, cv2.warpAffine(spr, M, (nw, nh), flags=cv2.INTER_AREA if sc < .7 else cv2.INTER_LINEAR), cx + dx - nw / 2, cy + dy - nh / 2, a * min(1, u * 2.5))
def text(fr, parts, size, x, y, t=9, t0=0, al='c', stagger=.07):
    """parts: [(txt, font, colour)], baseline at y"""
    it, w = CT.run(parts, size); CT.draw_run(fr, it, x - (w / 2 if al == 'c' else w if al == 'r' else 0), y, t, t0, stagger); return w
def mono(fr, s, x, y, size=30, col=WH, u=1., al='c', tr=5):
    im, pad, bs, adv = CT.word(s, 'mono', size, col, tr); CT.over(fr, im, x - (adv / 2 if al == 'c' else adv if al == 'r' else 0) - pad, y - bs, eout(u)); return adv
def thread(fr, a, b, u, col=(200, 200, 205), w=4, sag=22):
    if u <= 0: return
    s = np.linspace(0, eout(u), 40)[:, None]; p = np.array(a, float) + (np.array(b, float) - np.array(a, float)) * s; p[:, 1] += sag * np.sin(np.pi * s[:, 0]); p = np.round(p * 8).astype(np.int32)
    cv2.polylines(fr, [p + 24], False, (6, 6, 8), w + 2, cv2.LINE_AA, 3); cv2.polylines(fr, [p], False, col[::-1], w, cv2.LINE_AA, 3)
def stamp(fr, t, t0, s, cx, cy, col='red', rot=-9): AN.stamp(fr, t, t0, s, cx, cy, col, rot)
def glowbox(fr, x0, y0, x1, y1, col, u):
    if u <= 0: return
    m = np.zeros((H // 4, W // 4), np.uint8); cv2.rectangle(m, (int(x0) // 4, int(y0) // 4), (int(x1) // 4, int(y1) // 4), 255, 3); fr += cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None] / 255 * np.array(col[::-1], np.float32) * u * 1.6; cv2.rectangle(fr, (int(x0), int(y0)), (int(x1), int(y1)), col[::-1], 4, cv2.LINE_AA)
def person(fr, cx, cy, h, col, a=1.):
    r = h * .19; o = fr if a >= 1 else fr.copy(); c = col[::-1]; cv2.circle(o, (int(cx), int(cy - h * .32)), int(r), c, -1, cv2.LINE_AA); cv2.ellipse(o, (int(cx), int(cy + h * .30)), (int(h * .30), int(h * .38)), 0, 180, 360, c, -1, cv2.LINE_AA)
# ---------------------------------------------------------------- real document camera
class Doc:
    """moves over a real scan; keys [(t, cx, cy, width_fraction)]; marks: highlighter bars [(t, x0, y0, x1, y1)] in 0-1 doc coordinates; en: [(t, text, kw)] English line at the bottom"""
    def __init__(s, dur, name, keys, marks=(), en=(), kick=None, stamps=(), src=None, tilt=0., gray=0., ev=()):
        s.dur, s.n, s.keys, s.marks, s.en, s.kick, s.stamps, s.src, s.tilt, s.gray = dur, name, keys, marks, en, kick, stamps, src, tilt, gray; s.im = None
        s.ev = [(0.0, 'doc_in', 'paper_pin')] + [(m[0], 'marker', 'marker', .6) for m in marks] + [(e[0], 'caption', 'type_short') for e in en] + [(q[0], 'stamp', 'stamp') for q in stamps] + list(ev)
    def frame(s, t):
        if s.im is None: s.im = cv2.imread(ar(s.n))
        h, w = s.im.shape[:2]; k = s.keys; c = k[-1][1:]
        if t <= k[0][0]: c = k[0][1:]
        else:
            for a, b in zip(k, k[1:]):
                if a[0] <= t <= b[0]: u = ease((t - a[0]) / (b[0] - a[0])); c = tuple(lerp(a[i], b[i], u) for i in (1, 2, 3)); break
        z = W / (c[2] * w) * (1 + .012 * t); A = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), s.tilt + .4 * math.sin(t * .5), z); A[0, 2] += W / 2 - c[0] * w; A[1, 2] += H / 2 - c[1] * h
        doc = cv2.warpAffine(s.im, A, (W, H), flags=cv2.INTER_LINEAR if z > .6 else cv2.INTER_AREA).astype(np.float32); m = cv2.warpAffine(np.full((h, w), 255, np.uint8), A, (W, H)); fr = grid(); sm = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4)), (0, 0), 8), (W, H)); fr *= (1 - .7 * sm[..., None] / 255.)
        for q in s.marks:
            u = eout(ramp(t, q[0], .6))
            if u <= 0: continue
            x0, y0, x1, y1 = q[1] * w, q[2] * h, q[3] * w, q[4] * h; x1 = x0 + (x1 - x0) * u; P = cv2.transform(np.float32([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]), A)[0]; mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [np.round(P * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); a = mk[..., None] / 255.; doc = doc * (1 - a) + doc * np.array([.18, .86, 1.0], np.float32) * a
        a = m[..., None] / 255.; fr = fr * (1 - a) + doc * a * .93
        if s.en:
            cur = [e for e in s.en if t >= e[0]]
            CT.letterbox(fr, 60); CT.panel(fr, (360, 1090, 2200, 1360), r=150, feather=80, a=.86)
            if cur: e = cur[-1]; text(fr, [(e[1], 'serif', WH), (e[2], 'key', Y, (Y, 20, 2))], 78, W / 2, 925, t, e[0])
        for q in s.stamps: stamp(fr, t, q[0], q[1], q[2], q[3], q[4] if len(q) > 4 else 'red', q[5] if len(q) > 5 else -9)
        if s.kick: CT.panel(fr, (0, 0, (CT.kw(s.kick) + 150) / .75, 170), r=60, feather=50, a=.8); CT.kicker(fr, s.kick, 60 + CT.kw(s.kick) / 2, 64, t, .1)
        if s.src: tw = CT.word('SOURCE: ' + s.src, 'mono', 24, WH, 1)[3]; fr[H - 62:H - 18, int(W - 54 - tw):W - 26] *= .35; mono(fr, 'SOURCE: ' + s.src, W - 40, H - 32, 24, (235, 238, 242), 1, 'r', 1)
        return fr
def person_card(d, name, t_name, kick, big, kw, facts, src, side=0, col=Y, cy=.2, extra=None, bg='room'):
    """character card with the REAL photo, name and 2-3 facts that land on their words [(t, text)]"""
    def fn(fr, t):
        x = 610 if side == 0 else W - 610; tx = 1010 if side == 0 else 130; ai = name.startswith('ai_'); ph = photo(name, 500, 620, cy, tone='' if ai else 'sepia', src=src if ai else 'SOURCE: ' + src); put(fr, ph, x - (60 if side == 0 else -60), 545, ramp(t, -.12, .35), rot=-2.5 if side == 0 else 2.5, sc=1 + .01 * t)
        a = CT.kw(kick); CT.kicker(fr, kick, tx + a / 2, 300, t, .15); sz = 112
        while CT.run([(big, 'serif', WH), (kw, 'key', Y)], sz)[1] > 830: sz -= 4
        text(fr, [(big, 'serif', WH), (kw, 'key', Y, (Y, 22, 3))], sz, tx, 480, t, t_name, 'l')
        for i, (tt, s_) in enumerate(facts):
            u = ramp(t, tt, .3)
            if u > 0: cv2.rectangle(fr, (tx, 560 + i * 86), (tx + 8, 560 + i * 86 + int(56 * eout(u))), col[::-1], -1); mono(fr, s_, tx + 30, 602 + i * 86, 36, WH, u, 'l', 3)
        if extra: extra(fr, t)
    return Ex(d, fn, [(0.0, 'card_in', 'paper_pin'), (t_name, 'person:' + (big + kw).strip(), 'hit')] + [(tt, 'fact', 'tick_big') for tt, _ in facts], bg)
def statement(d, a, kw, kick='', t0=.05, bg='grid', size=150, hit='hit', dim=.32, rest=''):
    def fn(fr, t):
        if kick: CT.kicker(fr, kick, W / 2, 330, t, 0)
        text(fr, [(a, 'serif', WH), (kw, 'key', Y, (Y, 30, 4))] + ([(rest, 'serif', WH)] if rest else []), size, W / 2, 590, t, t0, 'c', .09)
    return Ex(d, fn, [(0.0, 'text_in', 'whoosh_soft'), (t0 + .15, 'keyword', hit)], bg, dim)
