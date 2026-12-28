"""second pass on every edge: soft first sounds (s, f, h, th) are quieter than the cutter's threshold, and two lines can follow each other within 0.1 s"""
import json,sys,numpy as np,soundfile as sf
c=json.load(open('cuts.json'));A={};Q={}
def lev(s):
    if s not in Q:
        x=sf.read(f'a/{s}.wav',dtype='float32')[0];Q[s]=20*np.log10(np.abs(x[:len(x)//240*240]).reshape(-1,240).max(1)+1e-6)   # 5 ms steps
    return Q[s]
def edge(src,s,e,TH):
    q=lev(src);i,j=int(s*200),int(e*200);L=q[i:j].max();t=L-TH
    # start: back to the first 30 ms of quiet
    k=i+8
    while k>i-60 and k>6 and q[k-6:k].max()>=t:k-=1
    if k<=i-60:k=i-60+int(np.argmin(np.convolve(q[i-60:i+4],np.ones(4)/4,'same')));wk=1
    else:wk=0
    s2=(k-3)/200
    # end: forward to the first 40 ms of quiet
    m=max(i+10,j-28)
    while m<j+60 and m+8<len(q) and q[m:m+8].max()>=t:m+=1
    if m>=j+60:m=j;wk+=2
    r=m+8
    while r<m+40 and r<len(q) and q[r]<t:r+=1
    return s2,m/200,min(.09,(r-m)/200-.01),wk
if __name__=='__main__':
    n=0;W=[]
    for v in c:
        for l,f in [(l,f) for l,f in c[v].items() if l!='face']:
            P=f['pieces'];F=[]
            for p in P:
                s,e=p;src=f['src'];o=0
                if src=='vo53':src,o=('vo53b',1000) if s>=1000 else('vo53a',0)
                a,b,r,w=edge(src,s-o,e-o,40);W+=[(v,l,round(s,2),round(a+o-s,3),round(b+r+o-e,3),w)] if w or abs(a+o-s)>.12 or b+r+o-e<-.06 else []
                F.append([round(a+o,3),round(b+o,3),round(r,3)])
            for x,y in zip(F,F[1:]):
                if y[0]<x[1]:print('OVERLAP',v,l,x,y)
            f['edges']=F;n+=len(F)
    print(n,len(W));[print(*w) for w in W if w[5] or w[4]<-.06]
    json.dump(c,open('cuts2.json','w'),indent=1,ensure_ascii=False)
    print('FACE')
    for v in c:
        for l,f in c[v]['face'].items():
            for i,p in enumerate(f['pieces']):
                a,b,r,w=edge(f['src'],*p,34)
                if p[0]-a>.06 or w or (b-p[1]>.03):print(v,l,i,p,'lead %.3f'%(p[0]-a),'tail %.3f'%(b-p[1]),w,'key lead' if i==0 else '')
