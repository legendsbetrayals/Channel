"""Neon 3D maps: dark terrain, glowing regions per side colour, draw-on outlines, pulse pins, light-trail routes, eased camera with tilt."""
import json, math, numpy as np, cv2, cairocffi as cairo
from core import *
G = '/home/claude/mh/geo/'; D = '/home/claude/le2/data/'
_geo = None; _hs = None
def geo():
    global _geo
    if _geo is None:
        js = json.load(open(D + 'countries.geojson')); _geo = {}
        for f in js['features']:
            p = f['properties']; iso = p.get('ADM0_A3') or p.get('ISO_A3'); g = f['geometry']
            polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            rings = [np.array(r[0], np.float64) for r in polys]
            _geo[iso] = dict(name=p.get('NAME'), rings=rings, bb=(min(r[:, 0].min() for r in rings), min(r[:, 1].min() for r in rings), max(r[:, 0].max() for r in rings), max(r[:, 1].max() for r in rings)))
    return _geo
def hillshade():
    global _hs
    if _hs is None:
        e = cv2.imread(G + 'elev_bump_4k.jpg', 0).astype(np.float32) / 255
        e = cv2.GaussianBlur(e, (0, 0), 1.2); gx = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3)
        sh = np.clip(0.55 + (-gx * 0.7 - gy * 0.7) * 6, 0, 1.2); _hs = (sh, e)
    return _hs

CW, CH = 2600, 1600  # top-down canvas (oversized for tilt)
class Cam:
    def __init__(s, keys): s.k = keys  # (t, lon, lat, span_deg_width, tilt_deg, rot_deg)
    def at(s, t):
        k = s.k
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if a[0] <= t <= b[0]:
                u = ease((t - a[0]) / max(b[0] - a[0], 1e-6))
                # zoom interpolated in log space so fly-ins feel constant-speed
                v = [lerp(a[i], b[i], u) for i in range(1, 6)]; v[2] = math.exp(lerp(math.log(a[3]), math.log(b[3]), u)); return tuple(v)
        return k[-1][1:]

def homog(tilt, rot):
    """top-down canvas -> screen homography: rotate, then tilt the plane back (3D look)"""
    src = np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]])
    tl = math.radians(tilt); squeeze = 0.5 * math.sin(tl) * 0.85; drop = 1 - 0.28 * math.sin(tl)
    # far edge narrower and lower: perspective
    cx, cy = W / 2, H / 2; sx, sy = CW * W / 1920 * 0.86, CH * 0.86 * drop
    dst = np.float32([[cx - sx / 2 * (1 - squeeze), cy - sy / 2], [cx + sx / 2 * (1 - squeeze), cy - sy / 2], [cx + sx / 2, cy + sy / 2], [cx - sx / 2, cy + sy / 2]])
    M = cv2.getPerspectiveTransform(src, dst)
    if rot:
        R = cv2.getRotationMatrix2D((cx, cy), rot, 1.0); M = np.vstack([R, [0, 0, 1]]) @ M
    return M

class MapShot:
    def __init__(s, dur, keys, hl=(), pins=(), routes=(), labels=(), icons=(), dims=(), title=None, sound=True):
        s.dur, s.cam = dur, Cam(keys); s.hl, s.pins, s.routes, s.labels, s.icons, s.dims, s.title = list(hl), list(pins), list(routes), list(labels), list(icons), list(dims), title
        s.ev = [(0.0, 'map_in', 'whoosh_soft')]
        for h in s.hl: s.ev.append((h.get('t', 0.3), 'region:' + h['iso'], 'neon_on'))
        for p in s.pins: s.ev.append((p['t'], 'pin:' + p['name'], 'pin'))
        for r in s.routes: s.ev.append((r['t'], 'route', 'route'))
        for l in s.labels: s.ev.append((l['t'], 'label:' + l['text'], 'type_short'))
        for i in s.icons: s.ev.append((i['t'], 'icon:' + i['kind'], i.get('sfx', 'pop')))
        if title: s.ev.append((0.2, 'map_title', 'type_short'))
        s.flat = geo(); s.hs = hillshade()

    def _proj(s, lon0, lat0, span):
        sc = CW / span; k = math.cos(math.radians(lat0))
        def P(lon, lat): return ((np.asarray(lon) - lon0) * sc * k + CW / 2, (lat0 - np.asarray(lat)) * sc + CH / 2)
        return P, sc, k

    def base(s, lon0, lat0, span, t):
        P, sc, k = s._proj(lon0, lat0, span)
        # ocean: deep navy gradient + faint graticule
        img = np.zeros((CH, CW, 3), np.float32); yy = np.linspace(0, 1, CH)[:, None, None]
        img[:] = (np.array([22, 12, 6]) * (1 - yy) + np.array([34, 20, 10]) * yy)
        # hillshade texture sampled for canvas
        sh, el = s.hs; xs = np.arange(CW, dtype=np.float32); ys = np.arange(CH, dtype=np.float32)
        lon = lon0 + (xs - CW / 2) / (sc * k); lat = lat0 - (ys - CH / 2) / sc
        mx = ((lon + 180) / 360 * sh.shape[1]).astype(np.float32); my = ((90 - lat) / 180 * sh.shape[0]).astype(np.float32)
        MX, MY = np.meshgrid(mx, my); shade = cv2.remap(sh, MX, MY, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
        # cairo: land mask, borders, graticule
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(surf)
        c.set_source_rgba(0.25, 0.55, 0.85, 0.06); c.set_line_width(1.2)
        step = 1 if span < 25 else 5 if span < 80 else 15
        for g in np.arange(math.floor((lon0 - span) / step) * step, lon0 + span, step):
            x, _ = P(g, lat0); c.move_to(float(x), 0); c.line_to(float(x), CH)
        for g in np.arange(math.floor((lat0 - span) / step) * step, lat0 + span, step):
            _, y = P(lon0, g); c.move_to(0, float(y)); c.line_to(CW, float(y))
        c.stroke()
        vx0, vx1 = lon0 - span * 0.9 / k, lon0 + span * 0.9 / k; vy0, vy1 = lat0 - span * 0.7, lat0 + span * 0.7
        land = cairo.ImageSurface(cairo.FORMAT_A8, CW, CH); cl = cairo.Context(land)
        s._vis = []
        for iso, g in s.flat.items():
            b = g['bb']
            if b[2] < vx0 or b[0] > vx1 or b[3] < vy0 or b[1] > vy1: continue
            s._vis.append(iso)
            for r in g['rings']:
                x, y = P(r[:, 0], r[:, 1]); cl.move_to(float(x[0]), float(y[0]))
                for a, b2 in zip(x[1:], y[1:]): cl.line_to(float(a), float(b2))
                cl.close_path()
        cl.set_source_rgba(1, 1, 1, 1); cl.fill()
        m = np.ndarray((CH, land.get_stride()), np.uint8, land.get_data())[:, :CW].astype(np.float32) / 255
        landc = np.array([58, 44, 34], np.float32)  # dark slate (BGR)
        lc = landc * (0.55 + 0.75 * shade[..., None])
        img = img * (1 - m[..., None]) + lc * m[..., None]
        # coast glow (cyan, faint)
        edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); eg = cv2.GaussianBlur(edge, (0, 0), 6)
        img += (eg[..., None] * np.array([255, 200, 90]) * 0.25 + edge[..., None] * np.array([255, 210, 140]) * 0.25)
        # borders
        for iso in s._vis:
            for r in s.flat[iso]['rings']:
                x, y = P(r[:, 0], r[:, 1]); c.move_to(float(x[0]), float(y[0]))
                for a, b2 in zip(x[1:], y[1:]): c.line_to(float(a), float(b2))
                c.close_path()
        c.set_source_rgba(0.75, 0.82, 0.9, 0.22); c.set_line_width(1.6); c.stroke()
        a = np.ndarray((CH, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :CW].astype(np.float32)
        al = a[..., 3:4] / 255; img = img * (1 - al) + a[..., :3] * al  # cairo premultiplied: ok for low alpha
        return img, P

    def region(s, img, P, h, t):
        iso, col = h['iso'], np.array(h['color'][::-1], np.float32); t0 = h.get('t', 0.3)
        u = ramp(t, t0, 0.9)
        if u <= 0 or iso not in s.flat: return
        surf = cairo.ImageSurface(cairo.FORMAT_A8, CW, CH); c = cairo.Context(surf)
        for r in s.flat[iso]['rings']:
            x, y = P(r[:, 0], r[:, 1]); c.move_to(float(x[0]), float(y[0]))
            for a, b2 in zip(x[1:], y[1:]): c.line_to(float(a), float(b2))
            c.close_path()
        c.set_source_rgba(1, 1, 1, 1); c.fill()
        m = np.ndarray((CH, surf.get_stride()), np.uint8, surf.get_data())[:, :CW].astype(np.float32) / 255
        pulse = 0.85 + 0.15 * math.sin((t - t0) * math.pi)  # gentle 2 s pulse
        fill = m * (0.42 * eout(u) * pulse * h.get('fill', 1.0))
        img[:] = img * (1 - fill[..., None]) + (img * 0.4 + col * 0.9) * fill[..., None]
        edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
        # draw-on: reveal edge from left to right with progress
        if u < 1:
            xs = np.where(m.max(0) > 0)[0]
            if len(xs): cut = int(xs.min() + (xs.max() - xs.min() + 1) * eout(u)); edge[:, cut:] = 0
        g1 = cv2.GaussianBlur(edge, (0, 0), 10); g2 = cv2.GaussianBlur(edge, (0, 0), 28)
        img += (edge * 1.0 + g1 * 2.2 + g2 * 1.6)[..., None] * col * pulse * 0.9

    def frame(s, t):
        lon0, lat0, span, tilt, rot = s.cam.at(t)
        img, P = s.base(lon0, lat0, span, t)
        for d in s.dims:  # dim other land (focus)
            pass
        for h in s.hl: s.region(img, P, h, t)
        M = homog(tilt, rot)
        out = cv2.warpPerspective(np.clip(img, 0, 255), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(14, 8, 4))
        # fog toward horizon (3D depth)
        fog = np.linspace(0.55, 0, H)[:, None, None] * (tilt / 35)
        out = out * (1 - fog) + np.array([40, 22, 12]) * fog
        def S(lon, lat):
            x, y = P(lon, lat); v = M @ np.array([x, y, 1.0]); return v[0] / v[2], v[1] / v[2]
        s._screen(out, S, t)
        return out

    def _screen(s, out, S, t):
        lay = np.zeros((H, W, 4), np.float32); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
        for r in s.routes:
            u = ramp(t, r['t'], r.get('d', 1.6))
            if u <= 0: continue
            pts = [S(*p) for p in r['pts']]; n = max(2, int(len(pts) * 40))
            # densify along polyline (curved via bezier-ish smoothing)
            P = np.array(pts); seg = np.linspace(0, len(P) - 1, n); xs = np.interp(seg, range(len(P)), P[:, 0]); ys = np.interp(seg, range(len(P)), P[:, 1])
            if r.get('arc', 0):
                a = r['arc']; dx, dy = P[-1] - P[0]; nx, ny = -dy, dx; L = math.hypot(nx, ny) or 1
                bend = np.sin(np.linspace(0, math.pi, n)) * a; xs += nx / L * bend; ys += ny / L * bend
            k = max(2, int(n * eout(u))); col = tuple(r.get('color', YEL)) + (255,)
            d.line(list(zip(xs[:k], ys[:k])), fill=col, width=r.get('w', 5), joint='curve')
            hx, hy = xs[k - 1], ys[k - 1]
            if u < 1: d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=(255, 255, 255, 255))
        for p in s.pins:
            u = ramp(t, p['t'], 0.5)
            if u <= 0: continue
            x, y = S(*p['ll']); col = tuple(p.get('color', YEL))
            for k in range(2):  # pulse rings
                ph = ((t - p['t']) * 0.7 + k * 0.5) % 1; rr = 10 + ph * 46
                d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(200 * (1 - ph) * u),), width=3)
            r0 = 9 * eback(u); d.ellipse([x - r0, y - r0, x + r0, y + r0], fill=col + (255,), outline=(255, 255, 255, 255), width=3)
        for ic in s.icons:
            u = ramp(t, ic['t'], 0.4)
            if u <= 0: continue
            x, y = S(*ic['ll']); sz = ic.get('size', 26) * eback(u)
            if ic['kind'] == 'plane':
                ang = math.radians(ic.get('dir', 0)); pts = [(0, -1.2), (0.25, 0.2), (1.1, 0.5), (0.25, 0.55), (0.18, 1.0), (0.5, 1.25), (0, 1.15), (-0.5, 1.25), (-0.18, 1.0), (-0.25, 0.55), (-1.1, 0.5), (-0.25, 0.2)]
                pp = [(x + sz * (a * math.cos(ang) - b * math.sin(ang)), y + sz * (a * math.sin(ang) + b * math.cos(ang))) for a, b in pts]
                d.polygon(pp, fill=tuple(ic.get('color', WHITE)) + (255,))
            elif ic['kind'] == 'x':
                c = tuple(ic.get('color', RED)) + (255,); d.line([(x - sz, y - sz), (x + sz, y + sz)], fill=c, width=8); d.line([(x - sz, y + sz), (x + sz, y - sz)], fill=c, width=8)
        L = pil2(im); out += glow(L, 14, 1.4)
        over(out, L)
        for l in s.labels:
            u = ramp(t, l['t'], 0.35)
            if u <= 0: continue
            x, y = S(*l['ll']); n = max(1, int(len(l['text']) * clamp((t - l['t']) / 0.45)))
            ti = fx(l['text'][:n].upper(), 'mono', int(l.get('size', 44) * 0.9), GOLDG if tuple(l.get('color', WHITE)) != tuple(WHITE) else WHITEG)
            dx, dy = l.get('off', (22, -30))
            if l.get('line', True):
                cv2.line(out, (int(x), int(y)), (int(x + dx * 0.8), int(y + dy + ti.shape[0] * 0.45)), (230, 230, 230), 2, cv2.LINE_AA)
            over(out, ti, x + dx - 24, y + dy - 24 + 10, u)
        if s.title:
            u = ramp(t, 0.2, 0.5); ti = fx(s.title.upper(), 'mono', 40, GOLDG, underline=(220, 40, 40))
            over(out, ti, 60, H - 140, u)
