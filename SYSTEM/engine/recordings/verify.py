import sys,json,numpy as np
m=sys.argv[1];part=int(sys.argv[2]);npt=int(sys.argv[3])
sys.argv=['x',m,'','',"1"]
import asr,soundfile as sf
from align import toks
from rapidfuzz import fuzz
C=json.load(open('cuts.json'));A={};bad=[];T=[(v,l,d) for v in C for k in ('vo','face') for l,d in ((C[v].get('face',{}) if k=='face' else {a:b for a,b in C[v].items() if a!='face'}).items())]
def load(s):
    if s not in A:A[s]=sf.read(f'a/{s}.wav',dtype='float32')[0]
    return A[s]
o={}
for n,(v,l,d) in enumerate(T):
    if n%npt!=part:continue
    x=[]
    for s,e in d['pieces']:
        f=d['src']
        if f=='vo53':f,s,e=('vo53b',s-1000,e-1000) if s>=1000 else ('vo53a',s,e)
        x.append(load(f)[int(s*48000):int(e*48000)])
    x=np.concatenate(x);x=x/np.abs(x).max()*.5;z=np.zeros(24000,np.float32);x=np.r_[z,x,z]
    x=np.convolve(x,np.hanning(7)/np.hanning(7).sum(),'same')[::3].astype(np.float32)
    h=' '.join(w for _,w in asr.words(x));a,b=toks(h),toks(d['text'])
    o[f"{v}:{'F' if d['src'] in('p1','p2') else ''}{l}"]=dict(h=h,t=d['text'],full=fuzz.ratio(' '.join(a),' '.join(b)),first=fuzz.ratio(a[0],b[0]) if a else 0,last=fuzz.ratio(a[-1],b[-1]) if a else 0,again='again' in a and 'again' not in b)
json.dump(o,open(f'asr/ver.{m}.{part}.json','w'))
