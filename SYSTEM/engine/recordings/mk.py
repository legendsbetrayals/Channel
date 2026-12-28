import sys,json,re
sys.argv=['x']
import numpy as np
from build import *
W=lambda f:[w for q in json.load(open(f'asr/{f}.pk.json')) for w in q['w']]
TX53=[p.strip() for p in open('/mnt/project-files/scripts-51-60/Video 53 Anne Boleyn - AI voiceover script.txt').read().split('\n') if p.strip()]
out={}
def times(w,pairs): return [(w[a][0],w[b][0],w[a-1][0] if a else None,w[b+1][0] if b+1<len(w) else None) for a,b in pairs]
for v in (51,52,53,54,55):
    w=W(f'vo{v}');L=lines(v,'voiceover')
    if v==53:L=[(i,p,c) for (i,t,c),p in zip(L,TX53)]
    r,sp,k=A.runs(w,L);out[v]={}
    if v==51:
        # L077: the first full take is the only one that ends on "his name."
        a=next(i for i,(t,x) in enumerate(w) if t>=628.3);b=next(i for i in range(a,a+20) if w[i][1].startswith('name'));r['51:L077']=[(a,b)]
        for l in ('51:L006',):r[l]=[(min(p[0] for p in r[l]),max(p[1] for p in r[l]))] if 0 else r[l]
    if v==54:
        a,b=r['54:L056'][0]
        while w[b][1].lower() in('and',):b-=1
        r['54:L056'][0]=(a,b)
    if v==53:
        S={0:Src('vo53a'),1:Src('vo53b')}
    else:S={0:Src(f'vo{v}')}
    for i,t,c in L:
        P=[];gap=.45
        for ta,tb,tp,tn in times(w,r[i]):
            o=1000 if v==53 and ta>=1000 else 0
            if tp is not None and tp<o:tp=None
            if tn is not None and o==0 and tn>=1000 and v==53:tn=None
            q=S[1 if o else 0].cut(ta-o,tb-o,None if tp is None else tp-o,None if tn is None else tn-o,gap);P+=[[x+o,y+o] for x,y in q]
        if not P:print('MISSING',i,t);continue
        out[v][i.split(':')[1]]=dict(src=f'vo{v}',text=t,pieces=pad(P,0,0))
# face
w=W('pp');Q=[q for q in json.load(open('asr/pp.pk.json')) if q['w']];F={0:Src('p1'),1:Src('p2')}
L=[l for v in range(51,61) for l in lines(v,'facecam')];ws,cd,sel=solve(w,L);EXT={'57:L085':2195.0,'55:L081':1748.4}
g={L[j][0]:(ws[i][0],ws[i+k-1][0]) for j,i,k,s in sel};g['55:L078']=(1724.7,1725.5)
for i,t,c in L:
    if i not in g:print('MISSING FACE',i);continue
    a,b=g[i];b=EXT.get(i,b);ch=[q for q in Q if q['e']>a-.05 and q['s']<b+.1]
    if i=='51:L027':pass
    o=1000 if a>=1000 else 0;S=F[1 if o else 0];s0,e0=ch[0]['s']-o,ch[-1]['e']-o
    P=S.cut(ch[0]['w'][0][0]-o,ch[-1]['w'][-1][0]-o,ch[0]['s']-o-1.0,None,.32)
    v,l=i.split(':');d=dict(src='p2' if o else 'p1',text=t,clap=c,pieces=pad(P,0,0),heard=' '.join(x for q in ch for _,x in q['w']))
    if c:
        e=P[-1][1];nx=min([q['s']-o for q in Q if q['s']-o>e+.75]+[e+9]);x=S.a[int((e-.02)*SR):int(min(e+2.2,nx-.05)*SR)];h=np.abs(x);n=len(h)//48;m=h[:n*48].reshape(n,48).max(1);k=int(np.argmax(m));d['clap_at']=round(e-.02+k/1000,3);d['clap_peak']=round(float(m[k]),3)
    out.setdefault(int(v),{}).setdefault('face',{})[l]=d
json.dump(out,open('cuts.json','w'),indent=0)
for v in range(51,61):
    for l,d in out[v]['face'].items():
        print(v,l,d['src'],d['pieces'][0][0],d['pieces'][-1][1],len(d['pieces']),('CLAP %.2f after, pk %.2f'%(d['clap_at']-d['pieces'][-1][1],d['clap_peak'])) if d['clap'] else '', '' if fuzz.ratio(norm(d['heard']),norm(d['text']))>96 else d['heard'])
