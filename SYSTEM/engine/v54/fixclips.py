"""fixclips.py: birds = closer on the keep with mist over the hills; blindfold and turn_head = the red of the dress taken down to dark (the script says a dark dress)"""
import cv2, numpy as np, subprocess as sp
V = '/home/claude/v54/'
def run(n, f):
    c = cv2.VideoCapture(V + f'clips_orig/{n}.mp4'); W, H = int(c.get(3)), int(c.get(4))
    o = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', V + f'clips/{n}.mp4'], stdin=sp.PIPE)
    while True:
        ok, i = c.read()
        if not ok: break
        o.stdin.write(f(i, W, H).astype(np.uint8).tobytes())
    o.stdin.close(); assert o.wait() == 0
def birds(i, W, H):
    z = 1.7; w, h = int(W / z), int(H / z); x = int(W * .13); g = cv2.resize(i[:h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    g = np.clip(g * 1.12 - cv2.GaussianBlur(g, (0, 0), 1.6) * .12, 0, 255); y = np.linspace(0, 1, H)[:, None, None]; a = np.clip((y - .60) / .18, 0, 1) * .82
    return g * (1 - a) + np.array([196, 200, 204], np.float32) * a
def red(i, W, H):
    q = cv2.cvtColor(i, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = q[..., 0], q[..., 1], q[..., 2]
    m = (((h < 5) | (h > 170)) & (s > 120)).astype(np.float32); m[:int(H * .28)] = 0; m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5))), (0, 0), 3)
    q[..., 1] = s * (1 - .85 * m); q[..., 2] = v * (1 - .35 * m); return cv2.cvtColor(np.clip(q, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
import sys
for n in sys.argv[1:] or ['birds', 'blindfold', 'turn_head']: run(n, birds if n == 'birds' else red)
