"""voice clarity (G25/X01): on 100 ms word windows, voice above music+effects"""
import numpy as np
z=np.load('/home/claude/v48/au/levels.npz');n=min(len(z[k]) for k in z)//2*2;p=lambda k:np.sqrt((z[k][:n].reshape(-1,2)**2).mean(1));v,f,m=p('v'),p('f'),p('m');sp=z['sp'][:n].reshape(-1,2).min(1)>.6
ref=np.percentile(v[sp],85);k=sp&(v>ref*10**(-12/20));d=lambda a,b:20*np.log10(a/(b+1e-6))
b=d(v,np.hypot(f,m))[k];print('windows',k.sum(),'bed>=10dB %.1f%%'%((b>=10).mean()*100),'min %.1f'%b.min(),'under6',int((b<6).sum()),'fx>=10 %.1f%%'%((d(v,f)[k]>=10).mean()*100),'median music',np.median(d(v,m)[k]).round(1), 'median fx',np.median(d(v,f)[k]).round(1))
i=np.where(k)[0];print('worst at',[round(x*.1,1) for x in i[np.argsort(b)[:12]]])
