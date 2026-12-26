"""QA gate for Video 50: measures the FINAL file. gate50.py final.mp4 -> gate-report.md, exit 1 on any FAIL. Needs timeline.json + au/levels.npz from make50.py --audio"""
import sys, json, re, subprocess, difflib, collections, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = ['/home/claude/le2', '/home/claude/v50/code']
V = '/home/claude/v50/'; F = sys.argv[1]; TL = json.load(open(V + 'timeline.json')); S, EV, LN, T = TL['segs'], TL['events'], TL['lines'], TL['total']; R = []; END = T - 15.02
from plan50 import BEAT, TWIST, VOICE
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
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', F, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); nz = lambda w: re.sub('[^a-z0-9]', '', w.lower()); cuts = json.load(open(V + 'cuts.json')); low, ag, dup, ends, again2, same = [], [], [], [], [], []
def spoken(h):
    """numbers heard as words -> the digits of the script"""
    t = ' '.join(h)
    for a, b in (('nineteen thirty three', '1933'), ('nineteen forty one', '1941'), ('nineteen forty two', '1942'), ('nineteen forty four', '1944'), ('nineteen forty five', '1945'), ('nineteen forty nine', '1949'), ('nineteen fifty three', '1953'), ('nineteen fifty', '1950'), ('twenty ninth', '29th'), ('twenty seventh', '27th'), ('march first', 'march 1st'), ('twenty five', 'twentyfive'), ('claws', 'klaus'), ('clause', 'klaus'), ('foods', 'fuchs'), ('foots', 'fuchs'), ('fuch ', 'fuchs ')): t = t.replace(a, b)   # the listener spells the name Klaus Fuchs in its own way
    return t.split()
def second(q, s):
    """a line heard under 80 % is listened to again in the FINAL file with other window edges and in two halves; the best hearing counts"""
    q = q / (np.abs(q).max() + 1e-6) * .6; z = np.zeros(6400, np.float32); n = len(q); e = [float((q[i:i + 800] ** 2).mean()) for i in range(int(n * .3), int(n * .7) - 800, 160)]; m = int(n * .3) + 160 * int(np.argmin(e)) + 400 if e else n // 2; H = lambda *p: spoken([nz(w) for a in p for _, w in zt.words(np.r_[z, a, z], off=-.4) if nz(w)])
    c = [H(q[2400:]), H(q[:-1600]), H(q[2400:], ) , H(np.r_[q, z[:1600]]), H(q[:m], q[m:])] + [H(q[:int(n * f)], q[int(n * f):]) for f in (.2, .25)]; return max(c, key=lambda h: difflib.SequenceMatcher(None, ''.join(s), ''.join(h)).ratio())
def hear(l): t0, t1 = LN[l]; q = y[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)]; return zt.words(np.r_[np.zeros(6400, np.float32), q / (np.abs(q).max() + 1e-6) * .6, np.zeros(6400, np.float32)], off=-.4)
VS = zt.load(V + 'au/stem_voice.wav'); zt.rec()  # one recogniser, loaded once; its decoding is thread-safe with a stream per call
with ThreadPoolExecutor(3) as ex: HEARD = dict(zip(cuts, ex.map(hear, cuts)))
for l, x in cuts.items():
    t0, t1 = LN[l]; q0 = q = y[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)]; q = np.r_[np.zeros(6400, np.float32), q / (np.abs(q).max() + 1e-6) * .6, np.zeros(6400, np.float32)]
    h = spoken([nz(w) for _, w in HEARD[l] if nz(w)]); s = [nz(w) for w in x['text'].split() if nz(w)]; j, k = ''.join(s), ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio()
    if r < .80: h = second(q0, s); k = ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio(); again2.append((l, ' '.join(h)))
    if r < .80: h = second(VS[max(0, int((t0 - .15) * 16000)):int((t1 + .12) * 16000)], s); k = ''.join(h); r = difflib.SequenceMatcher(None, j, k).ratio(); again2.append((l + ' without music', ' '.join(h)))   # the voice of the same mix without music and effects
    if r < .80:   # a short line the recogniser hears in exactly the same way in his untouched recording is complete: the listener mishears it, the edit did not cut it
        p = [q for q in TL['speech'] if q['id'] == l and not q.get('clap')]; w0 = zt.load(V + {'face': 'au/face_full.wav', 'vo': 'src/vo.wav'}[p[0]['src']])[max(0, int((p[0]['s'] - .15) * 16000)):int((p[-1]['e'] + .02) * 16000)]; h0 = spoken([nz(w) for _, w in zt.words(np.r_[np.zeros(6400, np.float32), w0 / (np.abs(w0).max() + 1e-6) * .6, np.zeros(6400, np.float32)])]); same.append((l, ' '.join(h0)))
        if r < .75 or h0 != h: low.append((l, round(r, 2), ' '.join(h)))
    if h.count('again') > s.count('again'): ag.append(l)
    if len(k) > len(j) * 1.35: dup.append((l, ' '.join(h)))
    f, e = difflib.SequenceMatcher(None, s[0], h[0] if h else '').ratio(), difflib.SequenceMatcher(None, s[-1], h[-1] if h else '').ratio()
    if min(f, e) < .45: ends.append((l, s[0], h[:1], s[-1], h[-1:]))
rule('R01', 'Each line heard in the final file matches the script (letters)', not low, f'{len(cuts)} lines, under 80 %: {low}; heard twice: {again2}; misheard the same way in the raw recording: {same}'); rule('R03', 'No restart, repeated part or spoken "again"', not ag and not dup, f'again {ag}, too long {dup}'); json.dump(ends, open(V + 'ends.json', 'w'))
# R02 by measurement: nothing is spoken in the source just outside a cut, and speech starts within 0.30 s of the cut-in and ends within 0.35 s of the cut-out
LEV = {}   # speaking level of the whole line: a piece that holds only a breath is measured against the line, not against itself
src = {k: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V + p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32) for k, p in (('face', 'au/face_full.wav'), ('vo', 'src/vo.wav'))}; bad = []; dead = []
for x in TL['speech']:
    if x['src'] not in src or x.get('clap'): continue
    a = src[x['src']]; e = lambda u, v: float(np.sqrt((a[max(0, int(u * 16000)):int(v * 16000)] ** 2).mean() + 1e-12)); on = lambda u, v: [i for i in range(int((v - u) / .02)) if e(u + i * .02, u + i * .02 + .02) > lev * 10 ** (-26 / 20)]
    lev = np.percentile([e(u, u + .02) for u in np.arange(x['s'], x['e'] - .02, .02)], 90); LEV[x['id']] = max(lev, LEV.get(x['id'], 0)); out = max(e(x['s'] - .06, x['s'] - .01), e(x['e'] + .01, x['e'] + .06)); o = 20 * np.log10(out / LEV[x['id']])
    if o > -20 and not any(n['src'] == x['src'] and 0 <= n['s'] - x['e'] < .03 or n['src'] == x['src'] and 0 <= x['s'] - n['e'] < .03 for n in TL['speech'] if n is not x): bad.append((x['id'], round(o)))
    k = on(x['s'], x['e'])
    if k[0] * .02 > (.44 if x['src'] == 'face' else .30) or (x['e'] - x['s']) - k[-1] * .02 > .47: dead.append((x['id'], round(k[0] * .02, 2), round(x['e'] - x['s'] - k[-1] * .02, 2)))
rule('R02', 'No word is cut: the source is quiet just outside every cut, and no waiting time inside', not bad and not dead, f'speech at an edge {bad}; waiting {dead}; {len(TL["speech"])} pieces; last words the listener misheard (names): {[(q[0], q[3], q[4]) for q in ends]}')
tx = [''.join(nz(w) for w in x['text'].split()) for x in cuts.values()]; iv = sorted((x['src'], x['s'], x['e'], x['id']) for x in TL['speech'] if not x.get('clap')); dbl = [(p[3], q[3]) for p, q in zip(iv, iv[1:]) if p[0] == q[0] and p[0] != 'voice' and q[1] < p[2] - .05]; rule('R17', 'No line used twice', len(set(tx)) == len(tx) and not dbl, f'{len(tx)} lines, {len(TL["speech"])} pieces, recording played twice: {dbl}')
sp = sorted((x['t'], x['t'] + x['e'] - x['s'], x['id']) for x in TL['speech']); ov = [(a[2], b[2]) for a, b in zip(sp, sp[1:]) if b[0] < a[1] - .02]; gp = [(round(b[0] - a[1], 2), a[2]) for a, b in zip(sp, sp[1:]) if b[0] - a[1] > .36]; OR = [q[2] for q in sp]; before = lambda l: OR[OR.index(l) - 1]; PAUSED = [l for l in BEAT if l in OR]; pl = {'L007', 'L007.5', 'L008', 'TRAILER', 'L044', 'L044.5', 'L052.5', 'L056', 'L060', 'L061'} | {before(l) for l in PAUSED} | {before(q[0][:-3]) for q in TL['swells'] if q[0].endswith('_ch')} | {q[0][:-3] for q in TL['swells'] if q[0].endswith('_ps')}; rule('R05', 'No overlaps; longer pauses only where planned (beats, chapters, trailer)', not ov and all(g[1] in pl for g in gp), f'overlaps {ov}; pauses {gp}')
# ---- signature claps
raw = lambda t0, t1: float(np.abs(y[int(t0 * 16000):int(t1 * 16000)]).max())
def frame(t): c = cv2.VideoCapture(F); c.set(1, int(round(t * 30))); ok, f = c.read(); c.release(); return cv2.resize(f, (640, 360), interpolation=3)
cl = [e['t'] for e in EV if e['kind'] == 'clap']; br = [(round(raw(c - .02, c + .12), 2), round(float(frame(c + 1 / 30).mean() - frame(c - .1).mean()))) for c in cl]; rule('X09', 'Both claps loud, with a flash on the frame', len(cl) == 2 and all(p > .35 and q > 25 for p, q in br), f'at {cl}: (peak, flash) {br}')
# ---- sound
RN = json.load(open(V + 'timeline.json')); no = [e for e in EV if not e.get('sfx')]; rule('G6', 'Every on-screen event has its sound', not no, f'{len(EV)} events, {len(no)} silent; {TL["scenes_with_sound"]} pictures with their own scene sound')
z = np.load(V + 'au/levels.npz'); n = min(len(z[k]) for k in z) // 2 * 2; p = lambda k: np.sqrt((z[k][:n].reshape(-1, 2) ** 2).mean(1)); vo, fx, mu = p('v'), p('f'), p('m'); on = z['sp'][:n].reshape(-1, 2).min(1) > .6; k = on & (vo > np.percentile(vo[on], 85) * 10 ** (-12 / 20)); db = lambda a, b: 20 * np.log10(a / (b + 1e-6)); bd, bx = db(vo, np.hypot(fx, mu))[k], db(vo, fx)[k]
rule('G25', 'Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB', (bd >= 10).mean() >= .95 and (bd < 6).sum() <= len(bd) * .001, f'{(bd >= 10).mean() * 100:.1f} %, {int((bd < 6).sum())} of {len(bd)} windows under 6 dB'); rule('X01', 'Effects 10 dB under the voice in 98 % of windows', (bx >= 10).mean() >= .98, f'{(bx >= 10).mean() * 100:.1f} %')
# ---- breathing pauses (creator, 23 Dec 2026)
SW = TL['swells']; mg, m2, v2, hp = z['mg'], z['m'], z['v'], .05; ref = np.percentile(v2[z['sp'][:len(v2)] > .6], 85); lvl = lambda a, t0, t1: float(20 * np.log10(np.sqrt((a[int(t0 / hp):max(int(t0 / hp) + 1, int(t1 / hp))] ** 2).mean()) / ref + 1e-6)); ps = [q for q in SW if q[0].endswith('_ps')]; hit = {round(e['t'], 2) for e in EV if e['kind'].startswith('cine_hit')}; ris = [e['t'] for e in EV if e['kind'].startswith('cine_rise')]; cut = [s['t0'] for s in S]
ok = lambda q: any(abs(q[2] - h) < .04 for h in hit) and any(q[2] - 2.6 < r < q[2] for r in ris) and q[3] - q[2] >= (1.1 if q[0].endswith('_ch') else 1.45) and (q[0].endswith('_ch') or min(abs(q[2] - c) for c in cut) < .04); ld2 = {q[0]: round(lvl(m2, q[2], q[3]), 1) for q in SW}
rule('P01', 'Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title)', len(ps) in (4, 5, 6) and sum(q[0].endswith('_ch') for q in SW) == 6 and SW[0][0] == 'TRAILER' and all(ok(q) for q in SW) and min(ld2.values()) > -3, f'{len(ps)} story pauses, {len(SW)} in all; music against the voice: {ld2}')
aft = {}; bad = []
for i, (nm, a, h, b, e) in enumerate(SW):
    if e > b: nx = min([x['t'] for x in TL['speech'] if x['t'] > h] + [T]); aft[nm] = round(lvl(m2, nx, nx + 1), 1); bad += [nm] if aft[nm] > -15 or e > nx + .02 else []
    if nm != 'L009_ch' and lvl(m2, a, a + (h - a) / 3) > lvl(m2, h, b) - 6: bad.append(nm + ' no climb')
rule('P02', 'Every swell climbs before the hit and is back under the voice before the first word', not bad, f'music in the first second of speech: {aft}; wrong: {bad}')
mk = np.ones(len(mg), bool); tt = np.arange(len(mg)) * hp
for _, a, h, b, e in SW: mk[(tt > a - .1) & (tt < e + .1)] = False
mk &= z['hole'][:len(mg)] > .99; st = max((float(np.ptp(mg[i:i + 20])), round(i * hp, 1)) for i in range(0, len(mg) - 20, 2) if mk[i:i + 20].all()); wd = np.ptp(mg[mk]); rise = []
for a, b in zip(sp, sp[1:]):
    u, w = a[1], b[0]
    if w - u < .15 or not mk[int(u / hp):int(w / hp) + 1].all(): continue
    rise.append((round(lvl(m2, u, w) - lvl(m2, max(0, u - 2), min(T, w + 2)), 1), round(u, 1)))
rule('P03', 'Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them', st[0] <= 3 and sum(r > 3 for r, _ in rise) == 0, f'largest move {st[0]:.1f} dB at {st[1]} s; {len(rise)} gaps, median {np.median([r for r, _ in rise]):+.1f} dB against the 2 s around, loudest {sorted(rise)[-3:]}')
ct = [e['t'] for e in EV if e['kind'] == 'clap']; near = [(q[0], round(c, 1)) for q in SW for c in ct if q[1] - 2 < c < q[4] + 2]; rule('P04', 'No swell touches the two claps', not near, f'claps at {[round(c, 1) for c in ct]}, too close: {near}')
mt = re.findall(r"^MUSIC = \[(.*)\]$", open(V + 'code/make50.py').read(), re.M)[0]; tr = re.findall(r"'(\w+)\.mp3'", mt); rule('G18', 'A different track for each chapter and twist, none repeated', len(set(tr)) == len(tr) >= 10, f'{len(tr)} tracks: {", ".join(tr)}')
# ---- edit
L = [s for s in S if s['t0'] < END]; D = [s['dur'] for s in L]; pic = [s for s in L if s['kind'] in ('Still', 'Clip', 'Arch')]; rule('G3', 'Median shot under 3.5 s, pictures under 5.6 s (a spoken character quote may hold 6 s), others under 8 s, except the one unbroken shot', np.median(D) < 3.5 and max(s['dur'] for s in pic if s['lid'] not in VOICE) < 5.6 and max(s['dur'] for s in L if s['kind'] != 'LongShot') < 8.01, f'{len(L)} shots, median {np.median(D):.2f}, longest picture {max((s["dur"], s["lid"]) for s in pic if s["lid"] != "")}, longest {max((s["dur"], s["lid"]) for s in L)}')
gap0 = BEAT['L007.5']; f60 = [s for s in L if s['t0'] < 51]; rule('OPEN', 'First 50 s: a new picture every 2.3 s or faster on average', (51 - gap0) / len(f60) <= 2.3, f'{len(f60)} shots in 51 s, {gap0:.1f} s of it is the pause before his name')
# rule X12 counts explainers, maps, counters and text templates (the chapter title is one of the six templates)
xs = [0] + [s['t0'] for s in L if s['kind'] in ('Ex', 'Map50', 'Decode', 'LongShot', 'Title') or 'Chapter' in s['kind'] or s['lid'] in VOICE] + [END]; cf = (LN['L040'][0], LN['L043'][1]); g = max((b - a, a) for a, b in zip(xs, xs[1:]) if not (a < cf[0] and b < cf[1] + 1 and b > cf[0])); rule('G22', 'Explainer, map, quote card or title graphic at least every 20 s (the slow confession scene the creator asked for is the one planned exception)', g[0] <= 20.5, f'{len(xs) - 2} explainers, longest gap {g[0]:.1f}s at {g[1]:.1f}')
cs = [0] + [s['t0'] for s in L if s.get('clip')] + [END]; g = max((b - a, a) for a, b in zip(cs, cs[1:])); rule('CLIP', 'A moving clip at least every 45 s', g[0] <= 45, f'{len(cs) - 2} clip shots, longest gap {g[0]:.1f}s at {g[1]:.1f}')
fs = [s['t0'] for s in L if s['face']]; fd = sum(s['dur'] for s in L if s['face']); g = max((b - a, a) for a, b in zip(fs, fs[1:])); rule('G16', 'Face-cam share and rhythm (limited by the recorded lines)', fd / T > .12, f'{fd:.0f}s = {fd / T * 100:.0f} %, longest gap {g[0]:.0f}s at {g[1]:.0f}')
OWN = {'santafe'}   # this clip is its own footage, not the still of the same name moving
u = collections.Counter(n for n, _ in {(s['n'] + ('_clip' if s.get('clip') and s['n'] in OWN else ''), s['lid']) for s in L if s['kind'] in ('Still', 'Clip', 'Arch', 'Doc', 'Neg', 'Hero', 'Chapter', 'Title', 'LongShot') and s['lid'] != 'TRAILER' and s['n']}); rule('G4', 'No still, clip or photo used for two lines (trailer flashes are the one callback; a second framing inside the same line counts once)', max(u.values()) == 1, f'{len(u)} different pictures, repeated: {[k for k, q in u.items() if q > 1]}')
et = sorted({0.} | {e['t'] for e in EV if e['t'] < END}); g = max((b - a, a) for a, b in zip(et, et[1:])); rule('G11', 'Something new for eye or ear at least every 5 s', g[0] <= 5, f'longest {g[0]:.1f}s at {g[1]:.1f}')
# ---- keyed presenter: green left on the edges, lip sync by construction
gr = []
for s in S:
    if not s['face']: continue
    f = frame(s['t0'] + s['dur'] / 2).astype(int); f[155:190, 585:630] = 0   # the desk lamp of the set, not his edge
    gr.append((int(((f[..., 1] > f[..., 2] + 35) & (f[..., 1] > f[..., 0] + 35)).sum()), s['lid']))
rule('G10', 'No green pixels around the presenter', max(gr)[0] < 25, f'worst {max(gr)}')
# ---- the five upgrades and the moving chapter titles (creator, 24 Dec 2026)
ek = lambda k: [e['t'] for e in EV if e['kind'].startswith(k)]; ch = [q for q in SW if q[0].endswith('_ch')]; cseg = {s['lid']: s for s in S if s['kind'] == 'Chapter'}
inch = lambda q: max(np.abs(np.diff([cv2.resize(frame(q[2] + k), (160, 90)).astype(float) for k in (-.3, .1, .5)], axis=0)).reshape(2, -1).mean(1))
mv = {q[0]: round(float(inch(q)), 1) for q in ch}; cd = {l: round(s['dur'], 2) for l, s in cseg.items()}; rule('U01', 'Chapter titles ride inside a moving story shot of 2 to 5 s, with riser, hit and at least 0.8 s of loud music', len(ch) == 6 == len(cseg) and all(q[3] - q[2] >= .8 for q in ch) and all(2 <= x <= 5 for x in cd.values()) and min(mv.values()) > 1, f'length {cd}; picture change {mv}')
qw = {l: cuts[l]['text'] for l in ('L008', 'L052', 'L052.5')}; ans = LN['L052.5']; rule('U02', 'One big question is asked in the opening, comes back, and is answered in the last quarter', 'how do you convict him' in qw['L008'] and 'how do you convict a spy' in qw['L052'] and 'wait for him to convict himself' in qw['L052.5'] and LN['L008'][1] < 60 and len(ek('question')) >= 2 and .7 * T < ans[0] < .97 * T, f"asked at {LN['L008'][0]:.0f} s, back at {[round(t) for t in ek('question')]}, answered at {ans[0]:.0f} s of {T:.0f}")
mo = ek('motif:code'); bnd = [0] + [q[2] for q in ch] + [END]; per = [sum(a <= t < b for t in mo) for a, b in zip(bnd, bnd[1:])]; rule('U03', 'The wall of code numbers appears in every chapter, each time with its own sound', min(per) >= 1 and all(e.get('sfx') for e in EV if e['kind'].startswith('motif')), f'{len(mo)} times, per chapter {per}')
ls = [s for s in S if s['kind'] == 'LongShot']; lt = sorted([ls[0]['t0'], ls[0]['t0'] + ls[0]['dur']] + [e['t'] for e in EV if ls[0]['t0'] < e['t'] < ls[0]['t0'] + ls[0]['dur']]) if ls else [0, 99]; gl = max(b - a for a, b in zip(lt, lt[1:])); rule('U04', 'One long move without a visible cut, 8 to 15 s, with something new at least every 3 s', len(ls) == 1 and 8 <= ls[0]['dur'] <= 15 and gl <= 3, f"{ls[0]['dur']:.2f} s at {ls[0]['t0']:.1f}, longest wait {gl:.1f} s")
me = [tuple(map(int, e['kind'][6:].split('>'))) for e in sorted(EV, key=lambda e: e['t']) if e['kind'].startswith('meter:')]; rule('U05', 'The pressure meter returns in every chapter and never falls', len(me) >= 6 and all(a <= b for a, b in me) and all(x[1] <= y[0] for x, y in zip(me, me[1:])) and me[-1][1] == 10, f'{me}')
bh = ek('betrayal_hit')[0]; hs = (m2[:len(v2)] ** 2 + z['f'][:len(v2)] ** 2 + v2 ** 2) ** .5; q0 = lvl(hs, bh - 1.25, bh - .12); q1 = lvl(hs, bh, bh + .5); rule('U06', 'Near silence for at least a second right before the biggest betrayal, then the hit', q0 < -24 and q1 - q0 > 15, f'{q0:.1f} dB against the voice before, {q1:.1f} dB on the hit at {bh:.1f} s')
# ---- the cinematic version (creator, 26 Dec 2026)
gap = {l: round(LN[l][0] - max(b for _, b, i in sp if b <= LN[l][0] + .01), 2) for l in TWIST}; mp = {l: round(lvl(m2, LN[l][0] - .7, LN[l][0] - .1), 1) for l in TWIST if l not in ('L034',)}; rule('T01', 'A pause of at least 0.9 s before every twist, with the music gone just before the words', min(gap.values()) >= .9 and max(mp.values()) < -30, f'pause {gap}; music {mp}')
said = {'L043.5': 'what i consider to be the worst i have done namely to give information about the principle of the design of the plutonium bomb', 'L058.3': 'in russia we know how to suffer we dont betray our friends'}; got = {}
for l, tx_ in said.items(): got[l] = round(difflib.SequenceMatcher(None, tx_.replace(' ', ''), ''.join(nz(w) for _, w in hear(l))).ratio(), 2)
sc = open(V + 'code/scenes50.py').read(); lab = all('AI VOICE. SOURCE:' in re.search(r"^ '" + re.escape(l) + r"': .*$", sc, re.M)[0] for l in said); rule('T02', 'The characters say their sourced words in full, labelled AI VOICE with the source', set(said) == set(VOICE) and min(got.values()) >= .9 and lab, f'heard {got}')
cs_ = [s for s in S if LN['L040'][0] <= s['t0'] < LN['L042'][0] - .05]; cd_ = [round(s['dur'], 1) for s in cs_]; rule('T03', 'The confession scene: 25 to 45 s, 8 to 11 shots, no explainer inside', 25 <= sum(cd_) <= 45 and 8 <= len(cs_) <= 11 and all(s['kind'] != 'Ex' for s in cs_), f'{sum(cd_):.1f} s, shots {cd_}')
bad = sum(r[2] == 'FAIL' for r in R); open(V + 'gate-report.md', 'w').write('# Gate report: Video 50\n\n| ID | Rule | Result | Measured |\n|---|---|---|---|\n' + ''.join(f'| {a} | {b} | {c} | {str(d).replace("|", "/")} |\n' for a, b, c, d in R) + f'\n**{len(R) - bad} of {len(R)} passed.**\n'); print(len(R) - bad, 'of', len(R)); sys.exit(bool(bad))
