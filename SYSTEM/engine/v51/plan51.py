"""Video 51 - Ten Spies. Timeline + scene plan: every line is split on its own words, every picture is used once."""
import json, sys, os, math, cv2, numpy as np, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v51/code']
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
from elements import Reader, room
import cutext as CT, annot as AN, px2, ex51 as X
from ex51 import Ex, Doc, photo, paper, put, text, mono, thread, stamp, person, statement, person_card, glowbox, grid, WH, Y, RED, CY, GR, OR, GN
from map51 import Map50
from explain import alive
V = '/home/claude/v51/'; UP = V + 'st/up/'; CL = V + 'clips/'
RAW = json.load(open(V + 'cuts.json')); FC = RAW.pop('face'); WT = json.load(open(V + 'words.json')); TXT = {k: x['text'] for k, x in {**RAW, **FC}.items() if 'text' in x}
apath = lambda l: V + (f'voices/{VOICE[l]}.wav' if l in VOICE else f'face-audio-clean/{l}.wav' if l in FC else f'voice/{l}.wav')
VOICE = {'L045': 'wash'}
WT['L045'] = json.load(open(V + 'voices/wash.json'))
CLAP = {'L001': 4.458, 'L100': 1.663}                                            # moment of the clap inside the line's own file
GAP = .10
# running order: line | #line = chapter title before it | %name = pause with music | ~name = silent shot
HERO = {'%watch': ('go_watch', 3.3, 'dread'), '%snap': ('cab_snap', 3.0, 'storm'), '%search': ('mo_search', 3.2, 'terror'), '%plane': ('ph_plane', 3.3, 'dread'), '%snow': ('am_snow', 3.5, 'grief'), '%ames': ('op_chair', 3.6, 'betrayal')}
SIL = {'~two': 3.8, '~glass': 5.7}
ORDER = ('L001 L002 L003 L004 TRAILER L005 #L006 L006 L007 L008 L009 L010 L011 L012 V10 #L013 L013 L014 L015 L016 L017 L018 L019 L020 V09 #L021 L021 L022 L023 L024 L025 %watch L026 L027 V08 L028 '
         '#L029 L029 L030 L031 L032 L033 L034 L035 L036 L037 V07 #L038 L038 L039 L040 L041 L042 L043 L044 L045 L046 L047 V06 L048 L049 L050 %snap L051 #L052 L052 L053 L054 L055 L056 L057 L058 V05 '
         '#L059 L059 L060 L061 L062 L063 %search L064 L065 L066 V04 #L067 L067 L068 L069 L070 L071 L072 %plane L073 L074 V03 #L075 L075 L076 L077 L078 L079 L080 L081 V02 ~two L082 #L083 L083 L084 L085 L086 %snow '
         'L087 L088 L089 L090 V01 L091 L092 L093 L094 L095 ~glass L096 %ames L097 L098 L099 L100 L101 L102 L103 V11').split()
CH = {'L006': (10, 'Paid by ', 'Both Sides', 'ow_batt'), 'L013': (9, 'The Spy ', 'Nobody Claimed', 'so_neon'), 'L021': (8, 'The Man in ', 'the Boot', 'go_frost'), 'L029': (7, 'The Box of ', 'Sweets', 'pe_bench'), 'L038': (6, 'The Hero with ', 'No Name', 'ar_gate'),
      'L052': (5, 'The Quiet ', 'Man', 'fu_flash'), 'L059': (4, 'The Queen of ', 'Cuba', 'mo_static'), 'L067': (3, 'The Perfect ', 'Gentleman', 'ph_smoke'), 'L075': (2, 'The Man Who ', 'Hunted Himself', 'ha_bridge'), 'L083': (1, 'The ', 'Name', 'drw_open')}
CHD, LEAD = 2.75, .70; TRAIL = 6.2; TITLE = 4.2; ENDD = 15.0; HLEAD = .5
BEAT = {'L088': .9, 'L045': .75, 'L020': .35, 'L099': .45, 'L037': .35, 'L100': .35, 'L028': .3, 'L096': 0.}        # planned silence before a line
PRE = {'L045': .35}                                                              # this picture starts before its voice
POSTGAP = {'L001': .34, 'L004': .05, 'L020': .55, 'L037': .6, 'L045': .55, 'L100': .50, 'L086': .1, 'L099': .5, 'L103': .15, 'L102': .25, **{f'V{i:02d}': .30 for i in range(1, 11)}}
SWELL = []
VD = {}
def dur(l):
    if l not in VD: VD[l] = sf.info(apath(l)).duration
    return VD[l]
exec(open(V + 'code/lib51.py').read())
_ln = {}
def cliplen(n):
    if n not in _ln: c = cv2.VideoCapture(CL + n + '.mp4'); _ln[n] = c.get(7) / FPS; c.release()
    return _ln[n]
SLOW = []
def Mv(n, d, st=.05, sp=1., an=(), mv='dolly_in', focus=(.5, .5), sfx='whoosh_cut', **k):
    """moving clip; it slows down a little when the shot is longer than the clip"""
    if not os.path.exists(CL + n + '.mp4'): return Still(n[2:] if n[:2] == 'b_' else n, d, mv, an, focus, sfx)
    q = min(sp, (cliplen(n) - st - .04) / max(d, .1))
    if q < .62: SLOW.append((n, round(d, 2), round(q, 2)))
    return Clip(n, d, st, q, an, sfx=sfx, **k)
# ---------------------------------------------------------------- presenter
_fb = {}
def face_bg(t, tint):
    """moody set behind him: the archive wall with the ten lit drawers, softly out of focus, moving slowly; the light follows the mood of the line"""
    if tint not in _fb:
        b = cv2.imread(UP + 'cab_all.jpg').astype(np.float32); z = 1.06 * (W + 120) / b.shape[1]; b = cv2.resize(b, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); y0 = (b.shape[0] - H - 60) // 2; b = b[y0:y0 + H + 60, 20:W + 140]
        k = cv2.GaussianBlur(b, (0, 0), 7); hl = np.clip(b - 140, 0, 115); b = k * .9 + cv2.GaussianBlur(hl, (0, 0), 18) * 1.5; yy, xx = np.mgrid[:b.shape[0], :b.shape[1]].astype(np.float32); d = np.sqrt(((xx - 1010) / 900) ** 2 + ((yy - 420) / 640) ** 2)
        b = b * np.float32({'warm': (1.05, 1.0, 1.02), 'red': (.55, .50, 1.05), 'cold': (1.9, 1.15, .55)}[tint]) + np.clip(1 - d, 0, 1)[..., None] ** 1.6 * np.array({'warm': (20, 26, 40), 'red': (12, 10, 58), 'cold': (52, 34, 14)}[tint], np.float32); _fb[tint] = b * .85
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
        fg, al = s.ok[0].astype(np.float32), s.ok[1][..., :1] / 255.; u = t / max(s.dur, .1); z = (1.05 + .06 * u) if s.k == 0 else (1.12 - .06 * u)
        for p in s.punch:
            if t >= p: z *= 1 + .10 * eout((t - p) / .12) * (1 - .35 * clamp((t - p) / 1.2))
        A = np.float32([[z, 0, 1060 * (1 - z) + s.sh], [0, z, 1080 * (1 - z)]]); fg = cv2.warpAffine(fg, A, (W, H)); al = cv2.warpAffine(al.astype(np.float32), A, (W, H)).reshape(H, W, 1); fg = fg * GRADE_[s.tint]
        bg = face_bg(t + s.k * 3, s.tint); s.el(bg, t); g = np.clip((np.arange(H, dtype=np.float32) / H - .72) / .28, 0, 1)[:, None, None]; fr = bg * (1 - al) + fg; return fr * (1 - .45 * g)
    def close(s):
        if s.r: [r.close() for r in s.r]; s.r = None
GRADE_ = {'warm': np.float32([.93, .95, .97]), 'red': np.float32([.86, .84, .98]), 'cold': np.float32([1.0, .94, .86])}
exec(open(V + 'code/scenes51.py').read())
# ---------------------------------------------------------------- build
fq = lambda x: round(x * FPS) / FPS
def words_at(l, spec): return T_(l, 0)(*(spec if isinstance(spec, tuple) else (spec,)))
def build():
    SWELL.clear(); t = 0.; speech, lines, plan = [], {}, []
    for i, l in enumerate(ORDER):
        nx = ORDER[i + 1] if i + 1 < len(ORDER) else ''
        if l == 'TRAILER':
            tr = TRAIL + TITLE; plan.append((t, l)); lines[l] = (t, t + tr); SWELL.append((l, t + 3.6, t + TRAIL, t + tr - 1.0, t + tr)); t += tr; continue
        if l[0] == '#': plan.append((t, l)); lines[l] = (t, t + CHD); SWELL.append((l, t - .1, fq(t) + LEAD, t + CHD - .85, t + CHD + BEAT.get(nx, 0) + .02)); t += CHD; continue
        if l[0] == '%': h = fq(t + HLEAD - GAP); plan.append((h, l)); lines[l] = (h, h + HERO[l][1]); SWELL.append((l, t - GAP, h, h + HERO[l][1] - 1.1, h + HERO[l][1] - .03 + BEAT.get(nx, 0))); t = h + HERO[l][1]; continue
        if l[0] == '~': plan.append((t, l)); lines[l] = (t, t + SIL[l]); t += SIL[l]; continue
        if l == 'V11': continue
        t += BEAT.get(l, 0.); d = dur(l); lines[l] = (t, t + d); plan.append((t - PRE.get(l, 0), l)); c = CLAP.get(l)
        if c: speech += [dict(id=l, s=0., e=c - .05, t=t, clap=False), dict(id=l, s=c - .05, e=d, t=t + c - .05, clap=True)]
        else: speech.append(dict(id=l, s=0., e=d, t=t, clap=False))
        t += d + POSTGAP.get(l, GAP)
    e0 = fq(t); total = e0 + ENDD; lines['V11'] = (e0 + .4, e0 + .4 + dur('V11')); speech.append(dict(id='V11', s=0., e=dur('V11'), t=e0 + .4, clap=False)); segs = []
    for i, (t0, l) in enumerate(plan):
        t0 = fq(t0); end = fq(plan[i + 1][0]) if i + 1 < len(plan) else e0
        if l[0] == '#':
            q = l[1:]; e = fq(lines[q][0] + words_at(q, SC[q][1][0]) - .07); segs.append(dict(t0=t0, dur=e - t0, lid=l, shot=Chapter(e - t0, *CH[q]))); continue
        if l[0] == '%': segs.append(dict(t0=t0, dur=end - t0, lid=l, shot=HMAKE[l](end - t0) if l in HMAKE else Hero(HERO[l][0], end - t0, HERO[l][2]))); continue
        if l[0] == '~' or l == 'TRAILER':
            for a, b, sh in (trailer(end - t0) if l == 'TRAILER' else silent(l, end - t0)): segs.append(dict(t0=fq(t0 + a), dur=fq(b) - fq(a), lid=l, shot=sh))
            continue
        specs = VCARD(l) if l[0] == 'V' else SC[l]; beg = lines[l][0]; cuts = []
        if specs is None: continue
        j = i + 1
        while j < len(plan) and plan[j][1] in SC and SC[plan[j][1]] is None: j += 1
        end = fq(plan[j][0]) if j < len(plan) else e0
        if specs[0][1] == 'CONT': specs = specs[1:]; t0 = fq(beg + words_at(l, specs[0][0]) - .07)
        for c, mk in specs: cuts.append((t0 if not cuts else fq(beg + words_at(l, c) - .07), mk))
        for j, (c, mk) in enumerate(cuts):
            e = cuts[j + 1][0] if j + 1 < len(cuts) else end; F = T_(l, c - beg); assert e - c > .3, (l, j, e - c); sh = mk(e - c, F)
            if isinstance(sh, Face): sh.t0 = c - beg
            segs.append(dict(t0=c, dur=e - c, lid=l, face=isinstance(sh, Face), shot=sh))
    segs.append(dict(t0=e0, dur=ENDD, lid='END', shot=End(ENDD)))
    for a, b in zip(segs, segs[1:]): assert abs(a['t0'] + a['dur'] - b['t0']) < .002, (a['lid'], b['lid'], a['t0'] + a['dur'], b['t0'])
    return segs, speech, lines, total
