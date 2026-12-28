import export as X,sys,os,numpy as np,soundfile as sf
for v in sys.argv[1:]:
    os.makedirs(f'out/{v}/voice',exist_ok=True);J=[]
    for l in X.c[v]:
        if l!='face':J+=[X.vo(v,l),X.sil(.3)]
    sf.write(f'out/{v}/voice-joined.wav',np.concatenate(J),X.SR,subtype='PCM_24')
