"""Build the final voice track and the shot timeline for the pilot.
- voice: voice48_clean.wav (48 kHz) + the six new lines, pauses tightened only inside real silence
- every sentence gets exact audio in/out and word times on the final clock
- shot boundaries sit in the pauses (never inside a word)"""
import json, re, difflib, subprocess, numpy as np, soundfile as sf
PI = '/home/claude/v43/pilot/'
SR = 48000
V, _ = sf.read(PI + 'audio/voice48_clean.wav'); V = V.mean(1) if V.ndim == 2 else V
S = json.load(open(PI + 'sentences48.json')); SD = {s['id']: s for s in S}
WA = json.load(open(PI + 'words48_clean.json'))

def rms_env(a):
    n = int(0.02 * SR); m = len(a) // n
    return np.sqrt((a[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
ENV = rms_env(V); TH = np.percentile(ENV, 99) * 10 ** (-38 / 20)      # silence = 38 dB under speech peaks

def silence_between(t_a, t_b):
    """longest silent run (>=60 ms) between two times; returns (start, end) or None"""
    a = max(0, int(t_a / 0.02)); b = min(len(ENV), int(t_b / 0.02) + 1)
    q = ENV[a:b] < TH; best = None; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 3 and (best is None or j - i > best[1] - best[0]): best = (i, j)
            i = j
        else: i += 1
    if best is None: return None
    return (a + best[0]) * 0.02, (a + best[1]) * 0.02

BOUND = {}     # id -> (speech start, speech end) on the voice48_clean clock
_ids = [x['id'] for x in S]
for i, x in enumerate(S):
    BOUND[x['id']] = [x['ws'], x['we']]
for i in range(len(S) - 1):
    p, n = S[i], S[i + 1]
    lo = min(p['we'], n['ws']) - 0.45; hi = max(p['we'], n['ws']) + 0.25
    sil = silence_between(lo, hi)
    if sil: BOUND[p['id']][1] = sil[0]; BOUND[n['id']][0] = sil[1]; BOUND[p['id']].append('gap')
    else: BOUND[p['id']].append('joined')
# first and last
sil = silence_between(max(0, S[0]['ws'] - 1.0), S[0]['ws'] + 0.2); BOUND[S[0]['id']][0] = sil[1] if sil else S[0]['ws']
sil = silence_between(S[-1]['we'] - 0.3, S[-1]['we'] + 1.5); BOUND[S[-1]['id']][1] = sil[0] if sil else S[-1]['we']
def speech_bounds(ws, we, k=None):
    return BOUND[k][0], BOUND[k][1]

# ---------- new lines ----------
NEW = {}
for k, f in [('N1', 'eq_n1_subscribe'), ('N2', 'eq_n2_room_marmont'), ('N3', 'eq_n3_room_ney'), ('N4', 'eq_n4_lastdot'), ('N5', 'eq_n5_index'), ('N6', 'eq_n6_pointer')]:
    a, sr = sf.read(PI + f'audio/new/tight/{f}.wav'); a = a.mean(1) if a.ndim == 2 else a
    assert sr == SR
    NEW[k] = a
NEWTXT = {
 'N1': ["If your history books left this night out, subscribe.", "They left out a lot more than this."],
 'N2': ["Now put yourself in his place.", "You are Marmont.", "Your oldest friend is counting on your army, and the enemy is offering to let you keep everything."],
 'N3': ["You are Ney.", "You promised the king a cage, and now your old emperor is only a few days' march away."],
 'N4': ["But Napoleon left his own answer in his will, written on Saint Helena.", "He blamed France's defeat on the treason of four men.", "Marmont's name came first.", "Ney's was not on the list at all.", "Napoleon called him a martyr."],
 'N5': ["On my Betrayal Index, Marmont scores 25 out of 30.", "Deep trust, total loss, and secret talks with the enemy while his emperor waited.", "Ney, who paid with his life, scores far lower."],
 'N6': ["And while you wait, the story of how Alexander the Great's own generals tore his empire apart is on your screen right now."]}

def asr_words(a):
    sf.write('/tmp/_n.wav', a, SR)
    subprocess.run(['python3', '/home/claude/asr/zt.py', '/tmp/_n.wav', '/tmp/_n.json'], capture_output=True)
    return json.load(open('/tmp/_n.json'))

# ---------- order of events ----------
ids = [s['id'] for s in S]
def after(x, y, lst): i = lst.index(x); lst.insert(i + 1, y)
def before(x, y, lst): i = lst.index(x); lst.insert(i, y)
order = ['OPEN'] + ids
after('L011', 'TRAILER', order)
before('L051', 'N2', order)
after('L054', 'N1', order)
after('L069', 'N3', order)
after('L094', 'N4', order); after('N4', 'N5', order)
order.append('N6'); order.append('ENDHOLD')
SILENT = {'OPEN': 3.2, 'TRAILER': 11.0, 'ENDHOLD': 1.5}

# ---------- assemble audio ----------
out = []; t = 0.0; EV = []
GAP = 0.42
BEAT_AFTER = {'L007': 0.85, 'L044': 0.95, 'L063': 0.95, 'L011': 0.6, 'L089': 0.7, 'L094': 0.8}
last_id = None
# sentences that run straight into each other in the recording (same breath) are kept joined
prev_src_end = None
for k in order:
    if k in SILENT:
        d = SILENT[k]; out.append(np.zeros(int(d * SR))); EV.append(dict(id=k, a0=t, a1=t + d, kind='silent')); t += d; prev_src_end = None; continue
    if k in NEW:
        a = NEW[k]
        # trim to speech with 0.08 / 0.15 pads
        env = rms_env(a); th = np.percentile(env, 99) * 10 ** (-38 / 20); loud = np.where(env > th)[0]
        s0 = max(0, loud[0] * 0.02 - 0.08); s1 = min(len(a) / SR, (loud[-1] + 1) * 0.02 + 0.15)
        seg = a[int(s0 * SR):int(s1 * SR)].copy()
        if out and EV and EV[-1]['kind'] != 'silent': out.append(np.zeros(int((GAP - 0.23) * SR)) + 0); t += GAP - 0.23
        f = int(0.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        w = asr_words(seg)
        EV.append(dict(id=k, a0=t, a1=t + len(seg) / SR, kind='new', sp0=t + 0.08, sp1=t + len(seg) / SR - 0.15, asr=[dict(w=x['w'], s=round(t + x['s'], 3), e=round(t + x['e'], 3)) for x in w]))
        out.append(seg); t += len(seg) / SR; prev_src_end = None; continue
    s = SD[k]
    sp0, sp1 = speech_bounds(s['ws'], s['we'], k)
    src0 = sp0 - 0.08; src1 = sp1 + 0.15
    if prev_src_end is not None:
        gap_src = sp0 - prev_sp1
        if last_id in BEAT_AFTER:
            out.append(np.zeros(int((BEAT_AFTER[last_id] - 0.23) * SR))); t += BEAT_AFTER[last_id] - 0.23
        elif gap_src < 0.55 or BOUND[last_id][-1] == 'joined':                       # natural short pause: keep the original audio between them untouched
            src0 = prev_src_end
        else:
            out.append(np.zeros(int((GAP - 0.23) * SR))); t += GAP - 0.23
    seg = V[int(src0 * SR):int(src1 * SR)].copy()
    f = int(0.008 * SR)
    if prev_src_end is None or src0 != prev_src_end: seg[:f] *= np.linspace(0, 1, f)
    EV.append(dict(id=k, a0=t, a1=t + len(seg) / SR, kind='voice', src=s['src'], src0=src0, sp0=t + (sp0 - src0), sp1=t + (sp1 - src0), text=s['text']))
    out.append(seg); t += len(seg) / SR
    prev_src_end = src1; prev_sp1 = sp1; last_id = k
# fade the tail of any segment that is followed by an inserted gap
VO = np.concatenate(out)
sf.write(PI + 'build/voice_final.wav', VO, SR, subtype='PCM_24')

# ---------- words on the final clock (script spelling, ASR timing) ----------
FIX = {'Michael': 'Michel', 'Marshall': 'Marshal', 'Jochim': 'Joachim', 'Murath,': 'Murat,', 'Murath': 'Murat', 'Morat': 'Murat', 'Lipzig,': 'Leipzig,',
       'Taylor': 'Talleyrand,', 'Rand,': '', 'corpse,': 'Corps,', 'Isonne': 'Essonne', 'of': 'of', 'Anna': 'Ana', 'Gustav': 'Auguste'}
def script_words(text):
    out = []
    for w in text.split():
        w2 = FIX.get(w, w)
        if w2: out.append(w2)
    return out
NUM = {'4th,': ['fourth'], '1814,': ['eighteen', 'fourteen'], '1814': ['eighteen', 'fourteen'], '60,000': ['sixty', 'thousand'], '1804,': ['eighteen', 'oh', 'four'], '18': ['eighteen'],
       '1812,': ['eighteen', 'twelve'], '12th,': ['twelfth'], '1st,': ['first'], '1815,': ['eighteen', 'fifteen'], '1813,': ['eighteen', 'thirteen'], '1793.': ['seventeen', 'ninety', 'three'],
       '31st,': ['thirty', 'first'], '6th,': ['sixth'], '14th,': ['fourteenth'], '7th,': ['seventh'], '48': ['forty', 'eight'], '17': ['seventeen'], '25': ['twenty', 'five'], '30.': ['thirty']}
def align(sw, asr, t0, t1):
    toks = []; own = []
    for i, w in enumerate(sw):
        key = w.lower()
        for x in (NUM.get(key) or re.findall(r"[a-z']+", key.replace('-', ' ')) or [key]): toks.append(x); own.append(i)
    heard = [x['w'].lower() for x in asr]
    sm = difflib.SequenceMatcher(None, toks, heard, autojunk=False)
    st = [None] * len(sw); en = [None] * len(sw)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i = own[a + k]; x = asr[b + k]
            if st[i] is None: st[i] = x['s']
            en[i] = x['e']
    # interpolate gaps
    known = [i for i in range(len(sw)) if st[i] is not None]
    if not known: st = list(np.linspace(t0, t1, len(sw), endpoint=False)); en = st[1:] + [t1]
    else:
        for i in range(len(sw)):
            if st[i] is None:
                lo = max([j for j in known if j < i], default=None); hi = min([j for j in known if j > i], default=None)
                a = en[lo] if lo is not None else t0; b = st[hi] if hi is not None else t1
                cnt = (hi if hi is not None else len(sw)) - (lo if lo is not None else -1) - 1
                pos = i - (lo if lo is not None else -1) - 1
                st[i] = a + (b - a) * pos / max(1, cnt); en[i] = a + (b - a) * (pos + 1) / max(1, cnt)
    return [dict(w=w, s=round(float(s), 3), e=round(float(e), 3)) for w, s, e in zip(sw, st, en)]

for e in EV:
    if e['kind'] == 'voice':
        s = SD[e['id']]; sh = e['a0'] - e['src0']
        asr = [dict(w=w['w'], s=w['s'] + sh, e=w['e'] + sh) for w in WA if s['ws'] - 0.3 <= w['s'] <= s['we'] + 0.05]
        e['words'] = align(script_words(e['text']), asr, e['sp0'], e['sp1'])
        e['shift'] = sh
    elif e['kind'] == 'new':
        txt = ' '.join(NEWTXT[e['id']]); e['text'] = txt
        e['words'] = align(script_words(txt), e['asr'], e['sp0'], e['sp1'])
        # sentence splits inside a new line
        subs = []; wi = 0
        for sent in NEWTXT[e['id']]:
            n = len(script_words(sent)); ws_ = e['words'][wi:wi + n]; subs.append(dict(text=sent, s=ws_[0]['s'], e=ws_[-1]['e'])); wi += n
        e['subs'] = subs

# ---------- shot boundaries: inside the pause, >=0.12 s after the last word, never inside a word ----------
for i, e in enumerate(EV):
    if i == 0: e['v0'] = 0.0; continue
    p = EV[i - 1]
    pend = p.get('sp1', p['a1']); nst = e.get('sp0', e['a0'])
    if nst - pend > 0.12: e['v0'] = round(pend + min(0.30, (nst - pend) * 0.55), 3)
    else:
        # run-on speech: cut on the quietest 20 ms between the two words
        fe = rms_env(VO); a = int((min(pend, nst) - 0.18) / 0.02); b = int((max(pend, nst) + 0.18) / 0.02)
        k = a + int(np.argmin(fe[a:b])); e['v0'] = round(k * 0.02 + 0.01, 3); e['runon'] = True
for i, e in enumerate(EV): e['v1'] = EV[i + 1]['v0'] if i + 1 < len(EV) else round(len(VO) / SR, 3)
json.dump(EV, open(PI + 'build/timeline.json', 'w'), indent=0)
print('total', round(len(VO) / SR, 2), 's ; events', len(EV))
short = [(e['id'], round(e['v1'] - e['v0'], 2)) for e in EV if e['v1'] - e['v0'] < 1.6]
print('short shots:', short)

# ---------- validation: every splice must start and end in silence ----------
bad = []
for i, e in enumerate(EV):
    if e['kind'] != 'voice': continue
    if i and abs(EV[i - 1]['a1'] - e['a0']) < 1e-6 and EV[i - 1]['kind'] == 'voice': continue   # continuous audio, no splice
    a0 = int(e['src0'] * SR); w = V[a0:a0 + int(0.04 * SR)]
    lvl = np.sqrt((w ** 2).mean() + 1e-12)
    if lvl > TH * 1.5: bad.append((e['id'], 'starts inside sound', round(20 * np.log10(lvl / TH), 1)))
print('splice check:', bad if bad else 'all splices start in silence')
gaps = [round(EV[i + 1].get('sp0', EV[i + 1]['a0']) - EV[i].get('sp1', EV[i]['a1']), 2) for i in range(len(EV) - 1)]
print('pause range', min(gaps), max(gaps))
