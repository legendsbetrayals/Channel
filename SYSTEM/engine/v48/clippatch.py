"""Renders every shot whose moving clip has arrived since the last run: clippatch.py name1 name2 ... -> rd/q_<first>_<end>.mp4 (then splice48.py)."""
import subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import make48 as M
N = 1230
def names(x):
    for y in (x, getattr(x, 'sh', None)):
        if type(y).__name__ == 'Clip': yield y.n
R = []
for s in M.segs:
    if set(names(s['shot'])) & set(sys.argv[1:]):
        a, b = round(s['t0'] * 30), round((s['t0'] + s['dur']) * 30)
        while a < b: e = min(b, (a // N + 1) * N); R.append((a, e)); a = e
print(R, flush=True)
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda r: sp.run(['bash', 'rpatch.sh', *map(str, r)], check=True), R))
