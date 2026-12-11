"""v4 big captions (6.4): only on clip / still / map scenes (devices carry their own words), >=4 s apart, tier A >=30 s apart."""
import json, re
B = '/home/claude/v43/pilot/build/'
T = json.load(open(B + 'timeline4.json')); EV = {e['id']: e for e in T['events']}
SH = json.load(open(B + 'shots4.json'))
L = [('L003', 'CAP', 'TAKE IT BACK', 'B'), ('L004', 'CAP', 'DO NOT MOVE', 'A'), ('L009', 'CAP', 'KILL HIMSELF', 'B'), ('L010', 'CAP', 'RAISED FROM NOTHING', 'B'), ('L012', 'CAP', 'CROWNED HIMSELF', 'B'),
     ('L014', 'CAP', 'NOT NOBLEMEN', 'A'), ('L017', 'CAP', 'PALACES, FORTUNES, TITLES', 'B'), ('L018', 'CAP', 'MARRIED HIS SISTER', 'B'),
     ('L021', 'CAP', "BARREL MAKER'S SON", 'B'), ('L022', 'CAP', 'FROM ONE MAN', 'B'), ('L024', 'CAP', 'OWED HIM EVERYTHING', 'A'),
     ('L026', 'CAP', 'A FRACTION OF IT', 'B'), ('L027', 'CAP', 'DEAD, FROZEN OR CAPTURED', 'B'),
     ('L028', 'CAP', 'A LEGEND', 'B'), ('L030', 'CAP', 'AGAINST HIS OLD EMPEROR', 'B'), ('L032', 'CAP', 'SAVE HIS OWN CROWN', 'B'),
     ('L035', 'CAP', 'COULD NOT BE EVERYWHERE', 'A'), ('L036', 'CAP', 'INTO PARIS', 'B'), ('L037', 'CAP', 'VOTED TO REMOVE HIM', 'B'),
     ('L038', 'NAME', 'FONTAINEBLEAU', 'C'), ('L040', 'CAP', 'REFUSED TO MARCH', 'B'), ('L041', 'NAME', "THE MARSHALS' REVOLT", 'C'),
     ('L042', 'CAP', 'GIVE UP THE THRONE', 'B'), ('L043', 'CAP', 'ONE CONDITION', 'B'), ('L044', 'CAP', 'HIS SON WOULD RULE', 'B'),
     ('L046', 'CAP', 'ONE SHIELD', 'A'), ('N2', 'CAP', 'YOU ARE MARMONT', 'B'), ('L051', 'CAP', 'TALKING IN SECRET', 'B'),
     ('L052', 'CAP', 'INTO THE ENEMY LINES', 'B'), ('L053', 'CAP', 'DID NOT KNOW', 'B'), ('L054', 'CAP', 'TOO LATE', 'A'),
     ('L055', 'CAP', 'NOTHING LEFT', 'B'), ('L056', 'CAP', 'GIVE UP EVERYTHING', 'B'), ('L060', 'CAP', 'A POISON', 'B'),
     ('L061', 'CAP', 'LOST ITS STRENGTH', 'B'), ('L062', 'CAP', 'VIOLENTLY SICK', 'B'), ('L063', 'CAP', 'HE SURVIVED', 'A'),
     ('L066', 'CAP', 'NOT FINISHED', 'B'), ('L068', 'CAP', 'TO STOP HIM', 'B'),
     ('L073', 'CAP', 'SWORE TO CAPTURE', 'B'), ('L074', 'NAME', 'WATERLOO', 'C'), ('L075', 'CAP', 'AGAIN AND AGAIN', 'B'),
     ('L077', 'CAP', 'WANTED TO DIE', 'B'), ('L078', 'CAP', 'LOST ANYWAY', 'A'), ('L080', 'CAP', 'NEVER CAME BACK', 'B'),
     ('L081', 'CAP', 'AN EXAMPLE', 'B'), ('L082', 'CAP', 'CONDEMNED', 'B'), ('L083', 'CAP', 'A FIRING SQUAD', 'B'),
     ('L084', 'CAP', 'REFUSED A BLINDFOLD', 'B'), ('L086', 'CAP', 'SHOT IN ITALY', 'B'), ('L087', 'CAP', 'STILL ON THE THRONE', 'A'),
     ('L088', 'CAP', 'LIVED FOR DECADES', 'B'), ('N4', 'CAP', 'HIS OWN ANSWER', 'B'), ('L101', 'CAP', 'BETRAYED HIM', 'B'),
     ('L102', 'NUM', '17|YEARS INSIDE THE PENTAGON', 'C')]
NUMW = {'60000': ['60000', '60,000', '60'], '1000': ['thousand'], '17': ['17', 'seventeen']}
SYN = {'still': ['still'], 'throne': ['throne']}
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
def scene(t): return next(s for s in SH if s['v0'] <= t < s['v1'])
caps, skipped = [], []
for sid, typ, text, tier in L:
    e = EV[sid]; ws = e['words']; seq = [norm(w['w']) for w in ws]
    if typ == 'NUM':
        n, unit = text.split('|'); hit = [w for w in ws if norm(w['w']) in [norm(x) for x in NUMW[n]]]
        t0 = hit[0]['s']; val = int(n)
        c = dict(sid=sid, type=typ, text=f'{val}|{unit}', tier=tier, t=[t0], end=t0 + 2.2)
    else:
        tw = [norm(x) for x in text.split()]; times = []; j = 0
        for w in tw:
            k = next((i for i in range(j, len(seq)) if seq[i] == w or seq[i].rstrip('s') == w.rstrip('s') or (len(w) > 3 and seq[i].startswith(w[:4]))), None)
            if k is None: times.append(None); continue
            times.append(ws[k]['s']); j = k + 1
        kn = [x for x in times if x is not None]
        if not kn: raise SystemExit(f'no words {sid} {text}')
        for i in range(len(times)):
            if times[i] is None: times[i] = kn[0] if i == 0 else times[i - 1] + 0.15
        c = dict(sid=sid, type=typ, text=text, tier=tier, t=times, end=times[-1] + 1.4)
    s = scene(c['t'][0]); s2 = scene(c['t'][-1])
    okD = lambda x: x['typ'] in ('C', 'S', 'M') or (x['typ'] == 'D' and x['asset'] in ('condition card', 'countdown'))
    if s is not s2 and okD(s) and okD(s2): s = s2
    if not okD(s) or s is not s2:
        skipped.append((sid, text, s['typ'], s['asset'], 'crosses cut' if s is not s2 else '')); continue
    c['end'] = min(c['end'], s['v1'] - 0.06)
    if c['end'] - c['t'][-1] < 0.3: skipped.append((sid, text, 'too short before cut')); continue
    caps.append(c)
caps.sort(key=lambda c: c['t'][0]); keep = []
RANK = {'A': 0, 'B': 1, 'C': 2}
for c in caps:
    if keep and c['t'][0] - keep[-1]['t'][0] < 4.0:
        if RANK[c['tier']] < RANK[keep[-1]['tier']]: skipped.append((keep[-1]['sid'], keep[-1]['text'], '<4 s')); keep[-1] = c
        else: skipped.append((c['sid'], c['text'], '<4 s'))
        continue
    keep.append(c)
tA = [c['t'][-1] for c in keep if c['tier'] == 'A']
print('tier A', len(tA), 'gaps', [round(b - a) for a, b in zip(tA, tA[1:])])
print(len(keep), 'captions; skipped', len(skipped)); [print('  skip', x) for x in skipped]
json.dump(keep, open(B + 'caps4.json', 'w'), indent=0)
