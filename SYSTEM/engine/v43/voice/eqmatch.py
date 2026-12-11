import numpy as np,soundfile as sf,subprocess,glob
def spec(a,sr):
    from numpy.fft import rfft
    n=4096; w=np.hanning(n); acc=np.zeros(n//2+1); k=0
    for i in range(0,len(a)-n,n//2):
        x=a[i:i+n]
        if np.sqrt(np.mean(x**2))<0.01: continue
        acc+=np.abs(rfft(x*w))**2; k+=1
    return acc/max(k,1)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/home/claude/v43/vo.wav','-t','240','-ar','48000','-ac','1','/tmp/ref.wav'])
r,sr=sf.read('/tmp/ref.wav'); R=spec(r,sr)
fr=np.fft.rfftfreq(4096,1/sr)
bands=[63,100,160,250,400,630,1000,1600,2500,4000,6300,10000,14000]
files=sorted(glob.glob('tight/n*.wav'))
N=sum(spec(sf.read(f)[0],sr) for f in files)
def band(S,c):
    m=(fr>c/1.26)&(fr<c*1.26); return 10*np.log10(S[m].mean()+1e-20)
d=[band(R,c)-band(N,c) for c in bands]; d=np.array(d); d-=np.median(d)
d=np.clip(d,-8,8); d[0]=min(d[0],0); print(dict(zip(bands,np.round(d,1))))
entries=';'.join(f'entry({c},{g:.1f})' for c,g in zip(bands,d))
for f in files:
    o=f.replace('tight/','tight/eq_')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f"firequalizer=gain_entry='{entries}',loudnorm=I=-16:TP=-1.5:LRA=7",'-ar','48000',o],check=True)
print('ok')
