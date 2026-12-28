import json,re,sys,glob
from rapidfuzz import fuzz
S='/mnt/project-files/scripts-51-60/full-scripts/'
def lines(v,kind):
    t=open(glob.glob(f'{S}{v}-*/tab-{kind}.md')[0]).read();o=[]
    for m in re.finditer(r'^\*\*([LV]\d+)(?: NEW)?\*\* *(.+)$',t,re.M):
        x=re.sub(r'^[—\- ]*(\*\([^*]*\)\*)?[—\- ]*','',m[2]);clap='[CLAP]' in x;x=re.sub(r'\[[^\]]*\]|\*\([^*]*\)\*|\*\*','',x);o.append((f'{v}:{m[1]}',re.sub(r'\s+',' ',x).strip(),clap))
    return o
N=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower().replace('-',' ').replace('—',' ')).split()
C={"id":"i had","shed":"she had","hed":"he had","theyd":"they had","isnt":"is not"}
def norm(s): return ' '.join(N(s))
def solve(W,L,top=14):
    ws=[(t,n) for t,w in W for n in N(w)]; tok=[w for _,w in ws]; cands=[]
    for id,txt,cl in L:
        T=N(txt);n=len(T);ref=' '.join(T);best=[]
        for i in range(len(tok)):
            b=(0,0)
            if fuzz.ratio(' '.join(T[:3]),' '.join(tok[i:i+3]))<45: continue
            for k in range(max(1,n-3),n+5):
                if i+k>len(tok):break
                s=fuzz.ratio(ref,' '.join(tok[i:i+k]))
                if s>b[0]:b=(s,k)
            if b[0]>=62:best.append((b[0],i,b[1]))
        best.sort(reverse=True);keep=[]
        for c in best:
            if all(abs(c[1]-q[1])>max(2,n//3) for q in keep):keep.append(c)
            if len(keep)>=top:break
        cands.append(sorted(keep,key=lambda c:c[1]))
    # dp monotone
    import bisect
    st=[(0,0.0,None)] # end index, value, chain
    for j,cs in enumerate(cands):
        new=list(st)
        for r,(s,i,k) in enumerate(cs):
            p=max((x for x in st if x[0]<=i),key=lambda x:x[1],default=None)
            if p: new.append((i+k,p[1]+min(s,92)+.05*r,(p[2],(j,i,k,s))))
        d={}
        for x in new:
            if x[0] not in d or d[x[0]][1]<x[1]:d[x[0]]=x
        st=[];m=-1
        for e in sorted(d):
            if d[e][1]>m:st.append(d[e]);m=d[e][1]
    ch=max(st,key=lambda x:x[1])[2];sel=[]
    while ch:sel.append(ch[1]);ch=ch[0]
    return ws,cands,sel[::-1]
def show(name,W,L):
    ws,c,sel=solve(W,L);u=[False]*len(ws);got={}
    pos=0
    for j,i,k,s in sel:
        if i>pos: print('      -- unused',f'{ws[pos][0]:.1f}:',' '.join(w for _,w in ws[pos:i]))
        h=' '.join(w for _,w in ws[i:i+k]);r=norm(L[j][1]);print(f'{L[j][0]} {s:.0f} {ws[i][0]:.2f}',('' if h==r else f'\n        H {h}\n        S {r}'));pos=i+k;got[L[j][0]]=(ws[i][0],ws[i+k-1][0],s,h)
    if pos<len(ws):print('      -- unused tail',' '.join(w for _,w in ws[pos:]))
    print('MISSING',[x[0] for x in L if x[0] not in got]);return got
if __name__=='__main__':
    n=sys.argv[1];m=sys.argv[2];src=sys.argv[3].split(',');W=[]
    if n.startswith('face'):L=[l for v in src for l in lines(v,'facecam')]
    else:L=lines(src[0],'voiceover')
    for f in sys.argv[4].split(','):W+=[w for q in json.load(open(f'/home/claude/w/asr/{f}.{m}.json')) for w in q['w']]
    g=show(n,W,L);json.dump(g,open(f'/home/claude/w/asr/{n}.{m}.sel.json','w'))
