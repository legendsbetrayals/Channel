"""Video 47: overlays + sound + render. make47.py t0 t1 out.mp4 | --audio out.wav | --plan"""
import sys, json, math, subprocess, os, numpy as np, cv2, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v47/code']
import plan47 as P
from plan47 import W, H, FPS, ramp, eout, ease, CT, V
import render as RN
from render import Overlay, render, all_events, sfx, place, SR
segs, speech, lines, total = P.build(); ov = []
RN.SFXMAP.update({'volley': ('f_volley', .5), 'coins': ('coins', .5), 'chess': ('chess', .5), 'data': ('data', .3), 'thud': ('slam', .45), 'heartbeat': ('heart', .5), 'gunshot': ('boom2', .5), 'whoosh2': ('whoosh2', .35), 'marker': ('f_marker', .45), 'glow': ('data', .3), 'steps': ('steps', .5), 'jet': ('whoosh1', .5), 'stamp': ('f_stamp', .6), 'paper_pin': ('f_paper', .5), 'string': ('slide', .35), 'door': ('f_door', .6), 'cage': ('cage', .5), 'paper': ('f_paper', .5)})
S = {}
for s in segs: S.setdefault(s['lid'], []).append(s)
at = lambda l, w, n=1: lines[l][0] + P.T_(l, 0)(w, n)
def clap_t(l): x = next(q for q in speech if q['id'] == l and q.get('clap')); return x['t'] + P.CLAP[l][2] - x['s']
# ---- signature claps: flash on the clap frame, punch-in shake, then a hard cut (L001) or black (L078)
def clap(l, end):
    c = clap_t(l)
    def fn(t, fr):
        u = t - c
        if 0 <= u < .10: fr[:] = fr * (.35 + 6 * u) + 225 * (.65 - 6 * u)
        if 0 <= u < .30: z = 1.10 + .05 * math.exp(-u * 10); dx, dy = 16 * math.exp(-u * 12) * math.sin(u * 95), 12 * math.exp(-u * 12) * math.cos(u * 80); fr[:] = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H * .4 * (1 - z) + dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if u > end: fr[:] = 0
    ov.append(Overlay(c - .02, c + 1.6 if l == 'L078' else c + .5, fn, [(c, 'clap', 'boom'), (c + .01, 'clap_door', 'door')], 'clap'))
clap('L001', 9); clap('L078', .32)
OUT = {'L001': lines['L002'][0], 'L078': lines['L079'][0]}
for o in ov: o.t1 = min(o.t1, OUT['L001'] if o.t0 < 20 else OUT['L078'])
# ---- transitions: every cut lands on a beat, act changes get a flash of light and a riser
def leak(t0, col=(90, 170, 255)):
    yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); g = np.exp(-((xx / (W / 8) - .2) ** 2 * 3 + (yy / (H / 8) - .3) ** 2 * 2))
    def fn(t, fr): u = (t - t0 + .12) / .34; q = math.sin(math.pi * min(1, max(0, u))); fr += cv2.resize(np.roll(g, int(u * 90), 1), (W, H))[..., None] * np.array(col, np.float32) * q * .75
    ov.append(Overlay(t0 - .12, t0 + .22, fn, [], 'leak'))
for l in P.CH: leak(lines[l + '_ch'][0]); ov.append(Overlay(0, 0, lambda t, f: None, [(lines[l + '_ch'][0] - 1.1, 'riser', 'riser')], 'rise'))
def whip(t0, sgn=1):
    """fast directional blur over the two frames each side of a cut"""
    def fn(t, fr): k = int(150 * (1 - abs(t - t0) / .10)); fr[:] = cv2.blur(fr, (k * 2 + 1, 1)) if k > 4 else fr
    ov.append(Overlay(t0 - .067, t0 + .1, fn, [(t0 - .05, 'whip', 'whoosh_cut')], 'whip'))
k = 0
for a, b in zip(segs, segs[1:]):
    if a['lid'].endswith('_ch') or b['lid'].endswith('_ch') or b['lid'] in ('END',) or a.get('face') or b.get('face') or 'TRAILER' in (a['lid'], b['lid']) or b['dur'] < 1.2 or False: continue
    k += 1
    if k % 5 == 2: whip(b['t0'])
# ---- emotion effects (each caused by its line, at most twice)
def embers(t0, t1, n=70):
    """slow orange sparks and warm light from below, for the market square lines"""
    r = np.random.RandomState(8); P_ = r.rand(n, 4)
    def fn(t, fr):
        a = min(1, (t - t0) / .4, (t1 - t) / .3); g = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, v, q in P_: yy = (y - (t - t0) * (.10 + .16 * v)) % 1.1; xx = (x + .02 * math.sin(t * (1 + 2 * q) + q * 9)) % 1; cv2.circle(g, (int(xx * W / 2), int(yy * H / 2)), 1 + int(2 * q), (30, int(90 + 90 * q), 255), -1, cv2.LINE_AA)
        fr += cv2.resize(cv2.addWeighted(g, 1, cv2.GaussianBlur(g, (0, 0), 3), 1.2, 0), (W, H)).astype(np.float32) * (.75 * max(0, a))
    ov.append(Overlay(t0, t1, fn, [], 'embers'))
def redring(t0, t1):
    yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); d = np.sqrt(((xx * 8 - W / 2) / (W * .62)) ** 2 + ((yy * 8 - H / 2) / (H * .72)) ** 2)
    def fn(t, fr): p = .5 + .5 * math.sin((t - t0) * 7.5); m = cv2.resize(np.clip((d - .62 + .06 * p) * 1.9, 0, 1), (W, H))[..., None] * eout(ramp(t, t0, .4)) * .8; fr[:] = fr * (1 - m) + np.array([18, 10, 120], np.float32) * m
    ov.append(Overlay(t0, t1, fn, [(t0 + .84 * i, 'heartbeat', 'heartbeat') for i in range(int((t1 - t0) / .84))], 'ring'))
def shutter(t0):
    def fn(t, fr):
        u = t - t0
        if u < .24: b = int(H / 2 * (1 - abs(u - .12) / .12)); fr[:b] = 0; fr[H - b:] = 0
    ov.append(Overlay(t0, t0 + .24, fn, [(t0, 'shutter', 'shutter')], 'shutter'))
redring(at('L035', 'cut'), lines['L035'][1]); redring(at('L061', 'day'), lines['L061'][1]); shutter(at('L052', 'Pierre')); shutter(at('L069', 'betrayed')); embers(lines['L064'][0], lines['L067'][0] + 1.2)
# scene sounds: every moving clip and living still has the sound of its place (name, gain, clip length)
SCN = {'140': ('cage', .4), '141': ('walla', .4), '142': ('f_wind', .35), '143': ('f_fire', .35), '144': ('cheer', .5), '134': ('walla', .25), '097': ('steps', .4), '132': ('f_paper', .4), '095': ('f_fire', .3), '130': ('quill', .5), '092': ('f_horses', .5), '110': ('bells', .4), '128': ('f_wind', .45), '091': ('f_wind', .35), '124': ('f_wind', .5), '038': ('f_wind', .35), '036': ('steps', .55), '118': ('f_fire', .3), '088': ('f_wind', .3), '122': ('walla', .3), '034': ('gallop', .6), '087': ('walla', .3), '121': ('walla', .35), '085': ('f_fire', .3), '046': ('f_clash', .4), '032': ('f_horses', .5), '116': ('f_battle', .3), '030': ('cannon', .6), '115': ('cheer', .5), '029': ('f_battle', .55), 'scherrer': ('cheer', .35), '082': ('f_battle', .5), '044': ('f_warcry', .5), '027': ('f_horses', .5), '112': ('bells', .4), 'couro': ('bells', .4), '108': ('bells', .35), '080': ('flag', .5), '024': ('f_paper', .5), '106': ('f_fire', .3), '018': ('f_battle', .55), 'paris': ('f_arrow', .5), '105': ('f_fire', .3), '016': ('steps', .5), '014': ('gallop', .65), '013': ('f_battle', .45), '101': ('f_wind', .35), '078': ('f_clash', .5), 'vig45': ('f_battle', .3), '102': ('f_wind', .4), '010': ('f_neigh', .5), 'capture': ('f_clash', .45), '098': ('coins', .5), '077': ('f_wind', .55), '041': ('f_wind', .4), '200': ('coins', .5), '008': ('f_wind', .45), '136': ('f_fire', .25), '006': ('coins', .6), '004': ('f_paper', .4), '066': ('f_stamp', .5), '002': ('f_fire', .35), '138': ('f_fire', .25), '065': ('f_paper', .4), 'cauchon': ('f_paper', .3), '001': ('f_paper', .45), '074': ('walla', .3), '022': ('quill', .55), '062': ('walla', .25), '021': ('f_paper', .4), '060': ('walla', .4), '072': ('f_fire', .2), '058': ('walla', .5), '070': ('f_fire', .25), '214': ('quill', .5), '042': ('walla', .5), '056': ('walla', .5), 'vig10': ('walla', .35), '055': ('f_wind', .35), '068': ('f_wind', .4), '052': ('f_fire', .35), '051': ('bells', .45), '048': ('waves', .4), '079': ('f_horses', .4), '210': ('cheer', .5), 'tower': ('f_wind', .4), '208': ('walla', .3), 'romee': ('f_paper', .35), '206': ('f_paper', .6), '204': ('f_fire', .3), '212': ('steps', .55), '202': ('f_wind', .45), '126': ('coins', .5)}
def synth(kind, d):
    """tank / train / motorbike / clock made from noise and pulses (no licensed recording of these on disk)"""
    n = int(d * SR); r = np.random.RandomState(5); t = np.arange(n) / SR; w = r.randn(n); bp = lambda f0, f1: np.fft.irfft(np.fft.rfft(w) * ((np.fft.rfftfreq(n, 1 / SR) > f0) & (np.fft.rfftfreq(n, 1 / SR) < f1)), n)
    if kind == 'tick': y = np.zeros(n); q = bp(1800, 5200)[:900] * np.exp(-np.arange(900) / 160); [y.__setitem__(slice(i, i + 900), q[:len(y[i:i + 900])]) for i in range(0, n, SR // 2)]; return y / (np.abs(y).max() + 1e-9)
    if kind == 'engine': y = np.sin(2 * np.pi * 41 * t + 2 * np.sin(2 * np.pi * 3 * t)) * .6 + bp(40, 420) * (1 + .7 * np.sign(np.sin(2 * np.pi * 14 * t))) * .8 + bp(900, 2600) * (np.sin(2 * np.pi * 9 * t) > .6) * .35
    elif kind == 'gallop_moto': f = 58 + 38 * np.minimum(1, t / 1.2); p = np.cumsum(f) / SR; y = ((p % 1) < .3) * bp(60, 1800) * 1.6 + np.sin(2 * np.pi * p) * .5
    else: e = sum(np.exp(-(((t % .78) - o) / .018) ** 2) for o in (.05, .17, .44, .56)); y = bp(70, 900) * (.25 + 1.8 * e) + bp(2000, 5000) * .10
    return y / np.abs(y).max()
def scene_sound(s):
    sh = s['shot']; n = getattr(sh, 'n', None); return SCN.get(n) if isinstance(n, str) else None
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, ch)
MD = V + 'mus/'
MUSIC = [(0., MD + 'destiny.mp3', 1.), ('TRAILER', MD + 'mortus.mp3', 1.1), ('L010_ch', MD + 'mapsedge.mp3', .95), ('L018', MD + 'iamback.mp3', 1.), ('L020_ch', MD + 'eternal.mp3', 1.05), ('L025', MD + 'dynasty.mp3', 1.1), ('L030_ch', MD + 'exile.mp3', 1.), ('L034', MD + 'phantom.mp3', 1.1), ('L041', MD + 'tyrants.mp3', 1.), ('L047', MD + 'rightstuff.mp3', 1.05), ('L052_ch', MD + 'dagger.mp3', 1.), ('L059', MD + 'vertical.mp3', 1.), ('L064_ch', MD + 'impenetrable.mp3', 1.), ('L069', MD + 'frontier.mp3', 1.05), ('L079', MD + 'alphasquad.mp3', 1.05)]
HOLES = [('L037', -.1, .2), ('L046', -.45, .1), ('L062', -.3, .2), ('L066', -.4, .1), ('L069', -.35, 0.), ('L079', -.45, .0)]
def strong(a, need):
    """start at the loudest stretch that is long enough, on an onset"""
    e = np.sqrt((a[:len(a) // 4800 * 4800] ** 2).mean(1).reshape(-1, 4800).mean(1)); n = int(need * 10)
    if len(e) <= n + 5: return 0.
    c = np.convolve(e, np.ones(n) / n, 'valid'); f = np.convolve(e, np.ones(40) / 40, 'valid')[:len(c)]; i = int(np.argmax(c / c.max() + .45 * f / f.max())); d = np.diff(e, prepend=0); lo = max(0, i - 8); return (lo + int(np.argmax(d[lo:i + 9]))) / 10
def shelf(a, ref):
    """match the long-term tone of a to ref (1/2-octave, +-7 dB), so face and voiceover sound like one microphone"""
    def sp(x): x = x.mean(1); k = 8192; w = np.hanning(k); f = [np.abs(np.fft.rfft(x[i:i + k] * w)) ** 2 for i in range(0, len(x) - k, k // 2)]; e = np.array([q.sum() for q in f]); return np.mean([q for q, v in zip(f, e) if v > np.percentile(e, 40)], 0)
    A, B = sp(a), sp(ref); fr = np.fft.rfftfreq(8192, 1 / SR); c = 70 * 2 ** (np.arange(0, 16.5) / 2); g = [10 * np.log10(B[(fr > q / 1.25) & (fr < q * 1.25)].mean() / A[(fr > q / 1.25) & (fr < q * 1.25)].mean()) for q in c]; g = np.array(g); g -= g[4:11].mean(); g = np.clip(np.convolve(np.pad(g, 1, 'edge'), [.25, .5, .25], 'valid'), -7, 7); print('face EQ dB', dict(zip(c.astype(int).tolist(), g.round(1).tolist())))
    n = len(a); F = np.fft.rfftfreq(n, 1 / SR); G = 10 ** (np.interp(np.log2(np.maximum(F, 20)), np.log2(c), g) / 20) * (1 / (1 + (75 / np.maximum(F, 1)) ** 6)) ** .5; return np.fft.irfft(np.fft.rfft(a, axis=0) * G[:, None], n, axis=0).astype(np.float32)
def comp(a, th=-20, ratio=2.2):
    e = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(960) / 960, 'same') + 1e-10); g = np.minimum(0, (th - 20 * np.log10(e)) * (1 - 1 / ratio)); return a * (10 ** (np.convolve(g, np.ones(960) / 960, 'same') / 20))[:, None].astype(np.float32)
def audio(out):
    n = int((total + .2) * SR); voice, fxb, amb, mus = [np.zeros((n, 2), np.float32) for _ in range(4)]; rms = lambda a: float(np.sqrt((a ** 2).mean()) + 1e-9)
    raw = load(V + 'au/face_full.wav'); vo = load(V + 'src/vo.wav'); src = {'vo': vo}; cat = lambda a, k: np.concatenate([a[int(x['s'] * SR):int(x['e'] * SR)] for x in speech if x['src'] == k and not x.get('clap')])
    fk = next(x['src'] for x in speech if x['id'] == 'L009'); vk = next(x['src'] for x in speech if x['id'] == 'L002'); face = comp(shelf(raw, cat(vo, vk))); src = {vk: vo, fk: face}; R0 = rms(cat(vo, vk))
    for x in speech:
        cl = x.get('clap')
        if x['src'] == 'voice': a = load(x['path'])[int(x['s'] * SR):int(x['e'] * SR)]
        else: a = (raw if cl else src[x['src']])[int(x['s'] * SR):int(x['e'] * SR)]
        a = a.copy()
        if cl: a *= .75 / np.abs(a).max()
        else: q = np.abs(a).max(1); act = a[q > q.max() * .06]; a *= float(np.clip(R0 / rms(act) * .97, .2, 8))
        if x['src'] == 'voice': a = a * .98; w = np.zeros((len(a) + int(.6 * SR), 2), np.float32); w[:len(a)] = a; [w.__setitem__(slice(int(o * SR), int(o * SR) + len(a)), w[int(o * SR):int(o * SR) + len(a)] + a * g) for o, g in ((.031, .13), (.057, .10), (.093, .07), (.14, .045))]; a = w
        fi, fo = int(.012 * SR), int(.05 * SR); a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]; place(voice, a, x['t'], 1.)
    ev = all_events(segs, ov); miss = sorted({e['sfx'] for e in ev if e['sfx'] not in RN.SFXMAP}); assert not miss, miss
    for e in ev:
        nm, g = RN.SFXMAP[e['sfx']]; a = RN.sfx_cut(nm, e.get('dur')); place(fxb, a / (rms(a[:int(.25 * SR)]) * 9 + .35), max(0, e['t']), g)
    nsc = 0
    for s in segs:
        q = scene_sound(s)
        if not q: continue
        nm, g = q; d = s['dur'] + .12; a = synth(nm, d) if nm in ('tick', 'engine', 'train', 'gallop_moto') else None
        if a is None: a = sfx(nm); one = nm in ('cannon', 'f_volley', 'f_stamp', 'f_neigh', 'f_arrow', 'coins', 'flag', 'f_paper', 'f_door', 'cage', 'chess', 'slide', 'braam', 'heart', 'bells'); a = (a if one else np.tile(a, (int(np.ceil(d * SR / len(a))), 1)))[:int(d * SR)].copy()
        else: a = np.repeat(a[:, None], 2, 1).astype(np.float32)
        a = a / (rms(a) * 6 + .15); f = min(len(a) // 3, int(.18 * SR)); a[:f // 3] *= np.linspace(0, 1, f // 3)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; place(amb, a, s['t0'], g); nsc += 1
    cues = [(t if isinstance(t, float) else lines[t][0], p, g) for t, p, g in MUSIC]
    for i, (t0, p, g) in enumerate(cues):
        t1 = cues[i + 1][0] if i + 1 < len(cues) else total; a = load(p); need = t1 - t0 + .5; s0 = strong(a, need); a = a[int(s0 * SR):int((s0 + need) * SR)].copy()
        if len(a) < need * SR: a = np.concatenate([a, load(p)[:int(need * SR) - len(a)]])                 # only a safety net, printed below
        a *= .16 / rms(a); fi, fo = int(.04 * SR), int((.5 if i + 1 < len(cues) else 2.5) * SR); a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]; place(mus, a, t0, g); print('music', round(t0, 1), round(t1 - t0, 1), os.path.basename(p), 'from', round(s0, 1))
    env = np.ones(n, np.float32)
    for l, a, b in HOLES: env[int((lines[l][0] + a) * SR):int((lines[l][0] + b) * SR)] = 0
    for l in ('L001', 'L078'): c = clap_t(l); env[int((c - .04) * SR):int(OUT[l] * SR)] = 0
    k = int(.06 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); mus *= env[:, None]
    sp = np.zeros(n, np.float32)
    for x in speech:
        if not x.get('clap'): sp[max(0, int((x['t'] - .05) * SR)):int((x['t'] + x['e'] - x['s'] + .02) * SR)] = 1
    k = int(.16 * SR); sp = np.convolve(sp, np.ones(k) / k, 'same'); db = lambda a: (10 ** (a / 20)).astype(np.float32)[:, None]
    # voice-aware gains: short-time levels keep music ~16 dB and effects >= 11 dB under every spoken word
    hop = 2400; lv = lambda a: np.sqrt((a[:n // hop * hop] ** 2).mean(1).reshape(-1, hop).mean(1)); Lv = lv(voice); Lw = np.convolve(np.maximum(Lv, R0 * .25), np.ones(7) / 7, 'same'); mus *= db(-3.5 - 10.5 * sp); fx = fxb * .5 * db(-7 * sp) + amb * .36 * db(-7 * sp); Lf, Lm = lv(fx), lv(mus)
    T = np.arange(n) / hop - .5; gf = np.where(np.interp(T, np.arange(len(Lv)), np.ones(len(Lv))) > 0, np.interp(T, np.arange(len(Lv)), np.minimum(1, Lw * 10 ** (-17 / 20) / (Lf + 1e-6))), 1); gm = np.interp(T, np.arange(len(Lv)), np.convolve(np.minimum(1, Lw * 10 ** (-19 / 20) / (Lm + 1e-6)), np.ones(5) / 5, 'same')); fx *= (1 - sp * (1 - gf))[:, None].astype(np.float32); mus *= (1 - sp * (1 - gm))[:, None].astype(np.float32)
    Lb, Lv = lv(fx + mus), lv(voice); ref = np.percentile(Lv[sp[hop // 2::hop][:len(Lv)] > .6], 85); nd = np.where(Lv > ref * 10 ** (-17 / 20), np.minimum(1, Lv * 10 ** (-10.5 / 20) / (np.maximum.reduce([np.roll(Lb, q) for q in (-1, 0, 1)]) + 1e-6)), 1); nd = np.minimum.reduce([np.roll(nd, q) for q in (-2, -1, 0, 1, 2)]); gl = np.interp(T, np.arange(len(nd)), nd)[:, None].astype(np.float32); fx *= gl; mus *= gl   # last guard: no spoken 50 ms with less than ~10 dB of clearance
    mix = voice + fx + mus; w = V + 'au/'; sf.write(w + 'stem_voice.wav', voice, SR, subtype='PCM_24'); sf.write(w + 'stem_fx.wav', fx, SR, subtype='PCM_24'); sf.write(w + 'mix_raw.wav', mix, SR, subtype='FLOAT'); np.savez_compressed(w + 'levels.npz', v=Lv, f=lv(fx), m=lv(mus), sp=sp[::hop])
    o = subprocess.run(['ffmpeg', '-i', w + 'mix_raw.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rfind('I:') + 2:].split()[0]); g = -12.2 - I
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w + 'mix_raw.wav', '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.74:level=false:attack=1.5:release=60,aresample=48000', '-c:a', 'pcm_s24le', out])
    json.dump(dict(events=ev, speech=speech, lines=lines, total=total, scenes_with_sound=nsc, segs=[dict(t0=s['t0'], dur=s['dur'], kind=type(s['shot']).__name__, n=str(getattr(s['shot'], 'n', '')), lid=s['lid'], face=bool(s.get('face'))) for s in segs]), open(V + 'timeline.json', 'w'), default=str)
    print('events', len(ev), 'scene sounds', nsc, 'raw I', I)
if __name__ == '__main__':
    if '--audio' in sys.argv: audio(sys.argv[2])
    elif '--plan' in sys.argv: print(total, len(segs), len(all_events(segs, ov)))
    else: a, b, out = float(sys.argv[1]), min(float(sys.argv[2]), total), sys.argv[3]; render(segs, ov, out, a, b)
