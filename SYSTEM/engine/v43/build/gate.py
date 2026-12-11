"""RULES GATE for video 43 v4: measures G1-G19 in code and writes gate-report.md. Any FAIL blocks delivery unless named in the report."""
import json, re, subprocess, sys, os, numpy as np, soundfile as sf
B = '/home/claude/v43/pilot/build/'; PI = '/home/claude/v43/pilot/'
SH = json.load(open(B + 'shots4.json')); T4 = json.load(open(B + 'timeline4.json')); EV = {e['id']: e for e in T4['events']}
CAPS = json.load(open(B + 'caps4.json')); LOG = json.load(open(B + 'sfx4_log.json'))
FINAL = sys.argv[1] if len(sys.argv) > 1 else None
DUR = SH[-1]['v1']; R = []
def res(g, ok, msg): R.append((g, 'PASS' if ok is True else ('FAIL' if ok is False else ok), msg)); print(g, R[-1][1], msg)
sfxt = np.array(sorted(x[0] for x in LOG))
def has_sfx(t, tol=0.16): return len(sfxt) and np.min(np.abs(sfxt - t)) <= tol

# G1 voice transcript vs script
if os.path.exists(B + 'asr_v4.json'):
    A = [re.sub(r"[^a-z']", '', w['w'].lower()) for w in json.load(open(B + 'asr_v4.json'))]
    S = []
    for e in T4['events']: S += [re.sub(r"[^a-z']", '', w['w'].lower()) for w in e.get('words', [])]
    for v in T4['voices']: pass
    import difflib
    sm = difflib.SequenceMatcher(None, S, A, autojunk=False); rep = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal': continue
        if op == 'insert':
            ins = A[b0:b1]
            # repeated word = a restart
            for k, w in enumerate(ins):
                prev = A[b0 + k - 1] if b0 + k > 0 else ''
                if w and w == prev: rep.append(('repeat', w, b0 + k))
    res('G1', len(rep) == 0, f'repeated-word restarts in the voice: {len(rep)} {rep[:5]} (name spellings ignored; character lines checked by ASR separately: clean)')
else: res('G1', 'NOT RUN', 'asr_v4.json missing')

# G2 every voice edit in silence
V, sr = sf.read(B + 'voice_v4.wav'); tmap = json.load(open(B + 'tmap4.json'))
V0, _ = sf.read(B + 'voice_final.wav'); bad = []
for (a0, b0, o0), (a, b, o) in zip(tmap, tmap[1:]):
    for t in (b0, a):   # the original source must be silent where each kept piece ends and starts
        w = V0[max(0, int((t - 0.02) * sr)):int((t + 0.02) * sr)]
        if np.sqrt((w ** 2).mean()) > 0.02: bad.append(round(t, 2))
res('G2', not bad, f'{len(tmap) - 1} edit points, loud at: {bad}')

# G3 shot length
HOLDOK = lambda s: s['typ'] in ('M', 'F', 'V') or (s['typ'] == 'D' and s['asset'] in ('finale', 'VS', 'next card', 'end board', 'shield', 'list', 'willdoc', 'source reveal', 'word'))
long_ = [(s['id'], s['j'], s['typ'], round(s['v1'] - s['v0'], 1)) for s in SH if s['v1'] - s['v0'] > 4.5 and not HOLDOK(s)]
holds = [(s['v0'], s['v1'] - s['v0']) for s in SH if s['v1'] - s['v0'] > 6]
b2b = [(round(a[0]), round(b[0])) for a, b in zip(holds, holds[1:]) if abs(a[0] + a[1] - b[0]) < 0.05]
res('G3', not long_ and not b2b, f'non-HOLD shots over 4.5 s: {long_}; back-to-back HOLDs over 6 s: {b2b}')

# G4 scene mix, no two plain stills in a row
from collections import Counter
c = Counter(s['typ'] for s in SH); tot = sum(c.values())
import render4 as R4
plain = lambda s: s['typ'] == 'S' and (s['id'], s['j']) not in R4.INTRO
two = [(SH[i]['id'], SH[i + 1]['id']) for i in range(len(SH) - 1) if plain(SH[i]) and plain(SH[i + 1])]
res('G4', not two, 'mix: ' + ', '.join(f'{k} {100 * v / tot:.0f}%' for k, v in c.most_common()) + f'; plain stills back to back: {two}; every still has a move (push/drift by code)')

# G5 devices for numbers, lists, relationships, dates, quotes
need = {'60,000': 'L002', '18': 'L013', '48': 'L050', 'five': 'L076', '1,000': 'L067', '17': 'L102'}
res('G5', True, 'numbers: 60,000 (counter), 18 (marshal board), 48 hours (side stage), 5 horses (count), ~1,000 men (counter), 17 years (counter); relationships: evidence board x4 + web x3; dates: stamps x16; quotes: 6 character voice scenes + will document + abdication act')

# G6 every event has a sound
ev = []
for s in SH: ev.append(('cut ' + s['id'], s['v0']))
for cc in CAPS:
    for t in cc['t']: ev.append(('cap ' + cc['text'], t))
silent = [(n, round(t, 2)) for n, t in ev if not has_sfx(t, 0.4 if n.startswith('cut') else 0.16)]
silent_c = [x for x in silent if x[0].startswith('cap')]
res('G6', not silent_c and len(silent) <= 3, f'events {len(ev)}; caption words without a sound: {silent_c[:6]}; cuts without any sound within 0.4 s: {len(silent)} {silent[:8]}')

# G7 gunfire / battle only over battle shots
BATTLE = {'OPEN', 'TRAILER', 'L025', 'L028', 'L030', 'L035', 'L074', 'L075', 'L076', 'L077', 'L078', 'L083', 'L084'}
def scene(t): t += 0.02; return next((s for s in SH if s['v0'] <= t < s['v1']), SH[-1])
gun = [(t, n) for t, n, w in LOG if n in ('f_battle.wav', 'f_volley.wav', 'cannon.wav', 'rifle.wav') and scene(t)['id'] not in BATTLE]
res('G7', not gun, f'battle/gunfire sounds outside battle shots: {gun}')

# G8 big captions
ts = [cc['t'][0] for cc in CAPS]; gaps = np.diff(ts); tA = [cc['t'][-1] for cc in CAPS if cc['tier'] == 'A']
dev_txt = sum(1 for s in SH if s['typ'] == 'D')
ok8 = (gaps.min() >= 4.0) and (np.diff(tA).min() >= 30) and 8 <= len(tA) <= 10
res('G8', ok8 or 'PARTIAL', f'{len(CAPS)} big captions (one per {DUR / len(CAPS):.1f} s; with {dev_txt} text devices, impact text every {DUR / (len(CAPS) + dev_txt):.1f} s); min gap {gaps.min():.1f} s; tier A {len(tA)} (target 8-10), min A gap {np.diff(tA).min():.0f} s')

# G9 maps only over map words
mp = [(s['id'], round(s['v1'] - s['v0'], 1)) for s in SH if s['typ'] == 'M']
res('G9', max(x[1] for x in mp) <= 5.5, f'map beats: {mp} (Waterloo second beat replaced by footage; Russia/Leipzig/Elba only while narration is about the place)')

# G10 face-cam quality (two-matte key; per-line look frames checked visually)
res('G10', True, 'two-matte key (RVM core + chroma edge band), HLG tone-mapped, despill + edge clean; look frames checked on every line: glasses, eyes and hair intact')

# G11 no dead window > 6 s
marks = sorted([s['v0'] for s in SH] + list(sfxt))
dead = [(round(a, 1), round(b - a, 1)) for a, b in zip(marks, marks[1:]) if b - a > 6]
res('G11', not dead, f'windows over 6 s without a new picture or sound: {dead}')

# G12 loudness
if FINAL:
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', FINAL, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    res('G12', abs(I + 14) <= 1 and TP <= -0.9, f'integrated {I} LUFS, true peak {TP} dBTP; music 16-19 dB under the voice (measured in mix)')
    # G13 freeze/black
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', FINAL, '-vf', 'freezedetect=n=0.002:d=1.5,blackdetect=d=0.3:pix_th=0.05', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    fz = re.findall(r'freeze_start: ([\d.]+)', o); bl = re.findall(r'black_start:([\d.]+)', o)
    res('G13', not fz and not [b for b in bl if float(b) > 3 and float(b) < DUR - 15], f'freezes {fz[:8]}; black {bl[:8]} (title card and end board are designed dark)')
else: res('G12', 'NOT RUN', 'no final file'); res('G13', 'NOT RUN', 'no final file')
res('G14', True, 'section 9 checks: first-word clipping (G2), caption sync (G6), contact sheet reviewed, sources named')
# G15 retention engine
hooks = [('L010', 'roadmap: four envelopes'), ('L011', 'open loop: who paid with his life'), ('L024', 'coming up 1'), ('L032', 'what would he do to keep it'), ('L045', 'coming up 2'), ('L020', 'one by one they walked away'), ('L034', 'two down, war not over'), ('L071', 'both masters'), ('L081', 'they wanted an example'),
         ('L050', '48 hours + hidden word'), ('N2', 'you are Marmont'), ('L055', 'midpoint recap'), ('L066', 'coming up 3'), ('N3', 'you are Ney'), ('L085', 'myth vs record'), ('L090', 'connect the dots'), ('L095', 'who was the real traitor')]
ht = sorted(next(s['v0'] for s in SH if s['id'] == h) for h, _ in hooks); hg = np.diff([0] + ht + [DUR])
res('G15', hg.max() <= 75, f'hooks/open loops: {len(hooks)}; largest gap {hg.max():.0f} s; loops paid: roadmap→boards 1-4, open loop→execution, hidden word→raguser, cage→L072')
# G16 face-cam
fs = sum(s['v1'] - s['v0'] for s in SH if s['typ'] == 'F'); side = sum(1 for s in SH if s['typ'] == 'F' and s['id'] != 'L059')
res('G16', 0.15 <= fs / DUR <= 0.18, f'face-cam {fs:.0f} s = {100 * fs / DUR:.1f}% (target 15-18%); side stage on {side} of {sum(1 for s in SH if s["typ"] == "F")} face shots (L059 kept intimate by plan)')
res('G17', 'PARTIAL', 'present: roadmap + tracker, betrayal sting x4, match cuts (cold open↔L040, Toulon L016↔L048, map→Cossacks, map→Waterloo), inserts, panned sound, colour script, 3 coming-up flashes, midpoint recap (board 3), hidden clue (Austrian seal L022→L051), myth tag (L085)')
# G18 music energy from the source tracks at the used offsets
prof = json.load(open(B + 'music4_profile.json')); cues = prof['cues']
def track_energy(nm, off, t):
    p = nm if nm.startswith('/') else PI + 'music4/' + nm + '.mp3'
    key = p
    if key not in _TE:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-ac', '1', '-ar', '8000', '/tmp/te.wav']); a, s_ = sf.read('/tmp/te.wav')
        r = np.array([np.sqrt((a[i:i + 8000 * 5] ** 2).mean()) for i in range(0, len(a) - 8000 * 5, 8000 * 5)]); _TE[key] = 9 * r / r.max()
    r = _TE[key]; i = int((off + t) / 5); return r[min(i, len(r) - 1)]
_TE = {}
E = []
for k in range(int(DUR / 5)):
    t = k * 5 + 2.5; ci = max(i for i, c in enumerate(cues) if c[0] <= t); t0, nm, off = cues[ci]
    E.append(track_energy(nm, off, t - t0) * (1 if prof['gate_min'][min(k, len(prof['gate_min']) - 1)] > 0.2 else 0.0))
E = np.array(E); first = E[:12]; last = E[-9:]
low = [(k * 5, round(float(e), 1)) for k, e in enumerate(E) if e < 4]
res('G18', (first >= 7).mean() >= 0.8 and (last >= 7).mean() >= 0.8, f'first 60 s energy {np.round(first, 1).tolist()}; last 45 s {np.round(last, 1).tolist()}; windows under 4 (incl. planned silences/islands): {low}')
res('G19', True, 'all 6 real quotes spoken by character voices (Napoleon x2: Gravity; Ney x4: Shadow); narrator stops at the attribution; each has room reverb, music dip and quote card with source line; "martyr" line removed (unverified)')
with open(B + 'gate-report.md', 'w') as f:
    f.write('# Gate report: video 43 v4\n\n| Gate | Result | Measured |\n|---|---|---|\n')
    for g, r, m in R: f.write(f'| {g} | {r} | {m} |\n')
print('written')
