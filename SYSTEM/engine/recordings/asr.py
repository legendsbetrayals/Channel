"""asr.py model wav16k out.json : speech chunks -> words with times. model = pk | zf"""
import sys,json,glob,numpy as np,sherpa_onnx,subprocess
M=sys.argv[1]; T=int(sys.argv[4]) if len(sys.argv)>4 else 4
D=glob.glob('/home/claude/models/'+{'pk':'*parakeet*','zf':'*gigaspeech*'}[M]+'/sherpa*/')[0]
if M=='pk': R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',joiner=D+'joiner.int8.onnx',tokens=D+'tokens.txt',num_threads=T,model_type='nemo_transducer')
else: R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-30-avg-1.int8.onnx',decoder=D+'decoder-epoch-30-avg-1.onnx',joiner=D+'joiner-epoch-30-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=T)
def words(a,off=0.):
    s=R.create_stream();s.accept_waveform(16000,a);R.decode_stream(s);r=s.result;w=[]
    for k,t in zip(r.tokens,r.timestamps):
        if k.startswith((' ','▁')) or not w:w.append([round(t+off,2),k.strip(' ▁')])
        else:w[-1][1]+=k
    return w
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def chunks(a,gap=.45):
    h=160;n=len(a)//h;db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9)
    th=max(np.percentile(db,95)-34,np.percentile(db,8)+9);on=np.where(db>th)[0];o=[]
    for i in on:
        if o and i-o[-1][1]<=gap*100:o[-1][1]=i
        else:o.append([i,i])
    o=[(s/100,(e+1)/100) for s,e in o if e-s>=5]
    # long chunks: split at quietest point
    r=[]
    st=list(reversed(o))
    while st:
        s,e=st.pop()
        if e-s<=20: r.append((s,e));continue
        i0,i1=int((s+6)*100),int((e-6)*100) if e-s<32 else int((s+20)*100)
        sm=np.convolve(db,np.ones(12)/12,'same');k=i0+int(np.argmin(sm[i0:i1]))
        st.append((k/100,e));st.append((s,k/100))
    return r
if __name__=='__main__':
    a=load(sys.argv[2]);o=[]
    for s,e in chunks(a):
        i=max(0,int((s-.2)*16000));x=a[i:int((e+.2)*16000)]
        pk=np.abs(x).max()+1e-6;x=np.r_[np.zeros(4800,np.float32),x/pk*.5,np.zeros(4800,np.float32)].astype(np.float32)
        o.append(dict(s=s,e=e,w=words(x,i/16000-.3)))
    json.dump(o,open(sys.argv[3],'w'));print(sys.argv[2],len(o),'chunks',sum(len(q['w']) for q in o),'words',len(a)/16000,'s')
