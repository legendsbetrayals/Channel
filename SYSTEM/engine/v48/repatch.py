"""Renders again every shot that shows one of the named pictures, or belongs to one of the named lines (L035 or L035:2 = second shot): repatch.py volga L035:2 ..."""
import sys, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import make48 as M
N = 1230; R = set(); k = {}
for s in M.segs:
    i = k[s['lid']] = k.get(s['lid'], -1) + 1
    n = {str(getattr(x, a, '')) for x in (s['shot'], getattr(s['shot'], 'sh', None)) if x is not None for a in ('n', 'name')}
    if n & set(sys.argv[1:]) or s['lid'] in sys.argv[1:] or f"{s['lid']}:{i}" in sys.argv[1:]:
        a, b = round(s['t0'] * 30), round((s['t0'] + s['dur']) * 30)
        while a < b: e = min(b, (a // N + 1) * N); R.add((a, e)); a = e
R = sorted(R); print(len(R), sum(b - a for a, b in R), R, flush=True)
if __name__ == '__main__' and '-n' not in sys.argv:
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda r: sp.run(['bash', 'rpatch.sh', *map(str, r)], check=True), R))
