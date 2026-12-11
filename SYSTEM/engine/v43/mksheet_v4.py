import json,os,base64,re,html,subprocess
from PIL import Image
from plan_v4 import PLAN, MUSIC, VOICES, FACT_CHECK_OPEN
SPL={x[0]:x for x in json.load(open('splits_v4.json'))}
S={s['id']:s['text'] for s in json.load(open('sentences48.json'))}
NEW=json.load(open('build/timeline.json'))
for e in NEW:
    if e['id'] not in S and e.get('text'): S[e['id']]=e['text']
ANIM={'s_nap_map','s_nap_obey','s_ney_answer','s_nap_alone_window','s_ney_cooper','s_nap_trust','s_ney_rearguard','s_nap_beaten','s_nap_letter_rage','s_marmont_camp','s_marmont_choice','s_ney_king','s_ney_torn','s_ney_trial','s_marmont_old','s_nap_elba','s_tsar'}
def b64(p,w=None,q=78):
    if w:
        im=Image.open(p).convert('RGB'); im.thumbnail((w,w*2)); t='/tmp/_t.jpg'; im.save(t,quality=q); p=t
    return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def thumb(name):
    for p in (f'sheet/th/{name}.jpg',):
        if os.path.exists(p): return b64(p,220,70)
    if os.path.exists(f'stills/scene/{name}.png'): return b64(f'stills/scene/{name}.png',220,70)
    return None
def clean(s):
    s=re.sub(r'\b\S+ NO( \(used\))?( REUSE)? -> ','',s); s=re.sub(r'NO REUSE -> ','',s); s=re.sub(r'NO: crown used\. -> ','',s)
    s=s.replace('NEW: ','').replace('CAPQUOTE','quote caption').replace('CAP:','big caption:').replace('DATE ','date ')
    s=re.sub(r'\s*\(tier [AB]\)','',s); s=re.sub(r';?\s*colour script act\d ?= ?[^;]+','',s)
    return s
ICON={'C':('Moving clip','clip'),'S':('Still','still'),'D':('Visual device','dev'),'M':('Map','map'),'F':('Your face-cam','face'),'V':('Character voice','voice'),'X':('Opening','clip')}
ACTS=[('OPEN','Cold open'),('TRAILER','Trailer and title'),('L012','Act 1 · The men he made'),('L025','Act 2 · The first betrayals'),('L036','Act 3 · The night at Essonne'),('L060','Act 4 · Two masters'),('L081','Ending · Connecting the dots')]
AS=dict(ACTS)
rows=[]
for lid,scs in PLAN.items():
    if lid in AS: rows.append(f'<h3 class="act">{AS[lid]}</h3>')
    txt=S.get(lid,'') if lid not in('OPEN','TRAILER','ENDHOLD') else {'OPEN':'(no voice, 3 s)','TRAILER':'(no narration, 11 s)','ENDHOLD':'(end board hold)'}[lid]
    t0=SPL.get(lid,(0,0))[1]
    chips=[]
    for ty,asset,note,sfx in scs:
        lab,cls=ICON[ty]; a=clean(asset); n=clean(note)
        isnew='NEW:' in asset or 'NEW:' in note
        th=None if isnew else thumb(asset.split()[0])
        if ty=='S' and asset in ANIM: lab,cls='Still → moving clip','clip'
        tag=' <b class="new">new</b>' if isnew else ''
        img=f'<img src="{th}" alt="">' if th else ''
        body=html.escape(n if ty not in('C','S','X') or not th else n) if n else ''
        what=html.escape(a) if ((isnew and 'NEW:' in asset) or (not isnew and ty in('V','F','M','D'))) else ''
        chips.append(f'<div class="sc {cls}">{img}<div><span class="k">{lab}{tag}</span><p>{what+(" · " if what and body else "")+body}</p><small>♪ {html.escape(sfx)}</small></div></div>')
    m,s=divmod(int(t0),60)
    rows.append(f'<div class="ln"><div class="lt"><span class="id">{lid}</span><span class="tm">{m}:{s:02d}</span><q>{html.escape(txt)}</q></div><div class="scs">{"".join(chips)}</div></div>')
chars=''
for c,role,v in [('napoleon','Napoleon','NAPOLEON'),('ney','Michel Ney','NEY'),('murat','Joachim Murat',None),('marmont','Auguste Marmont',None),('bernadotte','Jean-Baptiste Bernadotte',None)]:
    vv=f'<p class="vo">Voice: {VOICES[v]}</p>' if v else '<p class="vo">No voiced quote in this video</p>'
    chars+=f'<figure><img src="{b64(f"stills/char_{c}.png",360,80)}" alt=""><figcaption><b>{role}</b>{vv}</figcaption></figure>'
mus=''.join(f'<div class="mu"><span class="mt">{a}</span><span class="mn">{b}</span><span class="bar"><i style="width:{e*10}%" class="{"isl" if e<=5 else ""}"></i></span><span class="me">{e}</span><span class="md">{html.escape(d)}</span></div>' for a,b,e,d in MUSIC)
facts=''.join(f'<li>{html.escape(f)}</li>' for f in FACT_CHECK_OPEN)
import collections
cnt=collections.Counter()
for v in PLAN.values():
    for s in v:
        k=s[0]
        if k=='S' and s[1] in ANIM: k='C'
        cnt[k]+=1
tot=sum(cnt.values())
mix=' · '.join(f'{n} {round(100*cnt[k]/tot)}%' for k,n in [('C','moving clips'),('D','visual devices'),('S','living stills'),('M','map beats'),('F','face-cam'),('V','character voices')])
tpl=open('sheet_tpl.html').read()
out=tpl.replace('{{ROWS}}','\n'.join(rows)).replace('{{CHARS}}',chars).replace('{{MUSIC}}',mus).replace('{{FACTS}}',facts).replace('{{MIX}}',mix).replace('{{TOT}}',str(tot))\
 .replace('{{FB}}',b64('sheet/face_before.jpg',900,82)).replace('{{FA}}',b64('sheet/face_after.jpg',900,82)).replace('{{FC}}',b64('sheet/face_after_crop.jpg',600,85))
open('sheet/v4/index.html','w').write(out); print(len(out)//1024,'KB', mix, tot)
