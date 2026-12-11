import sys,json,numpy as np,soundfile as sf,subprocess
sys.path.insert(0,'.'); import m_campaign as C, m_leipzig as L
SR=48000; E='/home/claude/v43/eng/sfx/'
V,_=sf.read('/home/claude/v43/pilot/audio/voice48_clean.wav')
S={s['id']:s for s in json.load(open('/home/claude/v43/pilot/sentences48.json'))}
_c={}
def load(p):
    if p not in _c:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-ar',str(SR),'-ac','2','/tmp/_s.wav']); _c[p]=sf.read('/tmp/_s.wav')[0]
    return _c[p]
scenes=dict(C.SCENES); scenes['L030']=L.scene
ONLY=sys.argv[1:]
if ONLY: scenes={k:v for k,v in scenes.items() if k in ONLY}
for k,f in scenes.items():
    s=f(); D=s.dur; out=np.zeros((int(D*SR),2))
    def add(p,t,g,dur=None,fade=0.3):
        if t<0: return
        a=load(p)
        if dur: a=a[:int(dur*SR)].copy(); fl=min(len(a),int(fade*SR)); a[-fl:]*=np.linspace(1,0,fl)[:,None]
        i=int(t*SR); n=min(len(a),len(out)-i)
        if n>0: out[i:i+n]+=a[:n]*g
    st=S[k]['ws']-0.5; seg=V[int(st*SR):int(st*SR)+len(out)]; out[:len(seg)]+=seg
    add(E+'whoosh1.wav',0,0.3); add(E+'travel.wav',0.3,0.12,dur=min(3,D-0.3))
    if s.date and s.date[1]>=0: add(E+'type.wav',s.date[1],0.22,dur=0.7)
    for (lo,la,lab,ton,col) in s.pins:
        if ton>=0: add(E+'ping.wav',ton,0.3); add(E+'pop.wav',ton+0.1,0.2)
    for A in s.armies:
        if A.get('roll') is not None:
            add(E+'counter.wav',A['roll'],0.3,dur=1.0,fade=0.15); add(E+'hit.wav',A['roll']+0.95,0.28); add(E+'swish.wav',A['roll']+1.45,0.22); add(E+'pop.wav',A['roll']+2.0,0.25)
        if A['t0']>=0: add(E+'f_drum.wav' if A['col']!=C.BLUE else E+'f_horses.wav',A['t0'],0.10,dur=max(0.5,A['t1']-A['t0']),fade=0.6)
    for M in s.meds:
        if M['t_in']>0: add(E+'swish.wav',M['t_in'],0.22)
        for i,(tk,c) in enumerate(M['rim']):
            if i and c==C.RED: add(E+'braam.wav',tk,0.2,dur=2.0,fade=0.8)
    for B in s.battles:
        add(E+'f_battle.wav',B['t0'],0.2,dur=B['t1']-B['t0']+0.8,fade=0.6); add(E+'boom1.wav',B['t0']+0.05,0.28); add(E+'f_volley.wav',B['t0']+0.4,0.16)
        if B['t1']-B['t0']>1.5: add(E+'boom2.wav',B['t0']+1.1,0.2)
    for lo,la,ton in s.scars:
        if ton>0: add(E+'subdrop.wav',ton,0.22)
    pk=np.abs(out).max(); out/=max(1,pk/0.95); sf.write(f'/tmp/a_{k}.wav',out,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'out/map_{k}.mp4','-i',f'/tmp/a_{k}.wav','-c:v','copy','-c:a','aac','-b:a','256k','-af','loudnorm=I=-14:TP=-1','-ar','48000','-shortest',f'out/av_{k}.mp4'])
    print('ok',k,round(D,1))
if ONLY: sys.exit()
order=['L002','L025','L030','L036','L038','L046','L052','L067','L074']
open('/tmp/cat.txt','w').write(''.join(f"file '/home/claude/v43/pilot/maps/out/av_{k}.mp4'\n" for k in order))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/cat.txt','-c','copy','map_reel.mp4'])
