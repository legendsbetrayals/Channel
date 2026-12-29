"""character voices: trim, pad, level, word times"""
import subprocess, json, numpy as np, soundfile as sf, sys, re
sys.path.insert(0,'/home/claude/v52/code'); import zt, words52 as W
V='/home/claude/v52/voices/'
for n in ('spart','plut1','plut2'):
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+f'raw/{n}.mp3','-ac','1','-ar','48000',V+f'raw/{n}.wav'],check=True)
    a,sr=sf.read(V+f'raw/{n}.wav'); w=480; r=np.sqrt(np.convolve(a*a,np.ones(w)/w,'same')); i=np.where(r>10**(-50/20))[0]; a=a[max(0,i[0]-int(.12*sr)):i[-1]+int(.15*sr)]
    a[:960]*=np.linspace(0,1,960); a[-2400:]*=np.linspace(1,0,2400)
    sf.write(V+n+'.wav',a,sr); b=zt.load(V+n+'.wav'); h=zt.words(np.r_[np.zeros(8000,np.float32),b/np.abs(b).max()*.5,np.zeros(8000,np.float32)],off=-.5); print(n,round(len(a)/sr,2),round(20*np.log10(np.sqrt(np.mean(a*a))),1),h)
