"""unbin.py FILE OUTSHEET : unpack a lb54_picsN.bin into /tmp/p2 and make contact sheets"""
import struct,json,sys
import numpy as np,cv2
b=open(sys.argv[1],'rb').read();n=struct.unpack('>I',b[:4])[0];ix=json.loads(b[4:4+n]);o=4+n;L=[]
for nm,s in ix:
    i=cv2.imdecode(np.frombuffer(b[o:o+s],np.uint8),1);o+=s;assert i is not None and nm.replace('_','').isalnum();cv2.imwrite('/tmp/p2/'+nm+'.png',i);L.append((nm,i))
g=[]
for nm,i in L:q=cv2.resize(i,(660,368),interpolation=3);cv2.putText(q,nm,(8,28),0,.8,(0,255,255),2);g.append(q)
while len(g)%3:g.append(g[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(g[j:j+3]) for j in range(0,len(g),3)]),[1,90])
