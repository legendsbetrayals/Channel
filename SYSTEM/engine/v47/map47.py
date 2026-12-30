"""Cached historical maps (France 1429) for Video 47. The whole region is drawn once on a big canvas (land relief, borders,
coloured territories with glow); every frame only warps it with an eased, tilted camera and draws the live layer on top:
pins, labels, tapered campaign arrows, unit blocks, dotted routes. ~12x faster than le2/maps.py, and nothing jumps."""
import sys, json, math, os, pickle, cv2, numpy as np
sys.path.insert(0, '/home/claude/le2')
from core import W, H, FPS, ramp, eout, ease, eback, lerp, clamp
import cutext as CT
G = '/home/claude/geo/'
C = dict(red=(235, 40, 45), cyan=(90, 215, 255), yellow=(255, 214, 10), white=(246, 247, 250), grey=(150, 158, 170), orange=(255, 140, 30))
# France about 1429, hand-drawn from published historical maps: approximate, clipped to the real coast
KINGDOM = [(-6, 51.6), (3.35, 51.6), (4.0, 51.2), (3.9, 50.7), (3.4, 50.35), (4.1, 50.0), (4.85, 50.0), (5.0, 49.6), (5.3, 49.2), (5.55, 48.6), (5.75, 48.3), (5.9, 47.75), (5.4, 47.3), (5.1, 46.9), (4.85, 46.3), (4.8, 45.75), (5.7, 45.7), (6.0, 45.3), (6.8, 45.1), (7.0, 44.7), (6.2, 44.4), (5.6, 44.2), (4.75, 44.2), (4.65, 43.8), (4.6, 43.2), (3.05, 42.85), (2.0, 42.5), (.6, 42.7), (-.7, 42.9), (-1.75, 43.3), (-6, 43.4)]
ENGLISH = [[(-2.4, 50.3), (-1.55, 48.65), (-1.1, 48.45), (-.9, 47.9), (.2, 47.7), (.7, 47.95), (1.3, 48.1), (2.3, 48.2), (2.9, 48.3), (3.2, 48.6), (3.0, 49.1), (2.2, 49.35), (1.75, 49.6), (1.45, 50.1), (1.2, 50.4)], [(1.4, 50.7), (2.1, 50.75), (2.1, 51.2), (1.4, 51.2)], [(-1.8, 43.35), (-.9, 43.5), (-.2, 43.8), (-.1, 44.4), (0, 44.9), (-.4, 45.3), (-1.0, 45.5), (-2.2, 45.6), (-2.2, 43.4)]]
BURGUNDY = [(1.45, 50.1), (1.2, 50.4), (1.3, 51.3), (3.35, 51.6), (4.0, 51.2), (3.9, 50.7), (3.4, 50.35), (4.1, 50.0), (4.85, 50.0), (5.0, 49.6), (5.3, 49.2), (5.55, 48.6), (5.75, 48.3), (5.9, 47.75), (5.4, 47.3), (5.1, 46.9), (4.85, 46.3), (4.0, 46.2), (3.9, 46.8), (3.4, 47.4), (3.2, 47.9), (2.9, 48.3), (3.2, 48.6), (3.0, 49.1), (2.2, 49.35), (1.75, 49.6)]
BRITTANY = [(-6, 49.2), (-2.4, 49.1), (-1.55, 48.65), (-1.1, 48.45), (-1.05, 47.9), (-1.2, 47.1), (-2.2, 46.95), (-6, 47.2)]
_g = None
def geo():
    """land without modern borders, and the zones of 1429: ENG, BUR, CHA (Charles), BRI"""
    global _g
    if _g is not None: return _g
    pk = G + 'geo47.pkl'
    if os.path.exists(pk): _g = pickle.load(open(pk, 'rb')); return _g
    from shapely.geometry import shape, box, Polygon
    from shapely.ops import unary_union
    win = box(-9, 40.5, 14, 54); land = unary_union([shape(f['geometry']).buffer(0).intersection(win).buffer(.004) for f in json.load(open(G + 'ne_10m_admin_0_countries.geojson'))['features'] if shape(f['geometry']).intersects(win)])
    king = Polygon(KINGDOM).buffer(0).intersection(land); uk = box(-9, 49.95, 1.42, 54).difference(Polygon([(-9, 49.95), (-9, 49.9), (1.2, 49.9), (1.42, 50.9)])).intersection(land); king = king.difference(box(-9, 49.9, 1.45, 54).difference(Polygon([(.0, 49.9), (1.45, 49.9), (1.45, 50.6)])))
    eng = unary_union([Polygon(p) for p in ENGLISH]).intersection(king); bur = Polygon(BURGUNDY).buffer(0).intersection(king).difference(eng); bri = Polygon(BRITTANY).intersection(king).difference(eng)
    r = lambda s: s.buffer(.05).buffer(-.10).buffer(.05); d = dict(ENG=r(eng), BUR=r(bur), BRI=r(bri)); d['CHA'] = king.difference(unary_union([eng, bur, bri])).buffer(-.02); d['ALL'] = king; d['LAND'] = land
    def rings(s): return [np.array(p.exterior.coords, np.float64) for p in (s.geoms if hasattr(s, 'geoms') else [s]) if p.area > .003]
    _g = {k: rings(v) for k, v in d.items()}; pickle.dump(_g, open(pk, 'wb')); return _g
RIV = [[(3.6, 49.95), (3.4, 49.65), (3.0, 49.55), (2.83, 49.42), (2.45, 49.25), (2.07, 49.0)], [(5.6, 48.0), (5.67, 48.44), (5.55, 48.8), (5.38, 49.16), (4.95, 49.65), (4.72, 49.77), (4.85, 50.2), (5.57, 50.63)]]
def rivers():
    r = [np.array(p) for p in RIV]
    for f in json.load(open(G + 'ne_10m_rivers_lake_centerlines.geojson'))['features']:
        g = f['geometry']
        for c in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []):
            c = np.array(c)[:, :2]
            if c[:, 0].max() > -5 and c[:, 0].min() < 11 and c[:, 1].max() > 41.5 and c[:, 1].min() < 52: r.append(c)
    return r
_el = None
def relief():
    """hillshade of the real terrain, 200 px per degree, lon -8..13, lat 53..41"""
    global _el
    if _el is None: e = cv2.GaussianBlur(np.maximum(np.load(G + 'france_dem.npy'), 0).astype(np.float32), (0, 0), 1.2); _el = np.clip(.72 + (-cv2.Sobel(e, cv2.CV_32F, 1, 0) - cv2.Sobel(e, cv2.CV_32F, 0, 1)) / 900., .3, 1.45)
    return _el
class Base:
    """static canvas for a lon/lat box; terr = {territory: (colour, fill)}; each territory is its own additive layer so it can fade in"""
    def __init__(s, lon0, lon1, lat0, lat1, cw=3600, terr=(), pocket=None):
        s.k = math.cos(math.radians((lat0 + lat1) / 2)); s.lon0, s.lat1 = lon0, lat1; s.sc = cw / ((lon1 - lon0) * s.k); s.w, s.h = cw, int((lat1 - lat0) * s.sc)
        X = lon0 + (np.arange(s.w, dtype=np.float32) + .5) / (s.sc * s.k); Y = lat1 - (np.arange(s.h, dtype=np.float32) + .5) / s.sc; el = relief()
        mx, my = np.meshgrid((X + 8) * 200, (53 - Y) * 200); sh = cv2.remap(el, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        land = np.zeros((s.h, s.w), np.uint8); bord = np.zeros((s.h, s.w), np.uint8); g = geo(); s.m = {}
        for k, rs in g.items():
            ps = [np.round(s.px(r) * 8).astype(np.int32) for r in rs if s.near(r)]
            if not ps: continue
            cv2.fillPoly(land, ps, 255, cv2.LINE_AA, 3); cv2.polylines(bord, ps, True, 255, 2, cv2.LINE_AA, 3) if k != 'LAND' else None
            if k in terr: m = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(m, ps, 255, cv2.LINE_AA, 3); s.m[k] = m
        if pocket:                                                                          # French-held Champagne and Oise towns after the 1429 march
            pm = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(pm, [np.round(s.px(bez(pocket + pocket[:1], 240)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
            for k in ('ENG', 'BUR'):
                if k in s.m: s.m[k] = cv2.min(s.m[k], 255 - pm)
            if 'CHA' in s.m: s.m['CHA'] = cv2.max(s.m['CHA'], pm)
        yy = np.linspace(0, 1, s.h, dtype=np.float32)[:, None, None]; sea = np.array([44, 27, 13], np.float32) * (1 - yy) + np.array([58, 37, 18], np.float32) * yy
        gr = np.zeros((s.h, s.w), np.uint8)
        for v in range(int(lon0 // 10) * 10, int(lon1) + 10, 10): x = int((v - lon0) * s.k * s.sc); cv2.line(gr, (x, 0), (x, s.h), 255, 1)
        for v in range(int(lat0 // 10) * 10, int(lat1) + 10, 10): y = int((lat1 - v) * s.sc); cv2.line(gr, (0, y), (s.w, y), 255, 1)
        a = land[..., None].astype(np.float32) / 255; img = sea * (1 - a) + np.array([92, 84, 78], np.float32) * sh[..., None] * a
        coast = cv2.GaussianBlur(cv2.resize(land, (s.w // 4, s.h // 4)), (0, 0), 5); coast = cv2.resize(coast, (s.w, s.h)).astype(np.float32)[..., None] / 255 * (1 - a); img += coast * np.array([70, 48, 22], np.float32)
        img += gr[..., None] * np.array([.10, .085, .06], np.float32); b = bord[..., None].astype(np.float32) / 255; img = img * (1 - b * .75) + np.array([210, 205, 196], np.float32) * b * .55
        rv = np.zeros((s.h, s.w), np.uint8); cv2.polylines(rv, [np.round(s.px(r) * 8).astype(np.int32) for r in rivers()], False, 255, 4, cv2.LINE_AA, 3); rv = (rv[..., None].astype(np.float32) / 255) * a; img = img * (1 - rv) + np.array([150, 104, 52], np.float32) * rv
        s.img = np.clip(img, 0, 255).astype(np.uint8); s.lay = {}
        for k, (col, fill) in dict(terr).items():
            if k not in s.m: continue
            m = s.m[k]; e = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); q = cv2.resize(m, (s.w // 4, s.h // 4), interpolation=3)
            inn = cv2.resize(np.clip(q.astype(np.float32) - cv2.GaussianBlur(q, (0, 0), 9).astype(np.float32), 0, 255) * (q > 100), (s.w, s.h)) / 255
            c = np.array(C[col][::-1], np.float32); f = np.clip(m.astype(np.float32) / 255 * fill + inn * .9, 0, .85) + e.astype(np.float32) / 255 * .9
            s.lay[k] = (np.clip(f, 0, 1)[..., None] * c).astype(np.uint8)
    def near(s, r): x = (r[:, 0] - s.lon0) * s.k * s.sc; y = (s.lat1 - r[:, 1]) * s.sc; return x.max() > -50 and x.min() < s.w + 50 and y.max() > -50 and y.min() < s.h + 50
    def px(s, r): r = np.asarray(r, np.float64).reshape(-1, 2); return np.stack([(r[:, 0] - s.lon0) * s.k * s.sc, (s.lat1 - r[:, 1]) * s.sc], 1)
_B = {}
def base(key, **kw):
    if key not in _B:
        if len(_B) > 1: _B.pop(next(iter(_B)))
        _B[key] = Base(**kw)
    return _B[key]
T3 = {'ENG': ('red', .36), 'BUR': ('orange', .34), 'CHA': ('cyan', .30), 'BRI': ('grey', .20)}
BASES = {'france': dict(lon0=-5.6, lon1=9.4, lat0=42.2, lat1=51.6, cw=3600, terr=T3), 'north': dict(lon0=-.6, lon1=6.6, lat0=46.6, lat1=50.6, cw=3600, terr=T3)}
BASES['north1430'] = dict(BASES['north'], pocket=[(2.75, 48.25), (2.8, 48.75), (2.42, 49.12), (2.0, 49.32), (2.02, 49.56), (2.6, 49.55), (2.92, 49.5), (3.5, 49.68), (4.05, 49.62), (4.45, 49.3), (4.6, 48.9), (4.45, 48.45), (4.2, 48.1), (3.6, 47.85), (3.0, 47.8)])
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
class Map47:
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
                q = S(bez(s.front['pts'], 160) if 'pts' in s.front else border41()); n = max(2, int(len(q) * u)); c = C[s.front.get('col', 'yellow')][::-1]; r = np.round(q[:n] * 8).astype(np.int32)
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
            cv2.rectangle(out, (p0[0] + 5, p0[1] + 7), (p1[0] + 5, p1[1] + 7), (8, 8, 10), -1); cv2.rectangle(out, p0, p1, c, -1); cv2.rectangle(out, p0, p1, (250, 250, 250), 3); cv2.line(out, p0, p1, (250, 250, 250), 3, cv2.LINE_AA); cv2.line(out, (p0[0], p1[1]), (p1[0], p0[1]), (250, 250, 250), 3, cv2.LINE_AA)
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
            if kd != 'country': u *= ramp(min(x, W - x), 10, 90)                             # a city off the frame has no label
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
        if s.fn: s.fn(out, t, S)
        if s.kick: CT.panel(out, (0, 0, (CT.kw(s.kick) + 150) / .75, 170), r=60, feather=50, a=.75); CT.kicker(out, s.kick, 60 + CT.kw(s.kick) / 2, 64, t, .15)
        return out
