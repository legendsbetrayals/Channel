import sys; sys.path[:0]=['/home/claude/le2','/home/claude/v54/code']
import plan54 as P, render as RN, re, os
S=P.build()[0]; src=open('/home/claude/v54/code/make54.py').read()
for m in re.findall(r"^RN\.SFXMAP\.update\(.*$",src,re.M):
    try: exec(m,{'RN':RN})
    except Exception as e: print('x',str(e)[:80])
names={e[2] for s in S for e in s['shot'].ev}
miss=sorted(n for n in names if n not in RN.SFXMAP and n!='cine'); print('missing keys',miss)
import inspect; print(inspect.getsource(RN.sfx)[:800])
print({k:v for k,v in RN.SFXMAP.items() if k in names})
