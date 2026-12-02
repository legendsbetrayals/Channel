import numpy as np, subprocess, math
import body as B
SR=48000; N=int(B.DUR*SR)
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def db(x): return 10**(x/20)
v=load('voice_proc.wav'); voice=np.zeros((N,2),np.float32)
for a,b,s in B.segs:
    seg=v[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); seg[:f]*=np.linspace(0,1,f)[:,None]; seg[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(s*SR); voice[i:i+len(seg)]+=seg[:N-i]
m1=load('sfx/music.wav'); m2=load('sfx/music2.wav')
music=np.zeros((N,2),np.float32)
a=m1[int(89*SR):]; L=min(len(a),N); music[:L]=a[:L]
x=int(min(L, 140*SR)); fade=int(6*SR)
# crossfade into music2 at ~140s, loop music2
music[x-fade:x]*=np.linspace(1,0,fade)[:,None]; music[x:]=0
pos=x-fade
while pos<N:
    n=min(len(m2),N-pos); seg=m2[:n].copy()
    seg[:fade]*=np.linspace(0,1,min(fade,n))[:,None] if n>=fade else 1
    music[pos:pos+n]+=seg; pos+=len(m2)-fade
env=np.abs(voice).mean(1); k=int(.25*SR); env=np.convolve(env,np.ones(k)/k,'same')
duck=np.where(env>0.01,db(-18),db(-10)).astype(np.float32); k2=int(.4*SR); duck=np.convolve(duck,np.ones(k2)/k2,'same')
t=np.arange(N)/SR; duck[t>B.DUR-3]*=np.clip((B.DUR-t[t>B.DUR-3])/3,0,1)
music*=duck[:,None]*db(-3)
sfx=np.zeros((N,2),np.float32); C={}
def put(n,at,g=0,dur=None,fade=.3):
    if n not in C: C[n]=load(f'sfx/{n}.wav')
    a=C[n]
    if dur: a=a[:int(dur*SR)].copy(); f=int(fade*SR); a[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(at*SR)
    if i<0 or i>=N: return
    n_=min(len(a),N-i); sfx[i:i+n_]+=a[:n_]*db(g)
prev=None
for t0,t1,fn in B.SH:
    if prev is not None and t0-prev>1.0: put('whoosh1' if int(t0)%2 else 'whoosh2',t0-.3,-15,.7,.25); prev=t0
    elif prev is None: prev=t0
for tf in B.FLASH: put('boom2',tf,-10,1.0,.4)
for o,n,title in B.STAMPS: put('pop',B.T(o),-8)
for a,b,fn in B.OVL[:6]: put('boom1',a,-8,1.0,.4)
put('counter',B.T(341.7),-8,1.4,.15); put('counter',B.T(404.96),-8,1.4,.15)
for g in B.GUN: put('rifle',g,-2,1.8,.9)
for a,b,l in B.TC:
    for k in range(20): put('type',B.T(a)+k*.08,-10,.07,.02)
put('braam',B.T(482.1),-6,1.5,.5); put('braam',B.T(627.64),-5,1.6,.5); put('braam',B.T(807.2),-6,2.5,1)
put('crows',B.T(658.3),-14,8,1.5)
mix=voice+music+sfx; mix/=max(1,np.abs(mix).max()/.95)
mix.astype(np.float32).tofile('mixb.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','mixb.raw','-af','alimiter=limit=0.89:level=false,loudnorm=I=-12:TP=-1:LRA=9','-ar',str(SR),'mixb.wav'])
print('ok')
