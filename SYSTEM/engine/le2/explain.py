"""Explainer shots: numbers wall, kinetic quote, counter/scale, question board, split screen, countdown, rewind, title-free chapter card."""
import math, random, numpy as np, cv2
from PIL import Image, ImageDraw
from core import *
from elements import room, StillShot, load

def _bg(t, z=1.0, cx=2100, cy=1200):
    from elements import RW, RH
    zz = 0.55 * z * (1 + 0.02 * t); A = np.float32([[zz, 0, W / 2 - cx * zz], [0, zz, H / 2 - cy * zz]])
    return cv2.warpAffine(room(), A, (W, H), borderMode=cv2.BORDER_REFLECT) * 0.55

class NumbersWall:
    """'ATENCION' + scrolling 5-digit groups that decode into a word"""
    def __init__(s, dur, word, decode_t=1.2):
        s.dur, s.word, s.dt = dur, word.upper(), decode_t; s.ev = [(0.0, 'numbers_wall', 'radio_static'), (decode_t, 'decode:' + word, 'decode')]
        rnd = random.Random(4); s.rows = [' '.join(''.join(str(rnd.randint(0, 9)) for _ in range(5)) for _ in range(6)) for _ in range(14)]
    def frame(s, t):
        fr = np.zeros((H, W, 3), np.float32) + np.array([10, 8, 6]); f = font('type', 52); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
        off = (t * 60) % 80
        for i, r in enumerate(s.rows):
            y = i * 80 - off; a = int(110 + 80 * math.sin(i + t * 2))
            d.text((140, y), r, font=f, fill=(90, 255, 140, max(40, min(255, a))))
        d.text((140, H - 210), 'ATENCIÓN', font=font('type', 70), fill=(255, 214, 0, 255))
        L = pil2(im); fr += glow(L, 10, 1.2); over(fr, L, 0, 0, 0.8)
        u = ramp(t, s.dt, 0.8)
        if u > 0:
            n = int(len(s.word) * u); txt = s.word[:n] + ''.join(random.choice('0123456789') for _ in range(len(s.word) - n))
            ti = fx(txt, 'head', 190, WHITEG); fr *= 1 - 0.55 * u
            add(fr, glow(ti, 20, 1.5), W / 2 - ti.shape[1] / 2, H / 2 - ti.shape[0] / 2); over(fr, ti, W / 2 - ti.shape[1] / 2, H / 2 - ti.shape[0] / 2)
        return fr

class QuoteCard:
    """kinetic quote: words slam in one by one over the room; key words in yellow"""
    def __init__(s, dur, text, who, key=(), word_t=None):
        s.dur, s.text, s.who, s.key = dur, text, who, set(k.upper() for k in key); s.words = text.split()
        s.wt = word_t or [0.25 + i * min(0.32, (dur - 1.2) / max(1, len(s.words))) for i in range(len(s.words))]
        s.ev = [(0.0, 'quote_in', 'whoosh_soft')] + [(t, 'word', 'type_key') for t in s.wt[::2]] + [(s.wt[-1] + 0.3, 'who', 'tick_soft')]
    def frame(s, t):
        fr = _bg(t); f = tfont('serif', 104)
        lines, cur = [], []
        for w_ in s.words:
            cur.append(w_)
            if len(' '.join(cur)) > 24: lines.append(cur); cur = []
        if cur: lines.append(cur)
        y = H / 2 - len(lines) * 62; k = 0
        for ln in lines:
            tw = sum(f.getbbox(w_ + ' ')[2] + 16 for w_ in ln); x = W / 2 - tw / 2
            for w_ in ln:
                u = ramp(t, s.wt[k], 0.18); k += 1
                if u > 0:
                    kk = w_.strip('.,"\'').upper() in s.key
                    ti = fx(w_, 'key' if kk else 'serif', 96 if kk else 104, GOLDG if kk else WHITEG); over(fr, ti, x - 58, y - 58 - (1 - eout(u)) * 30, u)
                x += f.getbbox(w_ + ' ')[2] + 16
            y += 124
        u = ramp(t, s.wt[-1] + 0.3, 0.4)
        if u > 0:
            ti = fx(s.who.upper() or ' ', 'mono', 40, GOLDG, underline=(220, 40, 40) if s.who.strip() else None); over(fr, ti, W / 2 - ti.shape[1] / 2, y + 20, u)
        return alive(fr, t)

class Counter:
    """big number ticking up + scale visual (bars / stack / calendar years)"""
    def __init__(s, dur, value, label, prefix='', suffix='', kind='years', start=None, sub=None):
        s.dur, s.v, s.label, s.pre, s.suf, s.kind, s.start, s.sub = dur, value, label, prefix, suffix, kind, start, sub
        s.ev = [(0.0, 'counter_in', 'whoosh_soft'), (0.2, 'counter_tick', 'counter', 1.2), (min(dur - 0.3, 1.4), 'counter_land', 'hit')]
        if sub: s.ev.append((0.9, 'counter_sub', 'tick_soft'))
        s.pulses = [p_ for p_ in np.arange(4.4, dur - 0.5, 3.0)]; s.ev += [(p_, 'counter_pulse', 'hit') for p_ in s.pulses]
    def frame(s, t):
        fr = _bg(t, 1.2, 1500, 900); u = eout(ramp(t, 0.2, 1.2)); v = int(round(s.v * u))
        pk = max([1 - (t - p_) / 0.5 for p_ in getattr(s, 'pulses', []) if 0 <= t - p_ < 0.5] + [0])
        ti = fx(f'{s.pre}{v}{s.suf}', 'head', int(260 * (1 + 0.12 * pk)) // 4 * 4, GOLDG); x = W * 0.3 - ti.shape[1] / 2; y = H / 2 - ti.shape[0] / 2 - 40
        add(fr, glow(ti, 24, 0.9), x, y); over(fr, ti, x, y)
        tl = fx(s.label.upper(), 'mono', 54, WHITEG, underline=(220, 40, 40)); over(fr, tl, W * 0.3 - tl.shape[1] / 2, y + ti.shape[0] - 30, ramp(t, 0.5, 0.4))
        if s.sub:
            tb = fx(s.sub, 'serif_i', 50, WHITEG); over(fr, tb, W * 0.3 - tb.shape[1] / 2, y + ti.shape[0] + 50, ramp(t, 0.9, 0.4))
        # scale visual on the right
        if s.kind == 'years' and s.start:
            n = s.v; cols = 6 if n > 12 else 5; cw = 112; ch = 74; x0 = W * 0.54; y0 = H / 2 - (math.ceil(n / cols) * (ch + 12)) / 2
            for i in range(n):
                uu = ramp(t, 0.2 + i * 1.2 / n, 0.15)
                if uu <= 0: continue
                cx = x0 + (i % cols) * (cw + 12); cy = y0 + (i // cols) * (ch + 12)
                cv2.rectangle(fr, (int(cx), int(cy)), (int(cx + cw), int(cy + ch)), (20, 140, 230) if i < n - 1 else (40, 60, 255), -1, cv2.LINE_AA)
                tt = fx(str(s.start + i), 'mono', 30, WHITEG); over(fr, tt, cx + cw / 2 - tt.shape[1] / 2, cy + ch / 2 - tt.shape[0] / 2, uu)
        elif s.kind == 'people':
            n = s.v; x0 = W * 0.56
            for i in range(n):
                uu = ramp(t, 0.2 + i * 1.2 / max(n, 1), 0.2)
                if uu <= 0: continue
                cx = x0 + (i % 5) * 140; cy = H / 2 - 120 + (i // 5) * 230; col = (60, 70, 255)
                cv2.circle(fr, (int(cx + 50), int(cy)), 34, col, -1, cv2.LINE_AA); cv2.ellipse(fr, (int(cx + 50), int(cy + 110)), (58, 70), 0, 180, 360, col, -1, cv2.LINE_AA)
        return alive(fr, t)

_dust = np.random.default_rng(3).random((70, 4))
def alive(fr, t, rate=0.035):
    """keeps any explainer moving: slow push-in + drifting dust motes"""
    z = 1.0 + rate * t; A = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); fr = cv2.warpAffine(fr, A, (W, H), borderMode=cv2.BORDER_REFLECT)
    for x, y, sp, s in _dust:
        px = int((x * W + t * 25 * sp) % W); py = int((y * H - t * 18 * (0.5 + sp)) % H); cv2.circle(fr, (px, py), int(1 + 2 * s), (150, 170, 190), -1, cv2.LINE_AA)
    return fr

class QuestionBoard:
    """the 4 open questions; ticks appear at payoff (driven by timeline: ticked = set of indices)"""
    def __init__(s, dur, qs, ticked=(), new_tick=None):
        s.dur, s.qs, s.ticked, s.nt = dur, qs, set(ticked), new_tick
        s.ev = [(0.0, 'qboard_in', 'whoosh_soft')] + [(0.3 + i * 0.35, 'q' + str(i), 'paper_pin') for i in range(len(qs))]
        if new_tick is not None: s.ev.append((0.4, 'tick', 'tick_big'))
    def frame(s, t):
        fr = _bg(t, 1.1, 2600, 1100)
        hd = fx('THE CASE: 4 QUESTIONS', 'mono', 54, GOLDG, underline=(220, 40, 40)); over(fr, hd, 160, 110)
        for i, q in enumerate(s.qs):
            u = ramp(t, 0.3 + i * 0.35, 0.3) if s.nt is None else 1
            if u <= 0: continue
            y = 260 + i * 170; cv2.rectangle(fr, (160, y), (1760, y + 130), (30, 30, 34), -1)
            cv2.rectangle(fr, (160, y), (172, y + 130), (40, 200, 255), -1)
            tq = fx(q, 'serif', 64, WHITEG); over(fr, tq, 210, y + 65 - tq.shape[0] / 2, u)
            done = i in s.ticked or (s.nt == i and t >= 0.4)
            if done:
                uu = min(1, 1 if i in s.ticked else eback(ramp(t, 0.4, 0.3))); cx_, cy_ = 1660, int(y + 65); k_ = 0.6 + 0.4 * uu
                pts = np.int32([[cx_ - 40 * k_, cy_], [cx_ - 10 * k_, cy_ + 30 * k_], [cx_ + 45 * k_, cy_ - 35 * k_]])
                cv2.polylines(fr, [pts + 6], False, (10, 30, 10), 18, cv2.LINE_AA); cv2.polylines(fr, [pts], False, (110, 255, 140), 14, cv2.LINE_AA)
        return alive(fr, t)

class Split:
    """who-knew-what split: two panels with headers and lines appearing"""
    def __init__(s, dur, left, right, lines_l, lines_r, imgs=(None, None)):
        s.dur, s.l, s.r, s.ll, s.lr, s.imgs = dur, left, right, lines_l, lines_r, imgs
        s.ev = [(0.0, 'split_in', 'whoosh_soft')] + [(0.6 + i * 0.7, 'line', 'tick_soft') for i in range(max(len(lines_l), len(lines_r)))]
    def frame(s, t):
        fr = np.zeros((H, W, 3), np.float32)
        for side, (head, lines, p, col) in enumerate([(s.l, s.ll, s.imgs[0], CYAN), (s.r, s.lr, s.imgs[1], RED)]):
            x0 = side * W // 2
            if p:
                im = load(p); sc = max((W / 2) / im.shape[1], H / im.shape[0]) * (1.05 + 0.03 * t)
                A = np.float32([[sc, 0, W / 4 - im.shape[1] * sc / 2], [0, sc, H / 2 - im.shape[0] * sc / 2]]); fr[:, x0:x0 + W // 2] = cv2.warpAffine(im, A, (W // 2, H)) * 0.45
            hd = fx(head.upper(), 'head', 66, GOLDG if side == 0 else CYANG); over(fr, hd, x0 + 80, 120)
            for i, ln in enumerate(lines):
                u = ramp(t, 0.6 + i * 0.7, 0.3)
                if u > 0: tl = fx(ln, 'serif', 54, WHITEG); over(fr, tl, x0 + 80, 280 + i * 110, u)
        cv2.line(fr, (W // 2, 0), (W // 2, H), (255, 255, 255), 4, cv2.LINE_AA)
        return fr

class Countdown:
    def __init__(s, dur, q):
        s.dur, s.q = dur, q; s.ev = [(0.0, 'decide_in', 'hit')] + [(0.6 + i, 'tick', 'clock_tick') for i in range(3)]
    def frame(s, t):
        fr = _bg(t, 1.0, 2100, 1200) * 0.6; tq = fx(s.q.upper(), 'head', 80, WHITEG); over(fr, tq, W / 2 - tq.shape[1] / 2, 220)
        n = 3 - int(clamp((t - 0.6), 0, 2.99)); ph = ((t - 0.6) % 1)
        tn = fx(str(n), 'head', 330, GOLDG); sc = 1.25 - 0.25 * eout(ph * 3)
        tn2 = cv2.resize(tn, None, fx=sc, fy=sc); over(fr, tn2, W / 2 - tn2.shape[1] / 2, H / 2 - tn2.shape[0] / 2 + 80)
        cv2.ellipse(fr, (W // 2, H // 2 + 100), (240, 240), -90, 0, 360 * ph, (0, 214, 255), 12, cv2.LINE_AA)
        return fr

class Rewind:
    """VHS-style rewind through earlier shots: plays given shot frames backwards fast with scanlines"""
    def __init__(s, dur, shots, label='REWIND · 1996'):
        s.dur, s.shots, s.label = dur, shots, label; s.ev = [(0.0, 'rewind', 'rewind')]
    def frame(s, t):
        u = t / s.dur; k = min(len(s.shots) - 1, int(u * len(s.shots))); sh = s.shots[k]
        fr = sh.frame(max(0, sh.dur * (1 - (u * len(s.shots) - k))))
        fr = fr * np.array([1.0, 0.95, 1.1]); fr[::4] *= 0.6
        sh_ = int(20 * math.sin(t * 40)); fr = np.roll(fr, sh_, axis=1)
        tl = fx('<< ' + s.label, 'mono', 60, WHITEG, underline=(220, 40, 40)); over(fr, tl, 80, 80)
        return fr
