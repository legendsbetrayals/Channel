"""Re-encodes only the changed stretches of a finished master: cuts the encoded parts at their own keyframes, swaps the changed stretch, joins, adds the mix.
patch46.py old.mp4 out.mp4 A-B A-B ... (whole-video frame numbers)"""
import sys, subprocess as sp, os, bisect
from concurrent.futures import ThreadPoolExecutor
V = '/home/claude/v46/'; R = V + 'rd/'; old, out = sys.argv[1:3]; C = [tuple(map(int, x.split('-'))) for x in sys.argv[3:]]
pk = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', old], capture_output=True, text=True).stdout.split(); pk = [q.split(',') for q in pk]; N = len(pk); kf = sorted(round(float(t) * 30) for t, f in pk if 'K' in f) + [N]
Z = []
for a, b in sorted(C):
    a, b = kf[bisect.bisect_right(kf, a) - 1], kf[bisect.bisect_left(kf, b)]
    if Z and a <= Z[-1][1]: Z[-1][1] = max(b, Z[-1][1])
    else: Z.append([a, b])
cuts = sorted({x for z in Z for x in z} - {0, N}); print('again:', Z, sum(b - a for a, b in Z), 'frames', flush=True)
for f in os.listdir(R):
    if f.startswith(('s_', 'y_')): os.remove(R + f)
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', old, '-map', '0:v', '-c', 'copy', '-f', 'segment', '-segment_frames', ','.join(map(str, cuts)), '-reset_timestamps', '1', R + 's_%03d.mp4'], check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda z: sp.run(['python3', V + 'code/asm46.py', 'encr', str(z[0]), str(z[1]), R + 'y_%d.mp4' % z[0]], check=True, env=dict(os.environ, TH='1')), Z))
bd = [0] + cuts + [N]; new = {a for a, _ in Z}; nf = lambda f: int(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
L = [R + ('y_%d.mp4' % a if a in new else 's_%03d.mp4' % i) for i, a in enumerate(bd[:-1])]
for f, a, b in zip(L, bd, bd[1:]): assert nf(f) == b - a, (f, nf(f), a, b)
open(R + 'lp.txt', 'w').write(''.join(f"file '{f}'\n" for f in L))
sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', R + 'lp.txt', '-ss', '0.3', '-i', V + 'au/v46_mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-cutoff', '18000', '-movflags', '+faststart', '-shortest', out], check=True); print('frames', nf(out), 'of', N)
