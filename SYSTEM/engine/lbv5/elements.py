"""Legends Engine v5 elements: explainer library (5.6a), vintage portrait card (6.9a), caption bar (6.3), big captions (6.4),
character intro (6.9), face-cam composite (5.8b). Every element is driven by a spec dict; `events(spec)` returns the sound
events for the same spec, so picture and sound come from one list (rules gate 2).
Sound categories (7.3a): impact, foley, element, transition, bed."""
import math, re, numpy as np, cv2
from PIL import Image
from core import *

# ============ sound helpers ============
def ev(t, sfx, cat='element', pan=0.0, why=''): return dict(t=round(float(t), 3), sfx=sfx, cat=cat, pan=round(pan, 2), why=why)
def panx(x): return max(-0.8, min(0.8, (x - W / 2) / (W / 2)))

# ============ vintage portrait card (6.9a) ============
_CARD = {}
def vintage_sprite(portrait, name, years, credit, w=360):
    """cabinet card: cream card, thin gold edge, the real portrait restored (clean), name in Cinzel, years, credit line"""
    k = (id(portrait), name, w)
    if k in _CARD: return _CARD[k]
    h = w * 1.45; sp = Canvas(w, h); pad = w * 0.07
    rs = np.random.RandomState(5)
    sp.rounded_rectangle((0, 0, w, h), 10, fill=(232, 221, 196, 255))
    sp.rounded_rectangle((5, 5, w - 5, h - 5), 8, outline=GOLD + (230,), width=2)
    pw_, ph_ = w - 2 * pad, (w - 2 * pad) * 1.22
    pr = cv2.resize(face_crop(portrait, 1.22, 0.36), (int(pw_ * S), int(ph_ * S)), interpolation=cv2.INTER_AREA)
    sep = pr.astype(np.float32); g = sep.mean(-1, keepdims=True); sep = g + (sep - g) * 0.55; sep = sep * np.array([1.04, 0.99, 0.90])   # warm silver tone
    im = Image.fromarray(np.clip(sep, 0, 255).astype(np.uint8)).convert('RGBA')
    sp.img.alpha_composite(im, (int(pad * S), int(pad * S)))
    sp.rectangle((pad, pad, pad + pw_, pad + ph_), outline=(90, 70, 50, 200), width=2)
    y = pad + ph_ + 14
    f = CZ(w * 0.11, 700)
    while f.getlength(name) > w - 2 * pad and f.size > 10: f = CZ(f.size * 0.92, 700)
    sp.text((w / 2, y + f.size * 0.6), name, font=f, fill=(40, 28, 18, 255), anchor='mm')
    sp.text((w / 2, y + f.size * 1.5), years, font=MS(w * 0.05, 700), fill=(110, 60, 40, 255), anchor='mm')
    sp.text((w / 2, h - pad * 0.9), credit, font=MS(w * 0.035, 600), fill=(110, 90, 70, 255), anchor='mm')
    _CARD[k] = sp; return sp
def vintage_card(cv, t, spec):
    """spec: t0, portrait (RGB array), name, years, credit, x, y, w, source, rot"""
    u = t - spec['t0']
    if u < 0: return
    k = eout(u / 0.35); sp = vintage_sprite(spec['portrait'], spec['name'], spec['years'], spec['credit'], spec.get('w', 430))
    sh = Canvas(sp.w + 60, sp.h + 60); sh.rounded_rectangle((30, 40, sp.w + 30, sp.h + 40), 14, fill=(0, 0, 0, 150)); sh.blur(14)
    x, y = spec.get('x', W * 0.72), spec.get('y', H * 0.47); drop = 60 * (1 - k); sc = 1.08 - 0.08 * k + 0.02 * cl(u / 3)
    cv.paste(sh, x + 14, y + 18 + drop, k * 0.9, sc); cv.paste(sp, x, y + drop, k, sc, rot=spec.get('rot', -3))
    if spec.get('source'): label(cv, (W - 40, H - 120), 'SOURCE: ' + spec['source'], MS(16, 600), CREAM, k * 0.85, anchor='rm', sh=1)
def vintage_events(spec):
    x = spec.get('x', W * 0.72)
    return [ev(spec['t0'], 'slide', 'foley', panx(x), 'vintage card'), ev(spec['t0'] + 0.05, 'hit', 'impact', panx(x)), ev(spec['t0'] + 0.25, 'f_paper', 'element', panx(x))]

# ============ explainer library (5.6a) ============
def _bg_panel(cv, k, box=None):
    x0, y0, x1, y1 = box or (W * 0.12, H * 0.18, W * 0.88, H * 0.80)
    cv.rounded_rectangle((x0, y0, x1, y1), 16, fill=(10, 11, 16, int(200 * k)), outline=GOLD + (int(180 * k),), width=2)

def _dim(cv, k, a=175):
    """explainer stage: the picture behind drops back so text always reads (6.1 contrast)"""
    cv.rectangle((0, 0, W, H), fill=INK + (int(a * k),))

def roster(cv, t, spec):
    """who's who: items [{name, role, t, img?}] in a row; the speaking one lit (spec['focus'] index by time)"""
    items = spec['items']; n = len(items); u = t - spec['t0']; k = eout(u / 0.3)
    _dim(cv, k)
    label(cv, (W / 2, H * 0.20), spec.get('title', "WHO'S WHO"), CZ(46, 700), GOLD, k)
    gap = min(330, (W * 0.84) / n); x0 = W / 2 - gap * (n - 1) / 2
    for i, it in enumerate(items):
        kk = eout((t - it['t']) / 0.25)
        if kk <= 0: continue
        x = x0 + i * gap; lit = i == max([j for j, q in enumerate(items) if t >= q['t']], default=0)
        sp = coin(it['name'], 105, 'gold' if lit else 'dark', it.get('img'))
        cv.paste(sp, x, H * 0.47 + 30 * (1 - kk), kk)
        label(cv, (x, H * 0.47 + 140), it['name'].upper(), MS(30, 800), CREAM if lit else (150, 150, 150), kk)
        label(cv, (x, H * 0.47 + 172), it.get('role', ''), MS(24, 600), GOLD, kk)
def roster_events(spec):
    return [ev(it['t'], 'pop', 'element', panx(W / 2 - min(330, W * 0.84 / len(spec['items'])) * ((len(spec['items']) - 1) / 2 - i)), 'roster ' + it['name'])
            for i, it in enumerate(spec['items'])] + [ev(spec['t0'], 'whoosh1', 'transition')]

def ladder(cv, t, spec):
    """rank ladder / family tree in steps: rungs [{label, t, who?}] bottom->top; marker climbs to the current rung"""
    rungs = spec['rungs']; n = len(rungs); u = t - spec['t0']; k = eout(u / 0.3)
    _dim(cv, k)
    label(cv, (W / 2, H * 0.12), spec.get('title', ''), CZ(44, 700), GOLD, k)
    x = W * 0.42; top, bot = H * 0.22, H * 0.84; step = (bot - top) / max(1, n - 1)
    cv.line((x, bot, x, top), fill=GOLD + (int(200 * k),), width=4)
    cur = -1
    for i, r_ in enumerate(rungs):
        y = bot - i * step; kk = eout((t - r_['t']) / 0.25)
        if kk <= 0: continue
        cur = i
        cv.line((x - 40, y, x + 40, y), fill=GOLD + (int(255 * kk),), width=4)
        label(cv, (x + 70, y), r_['label'], MS(34 if i == n - 1 else 28, 800), YEL if i == n - 1 else CREAM, kk, anchor='lm')
    if cur >= 0 and spec.get('who'):
        y = bot - cur * step; cv.paste(coin(spec['who'], 62, 'gold', spec.get('img')), x - 110, y)
def ladder_events(spec): return [ev(r['t'], 'click' if i < len(spec['rungs']) - 1 else 'boom1', 'element' if i < len(spec['rungs']) - 1 else 'impact') for i, r in enumerate(spec['rungs'])]

def timeline(cv, t, spec):
    """timeline ribbon: points [{date, label, t}], the ribbon slides so the newest point sits at 62% of the width"""
    pts = spec['points']; u = t - spec['t0']; k = eout(u / 0.3); _dim(cv, k); y = H * 0.55
    shown = [p for p in pts if t >= p['t']]; idx = len(shown) - 1; gap = 420
    off = W * 0.62 - idx * gap if idx >= 0 else W * 0.62
    cur_off = off
    if idx >= 1:
        kk = eout((t - shown[-1]['t']) / 0.45); cur_off = off + gap * (1 - kk)
    cv.line((0, y, W, y), fill=GOLD + (int(180 * k),), width=3)
    for i, p in enumerate(pts):
        if t < p['t']: continue
        x = cur_off + i * gap; kk = eout((t - p['t']) / 0.3); last = i == idx
        cv.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(RED if last else GOLD) + (int(255 * kk),))
        label(cv, (x, y - 58), p['date'], SE(40 if last else 30), YEL if last else CREAM, kk)
        label(cv, (x, y + 62), p['label'], MS(26 if last else 22, 700), CREAM, kk)
def timeline_events(spec): return [ev(p['t'], 'type', 'element', 0.2, 'timeline ' + p['date']) for p in spec['points']] + [ev(p['t'] + 0.05, 'swish', 'element', 0.3) for p in spec['points'][1:]]

def cause_chain(cv, t, spec):
    """boxes linked by arrows: steps [{text, t}]"""
    st = spec['steps']; n = len(st); u = t - spec['t0']; k = eout(u / 0.3)
    _dim(cv, k)
    label(cv, (W / 2, H * 0.18), spec.get('title', ''), CZ(42, 700), GOLD, k)
    bw = min(380, W * 0.84 / n - 60); gap = bw + 70; x0 = W / 2 - gap * (n - 1) / 2; y = H * 0.52
    for i, s_ in enumerate(st):
        kk = eout((t - s_['t']) / 0.3)
        if kk <= 0: continue
        x = x0 + i * gap
        cv.rounded_rectangle((x - bw / 2, y - 70, x + bw / 2, y + 70), 12, fill=(20, 18, 22, int(230 * kk)), outline=(RED if i == n - 1 else GOLD) + (int(255 * kk),), width=3)
        f = MS(28, 800); words = s_['text'].split(); lines = [[]]
        for wd in words:
            if f.getlength(' '.join(lines[-1] + [wd])) > bw - 30: lines.append([wd])
            else: lines[-1].append(wd)
        for j, ln in enumerate(lines[:3]):
            cv.text((x, y + (j - (len(lines[:3]) - 1) / 2) * 34), ' '.join(ln), font=f, fill=CREAM + (int(255 * kk),), anchor='mm')
        if i:
            ax = x - gap + bw / 2 + 8; ex = ax + (gap - bw - 16) * kk
            cv.line((ax, y, ex, y), fill=GOLD + (int(255 * kk),), width=5); cv.polygon([(ex, y - 12), (ex + 18, y), (ex, y + 12)], fill=GOLD + (int(255 * kk),))
def cause_chain_events(spec): return [ev(s['t'], 'pop' if i < len(spec['steps']) - 1 else 'hit', 'element' if i < len(spec['steps']) - 1 else 'impact') for i, s in enumerate(spec['steps'])] + [ev(s['t'] - 0.1, 'swish', 'element') for s in spec['steps'][1:]]

def scale_compare(cv, t, spec):
    """a big number against something familiar: value, unit, compare_text, icon_count (icons fill), t"""
    u = t - spec['t0']; k = eout(u / 0.3); _dim(cv, k); tv = spec.get('t_value', spec['t0']); kv = eout((t - tv) / 0.9)
    v = int(round(spec['value'] * kv)); label(cv, (W / 2, H * 0.30), f'{v:,}', MS(150, 900), YEL, cl((t - tv) / 0.1))
    label(cv, (W / 2, H * 0.42), spec['unit'], MS(40, 800), CREAM, k)
    tc = spec.get('t_compare', spec['t0'] + 1.2); kc = eout((t - tc) / 0.4)
    if kc > 0:
        label(cv, (W / 2, H * 0.55), '=', MS(60, 900), GOLD, kc)
        label(cv, (W / 2, H * 0.68), spec['compare_text'], CZ(52, 700), CREAM, kc)
        n = spec.get('icon_count', 0)
        for i in range(n):
            x = W / 2 - (n - 1) * 34 + i * 68; ki = eout((t - tc - 0.05 * i) / 0.2)
            if ki > 0: cv.rounded_rectangle((x - 22, H * 0.78 - 28 * ki, x + 22, H * 0.78), 6, fill=GOLD + (int(230 * ki),))
def scale_compare_events(spec):
    tv = spec.get('t_value', spec['t0']); tc = spec.get('t_compare', spec['t0'] + 1.2)
    return [ev(tv - 0.05, 'counter', 'element', 0, 'number rolls'), ev(tv + 0.9, 'boom1', 'impact'), ev(tc, 'hit', 'impact', 0, 'comparison')] + \
           [ev(tc + 0.05 * i, 'click', 'element', panx(W / 2 - (spec.get('icon_count', 0) - 1) * 34 + i * 68)) for i in range(spec.get('icon_count', 0))]

def meter(cv, t, spec):
    """power / loyalty meter: label, frm, to (0..1), t_move"""
    u = t - spec['t0']; k = eout(u / 0.3); _dim(cv, k); km = ease((t - spec.get('t_move', spec['t0'] + 0.6)) / 1.0)
    v = spec['frm'] + (spec['to'] - spec['frm']) * km; x0, x1, y = W * 0.25, W * 0.75, H * 0.55
    label(cv, (W / 2, H * 0.36), spec['label'], CZ(48, 700), GOLD, k)
    cv.rounded_rectangle((x0, y - 26, x1, y + 26), 26, fill=(40, 38, 42, int(220 * k)), outline=GOLD + (int(200 * k),), width=2)
    col = RED if spec['to'] < spec['frm'] else (80, 200, 120)
    cv.rounded_rectangle((x0 + 6, y - 20, x0 + 6 + (x1 - x0 - 12) * v, y + 20), 20, fill=col + (int(255 * k),))
    label(cv, (W / 2, y + 80), f"{int(round(v * 100))}%", MS(44, 900), CREAM, k)
def meter_events(spec): tm = spec.get('t_move', spec['t0'] + 0.6); return [ev(spec['t0'], 'whoosh1', 'transition'), ev(tm, 'riser' if spec['to'] > spec['frm'] else 'subdrop', 'element'), ev(tm + 1.0, 'hit', 'impact')]

def split_screen(cv, fr, t, spec, left_img, right_img):
    """two people / two choices: left and right pictures with labels; returns new frame"""
    u = eout((t - spec['t0']) / 0.45); half = PW // 2
    L = warp_cover(left_img, 1.04, spec.get('lfx', 0.5), 0.42, out=(half, PH)).astype(np.float32)
    R = warp_cover(right_img, 1.04, spec.get('rfx', 0.5), 0.42, out=(half, PH)).astype(np.float32)
    off = int(half * (1 - u)); out = np.zeros((PH, PW, 3), np.float32)
    out[:, :half] = np.roll(L, -off, 1); out[:, half:] = np.roll(R, off, 1)
    grad = np.clip((np.arange(PH) - PH * 0.5) / (PH * 0.5), 0, 1)[:, None, None]; out = out * (1 - 0.75 * grad)
    cv.rectangle((W / 2 - 3, 0, W / 2 + 3, H * u), fill=RED + (255,))
    label(cv, (W / 4, H - 200), spec['left'], CZ(64, 700), CREAM, u); label(cv, (3 * W / 4, H - 200), spec['right'], CZ(64, 700), CREAM, u)
    if spec.get('title'): label(cv, (W / 2, 100), spec['title'], MS(52, 900), YEL, u)
    return out
def split_events(spec): return [ev(spec['t0'], 'f_slam', 'impact'), ev(spec['t0'] + 0.3, 'pop', 'element', -0.5), ev(spec['t0'] + 0.45, 'pop', 'element', 0.5)]

def mystery_card(cv, t, spec):
    """what is unknown or disputed: question, stamp ('NEVER PROVEN' / 'DISPUTED')"""
    u = t - spec['t0']; k = eout(u / 0.3); _bg_panel(cv, k, (W * 0.2, H * 0.28, W * 0.8, H * 0.72))
    label(cv, (W / 2, H * 0.42), spec['question'], CZ(48, 700), CREAM, k)
    if spec.get('sub'): label(cv, (W / 2, H * 0.52), spec['sub'], MS(26, 600), GOLD, k)
    stamp_at(cv, t, spec.get('t_stamp', spec['t0'] + 0.9), spec.get('stamp', 'NEVER PROVEN'), W / 2, H * 0.63, 52)
def mystery_events(spec): return [ev(spec['t0'], 'whoosh1', 'transition'), ev(spec.get('t_stamp', spec['t0'] + 0.9), 'f_stamp', 'impact')]

def inset_map(cv, t, spec, mapimg, px, py):
    """mini map corner: mapimg (RGB) with a pin at (px, py) in image fractions; spec: t0, label, corner"""
    u = t - spec['t0']; k = eout(u / 0.3) * (1 - cl((u - spec.get('dur', 2.4)) / 0.3))
    if k <= 0: return
    w, h = 420, 260; x0 = W - 60 - w if spec.get('corner', 'tr') == 'tr' else 60; y0 = 90
    im = cv2.resize(mapimg, (int(w * S), int(h * S)), interpolation=cv2.INTER_AREA)
    pim = Image.fromarray(im).convert('RGBA'); A = np.asarray(pim).copy(); A[..., 3] = int(255 * k); pim = Image.fromarray(A)
    cv.img.alpha_composite(pim, (int(x0 * S), int(y0 * S)))
    cv.rectangle((x0, y0, x0 + w, y0 + h), outline=GOLD + (int(255 * k),), width=3)
    r = 9 + 4 * math.sin(u * 7); cx, cy = x0 + w * px, y0 + h * py
    cv.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (int(255 * k),), width=3); cv.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=YEL + (int(255 * k),))
    label(cv, (x0 + w / 2, y0 + h + 28), spec['label'], MS(24, 800), CREAM, k)
def inset_events(spec): x = W - 270 if spec.get('corner', 'tr') == 'tr' else 270; return [ev(spec['t0'], 'swish', 'element', panx(x)), ev(spec['t0'] + 0.3, 'ping', 'element', panx(x))]

def doc_card(cv, t, spec):
    """document with typed lines and a highlighter: title, lines, hi_word, hi_t, source"""
    u = eout((t - spec['t0'] - 0.15) / 0.45); pw, ph = 1080, 640
    pap = Canvas(pw, ph); pap.rounded_rectangle((0, 0, pw, ph), 6, fill=(226, 212, 182, 255))
    pap.text((70, 80), spec['title'], font=SE(34), fill=(60, 40, 30, 255), anchor='ls'); pap.line((70, 98, pw - 70, 98), fill=(120, 60, 50, 200), width=2)
    y = 170; fT = SE(36); el = t - spec['t0'] - 0.7; done = 0
    for ln in spec['lines']:
        n = len(ln); kq = int(cl((el * 38 - done) / max(1, n)) * n); done += n
        hw_ = spec.get('hi_word'); ht = spec.get('hi_t')
        if hw_ and ht is not None and t >= ht and hw_ in ln and kq >= ln.index(hw_) + len(hw_):
            i0 = ln.index(hw_); xa = 70 + fT.getlength(ln[:i0]); xb = xa + fT.getlength(hw_); hk = eout((t - ht) / 0.35)
            pap.rectangle((xa - 4, y - 34, xa - 4 + (xb - xa + 8) * hk, y + 10), fill=(255, 226, 60, 200))
        pap.text((70, y), ln[:kq], font=fT, fill=(35, 28, 24, 255), anchor='ls'); y += 62
    if spec.get('source'): pap.text((70, ph - 60), spec['source'], font=MS(22, 600), fill=(110, 80, 60, int(255 * cl((el - 2) / 0.5))), anchor='ls')
    sh = Canvas(pw + 80, ph + 80); sh.rectangle((40, 50, pw + 40, ph + 50), fill=(0, 0, 0, 170)); sh.blur(22)
    cv.paste(sh, W / 2 + 16, H / 2 + 26 + 80 * (1 - u), u); cv.paste(pap, W / 2, H / 2 + 80 * (1 - u), u, rot=-1.2)
def doc_events(spec):
    n = sum(len(l) for l in spec['lines'])
    out = [ev(spec['t0'] + 0.15, 'f_paper', 'foley'), ev(spec['t0'] + 0.7, 'type', 'element', 0, 'typing ' + str(round(n / 38, 1)) + 's')]
    if spec.get('hi_t'): out.append(ev(spec['hi_t'], 'f_marker', 'element'))
    return out

# ============ caption bar (6.3) and big captions (6.4) ============
def titlecase(w): return ''.join(ch.upper() if i == 0 or w[i - 1] in '-"(' else ch for i, ch in enumerate(w)) if w else w
def build_chunks(events):
    CH = []
    for e in events:
        ws = e.get('words') or []; cur = []
        for i, w in enumerate(ws):
            cur.append(w); txt = ' '.join(x['w'] for x in cur); end = re.search(r'[.,?!;:]$', w['w']) is not None
            nxt = ws[i + 1]['w'] if i + 1 < len(ws) else ''
            if len(cur) >= 7 or len(txt + ' ' + nxt) > 38 or (end and len(cur) >= 3) or i == len(ws) - 1:
                CH.append(dict(s=cur[0]['s'] - 0.08, e=cur[-1]['e'] + 0.25, words=list(cur))); cur = []
    for k in range(len(CH) - 1): CH[k]['e'] = min(CH[k]['e'], CH[k + 1]['s'] - 0.02)
    return CH
def caption_bar(cv, t, chunks):
    BARH = H * 0.08; CAPW = W * 0.03; y0 = H - BARH
    c = next((c for c in chunks if c['s'] <= t <= c['e']), None)
    if not c: return
    cv.rectangle((0, y0, W, H), fill=INK + (224,)); cv.rectangle((0, y0, W, y0 + 2), fill=YEL + (255,))
    sl = BARH * math.tan(math.radians(20))
    cv.polygon([(0, y0 + 2), (CAPW, y0 + 2), (CAPW - sl, H), (0, H)], fill=(224, 36, 47, 255))
    cv.polygon([(W - CAPW, y0 + 2), (W, y0 + 2), (W, H), (W - CAPW - sl, H)], fill=(224, 36, 47, 255))
    a = min(cl((t - c['s']) / 0.12), cl((c['e'] - t) / 0.12)); f = BC(H * 0.045)
    words = [titlecase(w['w']) for w in c['words']]; sp = f.getlength(' ')
    total = sum(f.getlength(x) for x in words) + sp * (len(words) - 1); x = W / 2 - total / 2; y = y0 + BARH / 2 + 2
    for w_, src in zip(words, c['words']):
        col = YEL if src['s'] - 0.03 <= t < src['e'] + 0.05 else WHITE
        cv.text((x, y), w_, font=f, fill=col + (int(255 * a),), anchor='lm'); x += f.getlength(w_) + sp

_HALO = None
def big_caption(fr, t, caps):
    """CAP / NUM / NAME big captions in the fixed lower-centre slot with halo and deep shadow, drawn at physical size"""
    global _HALO
    c = next((c for c in caps if c['t'][0] - 0.25 <= t <= c['end'] + 0.2), None)
    if not c: return fr, False
    out_a = 1 - cl((t - c['end']) / 0.2)
    if out_a <= 0: return fr, False
    if _HALO is None:
        yy, xx = np.mgrid[0:PH, 0:PW]; r = np.hypot((xx - PW / 2) / (PW * 0.40), (yy - PH * 0.71) / (PH * 0.20))
        _HALO = (np.clip(1 - r, 0, 1) ** 0.9 * 0.70).astype(np.float32)[..., None]
    vis = cl((t - c['t'][0] + 0.05) / 0.12) * out_a; fr = fr * (1 - _HALO * vis); cv = Canvas()
    if c['type'] == 'CAP':
        f = MS(104, 900); words = c['text'].split(); lines = [[]]
        for w_ in words:
            if lines[-1] and (len(lines[-1]) >= 4 or f.getlength(' '.join(lines[-1] + [w_])) > W * 0.82): lines.append([w_])
            else: lines[-1].append(w_)
        ys = [H * 0.715] if len(lines) == 1 else [H * 0.655, H * 0.775]; idx = 0
        for li, line in enumerate(lines[:2]):
            gap = f.getlength(' ') + 14; wid = [f.getlength(w_) for w_ in line]; x = W / 2 - (sum(wid) + gap * (len(line) - 1)) / 2
            for wi, w_ in enumerate(line):
                tw = c['t'][idx]; key = idx == len(words) - 1; cx = x + wid[wi] / 2; idx += 1; x += wid[wi] + gap; u = t - tw
                if u < -0.02: continue
                sc = (1.15 - 0.15 * eout(u / 0.12)) if key else (1.05 - 0.05 * eout(u / 0.12))
                sp = Canvas(wid[wi] + 40, 140); sp.text((sp.w / 2, 70), w_, font=f, fill=(YEL if key else WHITE) + (255,), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
                cv.paste(sp, cx, ys[li], 1.0, sc)
    elif c['type'] == 'NUM':
        n, unit = c['text'].split('|'); val = int(n); u = (t - (c['t'][0] - 0.85)) / 0.95; cur = int(round(val * eout(u))) if u < 1 else val
        cv.text((W / 2, H * 0.64), f'{cur:,}', font=MS(190, 900), fill=YEL + (255,), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
        cv.text((W / 2, H * 0.78), unit, font=MS(50, 900), fill=WHITE + (255,), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
    else:
        u = cl((t - c['t'][0]) / 0.45); f = CZ(96, 700); txt = c['text']; tr = 40 * (1 - eout(u)) + 6
        tot = sum(f.getlength(ch) + tr for ch in txt) - tr; x = W / 2 - tot / 2
        for ch in txt: cv.text((x, H * 0.715), ch, font=f, fill=WHITE + (255,), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255)); x += f.getlength(ch) + tr
    A = np.asarray(cv.img).astype(np.float32); al = A[..., 3:] / 255
    soft = cv2.resize(cv2.GaussianBlur(cv2.resize(al, (PW // 4, PH // 4)), (0, 0), 4), (PW, PH))[..., None]
    o = int(round(3 * S)); sharp = np.roll(np.roll(al, o, 0), o, 1)
    fr = fr * (1 - 0.55 * soft * vis); fr = fr * (1 - 0.8 * sharp * vis); fr = fr * (1 - al * vis) + A[..., :3] * al * vis
    return fr, True
def caption_events(c):
    out = []
    if c['type'] == 'CAP':
        for i, tw in enumerate(c['t'][:-1]): out.append(ev(tw - 0.01, 'hit', 'element', 0, 'cap word'))
        tk = c['t'][-1]
        if c['tier'] == 'A': out += [ev(tk - 0.8, 'riser', 'element'), ev(tk - 0.01, 'boom2', 'impact', 0, 'tier A ' + c['text']), ev(tk, 'subdrop', 'impact')]
        else: out.append(ev(tk - 0.01, 'boom1', 'impact', 0, 'cap ' + c['text']))
    elif c['type'] == 'NUM': out += [ev(c['t'][0] - 0.85, 'counter', 'element'), ev(c['t'][0] + 0.1, 'boom1', 'impact')]
    else: out += [ev(c['t'][0] - 0.1, 'swish', 'element'), ev(c['t'][0] + 0.05, 'subdrop', 'impact')]
    return out

# ============ face-cam composite at physical size (5.8b) ============
def face_comp(bg, rgba, z=1.0, cx_l=1330, cy_l=310, place_x_l=610):
    """bg: physical float frame. rgba: uint8 face layer at the master's face size (height = PH). The face is placed with its
    left edge at logical x=place_x_l, punch-in z about the logical face point (cx_l, cy_l); soft contact shadow + light wrap."""
    fh, fw = rgba.shape[:2]; sc = z
    fx, fy, px = cx_l * S, cy_l * S, place_x_l * S
    M = np.float32([[sc, 0, fx + (px - fx) * z], [0, sc, fy * (1 - z)]])
    fg = cv2.warpAffine(rgba[..., :3], M, (PW, PH), flags=cv2.INTER_LINEAR if z > 1.001 else cv2.INTER_NEAREST).astype(np.float32)
    al = cv2.warpAffine(rgba[..., 3], M, (PW, PH), flags=cv2.INTER_LINEAR if z > 1.001 else cv2.INTER_NEAREST).astype(np.float32)[..., None] / 255
    q = (PW // 4, PH // 4)
    sh = cv2.resize(cv2.GaussianBlur(cv2.resize(al[..., 0], q), (0, 0), 12), (PW, PH))[..., None]
    bg = bg * (1 - 0.28 * sh)
    inner = cv2.resize(cv2.GaussianBlur(cv2.resize(al[..., 0], q), (0, 0), 3), (PW, PH))[..., None]
    wrap = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, q), (0, 0), 6), (PW, PH)) * (al * (1 - inner)) * 0.5
    return fg * al + bg * (1 - al) + wrap
