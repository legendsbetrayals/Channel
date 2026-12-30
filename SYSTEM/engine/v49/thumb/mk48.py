"""Video 48 thumbnails A/B/C in the approved two-card style: python3 mk48.py ABC (final: natural face with cinematic depth, *_cine; add 'soft' for natural only, 'old' for the first look) (parts live in in/, never in the repo)."""
import sys
K=sys.argv[1];S='old' not in sys.argv;V='soft' not in sys.argv and S;Z='_cine' if V else '_soft' if S else '';src=open('mk.py').read().rsplit('\nfor k in sys.argv',1)[0];exec(src)
AN='fonts/Anton-Regular.ttf';fit.__defaults__=(AN,);text.__defaults__=(AN,)+text.__defaults__[1:];k_=768/1024
if 'A' in K: F('A48'+Z,'PA',1.0,-20,365,'MA',1.2*k_,1775,-20,('HE SAVED US',70,62,820),('THEY KILLED HIM',70,282,1640),5,soft=S,cine=V)
if 'B' in K: F('B48'+Z,'PB',1.2,-60,80,'MB',1.16*k_,1822,0,('WHO SOLD',70,62,640),('HIM OUT?',70,285,1040),8,dark=1.1,soft=S,cine=V)
if 'C' in K: F('C48'+Z,'PC',1.16,-10,165,'MC',1.16*k_,1815,0,('ONE CALL',70,62,620),('FROM WAR',790,90,960),11,dark=1.1,bg=(3.5,1.0),soft=S,cine=V)
