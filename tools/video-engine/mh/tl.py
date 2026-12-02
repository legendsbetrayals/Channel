import json
# keep ranges on original voice timeline (seconds); ('gap', s) inserts silence
KEEP = [(7.20, 35.62), (40.12, 58.05), (59.95, 61.38), ('gap', 0.57), (61.55, 99.75)]
LEAD = 1.0  # cold-open ambience before first word
segs = []; t = LEAD
for k in KEEP:
    if k[0] == 'gap':
        t += k[1]; continue
    a, b = k; segs.append((a, b, t)); t += b - a
DUR = t + 1.6
def o2t(x):
    for a, b, s in segs:
        if a - 0.05 <= x <= b + 0.05: return s + (x - a)
    return None
words = []
for s in json.load(open('words.json')):
    for w0, w1, w in s['w']:
        if w0 > 100: continue
        a = o2t(w0); b = o2t(w1)
        if a is None or b is None: continue
        words.append((round(a, 3), round(b, 3), w.strip()))
json.dump({'segs': segs, 'dur': DUR, 'words': words}, open('tl.json', 'w'))
print(DUR)
for w in words: print(f"{w[0]:6.2f} {w[2]}", end=' | ')
