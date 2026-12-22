import sys,time; sys.path.insert(0,'.')
from maps import *
m=MapShot(6,[(0,-82,25,60,0,0),(6,-81.5,24.2,9,32,0)],hl=[dict(iso='CUB',color=RED,t=0.5),dict(iso='USA',color=CYAN,t=0.8)],
 pins=[dict(name='Miami',ll=(-80.19,25.76),t=1.5,color=CYAN),dict(name='Havana',ll=(-82.38,23.13),t=1.8,color=RED)],
 routes=[dict(t=2.2,pts=[(-80.19,25.76),(-81.6,23.9)],color=WHITE,arc=40)],
 labels=[dict(text='Miami',ll=(-80.19,25.76),t=1.6),dict(text='Havana',ll=(-82.38,23.13),t=1.9,off=(-180,30))],
 icons=[dict(kind='plane',ll=(-81.2,24.4),t=3,dir=200),dict(kind='x',ll=(-81.6,23.95),t=4.2,size=18)],title='Florida Straits · 24 Feb 1996')
for t in [1.0,5.0]:
  a=time.time(); f=m.frame(t); print(t,round(time.time()-a,2)); cv2.imwrite(f'/tmp/map_{t}.jpg',np.clip(grade(f),0,255).astype('uint8'))
