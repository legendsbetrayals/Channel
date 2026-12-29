"""every spoken 'again' in the raw recordings against the kept pieces: kept inside a piece? line taken just BEFORE a marker (a rejected take)?"""
import json,re
c=json.load(open('cuts.json'));from leak import allp,src
P={}
for v,p,l,i,n,d,(a,b,r) in allp():
    s,o=src(d,a);P.setdefault(s,[]).append((a-o,b-o,v,p,l,i,n,d['text']))
N=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
import os
for s in sorted(P):
    if s.startswith('gen'):continue
    P[s].sort();W=[(w[0],w[1],N(w[1])) for q in json.load(open(f'asr/{s}.pk.json')) for w in q['w']]
    A=[k for k,w in enumerate(W) if w[2] in('again','agan','gain','agin','against')];print('==',s,len(A),'agains')
    for k in A:
        t=W[k][0];inside=[x for x in P[s] if x[0]-.15<=t<x[1]-.05]
        bef=[x for x in P[s] if x[1]<=t+.4 and t-x[1]<4]
        if inside:x=inside[-1];print('INSIDE',x[2],x[4],f'{x[5]+1}/{x[6]}',t,'|',' '.join(w[1] for w in W[max(0,k-6):k+7]))
        elif bef:
            x=bef[-1];w1=[w[2] for w in W if x[1]-2.5<w[0]<x[1]];w2=[w[2] for w in W[k+1:k+13]];tx=[N(w) for w in x[7].split()]
            # what is said after the marker: the same line again?
            sm=len(set(w2)&set(w1))
            if sm>=2:print('BEFORE',x[2],x[4],f'{x[5]+1}/{x[6]}',round(x[1],2),t,'| kept ends:',' '.join(w1),'| after:',' '.join(w2[:10]))
