"""Timeline renderer + overlays + audio mix. Timeline = list of segments {t0, dur, shot, xfade}. Overlays are callables (t, frame) -> None with .ev lists."""
import json, math, subprocess, numpy as np, cv2, soundfile as sf
from core import *

class Overlay:
    def __init__(s, t0, t1, fn, ev=(), name=''): s.t0, s.t1, s.fn, s.ev, s.name = t0, t1, fn, list(ev), name

def render(segs, overlays, out, t_from=0.0, t_to=None, fps=FPS):
    total = segs[-1]['t0'] + segs[-1]['dur']; t_to = total if t_to is None else min(t_to, total)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n0, n1 = int(t_from * fps), int(t_to * fps); prev = None
    for n in range(n0, n1):
        t = n / fps
        seg = next((s for s in segs if s['t0'] <= t < s['t0'] + s['dur']), segs[-1])
        fr = seg['shot'].frame(t - seg['t0'])
        # short eased crossfade / flash between segments when asked
        xf = seg.get('xfade', 0)
        if xf and t - seg['t0'] < xf and prev is not None:
            u = ease((t - seg['t0']) / xf); fr = prev * (1 - u) + fr * u
        if seg.get('flash') and t - seg['t0'] < 0.12: fr = fr * 0.3 + 230 * 0.7
        fr = np.array(fr, np.float32)
        for o in overlays:
            if o.t0 <= t < o.t1: o.fn(t, fr)
        fr = grade(fr)
        if xf: prev = fr.copy()
        p.stdin.write(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB).tobytes())
        if t + 1 / fps >= seg['t0'] + seg['dur'] and hasattr(seg['shot'], 'close'): seg['shot'].close()
        prev = fr if not xf else prev
    p.stdin.close(); p.wait()

def all_events(segs, overlays):
    ev = []
    for s in segs:
        for e in s['shot'].ev: ev.append(dict(t=round(s['t0'] + e[0], 3), kind=e[1], sfx=e[2], dur=(e[3] if len(e) > 3 else None)))
    for o in overlays:
        for e in o.ev: ev.append(dict(t=round(e[0], 3), kind=e[1], sfx=e[2], dur=(e[3] if len(e) > 3 else None)))
    return sorted(ev, key=lambda e: e['t'])

SR = 48000
SFXD = '/home/claude/v41/eng/sfx/'
SFXMAP = {'whoosh_soft': ('whoosh2', 0.35), 'whoosh_cut': ('swish', 0.28), 'neon_on': ('data', 0.4), 'pin': ('pop', 0.45), 'route': ('travel', 0.35),
          'type_short': ('type', 0.35), 'type_key': ('click', 0.3), 'pop': ('pop', 0.45), 'paper_pin': ('slide', 0.4), 'stamp': ('slam', 0.5), 'string': ('slide', 0.25),
          'snap': ('glitch', 0.45), 'tick_soft': ('click', 0.3), 'tick_big': ('ping', 0.5), 'counter': ('counter', 0.4), 'hit': ('hit', 0.55), 'decode': ('data', 0.5),
          'radio_static': ('glitch', 0.25), 'clock_tick': ('click', 0.6), 'rewind': ('travel', 0.6), 'caption': ('click', 0.32), 'chip': ('pop', 0.4), 'boom': ('boom1', 0.6),
          'subdrop': ('subdrop', 0.6), 'riser': ('riser', 0.5), 'braam': ('braam', 0.55), 'shutter': ('shutter', 0.45), 'jet': ('whoosh1', 0.6), 'slam': ('slam', 0.55)}
_sc = {}
def sfx(name):
    if name not in _sc:
        a, sr = sf.read(SFXD + name + '.wav', dtype='float32', always_2d=True)
        if sr != SR: a = cv2.resize(a, (a.shape[1], int(len(a) * SR / sr)), interpolation=cv2.INTER_LINEAR)
        if a.shape[1] == 1: a = np.repeat(a, 2, 1)
        a = a[:, :2]; _sc[name] = a / max(1e-6, np.abs(a).max())
    return _sc[name]
def place(buf, a, t, g):
    i = int(t * SR); j = min(len(buf), i + len(a))
    if j > i >= 0: buf[i:j] += a[:j - i] * g

# sustained sounds are cut to the element's own animation; everything else gets a short natural tail
SUSTAIN = {'counter', 'type', 'data', 'travel', 'glitch'}
LONGOK = {'riser', 'braam', 'subdrop', 'boom1'}
def sfx_cut(nm, dur=None):
    a = sfx(nm)
    if dur is None:
        if nm in LONGOK: return a
        dur = 0.7 if nm in SUSTAIN else 1.1
    L = max(1, int(dur * SR)); a = a[:L].copy(); f = min(len(a), int(0.04 * SR))
    a[-f:] *= np.linspace(1, 0, f)[:, None]; return a
