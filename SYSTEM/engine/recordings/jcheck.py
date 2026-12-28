import json,sys,re,difflib
sys.argv=['x']+sys.argv[1:]
from match import *
import num2words
n=lambda t:re.sub(r"[^a-z0-9' ]",' ',t.lower().replace('’',"'").replace('-',' ')).split()
c=json.load(open('cuts.json'))
for v in sys.argv[1:]:
    h=[w for q in json.load(open(f'asr/j{v}.json')) for w in q['w']];H=[n(w[1]) for w in h];HT=[(w[0],x) for w,xs in zip(h,H) for x in xs]
    S=[(l,x) for l in c[v] if l!='face' for x in n(c[v][l]['text'])]
    a=[x for _,x in S];b=[x for _,x in HT];print('==',v,len(a),len(b))
    for o,i,j,k,m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if o!='equal':print(S[min(i,len(S)-1)][0],round(HT[min(k,len(HT)-1)][0],1),o,' '.join(a[i:j]),'=>',' '.join(b[k:m]))
