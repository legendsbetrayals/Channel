"""character voices: trim, pad, level, word times (words follow the exact quote)"""
import subprocess, json, numpy as np, soundfile as sf, sys, difflib, re
sys.path.insert(0,'/home/claude/v54/code'); import zt, pk
V='/home/claude/v54/voices/'
Q={'L014':'His cup was of wood, while to the guests were given goblets of gold and silver.','L043':'You will escape justice no longer with your tricks!','L048':'Theodosius is the son of a nobly born father. So am I. I have preserved my noble lineage, but Theodosius has not.','L067':'Attila, King of the Huns and ravager of the provinces of Europe, was stabbed in the night, by the hand and blade of a woman.','L080a':'He fell, not by wound of the foe, nor by treachery of friends.','L080b':'He fell, not by wound of the foe, nor by treachery of friends.'}
if len(sys.argv)>1: Q={k:Q[k] for k in sys.argv[1:]}
nz=lambda w:re.sub('[^a-z0-9]','',w.lower()).replace('mister','mr')
for n,tx in Q.items():
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+f'raw/{n}.mp3','-ac','1','-ar','48000',V+f'raw/{n}.wav'],check=True)
    a,sr=sf.read(V+f'raw/{n}.wav'); w=480; r=np.sqrt(np.convolve(a*a,np.ones(w)/w,'same')); p=np.percentile(r,95); i=np.where(r>p*10**(-34/20))[0]; a=a[max(0,i[0]-int(.12*sr)):i[-1]+int(.15*sr)]
    a[:960]*=np.linspace(0,1,960); a[-2400:]*=np.linspace(1,0,2400); on=r[r>p*.2]; a=a*(10**(-21/20)/np.sqrt((on**2).mean())); a=np.tanh(a/.8)*.8
    sf.write(V+n+'.wav',a,sr); b=zt.load(V+n+'.wav'); z=np.zeros(8000,np.float32); h=zt.words(np.r_[z,b/np.abs(b).max()*.5,z],off=-.5); T=[nz(x) for x in tx.split()]; H=[nz(x) for _,x in h]; t={}
    for i_,j,m in difflib.SequenceMatcher(None,T,H,autojunk=False).get_matching_blocks():
        for k in range(m): t[i_+k]=h[j+k][0]
    t.setdefault(0,.12); D=len(a)/sr; t[len(T)]=D-.15; ks=sorted(t); o=[]
    for i_,x in enumerate(tx.split()):
        if i_ in t: v=t[i_]
        else: k0=max(k for k in ks if k<i_); k1=min(k for k in ks if k>i_); v=t[k0]+(t[k1]-t[k0])*(i_-k0)/(k1-k0)
        o.append([round(max(0,v),2),x])
    json.dump(o,open(V+n+'.json','w')); q=np.array([abs(x) for x in a]); f0=[]
    for s in range(0,len(b)-1600,1600):
        y=b[s:s+1600]; c=np.correlate(y,y,'full')[1599:]; k=40+np.argmax(c[40:200]); 
        if c[k]>.45*c[0] and c[0]>.1: f0.append(16000/k)
    print(n,round(D,2),'f0',round(np.median(f0)) if f0 else '-','|',pk.text(np.r_[z,b/np.abs(b).max()*.6,z]).text)
