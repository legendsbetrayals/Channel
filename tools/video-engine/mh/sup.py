import subprocess, os, time, sys
C = sys.argv[1]
while True:
    r = subprocess.run(['python3', 'ready.py'], capture_output=True, text=True).stdout.split('\n')
    todo = [int(l.split()[0]) for l in r if l.endswith('READY') and l.split()[0].lstrip('-').isdigit() and int(l.split()[0]) >= 0]
    left = [l for l in r if l and l.split()[0].lstrip('-').isdigit() and int(l.split()[0]) >= 0 and not l.endswith('DONE')]
    if not left: print('ALL DONE', flush=True); break
    if not todo: time.sleep(30); continue
    s = todo[0]; o = f'v2/{C}/{s:04d}.mp4'
    ok = subprocess.run(['python3', 'ch.py', C, str(s), str(s + 10), f'v2/{C}/tmp_{s}.mp4'], capture_output=True, text=True)
    if ok.returncode == 0: os.rename(f'v2/{C}/tmp_{s}.mp4', o); print(time.strftime('%H:%M'), 'done', s, flush=True)
    else: print('FAIL', s, ok.stderr[-400:], flush=True); time.sleep(20)
