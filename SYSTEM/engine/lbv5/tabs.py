import re,sys,json
PRON={'44':['Montes (MON-tess)','Belén (beh-LEN)','Guantánamo (gwahn-TAH-nah-mo)'],
 '45':['Guevara (geh-VAH-rah)','Monje (MON-heh)','Bustos (BOO-stos)','Peña (PEN-yah)','Río Grande (REE-oh GRAN-deh)','La Higuera (lah ee-GHEH-rah)'],
 '46':['Sorge (ZOR-geh)','Ozaki (oh-ZAH-kee)','Hotsumi (hoh-TSOO-mee)','Sugamo (soo-GAH-mo)','Clausen (KLOW-zen)'],
 '47':['Compiègne (kom-PYEN-yuh)','Cauchon (koh-SHON)','Reims (RANSE)','Domrémy (dom-RAY-mee)','Flavy (flah-VEE)','livres (LEE-vruh)'],
 '48':['Penkovsky (pen-KOFF-skee)','Varentsov (vah-RENT-sov)','Chisholm (CHIZ-um)','Pushkinskaya (POOSH-kin-sky-uh)'],
 '49':['Ropsha (ROP-shuh)','Orlov (or-LOFF)','Passek (PAH-sek)','Izmailovsky (iz-my-LOFF-skee)','Peterhof (PEE-ter-hof)','Oranienbaum (or-AH-nee-en-baum)','Pugachev (poo-gah-CHOFF)','Yemelyan (yeh-meh-LYAN)'],
 '50':['Fuchs (FOOKS)','Peierls (PIE-erls)','Genia (GEN-ya)','Kuczynski (koo-CHIN-skee)','Banbury (BAN-bree)','Harwell (HAR-well)','Skardon (SKAR-dun)','Venona (veh-NO-nuh)','Rossendorf (ROSS-en-dorf)']}
def parse(p):
    s=open(p).read(); out=[]; act='Opening'
    for l in s.split('\n'):
        if l.startswith('## '): act=l[3:].strip()
        m=re.match(r'^(L\d{3})( FACE)? \| (.*)$',l)
        if m:
            lid,face,rest=m.group(1),bool(m.group(2)),m.group(3)
            if rest.startswith('VOICE:'): out.append(dict(id=lid,kind='VOICE',text=rest,act=act)); continue
            eye='LENS' if ' LENS' in rest else ('AWAY' if ' AWAY' in rest else '')
            note=re.search(r'(LENS|AWAY[^\s]*)(.*)$',rest); note=(note.group(0) if note else '')
            t=re.sub(r'\s*\[S\d+\]|\s*\[BEAT\]|\s*DOT \d.*|\s*PAYOFF.*|\s+(LENS|AWAY).*$','',rest).strip()
            t=re.sub(r'\s*\((historians|our|as).*?\)\s*$','',t)
            out.append(dict(id=lid,kind='FACE' if face else 'VO',text=t,beat='[BEAT]' in rest,eye=note.strip(),act=act))
    return out
def build(d):
    num=d[:2]; L=parse(f'{d}/script-master.md')
    vo=[x for x in L if x['kind']=='VO']; fc=[x for x in L if x['kind']=='FACE']; vc=[x for x in L if x['kind']=='VOICE']
    # completeness: every narration/face ID once, reassembled == master order
    ids=[x['id'] for x in L]; assert len(ids)==len(set(ids))
    re_ass=sorted(vo+fc+vc,key=lambda x:x['id']); assert [x['id'] for x in re_ass]==ids
    w=sum(len(x['text'].split()) for x in vo+fc)
    V=[f"**Read-aloud length:** about {round((w)/2.4/60,1)} min of narration.  ",
       "**Before you start:** one sitting; same spot, mic about 20 cm, same gain for the whole script; water between acts. After a mistake: pause, say **\"again\"**, and restart the sentence from its first word.  ",
       "**Say these names like this:** "+'; '.join(PRON.get(num,[]))+".  ",
       "Character voices (VOICE lines) are NOT read by you: they are generated separately. Where the narration stops at an attribution, just stop.",""]
    cur=None
    for x in vo:
        if x['act']!=cur: cur=x['act']; V.append(f"\n### {cur}\n")
        V.append(f"**{x['id']}** — {x['text']}{' …' if x['beat'] else ''}  ")
    F=["**Recording notes (every video):** green screen lit evenly by its own light; stand 1.5–2 m in front of it. One soft key light at about 45°, a small light behind you for a rim. Dark plain matte clothes, nothing green or shiny. Hands empty. 1 s of silence before and after each line. After a mistake: pause, say **\"again\"**, restart the line. **[CLAP]** = after the last word, one sharp clap with both hands in frame at chest height, then hold still for 1 second.  ",
       "**Camera:** iPhone 4K, highest bitrate setting you have, focus and exposure locked on your face (long-press on your face).  ",""]
    for x in fc:
        eye=x['eye'] or 'LENS'
        F.append(f"**{x['id']}** ({eye}) — {x['text']}  ")
    return dict(vo='\n'.join(V),face='\n'.join(F),master=open(f'{d}/script-master.md').read(),stats=dict(lines=len(L),vo=len(vo),face=len(fc),voice=len(vc)))
if __name__=='__main__':
    R={}
    for d in sys.argv[1:]:
        r=build(d); R[d]=r; open(f'{d}/tab-voiceover.md','w').write(r['vo']); open(f'{d}/tab-facecam.md','w').write(r['face']); print(d,r['stats'],'completeness OK')
