import cv2, sys, numpy as np
f = sys.argv[1]; c = cv2.VideoCapture(f); fps = c.get(5); prev = None; i = 0; still = 0; out = []
while True:
    ok, fr = c.read()
    if not ok: break
    if i % 3 == 0:
        g = cv2.cvtColor(cv2.resize(fr, (480, 270)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        lap = cv2.Laplacian(g, cv2.CV_32F).var()
        hsv = cv2.cvtColor(cv2.resize(fr, (480, 270)), cv2.COLOR_BGR2HSV); sat = hsv[..., 1].mean(); hd = np.abs(np.diff(hsv[..., 0].astype(np.int16), axis=1)).mean()
        if lap > 2500 and sat > 90 and hd > 25: out.append(('NOISE?', round(i / fps, 2), int(lap)))
        if g[40:230].mean() < 3: out.append(('BLACK', round(i / fps, 2)))
        if prev is not None:
            still = still + 1 if np.abs(g - prev).mean() < 0.15 else 0
            if still == 20: out.append(('FROZEN 2s', round(i / fps, 2)))
        prev = g
    i += 1
print(f, 'frames', i, 'issues', len(out)); [print(o) for o in out[:30]]
