import sys, os, json
sys.argv = ['ch.py', 'ch310']
exec(open('ch.py').read().split("if __name__")[0])
need = {}
for (t0, t1, fn), sh in zip(SH, CFG['shots']):
    nm = sh[2] if sh[1] == 'v' else (sh[4] if sh[1] == 'arc' and not sh[4].endswith('.jpg') else None)
    for c in range(int(t0 // 10) * 10, int(t1 // 10) * 10 + 10, 10):
        need.setdefault(c, set())
        if nm: need[c].add(nm)
out = []
for c in sorted(need):
    if c >= DUR: continue
    miss = [n for n in need[c] if not os.path.exists(f'clips/{n}.mp4')]
    done = os.path.exists(f'v2/ch310/{c:04d}.mp4')
    out.append((c, miss, done))
if '-l' in sys.argv[0:] or True:
    for c, m, d in out: print(c, 'DONE' if d else ('READY' if not m else 'wait:' + ','.join(m)))
print('DUR %.1f' % DUR)
