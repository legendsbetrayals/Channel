"""cleaned face sound says the same words as the camera sound? (Adobe can change or drop a soft word) args: videos"""
import sys,glob,difflib,re
V=sys.argv[1:];sys.argv=['asr.py','zf','','','2'];s=open('asr.py').read();ns={'__name__':'x'};exec(s[:s.rfind('if __name__')],ns)
import numpy as np
T=lambda p:' '.join(w[1] for w in ns['words'](np.concatenate([np.zeros(4800,'f4'),ns['load'](p),np.zeros(4800,'f4')])))
k=0
for v in V:
    for p in sorted(glob.glob(f'out/{v}/face-audio-clean/*.wav')):
        a,b=T(p.replace('clean','raw')).split(),T(p).split();k+=1
        d=[(' '.join(a[i:j]),' '.join(b[m:n])) for o,i,j,m,n in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal' and difflib.SequenceMatcher(None,''.join(a[i:j]),''.join(b[m:n])).ratio()<.6]
        if d:print(v,p[-8:-4],d)
print(k,'clips')
