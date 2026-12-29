"""Upscale the Flow stills to 2560x1440, and small archival scans 2-3x, with realesr-general-x4v3 through ONNX (65% AI detail, 35% Lanczos so skin stays natural)."""
import sys, glob, os, time, cv2, numpy as np, onnxruntime as ort
V = '/home/claude/v48/'; so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('T', 2)); S = ort.InferenceSession('/home/claude/models/x4v3.onnx', so)
def net(im):
    """x4 in strips so memory stays small"""
    h, w = im.shape[:2]; o = np.zeros((h * 4, w * 4, 3), np.uint8); st, p = 256, 12
    for y in range(0, h, st):
        a, b = max(0, y - p), min(h, y + st + p); q = S.run(None, {'x': im[a:b, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255})[0][0]; q = (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1]; e = min(h, y + st); o[y * 4:e * 4] = q[(y - a) * 4:(e - a) * 4]
    return o
def trim(im):
    """cut thin black bars some Flow stills carry, then crop back to 16:9"""
    h, w = im.shape[:2]; c, r = im.max(2).max(0) > 26, im.max(2).max(1) > 26; x0, x1, y0, y1 = c.argmax(), w - c[::-1].argmax(), r.argmax(), h - r[::-1].argmax()
    if (x0, y0, x1, y1) == (0, 0, w, h) or x1 - x0 < .85 * w or y1 - y0 < .85 * h: return im
    x0, y0, x1, y1 = x0 + 3 * (x0 > 0), y0 + 3 * (y0 > 0), x1 - 3 * (x1 < w), y1 - 3 * (y1 < h); s = min((x1 - x0) / w, (y1 - y0) / h); cw, ch = int(w * s), int(h * s); x, y = x0 + (x1 - x0 - cw) // 2, y0 + (y1 - y0 - ch) // 2; return cv2.resize(im[y:y + ch, x:x + cw], (w, h), interpolation=cv2.INTER_LANCZOS4)
if __name__ == '__main__':
    k, m = int(sys.argv[1]), int(sys.argv[2])
    if len(sys.argv) > 3:                                                        # archival scans
        os.makedirs(V + 'arch/up', exist_ok=True)
        for n in sys.argv[3].split(',')[k::m]:
            o = V + f'arch/up/{n}.jpg'
            if os.path.exists(o): continue
            im = cv2.imread(V + f'arch/{n}.jpg'); d = (im.shape[1] * 3, im.shape[0] * 3); y = cv2.resize(net(im), d, interpolation=cv2.INTER_AREA); cv2.imwrite(o, cv2.addWeighted(y, .6, cv2.resize(im, d, interpolation=cv2.INTER_LANCZOS4), .4, 0), [1, 94]); print(n, flush=True)
        sys.exit()
    for f in sorted(glob.glob(V + 'st/raw/*.jpg'))[k::m]:
        o = V + 'st/up/' + os.path.basename(f)
        if os.path.exists(o): continue
        t = time.time(); im = trim(cv2.imread(f)); w = round(im.shape[1] * 1440 / im.shape[0]); y = cv2.resize(net(im), (w, 1440), interpolation=cv2.INTER_AREA); l = cv2.resize(im, (w, 1440), interpolation=cv2.INTER_LANCZOS4); z = cv2.addWeighted(y, .65, l, .35, 0)
        if w < 2560: z = cv2.resize(z, (2560, round(1440 * 2560 / w)), interpolation=cv2.INTER_LANCZOS4); c = (z.shape[0] - 1440) // 2; z = z[c:c + 1440]
        c = (z.shape[1] - 2560) // 2; cv2.imwrite(o + '.tmp.jpg', z[:, c:c + 2560], [1, 94]); os.rename(o + '.tmp.jpg', o); print(o, round(time.time() - t, 1), flush=True)
