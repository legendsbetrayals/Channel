import sys,subprocess,numpy as np,re,soundfile as sf
# cap internal silences (>-40dB, >=0.3s) to target length; keep 0.08 lead, 0.15 tail
def run(src,dst,target=0.38):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ar','48000','-ac','1','/tmp/t.wav'],check=True)
    a,sr=sf.read('/tmp/t.wav')
    log=subprocess.run(['ffmpeg','-i','/tmp/t.wav','-af','silencedetect=n=-40dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]
    en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    dur=len(a)/sr; segs=[];cur=0.0
    for s,e in zip(st,en):
        if s<0.05: cur=max(0,e-0.08); continue
        if e>=dur-0.02: segs.append((cur,min(dur,s+0.15))); cur=None; break
        if e-s>target:
            mid=(s+e)/2; segs.append((cur,s+target/2)); cur=e-target/2
    if cur is not None: segs.append((cur,dur))
    out=[]
    for s,e in segs:
        seg=a[int(s*sr):int(e*sr)].copy(); f=int(0.01*sr)
        seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); out.append(seg)
    o=np.concatenate(out); sf.write(dst,o,sr)
    print(src,round(dur,2),'->',round(len(o)/sr,2))
for f in sys.argv[1:]: run(f,'tight/'+f.replace('.mp3','.wav'))
