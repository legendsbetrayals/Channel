import json
P={m:{**json.load(open(f'asr/ver.{m}.0.json')),**json.load(open(f'asr/ver.{m}.1.json'))} for m in('pk','zf')}
n=0
for k,a in P['pk'].items():
    b=P['zf'][k];g=lambda x:x['full']>=93 and x['first']>=60 and x['last']>=60 and not x['again']
    if g(a) and g(b):continue
    n+=1;print(k,round(a['full']),round(b['full']),'<<',a['t'],'\n   pk',a['h'],'\n   zf',b['h'].lower())
print(len(P['pk']),'lines, flagged',n)
