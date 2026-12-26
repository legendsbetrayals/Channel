"""Video 46 v4: exact word cuts. Every script line -> pieces (src, s, e) from the FINAL full take only.
Edges come from the waveform (38 dB under the line's peak), pauses inside a line are jump-cut (R17), then every piece is
transcribed on its own by a second ASR and its first/last words are compared with the script (R01)."""
import json, re, sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v48/code'); import zt
V = '/home/claude/v48/'; SR = 48000
PRE, POST = 0.05, 0.10            # air kept outside the first / last word
KEEP = 0.09                       # air kept each side of a removed pause
SCRIPT = {}
for m in re.finditer(r'^(L\d{3}) ?(FACE)? \| (.+)$', open('/home/claude/Channel/videos/48-oleg-penkovsky/script-master.md').read(), re.M):
    t = re.sub(r'\[[^\]]*\]|LENS.*$|DOT \d.*$|PAYOFF.*$', '', m[3]).strip(); SCRIPT[m[1]] = (m[2] or ('VOICE' if t.startswith('VOICE') else 'VO'), t)
FACE = {'L001': (3.1, 9.4), 'L008': (9.7, 18.8), 'L014': (19.0, 22.9), 'L021': (23.3, 28.2), 'L031': (29.0, 35.5), 'L036': (35.8, 43.4), 'L039': (44.0, 47.1), 'L047': (47.4, 52.6),
        'L048': (53.4, 58.6), 'L056': (65.0, 69.2), 'L065': (69.9, 78.5), 'L066': (79.0, 86.0), 'L067': (86.1, 88.02), 'L069': (89.8, 95.9)}
VOR = '''L002 0.0 6.7;L003 6.8 13.5;L004 13.5 17.7;L005 17.7 23.9;L006 23.9 27.1;L007 27.2 35.45;L009 35.45 38.97;L010 38.97 47.1;L011 47.2 56.25;L012 56.25 63.5;L013 63.5 69.1;L015 69.2 75.1;L016 75.2 81.93;L017 81.93 88.6;L018 88.7 96.5;L019 96.6 104.1;L020 104.2 108.07;L022 108.07 111.7;L023 111.7 121.15;L024 121.15 124.5;L025 124.6 129.6;L026 129.6 133.7;L027 133.8 144.7;L028 144.8 152.15;L029 152.15 158.98;L030 158.98 165.88;L032 165.88 171.7;L033 171.8 177.95;L034 178.0 186.45;L035 186.45 195.3;L037 195.3 201.1;L038 201.2 207.35;L040 207.4 214.2;L041 216.5 222.27;L042 222.27 226.57;L043 226.57 233.8;L044 233.9 243.28;L045 243.28 251.45;L046 251.5 257.2;L049 257.7 261.95;L050 262.0 264.3;L051 264.3 266.47;L052 266.47 269.6;L053 269.6 278.25;L054 278.25 282.8;L055 282.8 289.8;L057 289.9 295.17;L058 295.17 306.0;L059 306.05 310.0;L060 310.0 314.1;L061 314.1 317.5;L062 317.5 328.8;L063 328.9 335.2;L064 335.2 347.98;L068 347.98 359.52'''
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
NUM = {'1962':'nineteen sixty two','1960':'nineteen sixty','1961':'nineteen sixty one','1963':'nineteen sixty three','22nd':'twenty second','14th':'fourteenth','2nd':'second','16th':'sixteenth','u2':'u two','mi6':'m i six','mi6s':'m i six is'}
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
