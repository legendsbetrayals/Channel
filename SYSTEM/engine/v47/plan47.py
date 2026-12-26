"""Video 47 - Joan of Arc. Timeline + scene plan: every line is split on its own words, every visual is used once."""
import json, sys, os, math, cv2, numpy as np, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v47/code']
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
from elements import Reader, room
import cutext as CT, annot as AN, px2, ex47 as X
from ex47 import Ex, Doc, photo, paper, put, text, mono, thread, stamp, person, statement, person_card, glowbox, grid, WH, Y, RED, CY, GR, OR, GN
from map47 import Map47
from explain import alive
V = '/home/claude/v47/'; UP = V + 'st/up/'; CL = V + 'clips/'
CUTS = json.load(open(V + 'cuts.json')); WT = json.load(open(V + 'words.json'))
GAP = .11                                                                       # + .15 s air inside the cuts = ~.26 s between sentences
BEAT = {'L005': .25, 'L046': .35, 'L062': .2, 'L064': .3, 'L066': .35, 'L069': .4, 'L079': .3}      # planned silence BEFORE a line
VOICE = {'L005': 'L005_joan', 'L062': 'L062_joan'}; TVOICE = V + 'voices/T1_joan.mp3'
CLAP = {'L001': (7.98, 8.40, 8.06), 'L078': (77.64, 78.05, 77.70)}                 # clap piece (start, end, moment) in the face recording
CH = {'L010': (1, 'The ', 'miracle.', 0, '089'), 'L020': (2, 'The ', 'crown.', 1, '113'), 'L030': (3, 'The ', 'gate.', 2, '100'), 'L052': (4, 'The ', 'trial.', 3, '135'), 'L064': (5, 'The ', 'fire.', 4, '050')}
CHN = ['The miracle', 'The crown', 'The gate', 'The trial', 'The fire']; CHD = 2.3; TRAIL = 6.6; ENDD = 15.0
# ---- breathing pauses (Hassan, 23 Dec 2026): music swells, hits, plays loud, falls, and only then he speaks. All lengths are whole frames on top of the old gaps, so unchanged scenes keep their exact frames.
CHX = {'L010': 36, 'L020': 69, 'L030': 69, 'L052': 69, 'L064': 69}; LEAD = {'L010': .5}; TRAILX = 108; TITLE = 4.9; HLEAD = .55      # extra frames per chapter card; seconds of picture before its hit
HERO = {'L021': (82 + 13, '045', 'dawn'), 'L026': (92 + 13, '109', 'crown'), 'L036': (80 + 13, '301', 'storm'), 'L046': (68 + 13, '129', 'throne'), 'L067': (104 + 13, '049', 'ash'), 'L075': (86 + 13, '209', 'mercy')}   # line -> extra frames after it, picture, mood
SWELL = []                                                                       # (name, start of rise, hit, start of fall, end of fall), filled by build()
def chd(l): return CHD + CHX[l] / FPS
def lead(l): return LEAD.get(l, .9)
def pieces(l): return [list(p) for p in CUTS[l]['pieces']] + ([list(CLAP[l][:2])] if l in CLAP else [])
def dur(l): return sum(b - a for a, b in pieces(l)) if l in CUTS else VD[l]
def trim(p):
    a, sr = sf.read(p, always_2d=True); m = np.abs(a).max(1); on = np.where(m > m.max() * .02)[0]; return max(0, on[0] / sr - .04), min(len(a) / sr, on[-1] / sr + .12)
VT = {l: trim(V + f'voices/{f}.mp3') for l, f in VOICE.items()}; VD = {l: b - a for l, (a, b) in VT.items()}
# ---------------------------------------------------------------- picture shots
class Still:
    """parallax still + annotations glued to it. an: [fn(fr, t, M)] built by the helpers below"""
    def __init__(s, n, d, mv, an=(), focus=(.5, .5), sfx='whoosh_cut', amt=1.): s.px = px2.Px(UP + n + '.jpg', d, mv, focus, sfx, amt); s.dur, s.an, s.n = d, [a[0] for a in an], n; s.ev = s.px.ev + [e for a in an for e in a[1]]
    def frame(s, t):
        s.px.dur = s.dur; fr = s.px.frame(t); M = getattr(s.px, 'Mf', s.px.Mb)
        for a in s.an: a(fr, t, M, s.px)
        return fr
class Clip:
    def __init__(s, n, d, start=0., speed=1., an=(), z=1.03, sfx='whoosh_cut', cx=.5, cy=.5): s.n, s.dur, s.st, s.sp, s.an, s.z, s.c = n, d, start, speed, [a[0] for a in an], z, (cx, cy); s.r = None; s.k = 0; s.ev = [(0., 'cut:' + n, sfx)] + [e for a in an for e in a[1]]
    def frame(s, t):
        want = int(t * s.sp * FPS + 1e-6) + 1
        if s.r is None or want < s.k: s.close(); s.r = Reader(CL + s.n + '.mp4', s.st); s.k = 0
        while s.k < want: s.r.next(); s.k += 1
        z = s.z + .035 * t / max(s.dur, .1); M = np.float32([[z, 0, W * s.c[0] * (1 - z)], [0, z, H * s.c[1] * (1 - z)]]); f = cv2.warpAffine(s.r.last.astype(np.uint8), M, (W, H), borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(f, (0, 0), 1.6); fr = np.clip(f.astype(np.float32) * 1.45 - b.astype(np.float32) * .45, 0, 255)
        for a in s.an: a(fr, t, M, None)
        return fr
    def close(s):
        if s.r: s.r.close(); s.r = None
def Mv(n, d, st=0., sp=1., an=(), mv='dolly_in', focus=(.5, .5), sfx='whoosh_cut', **k):
    """moving clip made from still n; the living still stands in until the clip exists"""
    return Clip(n, d, st, sp, an, sfx=sfx, **k) if os.path.exists(CL + n + '.mp4') else Still(n, d, mv, an, focus, sfx)
class Arch:
    """real archival photo, full frame, slow push, SOURCE line and REAL PHOTO tag"""
    def __init__(s, n, d, src, z=(1.05, 1.16), f=(.5, .45), an=(), tag='REAL PHOTO'): s.n, s.dur, s.src, s.z, s.f, s.an, s.tag = n, d, src, z, f, [a[0] for a in an], tag; s.ev = [(0., 'cut:' + n, 'shutter')] + [e for a in an for e in a[1]]; s.im = None
    def frame(s, t):
        if s.im is None: s.im = cv2.imread(X.ar(s.n)); r = 2560 / s.im.shape[1]; s.im = cv2.resize(s.im, None, fx=r, fy=r, interpolation=3) if r < 1 else s.im
        h, w = s.im.shape[:2]; u = t / max(s.dur, .1); b = max(W / w, H / h) * lerp(s.z[0], s.z[1], u * .6 + ease(u) * .4); tx = min(0, max(W - w * b, W / 2 - w * s.f[0] * b)); ty = min(0, max(H - h * b, H / 2 - h * s.f[1] * b)); A = np.float32([[b, 0, tx], [0, b, ty]])
        fr = cv2.warpAffine(s.im, A, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32); M = np.float32([[b * w / W, 0, tx], [0, b * h / H, ty]])
        if s.tag: AN.tag(fr, s.tag, 44, 70, 'yellow', eout(ramp(t, .1, .3)))
        for a in s.an: a(fr, t, M, None)
        tw = CT.word('SOURCE: ' + s.src, 'mono', 24, WH, 1)[3]; x0 = int(W - 40 - tw - 14); fr[H - 62:H - 18, x0:W - 26] *= .35; mono(fr, 'SOURCE: ' + s.src, W - 40, H - 32, 24, (235, 238, 242), 1, 'r', 1); return fr
# annotations: each returns (draw, events)
def G(t0, path, box, col, label=None, side='top'):
    def f(fr, t, M, px): AN.glow(fr, t, t0, M, UP + path + '.jpg', box, col, label, side)
    return f, [(t0, 'glow:' + str(label), 'glow'), (t0 + .2, 'tag', 'tick_big')] if label else [(t0, 'glow', 'glow')]
def R(t0, cx, cy, rx, ry, col='red', label=None, lp=(1, -1)): return (lambda fr, t, M, px: AN.ring(fr, t, t0, M, cx, cy, rx, ry, col, label, lp)), [(t0, 'ring', 'marker', .5)] + ([(t0 + .35, 'tag:' + label, 'tick_big')] if label else [])
def Ar(t0, a, b, col='red', label=None): return (lambda fr, t, M, px: AN.arrow(fr, t, t0, M, a, b, col, label)), [(t0, 'arrow', 'marker', .4)]
def Tg(t0, s, x, y, col='yellow'): return (lambda fr, t, M, px: AN.tag(fr, s, x * W, y * H, col, eout(ramp(t, t0, .3)))), [(t0, 'tag:' + s, 'tick_big')]
def Fo(t0, cx, cy, rx, ry): return (lambda fr, t, M, px: AN.focus(fr, t, t0, M, cx, cy, rx, ry)), [(t0, 'focus', 'whoosh_soft')]
def St(t0, s, cx, cy, col='red', rot=-8): return (lambda fr, t, M, px: AN.stamp(fr, t, t0, s, cx, cy, col, rot)), [(t0, 'stamp:' + s, 'stamp')]
def Cn(t0, n, s, x, y, col='yellow', d=.8): return (lambda fr, t, M, px: AN.counter(fr, t, t0, n, s, x, y, col, d)), [(t0, 'counter', 'counter', d), (t0 + d, 'counter_land', 'hit')]
def So(date, a, kw, t0=.15): return (lambda fr, t, M, px: CT.story_overlay(fr, t, date, a, kw, '', t0)), [(t0, 'story_date', 'type_short'), (t0 + .35, 'story_text', 'tick_big')]
def K(s, t0=.1):
    w = CT.kw(s)
    def f(fr, t, M, px): CT.panel(fr, (0, 0, int((w + 160) / .75), 170), r=60, feather=70, a=.7); CT.kicker(fr, s, 60 + w / 2, 60, t, t0)
    return f, [(t0, 'kicker', 'type_short')]
def Dark(t0, d=.8, to=0.): return (lambda fr, t, M, px: fr.__imul__(1 - (1 - to) * ease(ramp(t, t0, d)))), [(t0, 'dark', 'subdrop')]
def Flash(times): return (lambda fr, t, M, px: [fr.__iadd__(np.float32([150, 190, 255]) * .55 * (1 - (t - x) / .1)) for x in times if 0 <= t - x < .1]), [(x, 'muzzle', 'boom') for x in times]
def Smoke(): return (lambda fr, t, M, px: None), []
# ---------------------------------------------------------------- presenter
FST = dict(L001=3.345, L009=9.725, L019=15.035, L024=21.55, L029=29.535, L040=37.35, L050=43.115, L051=48.61, L058=55.93, L068=62.11, L077=70.17, L078=75.885, L080=80.005, L081=84.485)
_fb = {}
def face_bg(t, tint):
    if tint not in _fb:
        z = .62; b = cv2.warpAffine(room(), np.float32([[z, 0, W / 2 - 2300 * z], [0, z, H / 2 - 1150 * z]]), (W + 120, H + 60), borderMode=cv2.BORDER_REFLECT)
        b = cv2.GaussianBlur(b, (0, 0), 6) * .95; yy, xx = np.mgrid[:b.shape[0], :b.shape[1]].astype(np.float32); d = np.sqrt(((xx - 1010) / 900) ** 2 + ((yy - 420) / 640) ** 2); b += np.clip(1 - d, 0, 1)[..., None] ** 1.5 * np.array({'warm': (34, 62, 104), 'red': (26, 24, 104), 'cold': (104, 66, 28)}[tint], np.float32); _fb[tint] = b
    b = _fb[tint]; ox, oy = int(60 + 50 * math.sin(t * .35)), int(30 + 20 * math.cos(t * .3)); return b[oy:oy + H, ox:ox + W].copy()
class Face:
    """4K-keyed presenter. Everything in `el` is drawn BEHIND him; he sits on one side so the other side is free for the card."""
    n = 0
    def __init__(s, lid, d, shift, el, ev, tint='warm', t0=0., punch=()):
        s.l, s.dur, s.sh, s.el, s.tint, s.t0, s.punch = lid, d, shift, el, tint, t0, punch; s.ev = [(0., 'face_in', 'whoosh_cut')] + ev; s.r = None; s.f = None; s.k = Face.n % 2; Face.n += 1
    def src(s, t):
        t += s.t0
        for a, b in pieces(s.l):
            if t < b - a: return a + t
            t -= b - a
        return pieces(s.l)[-1][1] + t
    def frame(s, t):
        q = s.src(t); f = s.l; k = int(round((q - FST[f]) * FPS))
        if s.r is None or f != s.f or k < s.i: s.close(); s.f = f; ss = max(0, k - 45) / FPS if k > 90 else 0; s.i0 = int(round(ss * FPS)); s.i = s.i0 - 1; s.r = [Reader(V + f'face/{f}_{x}.mp4', ss) for x in ('fg', 'al')]
        while s.i < k: s.r[0].next(); s.r[1].next(); s.i += 1
        fg, al = s.r[0].last, s.r[1].last[..., :1] / 255.; u = t / max(s.dur, .1); z = (1.03 + .06 * u) if s.k == 0 else (1.10 - .06 * u)
        for p in s.punch:
            if t >= p: z *= 1 + .10 * eout((t - p) / .12) * (1 - .35 * clamp((t - p) / 1.2))
        A = np.float32([[z, 0, 1010 * (1 - z) + s.sh], [0, z, 200 * (1 - z)]]); fg = cv2.warpAffine(fg, A, (W, H)); al = cv2.warpAffine(al, A, (W, H))[..., None]
        bg = face_bg(t + s.k * 3, s.tint); s.el(bg, t); return bg * (1 - al) + fg
    def close(s):
        if s.r: [r.close() for r in s.r]; s.r = None
def cap(fr, t, t0, small, big, x, y=250, col=Y, size=104):
    """two-line face caption: mono label + large Playfair keyword, fitted to the free side"""
    if t < t0: return
    AN_w = CT.word(small, 'mono', 40, WH, 5)[3]; mono(fr, small, x, y, 40 if AN_w < 720 else int(40 * 720 / AN_w), WH, ramp(t, t0, .3), 'c', 5); sz = size
    while CT.run([(big, 'key', col)], sz)[1] > 740: sz -= 6
    it, w = CT.run([(big, 'key', col, (RED, 24, 4))], sz); CT.draw_run(fr, it, x - w / 2, y + 60 + sz * .8, t, t0 + .12)
# ---------------------------------------------------------------- small drawn props for the explainers
def _smooth(p, k=3):
    p = np.asarray(p, np.float64)
    for _ in range(k): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
def poly(fr, p, col, a=1.):
    o = fr if a >= 1 else fr.copy(); cv2.fillPoly(o, [np.round(np.asarray(p) * 8).astype(np.int32)], tuple(int(v) for v in col[::-1]), cv2.LINE_AA, 3)
    if a < 1: fr[:] = fr * (1 - a) + o * a
_FL = [_smooth(q) for q in ([(0, -1.05), (.24, -.5), (.13, -.05), (0, .15), (-.13, -.05), (-.24, -.5)], [(.08, .1), (.2, -.32), (.52, -.62), (.86, -.4), (.8, -.02), (.62, .06), (.62, -.18), (.48, -.28), (.32, .0), (.26, .12)], [(0, .85), (.16, .45), (.1, .1), (-.1, .1), (-.16, .45)], [(.06, .2), (.24, .28), (.42, .62), (.2, .58)])]
def fleur(fr, cx, cy, h, col=(240, 190, 60)):
    for i, q in enumerate(_FL):
        poly(fr, q * h / 2 + (cx, cy), col)
        if i in (1, 3): poly(fr, q * (-1, 1) * h / 2 + (cx, cy), col)
    cv2.rectangle(fr, (int(cx - .2 * h), int(cy + .03 * h)), (int(cx + .2 * h), int(cy + .10 * h)), col[::-1], -1, cv2.LINE_AA)
def crown(fr, cx, cy, w, col=(240, 190, 60), a=1.):
    r = w / 2; o = fr if a >= 1 else fr.copy(); dk = tuple(int(v * .55) for v in col); P_ = [(-1, .5), (-1.1, -.42), (-.58, .02), (0, -.8), (.58, .02), (1.1, -.42), (1, .5)]
    poly(o, np.array(P_) * r + (cx, cy), col); cv2.rectangle(o, (int(cx - r), int(cy + .30 * r)), (int(cx + r), int(cy + .62 * r)), dk[::-1], -1); [cv2.circle(o, (int(cx + x * r), int(cy + y * r)), int(.10 * r), col[::-1], -1, cv2.LINE_AA) for x, y in ((-1.1, -.5), (0, -.88), (1.1, -.5))]; [cv2.circle(o, (int(cx + x * r), int(cy + .46 * r)), int(.08 * r), c, -1, cv2.LINE_AA) for x, c in ((-.66, (60, 40, 200)), (0, (210, 120, 40)), (.66, (60, 40, 200)))]
    if a < 1: fr[:] = fr * (1 - a) + o * a
def parch(w, h, ttl, lines, key=None, sz=44, ink=(52, 36, 24)):
    def d(q):
        q.rectangle((14, 14, w - 15, h - 15), outline=(140, 108, 66), width=3); f = CT.font('mono', 32); q.text(((w - f.getlength(ttl)) / 2, 30), ttl, font=f, fill=(150, 40, 36)); q.line((40, 82, w - 40, 82), fill=(140, 108, 66), width=2)
        for i, l in enumerate(lines): f = CT.font('serif', sz); q.text(((w - f.getlength(l)) / 2, 102 + i * (sz + 14)), l, font=f, fill=ink)
    return paper(w, h, d, (228, 206, 160), key or ('parch', w, h, ttl) + tuple(lines))
def tunic(fr, cx, cy, h, col):
    k = h / 2; poly(fr, np.array([(-.28, -1), (-.12, -.88), (.12, -.88), (.28, -1), (.95, -.62), (.74, -.12), (.46, -.3), (.5, 1), (-.5, 1), (-.46, -.3), (-.74, -.12), (-.95, -.62)]) * k + (cx, cy), col); cv2.rectangle(fr, (int(cx - .5 * k), int(cy + .2 * k)), (int(cx + .5 * k), int(cy + .3 * k)), (30, 40, 60), -1); [cv2.circle(fr, (int(cx), int(cy + y * k)), int(.04 * k), (190, 200, 210), -1, cv2.LINE_AA) for y in (-.65, -.4, -.15)]
SIL = None
def silcard(w, h, cap_, src=None):
    global SIL
    if SIL is None:
        im = np.zeros((620, 500, 3), np.uint8); im[:] = (86, 74, 64); cv2.circle(im, (250, 230), 104, (26, 22, 20), -1, cv2.LINE_AA); cv2.ellipse(im, (250, 620), (205, 250), 0, 180, 360, (26, 22, 20), -1, cv2.LINE_AA); SIL = V + 'arch/sil.png'; cv2.imwrite(SIL, cv2.GaussianBlur(im, (0, 0), 1.2))
    return photo(SIL, w, h, cap=cap_, src=src)
exec(open(V + 'code/scenes47.py').read())
# ---------------------------------------------------------------- build
def T_(lid, cut):
    def f(w, n=1, off=0.):
        if isinstance(w, (int, float)): return max(0., w - cut)
        k = w.lower().strip('.,:?!'); hit = [t for t, x in WT[lid] if x.lower().strip('.,:?!').startswith(k)]; assert len(hit) >= n, (lid, w); return max(0., hit[n - 1] + off - cut)
    return f
def at0(sh, off):
    if isinstance(sh, Face): sh.t0 = max(0., off)
    return sh
def build(only=None):
    SWELL.clear(); order = sorted(list(CUTS) + list(VOICE), key=lambda k: int(k[1:])); t = 0.; speech, lines, plan = [], {}, []
    for l in order:
        if l in CH: plan.append((t, l + '_ch')); lines[l + '_ch'] = (t, t + chd(l)); SWELL.append((l + '_ch', max(t - .1, SWELL[-1][2] + 3 if l == 'L010' else 0), t + lead(l), t + chd(l) - 1.15, t + chd(l) + BEAT.get(l, 0.) - .03)); t += chd(l)
        t += BEAT.get(l, 0.); d = dur(l); lines[l] = (t, t + d); plan.append((t, l)); q = t
        if l in VOICE: a, b = VT[l]; speech.append(dict(id=l, src='voice', path=V + f'voices/{VOICE[l]}.mp3', s=a, e=b, t=t))
        else:
            for a, b in pieces(l): speech.append(dict(id=l, src=CUTS[l]['src'], s=a, e=b, t=q, clap=(l in CLAP and a == CLAP[l][0]))); q += b - a
        t += d + POSTGAP.get(l, GAP)
        if l in HERO:
            e = lines[l][1]; h = round((e + HLEAD) * FPS) / FPS; plan.append((h, l + '_ps')); t += HERO[l][0] / FPS; lines[l + '_ps'] = (h, t); SWELL.append((l + '_ps', e, h, t - 1.1, t - .03 + BEAT.get('L%03d' % (int(l[1:]) + 1), 0.)))
        if l == 'L009':
            plan.append((t, 'TRAILER')); tr = TRAIL + TRAILX / FPS; lines['TRAILER'] = (t, t + tr); SWELL.append(('TRAILER', t + 3.9, t + tr - TITLE, t + tr, t + tr))
            if os.path.exists(TVOICE): a, b = trim(TVOICE); speech.append(dict(id='TRAILER', src='voice', path=TVOICE, s=a, e=b, t=t + .55))
            t += tr
    total = t - GAP + ENDD; segs = []
    for i, (t0, l) in enumerate(plan):
        end = plan[i + 1][0] if i + 1 < len(plan) else total - ENDD
        if l.endswith('_ch'): n, a, kw, cur, im = CH[l[:-3]]; segs.append(dict(t0=t0, dur=end - t0, lid=l, shot=Chapter(end - t0, n, a, kw, cur, im, lead(l[:-3])))); continue
        if l.endswith('_ps'): segs.append(dict(t0=t0, dur=end - t0, lid=l, shot=Hero(HERO[l[:-3]][1], round(end * FPS) / FPS - t0, HERO[l[:-3]][2]))); segs[-1]['dur'] = segs[-1]['shot'].dur; continue
        if l == 'TRAILER':
            for a, b, sh in trailer(end - t0): segs.append(dict(t0=t0 + a, dur=b - a, lid=l, shot=sh))
            continue
        specs = SC[l]; beg = lines[l][0]; cuts = []
        for c, mk in specs: cuts.append((t0 if not cuts else beg + (c if isinstance(c, (int, float)) else T_(l, 0)(*(c if isinstance(c, tuple) else (c,))) - .07), mk))
        for j, (c, mk) in enumerate(cuts):
            e = cuts[j + 1][0] if j + 1 < len(cuts) else end; e = round(e * FPS) / FPS; c = round(c * FPS) / FPS; F = T_(l, c - beg) if l in WT else (lambda w, n=1, off=0., c=c, beg=beg: max(0., w - (c - beg)))
            segs.append(dict(t0=c, dur=e - c, lid=l, face=l in FST, shot=at0(mk(e - c, F), c - beg)))
    segs.append(dict(t0=round((total - ENDD) * FPS) / FPS, dur=ENDD, lid='END', shot=End(ENDD)))
    return segs, speech, lines, total
