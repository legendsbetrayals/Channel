import cv2
D='/mnt/user-data/uploads/L&B/Downloads/Man_holding_'
for n,f in {'MA':'vintage_car_key_5ee9a8e3','MB':'steel_handcuffs_f9221c3e','MC':'paper_envelope_e0427475'}.items():
    im=cv2.imread(D+f+'_2K.jpg');print(n,im.shape);cv2.imwrite(f'in/{n}.png',im,[1,1])
