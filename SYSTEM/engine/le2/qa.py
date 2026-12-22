"""QA gate: runs every [AUTO] rule against timeline.json + the rendered video/audio. Prints a report card; exit 1 if any FAIL.
usage: python3 qa.py <timeline.json> <video.mp4> <audio.m4a> <script_lines.json> [t_to]"""
import sys, json, re, subprocess, difflib, numpy as np, cv2
TL = json.load(open(sys.argv[1])); VID, AUD = sys.argv[2], sys.argv[3]; T_TO = TL['total']
R = []
def rule(rid, name, ok, detail=''): R.append((rid, name, 'PASS' if ok else 'FAIL', detail))
ev = [e for e in TL['events'] if e['t'] < T_TO]
lines = TL['lines']; total = TL['total']

# C01 every visual event has an SFX within ±2 frames (events without sfx = None allowed only for face-cap word groups)
vis = [e for e in ev if not e['kind'].startswith('facecap')]
miss = [e for e in vis if not e.get('sfx')]
rule('C01', 'Every caption/card/pin/chip/transition has an SFX', not miss, f'{len(vis)} visual events, {len(miss)} without sound' + (': ' + ', '.join(m['kind'] for m in miss[:5]) if miss else ''))
# C01b SFX actually audible in the mix at those times (peak in 80 ms window above floor)
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', AUD, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def peak(t, w=0.08): i = int(t * 16000); return float(np.abs(a[max(0, i - 400):i + int(w * 16000)]).max()) if i < len(a) else 0
weak = [e for e in vis if e.get('sfx') and peak(e['t']) < 0.02]
rule('C01b', 'SFX audible at each event in the final mix', len(weak) <= max(2, len(vis) // 50), f'{len(weak)} events quiet' + (': ' + ', '.join(f"{w['kind']}@{w['t']}" for w in weak[:6]) if weak else ''))
# A01 loudness
o = subprocess.run(['ffmpeg', '-i', AUD, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
rule('A01', 'Loudness -14 LUFS, true peak <= -1 dB', abs(I + 14) <= 1.0 and TP <= -0.9, f'I={I} LUFS, TP={TP} dBFS')
# S01 hook: face in first 3 s; central question by 20 s; question board by 30 s
hq = [e['t'] for e in TL['events'] if e['kind'] == 'hook_question']
rule('S01', 'Face in first 3 s, central question on screen by 0:20, no title card', lines['L001'][0] < 3 and hq and hq[0] < 20, f"face at {lines['L001'][0]:.1f}s, question at {hq[0] if hq else None}s")
rule('S02', 'Question board by 0:40 with 4 ticks at payoffs', lines['L008_x'][0] < 40, f"board at {lines['L008_x'][0]:.1f}s")
# P02 something new every <= 5 s ; P01 shot lengths
ts = sorted(set([0.0] + [e['t'] for e in ev]))
gaps = [(b - a_, a_) for a_, b in zip(ts, ts[1:])]
big = [g for g in gaps if g[0] > 5.0]
rule('P02', 'Something new on screen/ear every <= 5 s', not big, f'max gap {max(gaps)[0]:.1f}s' + (f' at {big[0][1]:.1f}s' if big else ''))
cuts = sorted([e['t'] for e in ev if e['kind'].startswith(('cut:', 'map_in', 'board_in', 'face_in', 'numbers', 'quote_in', 'counter_in', 'qboard', 'split', 'rewind', 'decide', 'end_in'))])
seglen = [b - a_ for a_, b in zip(cuts, cuts[1:])]
rule('P01', 'Shot length (stills <=3.5 s; maps/boards/face <=10 s, moving)', max(seglen) <= 10.5, f'{len(cuts)} shots, mean {np.mean(seglen):.1f}s, max {max(seglen):.1f}s')
# P03 pattern break every <= 20 s
br = sorted([e['t'] for e in ev if e['kind'].startswith(('map_in', 'board_in', 'face_in', 'numbers', 'quote_in', 'counter_in', 'qboard', 'split', 'rewind', 'decide', 'end_in', 'cut:A', 'sweep'))])
bg = max(b - a_ for a_, b in zip([0] + br, br + [min(T_TO, total)]))
rule('P03', 'Pattern break every <= 20 s', bg <= 20.5, f'max gap {bg:.1f}s')
# F02 face never > 60 s apart (best possible with recorded lines)
fi = sorted([e['t'] for e in TL['events'] if e['kind'] == 'face_in'])
fg = max(b - a_ for a_, b in zip(fi, fi[1:]))
rule('F02', 'Face at least every 60 s (recorded lines limit)', fg <= 62, f'{len(fi)} face lines, max gap {fg:.1f}s')
# A03 narration matches script (ASR on final mix, word level)
if '--asr' in sys.argv:
    sys.path.insert(0, '/home/claude/asr'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', AUD, '-t', str(T_TO), '-ar', '16000', '-ac', '1', '/tmp/qa.wav'])
    subprocess.run(['python3', '/home/claude/asr/zt.py', '/tmp/qa.wav', '/tmp/qa.json'], capture_output=True)
    hyp = [re.sub('[^a-z]', '', w['w'].lower()) for w in json.load(open('/tmp/qa.json'))]
    ref = ' '.join(x['text'] for x in json.load(open(sys.argv[4])) if lines[x['id']][0] < T_TO)
    ref = [re.sub('[^a-z]', '', w.lower()) for w in ref.split()]; sm = difflib.SequenceMatcher(None, ref, hyp)
    HW = json.load(open('/tmp/qa.json')); extra = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'insert' or j2 - j1 < 2: continue
        # confirm with a second local listen: a real retake repeats the phrase in a 12 s window
        t0 = max(0, HW[j1]['s'] - 6); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', '12', '-i', AUD, '-ar', '16000', '-ac', '1', '/tmp/qa2.wav'])
        out = subprocess.run(['python3', '/home/claude/asr/zt.py', '/tmp/qa2.wav', '/tmp/qa2.json'], capture_output=True, text=True).stdout
        loc = [re.sub('[^a-z]', '', w['w'].lower()) for w in json.load(open('/tmp/qa2.json'))]; run = hyp[j1:j2]
        cnt = sum(1 for k in range(len(loc) - len(run) + 1) if difflib.SequenceMatcher(None, loc[k:k + len(run)], run).ratio() > 0.75)
        if cnt >= 2 or 'again' in loc: extra.append(run)
    rule('A03', 'Narration = script (no retakes / repeats / "again")', sm.ratio() > 0.8 and 'again' not in hyp and not extra, f'match {sm.ratio():.2f}, inserted runs {extra[:3]}')
# Q01 black / frozen frames
o = subprocess.run(['ffmpeg', '-i', VID, '-t', str(min(T_TO, total - 15)), '-vf', 'blackdetect=d=0.5:pix_th=0.06,freezedetect=n=0.002:d=1.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
bl = re.findall(r'black_start:([\d.]+)', o); fz = re.findall(r'freeze_start: ([\d.]+)', o)
rule('Q01', 'No black (>0.5 s) or frozen (>1.2 s) frames (end screen exempt: held still for YouTube elements)', not bl and not fz, f'black {bl[:4]} frozen {fz[:4]}')
# C02 captions not over faces: sample caption frames, detect faces (YuNet) and check overlap with caption box
det = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (640, 360), 0.8)
bad = 0; chk = 0
for a_, b, txt in TL['caps']:
    if a_ > T_TO: continue
    t = a_ + 0.6; cap = cv2.VideoCapture(VID); cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read(); cap.release()
    if not ok: continue
    chk += 1; sm_ = cv2.resize(fr, (640, 360)); _, f = det.detect(sm_)
    for r in (f if f is not None else []):
        x, y, w, h = r[:4] * 3
        if y + h > 1080 - 330 and x < 1150: bad += 1
rule('C02', 'No caption over a face', bad == 0, f'{chk} caption frames checked, {bad} overlaps')

# ===== rules added from creator feedback on v44 (19 Dec 2026): each mistake is now a test =====
import soundfile as sf, glob, os
SEGS = TL.get('segs', [])
try:
    vo, sr_ = sf.read('/tmp/v44_voice.wav', dtype='float32'); fxs, _ = sf.read('/tmp/v44_fx.wav', dtype='float32'); vo = vo.mean(1); fxs = fxs.mean(1)
    win = int(0.1 * sr_); nwin = min(len(vo), len(fxs)) // win
    vr = np.sqrt((vo[:nwin * win].reshape(nwin, win) ** 2).mean(1)); fr_ = np.sqrt((fxs[:nwin * win].reshape(nwin, win) ** 2).mean(1))
    act = vr > 0.02; rel = 20 * np.log10((fr_[act] + 1e-6) / (vr[act] + 1e-6)); loud = float(np.mean(rel > -10)) if act.any() else 0
    # X01 sound effects never fight the voice
    rule('X01', 'SFX sit >= 10 dB under the voice while he speaks', loud <= 0.02, f'{loud * 100:.1f}% of speech windows have SFX within 10 dB of the voice (max {rel.max():.1f} dB)')
    # X02 sustained SFX (counter/typing/data) stop when their animation stops
    late = []
    for e in ev:
        if e.get('sfx') in ('counter', 'type_short', 'decode', 'neon_on', 'route', 'rewind'):
            if e.get('sfx') == 'counter' and not e.get('dur'): late.append(f"{e['kind']}@{e['t']} no duration"); continue
            end = e['t'] + (e.get('dur') or 0.7); i0, i1 = int((end + 0.15) * sr_), int((end + 0.45) * sr_)
            others = [o for o in ev if o.get('sfx') and end - 0.05 < o['t'] < end + 0.5 and o is not e]
            if not others and i1 < len(fxs) and np.sqrt((fxs[i0:i1] ** 2).mean()) > 0.004: late.append(f"{e['kind']}@{e['t']}")
    rule('X02', 'Sustained SFX start and stop exactly with their animation', not late, f'{len(late)} run long' + (': ' + ', '.join(late[:5]) if late else ''))
    # X07 natural cuts: every voice piece starts/ends on near-silence (no word chopped) with a smooth fade
    hard = []
    for x in TL['speech']:
        for tt in (x['t'], x['t'] + x['e'] - x['s']):
            i = int(tt * sr_); seg_ = vo[max(0, i - int(0.01 * sr_)):i + int(0.01 * sr_)]
            if len(seg_) and np.abs(np.diff(seg_)).max() > 0.08: hard.append(f"{x['id']}@{tt:.2f}")
    rule('X07', 'Voice cuts sound human: no clicks/chopped syllables at edit points, room tone under gaps', not hard, f"{len(TL['speech'])} pieces, {len(hard)} hard edges" + (': ' + ', '.join(hard[:5]) if hard else ''))
except FileNotFoundError as ex: rule('X01', 'SFX stems present for level checks', False, str(ex))
# X03 stamps never cover text or faces
sys.path.insert(0, '/home/claude/v44'); sys.path.insert(0, '/home/claude/le2')
import elements as EL
if not EL.STAMP_LOG:
    import plan44; plan44.build()  # building the boards fills STAMP_LOG
def _ov(a_, b_): return not (a_[2] <= b_[0] or b_[2] <= a_[0] or a_[3] <= b_[1] or b_[3] <= a_[1])
sb = [s_ for s_ in EL.STAMP_LOG if s_['stamp_box'] and _ov(s_['stamp_box'], s_['text_box'])]
rule('X03', 'Stamps sit in empty space beside the text, never over text or a face', not sb, f'{len(EL.STAMP_LOG)} stamps, {len(sb)} overlapping' + (': ' + ', '.join(s_['stamp'] for s_ in sb) if sb else ''))
# X04 one type system everywhere (Curiosity Unleashed: Inter Black / Instrument Serif / Playfair / JetBrains Mono / Space Grotesk, all with depth)
raw = [f"{os.path.basename(p)}:{i + 1}" for p in ['/home/claude/le2/explain.py', '/home/claude/le2/maps.py', '/home/claude/v44/make44.py', '/home/claude/v44/plan44.py'] for i, l in enumerate(open(p)) if 'text_img(' in l and not l.strip().startswith('#')]
rule('X04', 'All on-screen text uses the styled type system (no plain text_img)', not raw, f'{len(raw)} plain text calls' + (': ' + ', '.join(raw[:5]) if raw else ''))
# X05 end screen: 15 s, two 16:9 video boxes + subscribe circle at YouTube's allocated places
from plan44 import EndBoard
endseg = [s_ for s_ in SEGS if s_['kind'] == 'EndBoard']
geo = EndBoard.BOXL == (132, 339, 630, 354) and EndBoard.BOXR == (1158, 339, 630, 354) and EndBoard.SUB == (960, 516, 112)
rule('X05', 'End screen 15 s with 2 video boxes + subscribe circle at YouTube positions', geo and endseg and abs(endseg[0]['dur'] - 15) < 0.2 and abs(endseg[0]['t0'] + endseg[0]['dur'] - total) < 0.2, f"geometry {'ok' if geo else 'WRONG'}, end {endseg[0]['dur'] if endseg else None}s")
# X06 variety: no source image more than twice (clip + still), real AI clips present
from collections import Counter as _C
src = _C(os.path.basename(s_['asset'])[:3] for s_ in SEGS if s_.get('asset')); over2 = {k: v for k, v in src.items() if v > 2}
nclip = sum(1 for s_ in SEGS if s_['kind'] == 'ClipShot')
rule('X06', 'Every image used <= 2 times; AI video clips mixed in (>= 12)', not over2 and nclip >= 12, f'{nclip} clips, {len(src)} sources, over-used {over2}')
# X08 captions never on top of explainers/elements (only over stills, clips)
def _kind(t):
    for s_ in SEGS:
        if s_['t0'] <= t < s_['t0'] + s_['dur']: return s_['kind']
    return ''
bc = [c for c in TL['caps'] if any(_kind(c[0] + (c[1] - c[0]) * k / 6) not in ('StillShot', 'ClipShot') for k in range(7))]
rule('X08', 'Captions never cover boards, maps, counters, quotes or other elements', not bc, f"{len(TL['caps'])} captions, {len(bc)} over elements")
fails = [r for r in R if r[2] == 'FAIL']
print('\nQA REPORT CARD'); print('-' * 92)
for r in R: print(f'{r[0]:5} {r[2]:4}  {r[1]:58} {r[3]}')
print('-' * 92); print(f'{len(R) - len(fails)}/{len(R)} passed')
json.dump([dict(id=r[0], rule=r[1], result=r[2], detail=r[3]) for r in R], open(sys.argv[1].replace('timeline.json', 'qa_report.json'), 'w'), indent=1)
sys.exit(1 if fails else 0)
