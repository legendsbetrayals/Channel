import sys; sys.path.insert(0, '/home/claude/v43/pilot/maps')
from livemap import *

PARIS = (2.35, 48.86); FONT = (2.70, 48.40); ESS = (2.47, 48.61); LEIPZIG = (12.37, 51.34)
KOVNO = (23.90, 54.90); SMOLENSK = (32.05, 54.78); MOSCOW = (37.62, 55.75); VILNA = (25.28, 54.69)
ELBA = (10.33, 42.81); GOLFE = (7.07, 43.57); GRENOBLE = (5.72, 45.19); LYON = (4.84, 45.76)
WATERLOO = (4.40, 50.68); BRUSSELS = (4.35, 50.85); WAVRE = (4.61, 50.72); CHARLEROI = (4.44, 50.41)

def paris_fallen():                                      # L002, 13.2 s
    s = Scene(cam=[(0, 3.3, 48.75, 7.5), (13.2, 2.85, 48.65, 5.0)], dur=13.2)
    s.ticker('APRIL 1814', 0.3)
    s.pin(*PARIS, 'Paris', 0.5, BLUE)
    s.army([(4.3, 49.45), (3.3, 49.15), (2.62, 48.93)], 2.2, 5.6, BLUE, n=9, counter='RUSSIANS')
    s.army([(2.2, 49.75), (2.30, 49.25), (2.32, 49.0)], 3.1, 6.2, BLUE, n=9, counter='PRUSSIANS')
    s.army([(4.1, 48.2), (3.2, 48.55), (2.6, 48.76)], 4.3, 7.2, BLUE, n=9, counter='AUSTRIANS')
    s.army([(3.7, 48.05), (3.2, 48.28), (2.92, 48.42)], 8.1, 10.8, GOLD, n=12, counter='60,000 MEN', roll_t=9.7)
    s.medallion('napoleon', 'Napoleon', [(8.1, 3.7, 48.05), (10.8, 2.80, 48.30)], [(0, GOLD)], r=44, t_in=8.1)
    s.medallion('ney', 'Ney', [(8.6, 3.35, 48.02)], [(0, GOLD)], r=30, t_in=8.6)
    s.medallion('marmont', 'Marmont', [(8.9, 3.15, 48.62)], [(0, GOLD)], r=30, t_in=8.9)
    return s

def russia():                                            # L025, 7.9 s
    s = Scene(cam=[(0, 21.0, 52.8, 36), (7.9, 30.0, 54.6, 26)], dur=7.9)
    s.ticker('JUNE 1812', 0.8)
    s.region(31.5, 57.6, 'RUSSIA', 40); s.region(13.0, 52.6, 'PRUSSIA', 30); s.region(19.5, 51.8, 'DUCHY OF WARSAW', 22)
    s.scar(*LEIPZIG, -5) if False else None
    pts = [(19.5, 53.4), KOVNO, VILNA, SMOLENSK, MOSCOW]
    s.army(pts, 2.4, 7.6, GOLD, n=18, counter='ABOUT 600,000 MEN', roll_t=4.3)
    s.medallion('napoleon', 'Napoleon', [(1.8, 19.5, 53.4), (2.4, 19.5, 53.4), (4.2, *KOVNO), (5.6, *VILNA), (7.6, 35.6, 55.1)], [(0, GOLD)], r=44, t_in=1.8)
    s.pin(*MOSCOW, 'Moscow', 6.6, RED)
    return s

def allies_paris():                                      # L036, 6.2 s
    s = Scene(cam=[(0, 3.0, 48.75, 6.0), (6.2, 2.75, 48.68, 5.0)], dur=6.2)
    s.ticker('31 MARCH 1814', 1.2)
    s.scar(*LEIPZIG, 0)
    s.army([(4.0, 49.3), (3.1, 49.05), (2.55, 48.92)], 3.1, 5.2, BLUE, n=9)
    s.army([(2.25, 49.7), (2.30, 49.2), (2.33, 48.98)], 3.3, 5.3, BLUE, n=9)
    s.army([(3.9, 48.25), (3.0, 48.6), (2.55, 48.80)], 3.5, 5.5, BLUE, n=9)
    s.pin(*PARIS, 'Paris', 4.9, BLUE)
    s.medallion('napoleon', 'Napoleon', [(0, 4.05, 48.62)], [(0, GOLD)], r=40, t_in=0.4)
    return s

def to_fontainebleau():                                  # L038, 3.3 s (continues the L036 camera)
    s = Scene(cam=[(0, 2.75, 48.68, 5.0), (3.3, 2.95, 48.55, 4.6)], dur=3.3)
    s.ticker('31 MARCH 1814', -1)
    for a in [[(4.0, 49.3), (3.1, 49.05), (2.55, 48.92)], [(2.25, 49.7), (2.30, 49.2), (2.33, 48.98)], [(3.9, 48.25), (3.0, 48.6), (2.55, 48.80)]]:
        s.army(a, -2, -1, BLUE, n=9)
    s.pin(*PARIS, 'Paris', -1, BLUE)
    s.army([(4.05, 48.62), (3.45, 48.45), (2.78, 48.40)], 0.5, 2.6, GOLD, n=9)
    s.medallion('napoleon', 'Napoleon', [(0.5, 4.05, 48.62), (2.6, 3.12, 48.36)], [(0, GOLD)], r=40, t_in=0)
    s.pin(*FONT, 'Fontainebleau', 2.8, GOLD)
    return s

def essonne():                                           # L046, 9.9 s
    s = Scene(cam=[(0, 2.75, 48.62, 4.4), (9.9, 2.55, 48.63, 2.2)], dur=9.9)
    s.ticker('APRIL 1814', -1)
    s.army([(2.2, 49.05), (2.30, 48.95), (2.36, 48.88)], -2, -1, BLUE, n=12, counter='ALLIED ARMIES')
    s.pin(*FONT, 'Fontainebleau', 7.2, GOLD)
    s.medallion('napoleon', 'Napoleon', [(0, 3.0, 48.40)], [(0, GOLD)], r=40, t_in=0.4)
    s.army([(2.60, 48.52), (2.53, 48.57), (2.48, 48.62)], 3.3, 5.2, GOLD, n=12, counter='SIXTH CORPS')
    s.medallion('marmont', 'Marmont', [(3.3, 2.22, 48.64)], [(0, GOLD)], r=38, t_in=3.3)
    s.pin(*ESS, 'Essonne', 5.4, GOLD)
    s.pin(*PARIS, 'Paris', 8.4, BLUE)
    return s

def essonne_betrayal():                                  # L052, 8.1 s (continues the L046 camera)
    s = Scene(cam=[(0, 2.55, 48.63, 2.2), (8.1, 2.50, 48.70, 2.4)], dur=8.1)
    s.ticker('NIGHT OF 4-5 APRIL 1814', 0.6)
    s.army([(2.2, 49.05), (2.30, 48.95), (2.36, 48.88)], -2, -1, BLUE, n=12)
    for p, n_, c in [(FONT, 'Fontainebleau', GOLD), (ESS, 'Essonne', GOLD), (PARIS, 'Paris', BLUE)]: s.pin(*p, n_, -1, c)
    s.medallion('napoleon', 'Napoleon', [(0, 3.0, 48.40)], [(0, GOLD)], dim_keys=((0, 0), (7.0, 0.35)), r=40)
    s.army([(2.48, 48.62), (2.42, 48.72), (2.38, 48.80)], 3.8, 6.8, RED, n=12)
    s.medallion('marmont', 'Marmont', [(0, 2.22, 48.64), (3.8, 2.22, 48.64), (6.8, 2.12, 48.82)], [(0, GOLD), (3.9, RED)], r=38)
    s.scar(*ESS, 6.9)
    return s

def elba_escape():                                       # L067, 9.1 s
    s = Scene(cam=[(0, 9.0, 43.3, 9.5), (9.1, 6.6, 44.6, 9.5)], dur=9.1)
    s.ticker('1 MARCH 1815', 0.9)
    s.region(8.8, 42.2, 'CORSICA', 18); s.region(3.2, 46.6, 'FRANCE', 34)
    s.pin(*ELBA, 'Elba', 0.4, GOLD)
    s.army([ELBA, (8.6, 43.2), GOLFE, (6.3, 44.1), GRENOBLE, LYON], 3.9, 9.1, GOLD, n=4, counter='ABOUT 1,000 MEN', roll_t=6.8)
    s.medallion('napoleon', 'Napoleon', [(0, 10.33, 42.95), (3.9, 10.33, 42.95), (5.9, 7.07, 43.70), (9.1, 5.30, 45.55)], [(0, GOLD)],
                dim_keys=((0, 0.75), (3.9, 0.0)), r=40, t_in=0.2)
    s.pin(*GOLFE, 'Golfe-Juan', 5.1, GOLD)
    return s

def waterloo():                                          # L074, 8.0 s
    s = Scene(cam=[(0, 4.8, 50.0, 9.5), (8.0, 4.45, 50.62, 3.6)], dur=8.0)
    s.ticker('18 JUNE 1815', 1.0)
    s.region(5.8, 51.3, 'BELGIUM', 28)
    s.army([(4.30, 50.20), CHARLEROI, (4.42, 50.62)], 2.4, 5.6, GOLD, n=12)
    s.medallion('napoleon', 'Napoleon', [(2.4, 4.22, 50.18), (5.6, 4.18, 50.55)], [(0, GOLD)], r=40, t_in=2.4)
    s.medallion('ney', 'Ney', [(2.7, 4.62, 50.22), (5.8, 4.64, 50.55)], [(0, GOLD)], r=32, t_in=2.7)
    s.army([(4.25, 51.05), BRUSSELS, (4.40, 50.73)], 2.6, 5.8, BLUE, n=12, counter='WELLINGTON')
    s.army([(5.0, 50.85), WAVRE, (4.50, 50.70)], 3.2, 6.6, BLUE, n=9, counter='PRUSSIANS')
    s.pin(*WATERLOO, 'Waterloo', 6.7, GOLD)
    s.battle(*WATERLOO, 6.9, 8.0, rad_km=7, big=True)
    return s

SCENES = dict(L002=paris_fallen, L025=russia, L036=allies_paris, L038=to_fontainebleau, L046=essonne, L052=essonne_betrayal, L067=elba_escape, L074=waterloo)

if __name__ == '__main__':
    import cv2
    if sys.argv[1] == 'frames':
        for k, t in [a.split('@') for a in sys.argv[2:]]:
            cv2.imwrite(f'/tmp/c_{k}_{t}.jpg', cv2.cvtColor(SCENES[k]().frame(float(t)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        k = sys.argv[2]; render(SCENES[k](), sys.argv[3])
