# Professional 2.5D: clean background plate (far) + rigid subject card (near) in a 3D camera move
import cv2, numpy as np, sys, subprocess
from rembg import new_session, remove
from PIL import Image
W, H = 1920, 1080
def subject_mask(img):
    s = new_session('u2net_human_seg')
    m = np.asarray(remove(Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), session=s, only_mask=True)).astype(np.float32) / 255
    if m.mean() < 0.01:
        s = new_session('isnet-general-use'); m = np.asarray(remove(Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), session=s, only_mask=True)).astype(np.float32) / 255
    m = np.clip((m - 0.15) / 0.7, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 1.2)
def view(src, z, cx, cy, yaw, pitch=0.0):
    h, w = src.shape[:2]; s = max(W / w, H / h) * z
    hw, hh = W / (2 * s), H / (2 * s); x0, y0 = w / 2 + cx * w, h / 2 + cy * h
    srcq = np.float32([[x0 - hw, y0 - hh], [x0 + hw, y0 - hh], [x0 + hw, y0 + hh], [x0 - hw, y0 + hh]])
    dst = np.float32([[0, -yaw * H + pitch * W], [W, yaw * H + pitch * W], [W, H - yaw * H - pitch * W], [0, H + yaw * H - pitch * W]])
    return cv2.getPerspectiveTransform(srcq, dst)
def warp(src, M, interp=cv2.INTER_CUBIC):
    return cv2.warpPerspective(src, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
if __name__ == '__main__':
    full, plate, out, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    move = sys.argv[5] if len(sys.argv) > 5 else 'orbit'
    F = cv2.imread(full); P = cv2.resize(cv2.imread(plate), (F.shape[1], F.shape[0]))
    m = subject_mask(F)
    # difference matte: everything the plate removed = subject (catches held objects)
    dif = cv2.GaussianBlur(np.abs(F.astype(np.float32) - P.astype(np.float32)).max(-1), (0, 0), 2)
    dm = (dif > 28).astype(np.uint8)
    dm = cv2.morphologyEx(dm, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); dm = cv2.morphologyEx(dm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(dm)
    keep = np.zeros_like(dm)
    for k in range(1, n_):
        if st[k, 4] > dm.size * 0.004: keep[lab == k] = 1
    m = np.maximum(m, keep.astype(np.float32))
    # make the subject a SOLID matte: binarize, close gaps, fill all interior holes, then feather only the outer edge
    b = (m > 0.35).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    ff = b.copy(); hh, ww = b.shape; msk = np.zeros((hh + 2, ww + 2), np.uint8)
    cv2.floodFill(ff, msk, (0, 0), 1)                     # paint outside
    b = np.maximum(b, 1 - ff)                             # holes (not reachable from outside) become solid
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(b)
    b2 = np.zeros_like(b)
    for k in range(1, n2):
        if st2[k, 4] > b.size * 0.004: b2[lab2 == k] = 1
    m = cv2.GaussianBlur(cv2.erode(b2, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6)
    cv2.imwrite('/tmp/matte.png', (m * 255).astype(np.uint8))
    Pb = cv2.GaussianBlur(P, (0, 0), 1.6)                      # far plane slightly soft (depth of field)
    rs = np.random.RandomState(4); dust = [(rs.rand() * W, rs.rand() * H, rs.rand() * 2 + 0.6, rs.rand()) for _ in range(70)]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(dur * 30)
    for i in range(n):
        u = i / (n - 1); e = u * u * (3 - 2 * u); v = e - 0.5
        if move == 'orbit':   # slow arc around subject + push in
            Mb = view(Pb, 1.08 + 0.03 * e, v * 0.020, 0, v * 0.020)
            Mf = view(F, 1.08 + 0.09 * e, v * -0.012, v * -0.004, v * 0.012)
        else:                 # straight dolly-in
            Mb = view(Pb, 1.06 + 0.04 * e, 0, 0, 0)
            Mf = view(F, 1.06 + 0.12 * e, 0, -0.004 * e, 0)
        bg = warp(Pb, Mb); fg = warp(F, Mf); mk = warp(m, Mf, cv2.INTER_LINEAR)[..., None]
        fr = fg.astype(np.float32) * mk + bg.astype(np.float32) * (1 - mk)
        # floating dust in front (nearest plane, moves most)
        ov = np.zeros((H, W), np.float32)
        for x, y, r, ph in dust:
            xx = int((x + v * -90 * r + 8 * np.sin(u * 3 + ph * 6)) % W); yy = int((y - u * 25 * r) % H)
            cv2.circle(ov, (xx, yy), int(r), 0.35 + 0.3 * ph, -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.2)[..., None]
        fr = fr + ov * np.array([150, 190, 230]) * 0.5
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
