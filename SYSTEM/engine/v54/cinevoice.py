"""Film voice: his own recording, a little deeper, fuller and wider. cinevoice.py in.wav out.wav film|trailer [t0 t1] [keep=a-b,...]
keep = stretches left exactly as recorded (claps). Loudness of the speech stays the same as the input."""
import subprocess, sys, numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
_uf = lambda a, k: np.maximum(uniform_filter1d(np.asarray(a, np.float64), k, mode='constant'), 0)
from scipy.signal import butter, sosfiltfilt, sosfilt, fftconvolve
SR = 48000
#         pitch  formant     low  mud  pres air  drive para  room  tail (dB under the voice)
P = {'film': (.970, 'shifted', 2.5, -2.0, 1.5, 1.5, .22, .30, -25, -33), 'trailer': (.915, 'preserved', 4.5, -2.5, 2.5, 2.0, .38, .45, -21, -28)}
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def ir(sec, pre, lo, hi, seed):
    """dark stereo room made from decaying noise"""
    r = np.random.RandomState(seed); n = int(sec * SR); t = np.arange(n) / SR; h = r.randn(n, 2) * np.exp(-6.9 * t / sec)[:, None]; h *= np.minimum(1, t / .008)[:, None]
    h = bp(h, lo, hi); h = np.vstack([np.zeros((int(pre * SR), 2)), h]); return h / np.sqrt((h ** 2).sum(0))
def loud(x): e = _uf((x.mean(1) ** 2), 4800); g = e > e.max() * 10 ** (-3.0); return np.sqrt((x.mean(1) ** 2)[g].mean())
def clean(x, keep=()):
    """his recording as it is, only clearer: rumble and boxiness out, presence in, quiet words lifted. No pitch change, no drive, no room."""
    pad = np.vstack([np.zeros((SR // 2, 2)), x, np.zeros((SR, 2))]); sf.write('/tmp/cl_in.wav', pad, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/cl_in.wav', '-af', 'highpass=f=70,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=.8:g=3,treble=g=1.5:f=9000,deesser=i=0.35', '-ar', str(SR), '-c:a', 'pcm_f32le', '/tmp/cl_eq.wav'], check=True)
    y = sf.read('/tmp/cl_eq.wav')[0][:len(pad)]; L = loud(y); e = np.sqrt(_uf((y.mean(1) ** 2), 4800)) + 1e-7; d = 20 * np.log10(e / L)      # slow level reading, 100 ms
    g = np.where(d > 0, -d * .45, np.where(d > -14, -d * .45, np.where(d > -26, 6.3 * (d + 26) / 12, 0)))                                                      # loud words down, quiet words up, breaths and gaps left alone
    y = y * (10 ** ((_uf(g + 20, 2400) - 20) / 20))[:, None]; y *= loud(pad) / loud(y); y = y[SR // 2:SR // 2 + len(x)]
    for a, b in keep: i, j = int(a * SR), int(b * SR); w = np.zeros(len(x)); w[max(0, i):j] = 1; w = _uf(w, 960)[:, None]; y = y * (1 - w) + x * w
    return y
def cine(x, mode, keep=()):
    if mode == 'clean': return clean(x, keep)
    p, fm, low, mud, pres, air, drive, para, room, tail = P[mode]; pre = SR // 2; pad = np.vstack([np.zeros((pre, 2)), x, np.zeros((SR, 2))]); sf.write('/tmp/cv_in.wav', pad, SR, subtype='FLOAT')
    eq = f'highpass=f=48,bass=g={low}:f=120:t=q:w=.7,equalizer=f=320:t=q:w=.9:g={mud},equalizer=f=3400:t=q:w=.9:g={pres},treble=g={air}:f=9500,deesser=i=0.3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/cv_in.wav', '-af', f'rubberband=pitch={p}:formant={fm}:pitchq=quality:channels=together,{eq}', '-ar', str(SR), '-c:a', 'pcm_f32le', '/tmp/cv_eq.wav'], check=True)
    y = sf.read('/tmp/cv_eq.wav')[0]; y = np.vstack([y, np.zeros((max(0, len(pad) - len(y)), 2))])[:len(pad)]
    env = lambda a: _uf(np.abs(a.mean(1)), 480)[::48]; a, b = env(pad), env(y); k = fftconvolve(a - a.mean(), (b - b.mean())[::-1]); lag = (int(np.argmax(k)) - (len(b) - 1)) * 48; y = np.roll(y, lag, 0); print(mode, 'lag', lag)
    s = y / (loud(y) * 6); warm = np.tanh(s * 3) / 3 * loud(y) * 6; warm = bp(warm, 70, 5000); y = y * (1 - drive * .5) + warm * drive      # gentle tube warmth
    e = np.sqrt(_uf((y.mean(1) ** 2), 960)) + 1e-6; th = loud(y) * .35; c = np.minimum(1, (th / e) ** .7)[:, None]; y = y + para * y * c / .5 * .5                        # quiet word ends come forward
    y *= loud(pad) / loud(y); wet = fftconvolve(y, ir(.45, .012, 180, 5200, 3), axes=0)[:len(y)] * 10 ** (room / 20) + fftconvolve(y, ir(1.9, .035, 220, 3400, 5), axes=0)[:len(y)] * 10 ** (tail / 20)
    g = 10 ** (0 / 20); y = y + wet * g; y = y[pre:pre + len(x)]
    for a, b in keep:
        i, j, f = int(a * SR), int(b * SR), 960; w = np.zeros(len(x)); w[max(0, i):j] = 1; w = _uf(w, f)[:, None]; y = y * (1 - w) + x * w
    return y
if __name__ == '__main__':
    x = sf.read(sys.argv[1], always_2d=True)[0]; t0, t1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, len(x) / SR); keep = [tuple(map(float, q.split('-'))) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else []
    sf.write(sys.argv[2], cine(x[int(t0 * SR):int(t1 * SR)], sys.argv[3], [(a - t0, b - t0) for a, b in keep]), SR, subtype='PCM_24')
