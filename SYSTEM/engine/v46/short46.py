"""Launch-day Short (1080x1920) cut from the long video's own parts. short46.py out.mp4 | --test out.jpg"""
import sys, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v46/code']
import plan46 as P, core
from plan46 import CT, V, ramp, eout, ease, Reader
W, H, FPS, SR = 1080, 1920, 30, 48000; WH, Y, RED = CT.WH, CT.Y, CT.RED
TL = json.load(open(V + 'timeline_raw.json')); LN = TL['lines']; CUT = json.load(open(V + 'cuts.json')); WD = json.load(open(V + 'words.json'))
UP = V + 'st/up/'; CL = V + 'clips/'
# (story time from, to, [(from, kind, source, extra)])   kind: face | st (still: x focus) | cl (clip: x focus, start) | fit (finished 16:9 frame, crop width)
SEG = [(0., 6.03, [(0., 'face', 'L001', 0), (2.17, 'st', V + 'arch/barb.jpg', .5), (3.9, 'face', 'L001', 0)]),
       (6.03, 22.10, [(6.03, 'cl', CL + 'A_morse.mp4', (.38, .3)), (8.5, 'st', UP + '061.jpg', .56), (11.27, 'st', UP + '025.jpg', .5), (12.8, 'fit', 'c0', 1900), (16.13, 'fit', 'c0', 1640), (18.5, 'st', UP + '078.jpg', .42), (20.4, 'st', UP + '066.jpg', .72)]),
       (312.05, 326.78, [(312.05, 'st', UP + '071.jpg', .84), (316.5, 'st', UP + '038.jpg', .6), (319.13, 'fit', 'c7', 1820), (323.1, 'st', UP + '037.jpg', .42)]),
       (348.15, 352.45, [(348.15, 'st', UP + '026.jpg', .66)]), (361.62, 364.38, [(361.62, 'st', V + 'arch/sorge_r.jpg', .5)])]
C0 = {'c0': 0., 'c7': 287.}; END = 2.2; OFF = []; T = 0.
for a, b, _ in SEG: OFF.append(T); T += b - a
DUR = T + END
def captions():
    G = []
    for l, (a, b) in LN.items():
        t = CUT[l]['text'].split() if l in CUT else 'The man called Richard Sorge is unknown to us.'.split() if l == 'L059' else None
        if not t: continue
        for (s0, s1, _), o in zip(SEG, OFF):
            if s0 - .1 <= a and b <= s1 + .4:
                h = WD.get(l, []); tm = [a + x[0] for x in h] if len(h) == len(t) else [a + (b - a) * i / len(t) for i in range(len(t))]; i = 0
                while i < len(t):
                    j = i + 1
                    while j < len(t) and j - i < 3 and len(' '.join(t[i:j + 1])) <= 17 and t[j - 1][-1] not in '.,:?': j += 1
                    G.append([tm[i] - s0 + o, (tm[j] if j < len(t) else b + .12) - s0 + o, t[i:j], l]); i = j
    G.sort(key=lambda g: g[0])
    for x, y in zip(G, G[1:]): x[1] = min(x[1], y[0])
    return G
CAP = captions(); KEY = {'stalin', 'laughed', 'moscow', 'hitler', 'june', '170', 'sneers', 'three', 'sorge', 'answer', 'unknown', 'hanged', 'hang', 'secret', 'attack', 'us'}
class Src:
    def __init__(s): s.r = {}; s.im = {}; s.last = {}
    def still(s, p):
        if p not in s.im: im = cv2.imread(p); k = max(2200 / im.shape[0], 1250 / im.shape[1]); s.im[p] = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA)
        return s.im[p]
    def vid(s, key, p, t0, t):
        if key not in s.r: s.r[key] = [Reader(p, t0), -1]
        q = s.r[key]; k = int(round(t * FPS))
        while q[1] < k: q[0].next(); q[1] += 1
        return q[0].last
S = Src(); FC = P.Face('L001', 6.03, 0, lambda fr, t: None, []); FC.k = 0
yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); VG = cv2.resize(1 - .45 * np.clip(((xx / (W / 8) - .5) ** 2 * 1.3 + (yy / (H / 8) - .45) ** 2 * 1.5) * 1.6, 0, 1), (W, H))[..., None]
def crop(im, fx, z, dy=0.):
    h, w = im.shape[:2]; k = H / h * z; cx = min(max(fx * w, W / 2 / k), w - W / 2 / k); return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - h / 2 * k + dy]]), (W, H), flags=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def picture(i, t):
    """t = story time"""
    a, b, sh = SEG[i]; j = max(k for k, q in enumerate(sh) if t >= q[0] - 1e-4); q = sh[j]; e = sh[j + 1][0] if j + 1 < len(sh) else b; u = (t - q[0]) / (e - q[0]); z = 1.02 + .10 * u if (i + j) % 2 == 0 else 1.13 - .10 * u
    if q[1] == 'face':
        fr = FC.frame(t); x = 1010; k = 1.78; return cv2.warpAffine(np.clip(fr, 0, 255), np.float32([[k, 0, W / 2 - x * k], [0, k, H - 1080 * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if q[1] == 'st': return crop(S.still(q[2]), q[3], z)
    if q[1] == 'cl': return crop(S.vid(q[2], q[2], q[3][1], t - q[0]), q[3][0], 1.02 + .05 * u)
    f = S.vid((q[2], q[0]), V + f'rd/{q[2]}.mp4', q[0] - C0[q[2]] + .02, t - q[0]); bg = cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4)), (0, 0), 14); bg = cv2.resize(bg, (W, H)).astype(np.float32) * .45; w = q[3]; x0 = (1920 - w) // 2; g = cv2.resize(f[:, x0:x0 + w], (W, int(1080 * W / w)), interpolation=cv2.INTER_AREA); y0 = 560 - g.shape[0] // 2 + 120; bg[y0:y0 + g.shape[0]] = g; return bg
CLAP = next(e['t'] for e in TL['events'] if e['kind'] == 'clap')
def frame(t):
    if t >= T:                                                                       # end card
        u = t - T; fr = crop(S.still(V + 'arch/sorge_r.jpg'), .5, 1.12) * .16
        for s, y, k, c, sz in (('FULL STORY', 860, 'inter', WH, 128), ('on the channel', 1000, 'key', Y, 118)): im, p, bs, ad = CT.word(s, k, sz, c); CT.over(fr, im, W / 2 - ad / 2 - p, y - bs + (1 - eout(u / .3)) * 30, eout((u - (y > 900) * .15) / .3))
        return fr
    i = max(k for k, o in enumerate(OFF) if t >= o - 1e-6); s = SEG[i][0] + t - OFF[i]; fr = picture(i, s) * VG; k = i
    c = s - CLAP
    if i == 0 and 0 <= c < .1: fr = fr * (.35 + 6 * c) + 225 * (.65 - 6 * c)
    g = next((q for q in CAP if q[0] - .02 <= t < q[1]), None)
    if g:
        ws = [(w.upper(), Y if ''.join(ch for ch in w.lower() if ch.isalnum()) in KEY else WH) for w in g[2]]; sz = 112
        meas = lambda z: sum(CT.word(w, 'inter', z, c)[3] for w, c in ws) + z * .26 * (len(ws) - 1)
        while meas(sz) > 830: sz -= 6
        x = W / 2 - 20 - meas(sz) / 2; u = eout((t - g[0]) / .12); y = 1240
        m = np.zeros((H // 8, W // 8), np.float32); cv2.rectangle(m, (int(x) // 8 - 4, (y - sz) // 8), (int(x + meas(sz)) // 8 + 4, (y + 30) // 8), 1, -1); fr *= 1 - .5 * cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None]
        for w, c in ws: im, p, bs, ad = CT.word(w, 'inter', sz, c); CT.over(fr, im, x - p, y - bs + (1 - u) * 22, u); x += ad + sz * .26
    return fr
def lvl(x, hop=2400): n = len(x) // hop; return np.sqrt((x[:n * hop].reshape(n, hop, -1) ** 2).mean((1, 2)) + 1e-12)      # 50 ms RMS
def band(x, lo=300, hi=6000): from scipy.signal import butter, sosfilt; return sosfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)   # what a phone speaker plays
def audio(out):
    """Voice first: every line at one level, dense and clear; effects and music dip under every word (rule SV1, checked by check())."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    n = int(DUR * SR); k = int(.03 * SR); bus = {}
    for name in ('voice', 'fx'):
        src, _ = sf.read(V + f'au/{name}.wav', dtype='float32'); a = np.zeros((n, 2), np.float32)
        for (s0, s1, _), o in zip(SEG, OFF): q = src[int(s0 * SR):int(s1 * SR)].copy(); q[:k] *= np.linspace(0, 1, k)[:, None]; q[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(o * SR); a[i:i + len(q)] += q[:n - i]
        bus[name] = a
    v, fx = bus['voice'], bus['fx']; ci = int(CLAP * SR); sp = np.zeros(n, np.float32); gain = np.ones(n, np.float32)
    for l, (a0, b0) in LN.items():
        for (s0, s1, _), o in zip(SEG, OFF):
            if s0 - .1 <= a0 and b0 <= s1 + .4:
                a, b = int(max(0, a0 - s0 + o) * SR), min(n, int((b0 - s0 + o) * SR)); b = min(b, ci - 2400) if a < ci < b else b; r = lvl(v[a:b]); r = r[r > r.max() * .1]; gain[a:b] = .11 / np.sqrt((r ** 2).mean()); sp[a:b] = 1
    v = v * uniform_filter1d(gain, 960)[:, None]; clap = np.zeros((n, 2), np.float32); clap[ci - 1200:ci + 14400] = v[ci - 1200:ci + 14400]; v = v - clap; clap *= min(1., .75 / max(np.abs(clap).max(), 1e-6))
    f = lambda x, af: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:n].copy()
    v = f(v, 'highpass=f=85,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2'); v = np.pad(v, ((0, n - len(v)), (0, 0)))
    import make46 as M; m = M.load(M.MUSIC[1][1]); s = M.strong(m, DUR + .5); m = m[int(s * SR):int(s * SR) + n].copy(); m *= .16 / np.sqrt((m ** 2).mean()); m[ci:int(OFF[1] * SR)] = 0; m[-SR:] *= np.linspace(1, 0, SR)[:, None]
    wide = uniform_filter1d(maximum_filter1d(sp, int(.36 * SR)), int(.12 * SR)); db = lambda x: 10 ** (x / 20)
    m *= (db(-9.) + (db(-24.) - db(-9.)) * wide)[:, None]; fx = fx * (db(-3.) + (db(-14.) - db(-3.)) * wide)[:, None]
    hop = 2400; vl = np.minimum(lvl(v), lvl(band(v)) * 1.6); N = len(vl); want = db(-17.)                                 # last guard, window by window, full band and phone band
    sw = sp[:N * hop].reshape(N, hop).min(1) > .5; loud = sw & (vl > np.percentile(vl[sw], 85) * db(-14.)); g = np.ones(N, np.float32)
    bed = np.maximum(lvl(m + fx), lvl(band(m + fx)) * np.minimum(lvl(v) / np.maximum(lvl(band(v)), 1e-6), 3)); lim = np.where(loud, np.minimum(1, lvl(v) * want / bed), 1.); g = uniform_filter1d(-maximum_filter1d(-lim, 5), 3); bg = np.interp(np.arange(n), np.arange(N) * hop + hop / 2, g).astype(np.float32)[:, None]
    bed = (m + fx) * bg; x = v + clap + bed; sf.write('/tmp/s.wav', x, SR, subtype='FLOAT'); np.savez('/tmp/short_bus.npz', v=v, b=bed, sp=sp)
    o = subprocess.run(['ffmpeg', '-i', '/tmp/s.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rfind('I:') + 2:].split()[0]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/s.wav', '-af', f'volume={-13.6 - I}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=1.5:release=60,aresample=48000', out]); check()
def check():
    """SV1: in a Short the voice is at least 15 dB over music + effects in 95 % of the word windows and never under 10 dB, on full sound and in the band a phone speaker plays."""
    z = np.load('/tmp/short_bus.npz'); v, b, sp = z['v'], z['b'], z['sp']; ok = True
    for nm, fn in (('full', lambda x: x), ('phone', band)):
        a, c = lvl(fn(v)), lvl(fn(b)); N = len(a); on = sp[:N * 2400].reshape(N, 2400).min(1) > .5; on &= a > np.percentile(a[on], 85) * 10 ** (-12 / 20); d = 20 * np.log10(a[on] / c[on]); p = (d >= 15).mean() * 100; ok &= p >= 95 and d.min() >= 10; print(f'SV1 {nm}: {p:.1f} % over 15 dB, median {np.median(d):.1f}, lowest {d.min():.1f}, {on.sum()} windows')
    print('SV1', 'PASS' if ok else 'FAIL'); return ok
if __name__ == '__main__':
    print('length', round(DUR, 1), 'captions', len(CAP)); fin = lambda t: np.clip(core.grade(frame(t)) if False else frame(t), 0, 255).astype(np.uint8)
    if sys.argv[1] == '--audio': audio(sys.argv[2])
    elif sys.argv[1] == '--test':
        ts = np.linspace(.5, DUR - .5, 20); I = [cv2.resize(fin(t), (270, 480), interpolation=3) for t in ts]; cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + 7]) if len(I[i:i + 7]) == 7 else np.hstack(I[i:i + 7] + [I[0] * 0] * (7 - len(I[i:i + 7]))) for i in range(0, 20, 7)]))
    else:
        audio('/tmp/short.wav'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', '/tmp/short.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): p.stdin.write(fin(i / FPS).tobytes())
        p.stdin.close(); p.wait()
