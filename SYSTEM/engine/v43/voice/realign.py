import json,re,difflib
W=json.load(open('arr_words_z.json')); S=json.load(open('sentences.json'))
NUM={'4th':['fourth'],'1814':['eighteen','fourteen'],'60,000':['sixty','thousand'],'1804':['eighteen','oh','four'],'18':['eighteen'],'1812':['eighteen','twelve'],'12th':['twelfth'],'1st,':['first'],'1st':['first'],'1815':['eighteen','fifteen'],'xviii':['eighteenth']}
seq=[];owner=[]
for s in S:
    if s['src'] not in ('V','T'): continue
    for tok in s['text'].lower().split():
        t=tok.strip('.,?!"')
        ws=NUM.get(t) or re.findall(r"[a-z']+",t)
        for w in ws: seq.append(w); owner.append(s['id'])
heard=[w['w'].lower() for w in W]
sm=difflib.SequenceMatcher(None,seq,heard,autojunk=False)
first={};last={};matched=set()
for a,b,n in sm.get_matching_blocks():
    for k in range(n):
        sid=owner[a+k]; wi=b+k; matched.add(wi)
        first.setdefault(sid,wi); last[sid]=wi
# unmatched runs in heard = possible false starts
runs=[];cur=[]
for i in range(len(heard)):
    if i not in matched: cur.append(i)
    else:
        if len(cur)>=3: runs.append(cur)
        cur=[]
for r in runs: print('UNMATCHED', round(W[r[0]]['s'],2), round(W[r[-1]]['e'],2), ' '.join(heard[i] for i in r))
out=[]
for s in S:
    if s['id'] in first:
        s2=dict(s); s2['ws']=round(W[first[s['id']]]['s'],3); s2['we']=round(W[last[s['id']]]['e'],3); out.append(s2)
    else: out.append(dict(s))
json.dump(out,open('sentences_timed.json','w'),indent=0)
miss=[s['id'] for s in S if s['src'] in 'VT' and s['id'] not in first]; print('missing',miss)
