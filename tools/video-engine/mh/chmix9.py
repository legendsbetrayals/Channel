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
bed = np.full(N, db(-17), np.float32)          # ONE steady bed level (no pumping)
for g0, g1, kd in GAPT:
    i0 = int(g0 * SR); i1 = int(g1 * SR); bed[i0:i1] = db(-7) if kd.startswith('ch:') else db(-15)
music *= (smooth(smooth(bed, 1.2), 1.2) * VR)[:, None]
# ---------------- SFX
sfx = np.zeros((N, 2), np.float32); C = {}; LOG = []
def get(n):
    if n not in C:
        p = f'sfx/{n}.wav'
        x = load(p); x /= max(1e-6, np.abs(x).max()); C[n] = (x, int(np.argmax(np.abs(x).mean(1))))
    return C[n]
def put(n, at, lvl=-3, dur=None, fade=.2, peak=True, quiet=-14, snapit=True):
    """lvl: peak dB rel. voice speech RMS*4 when in a pause (cinematic); quiet: used if it must overlap speech"""
    x, pk = get(n)
    t = at; ok = True
    ok = not speaking(t)          # never move SFX: they stay locked to their visual
    g = (lvl if ok else quiet) - 3
    if dur: x = x[:int(dur * SR)].copy(); f = min(len(x) - 1, int(fade * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR) - (pk if peak else 0)
    if i < 0: x = x[-i:]; i = 0
    if i < N: n_ = min(len(x), N - i); sfx[i:i + n_] += x[:n_] * db(g) * VR * 4
    LOG.append((round(at, 2), round(t, 2), n, ok))
# big captions: hero -> impact AFTER the word, in the pause
for c in CAPS:
    t0 = c['t0']; A = c.get('anim') or anim_of(c)
    if c.get('tier') == 'H': put('hit', t0, -2); put('subdrop', t0, -4, 2.2, .6)
    elif A == 'slam': put('swish', t0, -9); put('boom2', t0 + 0.1, -12, 0.6, .3)
    elif A == 'glitch': put('glitch', t0, -10, 0.5)
    elif A == 'shutter': put('shutter2', t0, -8, 0.6)
    elif A == 'type': put('type', t0, -12, 0.6, snapit=False, quiet=-16)
    else: put('swish', t0, -10, 0.6)
# graphics
import g7
for k, s in enumerate(CFG['shots']):
    if s[1] != 'g': continue
    md = s[-1] if isinstance(s[-1], int) else None; sp = dict(s[2], **(g7.SPEC.get(md) or {})); t0 = T(s[0]); gg = sp.get('g')
    if gg == 'doc':
        put('f_paper', t0 + 0.05, -8, snapit=False, quiet=-12)
        if sp.get('hl') is not None: put('f_marker', t0 + 0.9, -10, 0.8, .2, peak=False, quiet=-15)
        if sp.get('stamp'): put('f_stamp', t0 + 1.6, -3); put('boom2', t0 + 1.6, -10, 0.6, .3)
        if sp.get('circle'): put('f_marker', t0 + 1.8, -12, 0.6, .2, peak=False, quiet=-16)
    elif gg in ('myth', 'stamp'):
        put('swish', t0, -10); put('f_stamp', t0 + (1.1 if gg == 'myth' else 0.5), -2); put('f_slam', t0 + (1.1 if gg == 'myth' else 0.5), -6)
    elif gg == 'freeze': put('shutter2', t0, -5, 0.6); put('boom2', t0 + 0.05, -10, 0.6)
    elif gg == 'counter':
        for j in range(8): put('click', t0 + 0.5 + j * 0.2, -16, 0.15, .05, snapit=False, quiet=-18)
        put('hit', t0 + 2.1, -4)
    elif gg == 'split': put('whoosh1', t0, -9, 0.6); put('swish', t0 + 0.45, -12)
    elif gg == 'evidence':
        for j in range(6): put('pop', t0 + 0.12 * j, -14, snapit=False, quiet=-17)
        put('f_paper', t0 + 0.6, -12, snapit=False, quiet=-15)
        if sp.get('stage') == 2: put('hit', t0 + 1.6, -3)
    elif gg == 'hero': put('hit', t0 + 0.05, -2); put('subdrop', t0 + 0.05, -5, 2.0, .6)
    elif gg == 'quote': put('type', t0 + 0.3, -14, 1.8, .3, peak=False, snapit=False, quiet=-17); put('f_stamp', t0 + 2.6, -6)
# foley at action frames: clip -> [(local time, sfx, lvl, dur)]
FOLEY = {'a20_glass': [(1.50, 'f_glass', 0, None)], 'a86_ministers': [(1.50, 'f_slam', -1, None)], 'volley': [(0.38, 'f_volley', 1, None)],
         'x_ovation': [(0.0, 'f_applause', -6, 4.0)], 'a75_radio': [(0.2, 'f_telegraph', -9, 3.0)], 'L114_ship': [(0.8, 'f_horn', -6, 4.5)],
         'a82_arrest': [(0.3, 'f_door', -8, 2.0)], 'x_arrest_door': [(0.3, 'f_door', -8, 2.0)], 'L88_doors': [(0.6, 'f_door', -9, 2.5)],
         'a54_dossier': [(0.83, 'f_slam', -10, None)], 'a55_surveil': [(2.0, 'shutter2', -8, 0.5)]}
for k, s in enumerate(CFG['shots']):
    if s[1] != 'v' or s[2] not in FOLEY: continue
    a = T(s[0]); b = T(CFG['shots'][k + 1][0]) if k + 1 < len(CFG['shots']) else DUR; off = s[3] if len(s) > 3 else 0
    for lt, n, lv, du in FOLEY[s[2]]:
        t = a + (lt - off)
        if a - 0.05 <= t < b: put(n, t, lv, du, .3, snapit=False, quiet=lv - 12)   # foley stays on its frame
# maps: soft travel + pings
for sh in CFG['shots']:
    if sh[1] != 'map': continue
    a = T(sh[0]); put('whoosh2', a, -12, 1.2, .4, snapit=False, quiet=-20); put('travel', a + 0.8, -16, 3.0, 1.0, peak=False, snapit=False, quiet=-22); put('ping', a + 2.2, -16, 0.8, snapit=False, quiet=-22)
for k, sh in enumerate(CFG['shots'][1:], 1):
    a = T(sh[0])
    if sh[1] in ('v', 'arc') and not speaking(a): put('swish', a - 0.08, -17, 0.6, .3, snapit=False, quiet=-24)
# chapter (act) cards: riser into the card, impact on the title (voice is silent here -> full weight)
for g0, g1, kd in GAPT:
    if kd.startswith('ch:'):
        put('riser', g0 - 1.4, -10, 1.5, .1, peak=False, snapit=False, quiet=-16); put('hit', g0 + 0.32, 0, snapit=False); put('subdrop', g0 + 0.32, -2, 2.4, .8, snapit=False)
    else: put('subdrop', g0 + 0.05, -6, 1.6, .5, snapit=False)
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
