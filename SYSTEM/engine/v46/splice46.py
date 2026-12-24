"""Puts the waiting patches q_<first>_<end>.mp4 into the 1230-frame chunks, one encode per chunk, 3 chunks at once. Later patches win where two overlap."""
import glob, os, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
R = '/home/claude/v46/rd/'; N = 1230; SZ = 1920 * 1080 * 3 // 2; todo = {}
for p in glob.glob(R + 'q_*.mp4'): a, b = map(int, os.path.basename(p)[2:-4].split('_')); todo.setdefault(a // N, []).append((a, b, p))
def rd(p): return sp.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE, bufsize=SZ)
def chunk(c):
    P = sorted(todo[c]); base = rd(f'{R}c{c}.mp4'); src = {}
    out = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', '30', f'{R}c{c}n.mp4'], stdin=sp.PIPE)
    for i in range(N):
        f = base.stdout.read(SZ); assert len(f) == SZ or c == 10, (c, i)
        if len(f) < SZ: break
        for a, b, p in P:
            if a <= c * N + i < b:
                if p not in src: src[p] = rd(p)
                g = src[p].stdout.read(SZ); assert len(g) == SZ, (p, i); f = g
        out.stdin.write(f)
    out.stdin.close(); assert out.wait() == 0; os.replace(f'{R}c{c}n.mp4', f'{R}c{c}.mp4')
    for a, b, p in P: os.replace(p, f'{R}used_{os.path.basename(p)}')
    print(f'chunk {c}:', [(a, b) for a, b, _ in P], flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(chunk, sorted(todo)))
