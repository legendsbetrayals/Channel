"""Character voices: free local AI voice (Kokoro, Apache 2.0) reading the character's own sourced words. Generic voices, not imitations. Writes voices/<name>.wav + words into words.json"""
import json, sys, numpy as np, soundfile as sf, sherpa_onnx as so
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
V = '/home/claude/v50/'; D = '/home/claude/models/tts/kokoro-multi-lang-v1_0/'; SR = 48000
t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=D + 'model.onnx', voices=D + 'voices.bin', tokens=D + 'tokens.txt', data_dir=D + 'espeak-ng-data', dict_dir=D + 'dict', lexicon=D + 'lexicon-gb-en.txt,' + D + 'lexicon-zh.txt'), num_threads=3)))
def room(x, sec, wet, lp):
    """the voice stands in a real room: early reflections and a short dark tail"""
    r = np.random.RandomState(3); n = int(sec * SR); h = r.randn(n, 2) * np.exp(-np.arange(n) / (sec * SR / 6))[:, None]; h[:int(.012 * SR)] = 0; h = sosfilt(butter(2, [180, lp], 'band', fs=SR, output='sos'), h, axis=0); h /= np.sqrt((h ** 2).sum(0)); y = np.stack([fftconvolve(x, h[:, i]) for i in (0, 1)], 1); d = np.pad(x, (0, len(y) - len(x)))[:, None]; return d + wet * y
def make(name, line, parts, sid, speed, gaps, wet, lp, sec):
    o, w, at = [], [], 0.
    for i, s in enumerate(parts):
        a = np.array(t.generate(s, sid=sid, speed=speed).samples, np.float32); q = np.where(np.abs(a) > .012)[0]; a = a[max(0, q[0] - 500):q[-1] + 1500]; a[:200] *= np.linspace(0, 1, 200); a[-900:] *= np.linspace(1, 0, 900); d = len(a) / 24000; ws = s.split(); L = [len(x) + 1.5 for x in ws]; c = np.cumsum([0] + L) / sum(L) * d
        w += [[round(at + c[k], 2), x] for k, x in enumerate(ws)]; o.append(a); at += d
        if i < len(gaps): o.append(np.zeros(int(gaps[i] * 24000), np.float32)); at += gaps[i]
    x = resample_poly(np.concatenate(o), 2, 1); x = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), x); lo = sosfilt(butter(1, 210, 'low', fs=SR, output='sos'), x); x = x + .35 * lo; hi = sosfilt(butter(1, 7000, 'low', fs=SR, output='sos'), x); x = .35 * x + .65 * hi; x = np.tanh(x / np.abs(x).max() * 1.4) * .6; y = room(x, sec, wet, lp); y = y[:int((at + .10) * SR)]; f = int(.10 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(V + f'voices/{name}.wav', y / np.abs(y).max() * .7, SR, subtype='PCM_24'); W = json.load(open(V + 'words.json')); W[line] = w; json.dump(W, open(V + 'words.json', 'w')); print(name, round(at, 2), w)
make('genia', 'L058.3', ['In Russia, we know how to suffer.', "We don't betray our friends."], 21, .80, [.60], .20, 4200, .9)
make('fuchs', 'L043.5', ['What I consider to be the worst I have done,', 'namely to give information', 'about the principle of the design, of the plutonium bomb.'], 25, .98, [.45, .12], .30, 3600, 1.3)
