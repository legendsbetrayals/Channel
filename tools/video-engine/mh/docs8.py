"""Premium document props: newspaper broadsheet, telegram form, agent dossier, clipped advert.
Each returns (RGBA page, dict of highlight boxes). Animated by docs8.animate(): desk, 3D tilt, push-in, light sweep, marker."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
FD = '/home/claude/mh/fonts/'
W, H = 1920, 1080
def F(n, s): return ImageFont.truetype(FD + n, s)
INK = (28, 22, 18, 255); INK2 = (60, 50, 42, 255)
def cl(x): return max(0.0, min(1.0, x))
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
# ---------------------------------------------------------------- paper
def paper(w, h, tone=(232, 220, 192), seed=3, fold=True, age=1.0):
    rs = np.random.RandomState(seed)
    n1 = cv2.GaussianBlur(rs.rand(h, w).astype(np.float32), (0, 0), 1.2) * 14
    n2 = cv2.GaussianBlur(rs.rand(h // 4, w // 4).astype(np.float32), (0, 0), 18); n2 = cv2.resize(n2, (w, h)) * 60 * age
    a = np.array(tone, np.float32)[None, None] - (n1 + n2)[..., None] * np.array([0.8, 0.9, 1.25])
    # stains
    for _ in range(int(5 * age)):
        cx, cy, r = rs.randint(0, w), rs.randint(0, h), rs.randint(60, 220)
        yy, xx = np.ogrid[:h, :w]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        ring = np.exp(-((d - r) / 6) ** 2) * 18 + (d < r) * 6
        a -= ring[..., None] * np.array([0.6, 0.8, 1.3])
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.clip(1 - np.minimum.reduce([xx, yy, w - xx, h - yy]) / (40 + 30 * age), 0, 1)
    a -= (edge ** 1.5)[..., None] * np.array([70, 80, 100]) * age
    if fold:  # horizontal + vertical creases
        for fy in (h // 2,):
            g = np.exp(-((yy - fy) / 3.0) ** 2); a -= g[..., None] * 38; a += (np.exp(-((yy - fy - 5) / 4.0) ** 2))[..., None] * 14
        for fx in (w // 2,):
            g = np.exp(-((xx - fx) / 3.0) ** 2); a -= g[..., None] * 26
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
FILL_FR = ("La séance du conseil de guerre s'est ouverte hier matin au palais de justice. Les débats se sont poursuivis à huis clos "
           "pendant deux jours. L'accusée, vêtue de bleu, a écouté sans émotion apparente la lecture de l'acte d'accusation. "
           "Le commissaire du gouvernement a requis la peine capitale. La défense, assurée par Maître Clunet, a plaidé pendant "
           "plus de deux heures. Après une courte délibération, les juges sont revenus avec un verdict unanime. ") * 4
def column_text(d, x, y, w, h, f, txt, fill=INK2, lh=None):
    lh = lh or int(f.size * 1.32); words = txt.split(); line = ''; yy = y
    for wd in words:
        t = (line + ' ' + wd).strip()
        if f.getlength(t) > w:
            d.text((x, yy), line, font=f, fill=fill); yy += lh; line = wd
            if yy > y + h - lh: break
        else: line = t
    return yy
def halftone(img, w, h, cell=5):
    g = ImageOps.grayscale(img).resize((w, h)); a = np.asarray(g).astype(np.float32) / 255
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            v = 1 - a[min(h - 1, yy + cell // 2), min(w - 1, xx + cell // 2)]; r = cell * 0.62 * math.sqrt(v)
            if r > 0.4: d.ellipse((xx + cell / 2 - r, yy + cell / 2 - r, xx + cell / 2 + r, yy + cell / 2 + r), fill=(25, 20, 16, 235))
    return out
# ---------------------------------------------------------------- props
def newspaper(spec):
    w, h = 1500, 2000; P = paper(w, h, seed=5); d = ImageDraw.Draw(P); HL = {}
    d.text((w / 2, 120), spec.get('mast', 'Le Petit Parisien'), font=F('Playfair.ttf', 150), fill=INK, anchor='mm')
    d.line((60, 215, w - 60, 215), fill=INK, width=6); d.line((60, 228, w - 60, 228), fill=INK, width=2)
    d.text((70, 252), spec.get('dateline', 'JEUDI 26 JUILLET 1917'), font=F('Cormorant.ttf', 34), fill=INK, anchor='lm')
    d.text((w - 70, 252), 'CINQ CENTIMES', font=F('Cormorant.ttf', 34), fill=INK, anchor='rm')
    d.line((60, 278, w - 60, 278), fill=INK, width=2)
    y = 330
    for i, l in enumerate(spec['head']):
        f = F('Oswald.ttf', 150 if i == 0 else 118); d.text((w / 2, y + 70), l, font=f, fill=INK, anchor='mm')
        bb = d.textbbox((w / 2, y + 70), l, font=f, anchor='mm'); HL[i] = bb; y += 165
    d.text((w / 2, y + 20), spec.get('deck', ''), font=F('Cormorant.ttf', 46), fill=INK, anchor='mm'); y += 80
    d.line((60, y, w - 60, y), fill=INK, width=2)
    # photo + columns
    if spec.get('photo'):
        ph = Image.open(spec['photo']).convert('RGB'); ih = int(560); iw = int(440)
        ph = ImageOps.fit(ph, (iw, ih)); P.alpha_composite(halftone(ph, iw, ih), (70, y + 30))
        d.rectangle((70, y + 30, 70 + iw, y + 30 + ih), outline=INK, width=2)
        d.text((70, y + ih + 50), spec.get('caption', 'MATA HARI'), font=F('Cormorant.ttf', 30), fill=INK)
        x0 = 540
    else: x0 = 70
    cw = (w - x0 - 70 - 40) // 2
    for c in range(2):
        column_text(d, x0 + c * (cw + 40), y + 30, cw, h - y - 100, F('Cormorant.ttf', 30), FILL_FR[c * 300:])
        if c == 0: d.line((x0 + cw + 20, y + 30, x0 + cw + 20, h - 80), fill=INK2, width=1)
    column_text(d, 70, y + 660, 440, h - y - 720, F('Cormorant.ttf', 30), FILL_FR[900:])
    return P, HL
def telegram(spec):
    w, h = 1500, 1000; P = paper(w, h, tone=(214, 206, 178), seed=8, fold=True, age=0.8); d = ImageDraw.Draw(P); HL = {}
    d.text((w / 2, 95), 'TÉLÉGRAMME', font=F('Playfair.ttf', 92), fill=(120, 40, 35, 255), anchor='mm')
    d.text((w / 2, 165), 'POSTES ET TÉLÉGRAPHES · SERVICE DU CHIFFRE', font=F('Cormorant.ttf', 32), fill=INK2, anchor='mm')
    for yy in (200, 206): d.line((80, yy, w - 80, yy), fill=(120, 40, 35, 255), width=2)
    for k, (lab, val) in enumerate([('ORIGINE', spec.get('origin', 'MADRID')), ('DESTINATION', spec.get('dest', 'BERLIN')), ('DATE', spec.get('date', 'DÉC. 1916'))]):
        x = 100 + k * 450; d.text((x, 245), lab, font=F('Inter.ttf', 22), fill=INK2); d.text((x, 285), val, font=F('SpecialElite.ttf', 44), fill=INK)
    y = 380
    for i, l in enumerate(spec['body']):  # pasted tape strips
        f = F('SpecialElite.ttf', 56); tw = f.getlength(l) + 60
        strip = paper(int(tw), 92, tone=(240, 232, 206), seed=20 + i, fold=False, age=0.3)
        sd = ImageDraw.Draw(strip); sd.text((30, 46), l, font=f, fill=INK, anchor='lm')
        strip = strip.rotate((i % 3 - 1) * 0.6, expand=True, resample=Image.BICUBIC)
        x = 110; P.alpha_composite(strip, (x, y)); HL[i] = (x + 20, y + 10, x + tw - 20, y + 82); y += 120
    d.text((w - 120, h - 70), spec.get('sig', 'KALLE'), font=F('SpecialElite.ttf', 40), fill=INK2, anchor='rm')
    return P, HL
def dossier(spec):
    w, h = 1400, 1800; P = paper(w, h, tone=(226, 214, 186), seed=11, fold=False, age=0.9); d = ImageDraw.Draw(P); HL = {}
    d.text((w / 2, 110), spec.get('head1', 'KAISERLICHES GENERALKONSULAT'), font=F('Cinzel.ttf', 56), fill=INK, anchor='mm')
    d.text((w / 2, 180), spec.get('head2', 'NACHRICHTENDIENST · GEHEIM'), font=F('Cormorant.ttf', 40), fill=INK2, anchor='mm')
    d.line((100, 225, w - 100, 225), fill=INK, width=3)
    y = 330
    for i, l in enumerate(spec['body']):
        f = F('SpecialElite.ttf', 54); d.text((120, y), l, font=f, fill=INK, anchor='lm'); HL[i] = d.textbbox((120, y), l, font=f, anchor='lm'); y += 110
    column_text(d, 140, y + 40, w - 280, 600, F('SpecialElite.ttf', 34), 'Die Agentin hat sich verpflichtet, in Paris Nachrichten zu sammeln und über Holland zu übermitteln. ' * 6, fill=INK2)
    if spec.get('photo'):
        ph = ImageOps.grayscale(Image.open(spec['photo'])).convert('RGB'); ph = ImageOps.fit(ph, (240, 300)).convert('RGBA')
        P.alpha_composite(ph, (w - 330, 250)); d.rectangle((w - 330, 250, w - 90, 550), outline=INK, width=3)
    return P, HL
def advert(spec):
    w, h = 900, 1150; P = paper(w, h, seed=14, fold=False, age=0.7); d = ImageDraw.Draw(P); HL = {}
    d.text((w / 2, 70), spec.get('mast', 'Het Nieuws van den Dag'), font=F('Playfair.ttf', 64), fill=INK, anchor='mm')
    d.text((w / 2, 125), spec.get('dateline', 'AMSTERDAM · 1895'), font=F('Cormorant.ttf', 30), fill=INK2, anchor='mm')
    d.line((40, 155, w - 40, 155), fill=INK, width=3)
    column_text(d, 50, 180, w - 100, 300, F('Cormorant.ttf', 30), 'Verkrijgbaar bij alle boekhandelaren. Te koop een net heerenhuis te Leeuwarden. ' * 5)
    y = 520; d.rectangle((60, y - 20, w - 60, y + 420), outline=INK, width=4)
    for i, l in enumerate(spec['body']):
        f = F('Playfair.ttf', 52 if i == 0 else 44); d.text((w / 2, y + 50 + i * 85), l, font=f, fill=INK, anchor='mm')
        HL[i] = d.textbbox((w / 2, y + 50 + i * 85), l, font=f, anchor='mm')
    column_text(d, 50, y + 460, w - 100, 200, F('Cormorant.ttf', 30), 'Brieven onder letter A, bureau van dit blad. ' * 6)
    # torn edge
    a = np.asarray(P).copy(); rs = np.random.RandomState(2)
    for x in range(w):
        cut = int(8 + 10 * abs(math.sin(x * 0.07)) + rs.rand() * 8); a[:cut, x, 3] = 0; a[h - cut:, x, 3] = 0
    return Image.fromarray(a), HL
# ---------------------------------------------------------------- desk + animation
_DESK = None
def desk():
    global _DESK
    if _DESK is None:
        rs = np.random.RandomState(9); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        grain = (np.sin(yy / 23 + xx / 400 + 9 * cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 60)) * 0.5 + 0.5) * 0.45 + cv2.GaussianBlur(rs.rand(H, W).astype(np.float32), (0, 0), 3) * 0.25
        base = np.dstack([46 + 22 * grain, 30 + 14 * grain, 20 + 8 * grain])
        v = np.clip(np.hypot((xx - W * 0.45) / W, (yy - H * 0.4) / H) * 1.6, 0, 1)
        _DESK = (base * (1 - 0.75 * v[..., None])).clip(0, 255).astype(np.uint8)
    return _DESK
def warp_page(page, z, rx, ry, cx, cy):
    """perspective-place an RGBA page: z scale, rx/ry tilt (radians-ish), centre cx,cy"""
    pw, ph = page.size; s = z * min(W * 0.62 / pw, H * 0.82 / ph)
    hw, hh = pw * s / 2, ph * s / 2
    src = np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]])
    pts = []
    for (x, y) in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
        zf = 1 + rx * y / hh * 0.5 + ry * x / hw * 0.5
        pts.append([cx + x / zf, cy + y / zf])
    M = cv2.getPerspectiveTransform(src, np.float32(pts))
    rgba = cv2.warpPerspective(np.asarray(page), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    return rgba, M
def animate(kind, spec, t, t0, t1, hl_at=1.0, hl_rows=(0,), stamp=None, stamp_at=1.7, label=None):
    if '_prop' not in spec:
        P, HLb = {'news': newspaper, 'tele': telegram, 'file': dossier, 'ad': advert}[kind](spec); spec['_prop'] = (P, HLb)
    P, HLb = spec['_prop']; d = t - t0; D = max(1.0, t1 - t0)
    page = P.copy()
    # marker highlight (multiply) grows left->right
    if d > hl_at:
        A = np.asarray(page).astype(np.float32)
        for j, r in enumerate(hl_rows):
            if r not in HLb: continue
            u = eout((d - hl_at - 0.35 * j) / 0.6)
            if u <= 0: continue
            x0, y0, x1, y1 = [int(v) for v in HLb[r]]; xb = int(x0 - 12 + (x1 - x0 + 24) * u)
            A[y0 - 8:y1 + 8, x0 - 12:xb, :3] *= np.array([1.0, 0.92, 0.38])
        page = Image.fromarray(A.clip(0, 255).astype(np.uint8))
    if stamp and d > stamp_at:
        k = eout((d - stamp_at) / 0.14); sl = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        sd.rounded_rectangle((10, 10, 890, 290), 24, outline=(178, 22, 28, 220), width=16)
        sd.text((450, 150), stamp, font=F('Oswald.ttf', 170), fill=(178, 22, 28, 225), anchor='mm')
        sl = sl.filter(ImageFilter.GaussianBlur(0.8)).rotate(-11, expand=True, resample=Image.BICUBIC)
        s_ = 1.8 - 0.8 * k; sl = sl.resize((int(sl.width * s_), int(sl.height * s_)))
        al = np.asarray(sl).astype(np.float32); al[..., 3] *= k * (0.85 + 0.15 * np.random.RandomState(4).rand(*al.shape[:2]))
        sl = Image.fromarray(al.clip(0, 255).astype(np.uint8)); pw, ph = page.size
        page.alpha_composite(sl, (int(pw * 0.62 - sl.width / 2), int(ph * 0.55 - sl.height / 2)))
    # camera: page slides in, tilts settle, slow push toward highlighted row
    u = eout(d / 0.9); z = 0.86 + 0.10 * u + 0.05 * ease(d / D)
    rx = 0.22 * (1 - u) + 0.06; ry = -0.18 * (1 - u) - 0.04 + 0.03 * math.sin(d * 0.6)
    cx = W / 2 + (1 - u) * 300; cy = H / 2 + (1 - u) * 520 - 20
    rgba, M = warp_page(page, z, rx, ry, cx, cy)
    if hl_rows and hl_rows[0] in HLb:   # push in toward the highlighted line
        k = ease((d - hl_at + 0.3) / 1.6) * 0.85
        if k > 0:
            x0, y0, x1, y1 = HLb[hl_rows[0]]; p = cv2.perspectiveTransform(np.float32([[[(x0 + x1) / 2, (y0 + y1) / 2]]]), M)[0, 0]
            zz = 1 + 0.75 * k
            rgba, M = warp_page(page, z * zz, rx, ry, cx, cy)
            p = cv2.perspectiveTransform(np.float32([[[(x0 + x1) / 2, (y0 + y1) / 2]]]), M)[0, 0]
            rgba, M = warp_page(page, z * zz, rx, ry, cx + (W / 2 - p[0]) * k, cy + (H / 2 - p[1]) * k)
    fr = desk().astype(np.float32)
    a = rgba[..., 3:4].astype(np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), 28)[..., None] if a.ndim == 2 else cv2.GaussianBlur(a[..., 0], (0, 0), 28)[..., None]
    sh = np.roll(np.roll(sh, 30, 0), 24, 1); fr *= (1 - 0.7 * sh)
    fr = fr * (1 - a) + rgba[..., :3].astype(np.float32) * a
    # light sweep + lamp pool
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = -400 + (W + 800) * cl((d - 0.4) / 1.6); band = np.exp(-(((xx - sx) + (yy - H / 2) * 0.35) / 160) ** 2) * 0.22 * (a[..., 0] if a.ndim == 3 else a)
    pool = np.exp(-(((xx - W * 0.45) / (W * 0.55)) ** 2 + ((yy - H * 0.42) / (H * 0.6)) ** 2))
    fr = fr * (0.55 + 0.5 * pool[..., None]) + 255 * band[..., None] * np.array([1, 0.92, 0.75])
    out = fr.clip(0, 255).astype(np.uint8)
    if label:
        L = Image.fromarray(out); dl = ImageDraw.Draw(L)
        dl.text((W - 120, H - 170), label, font=F('Inter.ttf', 22), fill=(255, 214, 140), anchor='rm'); out = np.asarray(L)
    fin = ease(d / 0.25) * ease((t1 - t) / 0.3)
    return out if fin >= 1 else (out.astype(np.float32) * fin).astype(np.uint8)
