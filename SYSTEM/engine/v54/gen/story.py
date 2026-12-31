import sys; sys.path.insert(0,'/home/claude/v54/code')
import plan54 as P
S,sp,L,T=P.build()
for l in L:
    ss=[s for s in S if s['lid']==l]
    print(f"{l} {L[l][0]:.1f}-{L[l][1]:.1f} B{P.BEAT.get(l,0)} |", ' '.join(q[-1] if isinstance(q[-1],str) else str(q) for q in P.WT.get(l,[]))[:400])
    print('    ', ' / '.join(f"{type(s['shot']).__name__}:{getattr(s['shot'],'n','')}@{s['t0']-L[l][0]:.1f}" for s in ss))
