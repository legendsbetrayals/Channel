import cv2
for n,s in {'QA':'police','QB':'badge','QC':'ex12'}.items():
    im=cv2.imread(f'../arch/up/{s}.jpg') if __import__('os').path.exists(f'../arch/up/{s}.jpg') else cv2.imread(f'../arch/{s}.jpg');print(n,im.shape);h=1800;cv2.imwrite(f'in/{n}.png',cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA))
