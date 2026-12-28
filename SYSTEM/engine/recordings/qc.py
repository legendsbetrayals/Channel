"""look at every keyed frame: frame count, background clean, area jumps (flicker), holes inside him, left-over green; worst frames go on a sheet"""
import json,subprocess,sys,numpy as np,cv2;cv2.setNumThreads(1)
def rd(p,ch):
    k=1 if ch=='gray' else 3
    q=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',p,'-vf','scale=960:540:flags=area','-pix_fmt',ch,'-f','rawvideo','-'],stdout=subprocess.PIPE)
    while True:
        b=q.stdout.read(960*540*k)
        if len(b)<960*540*k:return
        yield np.frombuffer(b,np.uint8).reshape(540,960,k)
def line(v,l,sheet):
    p=f'k/{v}/face/{l}';want=json.load(open(p+'.done'))['frames'];M=[];pr=None;keep={};n=0
    for F,A in zip(rd(p+'_fg.mp4','bgr24'),rd(p+'_al.mp4','gray')):
        a=A[...,0];h=(a>127).astype(np.uint8);k,lab,st,_=cv2.connectedComponentsWithStats(h);big=st[1:,4].max();stray=int(h.sum()-big)
        ff=h.copy();m=np.zeros((542,962),np.uint8);cv2.floodFill(ff,m,(0,0),1);hole=int((ff==0).sum())
        f=F.astype(np.int16);g=int(((f[...,1]-np.maximum(f[...,0],f[...,2])>22)&(a>60)).sum())
        # flicker: opaque one frame before and after, see-through in the middle
        fl=0
        if len(M)>=2:fl=int(((p2>200)&(p1<110)&(a>200)).sum())
        M.append((big,stray,hole,g,fl));
        if n in(3,want//2,want-4):keep[n]=(F,a)
        if n>1:p2=p1
        else:p2=a
        if n==0:p1=a;p2=a
        else:p2=p1;p1=a
        n+=1
    M=np.array(M);b=M[:,0].astype(float);j=np.abs(np.diff(b))/b[1:]
    bad=n!=want or M[:,1].max()>150 or M[:,2].max()>400 or M[:,3].max()>60 or M[:,4].max()>120 or j.max()>.06
    print(v,l,n,want,'stray',M[:,1].max(),'hole',M[:,2].max(),'@',M[:,2].argmax(),'green',M[:,3].max(),'@',M[:,3].argmax(),'flick',M[:,4].max(),'@',M[:,4].argmax(),'jump %.3f @%d'%(j.max(),j.argmax()),'<<<' if bad else '',flush=True)
    r=[np.clip(F+(1-a[...,None]/255.)*np.array([150,60,150]),0,255).astype(np.uint8)[::2,::2] for F,a in keep.values()]
    im=np.hstack(r);cv2.putText(im,l,(5,20),0,.6,(255,255,255),2);return im
if __name__=='__main__':
    from multiprocessing import Pool
    c=json.load(open('cuts.json'))
    for v in sys.argv[1:]:
        with Pool(2) as P:S=P.starmap(line,[(v,l,0) for l in c[v]['face']])
        for i in range(0,len(S),12):
            q=S[i:i+12];q+= [np.zeros_like(q[0])]*(len(q)%2);cv2.imwrite(f'out/qc{v}_{i//12}.jpg',np.vstack([np.hstack(q[x:x+2]) for x in range(0,len(q),2)]))
