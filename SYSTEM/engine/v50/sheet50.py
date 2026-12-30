"""contact sheets of the real scenes: sheet50.py a b [fractions]; writes /tmp/sh_<n>.jpg (4 columns)"""
import sys, cv2, numpy as np
sys.path[:0] = ['/home/claude/le2', '/home/claude/v50/code']
import plan50 as P
segs, sp, lines, tot = P.build(); a, b = int(sys.argv[1]), int(sys.argv[2]); fr_ = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [.4, .92]
T = []
for i in range(a, min(b, len(segs))):
    s = segs[i]
    for f in fr_:
        t = s['dur'] * f
        try: im = np.clip(s['shot'].frame(t), 0, 255).astype(np.uint8)
        except Exception as e: im = np.zeros((1080, 1920, 3), np.uint8); cv2.putText(im, repr(e)[:80], (20, 500), 0, 1.4, (0, 0, 255), 3); print(i, s['lid'], repr(e))
        q = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(q, f"{i} {s['lid']} {s['t0'] + t:.1f} d{s['dur']:.1f}", (4, 12), 0, .4, (0, 255, 0), 1); T.append(q)
    getattr(s['shot'], 'close', lambda: 0)()
while len(T) % 4: T.append(T[0] * 0)
R = [np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)]
for k in range(0, len(R), 6): cv2.imwrite(f'/tmp/sh_{a}_{k // 6}.jpg', np.vstack(R[k:k + 6]), [1, 85])
