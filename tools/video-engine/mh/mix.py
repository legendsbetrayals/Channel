import json, subprocess, numpy as np
SR = 48000
TL = json.load(open('tl.json')); DUR = TL['dur']; N = int(DUR * SR)
def load(p, mono=False):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    return a
def db(x): return 10 ** (x / 20)
# ---- voice: cut + process
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice_enh.wav', '-af',
                'highpass=f=75,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,equalizer=f=9000:t=q:w=1:g=1.5,'
                'deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-15:TP=-2:LRA=7',
                '-ar', str(SR), 'voice_proc.wav'])
v = load('voice_proc.wav'); voice = np.zeros((N, 2), np.float32)
for a, b, s in TL['segs']:
    seg = v[int(a * SR):int(b * SR)].copy(); f = int(0.012 * SR)
    seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(s * SR); voice[i:i + len(seg)] += seg[:N - i]
# ---- music with ducking
m = load('sfx/music.wav')[:N]; music = np.zeros((N, 2), np.float32); music[:len(m)] = m
env = np.abs(voice).mean(1); k = int(0.25 * SR)
env = np.convolve(env, np.ones(k) / k, 'same')
duck = np.where(env > 0.01, db(-17), db(-9)).astype(np.float32)
k2 = int(0.4 * SR); duck = np.convolve(duck, np.ones(k2) / k2, 'same')
t = np.arange(N) / SR
g = duck.copy()
g[(t > 48.25) & (t < 49.4)] *= 0.05          # silence after the volley
g *= np.clip((t - 0.0) / 1.5, 0, 1)        # fade in
g[t > DUR - 2.5] *= np.clip((DUR - t[t > DUR - 2.5]) / 2.5, 0, 1)
g[(t > 85.4)] *= 1.4                       # title swell
music *= g[:, None] * db(-3)
# ---- sfx
sfx = np.zeros((N, 2), np.float32)
CACHE = {}
def put(name, at, gain_db=0, dur=None, fade=0.3):
    if name not in CACHE: CACHE[name] = load(f'sfx/{name}.wav')
    a = CACHE[name]
    if dur: a = a[:int(dur * SR)].copy(); f = int(fade * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(at * SR)
    if i >= N: return
    n = min(len(a), N - i); sfx[i:i + n] += a[:n] * db(gain_db)
put('crows', 0.0, -12, 14.0, 2.0); put('crows', 39.6, -14, 8.5, 1.5)
# typing clicks synced to the typewriter reveal (20 chars over 1.6 s)
for k in range(20): put('type', 1.15 + k * 0.08, -9, 0.07, 0.02)
put('boom1', 4.36, -10, 0.9, 0.4)
for tw, w in [(5.0, 'whoosh1'), (8.9, 'whoosh2'), (18.2, 'whoosh1'), (24.9, 'whoosh2'), (39.9, 'whoosh1'), (43.9, 'whoosh2'),
              (54.7, 'whoosh1'), (56.85, 'whoosh2'), (66.62, 'whoosh1'), (68.85, 'whoosh2'), (71.7, 'whoosh1'), (74.8, 'whoosh2'),
              (76.62, 'whoosh1'), (78.4, 'whoosh2'), (81.3, 'whoosh1'), (85.4, 'whoosh2'), (29.4, 'whoosh1'), (36.0, 'whoosh2')]:
    put(w, tw - 0.3, -13, 0.75, 0.25)
put('pop', 14.24, -6); put('boom2', 14.24, -12, 1.2, 0.4)
put('shutter', 16.1, -12, 0.5, 0.1); put('pop', 16.66, -6)
put('riser', 21.25, -12); put('boom2', 26.66, -10, 0.8, 0.3); put('boom2', 27.84, -6, 1.2, 0.4)
put('braam', 27.84, -9, 1.45, 0.5)
put('counter', 33.4, -8, 1.4, 0.15); put('boom1', 34.8, -6, 1.1, 0.4)
put('shutter', 49.35, -12, 0.5, 0.1)
put('riser', 48.3 - 5.36, -10)
for d, gd in [(0, 0), (0.025, -3), (0.06, -5)]: put('rifle', 48.3 + d, gd, 1.9, 0.9)
put('boom1', 48.3, -4, 1.0, 0.5)
put('braam', 50.2, -8, 1.6, 0.5)
put('pop', 62.14, -8); put('boom2', 62.70, -10, 0.8, 0.3)
put('pop', 64.62, -9); put('pop', 64.78, -9); put('pop', 65.14, -9); put('boom2', 65.56, -10, 0.9, 0.3)
put('pop', 26.66, -9); put('pop', 27.06, -9); put('pop', 28.34, -9)
put('riser', 86.4 - 5.36, -10); put('braam', 86.4, -3)
# ---- v8 voice-first limiters (same rules as chmix8)
def _sm(x, sec):
    k = max(1, int(sec * SR)); return np.convolve(x, np.ones(k) / k, 'same')
def _db(x): return 10 ** (x / 20)
venv = np.sqrt(_sm((voice ** 2).mean(1), 0.05)) + 1e-9; spk = venv > venv.max() * 0.03
senv = np.sqrt(_sm((sfx ** 2).mean(1), 0.05)) + 1e-9
sfx *= _sm(np.where(spk, np.minimum(1.0, venv * _db(-10) / senv), 1.0), 0.12)[:, None] * _db(-3)
benv = np.sqrt(_sm(((music + sfx) ** 2).mean(1), 0.08)) + 1e-9
lim2 = _sm(np.where(spk, np.minimum(1.0, venv * _db(-11.5) / benv), 1.0), 0.06)
sfx *= _sm(lim2, 0.2)[:, None]   # music untouched (no pumping)
q = [20 * np.log10(np.sqrt((voice[i:i+SR//2][spk[i:i+SR//2]] ** 2).mean()) / max(np.sqrt(((music + sfx)[i:i+SR//2][spk[i:i+SR//2]] ** 2).mean()), 1e-9)) for i in range(0, N - SR//2, SR//2) if spk[i:i+SR//2].mean() > 0.6]
print('HOOK QA voice-vs-bed min %.1f median %.1f' % (min(q), float(np.median(q))))
mix = voice + music + sfx
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
mix.astype(np.float32).tofile('mix.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', 'mix.raw',
                '-af', 'alimiter=limit=0.89:level=false,loudnorm=I=-14:TP=-1:LRA=9', '-ar', str(SR), 'mix.wav'])
print('ok')
