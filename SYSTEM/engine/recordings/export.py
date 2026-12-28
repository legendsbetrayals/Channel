"""recordings folder of one video: cut voice per line, joined narration, raw face audio in sync with the keyed clips, joined face cam to watch, line list"""
import json,os,sys,shutil,subprocess,numpy as np,soundfile as sf
c=json.load(open('cuts.json'));SR=48000
N={'51':'51-ten-spies','52':'52-spartacus','53':'53-anne-boleyn','54':'54-attila','55':'55-boudica','56':'56-siraj-ud-daulah','57':'57-william-wallace','58':'58-atahualpa','59':'59-mary-queen-of-scots','60':'60-bahadur-shah-zafar'}
C={}
def A(s):
    if s not in C:C[s]=sf.read(f'a/{s}.wav',dtype='float32')[0]
    return C[s]
def piece(s,a,b,i=.012,o=.05):
    """the piece with short fades in the quiet OUTSIDE the words; o is only as long as the quiet after the last sound"""
    p=max(0,int((a-i)*SR));x=A(s)[p:int((b+o)*SR)].copy();n,m=int(i*SR),max(48,int(o*SR));x[:n]*=np.sin(np.linspace(0,np.pi/2,n));x[-m:]*=np.cos(np.linspace(0,np.pi/2,m));return x
sil=lambda t:np.zeros(int(t*SR),np.float32)
def vo(v,l):
    d=c[v][l];P=[]
    for k,(a,b,r) in enumerate(d['edges']):
        s=d['src']
        if s=='vo53':s,o=('vo53b',1000) if a>=1000 else('vo53a',0);a-=o;b-=o
        P+=[sil(.16)]*(k>0)+[piece(s,a,b,o=max(.004,r))]
    return np.concatenate(P)
def run(v):
    R=f'out/{v}';os.makedirs(R+'/voice',exist_ok=True);os.makedirs(R+'/face',exist_ok=True);os.makedirs(R+'/face-audio-raw',exist_ok=True)
    f=c[v]['face'];V=[l for l in c[v] if l!='face'];J=[];t=0;T=[]
    for l in V:
        x=vo(v,l);sf.write(f'{R}/voice/{l}.wav',x,SR,subtype='PCM_24');T.append((l,t,t+len(x)/SR));J+=[x,sil(.3)];t+=len(x)/SR+.3
    if V:sf.write(f'{R}/voice-joined.wav',np.concatenate(J),SR,subtype='PCM_24')
    seg=[];au=[];ft=0;FT=[]
    for l,d in f.items():
        k=json.load(open(f'k/{v}/face/{l}.done'));s,n=k['start'],k['frames'];x=A(d['src'])[int(round(s*SR)):int(round((s+n/30)*SR))]
        sf.write(f'{R}/face-audio-raw/{l}.wav',x,SR,subtype='PCM_24');d['key_start'],d['key_frames']=s,n
        # frames kept in the joined review: jump cuts between pieces, the clap stays
        ps=[list(p) for p in d['pieces']]
        if d.get('clap'):ps[-1][1]=max(ps[-1][1],d['clap_at']+.35)
        q=0
        for i,(a,b) in enumerate(ps):
            fa,fb=max(0,round((a-.07-s)*30)),min(n,round((b+.1-s)*30));seg.append((l,fa,fb));y=x[fa*1600:fb*1600].copy();y=np.pad(y,(0,(fb-fa)*1600-len(y)));m=480;y[:m]*=np.linspace(0,1,m);y[-m:]*=np.linspace(1,0,m);au.append(y);q+=fb-fa
        FT.append((l,ft/30,(ft+q)/30));ft+=q
    sf.write(f'{R}/face-joined-raw.wav',np.concatenate(au),SR,subtype='PCM_24')
    json.dump(c[v],open(f'{R}/cuts.json','w'),indent=1,ensure_ascii=False);json.dump(seg,open(f'{R}/seg.json','w'))
    m=[f'# Video {v}: cut recordings\n','`voice/Lxxx.wav` = narration line. `face/Lxxx_fg.mp4` + `_al.mp4` = keyed face cam (colour on black + transparency, 1920x1080, 30 fps). `face-audio-raw/Lxxx.wav` = camera sound, same start and length as the keyed clip, claps included. `cuts.json` = exact word edges in the original recordings.\n','| Line | On | In joined file | Words |','|---|---|---|---|']
    tm={**{l:('voice',a,b) for l,a,b in T},**{l:('face cam',a,b) for l,a,b in FT}}
    for l in sorted(tm):
        w,a,b=tm[l];d=f.get(l) or c[v][l];m.append(f'| {l} | {w}{" + clap" if d.get("clap") else ""} | {int(a//60)}:{a%60:05.2f} to {int(b//60)}:{b%60:05.2f} | {d["text"]} |')
    if not V:m.append('\nThe voiceover of this video is not recorded or not delivered yet.')
    open(f'{R}/lines.md','w').write('\n'.join(m)+'\n');print(v,len(V),'voice',round(t),'s;',len(f),'face',round(ft/30),'s')
def review(v):
    """the joined face cam to watch: one line at a time, so memory stays small"""
    R=f'out/{v}';seg=json.load(open(f'{R}/seg.json'));L=list(dict.fromkeys(s[0] for s in seg));os.makedirs(f'tmp/{v}',exist_ok=True)
    for l in L:
        k='+'.join(f'between(n,{a},{b-1})' for x,a,b in seg if x==l)
        subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-i',f'k/{v}/face/{l}_fg.mp4','-threads','1','-i',f'k/{v}/face/{l}_al.mp4','-filter_complex',f"[0]scale=1280:720,setrange=tv,format=gbrp[f];[1]scale=1280:720,format=gray,format=gbrp,negate,lutrgb=r=val*0.13:g=val*0.15:b=val*0.20[b];[f][b]blend=all_mode=addition,select='{k}',setpts=N/30/TB,format=yuv420p[v]",'-map','[v]','-r','30','-c:v','libx264','-threads','2','-preset','fast','-crf','19',f'tmp/{v}/{l}.ts'],check=True)
    open(f'tmp/{v}/l.txt','w').write(''.join(f"file '{l}.ts'\n" for l in L))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'tmp/{v}/l.txt','-i',f'{R}/face-joined-raw.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{R}/face-cam-joined.mp4'],check=True)
if __name__=='__main__':
    for v in sys.argv[1:]:run(v);review(v)
