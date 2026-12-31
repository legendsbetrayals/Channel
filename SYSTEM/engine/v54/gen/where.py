"""where.py names... : times and chunks where a picture/clip is used"""
import sys;ns=sys.argv[1:];sys.argv=['make54.py','--none'];exec(open('make54.py').read())
import os,glob
have={os.path.basename(f)[:-4] for f in glob.glob('/home/claude/v54/clips/*.mp4')}
for s in segs:
    t=str(s.get('tag') or '')+' '+' '.join(str(v) for k,v in s.items() if k!='shot')
    d=' '.join(str(v) for v in vars(s['shot']).values() if isinstance(v,(str,tuple,list)))[:400] if hasattr(s['shot'],'__dict__') else ''
    for n in ns:
        if n in t or n in d: print(n,round(s['t0'],1),round(s['dur'],1),'chunk',int(s['t0']//41),int((s['t0']+s['dur'])//41), type(s['shot']).__name__, t[:90])
