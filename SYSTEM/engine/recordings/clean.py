"""Adobe-cleaned face sound per line: same start and length as the keyed clip; the clap comes back from the camera sound"""
import json,sys,os,numpy as np,soundfile as sf
c=json.load(open('cuts.json'));M=json.load(open('ad/map.json'));SR=48000;E={}
def run(v,T=None):
    d=f'out/{v}/face-audio-clean';os.makedirs(d,exist_ok=True)
    for vv,l,k,o,n,s in M:
        if vv!=v:continue
        if k not in E:E[k]=sf.read(f'ad/e{k+1}.wav',dtype='float32')[0]
        raw=sf.read(f'out/{v}/face-audio-raw/{l}.wav',dtype='float32')[0];x=E[k][o:o+n][:len(raw)].copy();x=np.pad(x,(0,len(raw)-len(x)));f=c[v]['face'][l]
        if f.get('clap'):
            a=int((f['clap_at']-.03-s)*SR);b=min(len(raw),a+int(.45*SR));w=np.zeros(len(raw),np.float32);w[a:b]=1;h=int(.012*SR);w=np.convolve(w,np.hanning(h)/np.hanning(h).sum(),'same').astype(np.float32);x=x*(1-w)+raw*w
        assert len(x)==len(raw)
        sf.write(f'{d}/{l}.wav',x,SR,subtype='PCM_24')
        e=lambda y:np.abs(y[:len(y)//480*480]).reshape(-1,480).mean(1)
        r=np.corrcoef(e(x),e(raw))[0,1];print(v,l,round(len(x)/SR,2),'match %.3f'%r,'<<<' if r<.9 else '')
for v in sys.argv[1:]:run(v)
