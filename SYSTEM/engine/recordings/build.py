"""cuts: {vid: {line: {src,text,clap,pieces[[s,e]],take_words}}}. Word ranges come from align.py (VO) and match.py (face); edges from the waveform."""
import json,sys,re,numpy as np,soundfile as sf
import align as A
from match import lines,solve,norm,N
from rapidfuzz import fuzz
SR=48000
def env(a,h=240):
    n=len(a)//h;e=(a[:n*h].reshape(n,h)**2).mean(1);return 10*np.log10(np.convolve(e,np.ones(3)/3,'same')+1e-12)
class Src:
    def __init__(s,f):
        s.a,_=sf.read(f'a/{f}.wav',dtype='float32');s.a=s.a if s.a.ndim==1 else s.a.mean(1);s.d=env(s.a)
    def off(s,t0,t1,th,run):  # silent runs [(s,e)] in window
        i0,i1=max(0,int(t0*200)),min(len(s.d),int(t1*200));q=s.d[i0:i1]<th;o=[];k=0
        while k<len(q):
            if q[k]:
                j=k
                while j<len(q) and q[j]:j+=1
                if j-k>=run*200:o.append(((i0+k)/200,(i0+j)/200))
                k=j
            else:k+=1
        return o
    def cut(s,ta,tb,tp,tn,gap):
        """ta/tb start time of first/last word; tp start of the word before, tn start of the word after"""
        x=s.d[int(ta*200):int((tb+.5)*200)];th=np.percentile(x,97)-36;fl=np.percentile(s.d[max(0,int((ta-3)*200)):int((tb+3)*200)],4)+7;th=max(th,fl)
        lo=max(tp+.12,ta-1.2) if tp is not None else max(0,ta-1.2)
        lo=max(0,min(lo,ta-.05))
        r=[q for q in s.off(lo,ta+.14,th,.03)]
        if r:st=r[-1][1]
        else:
            i0,i1=int(max(lo,ta-.25)*200),int((ta+.05)*200);st=(i0+int(np.argmin(s.d[i0:i1])))/200
        hi=min(tn,tb+2.5) if tn is not None else tb+2.5;hi=min(hi,len(s.d)/200)
        r=s.off(tb+.10,hi,th,.17) or [q for q in s.off(tb+.10,hi,th,.03)][-1:]
        if r:en=r[0][0]
        else:
            i0,i1=int((tb+.1)*200),max(int((tb+.1)*200)+2,int(hi*200));en=(i0+int(np.argmin(s.d[i0:i1])))/200
        # inside pauses
        P=[];c=st
        for q0,q1 in s.off(st+.05,en-.05,th,gap):P.append([c,q0]);c=q1
        P.append([c,en]);return P
def pad(P,tp_end,tn_st):
    o=[]
    for k,(x,y) in enumerate(P):
        o.append([round(x-(.05 if k==0 else .09),3),round(y+(.10 if k==len(P)-1 else .09),3)])
    return o
