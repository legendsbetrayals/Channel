"""Thumbnails for videos 44, 45, 46 and 47 in the approved two-card cinematic style: python3 mk44.py 44A 45B ... (parts live in in/, never in the repo: they show his face)."""
import sys
K=sys.argv[1:];sys.argv=['mk.py','']
exec(open('mk.py').read().rsplit('\nfor k in sys.argv',1)[0])
AN='fonts/Anton-Regular.ttf';fit.__defaults__=(AN,);text.__defaults__=(AN,)+text.__defaults__[1:]
kw=dict(soft=True,cine=True);far1=(3.5,1.0)
T={
'44A':lambda:F('44A','S44A1',1.25,-480,60,'M44A1',.52,1808,70,('HER SISTER',70,62,760),('HUNTED SPIES',70,272,1240),5,bg=far1,dark=1.1,fc=(2210,540),**kw),
'44B':lambda:F('44B','S44B',1.12,-190,170,'M44B2',.55,1778,40,('CAUGHT BY',70,62,720),('A RECEIPT',70,285,1080),8,bg=far1,dark=1.1,fc=(2250,520),**kw),
'44C':lambda:F('44C','S44C',1.15,-400,180,'M44C1',.56,1760,-10,('IT WAS ALL',70,62,700),('IN HER HEAD',860,90,900),11,bg=far1,dark=1.1,fc=(2230,560),**kw),
'45A':lambda:F('45A','S45A',1.0,-40,300,'M45A1',.55,1765,60,('SOMEBODY',70,62,720),('TALKED',900,90,820),5,fc=(2170,560),**kw),
'45B':lambda:F('45B','S45B',1.12,-60,120,'M45B2',.62,1740,20,('WRONG',980,62,440),('SUSPECT',980,262,800),8,fc=(2210,560),**kw),
'45C':lambda:F('45C','S45C',1.08,-60,330,'M45C1',.57,1770,20,('WORTH MORE',70,62,820),('ALIVE',990,90,740),11,fc=(2240,540),**kw),
'46A':lambda:F('46A','S46A',1.0,-20,130,'M46A2',.57,1770,30,('HE WARNED THEM',70,62,790),('THEY LAUGHED',930,82,860),5,bg=far1,dark=.85,fc=(2220,560),**kw),
'46B':lambda:F('46B','S46B',1.0,-20,170,'M46B2',.56,1780,30,('HE WARNED',70,62,620),('MOSCOW TWICE',760,82,1030),8,bg=far1,fc=(2230,540),**kw),
'46C':lambda:F('46C','S46C',1.10,-150,200,'M46C2',.55,1770,50,('LEFT',960,62,380),('TO DIE',960,268,770),11,fc=(2230,560),**kw),
'47A':lambda:F('47A','A3',2.12,-70,185,'mb2',1.14,1800,70,('HE SAID',80,66,650),('NOTHING',800,120,1000),5,**kw),
'47B':lambda:F('47B','B1',2.15,-90,135,'ma0',1.13,1792,10,('SOLD FOR',70,66,760),('GOLD',920,110,860),5,kb=1300,**kw),
'47C':lambda:F('47C','C0',2.4,-150,-40,'mc4',1.25,1745,-10,('LOCKED',70,66,900),('OUT',1090,120,640),5,dark=1.05,**kw)}
for k in K: T[k]()
