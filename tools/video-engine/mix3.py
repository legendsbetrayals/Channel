import json,numpy as np,soundfile as sf,subprocess
sr=48000
def load(p):
    a,s=sf.read(p,dtype="float32",always_2d=True)
    if s!=sr:
        subprocess.run(["ffmpeg","-v","error","-y","-i",p,"-ar",str(sr),"-ac","2","/tmp/r.wav"]); a,_=sf.read("/tmp/r.wav",dtype="float32",always_2d=True)
    if a.shape[1]==1: a=np.repeat(a,2,1)
    return a[:,:2]
TL=json.load(open("tl.json")); D=TL["dur"]; N=int(D*sr)
subprocess.run("ffmpeg -v error -y -i voice_enh.wav -af loudnorm=I=-15:TP=-1.5:LRA=8 -ar 48000 voice_n.wav",shell=True)
v=load("voice_n.wav")[:N]; v=np.pad(v,((0,N-len(v)),(0,0)))
m=load("sfx/music.wav")
m=np.tile(m,(int(np.ceil(N/len(m)))+1,1))[:N]
env=np.abs(v).mean(1); k=int(0.3*sr); env=np.convolve(env,np.ones(k)/k,"same")
g=np.where(env>0.01,0.16,0.32)
g=np.convolve(g,np.ones(int(0.25*sr))/int(0.25*sr),"same")
t=np.arange(N)/sr
g*=np.where((t>103.8)&(t<113.2),0.7,1.0)
g[:int(0.5*sr)]*=np.linspace(0,1,int(0.5*sr)); g[-int(2*sr):]*=np.linspace(1,0,int(2*sr))
mix=v+m*g[:,None]
S={n:load(f"sfx/{n}.wav") for n in ["whoosh1","whoosh2","boom1","boom2","riser","morse","door","shutter","pop"]}
def put(n,at,gain=0.5,length=None,align_end=False):
    a=S[n] if length is None else S[n][:int(length*sr)]
    if length: a=a*np.linspace(1,0,len(a))[:,None]**0.5
    s=int(at*sr)-(len(a) if align_end else 0)
    s=max(s,0); e=min(s+len(a),N); mix[s:e]+=a[:e-s]*gain
B=[b for b in TL["blocks"] if b[0]=="face"]; F=[(b[1],b[2]) for b in B]
put("boom1",0.3,0.7)
for x in [2.85, F[0][1], 28.65, 42.8, 60.05, F[3][1], 92.65, 103.35, 113.25, F[4][1]]: put("whoosh1", x-0.45, 0.3)
for x in [9.4,13.25,32.8,45.25,51.95,55.0,57.55,62.9,72.28,86.7,95.85,107.45]: put("whoosh2",x-0.35,0.18)
put("shutter",11.3,0.5); put("boom2",11.25+0.62*2.0,0.55)
for x in [7.24, 21.64, 24.72, 57.6, 58.9, 116.02, 117.28]: put("boom2", x, 0.5)
put("riser",F[0][1],0.35,align_end=True); put("riser",24.72,0.35,align_end=True); put("riser",F[3][0],0.3,align_end=True)
put("morse",76.0,0.22,length=4.0); put("morse",117.25,0.22,length=2.8)
put("boom1",84.98,0.55); put("door",92.86,0.85); put("boom1",92.7,0.5); put("boom2",91.78,0.45)
put("riser",F[4][0],0.3,align_end=True); put("boom1",F[4][1],0.5)
peak=np.abs(mix).max(); mix=mix/max(peak/0.95,1)
sf.write("mix3.wav",mix,sr); print("ok",D)
