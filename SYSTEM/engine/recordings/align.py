"""Global alignment of a recording to its script: every spoken word gets a script position; restarts jump back; the last take of every word wins."""
import json,re,sys,numpy as np
from num2words import num2words
from rapidfuzz import fuzz
from match import lines
def toks(s):
    s=s.lower().replace('’',"'");o=[]
    s=re.sub(r"(\d),(\d)",r"\1\2",s)
    s=re.sub(r"\bmi ?(5|six|6|five|v|phi)\b",lambda m:'m i '+{'5':'five','v':'five','phi':'five','6':'six'}.get(m[1],m[1]),s)
    s=re.sub(r"\bkgb('?s)?\b",'k g b',s);s=re.sub(r"\bcia\b",'c i a',s);s=re.sub(r"\bfbi\b",'f b i',s);s=re.sub(r"\bbc\b",'b c',s)
    s=re.sub(r"'d\b",' had',s) ;s=re.sub(r"'ll\b",' will',s);s=re.sub(r"'ve\b",' have',s);s=re.sub(r"\bcan't\b|\bcannot\b",'can not',s);s=re.sub(r"\bwon't\b",'will not',s);s=re.sub(r"n't\b",' not',s);s=re.sub(r"\b(he|she|it|there|that|who|what)'s\b",r'\1 is',s);s=re.sub(r"'re\b",' are',s);s=re.sub(r"i'm",'i am',s)
    for w in re.sub(r"[^a-z0-9 ]",lambda m:'' if m[0]=="'" else ' ',s).split():
        m=re.match(r'^(\d+)(st|nd|rd|th)?$',w)
        if m:
            n=int(m[1]);x=num2words(n,to='ordinal') if m[2] else (num2words(n,to='year') if 1100<=n<2000 else num2words(n));o+=re.sub(r'[^a-z ]',' ',x.replace(' and ',' ')).split()
        else:o.append(w)
    return o
def align(W,L):
    """W [[t,word]], L [(id,text,clap)] -> spoken tokens with script position"""
    st=[(l,k) for l,(i,t,c) in enumerate(L) for k,_ in enumerate(toks(t))];S=[w for i,t,c in L for w in toks(t)]
    sp=[(j,w) for j,(t,x) in enumerate(W) for w in toks(x)];P=len(S);T=len(sp)
    uniq={};E=np.zeros((T,P),np.float32)
    for a,(j,w) in enumerate(sp):
        if w not in uniq:
            c=np.array([min(2.4,(100-fuzz.ratio(w,s))/100*3.2) if w!=s else -.35 for s in S],np.float32);uniq[w]=c
        E[a]=uniq[w]
    INS=1.0;DEL=1.1;JB=1.3;big=1e9
    # state: position of last matched script token (index+1), 0 = none
    D=np.full(P+1,big,np.float32);D[0]=0;B=np.zeros((T,P+1),np.int32);idx=np.arange(P+1)
    for a in range(T):
        prev=D
        best=np.full(P+1,big,np.float32);bp=np.zeros(P+1,np.int32)
        for d in range(1,7): # advance from q=p-d  (d-1 script words skipped)
            c=np.full(P+1,big,np.float32);c[d:]=prev[:-d]+(d-1)*DEL;m=c<best;best[m]=c[m];bp[m]=(idx-d)[m]
        # restart: from any q in [p, p+70]
        c=np.full(P+1,big,np.float32);arg=np.zeros(P+1,np.int32)
        for d in range(0,70):
            v=np.full(P+1,big,np.float32);v[:P+1-d]=prev[d:]+JB+d*.004;m=v<c;c[m]=v[m];arg[m]=(idx+d)[m]
        m=c<best;best[m]=c[m];bp[m]=arg[m]
        # long forward jump (line not read)
        cm=np.minimum.accumulate(prev);k=np.maximum.accumulate(np.where(prev==cm,idx,0));v=np.full(P+1,big,np.float32);v[7:]=cm[:-7]+7;kk=np.zeros(P+1,np.int32);kk[7:]=k[:-7]
        m=v<best;best[m]=v[m];bp[m]=kk[m]
        nw=np.full(P+1,big,np.float32);nw[1:]=best[1:]+E[a]
        ins=prev+(0.45 if sp[a][1]=='again' else INS);m=ins<=nw;nw[m]=ins[m];bp[m]=-1
        B[a]=bp;D=nw
    p=int(np.argmin(D));path=[0]*T
    for a in range(T-1,-1,-1):
        if B[a][p]==-1:path[a]=-1
        else:path[a]=p-1;p=int(B[a][p])
    # last take wins, walking backwards
    need=P;keep=[False]*T
    for a in range(T-1,-1,-1):
        if path[a]>=0 and path[a]<need:keep[a]=True;need=path[a]
        elif path[a]==-1: keep[a]=None
    return S,st,sp,path,keep
def runs(W,L):
    S,st,sp,path,keep=align(W,L);n=len(sp);out={i:[] for i,_,_ in L}
    # an unmatched word is kept only when both neighbours are kept and in the same run and line
    a=0;cur=None
    while a<n:
        if keep[a] is True:
            l=st[path[a]][0]
            if cur and cur['l']==l and cur['last']<path[a] and all(keep[x] is None and sp[x][1]!='again' for x in range(cur['a1']+1,a)):cur['a1']=a;cur['last']=path[a]
            else:
                cur=dict(l=l,a0=a,a1=a,last=path[a]);out[L[l][0]].append(cur)
        elif keep[a] is False:cur=None
        a+=1
    res={}
    for i,r in out.items():res[i]=[(sp[q['a0']][0],sp[q['a1']][0]) for q in r]
    return res,sp,keep
if __name__=='__main__':
    n,m,src,f=sys.argv[1:5];W=[w for q in json.load(open(f'asr/{f}.{m}.json')) for w in q['w']]
    L=[l for v in src.split(',') for l in lines(v,'facecam' if n=='face' else 'voiceover')]
    r,sp,keep=runs(W,L);used=set()
    for (i,t,c) in L:
        for a,b in r[i]:used|=set(range(a,b+1))
    pos=0
    for (i,t,c) in L:
        rr=r[i]
        if rr and rr[0][0]>pos:print('   --',f'{W[pos][0]:.1f}',' '.join(w for _,w in W[pos:rr[0][0]]))
        h=' || '.join(' '.join(w for _,w in W[a:b+1]) for a,b in rr);same=toks(h.replace('||',''))==toks(t)
        for x in range(1,len(rr)):
            if rr[x][0]>rr[x-1][1]+1:print('   -- (inside)',' '.join(w for _,w in W[rr[x-1][1]+1:rr[x][0]]))
        print(i,f'{W[rr[0][0]][0]:.2f}' if rr else 'MISSING',f'x{len(rr)}','ok' if same else f'\n      H {h}\n      S {t}')
        if rr:pos=rr[-1][1]+1
    print('   -- tail',' '.join(w for _,w in W[pos:]))
    json.dump(r,open(f'asr/{n if n=="face" else "vo"+src}.{m}.runs.json','w'))
