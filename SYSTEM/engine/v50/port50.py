"""Klaus Fuchs's real portrait as the main character: cut out of the archive photo, relit and colour-toned, over a dark room. Nothing in the face is changed."""
import sys, os, cv2, numpy as np
sys.path[:0] = ['/home/claude/le2', '/home/claude/v50/code']
import px2
V = '/home/claude/v50/'; O = V + 'arch/hero_%s.%s'
def build(n):
    if os.path.exists(O % (n, 'png')): return
    im = cv2.imread(V + f'arch/{n}.jpg'); r = 2400 / im.shape[0]; im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(im, 6); small = cv2.resize(g, None, fx=1 / r, fy=1 / r, interpolation=3); m = cv2.medianBlur(small, 5); d = small.astype(int) - m; k = (np.abs(d) > 22).astype(np.uint8)      # dust and scratches of the old print only
    small = np.where(k > 0, m, small).astype(np.uint8) if r > 1.5 else small; g = cv2.resize(small, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_CUBIC) if r > 1.5 else g; 
    k = cv2.getStructuringElement(2, (21, 21)); w = cv2.dilate((((g.astype(int) - cv2.morphologyEx(g, cv2.MORPH_OPEN, k)) > 30) & (g > 150) & (g.astype(int) - cv2.medianBlur(g, 31) > 26)).astype(np.uint8), np.ones((5, 5), np.uint8)); g = np.where(w > 0, cv2.medianBlur(g, 31), g).astype(np.uint8); g = cv2.fastNlMeansDenoising(g, None, 6, 5, 15)      # white dust specks
    a = px2.isnet(im); a = cv2.GaussianBlur(cv2.erode((a > 150).astype(np.uint8) * 255, cv2.getStructuringElement(2, (15, 15))), (0, 0), 3.); lo, hi = np.percentile(g[a > 200], (1, 99.5)); g = np.clip((g - lo) / (hi - lo), 0, 1).astype(np.float32); g = g ** 1.12
    sh, md, hl = (np.float32(c) for c in ((30, 22, 12), (104, 122, 150), (206, 224, 244)))                          # BGR: teal shadows, warm middle, cream light
    q = g[..., None]; c = np.where(q < .5, sh + (md - sh) * q * 2, md + (hl - md) * (q - .5) * 2); cv2.imwrite(O % (n, 'png'), np.dstack([np.clip(c, 0, 255).astype(np.uint8), a]), [cv2.IMWRITE_PNG_COMPRESSION, 1])
if __name__ == '__main__':
    for n in sys.argv[1:]: build(n)
