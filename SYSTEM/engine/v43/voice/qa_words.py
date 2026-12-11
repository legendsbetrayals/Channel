import json,re,difflib
W=json.load(open('arr_words_z.json')); S=json.load(open('sentences.json'))
num={'4th':'fourth','1814':'eighteen fourteen','60,000':'sixty thousand'}
def norm(t):
    t=t.lower()
    return re.findall(r"[a-z']+",t)
bad=[]
for s in S:
    if not s['src'] in ('V','T'): continue
    ws=[w for w in W if w['s']>=s['s']-0.05 and w['s']<s['e']]
    heard=[w['w'].lower() for w in ws]; want=norm(s['text'])
    r=difflib.SequenceMatcher(None,want,heard).ratio()
    extra=len(heard)-len(want)
    # first word check
    first_ok = bool(heard) and (heard[0][:3]==want[0][:3] if want else True)
    if r<0.7 or extra>=3 or not first_ok:
        bad.append((s['id'],round(r,2),extra,first_ok,s['text'][:60],' '.join(heard)[:80]))
for b in bad: print(b)
print(len(bad),'flagged of',sum(1 for s in S if s['src'] in 'VT'))
