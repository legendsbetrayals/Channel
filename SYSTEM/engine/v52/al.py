import json,soundfile as sf,numpy as np
A=json.load(open('/home/claude/v52/cuts.json'));B=json.load(open('/tmp/nv/cuts.json'));LN=json.load(open('/home/claude/v52/timeline.json'))['lines']
order=sorted(LN,key=lambda l:LN[l][0]);V='/home/claude/v52/'
db=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def rd(p): a,s=sf.read(p,dtype='float32');a=a if a.ndim==1 else a.mean(1);assert s==48000;return a
def env(a,h=480): return 20*np.log10(np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1))+1e-7)
def lag(x,seg,guess,r=20000):
    "position in x where seg fits best"
    lo=max(0,guess-r);w=x[lo:guess+r+len(seg)];n=1<<int(np.ceil(np.log2(len(w)+len(seg))));c=np.fft.irfft(np.fft.rfft(w,n)*np.conj(np.fft.rfft(seg,n)),n)[:len(w)-len(seg)];k=int(c.argmax());y=w[k:k+len(seg)];return lo+k,float((y*seg).sum()/np.sqrt((y**2).sum()*(seg**2).sum()+1e-12)),float(np.sqrt((y**2).sum()/(seg**2).sum()))
if __name__=='__main__':
  for l in A:
    if 'pieces' not in A[l]: continue
    a,b=A[l]['pieces'],B[l]['pieces']
    if len(a)!=len(b): print(l,'PIECES differ');continue
    o,n=rd(f'{V}voice/{l}.wav'),rd(f'/tmp/nv/{l}.wav')
    for i,(p,q) in enumerate(zip(a,b)):
        early=p[0]-q[0]; late=q[1]-p[1]
        if early>.02 or late>.02:
            pos=int((sum(y-x for x,y in a[:i])+ (.05 if i==0 else .2))*48000); m=int(.3*48000); seg=o[pos+m:pos+m+int(.8*48000)]; k,c,g=lag(n,seg,pos+m); off=(pos+m-k)/48000   # new file starts at old start + off
            e=env(n);lev=np.percentile(e,90); head=n[:max(0,int(-off*48000))] if i==0 else n[0:0]
            prev=order[order.index(l)-1];gap=LN[l][0]-LN[prev][1]
            st=next(j for j,x in enumerate(e) if x>lev-30)*.01
            print(l,i,'early %.3f late %.3f'%(early,late),'off %.3f corr %.3f gain %.2f'%(off,c,g),'| first sound at %.2f in new = %.3f vs old start; head levels'%(st,st+off),[round(x-lev) for x in env(head,960)] if len(head)>960 else '', '| prev',prev,'gap %.2f'%gap)
