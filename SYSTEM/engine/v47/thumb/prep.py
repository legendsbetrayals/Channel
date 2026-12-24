import sys,cv2,numpy as np,torch
sys.argv=['x','0','1000000'];exec(open('/home/claude/v47/code/up47.py').read().split("k, m = int")[0])
im=cv2.imread('/mnt/user-data/uploads/L&B/Downloads/Man_holding_medieval_gold_crown_61ef3cd4.jpg');print(im.shape)
with torch.inference_mode(): y=n(torch.from_numpy(im[...,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()[...,::-1]
d=(im.shape[1]*2,im.shape[0]*2);y=cv2.resize((y*255).round().astype(np.uint8),d,interpolation=cv2.INTER_AREA)
cv2.imwrite('p2.jpg',cv2.addWeighted(y,.55,cv2.resize(im,d,interpolation=cv2.INTER_LANCZOS4),.45,0),[1,95])
