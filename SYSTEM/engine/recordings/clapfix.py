import json,numpy as np,soundfile as sf
c=json.load(open('cuts.json'));A={s:sf.read(f'a/{s}.wav',dtype='float32') for s in('p1','p2')}
for v in c:
  for l,f in c[v]['face'].items():
    if not f.get('clap'): continue
    x,r=A[f['src']];e=f['pieces'][-1][1];i0=int((e-.3)*r);w=np.abs(x[i0:int((e+2.2)*r)])
    h=r//200;n=len(w)//h;p=w[:n*h].reshape(n,h).max(1)
    pre=np.array([np.abs(x[i0+k*h-int(.1*r):i0+k*h-int(.01*r)]).max() for k in range(n)])
    j=p/(pre+.01)*np.sqrt(p);k=int(j.argmax());k2=k+int(p[k:k+6].argmax())
    t=e-.3+k2*h/r
    print(v,l,'end',round(e,2),'old',f['clap_at'],'new',round(t,3),'pk',round(float(p[k2]),2))
    f['clap_at']=round(t,3);f['clap_peak']=round(float(p[k2]),3)
json.dump(c,open('cuts.json','w'),indent=1,ensure_ascii=False)
