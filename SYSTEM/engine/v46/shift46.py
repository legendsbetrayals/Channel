"""drops the first HEAD seconds (breath before the first word) from the timeline, after the mix. Used by fin.sh, gate46, srt46 and short46 read the result."""
import json
V = '/home/claude/v46/'; HEAD = .3; T = json.load(open(V + 'timeline.json'))
if not T.get('head'):
    T['head'] = HEAD; T['total'] -= HEAD
    for s in T['segs']: s['t0'] = round(s['t0'] - HEAD, 6)
    s = T['segs'][0]; s['dur'] += s['t0']; s['t0'] = 0.
    for e in T['events']: e['t'] = max(0., e['t'] - HEAD)
    T['lines'] = {k: [max(0., a - HEAD), b - HEAD] for k, (a, b) in T['lines'].items()}
    for x in T['speech']: x['t'] -= HEAD
    T['swells'] = [[q[0]] + [v - HEAD for v in q[1:]] for q in T.get('swells', [])]
    x = T['speech'][0]; x['s'] += HEAD; x['t'] = 0.
    json.dump(T, open(V + 'timeline.json', 'w'))
