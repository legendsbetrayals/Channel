"""fit a generated line to the real recording: tone, level, room tone -> a/<name>.wav  (args: generated wav, name, video, neighbour lines)"""
import sys,numpy as np,soundfile as sf
g,name,v,N=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(',')
SR=48000;x=sf.read(g,dtype='float32')[0];R=[sf.read(f'out/{v}/voice/{l}.wav',dtype='float32')[0] for l in N]
act=lambda y:(lambda r:np.sqrt(np.mean(r[r>r.max()*.1]**2)))(np.sqrt((y[:len(y)//480*480].reshape(-1,480)**2).mean(1)))
B=np.array([80,160,300,500,800,1300,2000,3200,5000,8000,12000,16000]);C=np.sqrt(B[1:]*B[:-1])
def spec(y):
    F=[np.abs(np.fft.rfft(y[i:i+2048]*np.hanning(2048)))**2 for i in range(0,len(y)-2048,1024)];E=np.array([f.sum() for f in F]);P=np.mean([f for f,e in zip(F,E) if e>E.max()*.01],0);f=np.fft.rfftfreq(2048,1/SR)
    s=np.array([10*np.log10(P[(f>=a)&(f<b)].mean()+1e-15) for a,b in zip(B,B[1:])]);return s-s[2:5].mean()
t=np.mean([spec(r) for r in R],0);s=spec(x);G=np.clip((t-s)*.7,-6,6);print('real',t.round(1));print('gen ',s.round(1));print('gain',G.round(1))
n=len(x)+9600;f=np.fft.rfftfreq(n,1/SR);y=np.fft.irfft(np.fft.rfft(x,n)*10**(np.interp(np.log(f+1),np.log(C+1),G)/20),n)[:len(x)]
y*=np.median([act(r) for r in R])/act(y);print('now ',spec(y).round(1),'level',20*np.log10(act(y)),'peak',np.abs(y).max(),'real peaks',[round(float(np.abs(r).max()),2) for r in R])
sf.write(f'a/{name}.wav',np.concatenate([np.zeros(SR//2),y,np.zeros(SR//2)]).astype('float32'),SR,subtype='FLOAT')
