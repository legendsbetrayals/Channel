import sys; sys.path.insert(0,'/home/claude/v54/code')
import plan54 as P
S,sp,L,T=P.build(); print('total',round(T/60,2),len(S))
import collections
d=sorted(s['dur'] for s in S); print('median',d[len(d)//2])
for s in S:
    if s['dur']>6.2 or s['dur']<.7: print(s['lid'],round(s['t0'],1),round(s['dur'],2),type(s['shot']).__name__,getattr(s['shot'],'n',''))
n=collections.Counter(getattr(s['shot'],'n','') for s in S if type(s['shot']).__name__ in('Still','Clip')); print([k for k in n.items() if k[1]>2])
f=[s for s in S if s.get('face')]; print('face',round(sum(s['dur'] for s in f)/T,3),len(f)); print(sorted({P.stand and getattr(s['shot'],'n','') for s in S if type(s['shot']).__name__=='Still'} - {x[:-4] for x in __import__('os').listdir(P.UP)}))
print('chap',[ (k,round(v[0],1)) for k,v in L.items() if k[0] in '#~%T'])
