import cv2,numpy as np
D='/mnt/user-data/uploads/L&B/Downloads/Man_holding_'
for n,f in {'MA':'photograph_93f3d2cb','MB':'red_thread_75682059','MC':'numbered_plate_52d5f067'}.items(): cv2.imwrite(f'in/{n}.png',cv2.imread(D+f+'_2K.jpg'),[1,1])
A='/home/claude/v51/arch/up/'
for n,f in {'QS':'sorge_r','QF':'fu_police','QM':'mon'}.items():
    i=cv2.imread(A+f+'.jpg');h=1800;cv2.imwrite(f'in/{n}.png',cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=3),[1,1])
# his card's background: a dark room with a warm glow
y,x=np.mgrid[0:768,0:1376].astype(np.float32);g=np.exp(-(((x-1190)/260)**2+((y-330)/330)**2));b=np.stack([26+30*g,18+34*g,16+92*g],2);cv2.imwrite('in/B3.png',b.clip(0,255).astype(np.uint8))
