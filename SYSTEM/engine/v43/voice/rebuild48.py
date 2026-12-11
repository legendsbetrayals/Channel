import json,re,difflib,numpy as np,soundfile as sf
W=json.load(open('arr48_words.json')); S=json.load(open('sentences.json'))
NUM={'4th':['fourth'],'1814':['eighteen','fourteen'],'60,000':['sixty','thousand'],'1804':['eighteen','oh','four'],'18':['eighteen'],'1812':['eighteen','twelve'],'12th':['twelfth'],'1st,':['first'],'1st':['first'],'1815':['eighteen','fifteen'],'1813':['eighteen','thirteen'],'1793':['seventeen','ninety','three'],'31st,':['thirty','first'],'6th,':['sixth'],'14th,':['fourteenth'],'7th,':['seventh'],'48':['forty','eight']}
seq=[];owner=[]
for s in S:
    for tok in s['text'].lower().split():
        t=tok.strip('.,?!"')
        for w in (NUM.get(t) or re.findall(r"[a-z']+",t)): seq.append(w); owner.append(s['id'])
heard=[w['w'].lower() for w in W]
sm=difflib.SequenceMatcher(None,seq,heard,autojunk=False)
first={};last={};matched=set()
for a,b,n in sm.get_matching_blocks():
    for k in range(n): sid=owner[a+k]; first.setdefault(sid,b+k); last[sid]=b+k; matched.add(b+k)
# restart detection: unmatched runs >=3 words, or the cue word "again" not in the script, followed by a repeat
runs=[];cur=[]
for i in range(len(heard)+1):
    if i<len(heard) and i not in matched: cur.append(i)
    else:
        if cur: runs.append(cur)
        cur=[]
print('UNMATCHED RUNS:')
for r in runs:
    if len(r)>=2 or heard[r[0]]=='again': print(round(W[r[0]]['s'],2),round(W[r[-1]]['e'],2),' '.join(heard[i] for i in r))
json.dump({'first':first,'last':last},open('/tmp/align48.json','w'))
