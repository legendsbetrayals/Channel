"""v4 voice edit: pull quotes out of the narration and put the characters' own voices in (skill 3.9).
Writes voice_v4.wav, timeline4.json (events with new times, VOICE events), tmap4.json (old->new map)."""
import json, subprocess, numpy as np, soundfile as sf
B = '/home/claude/v43/pilot/build/'; VO = '/home/claude/v43/pilot/voices_v4/'
SR = 48000
x, _ = sf.read(B + 'voice_final.wav')
EV = json.load(open(B + 'timeline.json')); E = {e['id']: e for e in EV}

def load(name):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', VO + name, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(p, np.float32).astype(np.float64)
    # trim leading/trailing silence, keep 40 ms
    env = np.abs(a) > 0.01; idx = np.where(env)[0]
    a = a[max(0, idx[0] - int(0.04 * SR)): idx[-1] + int(0.08 * SR)]
    # level match to the narrator (rms over speech) then a touch quieter
    return a
def rms(a): s = a[np.abs(a) > 0.01]; return np.sqrt((s ** 2).mean()) if len(s) else 1
NR = rms(x)
W = lambda eid, w: next(q for q in E[eid]['words'] if q['w'].strip(',.').lower() == w.strip(',.').lower())

def snap(t):
    # move a cut to the quietest 20 ms point just before t (never inside the next word's onset)
    best, bt = 9, t
    for q in np.arange(t - 0.25, t + 0.001, 0.01):
        r = np.sqrt((x[int(q * SR):int((q + 0.02) * SR)] ** 2).mean())
        if r < 0.004: bt = q
        if r < best: best, bq = r, q
    return bt if bt != t or best >= 0.004 and False else (bt if np.sqrt((x[int(t * SR):int((t + 0.02) * SR)] ** 2).mean()) > 0.004 else t) if bt != t else bq
# edits: (cut_from, cut_to, insert_voice, pre, post, event_id_for_voice, speaker, text)
EDITS = [
    (E['L006']['v0'] + 0.05, E['L007']['v0'], 'V1_napoleon_obey.mp3', 0.25, 0.35, 'V1', 'NAPOLEON', 'The army will obey me.'),
    (W('L007', 'answers,')['e'] + 0.10, E['L008']['v0'], 'V2_ney_generals.mp3', 0.30, 0.40, 'V2', 'NEY', 'The army will obey its generals.'),
    (W('L069', 'promised')['e'] + 0.08, E['L069']['v1'], 'V3_ney_cage.mp3', 0.30, 0.40, 'V3', 'NEY', 'I will bring him back to Paris in an iron cage.'),
    (W('L070', 'troops')['e'] + 0.02, W('L070', 'troops')['e'] + 0.02, 'V4_ney_proclamation.mp3', 0.30, 0.30, 'V4', 'NEY', 'Officers, soldiers! The cause of the Bourbons is lost forever!'),
    (W('L084', 'blindfold')['e'] + 0.10, E['L084']['v1'], 'V5_ney_protest.mp3', 0.40, 0.70, 'V5', 'NEY', 'Soldiers! I protest against my condemnation—'),
    (W('N4', 'men.')['e'] + 0.12, W('N4', 'men.')['e'] + 0.12, 'V6_napoleon_will.mp3', 0.30, 0.45, 'V6', 'NAPOLEON', 'The two invasions of France were due to the treason of Marmont, Augereau, Talleyrand and La Fayette.'),
    # unverified claim removed: "Napoleon called him a martyr."
    (W('N4', 'all.')['e'] + 0.15, E['N4']['v1'], None, 0, 0.0, None, None, None),
]
EDITS = [(snap(c0), c1 if c1 == c0 else c1, *r) if c1 != c0 else (snap(c0), snap(c0), *r) for c0, c1, *r in EDITS]
EDITS.append((512.89, 513.06, None, 0, 0.0, None, None, None))  # 'in the Paris' -> 'in Paris'
EDITS.sort(key=lambda e: e[0])

segs = []; tmap = []; vev = []
pos = 0.0; out_t = 0.0
def fade(a, n=int(0.012 * SR)):
    a = a.copy(); n = min(n, len(a) // 2)
    if n: a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a
for c0, c1, vf, pre, post, vid, spk, txt in EDITS:
    keep = x[int(pos * SR):int(c0 * SR)]
    tmap.append([pos, c0, out_t]); segs.append(fade(keep)); out_t += len(keep) / SR
    if vf:
        a = load(vf); a = a * (NR / rms(a)) * 0.95
        segs.append(np.zeros(int(pre * SR))); out_t += pre
        vev.append(dict(id=vid, kind='voice_char', speaker=spk, text=txt, a0=out_t, a1=out_t + len(a) / SR))
        segs.append(fade(a)); out_t += len(a) / SR
        segs.append(np.zeros(int(post * SR))); out_t += post
    pos = c1
keep = x[int(pos * SR):]; tmap.append([pos, len(x) / SR, out_t]); segs.append(fade(keep))
y = np.concatenate(segs); sf.write(B + 'voice_v4.wav', y.astype(np.float32), SR)

def M(t):
    """old time -> new time; times inside a removed span map to the span start"""
    for a, b, o in tmap:
        if a <= t <= b: return o + (t - a)
    for a, b, o in tmap:
        if t < a: return o
    return tmap[-1][2] + (tmap[-1][1] - tmap[-1][0])
json.dump(tmap, open(B + 'tmap4.json', 'w'))

# rebuild events
EV4 = []
cuts = [(c0, c1) for c0, c1, *_ in EDITS]
def removed(t): return any(c0 <= t < c1 for c0, c1 in cuts if c1 > c0)
for e in EV:
    e = dict(e)
    if 'words' in e: e['words'] = [dict(w, s=M(w['s']), e=M(w['e'])) for w in e['words'] if not removed(w['s'])]
    for k in ('a0', 'a1', 'sp0', 'sp1', 'v0', 'v1'):
        if k in e: e[k] = M(e[k])
    if e['id'] == 'L006':
        e['text'] = ''; e['words'] = []
    EV4.append(e)
# voice events attach to their host line
host = {'V1': 'L006', 'V2': 'L007', 'V3': 'L069', 'V4': 'L070', 'V5': 'L084', 'V6': 'N4'}
for v in vev: v['host'] = host[v['id']]
# timeline order and v0/v1 of following lines: keep v0 of each line = previous v1
EV4.sort(key=lambda e: e['v0'])
for i in range(1, len(EV4)): EV4[i - 1]['v1'] = EV4[i]['v0']
EV4[-1]['v1'] = len(y) / SR
json.dump(dict(events=EV4, voices=vev, dur=len(y) / SR), open(B + 'timeline4.json', 'w'), indent=0)
print('new duration', round(len(y) / SR, 2), 'old', round(len(x) / SR, 2))
for v in vev: print(v['id'], v['speaker'], round(v['a0'], 2), round(v['a1'], 2))
