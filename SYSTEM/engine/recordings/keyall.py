import json,os,subprocess,sys
from multiprocessing import Pool
c=json.load(open('cuts.json'))
def job(a):
    v,l=a;f=c[v]['face'][l];p=f['pieces'];d=f'k/{v}/face';os.makedirs(d,exist_ok=True);o=f'{d}/{l}'
    if os.path.exists(o+'.done'): return
    s=max(0,round((p[0][0]-.10)*30)/30);e=p[-1][1]+.35
    if f.get('clap'): e=max(e,f['clap_at']+.45)
    r=subprocess.run([sys.executable,'code/facekey4k.py',f'src/{f["src"]}.mov',o,f'{s:.4f}',f'{e:.4f}'],capture_output=True,text=True)
    n=r.stdout.strip().split('\n')[-1]
    if r.returncode or not n.startswith('done'): print('FAIL',v,l,r.stderr[-300:],flush=True);return
    json.dump({'src':f['src'],'start':round(s,4),'frames':int(n.split()[1]),'fps':30},open(o+'.done','w'));print(v,l,n,flush=True)
if __name__=='__main__':
    J=[(v,l) for v in c for l in c[v]['face'] if not sys.argv[1:] or v in sys.argv[1:] or f'{v}:{l}' in sys.argv[1:]]
    with Pool(4) as P: list(P.imap(job,J,1))
