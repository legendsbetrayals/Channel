"""Launch-day Short (1080x1920) cut from the long video's own parts. short54.py out.mp4 | --test out.jpg"""
import os, sys, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v54/code']
import plan54 as P, core
from plan54 import CT, V, ramp, eout, ease, Reader
W, H, FPS, SR = 1080, 1920, 30, 48000; WH, Y, RED = CT.WH, CT.Y, CT.RED
TL = json.load(open(V + 'timeline.json')); LN = TL['lines']; CUT = json.load(open(V + 'cuts.json')); WD = P.WT
UP = V + 'st/up/'; CL = V + 'clips/'
def M(t, n, fx, st=.3): return (t, 'cl', CL + n + '.mp4', (fx, st)) if os.path.exists(CL + n + '.mp4') else (t, 'st', UP + n + '.jpg', fx)
L = lambda l, k=0: LN[l][k]
G = lambda l, k: [s['t0'] for s in TL['segs'] if s['lid'] == l][k]          # start of shot k of a line in the long video
# (story time from, to, [(from, kind, source, extra)])   kind: face | st (still: x focus) | cl (clip: x focus, start) | fit (finished 16:9 frame, crop width)
WL = lambda l, w: L(l) + next(x[0] for x, y in zip(WD[l], P.TXT[l].split()) if y.lower().startswith(w))     # when a word of a line is spoken
CLAP = next(e['t'] for e in TL['events'] if e['kind'] == 'clap'); JP = P.V + 'st/up/'
def WLn(l, w, n=1): return L(l) + [x[0] for x, y in zip(WD[l], P.TXT[l].split()) if y.lower().startswith(w)][n - 1]
SO = WLn('L006', 'so', 1); ONE = L('L066'); ONE1 = WLn('L066', 'around') - .06; TWO = L('L070')
ST = lambda t, n, fx: (t, 'st', UP + P.stand(n) + '.jpg', fx)
SEG = [(0., L('L002') - .10, [(0., 'face', 'L001', 0), M(G('L001', 1), 'door_burst', .5, .05)]),
       (L('L004') - .05, L('L004', 1) + .14, [ST(L('L004') - .05, 'hand_edge', .40), ST(WLn('L004', 'there') - .05, 'hand_edge', .62)]),
       (L('L005') - .05, L('L005', 1) + .15, [M(L('L005') - .05, 'veil_bride', .52, .05), ST(G('L005', 1), 'veil_close', .5)]),
       (ONE - .05, ONE1, [ST(ONE - .05, 't_veil', .5)]),
       (L('L067') - .10, L('L067', 1) + .12, [ST(L('L067') - .10, 'chron_desk', .66), M(G('L067', 1), 'veil_knife', .45, .05), ST(G('L067', 2), 'blade_macro', .5)]),
       (TWO - .05, L('L070', 1) + .12, [ST(TWO - .05, 'const_night', .5), ST(WLn('L070', 'they', 1) - .05, 'jewel_hand', .5), ST(WLn('L070', 'they', 2) - .05, 'gold_heap', .4), ST(WLn('L070', 'and') - .05, 't_bag', .5)]),
       (L('L074') - .05, L('L074', 1) + .10, [ST(L('L074') - .05, 'bed_alone', .5)]),
       (SO - .06, L('L006', 1) + .15, [(SO - .06, 'face', 'L006', 0)])]
C0 = {f'c{i}': 41. * i for i in range(25)}; END = 1.7; OFF = []; T = 0.
for a, b, _ in SEG: OFF.append(T); T += b - a
DUR = T + END
def captions():
    G = []
    for l, (a, b) in LN.items():
        t = P.TXT[l].split() if l in P.TXT else None
        if not t: continue
        h = WD.get(l, []); tm = [a + x[0] for x in h] if len(h) == len(t) else [a + (b - a) * i / len(t) for i in range(len(t))]
        for (s0, s1, _), o in zip(SEG, OFF):
            I = [q for q in range(len(t)) if s0 - .02 <= tm[q] < s1 - .08]
            if not I: continue
            i, n = I[0], I[-1] + 1
            while i < n:
                j = i + 1
                while j < n and j - i < 3 and len(' '.join(t[i:j + 1])) <= 17 and t[j - 1][-1] not in '.,:?': j += 1
                G.append([tm[i] - s0 + o, (min(tm[j], s1) if j < len(t) else b + .12) - s0 + o, t[i:j], l]); i = j
    G.sort(key=lambda g: g[0])
    for x, y in zip(G, G[1:]): x[1] = min(x[1], y[0])
    return G
CAP = captions(); KEY = {'dead', 'crying', 'blood', 'wound', 'bride', 'veil', 'weeping', 'stabbed', 'blade', 'woman', 'constantinople', 'motive', 'gold', 'before', 'three', 'attila', 'who', 'killed'}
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
S = Src(); FX = {'L001': 1085, 'L006': 1085}; FC = {l: P.Face(l, LN[l][1] - LN[l][0] + .3, 0, lambda fr, t: None, []) for l in FX}
for q in FC.values(): q.k = 0
yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); VG = cv2.resize(1 - .45 * np.clip(((xx / (W / 8) - .5) ** 2 * 1.3 + (yy / (H / 8) - .45) ** 2 * 1.5) * 1.6, 0, 1), (W, H))[..., None]
def crop(im, fx, z, dy=0.):
    h, w = im.shape[:2]; k = H / h * z; cx = min(max(fx * w, W / 2 / k), w - W / 2 / k); return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - h / 2 * k + dy]]), (W, H), flags=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def picture(i, t):
    """t = story time"""
    a, b, sh = SEG[i]; j = max(k for k, q in enumerate(sh) if t >= q[0] - 1e-4); q = sh[j]; e = sh[j + 1][0] if j + 1 < len(sh) else b; u = (t - q[0]) / (e - q[0]); z = 1.02 + .10 * u if (i + j) % 2 == 0 else 1.13 - .10 * u
    if q[1] == 'face':
        fr, x = FC[q[2]].frame(max(0, t - L(q[2]))), FX[q[2]]; k = 1.78; return cv2.warpAffine(np.clip(fr, 0, 255), np.float32([[k, 0, W / 2 - x * k], [0, k, H - 1080 * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if q[1] == 'st': return crop(S.still(q[2]), q[3], z)
    if q[1] == 'cl': return crop(S.vid(q[2], q[2], q[3][1], t - q[0]), q[3][0], 1.02 + .05 * u)
    f = S.vid((q[2], q[0]), V + f'rd/{q[2]}.mp4', q[0] - C0[q[2]] + .02, t - q[0]); bg = cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4)), (0, 0), 14); bg = cv2.resize(bg, (W, H)).astype(np.float32) * .45; w = q[3]; x0 = (1920 - w) // 2; g = cv2.resize(f[:, x0:x0 + w], (W, int(1080 * W / w)), interpolation=cv2.INTER_AREA); y0 = 560 - g.shape[0] // 2 + 120; bg[y0:y0 + g.shape[0]] = g; return bg
def frame(t):
    if t >= T:                                                                       # end card
        u = t - T; fr = crop(S.still(UP + P.stand('veil_floor') + '.jpg'), .52, 1.12) * .16
        for s, y, k, c, sz in (('FULL STORY', 860, 'inter', WH, 128), ('on the channel', 1000, 'key', Y, 118)): im, p, bs, ad = CT.word(s, k, sz, c); CT.over(fr, im, W / 2 - ad / 2 - p, y - bs + (1 - eout(u / .3)) * 30, eout((u - (y > 900) * .15) / .3))
        return fr
    i = max(k for k, o in enumerate(OFF) if t >= o - 1e-6); s = SEG[i][0] + t - OFF[i]; fr = picture(i, s) * VG; k = i
    c = s - CLAP
    if i == 0 and 0 <= c < .1: fr = fr * (.35 + 6 * c) + 225 * (.65 - 6 * c)
    nt = s - L('L004') if i == 1 else None                       # who and when, big, on the first story picture
    vo = s - L('L067') if i == 4 else None
    if nt is not None: im, p, bs, ad = CT.word('ATTILA, 453 AD', 'inter', 100, Y); u = eout(nt / .15); fr[:420] *= np.linspace(.45, 1, 420, dtype=np.float32)[:, None, None]; CT.over(fr, im, W / 2 - ad / 2 - p, 420 - bs + (1 - u) * 24, u)
    if vo is not None:
        fr[:420] *= np.linspace(.45, 1, 420, dtype=np.float32)[:, None, None]
        for tx, y, z, c in (('MARCELLINUS WROTE:', 1000, 74, Y), ('6TH CENTURY. AI VOICE', 1062, 40, WH)): im, p, bs, ad = CT.word(tx, 'inter', z, c); CT.over(fr, im, W / 2 - ad / 2 - p, y - bs, eout(vo / .15))
    g = next((q for q in CAP if q[0] - .02 <= t < q[1]), None)
    if g:
        ws = [(w.upper(), Y if ''.join(ch for ch in w.lower() if ch.isalnum()) in KEY else WH) for w in g[2]]; ws = [(w.replace('FAVOUR', 'FAVOR'), c) for w, c in ws]; sz = 112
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
    import make54 as M; m = M.load(M.MUSIC[0][1]); s = M.pick(m, DUR + .5, []); m = m[int(s * SR):int(s * SR) + n].copy(); m *= ref / np.sqrt((m ** 2).mean()); g = np.where(sp > .5, db(-20), db(-11)); g[int((DUR - END) * SR) // hop:] = db(-2); g[c // hop:int(OFF[1] * SR) // hop] = 0; m *= up(np.convolve(g, np.ones(5) / 5, 'same')); m[-SR:] *= np.linspace(1, 0, SR)[:, None]
    f *= up(np.convolve(np.where(sp > .5, db(-3), db(-1)), np.ones(3) / 3, 'same')); near = lambda x: np.maximum.reduce([np.roll(x, q) for q in (-1, 0, 1)])
    for b, d in ((m, -20), (f, -16)): r = np.where(talk, np.minimum(1, np.maximum(Lv, ref * .35) * db(d) / (near(lv(b)) + 1e-7)), 1); b *= up(np.minimum.reduce([np.roll(r, q) for q in (-2, -1, 0, 1, 2)]))
    w = Lv > ref * db(-12); r = 20 * np.log10(Lv[w] / (lv(m + f)[w] + 1e-7)); print(f'voice over music + effects on words: median {np.median(r):.1f} dB, 5th percentile {np.percentile(r, 5):.1f} dB, lowest {r.min():.1f} dB'); assert np.percentile(r, 5) >= 12
    sf.write('/tmp/s.wav', a + m + f, SR, subtype='FLOAT')
    o = subprocess.run(['ffmpeg', '-i', '/tmp/s.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rfind('I:') + 2:].split()[0]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/s.wav', '-af', f'volume={-12.6 - I}dB,aresample=192000,alimiter=limit=0.74:level=false:attack=1.5:release=60,aresample=48000', out])
if __name__ == '__main__':
    fin = lambda t: np.clip(core.grade(frame(t)) if False else frame(t), 0, 255).astype(np.uint8)
    if sys.argv[1] == '--test':
        ts = np.linspace(.5, DUR - .5, 20); I = [cv2.resize(fin(t), (270, 480), interpolation=3) for t in ts]; cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + 7]) if len(I[i:i + 7]) == 7 else np.hstack(I[i:i + 7] + [I[0] * 0] * (7 - len(I[i:i + 7]))) for i in range(0, 20, 7)]))
    else:
        audio('/tmp/short.wav'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', '/tmp/short.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-cutoff', '18000', '-movflags', '+faststart', '-shortest', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): p.stdin.write(fin(i / FPS)[..., ::-1].tobytes())
        p.stdin.close(); p.wait()
