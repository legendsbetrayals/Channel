import plan53 as P, os, numpy as np
r=P.build(); segs,speech,lines,total=r
print(len(segs),'segs total',round(total/60,2),'min')
st={f[:-4] for f in os.listdir('../st/up')}; cl={f[:-4] for f in os.listdir('../clips')}
from collections import Counter,defaultdict
use=defaultdict(list)
for s in segs:
    sh=s['shot']; 
    for o in (sh,getattr(sh,'sh',None)):
        n=getattr(o,'n',None)
        if isinstance(n,str): use[n].append((s['lid'],type(o).__name__,round(s['dur'],1)))
print('missing',{n:v for n,v in use.items() if n not in st})
print('noclip',[ (n,v) for n,v in use.items() if any(x[1] in('Clip','Movie') for x in v) and n not in cl])
print('unused',sorted(st-set(use)))
print('>2 uses',{n:v for n,v in use.items() if len(v)>2})
print('long',[(s['lid'],type(s['shot']).__name__,round(s['dur'],1)) for s in segs if s['dur']>6.2])
print('short',[(s['lid'],round(s['dur'],2)) for s in segs if s['dur']<.9])
d=[s['dur'] for s in segs]; print('median',np.median(d))
f=sum(s['dur'] for s in segs if s.get('face')); print('face',round(f/total,3), 'types',Counter(type(s['shot']).__name__ for s in segs))
