import json
import sys, numpy as np, subprocess
sys.argv=['ch.py', sys.argv[1]]
exec(open('ch7.py').read().split("if __name__")[0])
SR=48000; N=int(DUR*SR)
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def db(x): return 10**(x/20)
v=load('voice_proc.wav'); voice=np.zeros((N,2),np.float32)
for a,b,s in segs:
    seg=v[int(a*SR):int(b*SR)].copy(); f=min(int(.015*SR),len(seg)//2); seg[:f]*=np.linspace(0,1,f)[:,None]; seg[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(s*SR); n=min(len(seg),N-i); voice[i:i+n]+=seg[:n]
music=np.zeros((N,2),np.float32)
cues=CFG['music']
for k,(st,nm,off) in enumerate(cues):
    a0=T(st) if k else 0.0; a1=(T(cues[k+1][0]) if k+1<len(cues) else DUR/1)+1.5
    trk=load(f'sfx/{nm}.mp3'); i0=int(a0*SR); i1=min(N,int(a1*SR)); seg=trk[int(off*SR):int(off*SR)+(i1-i0)].copy()
    seg/=max(1e-6,np.abs(seg).max())*1.25
    fi=int(1.5*SR); env_=np.ones(len(seg),np.float32)
    if k: env_[:fi]=np.linspace(0,1,fi)
    if k+1<len(cues): env_[-fi:]=np.minimum(env_[-fi:],np.linspace(1,0,fi))
    music[i0:i0+len(seg)]+=seg*env_[:,None]
for st,d in CFG.get('silence',[]):
    c=T(st); i0=int((c-d)*SR); i1=int(c*SR); f=int(.25*SR)
    g=np.ones(N,np.float32); g[i0:i1]=0.02; g=np.convolve(g,np.ones(f)/f,'same'); music*=g[:,None]
env=np.abs(voice).mean(1); k=int(.25*SR); env=np.convolve(env,np.ones(k)/k,'same')
duck=np.where(env>0.01,db(-17),db(-9)).astype(np.float32); duck=np.convolve(duck,np.ones(int(.4*SR))/int(.4*SR),'same')
music*=duck[:,None]*db(-2)
sfx=np.zeros((N,2),np.float32); C={}
def get(n):
    if n not in C:
        x=load(f'sfx/{n}.wav'); x/=max(1e-6,np.abs(x).max()); C[n]=(x, int(np.argmax(np.abs(x).mean(1))))
    return C[n]
def put(n,at,g=0,dur=None,fade=.25,peak=False):
    a,pk=get(n)
    if dur: a=a[:int(dur*SR)].copy(); f=min(len(a)-1,int(fade*SR)); a[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(at*SR)-(pk if peak else 0)
    if i<0: a=a[-i:]; i=0
    if i<N: n_=min(len(a),N-i); sfx[i:i+n_]+=a[:n_]*db(g)
import re
for c in CAPS:
    A=c.get('anim') or anim_of(c); t0=c['t0']; H_=c.get('tier')=='H'
    if H_:
        if A=='slam': put('slam',t0+0.16,-2,1.6,.5,peak=True)
        else: put('hit',t0+0.02,-2,1.4,.5,peak=True)
        put('subdrop',t0+0.02,-3,2.2,.6,peak=True)
    else:
        if A=='slam': put('click',t0,-7,0.4,.1); put('swish',t0+0.1,-9,0.6,.2,peak=True); put('boom2',t0+0.1,-14,0.6,.3)
        elif A=='glitch': put('glitch',t0,-9,0.5,.2)
        elif A=='shutter': put('shutter2',t0,-6,0.6,.2,peak=True)
        elif A=='type': put('type',t0,-8,0.6,.15)
        elif A=='hit': put('click',t0,-6,0.4,.1); put('boom2',t0,-11,0.6,.3)
        else: put('swish',t0+0.12,-8,0.6,.2,peak=True)
    put('slide',c['t1']-0.4,-17,0.45,.2)
for (t0,t1,fn) in SH[1:]: put('whoosh1',t0-0.28,-12,0.6,.25)
for tf in FLASH: put('riser',tf-1.6,-12,1.6,.1)
for a,n,ti in STAMPS: put('pop',a,-5)
# maps: travel whoosh along route, ping on each pin
for sh in CFG['shots']:
    if sh[1]!='map': continue
    m_=re.search(r'\(T\(([\d.]+)\),T\(([\d.]+)\)\)\)',sh[2])
    if m_:
        ra,rb=T(float(m_.group(1))),T(float(m_.group(2)))
        put('travel',ra,-4,rb-ra+0.6,.6); put('whoosh2',ra,-9,0.8,.3)
    for p in re.findall(r"'[A-Z ]+',T\(([\d.]+)\)",sh[2]): put('ping',T(float(p)),-4,0.9,.3); put('boom2',T(float(p)),-14,0.6,.3)
    put('data',T(sh[0]),-10,0.9,.3)
amb=np.zeros((N,2),np.float32); AC={}
for (t0,t1,fn),sh in zip(SH,CFG['shots']):
    key=next((v for k,v in CFG.get('amb',{}).items() if k in json.dumps(sh)),None)
    if not key: continue
    if key not in AC: x=load(f'sfx/amb_{key}.mp3'); AC[key]=x/max(1e-6,np.sqrt((x**2).mean()))*0.05
    x=AC[key]; i0=int(max(0,t0-0.4)*SR); i1=min(N,int((t1+0.4)*SR)); n_=min(i1-i0,len(x)); seg=x[int(7*SR):int(7*SR)+n_].copy(); n_=len(seg)
    f=int(.4*SR); seg[:f]*=np.linspace(0,1,f)[:,None]; seg[-f:]*=np.linspace(1,0,f)[:,None]; amb[i0:i0+n_]+=seg
amb*=np.where(env>0.01,db(-4),db(0))[:,None]
for g0,g1,kd in GAPT:
    if kd.startswith('ch:'):
        put('riser',g0-1.5,-9,1.6,.1); put('hit',g0+0.32,-3,1.6,.6,peak=True); put('subdrop',g0+0.32,-4,2.4,.8,peak=True); put('whoosh2',g1-0.2,-10,0.8,.3)
        i0=int(g0*SR); i1=int((g1-0.1)*SR); gg=np.ones(N,np.float32); gg[i0:i1]=0.25; f_=int(.3*SR); gg=np.convolve(gg,np.ones(f_)/f_,'same'); music*=gg[:,None]
    else:
        put('subdrop',g0,-8,1.6,.5,peak=True)
if 'subscribe' in CFG:
    a=T(CFG['subscribe']); put('click',a+1.25,-3,0.4,.1); put('pop',a+1.3,-6); put('click',a+2.35,-3,0.4,.1); put('ping',a+2.4,-4,0.9,.3); put('swish',a,-8,0.6,.2)
mix=voice+music+sfx+amb*db(-6); mix/=max(1,np.abs(mix).max()/.95)
mix.astype(np.float32).tofile('tmp.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','tmp.raw','-af','alimiter=limit=0.89:level=false,loudnorm=I=-12:TP=-1:LRA=9','-ar',str(SR),f'v7/{sys.argv[1]}.wav'])
print('ok',DUR)
