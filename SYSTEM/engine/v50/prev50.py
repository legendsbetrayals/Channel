"""contact sheet of the plan: prev50.py k m out [line,line] [fractions]: every k-th shot of m, small frames"""
import sys, cv2, numpy as np, plan50 as P
k, m, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; only = set(sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[4] != '-' else None; fr_ = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [.8]
segs, *_ = P.build(); segs = [s for s in segs if only is None or s['lid'] in only]
for i, s in enumerate(segs):
    if i % m != k: continue
    for j, q in enumerate(fr_):
        f = np.clip(s['shot'].frame(max(0, s['dur'] * q - .02)), 0, 255).astype(np.uint8); f = cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(f, f"{s['lid']} {s['t0'] + s['dur'] * q:.1f}", (6, 350), 0, .6, (0, 255, 255), 2); cv2.imwrite(f'{out}/{i:03d}_{j}.png', f)
    getattr(s['shot'], 'close', lambda: 0)()
