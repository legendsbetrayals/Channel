# reel.py <video folder> : reel of every clip in story order plus a contact sheet
import json,os,re,subprocess as sp,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
V=sys.argv[1];P=f'/mnt/project-files/{V}/';D=json.load(open(P+'prompts.json'))
T=json.load(open(f'trims-{V}.json')) if os.path.exists(f'trims-{V}.json') else {}
d=D.get('pictures',D) if isinstance(D,dict) else {x['name']:x for x in D}
N=[f[:-4] for f in os.listdir(P+'clips') if f.endswith('.mp4') and f!='a_neck.mp4']
def ln(n):
    m=re.search(r'\d+',str(d.get(n,{}).get('line',''))) if isinstance(d.get(n),dict) else None
    return int(m[0]) if m else 999
N.sort(key=lambda n:(ln(n),n));os.makedirs('rl',exist_ok=True)
def one(n):
    s,e=T.get(n,[0,3]);l=min(e-s,3)
    sp.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(l),'-i',P+f'clips/{n}.mp4','-an','-vf','crop=iw*.98:ih*.98,scale=1280:720,setsar=1','-r','24','-c:v','libx264','-crf','23','-preset','veryfast','-pix_fmt','yuv420p',f'rl/{n}.mp4'],check=True)
    sp.run(['ffmpeg','-v','error','-y','-ss','1','-i',f'rl/{n}.mp4','-frames:v','1','-vf','scale=384:216',f'rl/{n}.jpg'],check=True)
with ThreadPoolExecutor(3) as x:list(x.map(one,N))
open('rl/l.txt','w').write(''.join(f"file '{n}.mp4'\n" for n in N))
sp.run('ffmpeg -v error -y -f concat -safe 0 -i rl/l.txt -c copy -movflags +faststart rl/reel.mp4'.split(),check=True)
C=6;R=-(-len(N)//C);S=Image.new('RGB',(C*390,R*246),(16,14,13));dr=ImageDraw.Draw(S);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
for i,n in enumerate(N):
    x,y=i%C*390+3,i//C*246+3;S.paste(Image.open(f'rl/{n}.jpg'),(x,y));dr.text((x+2,y+218),f"{i+1}. {n}  {d[n].get('line','') if isinstance(d.get(n),dict) else ''}",(235,225,210),font=F)
S.save('rl/sheet.jpg',quality=88);print(len(N),N)
