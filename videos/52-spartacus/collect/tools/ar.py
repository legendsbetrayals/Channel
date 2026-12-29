import json,base64,io,os
from PIL import Image,ImageDraw
d=json.load(open("/mnt/user-data/uploads/L&B/Downloads/lb_v5253_archival.json"))
v52={"crassus_bust","pompey_bust","caesar_bust","caesar_vatican","spartacus_foyatier","spartacus_vogel","gladiator_mosaic"}
T={0:[],1:[]};S=Image.new("RGB",(5*280,4*300),"#222");dr=ImageDraw.Draw(S)
for n,(k,o) in enumerate(d.items()):
    v=k in v52;O="/mnt/project-files/"+("52-spartacus" if v else "53-anne-boleyn")+"/archival/";os.makedirs(O,exist_ok=True)
    im=Image.open(io.BytesIO(base64.b64decode(o["u"].split(",",1)[1])));icc=im.info.get("icc_profile");im=im.convert("RGB");im.save(O+k+".jpg",quality=93,**({"icc_profile":icc} if icc else {}))
    T[v].append(f"| {k}.jpg | {im.width}x{im.height} | {o['lic']} | {o['artist']} | {o['credit']} | {o['file']} |")
    t=im.copy();t.thumbnail((270,275));S.paste(t,(n%5*280,n//5*300+18));dr.text((n%5*280+4,n//5*300+2),k,fill="white")
for v,f in((1,"52-spartacus"),(0,"53-anne-boleyn")):
    b="/mnt/project-files/"+f
    open(b+"/archival/SOURCES.md","w").write("# Real images: sources and licences (Wikimedia, 27 Dec 2026)\nShow a SOURCE line on screen. CC BY / BY-SA pictures need the artist's name and licence in the description.\n\n| File | Size | Licence | Author | Credit | Wikimedia file |\n|---|---|---|---|---|---|\n"+"\n".join(T[v])+"\n");print("\n".join(T[v]))
    os.remove(b+"/archival-list.md")
S.save("ar.jpg")
s=json.load(open("/mnt/user-data/uploads/L&B/Downloads/lb_v52_stills.json"))["img"]["b_lantern"]
im=Image.open(io.BytesIO(base64.b64decode(s.split(",",1)[1]))).convert("RGB");w,h=im.size;im.crop((22,14,w-22,h-14)).resize((w,h),3).save("/mnt/project-files/52-spartacus/stills/b_lantern.jpg",quality=93)
import glob
fs=sorted(glob.glob("/mnt/project-files/52-spartacus/stills/*.jpg"))
C=Image.new("RGB",(10*192,10*122),"#111");dr=ImageDraw.Draw(C)
for n,f in enumerate(fs):
    t=Image.open(f).resize((190,106));C.paste(t,(n%10*192,n//10*122+13));dr.text((n%10*192+2,n//10*122),os.path.basename(f)[:-4],fill="white")
C.save("st.jpg",quality=85)
