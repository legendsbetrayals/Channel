"""Legends & Betrayals - living campaign map engine (skill 6.7).
One map that returns and grows: relief base, character medallions, army columns,
battle effects, betrayal rims, red scars, date ticker, pins and labels."""
import math, os, re, numpy as np, cv2
ROLL_LAND = 2.0
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
SS = 2                                   # overlay supersampling
FONT = '/home/claude/fonts/lb/'
GOLD = (226, 182, 92); RED = (214, 38, 48); BLUE = (110, 168, 225); INK = (12, 13, 18)
MED = os.path.join(os.path.dirname(__file__), 'med')

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def lerp(a, b, u): return a + (b - a) * u

def font(name, size, wght=None):
    f = ImageFont.truetype(FONT + name, int(size))
    if wght is not None:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

# ---------------- base map ----------------
EXT = (-10.0, 42.0, 34.0, 60.0)           # lon0, lon1, lat0, lat1  (France -> Moscow)
PPD = 120                                 # base pixels per degree of latitude
LATC = 51.0; KX = math.cos(math.radians(LATC))
_BASE = None
def base():
    global _BASE
    if _BASE is not None: return _BASE
    cache = os.path.join(os.path.dirname(__file__), 'base_campaign.png')
    if os.path.exists(cache):
        _BASE = cv2.cvtColor(cv2.imread(cache), cv2.COLOR_BGR2RGB); return _BASE
    rel = cv2.cvtColor(cv2.imread('/home/claude/mh/geo/relief_graded.png'), cv2.COLOR_BGR2RGB)
    lon0, lon1, lat0, lat1 = EXT
    BW = int((lon1 - lon0) * PPD * KX); BH = int((lat1 - lat0) * PPD)
    xs = ((lon0 + (np.arange(BW) + .5) / BW * (lon1 - lon0)) + 25) * 60
    ys = (65 - (lat1 - (np.arange(BH) + .5) / BH * (lat1 - lat0))) * 60
    mx, my = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
    b = cv2.remap(rel, mx, my, cv2.INTER_CUBIC).astype(np.float32)
    R_, G_, B_ = b[..., 0], b[..., 1], b[..., 2]
    water = np.clip((B_ - R_ - 25) / 30, 0, 1)
    water = cv2.GaussianBlur(water, (0, 0), 0.8)[..., None]
    # smooth hillshade from the global elevation map (large forms only, no vegetation noise)
    el = cv2.imread('/home/claude/mh/geo/elev_bump_4k.jpg', 0).astype(np.float32)
    Hh, Wh = el.shape
    ex = ((lon0 + (np.arange(BW) + .5) / BW * (lon1 - lon0)) + 180) / 360 * Wh
    ey = (90 - (lat1 - (np.arange(BH) + .5) / BH * (lat1 - lat0))) / 180 * Hh
    emx, emy = np.meshgrid(ex.astype(np.float32), ey.astype(np.float32))
    e = cv2.GaussianBlur(cv2.remap(el, emx, emy, cv2.INTER_CUBIC), (0, 0), 7)
    gx = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=5)
    shade = np.tanh((-gx - gy) * 0.005)                                   # light from top-left
    hi = np.clip(e / 255, 0, 1)
    land = np.array([54, 48, 40], np.float32) + shade[..., None] * np.array([34, 30, 24]) + np.sqrt(hi)[..., None] * np.array([18, 15, 11])
    sea = np.array([12, 24, 40], np.float32) + 0 * land
    coast = np.clip(cv2.GaussianBlur(water, (0, 0), 10)[..., None] if water.ndim == 2 else cv2.GaussianBlur(water[..., 0], (0, 0), 10)[..., None], 0, 1)
    sea = sea + (1 - coast) * np.array([10, 22, 34])                            # lighter shallow water near coasts and in rivers
    out = land * (1 - water) + sea * water
    _BASE = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(cache, cv2.cvtColor(_BASE, cv2.COLOR_RGB2BGR)); return _BASE

def geo2base(lon, lat):
    lon0, lon1, lat0, lat1 = EXT
    return (lon - lon0) * PPD * KX, (lat1 - lat) * PPD

# ---------------- camera ----------------
TILT = 0.07
_PM = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]),
                                  np.float32([[-W * TILT, -H * .05], [W * (1 + TILT), -H * .05], [W, H], [0, H]]))
def tilt_pt(x, y):
    v = _PM @ np.array([x, y, 1.0]); return v[0] / v[2], v[1] / v[2]

class Cam:
    """keys: [(t, lon, lat, width_deg)] eased between keys"""
    def __init__(self, keys): self.k = keys
    def at(self, t):
        k = self.k
        if t <= k[0][0]: a = k[0][1:]
        elif t >= k[-1][0]: a = k[-1][1:]
        else:
            for i in range(len(k) - 1):
                if k[i][0] <= t <= k[i + 1][0]:
                    u = ease((t - k[i][0]) / (k[i + 1][0] - k[i][0]))
                    a = tuple(lerp(k[i][j], k[i + 1][j], u) for j in (1, 2, 3)); break
        lon, lat, wd = a
        cx, cy = geo2base(lon, lat); s = W / (wd * PPD * KX)
        return cx, cy, s

def S(cam, lon, lat):
    """geo -> flat screen (before tilt)"""
    bx, by = geo2base(lon, lat); cx, cy, s = cam
    return (bx - cx) * s + W / 2, (by - cy) * s + H / 2

def render_base(cam):
    cx, cy, s = cam
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(base(), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ---------------- paths ----------------
def path_pts(pts, n=200):
    """smooth geo polyline -> dense list (Catmull-Rom)"""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n // (len(pts) - 1)):
            u = k / (n // (len(pts) - 1))
            out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(np.array(pts[-1], float)); return np.array(out)
def along(dense, q):
    q = cl(q); f = q * (len(dense) - 1); i = min(int(f), len(dense) - 2); u = f - i
    return dense[i] * (1 - u) + dense[i + 1] * u

# ---------------- elements ----------------
_MEDC = {}
def medallion_img(name, r, rim, dim=0.0):
    key = (name, r, rim, round(dim, 2))
    if key in _MEDC: return _MEDC[key]
    R = int(r * SS); size = R * 2 + int(40 * SS)
    face = Image.open(os.path.join(MED, name + '.png')).convert('RGB').resize((2 * R, 2 * R), Image.LANCZOS)
    if dim > 0:
        a = np.asarray(face).astype(np.float32); g = a.mean(-1, keepdims=True)
        a = (a * (1 - dim) + g * dim) * (1 - 0.6 * dim); face = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); c = size // 2
    sh = Image.new('RGBA', (size, size), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - R, c - R + 6 * SS, c + R, c + R + 6 * SS), fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * SS)))
    mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    im.paste(face, (c - R, c - R), mask)
    d = ImageDraw.Draw(im); rw = int(4.5 * SS)
    rimc = tuple(int(v * (1 - 0.65 * dim)) for v in rim)
    d.ellipse((c - R, c - R, c + R, c + R), outline=rimc + (255,), width=rw)
    d.ellipse((c - R + rw, c - R + rw, c + R - rw, c + R - rw), outline=(0, 0, 0, 120), width=max(1, SS))
    _MEDC[key] = im; return im

def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))

class Scene:
    def __init__(self, cam, dur):
        self.cam = Cam(cam); self.dur = dur
        self.armies = []; self.meds = []; self.pins = []; self.battles = []; self.scars = []; self.date = None; self.regions = []
    # --- spec helpers ---
    def army(self, pts, t0, t1, col, n=9, fade_in=0.4, counter=None, thin_to=None, fade=True, roll_t=None, hold_tag=None):
        """roll_t: time the spoken number lands -> big counter rolls centre screen, then flies to the army as its tag"""
        self.armies.append(dict(d=path_pts(pts), t0=t0, t1=t1, col=col, n=n, fi=fade_in, counter=counter, thin=thin_to, fade=fade, roll=roll_t, hold=hold_tag))
    def medallion(self, name, label, keys, rim_keys, dim_keys=((0, 0),), r=44, t_in=0.0):
        """keys: [(t, lon, lat)] ; rim_keys: [(t, colour)] ; dim_keys [(t, 0..1)]"""
        self.meds.append(dict(name=name, label=label, keys=keys, rim=rim_keys, dim=dim_keys, r=r, t_in=t_in))
    def pin(self, lon, lat, label, t_on, col=GOLD): self.pins.append((lon, lat, label, t_on, col))
    def battle(self, lon, lat, t0, t1, rad_km=40, big=False): self.battles.append(dict(lon=lon, lat=lat, t0=t0, t1=t1, rad=rad_km, big=big))
    def scar(self, lon, lat, t_on): self.scars.append((lon, lat, t_on))
    def ticker(self, text, t_on): self.date = (text, t_on)
    def region(self, lon, lat, text, size=30): self.regions.append((lon, lat, text, size))

    # --- frame ---
    def frame(self, t):
        cam = self.cam.at(t)
        fr = render_base(cam).astype(np.float32)
        gw, gh = W * SS, H * SS
        ground = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); gd = ImageDraw.Draw(ground)
        glow = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); gg = ImageDraw.Draw(glow)
        def P(lon, lat): x, y = S(cam, lon, lat); return x * SS, y * SS
        # region names (faint engraved)
        for lon, lat, txt, sz in self.regions:
            f = font('Cinzel-VF.ttf', sz * SS * cam[2] / 0.55 if False else sz * SS, 600)
            x, y = P(lon, lat); sp = ' '.join(txt)
            gd.text((x, y), sp, font=f, fill=(225, 205, 160, 60), anchor='mm')
        # scars (persistent red pulses)
        for lon, lat, ton in self.scars:
            if t < ton: continue
            a = eout((t - ton) / 0.6); x, y = P(lon, lat)
            for ph in (0, .5):
                k = ((t - ton) * 0.6 + ph) % 1; rr = (10 + 60 * k) * SS
                gd.ellipse((x - rr, y - rr, x + rr, y + rr), outline=RED + (int(170 * (1 - k) * a),), width=2 * SS)
            gg.ellipse((x - 34 * SS, y - 34 * SS, x + 34 * SS, y + 34 * SS), fill=RED + (int(150 * a),))
            gd.ellipse((x - 7 * SS, y - 7 * SS, x + 7 * SS, y + 7 * SS), fill=RED + (int(255 * a),))
        # armies
        for A in self.armies:
            if t < A['t0'] - A['fi']: continue
            q = ease((t - A['t0']) / (A['t1'] - A['t0'])); a = cl((t - A['t0'] + A['fi']) / A['fi'])
            dense = A['d']; n = A['n']
            if A['thin'] and q > 0.5: n = int(lerp(A['n'], A['thin'], ease((q - 0.5) / 0.5)))
            # trail line
            m = max(2, int(len(dense) * q)); tr = [P(*p) for p in dense[:m]]
            if len(tr) > 1:
                gg.line(tr, fill=A['col'] + (int(140 * a),), width=16 * SS)
                gd.line(tr, fill=A['col'] + (int(200 * a),), width=3 * SS)
            head = along(dense, q); hx, hy = P(*head)
            # direction
            nx, ny = P(*along(dense, min(1, q + 0.01))); px_, py_ = P(*along(dense, max(0, q - 0.01)))
            ang = math.atan2(ny - py_, nx - px_) if (nx, ny) != (px_, py_) else 0
            spacing = 20 * SS
            for i in range(n):
                # markers trail behind the head along the path, in 3 lanes
                back = i // 3; lane = i % 3 - 1
                qq = max(0.0, q - back * 0.03)
                cx_, cy_ = P(*along(dense, qq))
                ox, oy = -math.sin(ang) * lane * 20 * SS, math.cos(ang) * lane * 20 * SS
                x, y = cx_ + ox, cy_ + oy
                w2, h2 = 13 * SS, 8 * SS
                ca, sa = math.cos(ang), math.sin(ang)
                box = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in ((-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2))]
                gg.ellipse((x - 16 * SS, y - 16 * SS, x + 16 * SS, y + 16 * SS), fill=A['col'] + (int(120 * a),))
                gd.polygon(box, fill=A['col'] + (int(245 * a),), outline=(10, 10, 14, int(240 * a)))
                gd.line([box[0], box[1]], fill=(255, 255, 255, int(150 * a)), width=SS)
            ca_ = a * (1 - cl((t - A['t1'] - 0.6) / 0.5)) if A.get('fade', True) else a
            if A['roll'] is not None:
                A['_head'] = (hx / SS, hy / SS)
                ca_ = 1.0 if t >= A['roll'] + ROLL_LAND else 0.0
                if A.get('hold') and t > A['hold']: ca_ = ca_ * (1 - cl((t - A['hold']) / 0.5))
            if A['counter'] and q > 0.05 and ca_ > 0:
                a = ca_
                txt = A['counter']; f = font('Montserrat-VF.ttf', 22 * SS, 800)
                tw = f.getlength(txt); bx, by = hx + 26 * SS, hy - 46 * SS
                if bx + tw + 40 * SS > W * SS: bx = hx - 26 * SS - tw - 20 * SS
                gd.rounded_rectangle((bx, by, bx + tw + 20 * SS, by + 34 * SS), 4 * SS, fill=INK + (int(210 * a),), outline=A['col'] + (int(220 * a),), width=SS)
                gd.text((bx + 10 * SS, by + 17 * SS), txt, font=f, fill=A['col'] + (int(255 * a),), anchor='lm')
        # battles: ground glow + shockwave
        rs = np.random.RandomState(int(t * FPS) + 11)
        flashes = []
        for B in self.battles:
            if not (B['t0'] <= t <= B['t1'] + 3): continue
            x, y = P(B['lon'], B['lat']); u = (t - B['t0']) / (B['t1'] - B['t0'])
            live = B['t0'] <= t <= B['t1']
            rpx = B['rad'] / 111 * PPD * cam[2] * SS
            if live:
                gg.ellipse((x - rpx, y - rpx * .7, x + rpx, y + rpx * .7), fill=(255, 120, 40, int(45 + 25 * math.sin(t * 9))))
                for k in (0, 0.5):
                    ph = ((t - B['t0']) * 0.8 + k) % 1; rr = rpx * (0.6 + 2.2 * ph)
                    gd.ellipse((x - rr, y - rr * .7, x + rr, y + rr * .7), outline=(255, 210, 150, int(120 * (1 - ph))), width=2 * SS)
                nfl = 10 if B['big'] else 5
                for _ in range(nfl):
                    if rs.rand() < 0.55:
                        a_ = rs.rand() * 6.283; d_ = rs.rand() ** .7 * rpx
                        flashes.append((x + math.cos(a_) * d_, y + math.sin(a_) * d_ * .7, 4 + rs.rand() * (12 if B['big'] else 8)))
        for fx, fy, fr_ in flashes:
            gg.ellipse((fx - fr_ * 4 * SS, fy - fr_ * 4 * SS, fx + fr_ * 4 * SS, fy + fr_ * 4 * SS), fill=(255, 200, 120, 230))
            gd.ellipse((fx - fr_ * SS, fy - fr_ * SS, fx + fr_ * SS, fy + fr_ * SS), fill=(255, 250, 235, 255))
        # pins
        for lon, lat, lab, ton, col in self.pins:
            if t < ton: continue
            a = eout((t - ton) / 0.35); x, y = P(lon, lat)
            k = ((t - ton) * 0.9) % 1; rr = (8 + 40 * k) * SS
            gd.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(200 * (1 - k) * a),), width=2 * SS)
            gg.ellipse((x - 20 * SS, y - 20 * SS, x + 20 * SS, y + 20 * SS), fill=col + (int(220 * a),))
            gd.ellipse((x - 7 * SS, y - 7 * SS, x + 7 * SS, y + 7 * SS), fill=(255, 255, 255, int(255 * a)), outline=col + (int(255 * a),), width=2 * SS)
        # composite ground layers onto base, then tilt the whole ground
        glow = glow.filter(ImageFilter.GaussianBlur(12 * SS)).resize((W, H), Image.BILINEAR)
        ground = ground.resize((W, H), Image.LANCZOS)
        G = np.asarray(glow).astype(np.float32); fr = fr + G[..., :3] * (G[..., 3:] / 255) * 0.85
        O = np.asarray(ground).astype(np.float32); A_ = O[..., 3:] / 255; fr = fr * (1 - A_) + O[..., :3] * A_
        # smoke (soft, drifting) on the ground
        fr = self.smoke(fr, t, cam)
        fr = cv2.warpPerspective(np.clip(fr, 0, 255).astype(np.uint8), _PM, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        # atmosphere: horizon haze + vignette + warm grade
        hz = np.clip(1 - np.arange(H) / (H * 0.42), 0, 1)[:, None, None] ** 2
        fr = fr * (1 - 0.5 * hz) + np.array([18, 30, 52]) * 0.5 * hz
        fr = fr * VIG
        DKM = 0.0
        for A in self.armies:
            if A['roll'] is None: continue
            u = t - A['roll']
            if -0.3 <= u <= ROLL_LAND + 0.4: DKM = max(DKM, 0.5 * min(cl((u + 0.3) / 0.3), cl((ROLL_LAND + 0.4 - u) / 0.5)))
        if DKM > 0: fr = fr * (1 - DKM)
        # upright layer: medallions, labels, date ticker (projected through tilt)
        up = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); ud = ImageDraw.Draw(up)
        for lon, lat, lab, ton, col in self.pins:
            if t < ton + 0.1: continue
            u2 = eout((t - ton - 0.1) / 0.4); x, y = tilt_pt(*S(cam, lon, lat)); x *= SS; y *= SS
            f = font('Montserrat-VF.ttf', 26 * SS, 650); txt = lab.upper(); tw = f.getlength(txt)
            bx, by = x - tw / 2 - 16 * SS, y + 26 * SS
            ud.rounded_rectangle((bx, by, bx + tw + 32 * SS, by + 42 * SS), 4 * SS, fill=INK + (int(215 * u2),), outline=col + (int(230 * u2),), width=SS)
            ud.text((x, by + 21 * SS), txt, font=f, fill=(245, 236, 215, int(255 * u2)), anchor='mm')
        for M in self.meds:
            if t < M['t_in']: continue
            a = eout((t - M['t_in']) / 0.45)
            ks = M['keys']
            if t <= ks[0][0]: lon, lat = ks[0][1:]
            elif t >= ks[-1][0]: lon, lat = ks[-1][1:]
            else:
                for i in range(len(ks) - 1):
                    if ks[i][0] <= t <= ks[i + 1][0]:
                        u = ease((t - ks[i][0]) / (ks[i + 1][0] - ks[i][0])); lon = lerp(ks[i][1], ks[i + 1][1], u); lat = lerp(ks[i][2], ks[i + 1][2], u); break
            rim = M['rim'][0][1]; flash = 0
            for i, (tk, c) in enumerate(M['rim']):
                if t >= tk:
                    prev = M['rim'][i - 1][1] if i else c; u = ease((t - tk) / 0.35); rim = mix(prev, c, u)
                    if i and t - tk < 0.6: flash = 1 - (t - tk) / 0.6
            dim = 0
            for tk, v in M['dim']:
                if t >= tk: dim = v
            dk = [d for d in M['dim'] if d[0] <= t]
            if len(dk) >= 2: dim = lerp(dk[-2][1], dk[-1][1], ease((t - dk[-1][0]) / 0.6))
            r = M['r'] * (0.6 + 0.4 * a) * (1 - 0.15 * dim)
            im = medallion_img(M['name'], int(r), rim, round(dim * 20) / 20)
            x, y = tilt_pt(*S(cam, lon, lat)); x *= SS; y *= SS; y -= (r + 16) * SS   # floats above its ground point
            if a < 1: im = Image.fromarray((np.asarray(im) * np.array([1, 1, 1, a])).astype(np.uint8))
            up.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
            # stem to ground
            ud.line((x, y + r * SS, x, y + (r + 14) * SS), fill=rim + (int(200 * a),), width=2 * SS)
            ud.ellipse((x - 4 * SS, y + (r + 12) * SS, x + 4 * SS, y + (r + 20) * SS), fill=rim + (int(230 * a),))
            if flash > 0:
                rr = (r + 6 + 40 * (1 - flash)) * SS
                ud.ellipse((x - rr, y - rr, x + rr, y + rr), outline=rim + (int(255 * flash),), width=4 * SS)
            # name plate
            f = font('Montserrat-VF.ttf', 17 * SS, 700); txt = M['label'].upper(); tw = f.getlength(txt)
            by = y + (r - 6) * SS
            ud.rounded_rectangle((x - tw / 2 - 9 * SS, by, x + tw / 2 + 9 * SS, by + 26 * SS), 3 * SS, fill=INK + (int(230 * a),), outline=rim + (int(255 * a),), width=SS)
            ud.text((x, by + 13 * SS), txt, font=f, fill=(245, 236, 215, int(255 * a)), anchor='mm')
        if self.date:
            txt, ton = self.date
            if t >= ton:
                n = int(len(txt) * cl((t - ton) / 0.6)); f = font('SpecialElite-Regular.ttf', 40 * SS)
                ud.text((70 * SS, 64 * SS), txt[:n], font=f, fill=(240, 228, 200, 255), anchor='lm')
                ud.line((70 * SS, 92 * SS, (70 + 60 * eout((t - ton) / 0.8)) * SS, 92 * SS), fill=RED + (255,), width=3 * SS)
        up = up.resize((W, H), Image.LANCZOS)
        if DKM > 0:
            U0 = np.asarray(up).astype(np.float32); U0[..., :3] *= (1 - DKM * 1.2); up = Image.fromarray(np.clip(U0, 0, 255).astype(np.uint8))
        cu = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); cd = ImageDraw.Draw(cu)
        for A in self.armies:
            if A['roll'] is None or not A['counter']: continue
            u = t - A['roll']
            if not (-0.05 <= u <= ROLL_LAND + 0.05): continue
            m = re.match(r'(\D*)([\d,]+)(.*)', A['counter']); pre, num, post = m.group(1), m.group(2), m.group(3)
            val = int(num.replace(',', ''))
            k = eout(u / 0.95); cur = int(round(val * k)); ns = f'{cur:,}'
            fly = cl((u - (ROLL_LAND - 0.55)) / 0.55); fe = ease(fly)
            hx, hy = A.get('_head', (W / 2, H / 2))
            x = lerp(W / 2, hx + 26 + 120, fe) * SS; y = lerp(H * 0.46, hy - 30, fe) * SS
            size = lerp(150, 22, fe)
            f1 = font('Montserrat-VF.ttf', size * SS, 900)
            cd.text((x + 4 * SS, y + 6 * SS), ns, font=f1, fill=(0, 0, 0, 150), anchor='mm')
            cd.text((x, y), ns, font=f1, fill=(255, 230, 0, 255), anchor='mm')
            if fe < 0.6:
                f2 = font('Montserrat-VF.ttf', 34 * SS, 700); al = int(255 * (1 - fe / 0.6) * cl(u / 0.4))
                if post.strip(): cd.text((x, y + 110 * SS * (1 - fe)), post.strip().upper(), font=f2, fill=(245, 236, 215, al), anchor='mm')
                if pre.strip(): cd.text((x, y - 110 * SS * (1 - fe)), pre.strip().upper(), font=f2, fill=(245, 236, 215, al), anchor='mm')
        cu = cu.resize((W, H), Image.LANCZOS); up.alpha_composite(cu)
        U = np.asarray(up).astype(np.float32); A_ = U[..., 3:] / 255; fr = fr * (1 - A_) + U[..., :3] * A_
        return np.clip(fr, 0, 255).astype(np.uint8)

    _SM = None
    def smoke(self, fr, t, cam):
        if not self.battles: return fr
        if Scene._SM is None:
            rs = np.random.RandomState(5); sprites = []
            for k in range(4):
                n = np.zeros((256, 256), np.float32)
                for o, sz in enumerate([4, 8, 16, 32]):
                    n += cv2.resize(rs.rand(sz, sz).astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC) / (o + 1)
                yy, xx = np.mgrid[0:256, 0:256]; rr = np.hypot(xx - 128, yy - 128) / 128
                m = np.clip((n - n.mean()) / n.std() * .45 + .5, 0, 1) * np.clip(1 - rr, 0, 1) ** 1.3
                sprites.append(cv2.GaussianBlur(m, (0, 0), 6))
            Scene._SM = sprites
        acc = np.zeros((H, W), np.float32)
        for B in self.battles:
            if not (B['t0'] <= t <= B['t1'] + 4): continue
            x0, y0 = S(cam, B['lon'], B['lat']); rpx = B['rad'] / 111 * PPD * cam[2]
            nP = 16 if B['big'] else 8
            for k in range(nP):
                born = B['t0'] + k * (B['t1'] - B['t0']) / nP
                if t < born: continue
                age = t - born; life = 5.0
                if age > life: continue
                rs = np.random.RandomState(k * 7 + 3)
                px = x0 + (rs.rand() - .5) * rpx * 1.4 + age * rpx * 0.45; py = y0 + (rs.rand() - .5) * rpx * 0.8 - age * rpx * 0.08
                sz = int(rpx * (0.8 + age * 0.55) * (1.6 if B['big'] else 1.1)); sz = max(8, sz)
                al = min(1, age / 0.5) * (1 - age / life) ** 0.7 * 0.85
                spr = cv2.resize(Scene._SM[k % 4], (sz * 2, sz * 2))
                xa, ya = int(px - sz), int(py - sz); xb, yb = xa + 2 * sz, ya + 2 * sz
                sx0, sy0 = max(0, -xa), max(0, -ya); xa2, ya2 = max(0, xa), max(0, ya); xb2, yb2 = min(W, xb), min(H, yb)
                if xb2 <= xa2 or yb2 <= ya2: continue
                acc[ya2:yb2, xa2:xb2] = np.maximum(acc[ya2:yb2, xa2:xb2], spr[sy0:sy0 + yb2 - ya2, sx0:sx0 + xb2 - xa2] * al)
        acc = acc[..., None]
        return fr * (1 - acc) + np.array([168, 162, 152]) * acc

yy_, xx_ = np.mgrid[0:H, 0:W]
VIG = (1 - 0.62 * np.clip(np.hypot((xx_ - W / 2) / W, (yy_ - H / 2) / H) * 1.6, 0, 1) ** 1.8)[..., None] * np.array([1.03, 1.0, 0.95])

def render(scene, out, t_from=0, t_to=None, every=1):
    t_to = scene.dur if t_to is None else t_to
    p = subprocess_pipe(out)
    n = int((t_to - t_from) * FPS)
    for i in range(0, n, every):
        p.stdin.write(scene.frame(t_from + i / FPS).tobytes())
    p.stdin.close(); p.wait()

def subprocess_pipe(out):
    import subprocess
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=__import__('subprocess').PIPE)
