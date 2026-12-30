"""captions.srt from the real timeline: exact script words, max 2 rows of 42 letters, timed with the heard word times"""
import json, sys
V = '/home/claude/v50/'; T = json.load(open(V + 'timeline.json'))['lines']; C = json.load(open(V + 'cuts.json')); W = json.load(open(V + 'words.json'))
z = next((x for x in json.load(open(V + 'timeline.json'))['speech'] if x['id'] == 'TRAILER'), None)
if z: T['TRAILER'] = (z['t'], z['t'] + z['e'] - z['s'])   # the quote only, not the whole trailer
Q = {'L043.5': '[Fuchs] What I consider to be the worst I have done, namely to give information about the principle of the design of the plutonium bomb.', 'L058.3': '[Genia] In Russia we know how to suffer. We don\'t betray our friends.'}   # lines spoken by a character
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
US = lambda s: s.replace('avour', 'avor').replace('entre', 'enter').replace('umour', 'umor').replace('onour', 'onor')   # US spelling in the captions
open(sys.argv[1], 'w').write(US('\n'.join(f'{n}\n{f(a)} --> {f(b)}\n{s}\n' for n, (a, b, s) in enumerate(out, 1)))); print(len(out), 'captions, shortest %.2f s, last end %.1f' % (min(b - a for a, b, _ in out), out[-1][1]))
