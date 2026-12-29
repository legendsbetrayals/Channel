"""Word times per script line, relative to the line's own cut audio (jump cuts removed) -> words.json {lid: [[t, word], ...]} aligned to the script."""
import json, difflib, numpy as np
import cuts47 as C, zt
V = C.V; cuts = json.load(open(V + 'cuts.json')); out = {}
for lid, x in cuts.items():
    a = C.face if x['src'] == 'face' else C.vo
    b = np.concatenate([a[int(s * C.SR):int(e * C.SR)] for s, e in x['pieces']]); d = len(b) / C.SR
    b = np.r_[np.zeros(C.SR // 2, np.float32), b / np.abs(b).max() * .5, np.zeros(C.SR // 2, np.float32)][::3]
    h = zt.words(b.astype(np.float32), off=-.5); hw = [C.nz(w) for _, w in h]
    sw = x['text'].split(); toks, own = [], []
    for i, w in enumerate(sw):
        for q in C.sw(w) or ['']: toks.append(q); own.append(i)
    t = {}
    for i, j, n in difflib.SequenceMatcher(None, toks, hw).get_matching_blocks():
        for k in range(n): t.setdefault(own[i + k], h[j + k][0])
    t.setdefault(0, 0.05); ks = sorted(t); r = []
    for i, w in enumerate(sw):
        if i in t: v = t[i]
        else:
            p = max(k for k in ks if k < i); q = [k for k in ks if k > i]; e = t[q[0]] if q else d; n = q[0] if q else len(sw); v = t[p] + (e - t[p]) * (i - p) / (n - p)
        r.append([round(max(0, min(d, v)), 2), w])
    out[lid] = r
json.dump(out, open(V + 'words.json', 'w'), indent=0)
for l in sorted(out): print(l, ' '.join(f'{w}@{t}' for t, w in out[l]))
