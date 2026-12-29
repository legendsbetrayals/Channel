import sys,json
m,part=sys.argv[1],int(sys.argv[2]);sys.argv=['asr.py',m,'','','1'];src_=open('asr.py').read();i=src_.find("if __name__");
ns={'__name__':'x'};exec(src_[:src_.rfind('\na=')] if i<0 and '\na=' in src_ else src_[:i] if i>0 else src_,ns)
import numpy as np,soundfile as sf
from leak import allp,src
O={};A={}
for k,(v,p,l,i,n,d,(a,b,r)) in enumerate(allp()):
    if k%2!=part:continue
    s,o=src(d,a);x=sf.read(f'a/{s}.wav',start=int((a-o-.01)*48000),stop=int((b-o+min(r,.09))*48000),dtype='float32')[0]
    x=np.concatenate([np.zeros(14400,'f4'),x,np.zeros(14400,'f4')]);x=np.convolve(x,np.hanning(7)/np.hanning(7).sum(),'same')[::3].astype('f4')
    O[f'{v}|{p}|{l}|{i}']=' '.join(w[1] for w in ns['words'](x))
json.dump(O,open(f'asr/pc.{m}.{part}.json','w'))
