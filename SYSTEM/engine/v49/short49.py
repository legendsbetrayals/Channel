"""Launch-day Short (1080x1920) cut from the long video's own parts. short49.py out.mp4 | --test out.jpg"""
import os, sys, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v49/code']
import plan49 as P, core
from plan49 import CT, V, ramp, eout, ease, Reader
W, H, FPS, SR = 1080, 1920, 30, 48000; WH, Y, RED = CT.WH, CT.Y, CT.RED
TL = json.load(open(V + 'timeline.json')); LN = TL['lines']; CUT = json.load(open(V + 'cuts.json')); WD = json.load(open(V + 'words.json'))
UP = V + 'st/up/'; CL = V + 'clips/'
def M(t, n, fx, st=.3): return (t, 'cl', CL + n + '.mp4', (fx, st)) if os.path.exists(CL + n + '.mp4') else (t, 'st', UP + n + '.jpg', fx)
L = lambda l, k=0: LN[l][k]
G = lambda l, k: [s['t0'] for s in TL['segs'] if s['lid'] == l][k]          # start of shot k of a line in the long video
# (story time from, to, [(from, kind, source, extra)])   kind: face | st (still: x focus) | cl (clip: x focus, start) | fit (finished 16:9 frame, crop width)
WL = lambda l, w: L(l) + next(x[0] for x, y in zip(WD[l], CUT[l]['text'].split()) if y.lower().startswith(w))     # when a word of a line is spoken
SEG = [(0., L('L002') - .02, [(0., 'face', 'L001', 0), (G('L001', 1), 'st', UP + 'throne.jpg', .53), (G('L001', 2), 'face', 'L001', 0)]),
       (L('L003') - .06, L('L006') - .08, [M(L('L003') - .06, 'prisoner', .40), (G('L003', 1), 'st', UP + 'peterthrone.jpg', .70), M(L('L004') - .06, 'rider', .50), (G('L004', 1), 'st', UP + 'snuffed.jpg', .72), (G('L005', 0), 'fit', 'c0', 1500)]),
       (L('L006') - .06, L('L007', 1) + .15, [(L('L006') - .06, 'st', UP + 'sign.jpg', .52), (G('L006', 1), 'st', UP + 'catrule.jpg', .5), (G('L006', 2), 'st', UP + 'couple.jpg', .14), (G('L007', 0), 'face', 'L007', 1075), (G('L007', 1), 'st', UP + 'title.jpg', .52)]),
       (L('L036') - .06, L('L038', 1) + .15, [M(L('L036') - .06, 'letters3', .72), (G('L036', 1), 'st', UP + 'confess.jpg', .5), M(G('L037', 0), 'dinner', .45), M(G('L037', 1), 'fight', .53), M(G('L037', 2), 'pull', .55), (G('L037', 3), 'st', UP + 'overturned.jpg', .55), (G('L038', 0), 'fit', 'c6', 1500)])]
C0 = {f'c{i}': 41. * i for i in range(12)}; END = 2.2; OFF = []; T = 0.
for a, b, _ in SEG: OFF.append(T); T += b - a
DUR = T + END
def captions():
    G = []
    for l, (a, b) in LN.items():
        t = CUT[l]['text'].split() if l in CUT else None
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
CAP = captions(); KEY = {'throne', 'dead', 'eight', 'days', 'emperor', 'prisoner', 'colic', 'wife', 'great', 'husband', 'killed', 'confess', 'third', 'letter', 'fight', 'dinner', 'forgiveness', 'order', 'never', 'guards'}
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
S = Src(); FC = P.Face('L001', SEG[0][1], 0, lambda fr, t: None, []); FC.k = 0; F7 = P.Face('L007', 6., 0, lambda fr, t: None, []); F7.k = 0
yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); VG = cv2.resize(1 - .45 * np.clip(((xx / (W / 8) - .5) ** 2 * 1.3 + (yy / (H / 8) - .45) ** 2 * 1.5) * 1.6, 0, 1), (W, H))[..., None]
def crop(im, fx, z, dy=0.):
    h, w = im.shape[:2]; k = H / h * z; cx = min(max(fx * w, W / 2 / k), w - W / 2 / k); return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - h / 2 * k + dy]]), (W, H), flags=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def picture(i, t):
    """t = story time"""
    a, b, sh = SEG[i]; j = max(k for k, q in enumerate(sh) if t >= q[0] - 1e-4); q = sh[j]; e = sh[j + 1][0] if j + 1 < len(sh) else b; u = (t - q[0]) / (e - q[0]); z = 1.02 + .10 * u if (i + j) % 2 == 0 else 1.13 - .10 * u
    if q[1] == 'face':
        fr, x = (FC.frame(t), 1010) if q[2] == 'L001' else (F7.frame(t - q[0]), q[3]); k = 1.78; return cv2.warpAffine(np.clip(fr, 0, 255), np.float32([[k, 0, W / 2 - x * k], [0, k, H - 1080 * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if q[1] == 'st': return crop(S.still(q[2]), q[3], z)
    if q[1] == 'cl': return crop(S.vid(q[2], q[2], q[3][1], t - q[0]), q[3][0], 1.02 + .05 * u)
    f = S.vid((q[2], q[0]), V + f'rd/{q[2]}.mp4', q[0] - C0[q[2]] + .02, t - q[0]); bg = cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4)), (0, 0), 14); bg = cv2.resize(bg, (W, H)).astype(np.float32) * .45; w = q[3]; x0 = (1920 - w) // 2; g = cv2.resize(f[:, x0:x0 + w], (W, int(1080 * W / w)), interpolation=cv2.INTER_AREA); y0 = 560 - g.shape[0] // 2 + 120; bg[y0:y0 + g.shape[0]] = g; return bg
CLAP = next(e['t'] for e in TL['events'] if e['kind'] == 'clap')
def frame(t):
    if t >= T:                                                                       # end card
        u = t - T; fr = crop(S.still(UP + 'title.jpg'), .52, 1.12) * .16
        for s, y, k, c, sz in (('FULL STORY', 860, 'inter', WH, 128), ('on the channel', 1000, 'key', Y, 118)): im, p, bs, ad = CT.word(s, k, sz, c); CT.over(fr, im, W / 2 - ad / 2 - p, y - bs + (1 - eout(u / .3)) * 30, eout((u - (y > 900) * .15) / .3))
        return fr
    i = max(k for k, o in enumerate(OFF) if t >= o - 1e-6); s = SEG[i][0] + t - OFF[i]; fr = picture(i, s) * VG; k = i
    c = s - CLAP
    if i == 0 and 0 <= c < .1: fr = fr * (.35 + 6 * c) + 225 * (.65 - 6 * c)
    nt, ny = next(((t - q, y) for q, e, y in ((G('L001', 1), G('L001', 2), 420),) if q <= t < e), (None, 0))                       # her name, big, on her first two pictures
    if nt is not None: im, p, bs, ad = CT.word('CATHERINE II', 'inter', 100, Y); u = eout(nt / .15); fr[:420] *= np.linspace(.45, 1, 420, dtype=np.float32)[:, None, None]; CT.over(fr, im, W / 2 - ad / 2 - p, ny - bs + (1 - u) * 24, u)
    g = next((q for q in CAP if q[0] - .02 <= t < q[1]), None)
    if g:
        ws = [(w.upper(), Y if ''.join(ch for ch in w.lower() if ch.isalnum()) in KEY else WH) for w in g[2]]; sz = 112
        meas = lambda z: sum(CT.word(w, 'inter', z, c)[3] for w, c in ws) + z * .26 * (len(ws) - 1)
        while meas(sz) > 830: sz -= 6
        x = W / 2 - 20 - meas(sz) / 2; u = eout((t - g[0]) / .12); y = 1240
        m = np.zeros((H // 8, W // 8), np.float32); cv2.rectangle(m, (int(x) // 8 - 4, (y - sz) // 8), (int(x + meas(sz)) // 8 + 4, (y + 30) // 8), 1, -1); fr *= 1 - .5 * cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None]
        for w, c in ws: im, p, bs, ad = CT.word(w, 'inter', sz, c); CT.over(fr, im, x - p, y - bs + (1 - u) * 22, u); x += ad + sz * .26
    return fr
def audio(out):
    """phone-first mix (creator's rule, 23 Dec 2026): the voice is always clearly on top. Voice evened out and lifted; music 20 dB and effects 16 dB under every spoken word; the bed only comes up where nobody speaks."""
    n = int(DUR * SR); a, f = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32); k = int(.03 * SR); hop = 2400; db = lambda x: 10 ** (x / 20)
    for stem, dst in (('voice', a), ('fx', f)):
        vf, _ = sf.read(V + f'au/stem_{stem}.wav', dtype='float32')
        for (s0, s1, _), o in zip(SEG, OFF): q = vf[int(s0 * SR):int(s1 * SR)].copy(); q[:k] *= np.linspace(0, 1, k)[:, None]; q[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(o * SR); dst[i:i + len(q)] += q[:n - i]
    c = int(CLAP * SR); sf.write('/tmp/sv.wav', a, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/sv.wav', '-af', 'highpass=f=85,equalizer=f=3000:t=q:w=1:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=1', '-c:a', 'pcm_f32le', '/tmp/svc.wav']); a, _ = sf.read('/tmp/svc.wav', dtype='float32'); a = np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]
    lv = lambda x: np.sqrt((x[:n // hop * hop] ** 2).mean(1).reshape(-1, hop).mean(1)); Lv = lv(a); ref = np.percentile(Lv, 80); talk = Lv > ref * db(-20); sp = np.maximum.reduce([np.roll(talk, q) for q in range(-3, 6)]).astype(np.float32); T = np.arange(n) / hop - .5; up = lambda x: np.interp(T, np.arange(len(x)), x)[:, None].astype(np.float32)
    import make49 as M; m = M.load(M.MUSIC[1][1]); s = M.pick(m, DUR + .5, []); m = m[int(s * SR):int(s * SR) + n].copy(); m *= ref / np.sqrt((m ** 2).mean()); g = np.where(sp > .5, db(-20), db(-11)); g[int((DUR - END) * SR) // hop:] = db(-2); g[c // hop:int(OFF[1] * SR) // hop] = 0; m *= up(np.convolve(g, np.ones(5) / 5, 'same')); m[-SR:] *= np.linspace(1, 0, SR)[:, None]
    f *= up(np.convolve(np.where(sp > .5, db(-3), db(-1)), np.ones(3) / 3, 'same')); near = lambda x: np.maximum.reduce([np.roll(x, q) for q in (-1, 0, 1)])
    for b, d in ((m, -20), (f, -16)): r = np.where(talk, np.minimum(1, np.maximum(Lv, ref * .35) * db(d) / (near(lv(b)) + 1e-7)), 1); b *= up(np.minimum.reduce([np.roll(r, q) for q in (-2, -1, 0, 1, 2)]))
    w = Lv > ref * db(-12); r = 20 * np.log10(Lv[w] / (lv(m + f)[w] + 1e-7)); print(f'voice over music + effects on words: median {np.median(r):.1f} dB, 5th percentile {np.percentile(r, 5):.1f} dB, lowest {r.min():.1f} dB'); assert np.percentile(r, 5) >= 12
    sf.write('/tmp/s.wav', a + m + f, SR, subtype='FLOAT')
    o = subprocess.run(['ffmpeg', '-i', '/tmp/s.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rfind('I:') + 2:].split()[0]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/s.wav', '-af', f'volume={-12.6 - I}dB,aresample=192000,alimiter=limit=0.74:level=false:attack=1.5:release=60,aresample=48000', out])
if __name__ == '__main__':
    print('length', round(DUR, 1), 'captions', len(CAP)); fin = lambda t: np.clip(core.grade(frame(t)) if False else frame(t), 0, 255).astype(np.uint8)
    if sys.argv[1] == '--test':
        ts = np.linspace(.5, DUR - .5, 20); I = [cv2.resize(fin(t), (270, 480), interpolation=3) for t in ts]; cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + 7]) if len(I[i:i + 7]) == 7 else np.hstack(I[i:i + 7] + [I[0] * 0] * (7 - len(I[i:i + 7]))) for i in range(0, 20, 7)]))
    else:
        audio('/tmp/short.wav'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', '/tmp/short.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-cutoff', '18000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): p.stdin.write(fin(i / FPS).tobytes())
        p.stdin.close(); p.wait()
