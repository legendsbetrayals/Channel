"""Video 46 v4: exact word cuts. Every script line -> pieces (src, s, e) from the FINAL full take only.
Edges come from the waveform (38 dB under the line's peak), pauses inside a line are jump-cut (R17), then every piece is
transcribed on its own by a second ASR and its first/last words are compared with the script (R01)."""
import json, re, sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v47/code'); import zt
V = '/home/claude/v47/'; SR = 48000
PRE, POST = 0.05, 0.10            # air kept outside the first / last word
KEEP = 0.09                       # air kept each side of a removed pause
SCRIPT = {}
for m in re.finditer(r'^(L\d{3}) ?(FACE)? \| (.+)$', open('/home/claude/Channel/videos/47-joan-of-arc/script-master.md').read(), re.M):
    t = re.sub(r'\[[^\]]*\]|LENS.*$|DOT \d.*$|PAYOFF.*$', '', m[3]).strip(); SCRIPT[m[1]] = (m[2] or ('VOICE' if t.startswith('VOICE') else 'VO'), t)
FACE = {'L001': (3.0, 7.9), 'L009': (9.6, 14.2), 'L019': (14.8, 20.4), 'L024': (21.3, 27.8), 'L029': (29.3, 35.6), 'L040': (37.1, 41.6), 'L050': (42.9, 47.9),
        'L051': (48.4, 54.9), 'L058': (55.7, 60.3), 'L068': (61.9, 68.8), 'L077': (69.9, 75.4), 'L078': (75.45, 77.4), 'L080': (79.8, 84.1), 'L081': (84.3, 91.7)}
VOR = '''L002 0.1 6.5;L003 6.55 13.1;L004 13.12 17.85;L006 17.87 23.95;L007 23.97 29.5;L008 29.5 32.4;L010 32.42 37.4;L011 37.4 43.45;L012 43.46 51.1;L013 51.1 56.05;L014 56.05 60.5;L015 60.5 67.9;L016 67.9 73.35;L017 73.35 81.2;L018 81.2 84.75;L020 84.75 89.9;L021 89.9 94.25;L022 94.25 102;L023 102 106.8;L025 106.8 113.9;L026 113.9 119.75;L027 119.75 123.1;L028 123.1 127.3;L030 127.3 131.4;L031 131.4 137.0;L032 137.0 140.7;L033 140.8 145.2;L034 148.2 153.7;L035 153.7 158.2;L036 158.2 161.6;L037 161.6 163.8;L038 163.8 175.8;L039 175.8 180.12;L041 180.12 185.5;L042 185.6 191.5;L043 191.5 193.03;L044 193.03 198.4;L045 198.5 204.35;L046 204.35 206.4;L047 206.4 213.9;L048 213.9 220.27;L049 220.27 227.1;L052 227.1 232.15;L053 232.15 236.8;L054 236.9 242.9;L055 242.9 252.05;L056 252.05 260.0;L057 260.0 264.4;L059 264.4 269.55;L060 269.55 272.95;L061 272.95 277.6;L063 277.6 283.2;L064 283.2 289.5;L065 289.5 296.6;L066 296.6 299.8;L067 299.8 303.35;L069 303.35 306.3;L070 306.3 311.4;L071 311.4 313.95;L072 313.95 317.0;L073 317.0 319.4;L074 319.4 325.3;L075 325.3 335.3;L076 335.3 340.7;L079 340.7 351.8'''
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
            if on[0] > .29: p[0] = round(float(p[0] + on[0] - .20), 3)
            if x['src'] == 'face' and (p[1] - p[0]) and n * .02 - on[-1] > .33: p[1] = round(float(p[1] - (n * .02 - on[-1]) + .28), 3)
    if 'L058' in res: res['L058']['pieces'][-1][1] = 59.97   # soft tail of 'clothes'
    return res
NUM = {'1431':'fourteen thirty one','1429':'twenty nine','1456':'fifty six','17th':'seventeenth','23rd':'twenty third','30th':'thirtieth'}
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
