"""Video 46 v4: exact word cuts. Every script line -> pieces (src, s, e) from the FINAL full take only.
Edges come from the waveform (38 dB under the line's peak), pauses inside a line are jump-cut (R17), then every piece is
transcribed on its own by a second ASR and its first/last words are compared with the script (R01)."""
import json, re, sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v49/code'); import zt
V = '/home/claude/v49/'; SR = 48000
PRE, POST = 0.05, 0.10            # air kept outside the first / last word
KEEP = 0.09                       # air kept each side of a removed pause
SCRIPT = {}
for m in re.finditer(r'^(L\d{3}) ?(FACE)? \| (.+)$', open('/home/claude/Channel/videos/49-catherine-the-great/script-master.md').read(), re.M):
    t = re.sub(r'\[[^\]]*\]|LENS.*$|\[S.*$|\(as rumour\)|DOT \d.*$|PAYOFF.*$', '', m[3]).strip(); SCRIPT[m[1]] = (m[2] or ('VOICE' if t.startswith('VOICE') else 'VO'), t)
FACE = {'L001': (3.0, 7.75), 'L007': (24.6, 30.9), 'L012': (32.9, 37.1), 'L020': (38.2, 46.2), 'L024': (47.8, 52.9), 'L031': (53.1, 58.8), 'L040': (59.7, 65.4), 'L046': (66.4, 71.4), 'L048': (72.2, 79.4), 'L053': (80.3, 84.2), 'L060': (85.4, 91.5), 'L061': (101.3, 110.8), 'L062': (111.6, 113.45), 'L064': (115.3, 121.6)}
VOR = '''L002 0.00 6.11;L003 6.11 10.89;L004 10.89 15.48;L005 15.48 19.09;L006 19.09 24.91;L008 24.91 35.16;L009 35.16 40.15;L010 40.15 46.05;L011 46.05 52.19;L013 52.19 57.64;L014 57.64 64.10;L015 64.10 71.62;L016 71.62 78.85;L017 78.85 85.76;L018 85.76 93.17;L019 93.17 101.87;L021 101.87 109.77;L022 109.77 116.48;L023 116.48 123.09;L025 123.09 128.70;L026 128.70 133.51;L027 133.51 142.36;L028 142.36 148.62;L029 148.62 156.01;L030 156.01 163.43;L032 163.43 169.55;L033 169.55 176.60;L034 176.60 181.62;L035 181.62 186.41;L036 186.41 190.53;L037 190.53 198.93;L038 198.93 203.85;L039 203.85 216.76;L041 216.76 225.03;L042 225.03 232.71;L043 232.71 237.86;L044 237.86 243.28;L045 243.28 246.39;L047 246.39 254.70;L049 254.70 262.20;L050 262.20 269.05;L051 269.05 274.75;L052 274.75 281.06;L054 281.06 284.52;L055 284.52 288.69;L056 288.69 293.29;L057 293.29 297.11;L058 297.11 302.60;L059 302.60 311.97;L063 311.97 320.92'''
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
NUM = {'1762': 'seventeen sixty two', '1745': 'seventeen forty five', '1761': 'seventeen sixty one', '1774': 'seventeen seventy four', '1775': 'seventeen seventy five', '1796': 'seventeen ninety six', '27th': 'twenty seventh', '6th': 'sixth'}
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
