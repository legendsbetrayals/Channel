import json,re,difflib,num2words
from leak import allp
def n(t):
    t=re.sub(r'(\d),(\d)',r'\1\2',t.lower().replace('’',"'"));t=re.sub(r'\d+',lambda m:' '+num2words.num2words(int(m[0]))+' ',t) if re.search(r'\d',t) else t
    return re.sub(r"[^a-z ]",' ',t.replace("'",'').replace('-',' ')).split()
R={}
for m in('pk','zf'):
    R[m]={};[R[m].update(json.load(open(f'asr/pc.{m}.{p}.json'))) for p in(0,1)]
L={}
for v,p,l,i,k,d,e in allp():L.setdefault((v,p,l),[d,[]])[1].append(f'{v}|{p}|{l}|{i}')
def ops(a,b):return [(o,' '.join(a[i:j]),' '.join(b[k:m]),i==0 or j==len(a)) for o,i,j,k,m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal']
J=lambda s:s.replace(' ','')
for k,(d,ks) in L.items():
    a=n(d['text']);o={m:ops(a,n(' '.join(R[m][x] for x in ks))) for m in R}
    f=lambda x:[y for y in x if difflib.SequenceMatcher(None,J(y[1]),J(y[2])).ratio()<.6]
    P,Z=f(o['pk']),f(o['zf'])
    both=[y for y in P if any(y[1]==z[1] or (y[2] and y[2]==z[2]) for z in Z)]
    ins=[y for y in P+Z if y[0]=='insert' or len(y[2].split())>len(y[1].split())]
    if both or ins:print(*k,'| both',[y[:3] for y in both],'| extra',[y[1:3] for y in ins])
print('--- both recognisers hear the same other word (sounds alike)')
for k,(d,ks) in L.items():
    a=n(d['text']);b={m:n(' '.join(R[m][x] for x in ks)) for m in R};o={m:ops(a,b[m]) for m in R}
    s=[y[:3] for y in o['pk'] if J(y[1])!=J(y[2]) and any(J(y[1])==J(z[1]) and J(y[2])==J(z[2]) for z in o['zf'])]
    # and words neither recogniser found
    miss=set()
    if s:print(*k,s,'|',d['text'][:90])
