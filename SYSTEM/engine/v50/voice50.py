"""Face-cam audio cleaned in the cloud and matched to the enhanced voiceover: rumble cut, spectral denoise, tone match, expander, light compression."""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import welch, firwin2, fftconvolve
V = '/home/claude/v50/'; SR = 48000
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V + 'au/face_raw.wav', '-af', 'highpass=f=70,afftdn=nr=14:nf=-52:tn=1,agate=threshold=0.006:ratio=2.2:range=0.12:attack=8:release=180:knee=6', '-c:a', 'pcm_f32le', '/tmp/f1.wav'], check=True)
cuts = json.load(open(V + 'cuts.json')); vo = sf.read(V + 'src/vo.wav', dtype='float32')[0].mean(1); fa = sf.read('/tmp/f1.wav', dtype='float32')[0]
cat = lambda a, s: np.concatenate([a[int(x * SR):int(y * SR)] for l in cuts.values() if l['src'] == s for x, y in l['pieces']])
B = [60, 100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 16000]; C = [np.sqrt(a * b) for a, b in zip(B, B[1:])]
def bands(x):
    q, p = welch(x, SR, nperseg=8192); b = np.array([10 * np.log10(p[(q >= a) & (q < c)].mean() + 1e-15) for a, c in zip(B, B[1:])]); return b - b[4:7].mean()
d = np.clip(bands(cat(vo, 'vo')) - bands(cat(fa, 'face')), -5, 5) * .85; print('eq', d.round(1))
h = firwin2(4097, np.r_[0, C, SR / 2] / (SR / 2), 10 ** (np.r_[d[0], d, d[-1]] / 20)); y = fftconvolve(fa, h)[2048:2048 + len(fa)].astype('f4')
sf.write('/tmp/f2.wav', y, SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/f2.wav', '-af', 'deesser=i=0.25,acompressor=threshold=-20dB:ratio=2:attack=12:release=160:knee=6', '-c:a', 'pcm_f32le', '/tmp/f3.wav'], check=True)
y = sf.read('/tmp/f3.wav', dtype='float32')[0]; n = min(len(y), len(fa)); y = y[:n]
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean())); y *= 10 ** ((r(cat(vo, 'vo')) - r(cat(y, 'face'))) / 20)
# sync check against the raw recording
raw = sf.read(V + 'au/face_raw.wav', dtype='float32')[0][:n]; a, b = raw[SR * 16:SR * 26], y[SR * 16:SR * 26]; k = fftconvolve(a, b[::-1]); lag = int(np.argmax(np.abs(k))) - (len(b) - 1); print('lag samples', lag)
if lag: y = np.roll(y, lag)
sf.write(V + 'au/face_full.wav', y, SR, subtype='FLOAT'); print('after', (bands(cat(vo, 'vo')) - bands(cat(y, 'face'))).round(1), 'floor', r(y[int(26.0 * SR):int(26.6 * SR)]).round(1), 'pk', abs(y).max())
