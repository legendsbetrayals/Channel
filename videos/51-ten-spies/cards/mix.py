# sound for the cards: python3 mix.py SFXDIR OUT.wav  (4 s a card, 5 s playlist)
import sys,numpy as np,wave
d,out=sys.argv[1:];S={}
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
def g(n,pk,mx,st=0):
    a=rd(f'{d}/{n}.wav');k=np.argmax(np.abs(a).max(1)>.08*np.abs(a).max());a=a[k+int(st*48000):][:int(mx*48000)].copy()
    f=min(len(a),4800);a[-f:]*=np.linspace(1,0,f)[:,None];return a/np.abs(a).max()*10**(pk/20)
T=np.zeros((45*48000,2))
def put(t,a):
    i=int(t*48000);a=a[:len(T)-i];T[i:i+len(a)]+=a
roll=g('slide',-12,.6);cl=g('click',-9,.5);wh=g('swish',-15,.9);mk=g('f_marker',-15,.5);pp=g('pop',-11,.6);bm=g('hit',-10,2.2);tk=g('click',-20,.2)
for i in range(10):
    b=4*i;put(b,roll);put(b+.1,wh);put(b+.62,cl);put(b+1.35,mk);put(b+1.95,pp)
b=40
for j in range(10):put(b+.02*j*2,tk);put(b+1.0+.05*j,tk)
put(b+.7,wh);put(b+1.75,cl);put(b+1.75,bm);put(b+2.35,mk);put(b+2.75,pp)
print(abs(T).max());w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes((T.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
