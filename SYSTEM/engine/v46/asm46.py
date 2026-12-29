"""Breathing-pause version: only the changed shots are rendered, every other frame is taken untouched from the approved cut (rd_v1).
asm46.py plan -> prints the pieces | render K M -> renders every M-th new piece from K (rd/n_<first>_<end>.mp4) | enc K M out -> encodes part K of M at 1440p"""
import sys, json, os, bisect, subprocess as sp
sys.path[:0] = ['/home/claude/le2', '/home/claude/v46/code']
import plan46 as P
V = '/home/claude/v46/'; O = json.load(open(V + 'v1/timeline.json')); segs, speech, lines, total = P.build(); FPS = 30; N = int(round(total * FPS - .4)) - 3; HEAD = 9; f = lambda t: int(-(-(t * FPS - 1e-6) // 1))
new = [False] * N; last = {}
for i, s in enumerate(segs): last[s['lid']] = i
for i, s in enumerate(segs):
    l = s['lid']
    if l == 'TRAILER' or l.endswith(('_ch', '_ps')) or (l in P.HERO and last[l] == i): new[f(s['t0']):min(N, f(s['t0'] + s['dur']))] = [True] * (min(N, f(s['t0'] + s['dur'])) - f(s['t0']))
for l in P.CH: q = f(lines[l + '_ch'][0]); new[q - 4:q] = [True] * 4  # the light sweep starts just before the chapter
K = sorted((v[0], round((v[0] - O['lines'][k][0]) * FPS)) for k, v in lines.items() if k in O['lines'] and not k.endswith(('_ch', '_ps')) and k != 'TRAILER') + [(total - P.ENDD, round((total - O['total']) * FPS))]
def shift(n):
    """frames this part moved: every line keeps its own offset; the lead-in of a line belongs to that line"""
    t = n / FPS; s = next(q for q in reversed(segs) if f(q['t0']) <= n); l = s['lid']; return K[-1][1] if l == 'END' else round((lines[l][0] - O['lines'][l][0]) * FPS)
pcs = []; n = 0
while n < N:
    m = n
    if new[n]:
        while m < N and new[m]: m += 1
        pcs.append(('new', n, m, 0))
    else:
        d = shift(n)
        while m < N and not new[m] and shift(m) == d: m += 1
        pcs.append(('old', n, m, n - d))
    n = m
R = V + 'rd/'
def split(a, b, step=120): return [(q, min(b, q + step)) for q in range(a, b, step)]
if __name__ == '__main__':
    c = sys.argv[1]; todo = [q for p in pcs if p[0] == 'new' for q in split(p[1], p[2])]
    if c == 'plan': [print(p) for p in pcs]; print(N, sum(b - a for a, b in todo), 'new frames')
    if c == 'render':
        only = os.environ.get('ONLY'); todo = [q for q in todo if not os.path.exists(R + 'n_%d_%d.mp4' % q)][int(sys.argv[2])::int(sys.argv[3])]
        import make46 as MK
        for a, b in todo: MK.render(MK.segs, MK.ov, R + 'x_%d.mp4' % a, a / FPS + 1e-6, b / FPS + 1e-6); os.replace(R + 'x_%d.mp4' % a, R + 'n_%d_%d.mp4' % (a, b)); print(a, b, flush=True)
    if c in ('enc', 'encr'):  # encr A B out: exact frames of the master, for patch46.py; HEAD = first raw frame of the master
        k, m = int(sys.argv[2]), int(sys.argv[3]); g = lambda q: HEAD + (N - HEAD) * q // m // 60 * 60 if q < m else N; A, B = (g(k), g(k + 1)) if c == 'enc' else (k + HEAD, m + HEAD); SZ = 1920 * 1080 * 3 // 2
        out = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1920x1080', '-r', '30', '-colorspace', 'bt709', '-i', '-', '-vf', 'scale=2560:1440:flags=lanczos,unsharp=5:5:0.45:5:5:0', '-c:v', 'libx264', '-threads', os.environ.get('TH', '2'), '-preset', 'fast', '-crf', '19', '-maxrate', '6.4M', '-bufsize', '12.8M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-g', '60', '-r', '30', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', sys.argv[4]], stdin=sp.PIPE)
        def feed(path, first, cnt):
            p = sp.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-ss', '%.6f' % max(0, (first - .5) / 30), '-i', path, '-frames:v', str(cnt), '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE, bufsize=SZ)
            for i in range(cnt): fr = p.stdout.read(SZ); assert len(fr) == SZ, (path, first, i, cnt); out.stdin.write(fr)
            p.stdout.close(); p.wait()
        for kind, a, b, src in pcs:
            x, y = max(a, A), min(b, B)
            if x >= y: continue
            if kind == 'new':
                for u, v in split(a, b):
                    i, j = max(u, x), min(v, y)
                    if i < j: feed(R + f'n_{u}_{v}.mp4', i - u, j - i)
            else:
                s = src + x - a; e = s + y - x
                while s < e: ch = s // 1230; z = min(e, ch * 1230 + 1230); feed(V + f'rd_v1/c{ch}.mp4', s - ch * 1230, z - s); s = z
        out.stdin.close(); assert out.wait() == 0; print('part', k, A, B)
