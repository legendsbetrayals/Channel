import cv2, numpy as np, onnxruntime as ort, sys, subprocess
SESS = None
def depth(img):
    global SESS
    if SESS is None: SESS = ort.InferenceSession('/home/claude/mh/models/midas_small.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img, (256, 256)).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = SESS.run(None, {SESS.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    return cv2.GaussianBlur(d, (0, 0), 3)
def render(img, d, u, W=1920, H=1080, move=(0.035, 0.012), zoom=(1.08, 1.16)):
    # u in [0,1]; near pixels move more (inverse-depth MiDaS: larger = nearer)
    h, w = d.shape; z = zoom[0] + (zoom[1] - zoom[0]) * u
    dx = (u - 0.5) * move[0] * w; dy = (u - 0.5) * move[1] * h
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = w / (W * z); sy = h / (H * z)
    bx = (xx - W / 2) * sx + w / 2; by = (yy - H / 2) * sy + h / 2
    dd = cv2.remap(d.astype(np.float32), bx, by, cv2.INTER_LINEAR)
    k = (dd - 0.35)
    mx = bx - dx * k; my = by - dy * k
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
if __name__ == '__main__':
    src, out, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    img = cv2.imread(src); d = depth(img)
    big = cv2.resize(img, (img.shape[1] * 2, img.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4) if img.shape[1] < 2000 else img
    d2 = cv2.resize(d, (big.shape[1], big.shape[0]))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(dur * 30)
    for i in range(n):
        u = i / (n - 1); u = u * u * (3 - 2 * u)
        p.stdin.write(render(big, d2, u).tobytes())
    p.stdin.close(); p.wait()
    cv2.imwrite(out.replace('.mp4', '_depth.jpg'), (d * 255).astype(np.uint8))
