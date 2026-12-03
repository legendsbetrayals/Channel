import cv2, numpy as np, sys, subprocess
from parallax import depth
W, H = 1920, 1080
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def render(img, near, u):
    h, w = near.shape
    v = u - 0.5
    z = 1.10 + 0.08 * u                       # slow dolly-in
    bgdx, fgdx = v * 0.010 * w, v * -0.026 * w  # far plane barely moves, near plane counter-moves (orbit feel)
    bgdy, fgdy = 0.0, v * -0.006 * h
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = max(W / w, H / h) * z
    bx = (xx - W / 2) / s + w / 2; by = (yy - H / 2) / s + h / 2
    k = cv2.remap(near, bx, by, cv2.INTER_LINEAR)
    mx = bx - (bgdx + k * (fgdx - bgdx)); my = by - (bgdy + k * (fgdy - bgdy))
    fr = cv2.remap(img, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # 3D orbit: slight perspective yaw
    t = v * 0.035
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[0, -t * H], [W, t * H], [W, H - t * H], [0, H + t * H]])
    return cv2.warpPerspective(fr, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
if __name__ == '__main__':
    src, out, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    img = cv2.imread(src)
    if img.shape[1] < 2400: img = cv2.resize(img, (img.shape[1] * 2, img.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4)
    d = cv2.resize(depth(cv2.resize(img, (img.shape[1] // 2, img.shape[0] // 2))), (img.shape[1], img.shape[0]))
    thr = np.percentile(d, 62)
    near = ss(d, thr - 0.06, thr + 0.06).astype(np.float32)
    near = cv2.GaussianBlur(near, (0, 0), 6)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(dur * 30)
    for i in range(n):
        u = i / (n - 1); u = u * u * (3 - 2 * u)
        p.stdin.write(render(img, near, u).tobytes())
    p.stdin.close(); p.wait()
