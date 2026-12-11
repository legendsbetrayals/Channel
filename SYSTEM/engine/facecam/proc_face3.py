"""5.8b: process face-cam lines from the ORIGINAL iPhone file in one run; lossless RGBA out at the master's face size.
usage: python3 proc_face3.py <map.json> <source.mov> <outdir> [out_h=1440] [line ids...]"""
import sys, json, os, subprocess, time, numpy as np, cv2
from keyer3 import Keyer, grade, halo_kill
mp, src, outd = sys.argv[1], sys.argv[2], sys.argv[3]; OH = int(sys.argv[4]) if len(sys.argv) > 4 else 1440
X0, X1 = 600, 3240; W = X1 - X0; H = 2160; OW = int(round(W * OH / H / 2)) * 2
M = json.load(open(mp)); ids = sys.argv[5:] or list(M); os.makedirs(outd, exist_ok=True)
VF = f"fps=30,crop={W}:{H}:{X0}:0,zscale=t=linear:npl=1000:p=bt709,format=gbrpf32le"
K = Keyer()
for k in ids:
    if os.path.exists(f'{outd}/{k}.json'): continue
    m = M[k]; t0 = max(0, m['t4k'] - 0.6); dur = m['dur'] + 0.9
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', src, '-t', str(dur), '-vf', VF, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW}x{OH}', '-r', '30', '-i', '-', '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'rgba', f'{outd}/{k}.mkv'], stdin=subprocess.PIPE)
    fb = W * H * 3 * 4; n = 0; ts = time.time(); K.prev_a = None
    while True:
        b = pr.stdout.read(fb)
        if len(b) < fb: break
        a3 = np.frombuffer(b, np.float32).reshape(3, H, W); lin = np.stack([a3[2], a3[0], a3[1]], -1)
        rgb, a, prot = K(lin); rgb = grade(rgb)
        rgba = np.dstack([rgb, a]); out = cv2.resize(rgba, (OW, OH), interpolation=cv2.INTER_AREA)   # scale ONCE, 4K -> master size
        oc, oa = halo_kill(out[..., :3].copy(), out[..., 3].copy()); out = np.dstack([oc, oa])
        enc.stdin.write((out.clip(0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    json.dump(dict(t_start=t0, frames=n, size=[OW, OH]), open(f'{outd}/{k}.json', 'w'))
    print(k, n, 'frames', round((time.time() - ts) / max(n, 1), 2), 's/frame', flush=True)
