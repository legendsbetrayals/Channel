import sys; sys.path.insert(0, '/home/claude/v43/pilot/maps')
from livemap import *
PARIS = (2.35, 48.86); ESS = (2.47, 48.61); LEIPZIG = (12.37, 51.34); NAPLES = (14.25, 40.85); WATERLOO = (4.40, 50.68)

def campaign1814():                                   # L035, 9.6 s (t=0 at shot start)
    s = Scene(cam=[(0, 3.9, 48.75, 6.5), (9.6, 3.4, 48.8, 5.6)], dur=9.6)
    s.ticker('FEBRUARY – MARCH 1814', 0.4)
    stops = [(4.53, 48.39), (3.78, 48.88), (3.54, 48.87), (2.96, 48.39), (4.03, 49.26)]
    s.medallion('napoleon', 'Napoleon', [(0.3, 4.9, 48.3), (1.9, *stops[0]), (2.6, *stops[1]), (3.2, *stops[2]), (4.0, *stops[3]), (5.0, *stops[4])], [(0, GOLD)], r=40, t_in=0.3)
    for i, (lo, la) in enumerate(stops[:4]):
        s.battle(lo, la, 2.0 + i * 0.65, 2.0 + i * 0.65 + 0.7, rad_km=5)
    s.army([(6.4, 48.2), (5.2, 48.45), (3.9, 48.55), (2.75, 48.78)], 5.7, 9.3, BLUE, n=12)
    s.army([(5.9, 49.6), (4.6, 49.35), (3.3, 49.05), (2.55, 48.93)], 6.0, 9.4, BLUE, n=12)
    s.pin(*PARIS, 'Paris', 7.2, BLUE)
    return s

def finale(T):
    """T: dict of word times relative to shot start (see build/render.py)"""
    D = T['dur']
    s = Scene(cam=[(0, 8.7, 46.9, 35), (T['ney'] - 0.6, 7.9, 47.3, 30), (T['ney'] + 1.2, 3.9, 49.2, 11), (D, 3.8, 49.25, 10.4)], dur=D)
    s.ticker('1813 – 1815', 0.3)
    s.medallion('napoleon', 'Napoleon', [(0, *PARIS)], [(0, GOLD)], dim_keys=((0, 0.3),), r=46, t_in=0.0)
    who = [('bernadotte', 'Bernadotte', LEIPZIG, (12.1, 50.2), 1.0), ('murat', 'Murat', NAPLES, (13.6, 41.6), 1.5), ('marmont', 'Marmont', ESS, (0.4, 47.7), 2.0), ('ney', 'Ney', WATERLOO, (4.5, 49.9), 2.5)]
    for i, (n, lab, scar, pos, ts) in enumerate(who):
        s.scar(*scar, ts)
        rim = [(0, GOLD)]
        if n != 'ney': rim.append((T['everything'] + i * 0.55, RED))
        else: rim += [(T['betrayed'], RED), (T['two'], GOLD), (T['masters'], RED)]
        dimk = ((0, 0), (T['stopped'], 0.75)) if n != 'ney' else ((0, 0),)
        s.medallion(n, lab, [(ts + 0.4, *pos)], rim, dim_keys=dimk, r=34, t_in=ts + 0.4)
        s.army([pos, ((pos[0] + PARIS[0]) / 2, (pos[1] + PARIS[1]) / 2 + 0.6), PARIS], T['turn'] + i * 0.18, T['turn'] + i * 0.18 + 0.9, RED, n=0, fade_in=0.2)
    s.scar(4.40, 50.68, T['standing'])
    return s
