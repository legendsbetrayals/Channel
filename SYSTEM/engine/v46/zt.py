"""Second ASR (zipformer): splits on silence, prints each speech chunk with exact energy bounds + word times."""
import sys,json,glob,numpy as np,soundfile as sf,sherpa_onnx,subprocess
D=glob.glob('/home/claude/models/zf/sherpa*/')[0]
_r=None
def rec():
    global _r
    if _r is None:_r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-30-avg-1.int8.onnx',decoder=D+'decoder-epoch-30-avg-1.onnx',joiner=D+'joiner-epoch-30-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=2)
    return _r
def words(a,sr=16000,off=0.):
    s=rec().create_stream();s.accept_waveform(sr,a);rec().decode_stream(s);r=s.result;w=[]
    for k,t in zip(r.tokens,r.timestamps):
        if k.startswith((' ','▁')) or not w:w.append([round(t+off,2),k.strip(' ▁')])
        else:w[-1][1]+=k
    return w
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).copy()
def chunks(a,th=-46,gap=.35,sr=16000):
    h=160;n=len(a)//h;db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9);on=db>th
    idx=np.where(on)[0];out=[]
    for i in idx:
        if out and i-out[-1][1]<=gap*100:out[-1][1]=i
        else:out.append([i,i])
    return [(s/100,(e+1)/100) for s,e in out if e-s>=4]
if __name__=='__main__':
    a=load(sys.argv[1]);th=float(sys.argv[2]) if len(sys.argv)>2 else -46;gap=float(sys.argv[3]) if len(sys.argv)>3 else .35;o=[]
    for s,e in chunks(a,th,gap):
        i=max(0,int((s-.25)*16000));x=a[i:int((e+.25)*16000)];w=words(x,off=i/16000);o.append(dict(s=s,e=e,w=w));print(f'{s:7.2f}-{e:7.2f}',' '.join(q[1] for q in w))
    json.dump(o,open(sys.argv[1]+'.zt.json','w'))
