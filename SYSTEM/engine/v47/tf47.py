"""test frames: tf47.py out.jpg LID[:shot[:fraction]] ...  | --all K M FR (one frame of every shot)"""
import sys, cv2, numpy as np, plan47 as P, core
out = sys.argv[1]; want = sys.argv[2:]; lids = {w.split(':')[0] for w in want}; segs, *_ = P.build(); by = {}
for s in segs: by.setdefault(s['lid'], []).append(s)
R = []
for w in want:
    q = w.split(':'); L = by[q[0]]
    for i, s in enumerate(L):
        if len(q) > 1 and q[1] != '' and int(q[1]) != i: continue
        for f in ([float(x) for x in q[2].split(',')] if len(q) > 2 else [.92]):
            try: fr = np.clip(core.grade(np.array(s['shot'].frame(s['dur'] * f), np.float32)), 0, 255).astype(np.uint8)
            except Exception as e: import traceback; traceback.print_exc(limit=-3); print('FAIL', w, i); fr = np.zeros((1080, 1920, 3), np.uint8)
            fr = cv2.resize(fr, (640, 360), interpolation=3); cv2.putText(fr, f"{q[0]}.{i}", (8, 352), 0, .5, (0, 255, 0), 1); R.append(fr)
while len(R) % 3: R.append(R[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(R[i:i + 3]) for i in range(0, len(R), 3)]), [1, 88])
