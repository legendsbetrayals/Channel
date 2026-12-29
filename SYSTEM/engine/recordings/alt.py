import json,re,difflib,sys
c=json.load(open('cuts.json'))
N=lambda w:re.sub(r"[^a-z0-9]",'',w.lower())
Q=[('51','f','L090'),('51','v','L064'),('52','v','L040'),('52','v','L042'),('52','v','L046'),('52','v','L071'),('52','v','L074'),('52','v','L080'),('53','v','L073'),('54','v','L056'),('54','v','L068'),('54','f','L072'),('54','v','L081'),('55','v','L022'),('55','f','L010'),('56','f','L031'),('56','f','L092'),('57','f','L010'),('59','f','L040'),('53','f','L115'),('57','f','L056'),('58','f','L044')]
for v,p,l in Q:
    d=(c[v]['face'] if p=='f' else c[v])[l];s=d['src'];o=0
    if s=='vo53':s,o=('vo53b',1000) if d['pieces'][0][0]>=1000 else ('vo53a',0)
    a=[N(w) for w in d['text'].split()];print('\n##',v,p,l,d['text'],'| kept',[[round(x-o,1),round(y-o,1)] for x,y in d['pieces']])
    for m in('pk','zf'):
        W=[(w[0],N(w[1])) for q in json.load(open(f'asr/{s}.{m}.json')) for w in q['w']];n=len(a);h=[]
        k=0
        while k<len(W):
            g=[w[1] for w in W[k:k+n]];r=difflib.SequenceMatcher(None,a,g,autojunk=False);bl=[b for b in r.get_matching_blocks() if b.size]
            cov=sum(b.size for b in bl)/n
            if cov>=.35 and bl[0].b==0:
                h.append((W[k][0],round(cov,2),' '.join(w[1] for w in W[k:k+bl[-1].b+bl[-1].size+1])));k+=bl[-1].b+bl[-1].size
            else:k+=1
        for x in h:print('  ',m,*x)
