import numpy as np, cv2
W, H = 1920, 1080
def key(rgb):
    f = rgb.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    d = g - np.maximum(r, b)
    a = 1 - np.clip((d - 18) / (60 - 18), 0, 1)                 # soft-edge chroma key (green screen)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    hard = (a > 0.5).astype(np.float32)
    hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))   # fill holes (glasses, mic)
    n, lab, st, _ = cv2.connectedComponentsWithStats((hard > 0.5).astype(np.uint8))
    if n > 1: keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); hard = (lab == keep).astype(np.float32)
    a = np.minimum(a, cv2.dilate(hard, np.ones((7, 7), np.uint8)))
    a = cv2.GaussianBlur(a, (0, 0), 1.1)
    sp = np.maximum(0, g - np.maximum(r, b))                     # despill
    out = np.stack([r, g - sp * (0.95), b], -1)
    return out, a
def grade_skin(x):
    # filmic: lift contrast, protect highlights (no blown skin), warm mids, keep brows dark
    x = x / 255.0
    x = np.clip((x - 0.03) / 0.97, 0, 1)
    x = x ** 1.12                                               # deepen mids -> brows/beard visible
    x = 1 - (1 - x) ** 1.06
    x = x * np.array([1.04, 0.99, 0.93])                        # warm skin
    l = x.mean(-1, keepdims=True); x = l + (x - l) * 0.92       # slightly calmer saturation
    hi = np.clip((x - 0.82) / 0.18, 0, 1); x = x - hi * 0.06    # soft highlight roll-off
    return np.clip(x * 255, 0, 255)
def relight(x, A):
    h, w = x.shape[:2]; xx = np.linspace(0, 1, w)[None, :, None]
    fire = np.clip(1.15 - xx * 0.55, 0.6, 1.1)                  # warm key from the brazier (left)
    x = x * (0.82 + 0.25 * fire) * np.array([1.06, 0.98, 0.88])
    edge = cv2.GaussianBlur(A, (0, 0), 6); rim = np.clip(A - cv2.erode(A, np.ones((15, 15), np.uint8)), 0, 1)
    x = x + rim[..., None] * np.array([60, 36, 16]) * (1 - xx) * 0.45   # warm rim on left edge
    x = x + rim[..., None] * np.array([14, 24, 42]) * xx * 0.35         # cool moon rim on right edge
    return np.clip(x, 0, 255)
SET = None
def comp(fr_rgb, z=1.0, cx=0.5, cy=0.45, t=0.0):
    global SET
    if SET is None:
        s = cv2.cvtColor(cv2.imread('/home/claude/v41/set_ger.png'), cv2.COLOR_BGR2RGB)
        SET = cv2.resize(s, (W, int(W * s.shape[0] / s.shape[1])), interpolation=cv2.INTER_AREA)
    rgb, A = key(fr_rgb)
    subj = relight(grade_skin(rgb), A)
    bg = cv2.resize(SET, (W, H)).astype(np.float32)
    bg = cv2.GaussianBlur(bg, (0, 0), 4) * (0.8 + 0.06 * np.sin(t * 7.3) * np.sin(t * 2.1))   # defocused set, fire flicker
    out = subj * A[..., None] + bg * (1 - A[..., None])
    e = A * (1 - A) * 4; out = out * (1 - e[..., None] * 0.35) + cv2.GaussianBlur(bg, (0, 0), 14) * e[..., None] * 0.35
    yy, xx = np.mgrid[0:H, 0:W]; vg = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.6, 0, 1) ** 1.8
    out = out * (1 - 0.55 * vg[..., None])
    M = cv2.getRotationMatrix2D((W * cx, H * cy), 0, z); M[0, 2] += (0.5 - cx) * W; M[1, 2] += (0.5 - cy) * H * 0.2
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    global LASTA
    LASTA = cv2.warpAffine(A.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return np.clip(out, 0, 255).astype(np.uint8)
