"""quick look without the video: effect loudness, signature scenes, explainer and clip gaps, gaps in the music"""
import json,numpy as np,soundfile as sf
V='/home/claude/v54/';TL=json.load(open(V+'timeline.json'));EV,S,LN,T=TL['events'],TL['segs'],TL['lines'],TL['total']
hs,sr=sf.read(V+'au/stem_hero.wav');v,_=sf.read(V+'au/stem_voice.wav');fx,_=sf.read(V+'au/stem_fx.wav');rr=lambda a:float(20*np.log10(np.sqrt((a**2).mean())+1e-9));vr=rr(v[np.abs(v).max(1)>.02]);w=sr//10
print('total',T,{f"{e['kind'][3:] if e['kind'][0]=='f' else e['kind'][5:]} {e['t']:.0f}":round(max(rr(hs[int(e['t']*sr)+j*w//2:int(e['t']*sr)+j*w//2+w]) for j in range(14))-vr,1) for e in EV if e['kind'].startswith('hero:') or e['kind']=='fx:blood'})
for e in EV:
    if e['kind'].startswith('sig:'):
        s=min((s for s in S if s['t0']-.05<=e['t']<s['t0']+s['dur']),key=lambda s:abs(s['t0']-e['t']));q=[x for x in EV if s['t0']-.05<=x['t']<s['t0']+s['dur'] and x['kind'].startswith(('sig:','sigev:'))]
        print(e['kind'],round(s['t0'],1),round(s['dur'],2),len({x['sfx'] for x in q}),[(x['sfx'],round(max(rr(fx[int(x['t']*sr)+j*w:int(x['t']*sr)+(j+1)*w]) for j in range(6))-vr)) for x in q])
print('total frames',T*30)
