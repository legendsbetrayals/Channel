"""Face cam keyed at native 4K (owner, 20 Dec 2026): HLG->Rec709 once (zscale+hable), key at 3840x2160,
guided-filter edges, hole fill (glasses/teeth never transparent), despill, warm skin, then ONE Lanczos/area scale to 1920x1080.
Outputs two videos: fg_1080.mp4 (colour, premultiplied on black) and al_1080.mp4 (alpha)."""
import numpy as np, cv2, subprocess, sys
from numba import njit
cv2.setNumThreads(1)
W4, H4, W, H = 3840, 2160, 1920, 1080
VF = 'fps=30,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=bgr24'
def screen(f, d):
    """local colour and strength of the empty green screen, smooth over the whole frame"""
    s = cv2.resize(f, (W4 // 16, H4 // 16), interpolation=cv2.INTER_AREA).astype(np.float32); e = cv2.resize(d.astype(np.float32), (W4 // 16, H4 // 16), interpolation=cv2.INTER_AREA)
    m = cv2.erode((e > np.percentile(e, 90) * .58).astype(np.float32), np.ones((5, 5))); av = lambda x: float((x * m).sum() / (m.sum() + 1e-5)); b = lambda x: cv2.GaussianBlur(x, (0, 0), 9); w = b(m) + .003
    up = lambda x: cv2.resize(x, (W4, H4), interpolation=cv2.INTER_LINEAR)
    return up(np.dstack([(b(s[..., i] * m) + .003 * av(s[..., i])) / w for i in range(3)])), up((b(e * m) + .003 * av(e)) / w)
def glasses_zone(body):
    """the strip just outside the head, at eye height, where the clear frame can stick out past the face"""
    b = cv2.resize(body, (body.shape[1] // 8, body.shape[0] // 8), interpolation=cv2.INTER_AREA); rows = np.where((b > 0).sum(1) > 12)[0]; z = np.zeros(b.shape, np.float32)
    if len(rows) == 0: return np.zeros(body.shape, np.float32)
    t = rows[0]; y0, y1 = t + 24, min(b.shape[0], t + 100); core = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (21, 21))); z[y0:y1] = cv2.dilate(core, cv2.getStructuringElement(2, (29, 29)))[y0:y1]
    return cv2.resize(cv2.GaussianBlur(z, (0, 0), 2.5), (body.shape[1], body.shape[0]), interpolation=cv2.INTER_LINEAR)
def solid(a, q, holes):
    """videos 51-60: the screen shines on his shoulder and on the glossy side arm of his glasses. Anything well inside him stays solid:
    (1) weak green further than ~11 px from real screen, (2) flat, wide holes (the side arm; a gap seen through a lens is upright)"""
    sc = cv2.morphologyEx((q > .62).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    core = (cv2.dilate(sc, cv2.getStructuringElement(2, (23, 23))) == 0) & (q < .60); a[core] = 1
    h = (holes & (a < .93)).astype(np.uint8); h = cv2.morphologyEx(h, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(h, 8)
    for i in range(1, n):
        x, y, w, t, ar = st[i]
        if t <= 64 and w >= 1.4 * t or ar < 90: a[y:y + t, x:x + w][lab[y:y + t, x:x + w] == i] = 1
    return core
def box(f):
    """where he is: everything outside is empty screen, so the slow steps only run inside it"""
    s = f[::16, ::16].astype(np.int16); m = (s[..., 1] - np.maximum(s[..., 0], s[..., 2]) < 60).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2: return 0, H4, 0, W4
    x, y, w, h, _a = st[1 + np.argmax(st[1:, 4])]; p = 6
    return max(0, y - p) * 16, H4, max(0, x - p) * 16, min(W4, (x + w + p) * 16)
@njit(cache=True, fastmath=True)
def colour(f, a, gb, mix, w):
    """one pass over the pixels: take the screen colour out of see-through pixels, despill, neutral hair light, warm skin, premultiply"""
    h, wd = a.shape; o = np.zeros((h, wd, 3), np.float32)
    for y in range(h):
        for x in range(wd):
            al = a[y, x]
            if al <= 0: continue
            b, g, r = np.float32(f[y, x, 0]), np.float32(f[y, x, 1]), np.float32(f[y, x, 2])
            if al < .98 and al > .02 and mix[y, x] > 0:
                k = mix[y, x]; v = max(al, np.float32(.12)); t = 1 - al
                b = b * (1 - k) + k * min(max((b - t * gb[y, x, 0]) / v, 0), 255); g = g * (1 - k) + k * min(max((g - t * gb[y, x, 1]) / v, 0), 255); r = r * (1 - k) + k * min(max((r - t * gb[y, x, 2]) / v, 0), 255)
            g = min(g, (r + b) * np.float32(.535) + 4)                 # despill against the R/B average: no yellow-green rim on skin or glasses, navy stays navy
            c = min(max((b - r) / 12, 0), 1) * w[y]                    # green light turned hair highlights teal: make them neutral
            if c > 0: l = np.float32(.114) * b + np.float32(.587) * g + np.float32(.299) * r; b += (l * np.float32(.98) - b) * c; g += (l * np.float32(.97) - g) * c; r += (l - r) * c
            o[y, x, 0] = b * np.float32(.98) * al; o[y, x, 1] = g * al; o[y, x, 2] = r * np.float32(1.03) * al
    return o
@njit(cache=True)
def seethrough(a, d, gd, f, gb, holes, z, lab, drop):
    """clear lens and rim over the screen get their real see-through amount; dark parts (temple arm, mouth) stay solid; specks are dropped. q: how much pure screen is in the pixel"""
    h, w = a.shape; q = np.zeros((h, w), np.float32); mix = np.zeros((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            p = d[y, x] / max(gd[y, x], np.float32(60)); q[y, x] = p; c = min(max((np.float32(.80) - p) / np.float32(.42), 0), 1)
            if holes[y, x]:
                lit = min(max((f[y, x, 1] / max(gb[y, x, 1], np.float32(1)) - np.float32(.55)) / np.float32(.20), 0), 1); a[y, x] = max(a[y, x], c, 1 - lit)
            a[y, x] = max(a[y, x], c * z[y, x])
            if p > .12: mix[y, x] = max(z[y, x], np.float32(holes[y, x]))
            if drop[lab[y, x]]: a[y, x] = 0
    return q, mix
def key(f, crop=True):
    full = f; Y0, Y1, X0, X1 = box(f) if crop else (0, H4, 0, W4)
    d0 = full[..., 1].astype(np.int16) - np.maximum(full[..., 2], full[..., 0]); gb, gd = screen(full, d0); gb, gd = gb[Y0:Y1, X0:X1], gd[Y0:Y1, X0:X1]; f = full[Y0:Y1, X0:X1]; h4, w4 = f.shape[:2]
    d = d0[Y0:Y1, X0:X1]
    a = np.clip((48 - d) / 30.0, 0, 1).astype(np.float32)             # soft key at 4K
    guide = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    a = np.nan_to_num(cv2.ximgproc.guidedFilter(guide, a, 4, 1e-4))   # hair-level edges; a uint8 guide with eps 1e-3 gave NaN on flat areas and cut half the face away (video 46)
    hard = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); body = (lab == big).astype(np.uint8)
        ff = body.copy(); m = np.zeros((h4 + 2, w4 + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1)
        holes = (ff == 0); z = glasses_zone(body); drop = np.array([k > 0 and k != big and st[k, cv2.CC_STAT_AREA] < 4000 for k in range(n)])
        q, mix = seethrough(a, d, gd, f, gb, holes, z, lab, drop)      # the same rule whether the rim closes a loop or not, so nothing flips on and off
    if n > 1: solid(a, q, holes)
    a = np.clip(a, 0, 1)
    top = int(np.argmax((a > 0.5).sum(1) > 40))                          # hair zone = first ~250 px (at 1080) under the top of the head
    w = np.clip((top + 640 - np.arange(h4)) / 200, 0.38, 1).astype(np.float32)
    if n < 2: mix = np.zeros_like(a)
    pre = colour(f, a, gb, mix, w)
    P, A = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8); z = (slice(Y0 // 2, Y1 // 2), slice(X0 // 2, X1 // 2)); sz = (w4 // 2, h4 // 2)
    P[z] = np.clip(cv2.resize(pre, sz, interpolation=cv2.INTER_AREA), 0, 255); A[z] = np.clip(cv2.resize(a, sz, interpolation=cv2.INTER_AREA) * 255, 0, 255)
    return P, A
if __name__ == '__main__':
    SRC, OUT, T0, T1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '1', '-ss', str(T0), '-i', SRC, '-t', str(T1 - T0), '-vf', VF, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = lambda o, pf, inpf: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', inpf, '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                                                '-c:v', 'libx264', '-preset', 'medium', '-threads', '2', '-crf', '10', '-pix_fmt', pf, o], stdin=subprocess.PIPE)
    ef = enc(OUT + '_fg.mp4', 'yuv444p', 'bgr24'); ea = enc(OUT + '_al.mp4', 'gray', 'gray'); n = 0
    while True:
        buf = dec.stdout.read(W4 * H4 * 3)
        if len(buf) < W4 * H4 * 3: break
        fg, al = key(np.frombuffer(buf, np.uint8).reshape(H4, W4, 3))
        ef.stdin.write(fg.tobytes()); ea.stdin.write(al.tobytes()); n += 1
        if n % 150 == 0: print(n, flush=True)
    ef.stdin.close(); ea.stdin.close(); ef.wait(); ea.wait(); print('done', n)
