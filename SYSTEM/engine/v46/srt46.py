"""captions.srt from the real timeline: exact script words, max 2 rows of 42 letters, timed with the heard word times"""
import json, sys
V = '/home/claude/v46/'; T = json.load(open(V + 'timeline.json'))['lines']; C = json.load(open(V + 'cuts.json')); W = json.load(open(V + 'words.json'))
Q = {'L031': '"A shit who has set himself up with some little factories and brothels in Japan."', 'L041': '"The possibility of launching an attack, which existed until recently, has disappeared."', 'L059': '"The man called Richard Sorge is unknown to us."'}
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
open(sys.argv[1], 'w').write('\n'.join(f'{n}\n{f(a)} --> {f(b)}\n{s}\n' for n, (a, b, s) in enumerate(out, 1))); print(len(out), 'captions, shortest %.2f s, last end %.1f' % (min(b - a for a, b, _ in out), out[-1][1]))
