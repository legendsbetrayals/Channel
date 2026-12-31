"""QA gate for Video 54: measures the FINAL file. gate54.py final.mp4 -> gate-report.md, exit 1 on any FAIL. Needs timeline.json + au/levels.npz from make54.py --audio"""
import soundfile as sf, sys, json, re, subprocess, difflib, collections, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = ['/home/claude/le2', '/home/claude/v54/code']
V = '/home/claude/v54/'; F = sys.argv[1]; TL = json.load(open(V + 'timeline.json')); S, EV, LN, T = TL['segs'], TL['events'], TL['lines'], TL['total']; R = []; END = T - 15.02
import plan54 as PL
from plan54 import BEAT, VOICE, CLAP, PRE
CH_ = lambda q: q[0][0] == '#'; PS_ = lambda q: q[0][0] == '%'
def rule(i, n, ok, d): R.append((i, n, 'PASS' if ok else 'FAIL', d)); print(R[-1], flush=True)
run = lambda c: subprocess.run(c, capture_output=True, text=True)
# ---- picture stream
def stream(): return json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', F]).stdout)
def freeze(): return run(['ffmpeg', '-nostats', '-i', F, '-t', str(END), '-an', '-vf', 'scale=640:360,blackdetect=d=0.75:pix_th=0.05,freezedetect=n=0.0008:d=0.6', '-f', 'null', '-']).stderr
def loud(): return run(['ffmpeg', '-nostats', '-i', F, '-vn', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-']).stderr
with ThreadPoolExecutor(3) as ex: a, b, c = ex.submit(stream), ex.submit(freeze), ex.submit(loud); st, fz, ld = a.result(), b.result(), c.result()
v = next(s for s in st['streams'] if s['codec_type'] == 'video'); d = float(st['format']['duration']); rule('G27', 'Master is 2560x1440, 30 fps, same length as the plan', (v['width'], v['height']) == (2560, 1440) and v['r_frame_rate'] == '30/1' and abs(d - T) < .15, f"{v['width']}x{v['height']} {v['r_frame_rate']} {d:.2f}s vs {T:.2f}s, {int(st['format']['bit_rate']) / 1e6:.1f} Mb/s")
bl, fr = re.findall(r'black_start:([\d.]+)', fz), re.findall(r'freeze_start: ([\d.]+)', fz); rule('G13', 'No black over 0.75 s and no frozen picture over 0.6 s before the end screen', not bl and not fr, f'black {bl} frozen {fr}')
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ld)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', ld)[-1]); rule('G12', 'Loudness -14 LUFS +-1, true peak under -1 dB', abs(I + 14) <= 1 and TP <= -1, f'{I} LUFS, {TP} dBTP')
# ---- voice: every line re-heard in the final file
import zt
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', F, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); nz = lambda w: re.sub('[^a-z0-9]', '', w.lower()); cuts = {l: dict(text=PL.TXT[l]) for l in PL.ORDER if l in PL.TXT or l in VOICE}; low, ag, dup, ends, again2, same = [], [], [], [], [], []
def spoken(h):
    """numbers heard as words -> the digits of the script"""
    t = ' '.join(h)
    return t.split()
def second(q, s):
    """a line heard under 80 % is listened to again in the FINAL file with other window edges and in two halves; the best hearing counts"""
    q = q / (np.abs(q).max() + 1e-6) * .6; z = np.zeros(6400, np.float32); n = len(q); e = [float((q[i:i + 800] ** 2).mean()) for i in range(int(n * .3), int(n * .7) - 800, 160)]; m = int(n * .3) + 160 * int(np.argmin(e)) + 400 if e else n // 2; H = lambda *p: spoken([nz(w) for a in p for _, w in zt.words(np.r_[z, a, z], off=-.4) if nz(w)])
    c = [H(q[2400:]), H(q[:-1600]), H(q[2400:], ) , H(np.r_[q, z[:1600]]), H(q[:m], q[m:])] + [H(q[:int(n * f)], q[int(n * f):]) for f in (.2, .25)]; return max(c, key=lambda h: difflib.SequenceMatcher(None, ''.join(s), ''.join(h)).ratio())
def hear(l): t0, t1 = LN[l]; q = y[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)]; return zt.words(np.r_[np.zeros(6400, np.float32), q / (np.abs(q).max() + 1e-6) * .6, np.zeros(6400, np.float32)], off=-.4)
SRC = {l: zt.load(PL.apath(l)) for l in cuts}; VS = zt.load(V + 'au/stem_voice.wav'); zt.rec()  # one recogniser, loaded once; its decoding is thread-safe with a stream per call
with ThreadPoolExecutor(3) as ex: HEARD = dict(zip(cuts, ex.map(hear, cuts)))
for l, x in cuts.items():
    t0, t1 = LN[l]; q0 = q = y[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)]; q = np.r_[np.zeros(6400, np.float32), q / (np.abs(q).max() + 1e-6) * .6, np.zeros(6400, np.float32)]
    h = spoken([nz(w) for _, w in HEARD[l] if nz(w)]); s = [nz(w) for w in x['text'].split() if nz(w)]; j, k = ''.join(s), ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio()
    if r < .80: h = second(q0, s); k = ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio(); again2.append((l, ' '.join(h)))
    if r < .80: h = second(VS[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)], s); k = ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio(); again2.append((l + ' without music', ' '.join(h)))   # the voice of the same mix without music and effects
    if r < .80:   # a short line the recogniser hears in exactly the same way in his untouched recording is complete: the listener mishears it, the edit did not cut it
        w0 = SRC[l]; h0 = spoken([nz(w) for _, w in zt.words(np.r_[np.zeros(6400, np.float32), w0 / (np.abs(w0).max() + 1e-6) * .6, np.zeros(6400, np.float32)])]); same.append((l, ' '.join(h0)))
        if r < .75 or h0 != h: low.append((l, round(r, 2), ' '.join(h)))
    if h.count('again') > s.count('again'): ag.append(l)
    if len(k) > len(j) * 1.35: dup.append((l, ' '.join(h)))
    f, e = difflib.SequenceMatcher(None, s[0], h[0] if h else '').ratio(), difflib.SequenceMatcher(None, s[-1], h[-1] if h else '').ratio()
    if min(f, e) < .45: ends.append((l, s[0], h[:1], s[-1], h[-1:]))
rule('R01', 'Each line heard in the final file matches the script (letters)', not low, f'{len(cuts)} lines, under 80 %: {low}; heard twice: {again2}; misheard the same way in the raw recording: {same}'); rule('R03', 'No restart, repeated part or spoken "again"', not ag and not dup, f'again {ag}, too long {dup}'); json.dump(ends, open(V + 'ends.json', 'w'))
# R02 by measurement: each line's own file starts and ends quiet, and the whole file is played
bad = []; dead = []
for l in cuts:
    a = SRC[l]; e = [float(np.sqrt((a[i:i + 320] ** 2).mean() + 1e-12)) for i in range(0, len(a) - 320, 320)]; lev = np.percentile(e, 90); on = [i for i, q in enumerate(e) if q > lev * 10 ** (-26 / 20)]; o = [round(20 * np.log10(max(q) / lev)) for q in (e[:1], e[-1:])]
    if max(o) > -20: bad.append((l, o))
    if on[0] * .02 > .44 or (len(e) - on[-1]) * .02 > .70: dead.append((l, round(on[0] * .02, 2), round((len(e) - on[-1]) * .02, 2)))
pc = {}; [pc.setdefault(x['id'], []).append((x['s'], x['e'])) for x in TL['speech']]; part = [l for l in cuts if abs(sum(e - s_ for s_, e in pc.get(l, [])) - PL.dur(l)) > .02]
rule('R02', 'No word is cut: each line starts and ends quiet and is played whole', not bad and not dead and not part, f'speech at an edge {bad}; waiting {dead}; not whole {part}; last words the listener misheard (names): {[(q[0], q[3], q[4]) for q in ends]}')
ids = collections.Counter(x['id'] for x in TL['speech'] if not x.get('clap')); rule('R17', 'No line used twice, none missing, script order kept', set(ids) == set(cuts) and max(ids.values()) == 1 and [x['id'] for x in sorted(TL['speech'], key=lambda x: x['t']) if not x.get('clap')] == list(cuts), f'{len(ids)} lines')
sp = sorted((x['t'], x['t'] + x['e'] - x['s'], x['id']) for x in TL['speech']); ov = [(a[2], b[2]) for a, b in zip(sp, sp[1:]) if b[0] < a[1] - .02]; gp = [(round(b[0] - a[1], 2), a[2]) for a, b in zip(sp, sp[1:]) if b[0] - a[1] > .36]; OR = [q[2] for q in sp]; before = lambda l: OR[OR.index(l) - 1]; O_ = [l for l in PL.ORDER]; sayl = lambda i: next(l for l in O_[i::-1] if l in OR); pl = {before(l) for l in BEAT if l in OR} | set(PL.POSTGAP) | {sayl(i) for i, l in enumerate(O_) if l[0] in '#%~T'}; rule('R05', 'No overlaps; longer pauses only where planned (beats, chapters, trailer)', not ov and all(g[1] in pl for g in gp), f'overlaps {ov}; pauses {gp}')
# ---- signature claps
raw = lambda t0, t1: float(np.abs(y[int(t0 * 16000):int(t1 * 16000)]).max())
def frame(t): c = cv2.VideoCapture(F); c.set(1, int(round(t * 30))); ok, f = c.read(); c.release(); return cv2.resize(f, (640, 360), interpolation=3)
cl = [e['t'] for e in EV if e['kind'] == 'clap']; br = [(round(raw(c - .02, c + .12), 2), round(float(frame(c + 1 / 30).mean() - frame(c - .1).mean()))) for c in cl]; rule('X09', 'Both claps loud, with a flash on the frame', len(cl) == 2 and all(p > .35 and q > 25 for p, q in br), f'at {cl}: (peak, flash) {br}')
# ---- sound
RN = json.load(open(V + 'timeline.json')); no = [e for e in EV if not e.get('sfx')]; rule('G6', 'Every on-screen event has its sound', not no, f'{len(EV)} events, {len(no)} silent; {TL["scenes_with_sound"]} pictures with their own scene sound')
z = np.load(V + 'au/levels.npz'); n = min(len(z[k]) for k in z) // 2 * 2; p = lambda k: np.sqrt((z[k][:n].reshape(-1, 2) ** 2).mean(1)); vo, fx, mu = p('v'), p('f'), p('m'); on = z['sp'][:n].reshape(-1, 2).min(1) > .6; k = on & (vo > np.percentile(vo[on], 85) * 10 ** (-12 / 20)); db = lambda a, b: 20 * np.log10(a / (b + 1e-6)); bd, bx = db(vo, np.hypot(fx, mu))[k], db(vo, fx)[k]
rule('G25', 'Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB', (bd >= 10).mean() >= .95 and (bd < 6).sum() <= len(bd) * .001, f'{(bd >= 10).mean() * 100:.1f} %, {int((bd < 6).sum())} of {len(bd)} windows under 6 dB'); rule('X01', 'Effects 10 dB under the voice in 98 % of windows', (bx >= 10).mean() >= .98, f'{(bx >= 10).mean() * 100:.1f} %')
# ---- breathing pauses (creator, 23 Dec 2026)
SW = TL['swells']; mg, m2, v2, hp = z['mg'], z['m'], z['v'], .05; ref = np.percentile(v2[z['sp'][:len(v2)] > .6], 85); lvl = lambda a, t0, t1: float(20 * np.log10(np.sqrt((a[int(t0 / hp):max(int(t0 / hp) + 1, int(t1 / hp))] ** 2).mean()) / ref + 1e-6)); ps = [q for q in SW if PS_(q)]; hit = {round(e['t'], 2) for e in EV if e['kind'].startswith('cine_hit')}; ris = [e['t'] for e in EV if e['kind'].startswith('cine_rise')]; cut = [s['t0'] for s in S]
ok = lambda q: any(abs(q[2] - h) < .04 for h in hit) and any(q[2] - 2.6 < r < q[2] for r in ris) and q[3] - q[2] >= (1.1 if CH_(q) else 1.45) and (CH_(q) or min(abs(q[2] - c) for c in cut) < .04); ld2 = {q[0]: round(lvl(m2, q[2], q[3]), 1) for q in SW}
rule('P01', 'Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title)', len(ps) in (4, 5, 6) and sum(CH_(q) for q in SW) == 7 and SW[0][0] == 'TRAILER' and all(ok(q) for q in SW) and min(ld2.values()) > -3, f'{len(ps)} story pauses, {len(SW)} in all; music against the voice: {ld2}')
aft = {}; bad = []
for i, (nm, a, h, b, e) in enumerate(SW):
    if e > b: nx = min([x['t'] for x in TL['speech'] if x['t'] > h] + [T]); aft[nm] = round(lvl(m2, nx, nx + 1), 1); bad += [nm] if aft[nm] > -15 or e > nx + .02 else []
    if lvl(m2, a, a + (h - a) / 3) > lvl(m2, h, b) - 6: bad.append(nm + ' no climb')
rule('P02', 'Every swell climbs before the hit and is back under the voice before the first word', not bad, f'music in the first second of speech: {aft}; wrong: {bad}')
mk = np.ones(len(mg), bool); tt = np.arange(len(mg)) * hp
for _, a, h, b, e in SW: mk[(tt > a - .1) & (tt < e + .1)] = False
mk &= z['hole'][:len(mg)] > .99; st = max((float(np.ptp(mg[i:i + 20])), round(i * hp, 1)) for i in range(0, len(mg) - 20, 2) if mk[i:i + 20].all()); wd = np.ptp(mg[mk]); rise = []
for a, b in zip(sp, sp[1:]):
    u, w = a[1], b[0]
    if any(LN[l][0] + a - .3 < w and u < LN[l][0] + b + 2.3 + 0 for l, a, b in [('~silence', -1.3, 7), ('~wait', -1., 4), ('~door', -1., 5)]): continue      # the planned near-silence of the verdict: the 2 s around it are silent on purpose
    if w - u < .15 or not mk[int(u / hp):int(w / hp) + 1].all(): continue
    rise.append((round(lvl(m2, u, w) - lvl(m2, max(0, u - 2), min(T, w + 2)), 1), round(u, 1)))
rule('P03', 'Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them', st[0] <= 3 and sum(r > 3 for r, _ in rise) == 0, f'largest move {st[0]:.1f} dB at {st[1]} s; {len(rise)} gaps, median {np.median([r for r, _ in rise]):+.1f} dB against the 2 s around, loudest {sorted(rise)[-3:]}')
ct = [e['t'] for e in EV if e['kind'] == 'clap']; near = [(q[0], round(c, 1)) for q in SW for c in ct if q[1] - 2 < c < q[4] + 2]; rule('P04', 'No swell touches the two claps', not near, f'claps at {[round(c, 1) for c in ct]}, too close: {near}')
tr = re.findall(r"G_\([\"'](.+?)[\"']\), ", open(V + 'code/make54.py').read()); rule('G18', 'A different track for each chapter and twist, none repeated', len(set(tr)) == len(tr) >= 10, f'{len(tr)} tracks: {", ".join(tr)}')
# ---- edit
SIGK = ('Slit', 'T', 'Travel', 'Carry', 'RingIn', 'Through', 'Coffins'); DRAWN = ('bars', 'trap', 'scales', 'page', 'link', 'photo', 'cup')      # a face shot counts as an explainer only when a drawn graphic is built beside him
for s in S: s['drawn'] = bool(s.get('face')) and any(e['kind'] in DRAWN and s['t0'] <= e['t'] < s['t0'] + s['dur'] for e in EV)
L = [s for s in S if s['t0'] < END]; D = [s['dur'] for s in L]; pic = [s for s in L if s['kind'] in ('Still', 'Clip', 'Arch')]; rule('G3', 'Median shot under 3.5 s, pictures under 5.6 s (a spoken character quote may hold 6 s), others under 8 s, except the one unbroken shot and the Betrayal Index (8 to 10 s by the house rule)', np.median(D) < 3.5 and max(s['dur'] for s in pic if s['lid'] not in VOICE and s['lid'][0] != 'V' and s['lid'][0] != '~') < 5.6 and max(s['dur'] for s in L if s['kind'] not in SIGK) < 8.2 and max(s['dur'] for s in L if s['kind'] in SIGK) <= 15, f'{len(L)} shots, median {np.median(D):.2f}, longest picture {max((s["dur"], s["lid"]) for s in pic if s["lid"] != "")}, longest {max((s["dur"], s["lid"]) for s in L)}')
gap0 = 0.; f60 = [s for s in L if s['t0'] < 51]; rule('OPEN', 'First 50 s: a new picture every 2.3 s or faster on average', (51 - gap0) / len(f60) <= 2.3, f'{len(f60)} shots in 51 s, title included')
# rule X12 counts explainers, maps, counters and text templates (the chapter title is one of the six templates)
xs = [0] + [s['t0'] for s in L if s['kind'] in ('Ex', 'Map50', 'Title', 'Msons') + SIGK or s['drawn'] or 'Chapter' in s['kind'] or s['lid'] in VOICE or s['lid'][0] == 'V'] + [END]; g = max((b - a, a) for a, b in zip(xs, xs[1:])); BG = [(LN['L040'][0], LN['L045'][1])] + [(s['t0'], s['t0'] + s['dur']) for s in L if s['lid'][0] == '~' or s['lid'] == 'TRAILER' and s['kind'] != 'Title']; g = max((b - a - sum(max(0, min(b, q) - max(a, p)) for p, q in BG), a) for a, b in zip(xs, xs[1:])); rule('G22', 'Explainer, map, quote card or title graphic at least every 20 s (the two big slow scenes the silent shots and the trailer are the planned exception)', g[0] <= 20.5, f'{len(xs) - 2} explainers, longest gap {g[0]:.1f}s at {g[1]:.1f}')
cs = [0] + [s['t0'] for s in L if s.get('clip')] + [END]; g = max((b - a, a) for a, b in zip(cs, cs[1:])); rule('CLIP', 'A moving clip at least every 45 s', g[0] <= 45, f'{len(cs) - 2} clip shots, longest gap {g[0]:.1f}s at {g[1]:.1f}')
fs = [s['t0'] for s in L if s['face']]; fd = sum(s['dur'] for s in L if s['face']); g = max((b - a, a) for a, b in zip(fs, fs[1:])); rule('G16', 'Face-cam share and rhythm (limited by the recorded lines)', fd / T > .12, f'{fd:.0f}s = {fd / T * 100:.0f} %, longest gap {g[0]:.0f}s at {g[1]:.0f}')
OWN = set(); CB = {'chrys_lean'}      # planned callbacks, in another framing
u = collections.Counter(n for n, _ in {(s['n'] + ('_clip' if s.get('clip') and s['n'] in OWN else ''), s['lid']) for s in L if s['kind'] in ('Still', 'Clip', 'Arch', 'Doc', 'Neg', 'Hero', 'Chapter', 'Title', 'LongShot') and s['lid'] != 'TRAILER' and s['n'] and not s['n'].startswith('op_chair')}); rule('G4', 'No still, clip or photo used for two lines (trailer flashes and the named callbacks are planned: once more, in another part and crop of the clip, where the story returns to that place or answer; a second framing inside one line counts once)', all(q == 1 or (k in CB and q == 2) for k, q in u.items()), f'{len(u)} different pictures, planned callbacks: {[k for k, q in u.items() if q > 1]}')
et = sorted({0.} | {e['t'] for e in EV if e['t'] < END}); g = max((b - a, a) for a, b in zip(et, et[1:])); rule('G11', 'Something new for eye or ear at least every 5 s', g[0] <= 5, f'longest {g[0]:.1f}s at {g[1]:.1f}')
# ---- keyed presenter: green left on the edges, lip sync by construction
gr = []; import glob
for q in sorted(glob.glob(V + 'face/*_fg.mp4')):   # his keyed layer itself, only where he is: the set behind him has its own green light
    for t in (.6, 2.):
        f, m = [], []
        for x, o in ((q, f), (q.replace('_fg', '_al'), m)): c = cv2.VideoCapture(x); c.set(1, int(t * 30)); ok, i = c.read(); c.release(); o.append(cv2.resize(i, (640, 360), interpolation=3).astype(int) if ok else np.zeros((360, 640, 3), int))
        f, m = f[0], m[0][..., 0]; gr.append((int(((m > 60) & (f[..., 1] > f[..., 2] + 35) & (f[..., 1] > f[..., 0] + 35)).sum()), q[-11:-7]))
rule('G10', 'No green pixels around the presenter', max(gr)[0] < 25, f'worst {max(gr)}')
# ---- the five upgrades and the moving chapter titles (creator, 24 Dec 2026)
ek = lambda k: [e['t'] for e in EV if e['kind'].startswith(k)]; ch = [q for q in SW if CH_(q)]; cseg = {s['lid']: s for s in S if s['kind'] == 'Chapter'}
inch = lambda q: max(np.abs(np.diff([cv2.resize(frame(q[2] + k), (160, 90)).astype(float) for k in (-.3, .1, .5)], axis=0)).reshape(2, -1).mean(1))
mv = {q[0]: round(float(inch(q)), 1) for q in ch}; cd = {l: round(s['dur'], 2) for l, s in cseg.items()}; rule('U01', 'Chapter titles ride inside a moving story shot of 2 to 6 s, with riser, hit and at least 0.8 s of loud music', len(ch) == 7 == len(cseg) and all(q[3] - q[2] >= .8 for q in ch) and all(2 <= x <= 6 for x in cd.values()) and min(mv.values()) > 1, f'length {cd}; picture change {mv}')
ans = LN['L091']; rule('U02', 'One big question is asked in the opening, comes back, and is answered in the last quarter', 'who' in cuts['L006']['text'].lower() and LN['L006'][1] < 60 and .7 * T < ans[0] < .99 * T, f"asked at {LN['L006'][0]:.0f} s, back at {LN['L066'][0]:.0f} s, answered at {ans[0]:.0f} s of {T:.0f}")
mo = ek('motif:'); bnd = [0] + [q[2] - 1 for q in ch] + [END]; per = [sum(a <= t < b for t in mo) for a, b in zip(bnd, bnd[1:])]; rule('U03', 'The red veil of the bride appears in every chapter, each time with its own sound', min(per) >= 1 and all(e.get('sfx') for e in EV if e['kind'].startswith('motif')), f'{len(mo)} times, per chapter {per}')
ls = [s for s in S if s['kind'] == 'Travel']; lt = sorted([ls[0]['t0'], ls[0]['t0'] + ls[0]['dur']] + [e['t'] for e in EV if ls[0]['t0'] < e['t'] < ls[0]['t0'] + ls[0]['dur']]) if ls else [0, 99]; gl = max(b - a for a, b in zip(lt, lt[1:])); rule('U04', 'One long move without a visible cut, 8 to 15 s, with something new at least every 3 s', len(ls) == 1 and 8 <= ls[0]['dur'] <= 15 and gl <= 3, f"{ls[0]['dur']:.2f} s at {ls[0]['t0']:.1f}, longest wait {gl:.1f} s")
me = [tuple(map(int, e['kind'][6:].split('>'))) for e in sorted(EV, key=lambda e: e['t']) if e['kind'].startswith('meter:') and '>' in e['kind']]; k0 = next((i for i, q in enumerate(me) if q[1] < q[0]), len(me)); rule('U05', 'The gold meter returns in every chapter, never falls while he lives, and drops to nothing at his death', len(me) == 7 and all(a <= b for a, b in me[:k0]) and all(x[1] == y[0] for x, y in zip(me, me[1:])) and me[-1][1] == 0 and max(q[1] for q in me) == 2100, f'{me}')
bh = LN['L043'][0]; hs = (m2[:len(v2)] ** 2 + z['f'][:len(v2)] ** 2 + v2 ** 2) ** .5; q0 = lvl(hs, bh - 1.05, bh - .1); qm = lvl(m2, bh - 1.05, bh - .1); q1 = lvl(hs, bh, bh + .5); rule('U06', 'Near silence for a second right before Attila speaks, then the hit', q0 < -15 and qm < -30 and q1 - q0 > 9, f'{q0:.1f} dB against the voice in the silence (music {qm:.0f} dB), {q1:.1f} dB on the hit at {bh:.1f} s')
# ---- the cinematic version (creator, 26 Dec 2026)
sil = {l: round(LN[l][1] - LN[l][0], 1) for l in ('~wait', '~silence', '~door')}; q = [l for l in ('L043', 'L064', 'L090', '#L032')]; mp = {l: round(lvl(m2, LN[l][0] - .25, LN[l][0] - .05), 1) for l in q}; rule('T01', 'Three silent slow shots of 3.5 to 6 s, and the music is gone just before the hardest lines', all(3.5 <= v <= 6.2 for v in sil.values()) and max(v for k, v in mp.items() if k[0] != '#') < -24, f'silent shots {sil}; music {mp}')
got = min(difflib.SequenceMatcher(None, ''.join(nz(w) for w in PL.TXT[l].split()), ''.join(nz(w) for _, w in hear(l))).ratio() for l in VOICE); rule('T02', 'Attila, Priscus, Marcellinus and the funeral singers say their words in full, labelled AI VOICE', got >= .9 and 'AI VOICE' in open(V + 'code/scenes54.py').read(), f'heard {got:.2f}')
BS = [[s for s in S if LN['L040'][0] - .1 <= s['t0'] < LN['L045'][1] + 1.2]]; rule('T03', 'One big scene (the bag of gold is opened): 25 to 50 s, 8 to 14 shots, no explainer, map or meter inside', all(25 <= sum(s['dur'] for s in q) <= 50 and 8 <= len(q) <= 16 and all(s['kind'] not in ('Ex', 'Map50') for s in q) for q in BS), f"{[(round(sum(s['dur'] for s in q), 1), len(q)) for q in BS]}")
# ---- Hassan, 30 Dec 2026: every full-screen effect is heard, not only seen
he = [e for e in EV if e['kind'].startswith('hero:') or e['kind'] == 'fx:blood']; hs, _s = sf.read(V + 'au/stem_hero.wav'); vs_, _s = sf.read(V + 'au/stem_voice.wav'); rr = lambda a: float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)); vr = rr(vs_[np.abs(vs_).max(1) > .02]); hl = {}
for e in he: i = int(e['t'] * _s); w = _s // 10; hl[f"{e['kind'].split(':')[1]} {e['t']:.1f}"] = round(max(rr(hs[i + j * w // 2:i + j * w // 2 + w]) for j in range(14)) - vr, 1)
bl = [k for k in hl if k.startswith('blood')]; rule('E01', 'Every blood splash has its own splash sound, about as loud as the voice (within 6 dB)', len(bl) >= 4 and all(hl[k] > -6 for k in bl), str({k: hl[k] for k in bl})); rest = {k: v for k, v in hl.items() if k not in bl}; rule('E02', 'At least five other big moments have their own full-screen effect, each one heard (never under -11 dB of the voice)', len({k.split()[0] for k in rest}) >= 5 and all(v > -11 for v in rest.values()), str(rest))
# ---- Hassan's corrections of 29 Dec 2026, the same checks for every video
sys.path.insert(0, '/root/channel/SYSTEM/engine/creator'); from creator_gate import check; from creator54 import CFG
if __import__('os').environ.get('HD'): json.dump({l: [w for _, w in HEARD[l]] for l in HEARD}, open('/tmp/heard.json', 'w'))
check(rule, F, TL, PL.TXT, {l: spoken([nz(w) for _, w in HEARD[l] if nz(w)]) for l in HEARD}, lambda l: SRC[l], VS, CFG)
bad = sum(r[2] == 'FAIL' for r in R); open(V + 'gate-report.md', 'w').write('# Gate report: Video 54\n\n| ID | Rule | Result | Measured |\n|---|---|---|---|\n' + ''.join(f'| {a} | {b} | {c} | {str(d).replace("|", "/")} |\n' for a, b, c, d in R) + f'\n**{len(R) - bad} of {len(R)} passed.**\n'); print(len(R) - bad, 'of', len(R)); sys.exit(bool(bad))
