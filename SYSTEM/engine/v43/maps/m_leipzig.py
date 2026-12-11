import sys; sys.path.insert(0, '/home/claude/v43/pilot/maps')
from livemap import *

DRESDEN = (13.74, 51.05); LEIPZIG = (12.37, 51.34); BERLIN = (13.40, 52.52); BRESLAU = (17.04, 51.11); PRAGUE = (14.42, 50.08)

def scene():
    s = Scene(cam=[(0, 13.2, 51.4, 24), (3.6, 13.0, 51.45, 17), (9.6, 12.6, 51.42, 13.5)], dur=10.0)
    s.ticker('OCTOBER 1813', 0.8)
    s.region(15.2, 52.95, 'PRUSSIA', 30); s.region(15.0, 49.75, 'BOHEMIA', 30); s.region(11.0, 50.75, 'SAXONY', 26)
    # Napoleon marches Dresden -> Leipzig
    s.army([DRESDEN, (13.1, 51.22), (12.45, 51.30)], 0.6, 3.2, GOLD, n=12)
    s.medallion('napoleon', 'Napoleon', [(0.6, *DRESDEN), (3.2, 11.85, 51.25)], [(0, GOLD)], dim_keys=((0, 0), (8.9, 0.9)), r=46, t_in=0.2)
    s.pin(*LEIPZIG, 'Leipzig', 4.2)
    # Allied armies close in from east and south on "Battle"
    s.army([BRESLAU, (15.0, 51.45), (13.4, 51.45), (12.85, 51.38)], 3.3, 7.6, BLUE, n=12)
    s.army([PRAGUE, (13.6, 50.55), (12.9, 50.95), (12.45, 51.15)], 3.3, 7.6, BLUE, n=12)
    # Bernadotte: appears gold (old marshal), turns red, leads the northern army
    s.medallion('bernadotte', 'Bernadotte', [(5.1, *BERLIN), (6.3, *BERLIN), (8.0, 13.05, 51.95)], [(0, GOLD), (5.8, RED)], r=40, t_in=5.1)
    s.army([BERLIN, (13.0, 52.1), (12.55, 51.62)], 6.3, 8.0, BLUE, n=12)
    s.battle(*LEIPZIG, 7.6, 9.9, rad_km=45, big=True)
    s.scar(*LEIPZIG, 9.2)
    return s

if __name__ == '__main__':
    s = scene()
    if sys.argv[1] == 'frames':
        import cv2
        for t in map(float, sys.argv[2:]):
            cv2.imwrite(f'/tmp/lz_{t:.1f}.jpg', cv2.cvtColor(s.frame(t), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        render(s, sys.argv[2])
