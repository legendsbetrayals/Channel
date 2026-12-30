import json,subprocess,sys
from PIL import Image
b=dict(story='sc.jpg',creator='me3.png',chars_cut='chars.png',font='anton',story_scale=.80,story_oy=610,story_zoom=1.001,story_dx=0,top_flat=True,creator_h=1290,stamp='ROUEN 1431',stamp_xy=[1010,1235],seed=7,outdir='.')
V={'A':('HE OWED HER','EVERYTHING',[255,226,0],'HE NEVER PAID.'),'B':('HE OWED HER','EVERYTHING',[255,150,8],'HE NEVER PAID.'),'C':('SHE WAS SOLD FOR','10,000',[255,226,0],'WHERE WAS THE KING?')}
T_='C' if 'C' in sys.argv[1] else 'A';b['chars_cut']=f'chars_s{T_}.png';b['story']=f'sc{T_}.jpg'
def one(n):
    l1,l2,c,st=V[n];X_=dict(line1_w=1760,line2_y=262,line2_maxh=360) if n=='C' else {}
    H_=dict(sticker_xy=[1075,420],hook_arrow=[[1480,590],[1310,800]],arrow_bow=18) if n=='C' else dict(sticker_xy=[1040,1085],hook_arrow=[[1500,1075],[1330,915]],arrow_bow=30)
    json.dump(dict(b,line1=l1,line2=l2,impact=c,impact_b=c,out='t'+n,**{**dict(line2_maxh=430),**X_}),open(f'c{n}.json','w'));r=subprocess.run(['python3','tt.py',f'c{n}.json'],capture_output=True,text=True);print(n,r.stdout,r.stderr[-400:])
    json.dump(dict(thumb=f't{n}-A.jpg',me='me3.png',out=f'out_{n}.jpg',font='anton',line1=l1,line2=l2,impact=c,div_dx=-60,crop_h=.92,me_dx=0,ul_gap=(14 if n=='C' else 36),chars_cut=b['chars_cut'],hook_sticker=st,sticker_size=78,bg_dark=.35,ul_mask='human',hook_spot=0,keep_box=[800,640,1760,1440],creator_h=1385,**{**dict(stamp='ROUEN 1431',stamp_xy=[1010,1235]),**dict(line2_maxh=430),**X_,**H_}),open(f'r{n}.json','w'))
    r=subprocess.run(['python3','rebuild.py',f'r{n}.json'],capture_output=True,text=True);print(n,r.stdout,r.stderr[-400:])
ME=int(sys.argv[2]) if len(sys.argv)>2 else -20
for n in sys.argv[1]: one(n)
