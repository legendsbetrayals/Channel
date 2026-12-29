"""leak test: does a kept piece hold anything he did not mean to keep?
A cut edge inside sound   B piece holding a spoken marker   C each piece transcribed ALONE by two recognisers, joined and compared with the script   D very short pieces"""
import json,re,sys,numpy as np,soundfile as sf,difflib,importlib,os
from multiprocessing import Pool
from edgefix import lev
c=json.load(open('cuts.json'));SR=48000
def allp():
    for v in c:
        for part in('v','f'):
            for l,d in (c[v]['face'].items() if part=='f' else [(l,d) for l,d in c[v].items() if l!='face']):
                E=d.get('edges') or [[a,b,.05] for a,b in d['pieces']]
                for i,e in enumerate(E):yield v,part,l,i,len(E),d,e
def src(d,a):
    return (('vo53b',1000) if a>=1000 else('vo53a',0)) if d['src']=='vo53' else (d['src'],0)
def edges():
    for v,p,l,i,n,d,(a,b,r) in allp():
        s,o=src(d,a);q=lev(s);A,B=int((a-o)*200),int((b-o)*200);L=q[A:B].max()
        pre=q[max(0,A-10):A+4];post=q[B-2:B+10]     # 50 ms outside each edge
        room=np.percentile(q[max(0,A-600):B+600],8)-L
        t=max(-37,room+10)
        fa=not any(max(pre[k:k+4])-L<t for k in range(len(pre)-3));fb=not any(max(post[k:k+4])-L<t for k in range(len(post)-3))
        if fa or fb or b-a<.75:yield v,p,l,f'{i+1}/{n}',round(a-o,2),round(b-o,2),'START IN SOUND' if fa else '','END IN SOUND' if fb else '','SHORT' if b-a<.75 else '',d['text'][:110]
if __name__=='__main__':
    for x in edges():print(*x)
