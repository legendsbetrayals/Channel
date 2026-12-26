"""Face cam keyed at native 4K (owner, 20 Dec 2026): HLG->Rec709 once (zscale+hable), key at 3840x2160,
guided-filter edges, hole fill (glasses/teeth never transparent), despill, warm skin, then ONE Lanczos/area scale to 1920x1080.
Outputs two videos: fg_1080.mp4 (colour, premultiplied on black) and al_1080.mp4 (alpha)."""
import numpy as np, cv2, subprocess, sys
cv2.setNumThreads(2)
SRC, OUT, T0, T1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
W4, H4, W, H = 3840, 2160, 1920, 1080
VF = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=bgr24,fps=30'
def key(f):
    b, g, r = [f[..., i].astype(np.int16) for i in range(3)]
    d = g - np.maximum(r, b)
    a = np.clip((48 - d) / 30.0, 0, 1).astype(np.float32)             # soft key at 4K
    guide = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    a = np.nan_to_num(cv2.ximgproc.guidedFilter(guide, a, 4, 1e-4))   # hair-level edges; a uint8 guide with eps 1e-3 gave NaN on flat areas and cut half the face away (video 46)
    hard = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); body = (lab == big).astype(np.uint8)
        ff = body.copy(); m = np.zeros((H4 + 2, W4 + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1)
        holes = (ff == 0)                                               # enclosed background = glasses/teeth: keep opaque
        a[holes] = 1; small = (lab > 0) & (lab != big) & (st[lab, cv2.CC_STAT_AREA] < 4000); a[small] = 0
    a = np.clip(a, 0, 1)
    sp = f.astype(np.float32); r_, b_ = sp[..., 2], sp[..., 0]
    sp[..., 1] = np.minimum(sp[..., 1], (r_ + b_) * 0.535 + 4)          # despill against the R/B average: no yellow-green rim on skin or glasses, navy stays navy
    top = int(np.argmax((a > 0.5).sum(1) > 40))                          # hair zone = first ~250 px (at 1080) under the top of the head
    w = np.clip((top + 640 - np.arange(H4)) / 200, 0.38, 1)[:, None].astype(np.float32)
    cool = np.clip((b_ - r_) / 12, 0, 1) * w; lum = sp @ np.float32([.114, .587, .299])   # green light turned hair highlights teal: make them neutral
    for c, m_ in ((0, .98), (1, .97), (2, 1.0)): sp[..., c] += (lum * m_ - sp[..., c]) * cool
    sp[..., 2] *= 1.03; sp[..., 0] *= 0.98                              # warm skin
    pre = sp * a[..., None]
    pre = cv2.resize(pre, (W, H), interpolation=cv2.INTER_AREA); al = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    return np.clip(pre, 0, 255).astype(np.uint8), np.clip(al * 255, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0), '-i', SRC, '-t', str(T1 - T0), '-vf', VF, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = lambda o, pf, inpf: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', inpf, '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', pf, o], stdin=subprocess.PIPE)
    ef = enc(OUT + '_fg.mp4', 'yuv444p', 'bgr24'); ea = enc(OUT + '_al.mp4', 'gray', 'gray'); n = 0
    while True:
        buf = dec.stdout.read(W4 * H4 * 3)
        if len(buf) < W4 * H4 * 3: break
        fg, al = key(np.frombuffer(buf, np.uint8).reshape(H4, W4, 3))
        ef.stdin.write(fg.tobytes()); ea.stdin.write(al.tobytes()); n += 1
        if n % 150 == 0: print(n, flush=True)
    ef.stdin.close(); ea.stdin.close(); ef.wait(); ea.wait(); print('done', n)
