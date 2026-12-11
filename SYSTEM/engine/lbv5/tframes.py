import numpy as np, cv2, glob, time
from core import *
from elements import *
P_='/mnt/user-data/uploads/L&B/Claude Work/_portraits/'
ney=load_rgb(P_+'ney.jpg'); mur=load_rgb(P_+'murat.jpg'); mar=load_rgb(P_+'marmont.jpg'); nap=load_rgb(P_+'napoleon.jpg')
st=sorted(glob.glob('/home/claude/v43/pilot/stills/scene/*'))
bgimg=load_rgb(st[0]) if st else np.full((1440,2560,3),40,np.uint8)
def base(): return vignette(warp_cover(bgimg,1.05,out=(PW,PH)).astype(np.float32)*0.45)
tests={}
def run(name, fn):
    t0=time.time(); fr=base(); cv=Canvas(); r=fn(cv, fr)
    if r is not None: fr=r
    fr=comp(fr,cv); tests[name]=fr; print(name, round(time.time()-t0,2),'s')
run('vintage', lambda cv,fr: vintage_card(cv, 2.0, dict(t0=0, portrait=ney, name='MICHEL NEY', years='1769 – 1815', credit='François Gérard, c.1805', source='Wikimedia Commons')))
run('roster', lambda cv,fr: roster(cv, 3.0, dict(t0=0, title="NAPOLEON'S MARSHALS", items=[dict(name='Ney',role='The bravest',t=0.2,img=ney),dict(name='Murat',role='The cavalry king',t=0.6,img=mur),dict(name='Marmont',role='The friend',t=1.0,img=mar),dict(name='Napoleon',role='Emperor',t=1.4,img=nap)])))
run('ladder', lambda cv,fr: ladder(cv, 3.0, dict(t0=0, title='FROM COOPER TO PRINCE', who='Ney', img=ney, rungs=[dict(label="Cooper's son",t=0.2),dict(label='Hussar',t=0.6),dict(label='General',t=1.0),dict(label='Marshal of France',t=1.4),dict(label='Prince of the Moskowa',t=1.8)])))
run('timeline', lambda cv,fr: timeline(cv, 3.0, dict(t0=0, points=[dict(date='1804',label='Marshals named',t=0.2),dict(date='1812',label='Russia',t=1.0),dict(date='1814',label='Abdication',t=1.8),dict(date='1815',label='Waterloo',t=2.4)])))
run('cause', lambda cv,fr: cause_chain(cv, 3.0, dict(t0=0, title='HOW PARIS FELL', steps=[dict(text='Marmont meets the Allies',t=0.2),dict(text='Corps marches into enemy lines',t=0.8),dict(text='Napoleon abdicates',t=1.4)])))
run('scale', lambda cv,fr: scale_compare(cv, 3.0, dict(t0=0, value=600000, unit='MEN MARCHED INTO RUSSIA', compare_text='Bigger than Paris itself', icon_count=8)))
run('meter', lambda cv,fr: meter(cv, 3.0, dict(t0=0, label='LOYALTY TO NAPOLEON', frm=0.95, to=0.12)))
run('split', lambda cv,fr: split_screen(cv, fr, 2.0, dict(t0=0, left='NEY', right='MARMONT', title='ONE RETURNED. ONE BETRAYED.'), ney, mar))
run('mystery', lambda cv,fr: mystery_card(cv, 3.0, dict(t0=0, question='Did Ney really give the order to fire?', sub='Accounts of the execution disagree', stamp='DISPUTED')))
run('doc', lambda cv,fr: doc_card(cv, 6.0, dict(t0=0, title='Sentence of the Chamber of Peers, 6 Dec 1815', lines=['Marshal Ney is found guilty','of high treason and an attempt','against the security of the State.'], hi_word='high treason', hi_t=3.0, source='Archives nationales')))
def cap(fr):
    caps=[dict(type='CAP',text='HE NEVER CAME BACK',t=[0.0,0.2,0.4,0.6],end=3,tier='A')]
    fr,_=big_caption(fr,1.0,caps); cv=Canvas(); caption_bar(cv,1.0,[dict(s=0,e=3,words=[dict(w='He',s=0,e=.2),dict(w='never',s=.2,e=.5),dict(w='came',s=.5,e=1.2),dict(w='back.',s=1.2,e=1.6)])]); return comp(fr,cv)
tests['captions']=cap(base())
for k,v in tests.items(): cv2.imwrite(f'/tmp/t5_{k}.jpg', cv2.cvtColor(np.clip(v,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,90])
sm=[cv2.resize(cv2.imread(f'/tmp/t5_{k}.jpg'),(640,360)) for k in tests]
while len(sm)%3: sm.append(np.zeros_like(sm[0]))
rows=[np.hstack(sm[i:i+3]) for i in range(0,len(sm),3)]; cv2.imwrite('/tmp/t5_sheet.jpg',np.vstack(rows))
print(PW,PH)
