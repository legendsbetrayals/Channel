import json,numpy as np,soundfile as sf
c=json.load(open('cuts.json'));A={s:sf.read(f'a/{s}.wav',dtype='float32')[0] for s in('p1','p2')};SR=48000
L=[(v,l,f) for v in c for l,f in c[v]['face'].items()];parts=[[],[]];M=[];tot=0
for v,l,f in L:
    p=f['pieces'];s=max(0,round((p[0][0]-.10)*30)/30);e=p[-1][1]+.35
    if f.get('clap'):e=max(e,f['clap_at']+.45)
    k=0 if int(v)<=55 else 1;e+=.1;x=A[f['src']][int(round(s*SR)):int(round(e*SR))].copy();n=480;x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    M.append((v,l,k,sum(map(len,parts[k])),len(x),s));parts[k]+=[x,np.zeros(SR//2,np.float32)]
json.dump(M,open('ad/map.json','w'))
for k in(0,1):
    y=np.concatenate(parts[k]);sf.write(f'ad/part{k+1}.wav',y,SR,subtype='PCM_24');print(k+1,len(y)/SR,np.abs(y).max())
