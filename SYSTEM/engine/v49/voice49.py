"""Face-cam audio: the Adobe Podcast file (au/face_adobe.mp3, same tool as the voiceover) laid back on the recording's own timing, then tone and level matched to the voiceover."""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import welch, firwin2, fftconvolve
V = '/home/claude/v49/'; SR = 48000
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V + 'au/face_adobe.mp3', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', '/tmp/fa.wav'], check=True)
raw = sf.read(V + 'au/face_raw.wav', dtype='float32')[0]; en = sf.read('/tmp/fa.wav', dtype='float32')[0]; cuts = json.load(open(V + 'cuts.json')); vo = sf.read(V + 'src/vo.wav', dtype='float32')[0].mean(1)
def lag(a, b): k = fftconvolve(a, b[::-1]); return int(np.argmax(np.abs(k))) - (len(b) - 1)
def put(y, d): z = np.zeros(len(raw), np.float32); i = max(0, d); j = max(0, -d); n = min(len(raw) - i, len(y) - j); z[i:i + n] = y[j:j + n]; return z
# one shift for the whole file, then checked line by line (sync must hold everywhere, not only on average)
P = [(l, *p) for l, x in cuts.items() if x['src'] == 'face' for p in x['pieces']]; m = SR // 5
def lags(y): return {l: lag(raw[int(s * SR):int(e * SR)], y[int(s * SR):int(e * SR)]) for l, s, e in P}
d = lag(raw, en); y = put(en, d); L = lags(y); print('shift', d, 'left per line (samples)', L); assert max(abs(v) for v in L.values()) < SR // 100
cat = lambda a, s: np.concatenate([a[int(x * SR):int(q * SR)] for l in cuts.values() if l['src'] == s for x, q in l['pieces']])
B = [60, 100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 16000]; C = [np.sqrt(a * b) for a, b in zip(B, B[1:])]
def bands(x): q, p = welch(x, SR, nperseg=8192); b = np.array([10 * np.log10(p[(q >= a) & (q < c)].mean() + 1e-15) for a, c in zip(B, B[1:])]); return b - b[4:7].mean()
g = np.clip(bands(cat(vo, 'vo')) - bands(cat(y, 'face')), -4, 4) * .85; print('eq', g.round(1)); h = firwin2(4097, np.r_[0, C, SR / 2] / (SR / 2), 10 ** (np.r_[g[0], g, g[-1]] / 20)); y = fftconvolve(y, h)[2048:2048 + len(y)].astype('f4')
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); y *= 10 ** ((r(cat(vo, 'vo')) - r(cat(y, 'face'))) / 20)
fl = lambda a: float(np.percentile([r(a[i:i + 2400]) for i in range(0, len(a) - 2400, 2400)], 8)); sf.write(V + 'au/face_full.wav', y, SR, subtype='FLOAT')
print('tone left', (bands(cat(vo, 'vo')) - bands(cat(y, 'face'))).round(1), 'noise floor in his lines: raw', round(fl(cat(raw, 'face')) - r(cat(raw, 'face')), 1), 'new', round(fl(cat(y, 'face')) - r(cat(y, 'face')), 1), 'voiceover', round(fl(cat(vo, 'vo')) - r(cat(vo, 'vo')), 1), 'pk', abs(y).max())
