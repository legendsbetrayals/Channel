"""lbv5 internal test reel (native 2560x1440): two sections of video 43 v4 re-cut with the v5 engine.
Proves: native-1440 graphics, 5.8b face key + side stage, 6.9a vintage card, 5.6a explainers, captions, events.json
(picture and sound from one list), 4.6 one-voice pass, 7.3a SFX windows. Usage: python3 reel5.py [plan|video|audio|all]"""
import sys, json, os, numpy as np, cv2, soundfile as sf, subprocess
sys.path.insert(0, '/home/claude/lbv5')
from core import *
from elements import *
import audio as AU

PI = '/home/claude/v43/pilot/'; B = PI + 'build/'; SC = PI + 'stills/scene/'; OUT = '/home/claude/lbv5/reel/'; os.makedirs(OUT, exist_ok=True)
POR = '/mnt/user-data/uploads/L&B/Claude Work/_portraits/'
T4 = json.load(open(B + 'timeline4.json')); EVN = {e['id']: e for e in T4['events']}
SEGS = [(290.60, 346.30), (628.80, 650.10)]            # v4 timeline sections
def r(t):
    """v4 time -> reel time"""
    o = 0.0
    for a, b in SEGS:
        if a <= t <= b: return o + t - a
        o += b - a
    raise ValueError(t)
DUR = sum(b - a for a, b in SEGS); JOIN = SEGS[0][1] - SEGS[0][0]
def L(i): e = EVN[i]; return r(e['a0']), r(e['a1'])

# ---------------- words (for the caption bar and word-exact cues) ----------------
ASR = json.load(open(B + 'asr_v4.json'))
def words(i):
    e = EVN[i]; txt = e['text'].split(); a, b = e.get('sp0', e['a0']), e.get('sp1', e['a1'])
    aw = [w for w in ASR if a - 0.1 <= w['s'] <= b + 0.05]
    if len(aw) == len(txt): return [dict(w=t, s=r(w['s']), e=r(min(w['e'], b))) for t, w in zip(txt, aw)]
    tot = sum(len(t) + 1 for t in txt); out = []; x = a
    for t in txt:
        d = (b - a) * (len(t) + 1) / tot; out.append(dict(w=t, s=r(x), e=r(x + d))); x += d
    return out
def wt(i, word):
    for w in words(i):
        if w['w'].strip('.,?!').lower() == word.strip('.,?!').lower(): return w['s']
    raise KeyError(word)

# ---------------- portraits ----------------
POR_ = {k: load_rgb(POR + f) for k, f in [('ney', 'ney.jpg'), ('marmont', 'marmont.jpg'), ('napoleon', 'napoleon.jpg'), ('murat', 'murat.jpg')]}

# ---------------- plan: one list drives picture AND sound ----------------
def plan():
    S_ = []; E_ = []
    def still(i, img, z0=1.04, z1=1.12, fx=0.5, fy=0.45, t0=None, t1=None):
        a, b = L(i); S_.append(dict(kind='still', a=t0 if t0 is not None else a, b=t1 if t1 is not None else b, img=SC + img, z0=z0, z1=z1, fx=fx, fy=fy, id=i))
    a, b = L('L047'); still('L047', 's_marmont_camp.png')
    S_.append(dict(kind='el', fn='vintage', a=wt('L047', 'Marshal') - 0.15, b=b, spec=dict(t0=wt('L047', 'Marshal') - 0.15, portrait='marmont', name='AUGUSTE MARMONT',
               years='1774 – 1852', credit='Portrait, Wikimedia Commons', source='Wikimedia Commons', x=W * clear_x(np.array(Image.open(SC + 's_marmont_camp.png').convert('RGB'))), y=H * 0.46, rot=-3)))
    a, b = L('L048'); still('L048', 'n_young_friends.jpg', 1.10, 1.03); _, b49 = L('L049'); still('L049', 's_marmont_duke.png')
    S_.append(dict(kind='el', fn='timeline', a=a + 0.2, b=b49, spec=dict(t0=a + 0.2, points=[dict(date='1793', label='Siege of Toulon', t=wt('L048', 'Toulon')),
               dict(date='1808', label='Duke of Ragusa', t=wt('L049', 'Duke'))])))
    a, b = L('L050'); S_.append(dict(kind='face', a=a, b=b, line='L050', bg=SC + 's_marmont_camp.png'))
    S_.append(dict(kind='el', fn='vintage', a=wt('L050', 'Marmont,') - 0.1, b=b, spec=dict(t0=wt('L050', 'Marmont,') - 0.1, portrait='marmont', name='MARMONT',
               years='traitor or realist?', credit='Wikimedia Commons', x=W * 0.24, y=H * 0.46, rot=3, w=400)))
    a, b = L('N2'); still('N2', 's_marmont_choice.png', 1.03, 1.14, 0.5, 0.40, t1=wt('N2', 'Your'))
    S_.append(dict(kind='split', a=wt('N2', 'Your'), b=wt('N2', 'enemy') - 0.25, spec=dict(t0=wt('N2', 'Your'), left='YOUR FRIEND', right='YOU', title='LOYALTY OR EVERYTHING?'), l='napoleon', rr='marmont'))
    still('N2', 's_tsar.png', 1.03, 1.12, t0=wt('N2', 'enemy') - 0.25)
    S_.append(dict(kind='cap', c=dict(type='CAP', text='KEEP EVERYTHING', t=[wt('N2', 'keep'), wt('N2', 'everything.')], end=b - 0.05, tier='B')))
    a, b = L('L051'); still('L051', 'n_marmont_letters.jpg', 1.12, 1.04)
    S_.append(dict(kind='cap', c=dict(type='CAP', text='IN SECRET', t=[wt('L051', 'in'), wt('L051', 'secret')], end=wt('L051', 'secret') + 1.6, tier='B')))
    a, b = L('L052'); still('L052', 's_night_march.png', 1.04, 1.13)
    S_.append(dict(kind='el', fn='cause', a=a + 2.2, b=b, spec=dict(t0=a + 2.2, title='NIGHT OF 4 APRIL 1814', steps=[dict(text='Secret talks with Austria', t=a + 2.3),
               dict(text='Corps marched out at night', t=wt('L052', 'marched')), dict(text='Into the enemy lines', t=wt('L052', 'enemy'))])))
    a, b = L('L095'); still('L095', 's_nap_alone_window.png')
    S_.append(dict(kind='el', fn='mystery', a=a + 0.6, b=b, spec=dict(t0=a + 0.6, question='So who was the real traitor?', sub='Two marshals. Two betrayals.', stamp='YOU DECIDE', t_stamp=b - 0.9)))
    a, _ = L('L096'); _, b = L('L097')
    S_.append(dict(kind='split', a=a, b=b, spec=dict(t0=a, left='MARMONT', right='NEY', title='WHO WAS THE REAL TRAITOR?'), l='marmont', rr='ney'))
    a, b = L('L098'); still('L098', 's_ney_two_masters.png'); _, b2 = L('L099'); still('L099', 's_ney_wall.png', t0=b)
    a, b = L('L100'); S_.append(dict(kind='face', a=a, b=b, line='L100', bg=SC + 's_nap_dawn.png'))
    a, b = L('L101'); still('L101', 's_paris_fallen.png', 1.03, 1.10)
    S_.append(dict(kind='cap', c=dict(type='CAP', text='ON THE BATTLEFIELD', t=[wt('L101', 'on'), wt('L101', 'the'), wt('L101', 'battlefield.')], end=b, tier='A')))
    for s in S_:
        if s['kind'] == 'cap': s['a'] = s['c']['t'][0] - 0.3; s['b'] = s['c']['end'] + 0.2
    # ---------- sound from the same list ----------
    for s in S_:
        if s['kind'] == 'el':
            E_ += {'vintage': vintage_events, 'timeline': timeline_events, 'cause': cause_chain_events, 'mystery': mystery_events}[s['fn']](s['spec'])
        elif s['kind'] == 'split': E_ += split_events(s['spec'])
        elif s['kind'] == 'cap':
            c = dict(s['c']); c.setdefault('tier', 'B'); E_ += caption_events(c)
        elif s['kind'] == 'face': E_.append(ev(s['a'] - 0.05, 'whoosh2', 'transition', 0.3, 'face in'))
        elif s['kind'] == 'still' and s['a'] > 0.1: E_.append(ev(s['a'] - 0.06, 'whoosh1', 'transition', 0, 'cut ' + s['id']))
    # scene beds (in-scene ambience) and foley
    for i, sfx in [('L047', 'f_fire'), ('N2', 'f_fire'), ('L052', 'steps'), ('L051', 'quill')]:
        a, b = L(i); E_.append(dict(ev(a, sfx, 'bed', 0, 'scene bed ' + i), dur=b - a, fade=0.6))
    E_.append(ev(JOIN - 0.25, 'braam', 'impact', 0, 'section join'))
    chunks = []
    for i in ['L047', 'L048', 'L049', 'N2', 'L051', 'L052', 'L095', 'L096', 'L097', 'L098', 'L099', 'L101']:
        chunks += build_chunks([dict(words=words(i))])
    json.dump(dict(scenes=S_, events=sorted(E_, key=lambda e: e['t']), chunks=chunks, dur=DUR), open(OUT + 'events.json', 'w'), indent=1, default=float)
    print('scenes', len(S_), 'sound events', len(E_), 'caption chunks', len(chunks), 'dur', round(DUR, 2))

# ---------------- face layer ----------------
FACE = '/home/claude/v43/pilot/facecam/out3/'
FM = json.load(open('/home/claude/v43/pilot/facecam/face4k_map.json'))
def face_sync(line, a_reel):
    """lip-sync: cross-correlate the phone's own audio for this take with the voice under the reel"""
    t4k = FM[line]['t4k']; d = FM[line]['dur']
    fa = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t4k), '-t', str(d), '-i', '/home/claude/v43/pilot/facecam/face4k.mov', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout
    fa = np.abs(np.frombuffer(fa, np.float32)); vo = sf.read(OUT + 'voice_raw.wav')[0]; vo = vo.mean(1) if vo.ndim == 2 else vo
    vo = np.abs(vo[::6][int((a_reel - 1.0) * 8000):int((a_reel + d + 1.0) * 8000)])
    k = np.ones(160) / 160; fe = np.convolve(fa, k, 'same')[::40]; ve = np.convolve(vo, k, 'same')[::40]
    c = np.correlate(ve - ve.mean(), fe - fe.mean(), 'valid'); off = np.argmax(c) / 200.0
    return a_reel - 1.0 + off     # reel time where face frame 0 plays

# ---------------- video ----------------
def video(f0=0, f1=None, tag=''):
    P = json.load(open(OUT + 'events.json')); S_ = P['scenes']; chunks = P['chunks']; N = int(DUR * FPS)
    faces = {}; g26 = []
    for s in S_:
        if s['kind'] == 'face':
            ta = face_sync(s['line'], s['a'])                     # reel time where source moment t4k is HEARD
            meta = json.load(open(FACE + s['line'] + '.json'))     # the face file starts at t_start (pre-roll for the key)
            pre = FM[s['line']]['t4k'] - meta['t_start']
            t0 = ta - pre                                          # reel time where face frame 0 must play (11 Dec fix: pre-roll was dropped)
            faces[s['line']] = (t0, RGBAReader(FACE + s['line'] + '.mkv', 1760, 1440)); s['f_t0'] = t0
            # G26 lip sync (exact): source moment SEEN vs source moment HEARD at each frame of the line
            errs = []
            for t in np.arange(s['a'], s['b'], 1 / FPS):
                fidx = int(round((t - t0) * FPS)); seen = meta['t_start'] + fidx / FPS; heard = FM[s['line']]['t4k'] + (t - ta)
                errs.append(abs(seen - heard))
            g26.append(dict(line=s['line'], max_err_s=round(float(max(errs)), 4), frames=len(errs), pre_roll=round(pre, 3)))
            print('face', s['line'], 'frame0 at reel', round(t0, 3), 'max seen-vs-heard', round(max(errs), 4), 's')
    if not tag: json.dump(g26, open(OUT + 'G26_lipsync.json', 'w'), indent=1)
    enc = encoder(OUT + f'reel_video{tag}.mp4'); f1 = f1 or N
    caps = [dict(s['c'], tier=s['c'].get('tier', 'B')) for s in S_ if s['kind'] == 'cap']
    for fi in range(f0, f1):
        t = fi / FPS
        act = [s for s in S_ if s['a'] <= t < s['b']]
        base = next((s for s in act if s['kind'] in ('still', 'face', 'split')), None)
        if base is None:   # hold the nearest picture scene
            base = min([s for s in S_ if s['kind'] in ('still', 'face', 'split')], key=lambda s: min(abs(t - s['a']), abs(t - s['b'])))
        cv = Canvas(); u = cl((t - base['a']) / max(0.1, base['b'] - base['a']))
        if base['kind'] == 'still':
            fr = warp_cover(load_rgb(base['img']), base['z0'] + (base['z1'] - base['z0']) * ease(u), base['fx'], base['fy'], out=(PW, PH)).astype(np.float32)
        elif base['kind'] == 'split':
            fr = split_screen(cv, None, t, base['spec'], POR_[base['l']], POR_[base['rr']])
        else:
            bg = warp_cover(load_rgb(base['bg']), 1.06 + 0.04 * u, 0.3, 0.45, out=(PW, PH)).astype(np.float32)
            q = (PW // 4, PH // 4); bg = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, q), (0, 0), 6), (PW, PH)) * 0.42   # side stage: soft, dark
            t0, rd = faces[base['line']]; fidx = int(round((t - t0) * FPS)); rgba = rd.get(max(0, fidx))
            z = 1.0 + 0.035 * ease(u)
            fr = face_comp(bg, rgba, z, cx_l=520 + 993 / S, cy_l=330, place_x_l=520)
        fr = vignette(fr, 0.45)
        for s in act:
            if s['kind'] == 'el':
                sp = dict(s['spec'])
                if 'portrait' in sp: sp['portrait'] = POR_[sp['portrait']]
                {'vintage': vintage_card, 'timeline': timeline, 'cause': cause_chain, 'mystery': mystery_card}[s['fn']](cv, t, sp)
        fr = comp(fr, cv)
        fr, _ = big_caption(fr, t, caps)
        if base['kind'] != 'face':
            cb = Canvas(); caption_bar(cb, t, chunks); fr = comp(fr, cb)
        # fade in / out of the whole reel, dip at the join
        k = min(cl(t / 0.5), cl((DUR - t) / 0.6), 1 - 0.85 * max(0, 1 - abs(t - JOIN) / 0.18))
        enc.stdin.write(np.clip(fr * k, 0, 255).astype(np.uint8).tobytes())
        if fi % 150 == 0: print('frame', fi, '/', f1, flush=True)
    enc.stdin.close(); enc.wait()

# ---------------- audio ----------------
SFXD = {}
for d in ['/home/claude/v43/eng/sfx/', '/home/claude/v43/pilot/sfx4/']:
    for f in os.listdir(d):
        if f.endswith('.wav'): SFXD[f[:-4]] = d + f
def audio_build():
    V, sr = sf.read(B + 'voice_v4.wav'); V = V.astype(np.float32); V = V.mean(1) if V.ndim == 2 else V
    M, _ = sf.read(B + 'music4_bed.wav'); M = M.astype(np.float32)
    parts = []; mparts = []
    for a, b in SEGS: parts.append(V[int(a * sr):int(b * sr)]); mparts.append(M[int(a * sr):int(b * sr)])
    fl = int(0.02 * sr)
    for p in parts: p[:fl] *= np.linspace(0, 1, fl); p[-fl:] *= np.linspace(1, 0, fl)
    v = np.concatenate(parts); m = np.concatenate(mparts); sf.write(OUT + 'voice_raw.wav', v, sr)
    sents = []
    for i in ['L047', 'L048', 'L049', 'L050', 'N2', 'L051', 'L052', 'L095', 'L096', 'L097', 'L098', 'L099', 'L100', 'L101']:
        e = EVN[i]; sents.append((r(e.get('sp0', e['a0'])), r(e.get('sp1', e['a1'])), i))
    v2, rep = AU.one_voice(v, sents); bad = AU.one_voice_check(rep)
    json.dump(dict(report=rep, failing=bad), open(OUT + 'G20_one_voice.json', 'w'), indent=1, default=float)
    print('G20 one-voice: sentences', len(rep), 'failing', len(bad)); [print('  ', b) for b in bad]
    P = json.load(open(OUT + 'events.json')); N = len(v2); vpk = AU.voice_peak_db(v2)
    speech = np.abs(v2) > 0.02; sp = np.convolve(speech.astype(np.float32), np.ones(sr // 4) / (sr // 4), 'same')
    sfx, placed = AU.place_sfx(N, P['events'], SFXD, vpk, sp)
    badw, rows = AU.measure_windows(placed, SFXD, vpk, sp)
    json.dump(dict(voice_peak_db=vpk, placed=placed, measured=rows, outside_window=badw), open(OUT + 'G21_sfx_windows.json', 'w'), indent=1, default=float)
    print('G21 sfx windows: placed', len(placed), 'outside', len(badw)); [print('  ', b) for b in badw[:12]]
    # music: dip 1.2 s of silence before the tier-A caption at the end (7.5a), duck already in the v4 bed
    sfx, gs_ = AU.voice_guard(v2, sfx); mg, gm_ = AU.voice_guard(v2, m[:N] * 10 ** (-2 / 20)); print('voice guard: deepest SFX dip', round(gs_, 1), 'dB, music', round(gm_, 1), 'dB')
    rest = mg + sfx;   # 11 Dec feedback: voice up 2 dB against the music
    vc = AU.voice_clarity(v2, rest); json.dump(vc, open(OUT + 'G25_voice_clarity.json', 'w'), indent=1)
    print('G25 voice clarity:', vc)
    mix = np.stack([v2, v2], 1) + rest
    sf.write(OUT + 'mix_pre.wav', mix, sr, subtype='FLOAT'); AU.loudnorm(OUT + 'mix_pre.wav', OUT + 'mix.wav')
    r_ = subprocess.run(['ffmpeg', '-hide_banner', '-i', OUT + 'mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('loudness:', ' | '.join(l.strip() for l in r_.splitlines()[-12:] if ('I:' in l or 'Peak:' in l)))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('plan', 'all'): plan()
    if cmd in ('audio', 'all'): audio_build()
    if cmd in ('video', 'all'): video()
    if cmd == 'frames':
        for t in map(float, sys.argv[2:]): video(int(t * FPS), int(t * FPS) + 1, tag=f'_{t}')
