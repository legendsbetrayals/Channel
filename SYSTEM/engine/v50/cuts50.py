"""Video 46 v4: exact word cuts. Every script line -> pieces (src, s, e) from the FINAL full take only.
Edges come from the waveform (38 dB under the line's peak), pauses inside a line are jump-cut (R17), then every piece is
transcribed on its own by a second ASR and its first/last words are compared with the script (R01)."""
import json, re, sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v50/code'); import zt
V = '/home/claude/v50/'; SR = 48000
PRE, POST = 0.05, 0.10            # air kept outside the first / last word
KEEP = 0.09                       # air kept each side of a removed pause
SCRIPT = {}
for m in re.finditer(r'^(L\d{3}) ?(FACE)? \| (.+)$', open('/home/claude/Channel/videos/50-klaus-fuchs/script-master.md').read(), re.M):
    t = re.sub(r'\[[^\]]*\]|LENS.*$|\[S.*$|\(as rumour\)|DOT \d.*$|PAYOFF.*$', '', m[3]).strip(); SCRIPT[m[1]] = (m[2] or ('VOICE' if t.startswith('VOICE') else 'VO'), t)
FACE = {'L001': (3.2, 8.02), 'L008': (15.9, 25.6), 'L014': (26.3, 30.6), 'L020': (32.2, 38.1), 'L026': (38.7, 45.5), 'L037': (45.9, 53.0), 'L042': (53.2, 59.8), 'L044': (61.0, 66.8), 'L048': (67.3, 73.7), 'L051': (74.2, 80.7), 'L059': (81.0, 85.0), 'L060': (85.2, 90.5), 'L061': (90.5, 92.42), 'L063': (93.4, 100.4)}
VOR = '''L002 0.0 7.16;L003 7.16 10.54;L004 10.54 15.63;L005 15.63 21.36;L006 21.36 29.25;L007 29.25 36.2;L009 36.2 42.76;L010 42.76 49.45;L011 49.45 56.91;L012 56.91 65.11;L013 65.11 73.6;L015 73.6 80.36;L016 80.36 88.66;L017 88.66 95.06;L018 95.06 101.1;L019 101.1 107.17;L021 107.17 116.06;L022 116.06 123.44;L023 123.44 130.24;L024 130.24 137.09;L025 137.09 145.81;L027 145.81 155.06;L028 155.06 159.79;L029 159.79 165.22;L030 165.22 169.53;L031 169.53 178.6;L032 178.6 185.1;L033 185.1 192.72;L034 192.72 198.75;L035 198.75 203.53;L036 203.53 209.59;L038 209.59 219.28;L039 219.28 225.62;L040 225.62 232.17;L041 232.17 239.84;L043 239.84 248.2;L045 248.2 254.63;L046 254.63 262.2;L047 262.2 271.2;L049 271.2 278.32;L050 278.32 285.64;L052 285.64 296.37;L053 296.37 298.4;L054 298.4 300.54;L055 300.54 303.6;L056 303.6 307.19;L057 307.19 312.86;L058 312.86 322.89;L062 322.89 332.12'''
VO = {a: (float(b), float(c)) for a, b, c in (x.split() for x in VOR.split(';'))}
face, _ = sf.read(V + 'au/face_full.wav', dtype='float32'); face = face if face.ndim == 1 else face.mean(1)
vo = np.frombuffer(__import__('subprocess').run(['ffmpeg', '-v', 'error', '-i', V + 'src/vo.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def env(a, h=240):                 # 5 ms RMS in dB, smoothed over 15 ms
    n = len(a) // h; e = (a[:n * h].reshape(n, h) ** 2).mean(1); e = np.convolve(e, np.ones(3) / 3, 'same'); return 10 * np.log10(e + 1e-12)
def pieces(a, s, e, gap):
    i = int(s * SR); d = env(a[i:int(e * SR)]); th = np.percentile(d, 99.5) - 38; on = np.where(d > th)[0]; seg = []
    for k in on:
        if seg and k - seg[-1][1] <= gap / .005: seg[-1][1] = k
        else: seg.append([k, k])
    seg = [q for q in seg if q[1] - q[0] >= 7]       # drop clicks < 35 ms
    # soft consonants: walk outwards while clearly above room tone, at most 60 ms
    floor = np.percentile(d, 5) + 14; out = []
    for q0, q1 in seg:
        k = q0
        while k > 0 and q0 - k < 16 and d[k - 1] > floor: k -= 1
        m = q1
        while m < len(d) - 1 and m - q1 < 24 and d[m + 1] > floor: m += 1
        out.append([s + k * .005, s + (m + 1) * .005])
    return out
def run():
    res = {}
    for src, D, a, gap in (('face', FACE, face, .32), ('vo', VO, vo, .45)):
        for lid, (s, e) in D.items():
            q = pieces(a, s, e, gap); p = []
            for i, (x, y) in enumerate(q):
                p.append([round(max(s, x - (PRE if i == 0 else KEEP)), 3), round(min(e, y + (POST if i == len(q) - 1 else KEEP)), 3)])
            res[lid] = dict(id=lid, src=src, text=SCRIPT[lid][1], pieces=p)
    return tight(res)
def tight(res):
    """no breath or waiting left at the ends: at most 0.20 s before the first clear sound, 0.28 s after the last on camera"""
    for x in res.values():
        a = face if x['src'] == 'face' else vo; P = x['pieces']
        for i, p in enumerate(P):
            q = a[int(p[0] * SR):int(p[1] * SR)]; n = len(q) // 960; e = np.sqrt((q[:n * 960].reshape(n, 960) ** 2).mean(1)); on = np.where(e > np.percentile(e, 90) * 10 ** (-26 / 20))[0] * .02
            if on[0] > .17: p[0] = round(float(p[0] + on[0] - .15), 3)
            if n * .02 - on[-1] > .30: p[1] = round(float(p[1] - (n * .02 - on[-1]) + .26), 3)
    return res
NUM = {'1933': 'nineteen thirty three', '1941': 'nineteen forty one', '1942': 'nineteen forty two', '1944': 'nineteen forty four', '1945': 'nineteen forty five', '1949': 'nineteen forty nine', '1950': 'nineteen fifty', '1953': 'nineteen fifty three', '29th': 'twenty ninth', '27th': 'twenty seventh', '1st': 'first', 'mi5': 'm i five'}
nz = lambda s: re.sub('[^a-z]', '', s.lower())
def sw(t):
    o = []
    for w in t.replace('-', ' ').split(): o += NUM.get(re.sub('[^0-9a-z]', '', w.lower()), w).split()
    return [nz(w) for w in o if nz(w)]
def check(res):
    bad = 0
    for lid in sorted(res):
        x = res[lid]; a = face if x['src'] == 'face' else vo
        b = np.concatenate([a[int(s * SR):int(e * SR)] for s, e in x['pieces']]); b = b / np.abs(b).max() * .5
        b = np.r_[np.zeros(SR // 2, np.float32), b, np.zeros(SR // 2, np.float32)][::3]
        h = [nz(w) for _, w in zt.words(b.astype(np.float32))]; r = sw(x['text'])
        sim = lambda p, q: difflib.SequenceMatcher(None, p, q).ratio()
        f, l, m = sim(h[0], r[0]), sim(h[-1], r[-1]), difflib.SequenceMatcher(None, ' '.join(r), ' '.join(h)).ratio()
        dur = sum(e - s for s, e in x['pieces']); ok = f > .6 and l > .6 and m > .8 and 'again' not in h; bad += not ok
        print(('ok  ' if ok else 'LOOK'), lid, f'{dur:5.2f}s x{len(x["pieces"])} m{m:.2f}', '' if ok else ' '.join(h) + '  <> ' + ' '.join(r))
    print('lines', len(res), 'to look at', bad, 'total', round(sum(e - s for x in res.values() for s, e in x['pieces']), 1))
if __name__ == '__main__':
    r = run(); json.dump(r, open(V + 'cuts.json', 'w'), indent=0); check(r)
    miss = [k for k in SCRIPT if k not in r and SCRIPT[k][0] != 'VOICE']; print('missing', miss)
