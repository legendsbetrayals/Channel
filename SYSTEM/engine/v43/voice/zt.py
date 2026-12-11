import sherpa_onnx,soundfile as sf,sys,json,numpy as np,subprocess
d='/home/claude/asr/sherpa-onnx-zipformer-en-2023-06-26/'
def f(p):
    import glob; return sorted(glob.glob(d+p))[0]
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f('encoder*int8.onnx'),decoder=f('decoder*.onnx'),joiner=f('joiner*int8.onnx'),tokens=d+'tokens.txt',num_threads=8,decoding_method='modified_beam_search')
src=sys.argv[1]; out=sys.argv[2]
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ar','16000','-ac','1','/tmp/z16.wav'],check=True)
a,sr=sf.read('/tmp/z16.wav',dtype='float32')
# chunk 20s with 2s overlap handled simply by non-overlap chunks at silences
W=[];step=int(20*sr);i=0
while i<len(a):
    j=min(len(a),i+step)
    if j<len(a):
        # move cut to quietest 50ms within last 3s
        seg=a[j-3*sr:j]; e=[np.mean(seg[k:k+800]**2) for k in range(0,len(seg)-800,400)]
        j=j-3*sr+int(np.argmin(e))*400+400
    s=rec.create_stream(); s.accept_waveform(sr,a[i:j]); rec.decode_stream(s); r=s.result
    toks=r.tokens; ts=r.timestamps
    cur=None
    for t,tt in zip(toks,ts):
        if t.startswith('▁') or t.startswith(' ') or cur is None:
            if cur: W.append(cur)
            cur={'w':t.replace('▁','').strip(),'s':round(i/sr+tt,3)}
        else: cur['w']+=t
    if cur: W.append(cur)
    i=j
for k in range(len(W)): W[k]['e']=W[k+1]['s'] if k+1<len(W) else round(len(a)/sr,3)
json.dump(W,open(out,'w')); print(len(W),' '.join(w['w'] for w in W[:60]))
