"""v7 graphics: chapter cards, freeze intros, split screens, counters, myth stamps, docs, quote, hero, evidence board."""
import math, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render as R
from render import W, H, cl, ease, eout, vat, cover, img
FD = '/home/claude/mh/fonts/'
GOLD = (217, 178, 106); RED = (196, 32, 38); IVORY = (240, 232, 214); LG = (255, 214, 140)
_F = {}
def F(name, sz):
    k = (name, sz)
    if k not in _F: _F[k] = ImageFont.truetype(FD + name, sz)
    return _F[k]
def txt(d, xy, s, f, fill, anchor='mm', track=0):
    if not track: d.text(xy, s, font=f, fill=fill, anchor=anchor); return
    tw = sum(f.getlength(c) for c in s) + track * (len(s) - 1); x = xy[0] - tw / 2 if anchor[0] == 'm' else (xy[0] - tw if anchor[0] == 'r' else xy[0])
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + anchor[1]); x += f.getlength(c) + track
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def shadow(lay, r=16, k=0.8):
    s = lay.split()[3].filter(ImageFilter.GaussianBlur(r)); o = Image.new('RGBA', lay.size, (0, 0, 0, 0)); o.putalpha(s.point(lambda v: int(v * k)))
    o.alpha_composite(lay); return o
def comp(fr, lay, a=1.0):
    a = float(min(1.0, max(0.0, a)))
    if a <= 0: return fr
    L = np.asarray(lay).astype(np.float32); al = np.clip(L[..., 3:] / 255 * a, 0, 1)
    return np.clip(fr.astype(np.float32) * (1 - al) + L[..., :3] * al, 0, 255).astype(np.uint8)
def dark(fr, k): return np.clip(fr.astype(np.float32) * (1 - min(1, max(0, k))), 0, 255).astype(np.uint8)
def bgclip(name, t, t0, z=1.08):
    if name and os.path.exists(f'clips/{name}.mp4'): return cover(vat(name, 0.3 + (t - t0)), z + 0.02 * (t - t0), .5, .5)
    return film_black(t)
_NOISE = None
def film_black(t):
    global _NOISE
    if _NOISE is None: _NOISE = (np.random.RandomState(3).rand(H // 4, W // 4) * 18).astype(np.float32)
    n = cv2.resize(np.roll(_NOISE, int(t * 97) % (W // 4), 1), (W, H))
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.3, 0, 1)
    b = (10 + n * 0.6 + v * 16).astype(np.float32)
    return np.dstack([b * 1.05, b, b * 0.9]).clip(0, 255).astype(np.uint8)
def photo(path, w, h):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB); ih, iw = im.shape[:2]; s = max(w / iw, h / ih)
    im = cv2.resize(im, (int(iw * s) + 1, int(ih * s) + 1), interpolation=cv2.INTER_AREA); y0 = max(0, (im.shape[0] - h) // 4); x0 = (im.shape[1] - w) // 2
    return Image.fromarray(im[y0:y0 + h, x0:x0 + w])
def frame_of(clip, ts=2.0):
    c = cv2.VideoCapture(f'clips/{clip}.mp4'); c.set(1, int(ts * 24)); ok, f = c.read()
    return cv2.cvtColor(f, cv2.COLOR_BGR2RGB) if ok else np.zeros((H, W, 3), np.uint8)
# ------------------------------------------------------------------ chapter card (during inserted gap)
CHN = ['I', 'II', 'III', 'IV']
def chapter_card(fr, t, g0, g1, kd):
    n, title, sub = kd.split('|'); d = t - g0; D = g1 - g0
    if d < 0:   # last 0.3 s before the act pause: outgoing shot dips to black
        return np.clip(fr.astype(np.float32) * min(1.0, -d / 0.3), 0, 255).astype(np.uint8)
    a = eout(d / 0.35) * ease((g1 + 0.5 - t) / 0.55)
    base = film_black(t)
    if t > g1: fr2 = fr
    else: fr2 = base
    lay = layer(); dr = ImageDraw.Draw(lay)
    sc = 1 + 0.03 * d
    u = eout(d / 0.6)
    txt(dr, (W / 2, H / 2 - 150), 'ACT  ' + n, F('Cinzel.ttf', 40), (*GOLD, int(255 * u)), track=10)
    dr.line((W / 2 - 220 * u, H / 2 - 105, W / 2 + 220 * u, H / 2 - 105), fill=(*RED, 230), width=3)
    tf = F('Playfair.ttf', 118 if len(title) < 14 else 96)
    txt(dr, (W / 2, H / 2), title, tf, (*IVORY, int(255 * eout((d - 0.15) / 0.5))), track=4)
    txt(dr, (W / 2, H / 2 + 105), sub, F('Cormorant.ttf', 46), (*LG, int(255 * eout((d - 0.35) / 0.5))), track=6)
    k = CHN.index(n); y = H / 2 + 200
    for i in range(4):
        x = W / 2 + (i - 1.5) * 60; on = i <= k
        dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(*(RED if i == k else GOLD), 255 if on else 70))
    out = comp(fr2, shadow(lay, 18), a if t > g1 else 1.0)
    if t <= g1:
        # crossfade into the card from the incoming frame and flash on impact
        if d < 0.45: out = np.clip(out.astype(np.float32) * max(0, d / 0.45), 0, 255).astype(np.uint8)  # rise from black, never from a frozen frame
        fl = math.exp(-abs(d - 0.32) * 18) * 0.35
        out = np.clip(out.astype(np.float32) + 255 * fl * np.array([1, .85, .6]), 0, 255).astype(np.uint8)
    return out
# ------------------------------------------------------------------ specs per shot-table row
SPEC = {
 9: dict(g='doc', head='HET NIEUWS VAN DEN DAG · 1895', body=['OFFICIER, met verlof uit Indië,', 'zoekt kennismaking met een lief', 'meisje van goeden huize, met het', 'doel tot huwelijk.'],
         hl=0, trans='"Army officer on leave from the Indies seeks a wife"', label='MARRIAGE ADVERT · 1895 · RECONSTRUCTION'),
 12: dict(g='split', L=('w_bride', 'MARGARETHA', 'AGE 18'), R=('a10_macleod', 'RUDOLF MACLEOD', 'AGE 38'), mid='20 YEARS'),
 24: dict(g='myth', claim='POISONED?', verdict='NEVER PROVEN', bg='v_poison'),
 36: dict(g='split', L=('a35_stage', 'WHAT SHE SAID', 'A PRINCESS FROM JAVA'), R=('@arch/Margaretha_Geertruida_MacLeod-Zelle_in_the_Dutch_East_Indies_-_1900.jpg', 'THE TRUTH', 'A DUTCH GIRL FROM LEEUWARDEN'), mid='VS'),
 49: dict(g='doc', head='KAISERLICHES GENERALKONSULAT · GEHEIM', body=['Agentin:  ZELLE, Margaretha', 'Deckname:  H-21', 'Vorschuss:  20.000 Francs', 'Auftrag:  Frankreich'], hl=1,
          stamp='H-21', label='GERMAN AGENT FILE · 1916 · RECONSTRUCTION'),
 61: dict(g='freeze', clip='x_ladoux', ts=3.0, name='CAPT. GEORGES LADOUX', role='HEAD OF FRENCH COUNTER-INTELLIGENCE'),
 64: dict(g='counter', a=20000, b=1000000, unit='FRANCS', L='GERMANY PAID', R='SHE ASKED FRANCE FOR', bg='L67_ladoux'),
 71: dict(g='freeze', clip='x_attache', ts=3.0, name='MAJOR ARNOLD KALLE', role='GERMAN MILITARY ATTACHÉ · MADRID'),
 79: dict(g='doc', head='TÉLÉGRAMME INTERCEPTÉ · DÉC. 1916', body=['MADRID  —  BERLIN', 'AGENT H-21 ARRIVED PARIS.', 'PAY 5,000 FRANCS.', 'NO VALUABLE INFORMATION.'], hl=1, circle='H-21',
          label='INTERCEPTED TELEGRAM · RECONSTRUCTION'),
 80: dict(g='evidence', stage=1),
 93: dict(g='hero', text=['NO SECRET', 'OF REAL VALUE'], bg='@evidence'),
 95: dict(g='quote', q=['"There was not enough evidence', 'to whip a cat."'], who='— attributed to the prosecutor, years later', tag='REPORTED'),
 96: dict(g='myth', claim='"NOT ENOUGH TO WHIP A CAT"', verdict='UNCONFIRMED', bg=None),
 99: dict(g='doc', head='LE PETIT PARISIEN · 26 JUILLET 1917', body=['MATA HARI', 'CONDAMNÉE À MORT', 'Le conseil de guerre a rendu', 'son verdict à l\'unanimité.'], hl=1, big=True,
          label='NEWSPAPER · JULY 1917 · RECONSTRUCTION'),
 101: dict(g='stamp', bg='L101_letter', verdict='REJETÉ'),
 106: dict(g='myth', claim='THE KISS · THE OPEN COAT', verdict='LEGEND', bg='x_kiss'),
 111: dict(g='evidence', stage=2),
 117: dict(g='split', L=('@arch/Mata-Hari_1915.jpg', 'FACT', 'TOOK GERMAN MONEY'), R=('a48_money', 'FACT', 'LIED ABOUT ALMOST EVERYTHING'), mid=''),
 118: dict(g='hero', text=["NO SOLDIER'S DEATH", 'EVER PROVEN'], bg='@evidence'),
 121: dict(g='split', L=('x_madrid', 'FOR GERMANY', '20,000 FRANCS'), R=('x_ladoux_meet', 'FOR FRANCE', 'OFFERED HERSELF'), mid='BOTH'),
 122: dict(g='evidence', stage=3),
 124: dict(g='hero', text=['MOST HISTORIANS:', 'NO'], bg='a116_historians'),
}
# ------------------------------------------------------------------ builders
def make(spec, prev, T, md=None):
    sp = SPEC.get(md) or {}
    g = sp.get('g') or spec.get('g')
    fn = {'doc': g_doc, 'split': g_split, 'myth': g_myth, 'freeze': g_freeze, 'counter': g_counter, 'evidence': g_evidence,
          'hero': g_hero, 'quote': g_quote, 'stamp': g_stamp, 'chapter': g_chapterbg}.get(g, g_hero)
    if g == 'doc': return g_doc(sp, prev, md)
    return fn(dict(spec, **sp), prev)
def g_chapterbg(sp, prev):
    bg = sp.get('bg') or prev
    def f(t, t0, t1): return bgclip(bg, t, t0)
    return f
_PAPER = None
def paper(w, h):
    rs = np.random.RandomState(7); base = np.array([226, 212, 182], np.float32)
    n = cv2.GaussianBlur(rs.rand(h, w).astype(np.float32), (0, 0), 3) * 30 + cv2.GaussianBlur(rs.rand(h, w).astype(np.float32), (0, 0), 40) * 40
    a = base[None, None] - n[..., None] * np.array([1, 1.1, 1.4])
    yy, xx = np.mgrid[0:h, 0:w]; e = np.clip(1 - np.minimum.reduce([xx, yy, w - xx, h - yy]) / 60, 0, 1)
    a = a - e[..., None] * 70
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
DOC8 = {9: ('ad', dict(body=['OFFICIER, met verlof uit Indië,', 'zoekt kennismaking met een', 'lief meisje van goeden huize,', 'met het doel tot huwelijk.']), (0, 1), None, 'MARRIAGE ADVERT · 1895 · RECONSTRUCTION'),
 49: ('file', dict(body=['Agentin:  ZELLE, Margaretha', 'Deckname:  H-21', 'Vorschuss:  20.000 Francs'], photo='arch/Mata-Hari_1915.jpg'), (1,), 'H-21', 'GERMAN AGENT FILE · 1916 · RECONSTRUCTION'),
 79: ('tele', dict(body=['AGENT H-21 ARRIVÉE PARIS.', 'PAYER 5.000 FRANCS.', 'AUCUNE INFORMATION UTILE.']), (0,), None, 'INTERCEPTED TELEGRAM · DEC 1916 · RECONSTRUCTION'),
 99: ('news', dict(head=['MATA HARI', 'CONDAMNÉE À MORT'], deck="Le conseil de guerre a rendu son verdict à l'unanimité", photo='arch/Mata-Hari_1915.jpg'), (0, 1), None, 'NEWSPAPER · JULY 1917 · RECONSTRUCTION')}
def g_doc(sp, prev, md=None):
    import docs8
    kind, spec, hl, st, label = DOC8[md]
    def f(t, t0, t1): return docs8.animate(kind, spec, t, t0, t1, hl_rows=hl, stamp=st, label=label)
    return f
def side(src, t, t0, w, h):
    if src.startswith('@'):
        im = np.asarray(photo(src[1:], w, h).convert('L').convert('RGB')); return im
    fr = cover(vat(src, 0.5 + (t - t0)), 1.05 + 0.015 * (t - t0), .5, .5)
    x0 = (fr.shape[1] - w) // 2; return fr[:h, x0:x0 + w]
def g_split(sp, prev):
    w = W // 2 - 4
    yy = np.mgrid[0:H, 0:1][0].astype(np.float32)
    PLATE = np.clip((yy - H * 0.52) / (H * 0.36), 0, 1) ** 1.3 * 0.82      # dark gradient for text
    def f(t, t0, t1):
        d = t - t0; out = np.zeros((H, W, 3), np.uint8)
        L = side(sp['L'][0], t, t0, w, H); Rr = side(sp['R'][0], t, t0, w, H)
        sl = int((1 - eout(d / 0.45)) * w)
        if sl < w: out[:, :w - sl] = L[:, sl:]; out[:, W - w + sl:] = Rr[:, :w - sl]
        o = out.astype(np.float32) * (1 - PLATE[..., None]) * 0.92
        out = o.clip(0, 255).astype(np.uint8)
        lay = layer(); dr = ImageDraw.Draw(lay); u = eout((d - 0.35) / 0.4)
        for (src, top, main), x, col in ((sp['L'], W * 0.25, (110, 180, 255)), (sp['R'], W * 0.75, (245, 80, 80))):
            dr.rectangle((x - 60, H - 330, x + 60, H - 322), fill=(*col, int(255 * u)))
            txt(dr, (x, H - 285), top, F('Inter.ttf', 40), (*col, int(255 * u)), track=8)
            fs = 92 if len(main) < 18 else 72 if len(main) < 26 else 60
            txt(dr, (x, H - 205), main, F('Oswald.ttf', fs), (255, 255, 255, int(255 * u)))
        g_ = eout(d / 0.5)
        dr.rectangle((W // 2 - 3, int(H * (1 - g_) / 2), W // 2 + 3, int(H - H * (1 - g_) / 2)), fill=(*GOLD, 255))
        if sp.get('mid'):
            k = eout((d - 0.6) / 0.3); r = 70
            dr.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=(14, 12, 10, int(235 * k)), outline=(*GOLD, int(255 * k)), width=4)
            txt(dr, (W / 2, H / 2), sp['mid'], F('Oswald.ttf', 40 if len(sp['mid']) < 5 else 30), (*GOLD, int(255 * k)))
        return comp(out, shadow(lay, 12, 0.9), 1.0)
    return f
def g_myth(sp, prev):
    bg = sp.get('bg') or prev
    def f(t, t0, t1):
        d = t - t0; base = dark(bgclip(bg, t, t0), 0.5)
        lay = layer(); dr = ImageDraw.Draw(lay)
        txt(dr, (W / 2, H / 2 - 110), 'MYTH OR FACT?', F('Inter.ttf', 30), (*LG, int(255 * eout(d / 0.4))), track=8)
        txt(dr, (W / 2, H / 2 - 20), sp['claim'], F('Playfair.ttf', 78 if len(sp['claim']) < 20 else 56), (*IVORY, int(255 * eout(d / 0.5))))
        out = comp(base, shadow(lay, 14))
        if d > 1.1:
            k = eout((d - 1.1) / 0.16); sl = Image.new('RGBA', (760, 210), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
            sd.rounded_rectangle((8, 8, 752, 202), 16, outline=(205, 30, 36, 240), width=12)
            txt(sd, (380, 105), sp['verdict'], F('Oswald.ttf', 110 if len(sp['verdict']) < 10 else 84), (205, 30, 36, 245))
            sl = sl.rotate(-8, expand=True, resample=Image.BICUBIC); s_ = 1.9 - 0.9 * k
            sl = sl.resize((int(sl.width * s_), int(sl.height * s_)))
            l2 = layer(); l2.alpha_composite(sl, (int(W / 2 - sl.width / 2), int(H / 2 + 120 - sl.height / 2)))
            out = comp(out, l2, k)
            if d < 1.45: out = np.roll(out, int(10 * math.sin(d * 120) * (1.45 - d) / 0.35), 1)
        return out
    return f
def g_stamp(sp, prev):
    def f(t, t0, t1):
        d = t - t0; base = bgclip(sp['bg'], t, t0, 1.0)
        A = base.astype(np.float32); A[330:760, 560:1500] = cv2.GaussianBlur(A[330:760, 560:1500], (0, 0), 7) * 0.92; base = A.clip(0, 255).astype(np.uint8)
        if d < 0.5: return base
        k = eout((d - 0.5) / 0.16); sl = Image.new('RGBA', (760, 230), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        sd.rounded_rectangle((8, 8, 752, 222), 16, outline=(190, 25, 30, 235), width=12)
        txt(sd, (380, 115), sp['verdict'], F('Oswald.ttf', 130), (190, 25, 30, 240))
        sl = sl.rotate(-14, expand=True, resample=Image.BICUBIC); s_ = 1.9 - 0.9 * k
        sl = sl.resize((int(sl.width * s_), int(sl.height * s_)))
        l2 = layer(); l2.alpha_composite(sl, (int(1000 - sl.width / 2), int(560 - sl.height / 2)))
        out = comp(base, l2, k * 0.92)
        if d < 0.8: out = np.roll(out, int(9 * math.sin(d * 120) * (0.8 - d) / 0.3), 1)
        return out
    return f
def g_freeze(sp, prev):
    F0 = cover(frame_of(sp['clip'], sp.get('ts', 2.0)), 1.0, .5, .5)
    g = cv2.cvtColor(cv2.cvtColor(F0, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB).astype(np.float32)
    FZ = (g * np.array([1.0, 0.92, 0.85]) * 0.8).clip(0, 255).astype(np.uint8)
    def f(t, t0, t1):
        d = t - t0; z = 1.0 + 0.04 * eout(d / 2.5)
        base = cover(F0 if d < 0.12 else FZ, z, .5, .5)
        if d < 0.15: base = np.clip(base.astype(np.float32) + 255 * (0.15 - d) / 0.15 * 0.6, 0, 255).astype(np.uint8)
        lay = layer(); dr = ImageDraw.Draw(lay); u = eout((d - 0.15) / 0.45)
        x = 140; y = H - 330
        dr.rectangle((x, y, x + 8, y + 150), fill=(*RED, int(255 * u)))
        txt(dr, (x + 40 - 60 * (1 - u), y + 40), sp['name'], F('Oswald.ttf', 84), (255, 255, 255, int(255 * u)), anchor='lm')
        txt(dr, (x + 42 - 60 * (1 - u), y + 115), sp['role'], F('Inter.ttf', 34), (*LG, int(255 * eout((d - 0.35) / 0.45))), anchor='lm', track=3)
        return comp(base, shadow(lay, 14))
    return f
def g_counter(sp, prev):
    def f(t, t0, t1):
        d = t - t0; base = dark(cv2.GaussianBlur(bgclip(sp.get('bg') or prev, t, t0), (0, 0), 6), 0.6)
        lay = layer(); dr = ImageDraw.Draw(lay)
        u1 = eout(d / 0.4); txt(dr, (W / 2, H / 2 - 210), sp['L'] + '  20,000 FRANCS', F('Inter.ttf', 38), (*LG, int(255 * u1)), track=3)
        k = eout(cl((d - 0.5) / 1.6)); v = int(sp['a'] + (sp['b'] - sp['a']) * k)
        txt(dr, (W / 2, H / 2 - 120), sp['R'], F('Inter.ttf', 34), (255, 255, 255, int(255 * eout((d - 0.3) / 0.4))), track=4)
        txt(dr, (W / 2, H / 2 + 20), f'{v:,}', F('Oswald.ttf', 210), (235, 45, 50, 255 if d > 0.4 else 0))
        txt(dr, (W / 2, H / 2 + 160), sp['unit'], F('Cinzel.ttf', 52), (*GOLD, int(255 * eout((d - 0.6) / 0.4))), track=14)
        out = comp(base, shadow(lay, 16))
        if 2.1 < d < 2.4: out = np.roll(out, int(8 * math.sin(d * 140)), 0)
        return out
    return f
def g_hero(sp, prev):
    bg = sp.get('bg') or prev
    ev = g_evidence({'stage': 3}, prev) if bg == '@evidence' else None
    def f(t, t0, t1):
        d = t - t0; base = ev(t, t0, t1) if ev else bgclip(bg, t, t0)
        base = dark(base, 0.5 * eout(d / 0.25))
        lay = layer(); dr = ImageDraw.Draw(lay); lines = sp.get('text') or ['']
        if isinstance(lines, str): lines = [lines]
        for i, l in enumerate(lines):
            p = eout((d - 0.12 * i) / 0.18); s = 1 + 0.6 * (1 - p)
            f_ = F('Oswald.ttf', int(150 * s) if len(l) < 14 else int(116 * s))
            txt(dr, (W / 2, H / 2 - 70 + 150 * i - 75 * (len(lines) - 1) + 75), l, f_, (*(IVORY if i < len(lines) - 1 else (240, 50, 55)), int(255 * min(1, p * 2))))
        out = comp(base, shadow(lay, 20, 0.9))
        if 0.18 < d < 0.5: out = np.roll(out, int(12 * math.sin(d * 100) * (0.5 - d) / 0.32), 1)
        return out
    return f
def g_quote(sp, prev):
    def f(t, t0, t1):
        d = t - t0; base = film_black(t); lay = layer(); dr = ImageDraw.Draw(lay)
        for i, l in enumerate(sp['q']):
            n = int(len(l) * cl((d - 0.3 - 0.9 * i) / 0.9))
            txt(dr, (W / 2, H / 2 - 60 + 95 * i), l[:n] if n else ' ', F('Playfair.ttf', 72), (*IVORY, 255))
        txt(dr, (W / 2, H / 2 + 150), sp['who'], F('Cormorant.ttf', 40), (*LG, int(255 * eout((d - 2.2) / 0.5))))
        if d > 2.6:
            k = eout((d - 2.6) / 0.15); txt(dr, (W / 2, H / 2 - 210), sp['tag'], F('Oswald.ttf', 46), (205, 30, 36, int(255 * k)), track=10)
        return comp(base, shadow(lay, 12))
    return f
# ------------------------------------------------------------------ evidence board
_BOARD = None
def board():
    global _BOARD
    if _BOARD is None:
        rs = np.random.RandomState(11); n = cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 2) * 40 + cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 60) * 60
        b = np.dstack([62 + n, 42 + n * 0.75, 28 + n * 0.5])
        yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.5, 0, 1)
        _BOARD = (b * (1 - 0.7 * v[..., None])).clip(0, 255).astype(np.uint8)
    return _BOARD
PINS = {'MH': ('@arch/Mata-Hari_1915.jpg', 'MATA HARI', (W / 2, 400)), 'KA': ('stills/L78_kalle_smirk.jpg', 'KALLE', (420, 320)),
        'LA': ('stills/L67_ladoux.jpg', 'LADOUX', (1500, 320)), 'KR': ('x_consul', 'KROEMER', (420, 780)), 'MA': ('stills/L57_maslov.jpg', 'MASLOV', (1500, 780)),
        'H21': (None, 'H-21', (W / 2, 850))}
_PC = {}
def polaroid(key):
    if key in _PC: return _PC[key]
    src, name, _ = PINS[key]; w, h = (300, 300) if key == 'MH' else (230, 230)
    card = Image.new('RGBA', (w + 30, h + 80), (238, 232, 218, 255))
    if src is None:
        p = Image.new('RGB', (w, h), (226, 212, 182)); dd = ImageDraw.Draw(p); txt(dd, (w / 2, h / 2), 'H-21', F('Oswald.ttf', 96), (190, 25, 30))
    elif src.startswith('@'): p = photo(src[1:], w, h).convert('L').convert('RGB')
    elif src.endswith('.jpg'): p = photo(src, w, h)
    else: p = Image.fromarray(cv2.resize(cover(frame_of(src, 2.0), 1.0, .5, .5)[200:880, 620:1300], (w, h)))
    card.paste(p, (15, 15)); dd = ImageDraw.Draw(card); txt(dd, ((w + 30) / 2, h + 48), name, F('SpecialElite.ttf', 34), (30, 25, 20, 255))
    _PC[key] = card; return card
def g_evidence(sp, prev):
    st = sp.get('stage', 1)
    keys = {1: ['KA', 'H21', 'LA', 'MH'], 2: ['KA', 'H21', 'LA', 'MH'], 3: ['MH', 'KA', 'LA', 'KR', 'MA', 'H21']}[st]
    links = {1: [('KA', 'H21'), ('H21', 'LA')], 2: [('KA', 'H21'), ('H21', 'LA'), ('LA', 'MH')], 3: [(k, 'MH') for k in ['KA', 'LA', 'KR', 'MA', 'H21']]}[st]
    def f(t, t0, t1):
        d = t - t0; im = Image.fromarray(board()).convert('RGBA'); dr = ImageDraw.Draw(im, 'RGBA')
        for i, k in enumerate(keys):
            c = polaroid(k); x, y = PINS[k][2]; a = eout((d - 0.12 * i) / 0.3)
            if a <= 0: continue
            cc = c.rotate((hash(k) % 9 - 4), expand=True, resample=Image.BICUBIC)
            im.alpha_composite(cc, (int(x - cc.width / 2), int(y - cc.height / 2 - 30 * (1 - a))))
            dr.ellipse((x - 9, y - cc.height / 2 + 6, x + 9, y - cc.height / 2 + 24), fill=(200, 20, 25, 255))
        for j, (a_, b_) in enumerate(links):
            u = eout((d - 0.6 - 0.35 * j) / 0.5)
            if u <= 0: continue
            (x0, y0), (x1, y1) = PINS[a_][2], PINS[b_][2]
            dr.line((x0, y0, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), fill=(210, 25, 30, 235), width=5)
        if st == 2 and d > 1.6:
            k = eout((d - 1.6) / 0.2); x, y = PINS['LA'][2]; r = 150 * (2 - k)
            dr.line((x - r, y - r, x + r, y + r), fill=(220, 20, 25, 255), width=18); dr.line((x + r, y - r, x - r, y + r), fill=(220, 20, 25, 255), width=18)
            txt(dr, (x, y + 190), 'ARRESTED', F('Oswald.ttf', 64), (230, 30, 35, int(255 * k)))
        out = np.asarray(im.convert('RGB')).copy()
        z = 1.0 + 0.05 * d / max(1, t1 - t0); return cover(out, z, .5, .5)
    return f
