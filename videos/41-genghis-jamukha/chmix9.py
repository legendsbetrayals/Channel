"""v8 mixer — VOICE IS KING.
music bed relative to voice; SFX snap into voice pauses (loud there), else >=10 dB under voice; foley at action frames;
card/graphic SFX; one loudness pass. Writes v7/<ch>.wav and v7/<ch>_qa.json"""
import json, sys, re, numpy as np, subprocess
CH = sys.argv[1]
sys.argv = ['ch.py', CH]
exec(open('ch7.py').read().split("if __name__")[0])
SR = 48000; N = int(DUR * SR)
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def smooth(x, sec): k = max(1, int(sec * SR)); return np.convolve(x, np.ones(k, np.float32) / k, 'same')
# ---------------- voice
v = load('voice_proc.wav'); voice = np.zeros((N, 2), np.float32)
for a, b, s in segs:
    seg = v[int(a * SR):int(b * SR)].copy(); f = min(int(.015 * SR), len(seg) // 2)
    if f > 1: seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(s * SR); n = min(len(seg), N - i); voice[i:i + n] += seg[:n]
venv = np.sqrt(smooth((voice ** 2).mean(1), 0.05))
spk = venv > np.percentile(venv[venv > 1e-4], 20) * 1.0 if (venv > 1e-4).any() else venv > 1
spk = smooth(spk.astype(np.float32), 0.12) > 0.2          # speaking mask (bridges tiny gaps)
VR = np.sqrt((voice[spk] ** 2).mean())                     # voice speech RMS
def rms(x): return np.sqrt((x ** 2).mean() + 1e-12)
# pause regions (>=0.25 s)
d = np.diff(np.r_[0, (~spk).astype(np.int8), 0]); ps = np.where(d == 1)[0]; pe = np.where(d == -1)[0]
PAUSES = [(a / SR, b / SR) for a, b in zip(ps, pe) if (b - a) / SR >= 0.25]
def speaking(t): i = int(t * SR); return 0 <= i < N and spk[max(0, i - int(.05 * SR)):i + int(.12 * SR)].any()
def snap(t, win=0.6):
    if not speaking(t): return t, True
    best = None
    for a, b in PAUSES:
        for cand in (a + 0.04, b - 0.25):
            if abs(cand - t) <= win and (best is None or abs(cand - t) < abs(best - t)): best = cand
    return (best, True) if best is not None else (t, False)
# ---------------- music: one bed per act, equal-power 3.5 s crossfades, level relative to voice
music = np.zeros((N, 2), np.float32); cues = CFG['music']; XF = 3.5
for k, (st, nm, off) in enumerate(cues):
    a0 = T(st) if k else 0.0
    a1 = (T(cues[k + 1][0]) + XF) if k + 1 < len(cues) else DUR
    trk = load(f'sfx/{nm}.mp3'); trk /= max(1e-6, rms(trk[int(off * SR):int(off * SR) + 30 * SR]))
    i0 = int(a0 * SR); i1 = min(N, int(a1 * SR)); seg = trk[int(off * SR):int(off * SR) + (i1 - i0)].copy()
    L = len(seg); env_ = np.ones(L, np.float32); fx = min(int(XF * SR), L // 2)
    if k: env_[:fx] = np.sin(np.linspace(0, np.pi / 2, fx))
    if k + 1 < len(cues): env_[-fx:] = np.minimum(env_[-fx:], np.cos(np.linspace(0, np.pi / 2, fx)))
    else: tf = min(int(4 * SR), L); env_[-tf:] *= np.linspace(1, 0, tf)
    music[i0:i0 + L] += seg * env_[:, None]
for st, dd in CFG.get('silence', []):
    c = T(st); i0 = int((c - dd) * SR) if dd > 0 else int(c * SR); i1 = int(c * SR) if dd > 0 else int((c - dd) * SR)
    g = np.ones(N, np.float32); g[max(0, i0):max(0, i1)] = 0.0; music *= smooth(g, 0.2)[:, None]
menv = np.sqrt(smooth((music ** 2).mean(1), 1.5)) + 1e-6
music *= np.clip(np.median(menv[menv > 1e-3]) / menv, 0.2, 2.0)[:, None]     # even out swells
bed = np.full(N, db(-19), np.float32)          # ONE steady bed level (no pumping)
for g0, g1, kd in GAPT:
    i0 = int(g0 * SR); i1 = int(g1 * SR); bed[i0:i1] = db(-7) if kd.startswith('ch:') else (db(-11) if kd == 'montage' else db(-15))
music *= (smooth(smooth(bed, 1.2), 1.2) * VR)[:, None]
# ---------------- SFX
sfx = np.zeros((N, 2), np.float32); C = {}; LOG = []
def get(n):
    if n not in C:
        p = f'sfx/{n}.wav'
        x = load(p); x /= max(1e-6, np.abs(x).max()); C[n] = (x, int(np.argmax(np.abs(x).mean(1))))
    return C[n]
def put(n, at, lvl=-3, dur=None, fade=.2, peak=True, quiet=-9, snapit=True, buf=None):
    """lvl: peak dB rel. voice speech RMS*4 when in a pause (cinematic); quiet: used if it must overlap speech"""
    x, pk = get(n)
    t = at; ok = True
    ok = not speaking(t)          # never move SFX: they stay locked to their visual
    g = (lvl if ok else quiet) - 3
    if dur: x = x[:int(dur * SR)].copy(); f = min(len(x) - 1, int(fade * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR) - (pk if peak else 0)
    if i < 0: x = x[-i:]; i = 0
    B_ = sfx if buf is None else buf
    if i < N: n_ = min(len(x), N - i); B_[i:i + n_] += x[:n_] * db(g) * VR * 4
    LOG.append((round(at, 2), round(t, 2), n, ok))
# big captions: hero -> impact AFTER the word, in the pause
# CAPTIONS: every caption gets a sound; the impact PEAK is placed on the frame the text LANDS (end of its entrance animation)
LAND = {'hit': 0.18, 'slam': 0.14, 'shutter': 0.05, 'whip': 0.22, 'glitch': 0.0, 'type': 0.0}
capx = np.zeros_like(sfx)
def cput(n, at, lvl, dur=None, fade=.2, peak=True): put(n, at, lvl, dur, fade, peak, quiet=lvl - 3, buf=capx)
for c in CAPS:
    t0 = c['t0']; A = c.get('anim') or anim_of(c); L = t0 + LAND.get(A, 0.1)
    if c.get('tier') == 'H': cput('hit', L, -2); cput('subdrop', L, -4, 2.2, .6, peak=False)
    elif A == 'hit': cput('hit', L, -5); cput('subdrop', L, -8, 1.4, .5, peak=False)
    elif A == 'slam': cput('swish', L, -9, 0.5); cput('boom2', L, -7, 0.8, .3)
    elif A == 'shutter': cput('shutter2', L, -6, 0.5)
    elif A == 'whip': cput('whoosh1', L, -7, 0.8, .3)
    elif A == 'glitch': cput('glitch', t0, -8, 0.5, peak=False)
    elif A == 'type': cput('type', t0, -9, min(1.6, 0.05 * len(' '.join(c['lines']))), .2, peak=False)
    else: cput('hit', L, -7)
# graphics: every graphic gets an entrance sound + its own beats
for k, sh in enumerate(CFG['shots']):
    if sh[1] != 'g': continue
    a = ST(sh[0]); g = sh[2].get('g') if isinstance(sh[2], dict) else ''
    cput('whoosh2', a + 0.05, -8, 0.9, .3)
    if g in ('hero',): cput('boom1', a + 0.18, -6, 1.6, .5)
    elif g == 'quote': cput('type', a + 0.3, -11, 2.0, .3, peak=False)
    elif g == 'split': cput('slam', a + 0.35, -7, 0.8, .3)
    elif g == 'ms':
        cput('f_paper', a + 0.1, -9, 1.2, .3); cput('type', a + 0.55, -13, 2.6, .3, peak=False); cput('f_marker', a + 1.6, -11, 1.0, .3)
    elif g == 'tree':
        for j in range(3): cput('pop', a + 0.2 + 0.35 * j, -10)
        for j in range(2): cput('slide', a + 0.65 + 0.35 * j, -14, 0.5)
        cput('f_stamp', a + 1.7, -5)
    elif g == 'count':
        cput('counter', a + 0.25, -11, 1.5, .2, peak=False); cput('boom2', a + 1.7, -6, 1.2, .4); cput('hit', a + 1.7, -8)
    elif g == 'vs':
        cput('slam', a + 0.1, -6, 0.8, .3)
        for j in range(6): cput('pop', a + 0.9 + 0.45 * (j // 2) + 0.2 * (j % 2), -11)
    elif g in ('web', 'tl', 'oaths', 'tally'):
        for j in range(6): cput('pop', a + 0.5 + j * (0.55 if g != 'tally' else 0.5), -11)
        if g == 'tally': cput('f_stamp', a + 0.75, -6); cput('f_stamp', a + 1.25, -6)
# character ID cards
for a_, nm_, rl_ in IDS: cput('whoosh1', a_ + 0.05, -10, 0.7, .3); cput('pop', a_ + 0.32, -9); cput('type', a_ + 0.45, -14, 0.5, .2, peak=False)
# teaser montage (gap with no narration): impacts on every cut, war cries, horses, riser -> silence -> title
for g0, g1, kd in GAPT:
    if kd != 'montage': continue
    put('f_warcry', g0 + 0.1, -9, 6.0, .5, peak=False, snapit=False, quiet=-9)
    for j in range(9):
        c_ = g0 + 0.7 * j
        put(['hit', 'f_clash', 'whoosh1'][j % 3], c_, -7, 0.8, .3, snapit=False, quiet=-7)
    put('f_neigh', g0 + 2.0, -10, 1.8, .3, snapit=False, quiet=-10); put('f_arrow', g0 + 3.5, -10, snapit=False, quiet=-10)
    put('riser', g1 - 4.2, -8, 1.6, .1, peak=False, snapit=False, quiet=-8)
# scene ambience beds (low, under everything)
for r0, r1, n_, lv_ in [(142.6, 216.0, 'f_wind', -24), (267.3, 290.0, 'f_fire', -25), (356.6, 409.0, 'f_battle', -27), (504.1, 534.0, 'f_wind', -24), (534.4, 680.0, 'f_fire', -26)]:
    a_ = T(r0); b_ = T(r1); tt = a_
    while tt < b_ - 1.0:
        put(n_, tt, lv_, min(6.0, b_ - tt), 1.5, peak=False, snapit=False, quiet=lv_); tt += 5.0
# cold open ambience before the first word
put('f_wind', 0.0, -8, 5.0, 1.5, peak=False, snapit=False, quiet=-16); put('crows', 0.5, -10, 3.5, 1.0, peak=False, snapit=False, quiet=-18); put('f_horses', 1.4, -16, 3.0, 1.2, peak=False, snapit=False, quiet=-22)
for a_, x_, y_ in TAGS:        # date / place tags: type-on
    put('type', a_, -14, 0.6, .15, peak=False); put('pop', a_ + 0.05, -14)
for a_, n_, ti_ in STAMPS:     # chapter stamps slide in
    put('whoosh2', a_ + 0.3, -11, 0.8, .3)
FOLEY = {'h02_riders': [(0.2, 'f_horses', -14, 4.0)], 'h03_camp': [(0.0, 'f_fire', -18, 4.0)], 'h07_genghis': [(0.0, 'f_fire', -16, 4.0)],
         'h11_seized': [(0.3, 'f_slam', -12, None)], 'm2_kidnap': [(0.2, 'f_horses', -12, 3.0)], 'm3_rescue': [(0.0, 'f_horses', -10, 3.0)],
         'm5_cauldrons': [(0.0, 'f_fire', -14, 4.0)], 'a2_boy_storm': [(0.0, 'f_wind', -14, 4.5)], 'b2_raid': [(0.2, 'f_horses', -10, 4.0), (1.2, 'f_arrow', -12, None)],
         'b3_escape': [(0.0, 'f_horses', -13, 3.5)], 'b7_jamarmy': [(0.3, 'f_horses', -14, 4.0)], 'b8_command': [(0.4, 'f_horses', -9, 3.0)],
         'b11_feast': [(0.0, 'f_fire', -16, 4.0)], 'b12_blanket': [(0.0, 'f_fire', -18, 4.0)], 'c6_nightride': [(0.0, 'f_horses', -16, 3.5)],
         'c9_horses': [(0.0, 'f_horses', -13, 3.0), (1.6, 'f_arrow', -10, None)], 'c11_battle': [(0.0, 'f_battle', -10, 2.6)],
         'd7_lost': [(0.0, 'f_horses', -13, 1.5)], 'd9_burning': [(0.0, 'f_fire', -12, 2.5)], 'd10_messenger': [(0.0, 'f_horses', -12, 3.5)],
         'd14_ridesaway': [(0.0, 'f_horses', -15, 3.0)], 'e1_outlaw': [(0.0, 'f_wind', -14, 4.0)], 'e2_fire': [(0.0, 'f_fire', -14, 4.0)],
         'e4_seized': [(0.4, 'f_slam', -10, None)], 'e8_facetoface': [(0.0, 'f_fire', -17, 4.0)], 'e13_shadow': [(0.0, 'f_fire', -16, 4.0)],
         'f1_kurultai': [(0.5, 'f_drum', -10, None)], 'f3_proclaim': [(0.3, 'f_drum', -8, None)], 'h01_mountains': [(0.0, 'f_wind', -14, 3.5)]}
for k, s in enumerate(CFG['shots']):
    if s[1] != 'v' or s[2] not in FOLEY: continue
    a = ST(s[0]); b = ST(CFG['shots'][k + 1][0]) if k + 1 < len(CFG['shots']) else DUR; off = s[3] if len(s) > 3 else 0
    for lt, n, lv, du in FOLEY[s[2]]:
        t = a + (lt - off)
        if a - 0.05 <= t < b: put(n, t, lv, du, .3, snapit=False, quiet=lv - 12)   # foley stays on its frame
# maps: soft travel + pings
for sh in CFG['shots']:
    if sh[1] != 'map': continue
    a = ST(sh[0]); [cput('pop', a + 0.7 + 0.5 * j, -12) for j in range(len(re.findall(r"T\(", sh[2])) or 1)]; put('whoosh2', a, -12, 1.2, .4, snapit=False, quiet=-20); put('travel', a + 0.8, -16, 3.0, 1.0, peak=False, snapit=False, quiet=-22); put('ping', a + 2.2, -16, 0.8, snapit=False, quiet=-22)
for k, sh in enumerate(CFG['shots'][1:], 1):      # every cut has a sound
    a = ST(sh[0])
    if sh[1] in ('v', 'arc', 'face'): cput('swish', a - 0.06, -15, 0.5, .25, peak=False)
# chapter (act) cards: riser into the card, impact on the title (voice is silent here -> full weight)
for g0, g1, kd in GAPT:
    if kd.startswith('ch:'):
        put('riser', g0 - 1.4, -10, 1.5, .1, peak=False, snapit=False, quiet=-16); put('f_drum', g0 + 0.32, 0, snapit=False); put('subdrop', g0 + 0.32, -4, 2.4, .8, snapit=False)
    elif kd != 'montage': put('subdrop', g0 + 0.05, -6, 1.6, .5, snapit=False)
if 'subscribe' in CFG:
    a = T(CFG['subscribe']); put('click', a + 1.25, -8, 0.4, snapit=False, quiet=-14); put('click', a + 2.35, -8, 0.4, snapit=False, quiet=-14); put('ping', a + 2.4, -10, 0.9, snapit=False, quiet=-15)
# ---------------- SAFETY: SFX never within 10 dB of voice while speaking
senv = np.sqrt(smooth((sfx ** 2).mean(1), 0.05)) + 1e-9
lim = np.where(spk, np.minimum(1.0, venv * db(-10) / senv), 1.0).astype(np.float32)
sfx *= smooth(lim, 0.12)[:, None]
# music ducks briefly under loud pause SFX (cinematic hits)
senv2 = np.sqrt(smooth((sfx ** 2).mean(1), 0.08)); duckm = 1 - 0.6 * np.clip(senv2 / (VR * 1.5), 0, 1)
music *= smooth(1 - 0.35 * (1 - duckm) / 0.6, 0.6)[:, None]   # gentle, slow
benv = np.sqrt(smooth(((music + sfx) ** 2).mean(1), 0.08)) + 1e-9
lim2 = np.where(spk, np.minimum(1.0, venv * db(-11.5) / benv), 1.0).astype(np.float32); lim2 = smooth(lim2, 0.06)
lim2 = smooth(lim2, 0.2); sfx *= lim2[:, None]          # music untouched by fast limiters
cenv = np.sqrt(smooth((capx ** 2).mean(1), 0.05)) + 1e-9
limc = np.where(spk, np.minimum(1.0, venv * db(-5) / cenv), 1.0).astype(np.float32)
capx *= smooth(limc, 0.1)[:, None]; sfx += capx
vs_ = np.sqrt(smooth((voice ** 2).mean(1) * spk, 0.8) / np.maximum(smooth(spk.astype(np.float32), 0.8), 1e-3)) + 1e-9
ms_ = np.sqrt(smooth((music ** 2).mean(1), 0.8)) + 1e-9
lm = np.where(smooth(spk.astype(np.float32), 0.8) > 0.3, np.minimum(1.0, vs_ * db(-13) / ms_), 1.0)
music *= smooth(smooth(lm, 0.6), 0.6)[:, None]          # slow leveller, no pumping
mix = voice + music + sfx
# ---------------- QA: voice-to-bed ratio per speaking 0.5 s window
q = []; W_ = int(0.5 * SR)
for i in range(0, N - W_, W_):
    if spk[i:i + W_].mean() > 0.6:
        m_ = spk[i:i + W_]; rv = rms(voice[i:i + W_][m_]); rb = rms((music + sfx)[i:i + W_][m_]); q.append((i / SR, 20 * np.log10(rv / max(rb, 1e-9))))
q = np.array(q); bad = q[q[:, 1] < 10]
json.dump({'min_ratio_db': float(q[:, 1].min()), 'median_ratio_db': float(np.median(q[:, 1])), 'bad_windows': bad.tolist()[:40],
           'sfx': LOG}, open(f'v7/{CH}_qa9.json', 'w'), indent=0)
print(f'QA voice-vs-bed: min {q[:,1].min():.1f} dB, median {np.median(q[:,1]):.1f} dB, windows <10dB: {len(bad)} of {len(q)}')
mix.astype(np.float32).tofile('tmp8.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', 'tmp8.raw', '-af',
                'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'v7/{CH}_9.wav'])
