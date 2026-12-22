"""Overlays (chips, CU story text, emotion effects) + audio + render for v45. usage: make45.py [t_from] [t_to] [out] | --audio"""
import sys, json, subprocess, math, numpy as np, cv2, soundfile as sf
sys.path.insert(0, '/home/claude/le2'); sys.path.insert(0, '/home/claude/v45')
from core import *
from elements import chip_img
from render import Overlay, render, all_events, sfx, sfx_cut, place, SFXMAP, SR
import cutext as CT
import plan45 as P

segs, speech, lines, total = P.build()
ov = []
def seg_at(t): return next((s for s in segs if s['t0'] <= t < s['t0'] + s['dur']), segs[-1])
# ---- character chips (top-left)
chip_cache = {}
def chips_fn(t, fr):
    if seg_at(t).get('face') or type(seg_at(t)['shot']).__name__ in ('CUShot', 'EndBoard'): return
    x = 30
    for cid, name, role, lid, img in P.CHARS:
        if lid not in lines or t < lines[lid][0]: continue
        u = eout(ramp(t, lines[lid][0], 0.35)); key = cid
        if key not in chip_cache: chip_cache[key] = cv2.resize(chip_img(name, role, img, RED if cid == 'che' else CYAN, 150, 0), None, fx=0.6, fy=0.6)
        c = chip_cache[key]; over(fr, c, x, 22 - (1 - min(1, u)) * 40, min(1, u)); x += c.shape[1] + 6
ov.append(Overlay(0, total - 15, chips_fn, [(lines[l][0], 'chip:' + c, 'chip') for c, _, _, l, _ in P.CHARS if l in lines], 'chips'))
# ---- CU Story Overlay text on stills/clips (locked style; no running captions)
def story_fn_factory(lid, date, a, kw):
    t0 = lines[lid][0] + 0.25
    def fn(t, fr):
        k = type(seg_at(t)['shot']).__name__
        if k not in ('StillShot', 'ClipShot'): return
        CT.story_overlay(fr, t, date, a, kw, '', t0)
    return fn
for lid, (date, a, kw) in P.STORY.items():
    if lid in lines:
        a0, b0 = lines[lid]; ov.append(Overlay(a0 + 0.25, min(b0 + 0.2, a0 + 3.6), story_fn_factory(lid, date, a, kw), [(a0 + 0.25, 'story:' + lid, 'type_short')], 'story'))
# ---- hook question (top) after L001
hq0 = lines['L001'][1] - 3.0
def hq_fn(t, fr):
    u = eout(ramp(t, hq0, 0.3)); fade = 1 - ramp(t, hq0 + 3.0, 0.4)
    if seg_at(t).get('face'):
        items, w = CT.run([('Who betrayed ', 'serif', CT.WH), ('Che?', 'key', CT.Y)], 92); CT.draw_run(fr, items, 1180, 230, t, hq0)
ov.append(Overlay(hq0, hq0 + 3.4, hq_fn, [(hq0, 'hook_q', 'hit')], 'hook'))
# ---- face-cam explainer beside the presenter (CU 11d: every face line gets an element on its word)
FACE_EL = {'L001': ('5 SUSPECTS', None), 'L008': ('60 YEARS OF ARGUMENTS', '5'), 'L020': ('FAREWELL LETTER · 1965', None), 'L029': ('ALONE · BOLIVIA 1967', None),
           'L039': ('TRAITOR  OR  SCAPEGOAT?', None), 'L048': ('REAR GUARD · ALL DEAD', None), 'L049': ('SUBSCRIBE', None), 'L051': ('650  vs  17', None),
           'L056': ('THE OLD WOMAN', None), 'L067': ('WHO BETRAYED CHE?', None), 'L076': ('THE WRONG PERSON', None), 'L077': ('THE VERDICT', None),
           'L079': ('COMMENT: PARTY or PEÑA?', None), 'L080': ('NEXT: RICHARD SORGE', None)}
def face_el(lid, txt):
    t0 = lines[lid][0] + 0.6
    def fn(t, fr):
        side = 1 if (sum(1 for s in segs if s.get('face') and s['t0'] <= t) % 2) else 0
        x = 1500 if side else 420
        CT.panel(fr, (int((x - 380) / CT.S), 160, int((x + 380) / CT.S), 330), r=120, feather=60, a=0.55)
        CT.kicker(fr, txt, x, 150, t, t0)
    return fn
for lid, (txt, _) in FACE_EL.items():
    if lid in lines: a0, b0 = lines[lid]; ov.append(Overlay(a0 + 0.6, b0, face_el(lid, txt), [(a0 + 0.6, 'face_el', 'tick_big')], 'face_el'))
# ---- Emotion Effects library (each effect at most twice, synced SFX; stylised, no gore, no grain)
rng = np.random.RandomState(7)
SPL = None
def splat():
    global SPL
    if SPL is None:
        m = np.zeros((H, W), np.float32)
        for _ in range(26):
            cx, cy = rng.randint(200, W - 200), rng.randint(100, H - 100); r = rng.randint(10, 90)
            cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
            for _ in range(6):
                a = rng.rand() * 6.28; L = r + rng.randint(30, 180); cv2.line(m, (cx, cy), (int(cx + L * math.cos(a)), int(cy + L * math.sin(a))), 1, rng.randint(3, 12), cv2.LINE_AA)
        SPL = cv2.GaussianBlur(m, (0, 0), 2.5)
    return SPL
def fx_blood(t0):
    def fn(t, fr):
        u = t - t0
        if u < 0 or u > 2.4: return
        a = min(1, u / 0.08) * (1 - max(0, (u - 1.6) / 0.8)); m = splat()[..., None] * a * 0.85
        drip = np.roll(m, int(u * 40), axis=0) * 0.4; m = np.maximum(m, drip)
        fr[:] = fr * (1 - m) + np.array([10, 8, 120], np.float32) * m
        if u < 0.1: fr[:] = fr * 0.6 + np.array([20, 20, 200], np.float32) * 0.4
    return fn, [(t0, 'blood', 'gunshot'), (t0 + 0.05, 'blood_hit', 'hit')]
def fx_muzzle(t0):
    def fn(t, fr):
        for k in range(3):
            u = t - (t0 + k * 0.32)
            if 0 <= u < 0.09: fr[:] = fr * 0.55 + np.array([120, 200, 255], np.float32) * 0.45
            if 0 <= u < 0.25:
                dx, dy = int(14 * math.sin(u * 90)), int(10 * math.cos(u * 70)); A = np.float32([[1, 0, dx], [0, 1, dy]]); fr[:] = cv2.warpAffine(fr, A, (W, H), borderMode=cv2.BORDER_REFLECT)
    return fn, [(t0 + k * 0.32, 'muzzle', 'gunshot') for k in range(3)]
def fx_snuff(t0):
    def fn(t, fr):
        u = t - t0
        if u < 0: return
        d = min(1, u / 1.2); yy, xx = np.ogrid[:H, :W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
        v = np.clip(1 - (r / max(0.02, 0.8 * (1 - d))), 0, 1)[..., None] if d < 1 else 0; fr[:] = fr * v
    return fn, [(t0, 'candle_snuff', 'whoosh_soft'), (t0 + 1.2, 'silence_hit', 'hit')]
def fx_static(t0):
    def fn(t, fr):
        u = t - t0
        if 0 <= u < 1.0 and int(u * 30) % 3 != 2:
            n = (np.random.rand(H // 4, W // 4) * 255).astype(np.float32); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
            a = 0.35 * (1 - u); fr[:] = fr * (1 - a) + n * a
            y = int((u * 3 % 1) * H); fr[max(0, y - 6):y + 6] = 255
    return fn, [(t0, 'radio_static', 'data')]
def fx_shutter(t0):
    def fn(t, fr):
        u = t - t0
        if 0 <= u < 0.35:
            b = int(H / 2 * (1 - abs(u - 0.17) / 0.17)); fr[:b] = 0; fr[H - b:] = 0
        if 0.17 <= u < 1.8:
            fr[:] = cv2.cvtColor(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32) * 0.9 + fr * 0.1
            cv2.rectangle(fr, (60, 60), (W - 60, H - 60), (40, 40, 230), 3)
    return fn, [(t0, 'shutter', 'snap'), (t0 + 0.2, 'freeze', 'hit')]
def fx_push(t0):
    def fn(t, fr):
        u = t - t0
        if 0 <= u < 1.5:
            z = 1 + 0.08 * eout(u / 1.5); A = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); fr[:] = cv2.warpAffine(fr, A, (W, H), borderMode=cv2.BORDER_REFLECT)
    return fn, [(t0, 'push_in', 'riser'), (t0 + 1.4, 'push_hit', 'hit')]
def fx_burn(t0):
    def fn(t, fr):
        u = t - t0
        if 0 <= u < 3:
            yy, xx = np.ogrid[:H, :W]; e = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)).astype(np.float32)
            edge = np.clip(1 - e / (40 + 160 * min(1, u / 2)), 0, 1)[..., None]; fr[:] = fr * (1 - edge) + np.array([20, 80, 200], np.float32) * edge * 0.7
    return fn, [(t0, 'paper_burn', 'whoosh_soft')]
def fx_type(t0):
    return (lambda t, fr: None), [(t0 + k * 0.11, 'type', 'type_short') for k in range(8)]
EFFECTS = {'blood': fx_blood, 'muzzle': fx_muzzle, 'snuff': fx_snuff, 'static': fx_static, 'shutter': fx_shutter, 'push': fx_push, 'burn': fx_burn, 'type': fx_type, 'ink': fx_burn}
EFT = {'L046': 0.55, 'L063': 0.8, 'L065': 0.6, 'L044': 0.6, 'L058': 0.2, 'L062': 0.3, 'L047': 0.4, 'L059': 0.4, 'L075': 0.5, 'L007': 0.0, 'L045': 0.0, 'L014': 0.3, 'L055': 0.2}
for lid, kind in P.EFX.items():
    if lid in lines:
        t0 = lines[lid][0] + EFT.get(lid, 0.3); fn, ev = EFFECTS[kind](t0); ov.append(Overlay(t0 - 0.05, lines[lid][1] + 0.6, fn, ev, 'efx:' + kind))

def audio(out):
    n = int((total + 0.5) * SR); voice = np.zeros((n, 2), np.float32); fx_ = np.zeros((n, 2), np.float32); mus = np.zeros((n, 2), np.float32)
    def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    src = {'vo': load(P.V + '45-vo-enhanced.mp3'), 'face': load(P.V + '45-face-enhanced.mp3')}
    rms = lambda a: float(np.sqrt((a ** 2).mean()) + 1e-9)
    vo_r = rms(np.concatenate([src['vo'][int(x['s'] * SR):int(x['e'] * SR)] for x in speech if x['src'] == 'vo']))
    fa_r = rms(np.concatenate([src['face'][int(x['s'] * SR):int(x['e'] * SR)] for x in speech if x['src'] == 'face'])); gain = {'vo': 1.0, 'face': vo_r / fa_r}
    for x in speech:
        if x['src'] == 'che':
            import os
            if not os.path.exists(x['path']): continue
            a = load(x['path']); a = a * (vo_r / rms(a)) * 0.95
        else: a = src[x['src']][int(x['s'] * SR):int(x['e'] * SR)] * gain[x['src']]
        fi = int(0.035 * SR); fo = int(0.07 * SR); a = a.copy()
        a[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]; a[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]; place(voice, a, x['t'], 1.0)
    # claps restored from raw face audio (Adobe removes them): raw clap at face-src 11.74 (L001) and 80.82 (L077)
    raw = load(P.V + '45-face.mp3')
    for lid, src_t in (('L001', 11.74), ('L077', 80.82)):
        x = next(s for s in speech if s['id'] == lid); at = x['t'] + (src_t - x['s'])
        i = int((src_t - 0.04) * SR); c = raw[i:i + int(0.35 * SR)].copy(); f = int(0.01 * SR)
        c[:f] *= np.linspace(0, 1, f)[:, None]; c[-int(0.12 * SR):] *= np.linspace(1, 0, int(0.12 * SR))[:, None]; place(voice, c * 0.75, at - 0.04, 1.0)
    vo = src['vo']; win = int(0.5 * SR); best = None
    for i in range(0, len(vo) - win, win // 2):
        e_ = float(np.sqrt((vo[i:i + win] ** 2).mean()))
        if e_ > 1e-5 and (best is None or e_ < best[0]): best = (e_, i)
    rt = vo[best[1]:best[1] + win].copy(); k = int(0.1 * SR); rt[:k] *= np.linspace(0, 1, k)[:, None]; rt[-k:] *= np.linspace(1, 0, k)[:, None]
    for i in range(0, n - win, win - k): place(voice, rt, i / SR, 1.0)
    ev = all_events(segs, ov)
    for e in ev:
        if not e['sfx'] or e['sfx'] not in SFXMAP: continue
        nm, g = SFXMAP[e['sfx']]; place(fx_, sfx_cut(nm, e.get('dur')), e['t'], g)
    import os
    beds = [(0, 'm1'), (lines['L009_ch'][0], 'm2'), (lines['L021_ch'][0], 'm3'), (lines['L030_ch'][0], 'm4'), (lines['L040_ch'][0], 'm5'), (lines['L050_ch'][0], 'm6'), (lines['L068'][0], 'm7')]
    for i, (t0, nm) in enumerate(beds):
        p = P.V + 'mus/' + nm + '.mp3'
        if not os.path.exists(p): continue
        t1 = beds[i + 1][0] if i + 1 < len(beds) else total; a = load(p); L = int((t1 - t0 + 1.5) * SR)
        a = np.tile(a, (int(np.ceil(L / len(a))), 1))[:L].copy(); f = int(1.5 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
        place(mus, a / (np.abs(a).max() + 1e-9), t0, 1.0)
    for lid in P.REVEAL_BEFORE:
        if lid not in lines: continue
        t = lines[lid][0]; i0, i1 = int((t - 1.1) * SR), int((t + 0.4) * SR); env = np.ones(n, np.float32); env[i0:i1] = 0.0
        k = int(0.15 * SR); mus *= np.convolve(env, np.ones(k) / k, 'same')[:, None]
    vab = np.abs(voice).max(1); k = int(0.25 * SR); env = np.convolve(vab > 0.01, np.ones(k) / k, 'same')
    duck = 10 ** (-(6 + 12 * np.clip(env, 0, 1)) / 20); fduck = 10 ** (-(12 * np.clip(env, 0, 1)) / 20)
    mix = voice + fx_ * 0.24 * fduck[:, None] + mus * 0.35 * duck[:, None]
    sf.write('/tmp/v45_mix.wav', mix, SR)
    o = subprocess.run(['ffmpeg', '-i', '/tmp/v45_mix.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(o[o.rfind('{'):o.rfind('}') + 1])
    ln = f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/v45_mix.wav', '-af', ln + ',alimiter=limit=0.70:level=false:attack=1:release=60,volume=-0.4dB', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', out])
    json.dump(dict(events=ev, speech=speech, lines=lines, total=total, segs=[dict(t0=s['t0'], dur=s['dur'], kind=type(s['shot']).__name__, lid=s['lid']) for s in segs]), open(P.V + 'timeline.json', 'w'), default=str)

if __name__ == '__main__':
    if '--audio' in sys.argv: audio(P.V + 'v45_audio.m4a'); sys.exit()
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else None; out = sys.argv[3] if len(sys.argv) > 3 else P.V + 'v45_video.mp4'
    print('total', round(total, 2), 'segments', len(segs)); render(segs, ov, out, a, b)
