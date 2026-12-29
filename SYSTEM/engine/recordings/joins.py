"""every join between two pieces of one line: raw words at the join (raw transcript) + words said twice in a row, also across lines"""
import json,re
c=json.load(open('cuts.json'));from leak import src
N=lambda w:re.sub(r"[^a-z0-9]",'',w.lower())
W={}
def raw(s):
    if s not in W:W[s]=[(w[0],N(w[1])) for q in json.load(open(f'asr/{s}.pk.json')) for w in q['w']]
    return W[s]
z={}
for p in(0,1):z.update(json.load(open(f'asr/pc.zf.{p}.json')))
for v in c:
    for p in('v','f'):
        prev=None
        for l,d in (c[v]['face'].items() if p=='f' else [(l,d) for l,d in c[v].items() if l!='face']):
            n=len(d['pieces']);T=[[N(w) for w in z.get(f'{v}|{p}|{l}|{i}','').split()] for i in range(n)];f=[w for t in T for w in t]
            s=[N(w) for w in d['text'].replace('-',' ').split()]
            for i in range(n-1):
                A,B=d['pieces'][i],d['pieces'][i+1]
                cnt=any(T[i] and T[i+1] and T[i][-k:]==T[i+1][:k] for k in(1,2,3))
                dot=len(T[i]) and 0
                if B[0]-A[1]>1.2 or cnt:print('JOIN',v,p,l,f'{i+1}|{i+2}','gap %.1f'%(B[0]-A[1]),'DOUBLE' if cnt else '',' '.join(T[i][-4:]),'|',' '.join(T[i+1][:4]))
            for i in range(len(f)-1):
                for k in(1,2,3):
                    g=f[i:i+k]
                    if len(g)==k and g==f[i+k:i+2*k] and not any(s[j:j+2*k]==g+g for j in range(len(s))):print('TWICE',v,p,l,' '.join(g),'|',d['text'][:80])
            if prev and s and prev[1][-1]==s[0]:print('SCRIPT REPEAT ACROSS LINES',v,p,prev[0],l,s[0])
            prev=(l,s)
