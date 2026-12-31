"""viol.py: lists every pace violation of the plan at once (no render needed)"""
import json,re
TL=json.load(open('/home/claude/v54/timeline.json'));L,EV,LN,T=TL['segs'],TL['events'],TL['lines'],TL['total'];END=T-15.02
src=open('gate53.py').read()
VOICE=('L003','L044','L046','L049','L050','L054','L083','L097','L099')
V=VOICE
xs=[0]+[s['t0'] for s in L if s['kind'] in ('Ex','Map50','Decode','LongShot','Title') or 'Chapter' in s['kind'] or s['lid'] in V or s['lid'][0]=='V']+[END]
BG=[(LN['L041'][0],LN['L051'][1]),(LN['L096'][0],LN['L105'][1])]+[(s['t0'],s['t0']+s['dur']) for s in L if s['lid'][0]=='~' or s['lid']=='TRAILER' and s['kind']!='Title']
print('G22',[(round(a,1),round(g,1)) for a,b in zip(xs,xs[1:]) for g in [b-a-sum(max(0,min(b,q)-max(a,p)) for p,q in BG)] if g>20.5])
cs=[0]+[s['t0'] for s in L if s.get('clip')]+[END];print('CLIP',[(round(a,1),round(b-a,1)) for a,b in zip(cs,cs[1:]) if b-a>45])
et=sorted({0.}|{e['t'] for e in EV if e['t']<END});print('G11',[(round(a,1),round(b-a,1)) for a,b in zip(et,et[1:]) if b-a>5])
print('G3',[(s['lid'],round(s['t0'],1),round(s['dur'],2),s['kind']) for s in L if s['dur']>5.6 and s['kind'] in('Still','Clip','Det','HeroDet','Hero','Face')],[(s['lid'],round(s['dur'],1),s['kind']) for s in L if s['dur']>8.1])
