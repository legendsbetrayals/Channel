"""Cached maps for Video 50 (borders of the Cold War years, simplified): Europe, the Atlantic, Asia, Japan, England and New Mexico. The whole region is drawn
once on a big canvas; every frame only warps it with an eased, tilted camera and draws the live layer on top: pins, labels, arrows, dotted routes."""
import sys, json, math, os, pickle, cv2, numpy as np
sys.path.insert(0, '/home/claude/le2')
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
import cutext as CT
G = '/home/claude/geo/'
C = dict(red=(235, 40, 45), cyan=(90, 215, 255), yellow=(255, 214, 10), white=(246, 247, 250), grey=(150, 158, 170), orange=(255, 140, 30))
USSR = 'RUS UKR BLR EST LVA LTU MDA GEO ARM AZE KAZ UZB TKM KGZ TJK'.split(); CSR = ['CZE', 'SVK']; YUG = 'SVN HRV BIH SRB MNE MKD KOS'.split()
IGB = [(10.95, 54.6), (10.9, 53.95), (10.6, 53.4), (11.5, 53.05), (10.9, 52.85), (11.0, 52.2), (10.6, 51.75), (10.2, 51.4), (9.95, 50.85), (10.1, 50.5), (10.8, 50.35), (11.4, 50.5), (11.9, 50.35), (12.1, 50.3), (12.5, 50.2)]      # inner German border, approximate
_g = None
E33 = [(14.0, 54.2), (17.9, 55.1), (18.1, 54.83), (17.95, 54.35), (17.3, 54.0), (17.4, 53.55), (16.8, 53.2), (15.95, 52.95), (15.75, 52.45), (15.95, 52.1), (16.3, 51.85), (16.8, 51.65), (17.5, 51.6), (18.1, 51.25), (18.4, 50.95), (18.9, 50.6), (18.75, 50.2), (18.3, 49.85), (14, 49.8)]      # Pomerania and Silesia, east border of 1933, approximate
P33 = [(19.2, 54.6), (18.9, 53.95), (19.1, 53.65), (19.7, 53.35), (20.7, 53.2), (21.6, 53.45), (22.4, 53.75), (22.85, 54.4), (22.9, 55.4), (19.2, 55.4)]      # East Prussia, approximate
def germany33(d, de, rus, Polygon):
    """one Germany with its borders of 1933"""
    from shapely.ops import unary_union
    pol = d['POL']; e, p = Polygon(E33).buffer(0), Polygon(P33).buffer(0); got = pol.intersection(unary_union([e, p])); d = dict(d); d.pop('FRG'); d.pop('GDR')
    d['DE33'] = unary_union([g.buffer(.02) for g in (de, got, rus.intersection(p))]).buffer(-.02); d['POL'] = pol.difference(got); d['USSR'] = d['USSR'].difference(p); return d
def geo(year=1962):
    """countries as they were in 1962 (or 1933): {code: [rings]}"""
    global _g
    _g = _g or {}
    if year in _g: return _g[year]
    pk = G + f'geo{year}b.pkl'
    if os.path.exists(pk): _g[year] = pickle.load(open(pk, 'rb')); return _g[year]
    from shapely.geometry import shape, Polygon
    from shapely.ops import unary_union
    raw = {}
    for f in json.load(open(G + 'ne_50m_admin_0_countries.geojson'))['features']: p = f['properties']; raw.setdefault(p.get('ADM0_A3') or p.get('adm0_a3'), []).append(shape(f['geometry']).buffer(0))
    raw = {k: unary_union(v) for k, v in raw.items()}; raw0 = dict(raw); j = lambda ks: unary_union([raw.pop(k).buffer(.012) for k in ks if k in raw]).buffer(-.012); d = {'USSR': j(USSR), 'CSR': j(CSR), 'YUG': j(YUG)}
    de = raw.pop('DEU'); east = Polygon(IGB + [(16, 50), (16, 55), (10.95, 55)]).buffer(0); d['GDR'] = de.intersection(east); d['FRG'] = de.difference(east); d.update(raw)
    can = d['CAN']; nf = can.intersection(unary_union([Polygon([(-59.6, 47.4), (-57.3, 51.0), (-55.9, 52.0), (-52, 52), (-52, 46), (-59.6, 46.9)]), Polygon([(-57.1, 51.35), (-57.1, 52), (-63.8, 52), (-66.4, 52.6), (-67.2, 53.6), (-66.7, 54.8), (-64.7, 54.9), (-63.9, 56), (-64.6, 60.4), (-60, 61), (-52, 53), (-55.6, 51.7)])])); d['NFL'], d['CAN'] = nf, can.difference(nf)      # Newfoundland joined Canada in 1949
    if year == 1933: d = germany33(d, de, raw0['RUS'], Polygon)
    def rings(s): return [np.array(p.exterior.coords, np.float64) for p in (s.geoms if hasattr(s, 'geoms') else [s]) if getattr(p, 'area', 0) > .004]
    _g[year] = {k: rings(v) for k, v in d.items()}; pickle.dump(_g[year], open(pk, 'wb')); return _g[year]
def tex(h, w):
    """quiet paper-like land texture (no real height data in this workspace, so no invented mountains)"""
    r = np.random.RandomState(4); o = np.zeros((h, w), np.float32)
    for k, a in ((160, .5), (48, .3), (14, .2)): o += a * cv2.resize(r.rand(h // k + 2, w // k + 2).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return .80 + .40 * o
class Base:
    """static canvas for a lon/lat box; terr = {code: (colour, fill)}; each territory is its own additive layer so it can fade in"""
    def __init__(s, lon0, lon1, lat0, lat1, cw=3600, terr=(), lines=(), year=1962):
        s.k = math.cos(math.radians((lat0 + lat1) / 2)); s.lon0, s.lat1 = lon0, lat1; s.sc = cw / ((lon1 - lon0) * s.k); s.w, s.h = cw, int((lat1 - lat0) * s.sc)
        if not year: s.ancient(terr); return
        land = np.zeros((s.h, s.w), np.uint8); bord = np.zeros((s.h, s.w), np.uint8); s.m = {}
        for k, rs in geo(year).items():
            ps = [np.round(s.px(r) * 8).astype(np.int32) for r in rs if s.near(r)]
            if not ps: continue
            cv2.fillPoly(land, ps, 255, cv2.LINE_AA, 3); cv2.polylines(bord, ps, True, 255, 2, cv2.LINE_AA, 3)
            if k in terr: m = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(m, ps, 255, cv2.LINE_AA, 3); s.m[k] = m
        yy = np.linspace(0, 1, s.h, dtype=np.float32)[:, None, None]; sea = np.array([46, 28, 13], np.float32) * (1 - yy) + np.array([62, 39, 18], np.float32) * yy; gr = np.zeros((s.h, s.w), np.uint8); st = 5 if lon1 - lon0 < 60 else 10
        for v in range(int(lon0 // st) * st, int(lon1) + st, st): x = int((v - lon0) * s.k * s.sc); cv2.line(gr, (x, 0), (x, s.h), 255, 1)
        for v in range(int(lat0 // st) * st, int(lat1) + st, st): y = int((lat1 - v) * s.sc); cv2.line(gr, (0, y), (s.w, y), 255, 1)
        a = land[..., None].astype(np.float32) / 255; img = sea * (1 - a) + np.array([88, 82, 78], np.float32) * tex(s.h, s.w)[..., None] * a
        coast = cv2.GaussianBlur(cv2.resize(land, (s.w // 4, s.h // 4)), (0, 0), 5); coast = cv2.resize(coast, (s.w, s.h)).astype(np.float32)[..., None] / 255 * (1 - a); img += coast * np.array([72, 50, 24], np.float32)
        img += gr[..., None] * np.array([.10, .085, .06], np.float32); b = bord[..., None].astype(np.float32) / 255; img = img * (1 - b * .75) + np.array([210, 205, 196], np.float32) * b * .55; s.img = np.clip(img, 0, 255).astype(np.uint8); s.lay = {}
        for q, c, wd in lines: cv2.polylines(s.img, [np.round(s.px(q) * 8).astype(np.int32)], False, c, wd, cv2.LINE_AA, 3)
        for k, (col, fill) in dict(terr).items():
            if k not in s.m: continue
            m = s.m[k]; e = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); q = cv2.resize(m, (s.w // 4, s.h // 4), interpolation=3)
            inn = cv2.resize(np.clip(q.astype(np.float32) - cv2.GaussianBlur(q, (0, 0), 9).astype(np.float32), 0, 255) * (q > 100), (s.w, s.h)) / 255; c = np.array(C[col][::-1], np.float32); f = np.clip(m.astype(np.float32) / 255 * fill + inn * .9, 0, .85) + e.astype(np.float32) / 255 * .9
            s.lay[k] = (np.clip(f, 0, 1)[..., None] * c).astype(np.uint8)
    def ancient(s, terr):
        """coast, rivers and mountains only: no modern borders. Regions are approximate (AREA)"""
        land = np.zeros((s.h, s.w), np.uint8); s.m = {}; s.lay = {}
        for rs in geo(1962).values():
            ps = [np.round(s.px(r) * 8).astype(np.int32) for r in rs if s.near(r)]
            if ps: cv2.fillPoly(land, ps, 255, cv2.LINE_AA, 3); cv2.polylines(land, ps, True, 255, 3, cv2.LINE_AA, 3)
        k = s.sc * .028; q = cv2.GaussianBlur(land, (0, 0), k) if k > 3 else land; land = cv2.GaussianBlur(((q > 127) * 255).astype(np.uint8), (0, 0), 1.2)      # soft natural coast on the close maps
        yy = np.linspace(0, 1, s.h, dtype=np.float32)[:, None, None]; sea = np.array([44, 31, 20], np.float32) * (1 - yy) + np.array([58, 42, 26], np.float32) * yy; a = land[..., None].astype(np.float32) / 255; img = sea * (1 - a) + np.array([66, 80, 92], np.float32) * tex(s.h, s.w)[..., None] * a
        sm = lambda k, q=8: cv2.resize(cv2.GaussianBlur(cv2.resize(land, (s.w // q, s.h // q)), (0, 0), k), (s.w, s.h)).astype(np.float32)[..., None] / 255
        img += sm(5) * (1 - a) * np.array([66, 52, 30], np.float32); img *= 1 - .35 * a * (1 - np.clip(sm(4) * 1.6 - .6, 0, 1)); e = cv2.morphologyEx(land, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))[..., None].astype(np.float32) / 255; img = img * (1 - e * .8) + np.array([176, 196, 210], np.float32) * e * .8
        for f in json.load(open(G + 'ne_50m_rivers_lake_centerlines.geojson'))['features']:
            g = f['geometry']
            for l in ([] if not g else [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
                l = np.array(l, float)[:, :2]
                if s.near(l) and len(l) > 1: cv2.polylines(img, [np.round(s.px(l) * 8).astype(np.int32)], False, (104, 84, 58), 4, cv2.LINE_AA, 3)
        r = np.random.RandomState(5); from shapely.geometry import shape, Point
        for f in json.load(open(G + 'ne_50m_geography_regions_polys.geojson'))['features']:
            p = f['properties']; nm = (p.get('NAME') or p.get('name') or '').upper()
            if nm not in ('ALPS', 'APPENNINI', 'BALKAN MTS.', 'BALKAN MOUNTAINS', 'PINDUS MTS.', 'CARPATHIAN MOUNTAINS', 'PYRENEES', 'TAURUS MTS.', 'DINARIC ALPS'): continue
            g = shape(f['geometry']); x0, y0, x1, y1 = g.bounds; al = nm == 'ALPS'; st = (.42 if al else .34) * (1.6 if s.sc < 90 else 1); pts = [(x + r.uniform(-.3, .3) * st, y + r.uniform(-.3, .3) * st * .7) for y in np.arange(y1, y0, -st * .62) for x in np.arange(x0, x1, st)]
            for x, y in pts:
                if not g.contains(Point(x, y)): continue
                X, Y_ = s.px((x, y))[0]; h = s.sc * st * (.42 if al else .26) * r.uniform(.75, 1.25); w = h * .62; k = r.uniform(.85, 1.1)
                if s.sc > 900 or not (0 < X < s.w and 0 < Y_ < s.h): continue
                q = lambda *v: np.round(np.array(v) * 8).astype(np.int32); cv2.fillPoly(img, [q((X - w, Y_), (X, Y_ - h), (X + w, Y_))], tuple(float(v * k) for v in (74, 86, 96)), cv2.LINE_AA, 3); cv2.fillPoly(img, [q((X, Y_ - h), (X + w, Y_), (X + w * .1, Y_))], tuple(float(v * k) for v in (46, 54, 62)), cv2.LINE_AA, 3)
                if al: cv2.fillPoly(img, [q((X - w * .42, Y_ - h * .58), (X, Y_ - h), (X + w * .42, Y_ - h * .58), (X + w * .1, Y_ - h * .68), (X - w * .12, Y_ - h * .52))], (226, 232, 236), cv2.LINE_AA, 3)
        s.img = np.clip(img, 0, 255).astype(np.uint8)
        for k, (col, fill) in dict(terr).items():
            m = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(m, [np.round(s.px(AREA[k] if k == 'SIC' else bez(AREA[k] + AREA[k][:1], 200)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); m = cv2.min(cv2.GaussianBlur(m, (0, 0), 9), land); s.lay[k] = ((m.astype(np.float32) / 255 * fill)[..., None] * np.array(C[col][::-1], np.float32)).astype(np.uint8)
    def near(s, r): x = (r[:, 0] - s.lon0) * s.k * s.sc; y = (s.lat1 - r[:, 1]) * s.sc; return x.max() > -50 and x.min() < s.w + 50 and y.max() > -50 and y.min() < s.h + 50
    def px(s, r): r = np.asarray(r, np.float64).reshape(-1, 2); return np.stack([(r[:, 0] - s.lon0) * s.k * s.sc, (s.lat1 - r[:, 1]) * s.sc], 1)
AREA = {'WRE': [(-9.5, 43.5), (-2, 48.8), (1.5, 51.0), (4.5, 51.6), (7.5, 49.5), (8.5, 47.6), (11, 47.5), (13.5, 46.9), (15.5, 45.6), (17.3, 43.2), (19.0, 41.6), (19, 39), (17, 37), (12, 36), (5, 38), (-2, 36), (-9.5, 36)],
        'ERE': [(19.2, 42.0), (18.9, 44.0), (20.8, 44.7), (22.6, 44.1), (25, 43.7), (27.2, 44.1), (29.3, 45.1), (30, 43), (34, 42.3), (38, 41.4), (41.5, 41), (41, 37.5), (37, 36.4), (36, 34), (28, 34.4), (22, 35.5), (19.6, 39)], 'HUN': [(16.8, 48.0), (19, 49.2), (24, 50.2), (31, 50.6), (38, 50), (41.5, 48), (39, 46.8), (34, 45.6), (30.4, 45.7), (27.4, 44.7), (25, 44.1), (22.8, 44.6), (20.6, 45.1), (18.4, 45.6), (16.9, 46.7)],
        'THR': [(22.8, 43.6), (25, 43.8), (28.6, 43.8), (28.2, 42), (29, 41.2), (26.7, 40.5), (25, 40.9), (23.8, 40.8), (22.8, 42)], 'SIC': [(12.2, 38.3), (15.66, 38.32), (15.6, 38.2), (15.5, 38.05), (15.38, 37.6), (15.4, 36.5), (12.2, 37.2)], 'CIL': [(31.6, 36.4), (33, 37.2), (36.1, 37.5), (36.4, 36.3), (34, 36), (32.6, 35.9)], 'GAU': [(-1, 44), (-2, 48), (3, 50.5), (7.4, 48.6), (6.6, 45.6), (6.8, 43.5), (3, 43)], 'ITA': [(7, 44.2), (8, 45.8), (13.5, 46), (13, 43.8), (18.8, 40), (16, 37.8), (12, 41), (10, 43.5)]}   # approximate ancient regions
_B = {}
def base(key, **kw):
    if key not in _B:
        if len(_B) > 1: _B.pop(next(iter(_B)))
        _B[key] = Base(**kw)
    return _B[key]
NM = [(-109.05, 37), (-103.0, 37), (-103.04, 32), (-106.62, 32.0), (-106.53, 31.78), (-108.2, 31.78), (-108.2, 31.33), (-109.05, 31.33), (-109.05, 37)]        # New Mexico
RIO = [(-106.0, 38.4), (-105.75, 37.4), (-105.7, 36.4), (-106.07, 36.05), (-106.15, 35.8), (-106.3, 35.6), (-106.65, 35.1), (-106.85, 34.4), (-106.9, 33.8), (-107.2, 33.1), (-106.75, 32.3), (-106.5, 31.75), (-105.0, 30.6)]      # Rio Grande, simplified
BASES = {'huns': dict(lon0=-10, lon1=43, lat0=34, lat1=56, cw=5200, year=0, terr={'WRE': ('red', .30), 'ERE': ('yellow', .26), 'HUN': ('orange', .34)}), 'europe': dict(lon0=-14, lon1=26, lat0=36, lat1=59, cw=3800, year=0, terr={}), 'channel': dict(lon0=-8, lon1=10, lat0=46.5, lat1=55, cw=3600, year=0, terr={})}
def circle(ll, km, n=120):
    """points at one real distance around a place"""
    a = np.linspace(0, 2 * np.pi, n); r = km / 6371.; p0 = math.radians(ll[1]); p = np.arcsin(np.sin(p0) * np.cos(r) + np.cos(p0) * np.sin(r) * np.cos(a)); l = math.radians(ll[0]) + np.arctan2(np.sin(a) * np.sin(r) * np.cos(p0), np.cos(r) - np.sin(p0) * np.sin(p)); return np.degrees(np.stack([l, p], 1))
def bez(p, n=60):
    """smooth Catmull-Rom line through lon/lat points"""
    p = np.asarray(p, float)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []; m = max(6, n // (len(p) - 1))
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, m, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [p[-1:]])
def arc(a, b, bend=.22, n=60):
    a, b = np.array(a, float), np.array(b, float); d = b - a; s = np.linspace(0, 1, n)[:, None]; return a + d * s + np.array([-d[1], d[0]]) * bend * np.sin(np.pi * s)
def poly_arrow(P, wd, u):
    """tapered campaign arrow along screen points P, grown to u"""
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; end = L[-1] * u; hd = min(wd * 2.0, end * .6); s = np.linspace(0, max(1, end - hd), 40)
    x, y = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1]); tx, ty = np.gradient(x), np.gradient(y); n = np.hypot(tx, ty) + 1e-6; nx, ny = -ty / n, tx / n
    w = wd * (.28 + .42 * np.linspace(0, 1, 40)); tipx, tipy = np.interp(end, L, P[:, 0]), np.interp(end, L, P[:, 1]); hx, hy = nx[-1] * wd * 1.15, ny[-1] * wd * 1.15
    return np.round(np.vstack([np.stack([x + nx * w, y + ny * w], 1), [[x[-1] + hx, y[-1] + hy], [tipx, tipy], [x[-1] - hx, y[-1] - hy]], np.stack([x - nx * w, y - ny * w], 1)[::-1]]) * 8).astype(np.int32)
def shield(o, x, y, w, h, c, a=1.):
    """tall oval Roman shield, the counter for a Roman army"""
    p = (int(x), int(y)); e = (max(2, int(w / 2)), max(3, int(h / 2))); cv2.ellipse(o, (p[0] + 4, p[1] + 6), e, 0, 0, 360, (8, 8, 10), -1, cv2.LINE_AA); cv2.ellipse(o, p, e, 0, 0, 360, tuple(float(v) for v in c), -1, cv2.LINE_AA); cv2.ellipse(o, p, e, 0, 0, 360, (245, 245, 245), max(2, int(w * .07)), cv2.LINE_AA); cv2.line(o, (p[0], p[1] - e[1] + 5), (p[0], p[1] + e[1] - 5), (245, 245, 245), max(2, int(w * .07)), cv2.LINE_AA); cv2.circle(o, p, max(2, int(w * .17)), (245, 245, 245), -1, cv2.LINE_AA)
class Map50:
    """keys [(t, lon, lat, span_lon_deg, tilt)], terr {name: t_in}, pins, labels, arrows, blocks, route, texts. All times are seconds in the shot."""
    def __init__(s, dur, bname, keys, terr={}, pins=(), labels=(), arrows=(), blocks=(), dots=(), marks=(), kick=None, front=None, fn=None, ev=()):
        s.dur, s.b, s.keys, s.terr, s.pins, s.labels, s.arrows, s.blocks, s.dots, s.marks, s.kick, s.front, s.fn = dur, bname, keys, terr, pins, labels, arrows, blocks, dots, marks, kick, front, fn
        s.ev = [(0.0, 'map_in', 'whoosh_soft')] + [(t, 'region:' + k, 'neon_on') for k, t in terr.items() if t > .01] + [(p['t'], 'pin:' + p['name'], 'pin') for p in pins] + [(l['t'], 'label:' + l['text'], 'type_short') for l in labels]
        s.ev += [(a['t'], 'arrow', 'route', a.get('d', 1.2)) for a in arrows] + [(b['t'], 'block', 'thud') for b in blocks] + [(d['t'], 'route', 'route', d.get('d', 2.0)) for d in dots] + [(m['t'], 'mark:' + m['text'], m.get('sfx', 'hit')) for m in marks] + list(ev)
        if kick: s.ev.append((.15, 'map_kicker', 'type_short'))
        if front: s.ev.append((front['t'], 'front', 'neon_on'))
    def cam(s, t):
        k = s.keys
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]: u = ease((t - a[0]) / max(b[0] - a[0], 1e-6)); return lerp(a[1], b[1], u), lerp(a[2], b[2], u), math.exp(lerp(math.log(a[3]), math.log(b[3]), u)), lerp(a[4], b[4], u)
        return k[-1][1:]
    def hom(s, B, t):
        lon, lat, span, tilt = s.cam(t); span *= 1 - .025 * t / s.dur * (len(s.keys) < 2 or t > s.keys[-1][0]); z = W / (span * B.k * B.sc); q = math.sin(math.radians(tilt)); hw, hh = W / z / 2, H / z / 2
        hw, hh = min(hw, B.w / 2), min(hh, B.h / 2); cx, cy = B.px((lon, lat))[0]; top = 1 + .55 * q; cx = min(max(cx, hw * top), B.w - hw * top) if B.w > 2 * hw * top else B.w / 2; cy = min(max(cy, hh * (1 + .5 * q)), B.h - hh) if B.h > 2 * hh else B.h / 2
        src = np.float32([[cx - hw * top, cy - hh * (1 + .5 * q)], [cx + hw * top, cy - hh * (1 + .5 * q)], [cx + hw * (1 - .1 * q), cy + hh], [cx - hw * (1 - .1 * q), cy + hh]]); return cv2.getPerspectiveTransform(src, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    def frame(s, t):
        B = base(s.b, **BASES[s.b]); M = s.hom(B, t); out = cv2.warpPerspective(B.img, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(44, 27, 13)).astype(np.float32)
        for k, t0 in s.terr.items():
            u = eout(ramp(t, t0, .7)) if t0 > .01 else 1.
            if u > 0: l = cv2.warpPerspective(B.lay[k], M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32); p = u * (.92 + .08 * math.sin((t - t0) * 2.4)); a = l.max(2, keepdims=True) / 255 * p; out = out * (1 - a * .62) + l * p * .95
        def S(ll): p = B.px(ll); q = cv2.perspectiveTransform(p.reshape(-1, 1, 2).astype(np.float64), M.astype(np.float64)).reshape(-1, 2); return q
        s.S = S; g = np.zeros((H // 4, W // 4, 3), np.uint8); shp = []
        if s.front:
            u = eout(ramp(t, s.front['t'], s.front.get('d', 1.2)))
            if u > 0:
                q = S(np.asarray(s.front['pts'], float)); n = max(2, int(len(q) * u)); c = C[s.front.get('col', 'yellow')][::-1]; r = np.round(q[:n] * 8).astype(np.int32)
                cv2.polylines(g, [r // 4], False, c, 5, cv2.LINE_AA, 3); shp.append(lambda o, r=r, c=c: (cv2.polylines(o, [r], False, (10, 10, 12), 14, cv2.LINE_AA, 3), cv2.polylines(o, [r], False, c, 8, cv2.LINE_AA, 3)))
        for a in s.arrows:
            u = eout(ramp(t, a['t'], a.get('d', 1.2)))
            if u <= .02: continue
            if a.get('hover'): u *= .86 + .14 * math.sin((t - a['t']) * 5)
            gone = 1 - ramp(t, a['out'], .5) if 'out' in a else 1
            if gone <= 0: continue
            q = S(bez(a['pts'])); pg = poly_arrow(q, a.get('w', 26), u); c = C[a.get('col', 'red')][::-1]; cv2.fillPoly(g, [pg // 4], tuple(int(v * gone) for v in c), cv2.LINE_AA, 3)
            def draw(o, pg=pg, c=c, gone=gone):
                x0, y0 = np.maximum(pg.min(0) // 8 - 12, 0); x1, y1 = pg.max(0) // 8 + 12
                if x1 <= x0 or y1 <= y0 or x0 >= W or y0 >= H: return
                r = o[y0:y1, x0:x1]; m = np.zeros(r.shape[:2], np.uint8); e = m.copy(); sh = pg - np.array([x0, y0], np.int32) * 8; cv2.fillPoly(m, [sh], 255, cv2.LINE_AA, 3); cv2.polylines(e, [sh], True, 255, 5, cv2.LINE_AA, 3)
                m = m[..., None] / 255. * .92 * gone; e = e[..., None] / 255. * gone; r[:] = r * (1 - e) + np.array([12, 10, 12]) * e; gy = np.linspace(1.08, .82, r.shape[0])[:, None, None]; r[:] = r * (1 - m) + np.array(c, np.float32) * gy * m
            shp.append(draw)
        for d in s.dots:
            u = ramp(t, d['t'], d.get('d', 2.0))
            if u <= 0: continue
            q = S(arc(*d['pts'], d.get('bend', .2)) if d.get('arc') else bez(d['pts'], 120)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; e = ease(u) * L[-1]; c = C[d.get('col', 'yellow')][::-1]
            for v in np.arange(0, e, 22): x, y = np.interp(v, L, q[:, 0]), np.interp(v, L, q[:, 1]); shp.append(lambda o, x=x, y=y, c=c: cv2.circle(o, (int(x), int(y)), 5, c, -1, cv2.LINE_AA)); cv2.circle(g, (int(x) // 4, int(y) // 4), 2, c, -1)
            for j in range(d.get('n', 1)):                                                   # moving token(s): wagons of a train, or one glowing dot
                v = e - j * 30
                if v < 0: continue
                x, y = np.interp(v, L, q[:, 0]), np.interp(v, L, q[:, 1])
                if d.get('n', 1) > 1:
                    x2, y2 = np.interp(min(v + 8, L[-1]), L, q[:, 0]), np.interp(min(v + 8, L[-1]), L, q[:, 1]); an = math.degrees(math.atan2(y2 - y, x2 - x)) if v + 1 < L[-1] else 0
                    bx = cv2.boxPoints(((float(x), float(y)), (25., 15.), an)); shp.append(lambda o, bx=bx, c=c: (cv2.fillPoly(o, [np.round(bx * 8).astype(np.int32)], c, cv2.LINE_AA, 3), cv2.polylines(o, [np.round(bx * 8).astype(np.int32)], True, (12, 12, 14), 2, cv2.LINE_AA, 3)))
                else: shp.append(lambda o, x=x, y=y: (cv2.circle(o, (int(x), int(y)), 13, (255, 255, 255), -1, cv2.LINE_AA), cv2.circle(o, (int(x), int(y)), 13, (20, 20, 20), 2, cv2.LINE_AA)))
        if g.any(): out += cv2.resize(cv2.GaussianBlur(g, (0, 0), 6), (W, H)).astype(np.float32) * .85
        for f in shp: f(out)
        for b in s.blocks:                                                                  # unit counters that drop in
            u = ramp(t, b['t'], .3)
            if u <= 0: continue
            x, y = S(b['ll'])[0]; w, h = b.get('size', (54, 36)); c = C[b.get('col', 'red')][::-1]; k = 1.5 - .5 * eout(u); y -= (1 - eout(u)) * 60; x += b.get('jit', 0) * math.sin(t * 1.7 + b['t'] * 9); w, h = int(w * k / 2), int(h * k / 2); p0, p1 = (int(x) - w, int(y) - h), (int(x) + w, int(y) + h)
            shield(out, x, y, w * 2, h * 2, c)
        for p in s.pins:
            u = ramp(t, p['t'], .45)
            if u <= 0: continue
            x, y = S(p['ll'])[0]; c = C[p.get('col', 'yellow')][::-1]
            for j in (0, .5): ph = ((t - p['t']) * .7 + j) % 1; cv2.circle(out, (int(x), int(y)), int(14 + ph * 46), tuple(v * (1 - ph) + 40 * ph for v in c), 3, cv2.LINE_AA)
            r = max(1, int(13 * eback(u))); cv2.circle(out, (int(x), int(y)), r + 4, (12, 12, 14), -1, cv2.LINE_AA); cv2.circle(out, (int(x), int(y)), r, c, -1, cv2.LINE_AA)
        for l in s.labels:
            u = eout(ramp(t, l['t'], .35))
            if 'out' in l: u *= 1 - ramp(t, l['out'], .3)
            if u <= 0: continue
            x, y = S(l['ll'])[0]; dx, dy = l.get('off', (0, 0)); kd = l.get('kind', 'country')
            if kd != 'country': u *= ramp(min(x, W - x), 10, 90) * (40 < y + dy < H - 40)                             # a city off the frame has no label
            if u <= 0: continue
            if kd == 'country':
                im, pad, bs, adv = CT.word(l['text'], 'mono', l.get('size', 40), C[l.get('col', 'white')], 8); CT.over(out, im, x + dx - adv / 2 - pad, y + dy - bs + 14, u * .95)
            else:                                                                            # city: dark pill with a leader to the pin
                im, pad, bs, adv = CT.word(l['text'], 'mono', l.get('size', 44), CT.WH, 3); w, h = int(adv + 44), 68; X = int(x + dx - (w if dx < 0 else 0)); Yy = int(y + dy)
                X = min(max(X, 24), W - w - 24); cv2.line(out, (int(x), int(y)), (X if dx > 0 else X + w, Yy), (235, 235, 235), 3, cv2.LINE_AA); r = out[max(0, Yy - h // 2):Yy + h // 2, X:X + w]; r[:] = r * (1 - .8 * u) + np.array([16, 13, 12], np.float32) * .8 * u
                cv2.rectangle(out, (X, Yy - h // 2), (X + 8, Yy + h // 2), C[l.get('col', 'yellow')][::-1], -1); CT.over(out, im, X + 26 - pad, Yy - bs + 16, u)
        for m in s.marks:                                                                    # big question mark / word that lands on the map
            u = ramp(t, m['t'], .25)
            if u <= 0: continue
            x, y = S(m['ll'])[0]; im, pad, bs, adv = CT.word(m['text'], m.get('font', 'inter'), m.get('size', 190), C[m.get('col', 'yellow')]); k = (1.6 - .6 * eout(u)) * (1 + .04 * math.sin(t * 4)); im = cv2.resize(im, None, fx=k, fy=k) if abs(k - 1) > .004 else im; CT.over(out, im, x - im.shape[1] / 2, y - im.shape[0] / 2, min(1, u * 2))
        tw = CT.word('SIMPLIFIED MAP', 'mono', 24, CT.WH, 1)[3]; im, pad, bs, _ = CT.word('SIMPLIFIED MAP', 'mono', 24, (190, 196, 206), 1); CT.over(out, im, W - 40 - tw - pad, H - 32 - bs, .9)
        if s.fn: s.fn(out, t, S)
        if s.kick: CT.panel(out, (0, 0, (CT.kw(s.kick) + 150) / .75, 170), r=60, feather=50, a=.75); CT.kicker(out, s.kick, 60 + CT.kw(s.kick) / 2, 64, t, .15)
        return out
