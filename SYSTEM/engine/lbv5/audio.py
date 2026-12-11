"""Legends Engine v5 audio: one-voice pass (4.6), SFX placement in measured level windows (7.3a), music bed with ducking and
silence drops (7.5a), loudness. Inputs are plain lists so the mixer reads the same events.json the renderer drew from."""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000

# ---------------- level windows (7.3a): dB of the sound's short-term peak vs the voice's average speech peak ----------------
WINDOWS = {'impact': (-4, -2), 'foley': (-8, -5), 'element': (-9, -6), 'transition': (-11, -8), 'bed_speech': (-20, -16), 'bed_gap': (-12, -10),
           # over speech (11 Dec 2026 feedback: SFX hid the voice): a sound that lands while words are spoken sits well under them
           'impact_sp': (-11, -9), 'foley_sp': (-15, -12), 'element_sp': (-16, -13), 'transition_sp': (-17, -14)}
DUCK_DB = -12     # an SFX tail drops this much while the voice is speaking (after its first 0.12 s hit)
TARGET = {k: (a + b) / 2 for k, (a, b) in WINDOWS.items()}
TEXTURES = {'coins', 'walla', 'cheer', 'bells', 'f_wind', 'waves', 'f_fire', 'f_battle', 'crows', 'flag', 'heart', 'f_drum', 'f_horses', 'quill'}

def load(path, cache={}):
    if path not in cache:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ar', str(SR), '-ac', '2', '/tmp/_lb.wav'])
        cache[path] = sf.read('/tmp/_lb.wav')[0].astype(np.float32)
    return cache[path]
def st_peak_db(x, win=0.05):
    """short-term peak: max of 50 ms RMS windows, in dBFS (mono fold)"""
    m = x.mean(1) if x.ndim == 2 else x; n = int(win * SR)
    if len(m) < n: return 20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-9)
    c = np.convolve(m ** 2, np.ones(n) / n, mode='valid'); return 10 * np.log10(c.max() + 1e-12)
def band(x, lo=200, hi=8000):
    sos = butter(4, [lo, hi], btype='band', fs=SR, output='sos'); return sosfilt(sos, x, axis=0)

def voice_peak_db(v):
    """average short-term peak of the voice while speaking (per 0.5 s window, speech windows only)"""
    n = SR // 2; vals = []
    for i in range(0, len(v) - n, n):
        seg = v[i:i + n]
        if np.sqrt((seg ** 2).mean()) > 0.01: vals.append(st_peak_db(seg))
    return float(np.median(vals))

# ---------------- one-voice pass (4.6) ----------------
def mfcc_mean(x, n=20):
    """compact MFCC mean (speaker/tone fingerprint) without extra libraries"""
    fr = 1024; hop = 512; win = np.hanning(fr)
    frames = np.lib.stride_tricks.sliding_window_view(x, fr)[::hop] * win
    spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700); imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(80), mel(8000), 42)); bins = np.floor((fr + 1) * pts / SR).astype(int)
    fb = np.zeros((40, spec.shape[1]))
    for i in range(1, 41):
        a, b, c = bins[i - 1], bins[i], bins[i + 1]
        fb[i - 1, a:b] = (np.arange(a, b) - a) / max(b - a, 1); fb[i - 1, b:c] = (c - np.arange(b, c)) / max(c - b, 1)
    e = np.log(spec @ fb.T + 1e-10); e = e[(spec.sum(1) > np.percentile(spec.sum(1), 40))]
    from scipy.fft import dct
    return dct(e, type=2, axis=1, norm='ortho')[:, 1:n].mean(0)
def ltas(x, fr=2048):
    """long-term average spectrum of VOICED frames only (vowels; fricatives and silence excluded), in dB, plus freqs"""
    hop = fr // 2; win = np.hanning(fr)
    if len(x) < fr * 2: return None, None
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, fr)[::hop] * win, axis=1)) ** 2
    f = np.fft.rfftfreq(fr, 1 / SR); lo = F[:, (f > 80) & (f < 1000)].sum(1); hi = F[:, (f > 3000) & (f < 8000)].sum(1); e = F.sum(1)
    keep = (lo > 2 * hi) & (e > np.percentile(e, 35))
    if keep.sum() < 8: return None, None
    return 10 * np.log10(F[keep].mean(0) + 1e-12), f
def _bands(L, f):
    edges = 100 * 2 ** (np.arange(0, 22) / 3)    # 1/3 octave, 100 Hz .. ~12.7 kHz
    return np.array([L[(f >= a) & (f < b)].mean() for a, b in zip(edges[:-1], edges[1:])]), np.sqrt(edges[:-1] * edges[1:])
def tone(x):
    """voiced-only tone: (centroid 80-5000 Hz, tilt = 1-4 kHz minus 100-800 Hz in dB)"""
    L, f = ltas(x)
    if L is None: return None, None
    P = 10 ** (L / 10); m = (f > 80) & (f < 5000); cen = (P[m] * f[m]).sum() / P[m].sum()
    return float(cen), float(10 * np.log10(P[(f > 1000) & (f < 4000)].mean() / P[(f > 100) & (f < 800)].mean()))
def eq_match(x, target_bands, cf, max_db=6.0):
    """linear-phase FIR that moves this sentence's voiced 1/3-octave spectrum onto the target (clamped)"""
    L, f = ltas(x)
    if L is None: return x, 0.0
    b, _ = _bands(L, f); d = np.clip(target_bands - b, -max_db, max_db); d -= np.median(d)      # tone only, level untouched
    n = 1025; fg = np.fft.rfftfreq(2 * (n - 1), 1 / SR)
    gdb = np.interp(np.log(np.maximum(fg, 20)), np.log(cf), d, left=d[0], right=d[-1])
    h = np.fft.irfft(10 ** (gdb / 20)); h = np.roll(h, n - 1) * np.hanning(len(h))
    y = np.convolve(x, h, 'same').astype(np.float32); return y, float(np.abs(d).max())
def one_voice(voice, sentences, out_path=None, fix=True):
    """sentences: [(start_s, end_s, id)]. (1) EQ-match every sentence's voiced tone to the median voice (if fix),
    (2) level every sentence to the median, (3) re-measure tone and speaker fingerprint. Report -> G20."""
    v = voice.copy(); rep = []
    def lev(x): s_ = x[np.abs(x) > 0.005]; return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9) if len(s_) else -90
    if fix:
        allL = [ltas(v[int(a * SR):int(b * SR)]) for a, b, _ in sentences]
        bs = [_bands(L, f) for L, f in allL if L is not None]; tgt = np.median(np.array([x[0] for x in bs]), 0); cf = bs[0][1]
        for (a, b, sid) in sentences:
            i0, i1 = int(a * SR), int(b * SR); pad = int(0.03 * SR)
            seg, mx = eq_match(v[max(0, i0 - pad):i1 + pad], tgt, cf)
            v[max(0, i0 - pad):i1 + pad] = seg
    lv = [lev(v[int(a * SR):int(b * SR)]) for a, b, _ in sentences]; med = float(np.median(lv))
    for (a, b, sid), l in zip(sentences, lv):
        i0, i1 = int(a * SR), int(b * SR); g = 10 ** ((med - l) / 20); fd = min(int(0.02 * SR), (i1 - i0) // 4)
        ramp = np.full(i1 - i0, g, np.float32); ramp[:fd] = np.linspace(1, g, fd); ramp[-fd:] = np.linspace(g, 1, fd); v[i0:i1] *= ramp
    fps = {sid: mfcc_mean(v[int(a * SR):int(b * SR)]) for a, b, sid in sentences if b - a > 1.0}
    ref = np.median(np.array(list(fps.values())), 0); tones = {sid: tone(v[int(a * SR):int(b * SR)]) for a, b, sid in sentences}
    okt = [t for t in tones.values() if t[0] is not None]; cen_med = np.median([t[0] for t in okt]); tilt_med = np.median([t[1] for t in okt])
    for (a, b, sid) in sentences:
        cen, tilt = tones[sid]; f_ = fps.get(sid)
        sim = None if f_ is None else float(f_ @ ref / (np.linalg.norm(f_) * np.linalg.norm(ref) + 1e-9))
        rep.append(dict(id=sid, dur=round(b - a, 2), level_db=round(float(lev(v[int(a * SR):int(b * SR)]) - med), 2),
                        centroid_dev=None if cen is None else round(float(cen / cen_med - 1), 3), tilt_dev_db=None if tilt is None else round(float(tilt - tilt_med), 2),
                        speaker_sim=None if sim is None else round(sim, 3)))
    if out_path: sf.write(out_path, v, SR)
    return v, rep
def one_voice_check(rep, sim_min=0.97, tilt_db=3.0, cen=0.15):
    """G20. Speaker fingerprint is judged only on sentences of 4 s or more (short ones have too few sounds for a stable
    fingerprint); every sentence is judged on level and voiced tone."""
    bad = [r for r in rep if abs(r['level_db']) > 1.0 or (r['tilt_dev_db'] is not None and abs(r['tilt_dev_db']) > tilt_db) or (r['centroid_dev'] is not None and abs(r['centroid_dev']) > cen) or (r['speaker_sim'] is not None and r.get('dur', 9) >= 4.0 and r['speaker_sim'] < sim_min)]
    return bad

# ---------------- SFX placement in windows (7.3a) ----------------
def prep(e, lib, vpk, speech=None, duck=True):
    """One sound event -> (stereo clip at its final gain, category used). Deterministic, so G21 re-measures exactly what
    was mixed. Impacts and transitions whose phone band (200 Hz - 8 kHz) would be too quiet get a harmonic 'phone layer'
    (soft saturation, band-limited) so a phone speaker still plays them; the full-band level stays inside its window."""
    a = load(lib[e['sfx']])[int(e.get('off', 0) * SR):]
    if e.get('dur'):
        a = a[:int(e['dur'] * SR)].copy(); fl = min(len(a), int(e.get('fade', 0.25) * SR)); a[-fl:] *= np.linspace(1, 0, fl)[:, None]
    cat = e['cat']
    if cat == 'bed':
        i = int(e['t'] * SR); sp = speech[i:i + len(a)].mean() if speech is not None and len(speech) > i else 0
        cat = 'bed_speech' if sp > 0.3 else 'bed_gap'
    elif speech is not None:
        i = int(max(0, e['t']) * SR); w = speech[i:i + int(0.7 * SR)]
        if len(w) and (w.mean() > 0.3 or w.max() > 0.6): cat = cat + '_sp'   # words within 0.7 s: it plays under them
    base = cat.replace('_sp', '')
    lo, hi = WINDOWS[cat]
    g = 10 ** ((TARGET[cat] + vpk - st_peak_db(a)) / 20) * e.get('gain', 1.0); a = a * g
    if base in ('impact', 'transition'):
        need = (lo - 4) - (st_peak_db(band(a)) - vpk)
        if need > 0:
            pk = np.abs(a).max() + 1e-9; ex = band(np.tanh(4 * a / pk) * pk, 250, 6000)
            exg = 10 ** (((lo - 4) + vpk - st_peak_db(ex)) / 20); a = a + ex * exg
            over = st_peak_db(a) - vpk - hi
            if over > 0: a = a * 10 ** (-over / 20)
    if duck and speech is not None and not cat.startswith('bed'):
        i = int(max(0, e['t']) * SR); sp = speech[i:i + len(a)]; n = len(sp)
        if n:
            gdu = 1 - (1 - 10 ** (DUCK_DB / 20)) * np.clip((sp - 0.3) / 0.4, 0, 1); h = min(n, int(0.12 * SR)); gdu[:h] = 1
            gdu = np.convolve(gdu, np.ones(int(0.03 * SR)) / int(0.03 * SR), 'same'); gdu[:h] = 1
            a = a.copy(); a[:n] *= (gdu[:, None] if a.ndim == 2 else gdu)
    p = e.get('pan', 0.0); a = a.mean(1, keepdims=True) * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32) if a.ndim == 2 else a[:, None] * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32)
    return a.astype(np.float32), cat
def place_sfx(N, events, lib, vpk, speech=None, log=None):
    """events: [{t, sfx, cat, pan, dur?}]. Texture limit: at most 3 hits of the same texture in 4 s. Returns track, placed."""
    out = np.zeros((N, 2), np.float32); placed = []; recent = {}
    for e in sorted(events, key=lambda e: e['t']):
        name = e['sfx']
        if name in TEXTURES:
            hist = [x for x in recent.get(name, []) if e['t'] - x < 4.0]
            if len(hist) >= 3: continue
            recent[name] = hist + [e['t']]
        a, cat = prep(e, lib, vpk, speech)
        stack = [p for p in placed if p['cat_used'].startswith(('impact', 'element')) and abs(p['t'] - e['t']) < 0.12]
        if stack and cat.startswith(('impact', 'element')): a = a * 10 ** (-6 / 20); e = dict(e, stacked=True)   # hits on one frame share one level
        i = int(max(0, e['t']) * SR); n = min(len(a), N - i)
        if n > 0: out[i:i + n] += a[:n]; placed.append(dict(e, cat_used=cat))
    return out, placed
def measure_windows(placed, lib, vpk, speech=None):
    """G21: re-measure each placed sound exactly as mixed (full band, and phone band for impacts/transitions)"""
    bad = []; rows = []
    for e in placed:
        a, cat = prep(e, lib, vpk, speech, duck=False); lo, hi = WINDOWS[cat]
        if e.get('stacked'): continue   # a stacked hit is measured with the one it lands on
        m = a[:, int(np.argmax((a ** 2).sum(0)))]
        lvl = st_peak_db(m) - vpk; pb = st_peak_db(band(m)) - vpk; rows.append((e['t'], e['sfx'], cat, round(lvl, 1), round(pb, 1)))
        if not (lo - 0.6 <= lvl <= hi + 0.6): bad.append((e['t'], e['sfx'], cat, round(float(lvl), 1)))
        if cat.replace('_sp', '') in ('impact', 'transition') and pb < lo - 6: bad.append((e['t'], e['sfx'], 'phone-band too quiet', round(float(pb), 1)))
    return bad, rows

def loudnorm(inp, out, I=-14, TP=-1.6):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11', '-ar', str(SR), out])


def voice_clarity(voice, rest, sr=SR, need_db=10.0, share=0.95, floor_db=6.0):
    """G25 voice clarity, on WORDS only (100 ms windows where the voice is within 12 dB of its speaking level; gaps and
    breaths don't count): voice RMS over everything else (music + SFX). Pass: >= need_db in `share` of word windows and
    no word window under floor_db."""
    v = voice.mean(1) if voice.ndim == 2 else voice; o = rest.mean(1) if rest.ndim == 2 else rest; n = min(len(v), len(o))
    w = int(0.1 * sr); k = n // w
    V = 20 * np.log10(np.sqrt((v[:k * w].reshape(k, w) ** 2).mean(1)) + 1e-9); O = 20 * np.log10(np.sqrt((o[:k * w].reshape(k, w) ** 2).mean(1)) + 1e-9)
    ref = np.percentile(V[V > V.max() - 30], 70); words = V > ref - 12; d = (V - O)[words]
    worst = sorted([(round(i * 0.1, 1), round(float(x), 1)) for i, x in zip(np.where(words)[0], d)], key=lambda z: z[1])[:8]
    ok = float((d >= need_db).mean()) if len(d) else 1.0
    return dict(word_windows=int(words.sum()), share_ok=round(ok, 3), min_db=round(float(d.min()), 1) if len(d) else None, worst=worst,
                passed=bool(ok >= share and (len(d) == 0 or d.min() >= floor_db)))

def voice_guard(voice, bus, margin_db=12.0, sr=SR, hop=0.01, att=0.01, rel=0.15):
    """7.3b voice guard (11 Dec 2026): while the voice speaks a word, the bus (SFX or music) is held at least margin_db
    under it, measured in 40 ms RMS; fast attack, slow release, so hits keep their punch in the gaps between words."""
    v = voice.mean(1) if voice.ndim == 2 else voice; b = bus.mean(1) if bus.ndim == 2 else bus
    h = int(hop * sr); k = len(v) // h; w = int(0.04 * sr)
    def env(x): return np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')[:k * h].reshape(k, h).max(1)) + 1e-9
    V = 20 * np.log10(env(v)); B_ = 20 * np.log10(env(b))
    ref = np.percentile(V[V > V.max() - 30], 70); word = V > ref - 15
    need = np.where(word, np.minimum(0, (V - margin_db) - B_), 0.0)
    g = np.zeros(k); cur = 0.0; rr = np.exp(-hop / rel)
    for i in range(k):
        cur = need[i] if need[i] < cur else cur * rr + need[i] * (1 - rr)   # instant attack, smooth release
        g[i] = cur
    # look-ahead 20 ms so the dip is in place when the syllable starts
    la = int(0.02 / hop); g = np.minimum(g, np.concatenate([g[la:], np.zeros(la)]))
    gs = np.interp(np.arange(len(v)), np.arange(k) * h + h // 2, 10 ** (g / 20))
    return (bus * (gs[:, None] if bus.ndim == 2 else gs)).astype(np.float32), float(g.min())
