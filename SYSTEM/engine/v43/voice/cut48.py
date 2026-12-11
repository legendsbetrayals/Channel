import json,numpy as np,soundfile as sf
cuts=[(84.84,87.04),(376.44,377.34),(495.94,497.44),(90.65,97.72),(283.68,287.52),(395.11,401.99),(514.56,518.44)]
cuts=sorted(cuts)
a,sr=sf.read('audio/arr48.wav')
keep=[];t=0.0
for s,e in cuts: keep.append((t,s)); t=e
keep.append((t,len(a)/sr)); f=int(0.012*sr); parts=[]
for s,e in keep:
    seg=a[int(s*sr):int(e*sr)].copy(); r=np.linspace(0,1,f)[:,None]
    if s>0: seg[:f]*=r
    if e<len(a)/sr: seg[-f:]*=r[::-1]
    parts.append(seg)
o=np.concatenate(parts); sf.write('audio/voice48_clean.wav',o,sr,subtype='PCM_24')
def m(x):
    sh=0
    for s,e in cuts:
        if x>=e: sh+=e-s
        elif x>s: return s-sh
    return x-sh
W=json.load(open('arr48_words.json'))
W2=[dict(w,s=round(m(w['s']),3),e=round(m(w['e']),3)) for w in W if not any(s<=w['s']<e for s,e in cuts)]
json.dump(W2,open('words48_clean.json','w'))
A=json.load(open('/tmp/align48.json')); S=json.load(open('sentences.json')); out=[]
for s in S:
    s2=dict(s)
    if s['id'] in A['first']:
        s2['ws']=round(m(W[A['first'][s['id']]]['s']),3); s2['we']=round(m(W[A['last'][s['id']]]['e']),3)
    out.append(s2)
json.dump(out,open('sentences48.json','w'),indent=0)
json.dump({'cuts':cuts,'source':'_work/arr2/01-27.wav (48 kHz)'},open('audio/cuts48.json','w'))
print(len(a)/sr,'->',len(o)/sr, 'unaligned:',[s['id'] for s in out if 'ws' not in s])
