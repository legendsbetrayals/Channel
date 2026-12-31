"""patch.py [--list] L036:0 chapters clips:a,b ... : re-renders only those shots as q_<first>_<end>.mp4 for splice53.py (2 at a time)"""
import json, sys, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import make54 as M
S = M.segs; want = set(); A = [a for a in sys.argv[1:] if a != '--list']; by = {}
for i, s in enumerate(S): by.setdefault(s['lid'], []).append(i)
for a in A:
    if a == 'chapters': want |= {i for i, s in enumerate(S) if type(s['shot']).__name__ == 'Chapter'}
    elif a[0] == '@': want |= {i for i, s in enumerate(S) if s['t0'] <= float(a[1:]) < s['t0'] + s['dur']}
    else:
        l, _, n = a.partition(':'); want |= set(by[l]) if n == '' else {by[l][int(n)]}
J = []; N = 1230
for i in sorted(want):
    a, b = round(S[i]['t0'] * 30), round((S[i]['t0'] + S[i]['dur']) * 30)
    while a < b: e = min(b, (a // N + 1) * N); J.append((a, e)); a = e
print(sorted(want), J, sum(b - a for a, b in J), flush=True)
def go(j):
    a, b = j; o = f'/home/claude/v54/rd/q_{a}_{b}.mp4'; t = o.replace('q_', 'tmp_q_')
    r = sp.run(['python3', 'make54.py', str((a + .2) / 30), str((b + .2) / 30), t], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-600:]
    import cv2, os; n = int(cv2.VideoCapture(t).get(7)); assert n == b - a, (j, n); os.replace(t, o); print('ok', j, flush=True)
if '--list' not in sys.argv:
    with ThreadPoolExecutor(3) as ex: list(ex.map(go, J))
