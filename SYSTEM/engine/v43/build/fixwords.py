"""post-process timeline4: character-voice word times, ASR spelling fixes (run after voice4.py)"""
import json
B='/home/claude/v43/pilot/build/'
T=json.load(open(B+'timeline4.json'))
txt={'V1':'The army will obey me.','V2':'The army will obey its generals.','V3':'I will bring him back to Paris in an iron cage.','V4':'Officers, soldiers! The cause of the Bourbons is lost forever!','V5':'Soldiers! I protest against my condemnation—','V6':'The two invasions of France were due to the treason of Marmont, Augereau, Talleyrand and La Fayette.'}
for v in T['voices']:
    A=json.load(open(B+f"vasr/{v['id']}.json")); s0=A[0]['s']; tw=txt[v['id']].replace('—','').split()
    ts=[v['a0']+0.04+(w['s']-s0) for w in A]
    v['words']=[dict(w=w,s=ts[min(len(ts)-1,int(i*len(ts)/len(tw)))]) for i,w in enumerate(tw)]
    if v['id']=='V4': v['words']=[dict(w=w,s=t) for w,t in zip(tw,ts[:9])]
    v['text']=txt[v['id']]
FIX={'Murath':'Murat','Murath,':'Murat,','Morat':'Murat','Jochim':'Joachim','Michael':'Michel','Marshall':'Marshal','Isonne':'Essonne','corpse,':'Corps,','corpse':'Corps','Lipzig,':'Leipzig,','Lipzig':'Leipzig','reuser,':'raguser,','regusade':'Ragusa,','Anna':'Ana','Jean':'Jean-Baptiste','-Baptiste':''}
for e in T['events']:
    ws=e.get('words') or []; out=[]
    for w in ws:
        x=w['w']
        if x in FIX: x=FIX[x]
        if x=='': out[-1]['e']=w['e']; continue
        if out and out[-1]['w']=='Taylor' and x.startswith('Rand'): out[-1]['w']='Talleyrand'+x[4:]; out[-1]['e']=w['e']; continue
        if out and x.startswith(',000'): out[-1]['w']=(out[-1]['w']+x[1:]).replace('60000','60,000'); out[-1]['e']=w['e']; continue
        if x=='of' and out and out[-1]['w']=='Elba': x='off'
        if e['id']=='L058' and x=='a' and out and out[-1]['w']=='verb,': continue
        out.append(dict(w, w=x))
    e['words']=out
json.dump(T,open(B+'timeline4.json','w'))
print([' '.join(w['w'] for w in e['words']) for e in T['events'] if e['id']=='L058'])
