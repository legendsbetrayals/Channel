"""Version 2: cuts single lines in two at a real silence, so a pause (or a character's own voice) can stand there. The narration itself is not changed."""
import json
V = '/home/claude/v50/'; C = json.load(open(V + 'vx/cuts_v1.json')); W = json.load(open(V + 'vx/words_v1.json'))
def split(l, parts):
    """parts: (new id, first word index, end word index, piece start, piece end) ; None text parts are left out"""
    c, w = C.pop(l), W.pop(l); tx = c['text'].split(); s0 = c['pieces'][0][0]
    for n, i, j, a, b in parts: C[n] = dict(id=n, src=c['src'], text=' '.join(tx[i:j]).strip(), pieces=[[a, b]]); W[n] = [[round(max(0, t + s0 - a), 3), x] for t, x in w[i:j]]
split('L007', [('L007', 0, 13, 29.48, 34.56), ('L007.5', 13, 15, 34.66, 36.13)])
split('L026', [('L026', 0, 6, 39.145, 41.885), ('L026.5', 6, 14, 41.895, 45.295)])
split('L041', [('L041', 0, 3, 232.495, 233.925), ('L041.3', 3, 14, 233.925, 238.51), ('L041.6', 14, 15, 238.62, 239.805)])
split('L044', [('L044', 0, 7, 61.605, 64.135), ('L044.5', 7, 11, 64.145, 66.455)])
split('L052', [('L052', 0, 18, 285.67, 292.55), ('L052.5', 18, 27, 292.80, 296.36)])
split('L058', [('L058', 0, 5, 312.88, 315.18), ('L058.6', 10, 22, 317.36, 322.52)])
C['L058']['text'] = 'A friend remembered her saying:'
W['L041.3'][5:] = [[1.80, 'he'], [2.04, 'asked'], [2.55, 'to'], [2.75, 'meet'], [3.2, 'Skardon'], [3.9, 'again,'], [4.32, 'and']]; W['L041.6'] = [[.05, 'confessed.']]
# the characters' own words (AI voices, voices/*.wav made by chars50.py): time inside the voice file is filled in there
key = lambda k: float(k[1:]); json.dump(dict(sorted(C.items(), key=lambda q: key(q[0]))), open(V + 'cuts.json', 'w')); json.dump(W, open(V + 'words.json', 'w'))
for l in ('L007', 'L007.5', 'L026', 'L026.5', 'L041', 'L041.3', 'L041.6', 'L044', 'L044.5', 'L052', 'L052.5', 'L058', 'L058.6'): print(l, C[l]['text'], C[l]['pieces'], W[l][-1])
