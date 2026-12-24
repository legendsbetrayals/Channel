"""Video 46 v4: exact word cuts. Every script line -> pieces (src, s, e) from the FINAL full take only.
Edges come from the waveform (38 dB under the line's peak), pauses inside a line are jump-cut (R17), then every piece is
transcribed on its own by a second ASR and its first/last words are compared with the script (R01)."""
import json, re, sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v46/code'); import zt
V = '/home/claude/v46/'; SR = 48000
PRE, POST = 0.05, 0.10            # air kept outside the first / last word
KEEP = 0.09                       # air kept each side of a removed pause
SCRIPT = {}
for m in re.finditer(r'^(L\d{3}) ?(FACE)? \| (.+)$', open('/home/claude/Channel/videos/46-richard-sorge/script-master.md').read(), re.M):
    t = re.sub(r'\[[^\]]*\]|LENS.*$', '', m[3]).strip(); SCRIPT[m[1]] = (m[2] or ('VOICE' if t.startswith('VOICE') else 'VO'), t)
FACE = {'L001': (3.0, 8.62), 'L008': (18.0, 24.9), 'L016': (25.7, 31.9), 'L021': (34.4, 38.2), 'L032': (39.5, 43.3), 'L046': (50.2, 55.6), 'L049': (56.4, 62.3),
        'L053': (63.7, 70.4), 'L062': (88.3, 93.8), 'L066': (95.0, 98.4), 'L075': (104.3, 112.1), 'L077': (112.45, 114.5), 'L079': (122.3, 127.1), 'L080': (128.8, 134.9)}
VOR = '''L002 0 7;L003 7.1 12.9;L004 12.95 16.6;L005 16.7 20.8;L006 20.85 24.2;L007 25.2 33.3;L009 33.5 37.5;L010 37.55 44.6;L011 44.8 50.7;L012 50.75 56.2;L013 56.25 61.1;L014 61.2 63.85;L015 63.86 68.45;L017 68.46 73.8;L018 73.9 78.0;L019 78.05 85.5;L020 85.6 93.95;L022 94.0 98.85;L023 98.95 105.9;L024 105.92 111.8;L025 111.95 114.2;L026 114.22 121.5;L027 121.6 127.9;L028 128.0 137.0;L029 137.1 139.2;L030 139.3 144.3;L033 144.4 152.0;L034 152.2 154.2;L035 154.3 158.0;L036 158.05 161.5;L037 161.6 166.9;L038 167.0 172.8;L039 172.85 176.8;L040 176.85 182.75;L042 182.8 186.1;L043 186.2 192.8;L044 193.0 203.5;L045 203.7 211.9;L047 212.0 217.9;L048 218.0 224.4;L050 224.5 226.8;L051 226.9 231.8;L052 231.82 235.75;L054 235.78 240.75;L055 240.76 245.5;L056 245.55 249.0;L057 249.05 256.6;L058 258.7 263.0;L060 263.1 269.15;L061 269.2 275.9;L063 275.95 279.45;L064 279.48 283.9;L065 284.0 290.5;L067 290.52 293.3;L068 293.32 299.05;L069 299.06 302.35;L070 302.36 307.9;L071 307.95 310.6;L072 310.65 317.9;L073 317.95 324.0;L074 324.05 330.8;L076 330.9 338.0;L078 338.1 346.4'''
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
    return res
NUM = {'1941':'nineteen forty one one','1944':'nineteen forty four','1933':'nineteen thirty three','1938':'nineteen thirty eight','170':'one seventy','22nd':'twenty second','18th':'eighteenth','7th':'seven seventh'}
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
