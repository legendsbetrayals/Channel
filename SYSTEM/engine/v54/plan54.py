"""Video 54 - Attila. Timeline + scene plan: every line is split on its own words, every picture is used once."""
import json, sys, os, math, cv2, numpy as np, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v54/code']
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
from elements import Reader, room
import cutext as CT, annot as AN, px2, ex54 as X
from ex54 import Ex, Doc, photo, paper, put, text, mono, thread, stamp, person, statement, person_card, glowbox, grid, WH, Y, RED, CY, GR, OR, GN
from map54 import Map50
from explain import alive
V = '/home/claude/v54/'; UP = V + 'st/up/'; CL = V + 'clips/'
RAW = json.load(open(V + 'cuts.json')); FC = RAW.pop('face'); WT = json.load(open(V + 'words.json')); TXT = {k: x['text'] for k, x in {**RAW, **FC}.items() if 'text' in x}
apath = lambda l: V + (f'voices/{VOICE[l]}.wav' if l in VOICE else f'face-audio-clean/{l}.wav' if l in FC else f'voice/{l}.wav')
VOICE = {l: l for l in 'L014 L043 L048 L067 L080'.split()}
for _k, _v in VOICE.items(): WT[_k] = json.load(open(V + f'voices/{_v}.json')); TXT[_k] = ' '.join(w for _, w in WT[_k])
CLAP = {'L001': 5.91, 'L090': 2.128}                                            # moment of the clap inside the line's own file
GAP = .10
# running order: line | #line = chapter title before it | %name = pause with music | ~name = silent shot
HERO = {'%shock': ('hero_night', 3.4, 'dread'), '%betray': ('hero_two', 3.6, 'dread'), '%war': ('field_after', 3.4, 'justice'), '%grief': ('hero_grief', 3.6, 'grief'), '%crown': ('crown_float', 3.4, 'pride')}
SIL = {'~wait': 4.0, '~silence': 6.0, '~door': 5.0}
_L = lambda a, b: ' '.join(f'L{i:03d}' for i in range(a, b + 1))
ORDER = ' '.join([_L(1, 6), 'TRAILER #L007', _L(7, 18), '#L019', _L(19, 25), '%shock', _L(26, 31), '~wait #L032', _L(32, 34), '%betray', _L(35, 42), '~silence', _L(43, 52), '#L053', _L(53, 56), '%war', _L(57, 60), '#L061', _L(61, 63), '~door', _L(64, 65), '#L066', _L(66, 78), '#L079', _L(79, 82), '%grief', _L(83, 87), '%crown', _L(88, 93)]).split()
CH = {'L007': (1, 'The Price ', 'of Attila', 'ch_scale', 'CONSTANTINOPLE, THE 440s'), 'L019': (2, 'Fifty Pounds ', 'of Gold', 'ch_riders', 'THE ROAD TO ATTILA, 449'), 'L032': (3, 'The ', 'Bodyguard', 'ch_tent', "ATTILA'S CAMP, 449"), 'L053': (4, 'The ', 'Ring', 'ch_ring', 'RAVENNA, ITALY, 450'),
      'L061': (5, 'The ', 'Wedding', 'ch_wedding', "ATTILA'S HALL, 453"), 'L066': (6, 'The Three ', 'Suspects', 'ch_scales', 'WHO KILLED HIM?'), 'L079': (7, 'The Funeral ', 'Song', 'ch_funeral', 'THE HUNGARIAN PLAIN, 453')}
CHD, LEAD = 2.75, .70; TRAIL = 6.2; TITLE = 4.2; ENDD = 15.0; HLEAD = .5
BEAT = {'L014': .3, 'L034': .35, 'L043': .1, 'L048': .35, 'L064': .1, 'L067': .3, 'L080': .3, 'L090': .3, 'L040': .3, 'L046': .5}        # planned silence before a line
PRE = {'L014': .15, 'L048': .2, 'L067': .15, 'L080': .15, 'L064': .05}                                       # this picture starts before its voice
POSTGAP = {'L001': .34, 'L004': .35, 'L005': .25, 'L014': .4, 'L018': .2, 'L024': .3, 'L031': .3, 'L033': .3, 'L034': .2, 'L041': .5, 'L042': .1, 'L043': .7, 'L044': .8, 'L045': 1.3, 'L048': .5, 'L052': .2, 'L056': .1, 'L060': .7, 'L063': .5, 'L064': .9, 'L067': .4, 'L074': .4, 'L078': .3, 'L080': .6, 'L090': .5, 'L093': .4}
SWELL = []
VD = {}
def dur(l):
    if l not in VD: VD[l] = sf.info(apath(l)).duration
    return VD[l]
exec(open(V + 'code/lib54.py').read())
_ln = {}
def cliplen(n):
    if n not in _ln: c = cv2.VideoCapture(CL + n + '.mp4'); _ln[n] = c.get(7) / FPS; c.release()
    return _ln[n]
SLOW = []
def Mv(n, d, st=.05, sp=1., an=(), mv='dolly_in', focus=(.5, .5), sfx='whoosh_cut', **k):
    """moving clip; it slows down a little when the shot is longer than the clip"""
    if not os.path.exists(CL + n + '.mp4'): return Still(n, d, mv, an, focus, sfx)
    q = min(sp, (cliplen(n) - st - .04) / max(d, .1))
    if q < .62: SLOW.append((n, round(d, 2), round(q, 2)))
    return Clip(n, d, st, q, an, sfx=sfx, **k)
# ---------------------------------------------------------------- presenter
_fb = {}
def face_bg(t, tint):
    """moody set behind him: the dark timber hall of a Hun king, softly out of focus, moving slowly; the light follows the mood of the line"""
    if tint not in _fb:
        b = cv2.imread(UP + ('hall_bg.jpg' if os.path.exists(UP + 'hall_bg.jpg') else 'title_throne.jpg')).astype(np.float32); z = 1.06 * (W + 120) / b.shape[1]; b = cv2.resize(b, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); y0 = (b.shape[0] - H - 60) // 2; b = b[y0:y0 + H + 60, 20:W + 140]
        k = cv2.GaussianBlur(b, (0, 0), 7); hl = np.clip(b - 140, 0, 115); b = k * .9 + cv2.GaussianBlur(hl, (0, 0), 18) * 1.5; yy, xx = np.mgrid[:b.shape[0], :b.shape[1]].astype(np.float32); d = np.sqrt(((xx - 1010) / 900) ** 2 + ((yy - 420) / 640) ** 2)
        b = b * np.float32({'warm': (1.05, 1.0, 1.02), 'red': (.55, .50, 1.05), 'cold': (1.45, 1.08, .72)}[tint]) + np.clip(1 - d, 0, 1)[..., None] ** 1.6 * np.array({'warm': (20, 26, 40), 'red': (12, 10, 58), 'cold': (52, 34, 14)}[tint], np.float32); _fb[tint] = b * .85
    b = _fb[tint]; ox, oy = 60 + 50 * math.sin(t * .35), 30 + 20 * math.cos(t * .3); fr = cv2.warpAffine(b, np.float32([[1, 0, -ox], [0, 1, -oy]]), (W, H)); r = .5 + .5 * math.sin(t * .8); fr[:, :W // 2] *= 1 + .05 * r; return fr
class Face:
    """4K-keyed presenter. Everything in `el` is drawn BEHIND him; he sits on one side so the other side is free for the card."""
    n = 0
    def __init__(s, lid, d, shift, el, ev, tint='warm', t0=0., punch=()): s.l, s.dur, s.sh, s.el, s.tint, s.t0, s.punch = lid, d, shift, el, tint, t0, punch; s.ev = [(0., 'face_in', 'whoosh_cut')] + ev; s.r = None; s.k = Face.n % 2; Face.n += 1
    def frame(s, t):
        k = max(0, int(round((t + s.t0) * FPS)))
        if s.r is None or k < s.i: s.close(); s.i0 = max(0, k - 45) if k > 90 else 0; s.i = s.i0 - 1; s.r = [Reader(V + f'face/{s.l}_{x}.mp4', s.i0 / FPS) for x in ('fg', 'al')]
        while s.i < k: s.r[0].next(); s.r[1].next(); s.i += 1
        if s.r[1].last.max() > 40: s.ok = (s.r[0].last.copy(), s.r[1].last.copy())
        fg, al = s.ok[0].astype(np.float32), s.ok[1][..., :1].astype(np.float32) / 255.; fg = edge_fix(fg, al); u = t / max(s.dur, .1); z = (1.05 + .06 * u) if s.k == 0 else (1.12 - .06 * u)
        for p in s.punch:
            if t >= p: z *= 1 + .10 * eout((t - p) / .12) * (1 - .35 * clamp((t - p) / 1.2))
        A = np.float32([[z, 0, 1060 * (1 - z) + s.sh], [0, z, 1080 * (1 - z)]]); fg = cv2.warpAffine(fg, A, (W, H)); al = cv2.warpAffine(al.astype(np.float32), A, (W, H)).reshape(H, W, 1); gy = fg.mean(2, keepdims=True); k = .13 + .45 * np.clip((.97 - al) * 4, 0, 1); fg = (fg * (1 - k) + gy * k) * GRADE_[s.tint]
        bg = face_bg(t + s.k * 3, s.tint); s.el(bg, t); g = np.clip((np.arange(H, dtype=np.float32) / H - .72) / .28, 0, 1)[:, None, None]; fr = bg * (1 - al) + fg; return fr * (1 - .45 * g)
    def close(s):
        if s.r: [r.close() for r in s.r]; s.r = None
def edge_fix(fg, al):
    """the green room leaves a yellow line on moving fingers, ear and hair: in the outer 16 px, yellow skin goes back to skin colour and yellow hair to neutral"""
    n, lb, st, _ = cv2.connectedComponentsWithStats((al[..., 0] > .1).astype(np.uint8), connectivity=8)
    for i in range(1, n):                                                       # loose specks of the chair and the screen
        if st[i, 4] < 3000: x, y, w, h = st[i, :4]; k = (lb[y:y + h, x:x + w] != i)[..., None]; fg[y:y + h, x:x + w] *= k; al[y:y + h, x:x + w] *= k
    d = cv2.distanceTransform((al[..., 0] > .5).astype(np.uint8), cv2.DIST_L2, 3); b = (d < 18) & (al[..., 0] > .02); q = fg[b]; w = np.clip((18 - d[b]) / 7, 0, 1)[:, None]; B_, G_, R__ = q[:, :1], q[:, 1:2], q[:, 2:]
    y = np.clip((G_ / (R__ + 1) - .70) / .09, 0, 1) * np.clip((R__ / (B_ + 1) - 1.25) / .25, 0, 1); m = np.clip((R__ - 70) / 60, 0, 1); g = .33 * (B_ + G_ + R__); sk = np.hstack([np.maximum(B_, .56 * R__), np.minimum(G_, .735 * R__), R__]); dk = np.hstack([g, g, g * 1.04]) * .85
    fg[b] = q + (sk * m + dk * (1 - m) - q) * y * w; return fg
GRADE_ = {'warm': np.float32([.93, .95, .97]), 'red': np.float32([.86, .84, .98]), 'cold': np.float32([1.0, .94, .86])}
exec(open(V + 'code/scenes54.py').read())
# ---------------------------------------------------------------- build
fq = lambda x: round(x * FPS) / FPS
def words_at(l, spec, prev=0.): return T_(l, prev)(*(spec if isinstance(spec, tuple) else (spec,))) + prev
def build():
    SWELL.clear(); t = 0.; speech, lines, plan = [], {}, []
    for i, l in enumerate(ORDER):
        nx = ORDER[i + 1] if i + 1 < len(ORDER) else ''
        if l == 'TRAILER':
            tr = TRAIL + TITLE; plan.append((t, l)); lines[l] = (t, t + tr); SWELL.append((l, t + 3.6, t + TRAIL, t + tr - 1.0, t + tr)); t += tr; continue
        if l[0] == '#': plan.append((t, l)); lines[l] = (t, t + CHD); SWELL.append((l, t - .1, fq(t) + LEAD, t + CHD - .85, t + CHD + BEAT.get(nx, 0) + .02)); t += CHD; continue
        if l[0] == '%': h = fq(t + HLEAD - GAP); plan.append((h, l)); lines[l] = (h, h + HERO[l][1]); SWELL.append((l, t - GAP, h, h + HERO[l][1] - 1.1, h + HERO[l][1] - .03 + BEAT.get(nx, 0))); t = h + HERO[l][1]; continue
        if l[0] == '~': plan.append((t, l)); lines[l] = (t, t + SIL[l]); t += SIL[l]; continue
        t += BEAT.get(l, 0.); d = dur(l); lines[l] = (t, t + d); plan.append((t - PRE.get(l, 0), l)); c = CLAP.get(l)
        if c: speech += [dict(id=l, s=0., e=c - .05, t=t, clap=False), dict(id=l, s=c - .05, e=d, t=t + c - .05, clap=True)]
        else: speech.append(dict(id=l, s=0., e=d, t=t, clap=False))
        t += d + POSTGAP.get(l, GAP)
    e0 = fq(t); total = e0 + ENDD; segs = []
    for i, (t0, l) in enumerate(plan):
        t0 = fq(t0); end = fq(plan[i + 1][0]) if i + 1 < len(plan) else e0
        if l[0] == '#':
            q = l[1:]; e = fq(lines[q][0] + words_at(q, SC[q][1][0]) - .07); segs.append(dict(t0=t0, dur=e - t0, lid=l, shot=Chapter(e - t0, *CH[q]))); continue
        if l[0] == '%': segs.append(dict(t0=t0, dur=end - t0, lid=l, shot=HMAKE[l](end - t0) if l in HMAKE else Hero(HERO[l][0], end - t0, HERO[l][2]))); continue
        if l[0] == '~' or l == 'TRAILER':
            for a, b, sh in (trailer(end - t0) if l == 'TRAILER' else silent(l, end - t0)): segs.append(dict(t0=fq(t0 + a), dur=fq(b) - fq(a), lid=l, shot=sh))
            continue
        specs = SC[l]; beg = lines[l][0]; cuts = []
        if specs is None: continue
        j = i + 1
        while j < len(plan) and plan[j][1] in SC and SC[plan[j][1]] is None: j += 1
        end = fq(plan[j][0]) if j < len(plan) else e0
        nq = plan[j][1] if j < len(plan) else ''
        if nq in SC and SC[nq] and SC[nq][0][1] == 'CONT': end = fq(lines[nq][0] + words_at(nq, SC[nq][1][0]) - .07)
        if specs[0][1] == 'CONT': specs = specs[1:]; t0 = fq(beg + words_at(l, specs[0][0]) - .07)
        for c, mk in specs: cuts.append((t0 if not cuts else fq(beg + words_at(l, c, cuts[-1][0] - beg + .2) - .07), mk))
        for j, (c, mk) in enumerate(cuts):
            e = cuts[j + 1][0] if j + 1 < len(cuts) else end; F = T_(l, c - beg); F.d = e - c; (e - c > .45) or print('SHORT', l, j, round(e - c, 2), specs[j][0])
            if e - c < .2: continue
            try: sh = mk(e - c, F)
            except Exception as x_: print('ERR', l, j, repr(x_)[:200]); continue
            if isinstance(sh, Face): sh.t0 = c - beg
            segs.append(dict(t0=c, dur=e - c, lid=l, face=isinstance(sh, Face), shot=sh))
    segs.append(dict(t0=e0, dur=ENDD, lid='END', shot=End(ENDD)))
    for a, b in zip(segs, segs[1:]): assert abs(a['t0'] + a['dur'] - b['t0']) < .002, (a['lid'], b['lid'], a['t0'] + a['dur'], b['t0'])
    return segs, speech, lines, total
