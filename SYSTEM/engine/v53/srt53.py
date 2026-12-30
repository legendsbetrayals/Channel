"""captions.srt from the real timeline: exact script words, max 2 rows of 42 letters, timed with the heard word times"""
import json, sys
sys.path[:0] = ['/home/claude/le2', '/home/claude/v53/code']
V = '/home/claude/v53/'; T = json.load(open(V + 'timeline.json'))['lines']; C = json.load(open(V + 'cuts.json')); W = json.load(open(V + 'words.json'))
import plan53 as P
C = {l: dict(text=x) for l, x in P.TXT.items()}; Q = {}; W = P.WT
WHO = {'L050': 'Kingston', 'L083': 'Mark Smeaton'}
for l in P.VOICE: C[l] = dict(text=f"[{WHO.get(l, 'Anne')}] " + C[l]['text']); W[l] = [W[l][0]] * (2 if l == 'L083' else 1) + W[l]   # the name in front
N0 = 0
f = lambda s: '%02d:%02d:%02d,%03d' % (s // 3600, s % 3600 // 60, s % 60, round(s % 1 * 1000) % 1000); out = []
for l, (a, b) in sorted(((k, v) for k, v in T.items() if k in C or k in Q), key=lambda x: x[1][0]):
    w = (C[l]['text'] if l in C else Q[l]).split(); h = W.get(l, []); t = [a + x[0] for x in h] if len(h) == len(w) else [a + (b - a) * sum(len(q) + 1 for q in w[:i]) / sum(len(q) + 1 for q in w) for i in range(len(w))]
    i = 0
    while i < len(w):
        j = i
        while j < len(w) and len(' '.join(w[i:j + 1])) <= 76 and not (j > i and w[j - 1][-1] in '.?!:' and j - i >= 3): j += 1
        if 0 < len(w) - j < 3 and len(' '.join(w[i:])) <= 84: j = len(w)
        s = ' '.join(w[i:j])
        if len(s) > 42: k = min((abs(len(' '.join(w[i:m])) - len(s) / 2), m) for m in range(i + 1, j))[1]; s = ' '.join(w[i:k]) + '\n' + ' '.join(w[k:j])
        out.append([max(a, t[i]), min(b, t[j]) if j < len(w) else b, s]); i = j
for x, y in zip(out, out[1:]): x[1] = min(max(x[1], x[0] + .8), y[0])
for x in out:                                   # Smeaton's second half is shown in writing only: the captions carry it too
    if 'pray for me,' in x[2]: x[2] = '[Mark Smeaton] Masters, I pray you all\npray for me, [on screen] for I have\ndeserved the death.'; x[1] += 1.2
US = lambda s: s.replace('avour', 'avor').replace('entre', 'enter').replace('umour', 'umor').replace('onour', 'onor')   # US spelling in the captions
open(sys.argv[1], 'w').write(US('\n'.join(f'{n}\n{f(a)} --> {f(b)}\n{s}\n' for n, (a, b, s) in enumerate(out, 1)))); print(len(out), 'captions, shortest %.2f s, last end %.1f' % (min(b - a for a, b, _ in out), out[-1][1]))
