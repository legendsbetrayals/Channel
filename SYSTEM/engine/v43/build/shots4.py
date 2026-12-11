"""Build shots4.json: one scene per idea, times from timeline4 words, assets resolved (plan_v4 + overrides)."""
import json, re, sys, os
sys.path.insert(0, '/home/claude/v43/pilot')
from plan_v4 import PLAN
B = '/home/claude/v43/pilot/build/'; PI = '/home/claude/v43/pilot/'
T = json.load(open(B + 'timeline4.json')); EV = T['events']; VOI = {v['host']: v for v in T['voices']}
SPL = {r[0]: r[4] for r in json.load(open(PI + 'splits_v4.json'))}
CLIPS = {f[:-4] for f in os.listdir('/home/claude/v43/eng/clips')}
V4 = {f[:-4] for f in os.listdir(PI + 'v4assets')}
STILLS = {f.rsplit('.', 1)[0] for f in os.listdir(PI + 'stills/scene')}
MAPS = {f[:-4] for f in os.listdir(PI + 'maps/out')}

# (line, scene index) -> (type, asset) overrides: NEW items, NO-REUSE fixes, clips preferred over stills
OV = {
 ('L042', 0): ('C', 'x25'), ('L007', 0): ('S', 's_ney_answer'), ('L032', 2): ('C', 'c04_letter'), ('L054', 1): ('C', 'x18'), ('L049', 0): ('C', 'x06'), ('L060', 0): ('C', 'x01'),
 ('L040', 1): ('C', 'x04'), ('L087', 0): ('C', 'x41'), ('L087', 1): ('C', 'v_stockholm'), ('L037', 1): ('C', 'x16'),
 ('L022', 1): ('C', 'x08'), ('L027', 1): ('C', 'x09'), ('L028', 1): ('C', 'x11'), ('L057', 0): ('C', 'x14'),
 ('L083', 0): ('C', 'x38'), ('L012', 1): ('C', 'x05'), ('L051', 1): ('C', 'x24'), ('L074', 1): ('C', 'x33'),
 ('L007', 0): ('C', 'v_ney_answer'), ('L010', 0): ('C', 'v_nap_window'),
  ('L015', 0): ('C', 'v_cooper'),
 ('L021', 1): ('C', 'v_innkeeper'), ('L028', 2): ('C', 'v_river'),
 ('L031', 0): ('C', 'v_nap_beaten'), ('L032', 0): ('S', 'n_murat_naples'),
 ('L033', 0): ('C', 'v_letter_rage'), ('L035', 2): ('S', 'n_nap_horse'),
 ('L036', 1): ('C', 'v_cossacks'), ('L045', 1): ('S', 's_tsar'),
 ('L048', 1): ('S', 'n_young_friends'), ('N2', 0): ('C', 'v_marmont_choice'),
 ('N2', 1): ('S', 'n_marmont_letters'), 
 ('L052', 1): ('C', 'v_marmont_ride'), ('L055', 1): ('S', 'n_nap_desk'),
 ('L056', 0): ('C', 'v_tsar'), ('L060', 1): ('S', 'n_pouch'),
 ('L061', 0): ('C', 'v_aides_corridor'), ('L064', 0): ('D', 'elba'),
 ('L068', 0): ('C', 'v_ney_king'),
 ('N3', 0): ('C', 'v_ney_torn'), ('N3', 2): ('S', 's_ney_torn'),
 ('L070', 2): ('C', 'v_cockades'), ('L073', 1): ('C', 'v_ride'),
 ('L075', 1): ('C', 'v_square'), ('L082', 0): ('C', 'v_ney_trial'),
 ('L083', 1): ('S', 'n_luxembourg'), ('L084', 0): ('S', 'n_blindfold'),
  ('L088', 0): ('C', 'v_marmont_old'),
 ('N4', 0): ('S', 'n_will'), ('L101', 0): ('S', 'n_chair'),
 ('L006', 0): ('V', 's_nap_obey'), ('L043', 0): ('C', 'v_nap_window2'), ('L098', 0): ('D', 'VS'), ('N4', 1): ('D', 'willdoc'), ('N4', 2): ('V', 'n_will'), ('N4', 3): ('D', 'list'), ('L007', 1): ('V', 'v_ney_answer'),
 ('L069', 1): ('V', 's_ney_king'), ('L070', 1): ('V', 'n_ney_proclamation'), ('L069', 0): ('C', 'd07_ney_king'),
 ('L084', 1): ('V', 'n_blindfold'),
}
# second scene of L061 (it splits in two): the aides still
EXTRA = {'L061': [('S', 'n_aides', 'the men around him', 'whispers')], 'L040': [('C', 'h06_faces', 'marshals refuse', 'braam')],
         'L054': [('C', 'v_river2', 'too late', 'impact')], 'L085': [('F', 'face F', 'ACCORDING TO LEGEND', 'drone')],
         'L087': [('C', 'v_stockholm', 'today', 'bells')], 'L090': [('D', 'finale', '', '')], 'L091': [('D', 'finale', '', '')],
         'N6': [('D', 'end board', '', ''), ('D', 'end board', '', '')], 'L027': []}
import plan_v4; plan_v4.PLAN['N4'].insert(1, ('D', 'willdoc', 'doc card: the will, four men', 'paper'))

def resolve(typ, a):
    a = a.split(' NO')[0].strip()
    if typ in ('C', 'X') and a in CLIPS: return 'C', a
    if a in V4: return 'C', a
    if a in STILLS: return 'S', a
    if a.startswith('map_') and a in MAPS: return 'M', a
    return typ, a

def groups(e, n):
    ws = e.get('words') or []
    if not ws or n <= 1: return [ws]
    sp = SPL.get(e['id'])
    if sp and len(sp) == n and sp != ['silent']:
        out, i = [], 0
        for seg in sp:
            k = len(seg.split()); out.append(ws[i:i + k]); i += k
        out[-1] += ws[i:]
        if all(out): return out
    # even split at the best word boundary (punctuation preferred)
    out, cur = [], list(ws)
    for g in range(n, 1, -1):
        tgt = (cur[-1]['e'] - cur[0]['s']) / g + cur[0]['s']
        best = min(range(1, len(cur)), key=lambda j: abs(cur[j]['s'] - tgt) - (0.4 if re.search(r'[,.;:?!]$', cur[j - 1]['w']) else 0))
        out.append(cur[:best]); cur = cur[best:]
    out.append(cur); return [o for o in out if o]

SH = []
for e in EV:
    i = e['id']; plan = list(PLAN.get(i, []))
    if i in EXTRA and i != 'L027': plan = plan + EXTRA[i]
    if i == 'TRAILER':
        n = len(plan); d = (e['v1'] - e['v0']) / n
        for j, sc in enumerate(plan):
            typ, a = resolve('C', sc[1]) if sc[1] != 'title' else ('X', 'title')
            if a.startswith('NEW'): typ, a = 'C', 'v_squad_hat'
            SH.append(dict(id=i, j=j, typ=typ, asset=a, note=sc[2], sfx=sc[3], v0=e['v0'] + j * d, v1=e['v0'] + (j + 1) * d, trailer=True))
        continue
    gs = groups(e, len(plan)) if e.get('words') else [[]] * len(plan)
    while len(gs) < len(plan): plan = plan[:len(gs)] if len(gs) else plan
    if len(gs) > len(plan): plan = plan + [plan[-1]] * (len(gs) - len(plan))
    starts = [e['v0']] + [g[0]['s'] - 0.06 for g in gs[1:len(plan)]]
    if i in VOI:  # character voice scene starts with the voice
        vj = next(j for j, sc in enumerate(plan) if sc[0] == 'V')
        if vj > 0: starts[vj] = VOI[i]['a0'] - 0.25
        if vj + 1 < len(plan): starts[vj + 1] = VOI[i]['a1'] + 0.15
    if i == 'N4': starts[1] = next(w['s'] for w in e['words'] if w['w'] == 'He') - 0.06
    if i == 'L006': starts = [e['v0']]
    for j, sc in enumerate(plan[:len(starts)]):
        typ, a = OV.get((i, j), resolve(sc[0], sc[1]))
        v1 = starts[j + 1] if j + 1 < len(starts) else e['v1']
        SH.append(dict(id=i, j=j, typ=typ, asset=a, note=sc[2], sfx=sc[3], v0=round(starts[j], 3), v1=round(v1, 3),
                       words=' '.join(w['w'] for w in (gs[j] if j < len(gs) else []))))
for k in range(len(SH) - 1): SH[k]['v1'] = SH[k + 1]['v0']
HOLD = lambda x: x['typ'] in ('M', 'F', 'V') or (x['typ'] == 'D' and x['asset'] in ('finale', 'VS', 'next card', 'end board', 'shield', 'list', 'willdoc', 'source reveal', 'word'))
OUT = []
for x in SH:
    L = x['v1'] - x['v0']
    lim = 6.0 if x['asset'] == 'index' else 4.5
    if L > lim and (not HOLD(x)) and not x.get('trailer'):
        ws = [w['s'] for e in EV if e['id'] == x['id'] for w in e.get('words', []) if x['v0'] + 1.6 < w['s'] < x['v1'] - 1.6]
        mid = min(ws, key=lambda q: abs(q - (x['v0'] + L / 2))) - 0.06 if ws else x['v0'] + L / 2
        a = dict(x, v1=round(mid, 3)); b = dict(x, v0=round(mid, 3), punch=1.2, j=x['j'] + 0.5)
        ALT = {('N2', 1): 'x22', ('N4', 0): 'x20'}
        if (x['id'], x['j']) in ALT: b.update(typ='C', asset=ALT[(x['id'], x['j'])]); b.pop('punch')
        OUT += [a, b]
    else: OUT.append(x)
SH = OUT
json.dump(SH, open(B + 'shots4.json', 'w'), indent=0)
long = [(s['id'], s['j'], s['typ'], round(s['v1'] - s['v0'], 2)) for s in SH if s['v1'] - s['v0'] > 4.5 and s['typ'] not in ('F', 'D', 'M', 'V')]
print(len(SH), 'scenes; dur', round(SH[-1]['v1'], 1)); print('long non-device scenes', len(long), long)
import collections; print(collections.Counter(s['typ'] for s in SH))
unres = [(s['id'], s['j'], s['asset'][:50]) for s in SH if s['typ'] in ('C', 'S') and s['asset'] not in CLIPS | V4 | STILLS]
print('unresolved', unres)
