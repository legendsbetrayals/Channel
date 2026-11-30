import subprocess,re,json,soundfile as sf,numpy as np
def sil(f):
    o=subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=n=-38dB:d=0.28","-f","null","-"],capture_output=True,text=True).stderr
    s=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)];e=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
    return list(zip(s,e))
def speech(keep,sils,pad=0.09):
    out=[]
    for a,b in keep:
        cur=a
        for s,e in sils:
            if e<=a or s>=b: continue
            s2,e2=max(s,a),min(e,b)
            if s2-cur>0.05: out.append((cur,min(s2+pad,b)))
            cur=max(e2-pad,a)
        if b-cur>0.05: out.append((cur,b))
    return out
VOkeep=[(1.3,38.25),(48.2,60.45),(64.55,74.75),(85.5,104.62),(105.22,129.75)]
FACE={"F1":[(5.3,8.75)],"F2":[(9.0,11.75)],"F3":[(19.45,23.75),(24.1,26.9)],"F4":[(26.86,31.2)],"F5":[(31.45,35.5)]}
json.dump({"vo":speech(VOkeep,sil("vo.wav")),"face":{k:speech(v,sil("face.wav")) for k,v in FACE.items()}},open("cuts.json","w"),indent=0)
