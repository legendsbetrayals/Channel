"""Word times of every line (words.json), relative to the line's own clean file; also re-hears each line and prints how well it matches the script."""
import json, re, difflib, sys, numpy as np, zt
V = '/home/claude/v51/'; cuts = json.load(open(V + 'cuts.json')); fc = cuts.pop('face'); [x.update(src='face') for x in fc.values()]; cuts.update(fc); nz = lambda w: re.sub("[^a-z0-9]", '', w.lower()); out = {}; bad = []
NUM = {'1985': 'nineteen eighty five', '1941': 'nineteen forty one', '1944': 'nineteen forty four', '22nd': 'twenty second', '1962': 'nineteen sixty two', '1963': 'nineteen sixty three', '1780': 'seventeen eighty', '1998': 'nineteen ninety eight', '2001': 'two thousand and one', '1945': 'nineteen forty five', 'mi5': 'm i five', 'mi6': 'm i six', 'kgb': 'k g b', 'fbi': 'f b i', 'cia': 'c i a'}
def toks(w):
    r = []
    for q in re.split(r'[\s\-]+', w):
        k = nz(q); s = k[-1:] == 's' and k[:-1] in NUM; r += (NUM[k[:-1]].split() if s else NUM[k].split() if k in NUM else [k])
    return [x for x in r if x]
def path(l, x): return V + (f'face-audio-clean/{l}.wav' if 'face' in x.get('src','') else f'voice/{l}.wav')
if __name__ == '__main__':
    for lid, x in cuts.items():
        if 'text' not in x: continue
        a = zt.load(path(lid, x)); d = len(a) / 16000; b = np.r_[np.zeros(8000, np.float32), a / np.abs(a).max() * .5, np.zeros(8000, np.float32)]
        h = [(t, q) for t, w in zt.words(b, off=-.5) for q in toks(w)]; hw = [q for _, q in h]; sw = x['text'].split(); T, own = [], []
        for i, w in enumerate(sw):
            for q in toks(w) or ['']: T.append(q); own.append(i)
        r = difflib.SequenceMatcher(None, ''.join(T), ''.join(hw)).ratio(); t = {}
        for i, j, n in difflib.SequenceMatcher(None, T, hw).get_matching_blocks():
            for k in range(n): t.setdefault(own[i + k], h[j + k][0])
        t.setdefault(0, 0.05); ks = sorted(t); o = []
        for i, w in enumerate(sw):
            if i in t: v = t[i]
            else: p = max(k for k in ks if k < i); q = [k for k in ks if k > i]; e = t[q[0]] if q else d; n = q[0] if q else len(sw); v = t[p] + (e - t[p]) * (i - p) / (n - p)
            o.append([round(max(0, min(d, v)), 2), w])
        out[lid] = o
        if r < .93: bad.append((lid, round(r, 2), x['text'], ' '.join(hw)))
    json.dump(out, open(V + 'words.json', 'w'), indent=0); print(len(out)); [print(*b, sep='\n  ') for b in bad]
