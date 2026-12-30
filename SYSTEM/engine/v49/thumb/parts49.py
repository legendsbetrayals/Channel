import cv2,sys
U='/home/claude/v49/st/up/'
# name: still, crop x,y,w (16:9) in 2560x1440
for n,(s,x,y,w) in {'PB':('title',0,0,2560),'PA':('peterbroken',600,150,1340),'PC':('dinner',430,120,1700)}.items():
    im=cv2.imread(U+s+'.jpg');print(s,im.shape);h=int(w*9/16*(.905 if n=='PB' else 1));c=im[y:y+h,x:x+w];cv2.imwrite(f'in/{n}.png',cv2.resize(c,(1376,int(1376*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA if w>1376 else cv2.INTER_CUBIC),[1,1])
