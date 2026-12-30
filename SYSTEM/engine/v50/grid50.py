import sys, glob, cv2, numpy as np
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); n = int(sys.argv[3]); c = int(sys.argv[4])
for p in range(0, len(fs), n):
    q = [cv2.imread(f) for f in fs[p:p + n]]; q += [q[0] * 0] * (-len(q) % c); cv2.imwrite(f'{sys.argv[2]}{p // n}.jpg', np.vstack([np.hstack(q[i:i + c]) for i in range(0, len(q), c)]), [1, 88])
