"""Video 49 thumbnails A/B/C in the approved two-card style with cinematic depth: python3 mk49.py ABC [mock] (parts live in in/, never in the repo)."""
import sys
K=sys.argv[1];mock='mock' in sys.argv;src=open('mk.py').read().rsplit('\nfor k in sys.argv',1)[0];exec(src)
AN='fonts/Anton-Regular.ttf';fit.__defaults__=(AN,);text.__defaults__=(AN,)+text.__defaults__[1:]
f=lambda n:'M0' if mock else n
if 'A' in K: F('A49','PA',1.958,0,385,f('MA'),.58,1775,-20,('HE LOST A CROWN',70,62,960),('THEN HIS LIFE',70,300,1330),5,dark=1.0,soft=True,cine=True)
if 'B' in K: F('B49','PB',1.60,-40,325,f('MB'),.58,1800,0,('WHO SEALED',70,62,720),('HIS FATE?',70,290,800),8,dark=1.15,soft=True,cine=True,bg=(4,1.0))
if 'C' in K: F('C49','PC',1.42,-60,340,f('MC'),.58,1800,0,('8 DAYS',70,62,620),('TO LIVE',760,80,940),11,dark=1.1,bg=(4,1.0),soft=True,cine=True)
