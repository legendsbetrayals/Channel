import cv2,numpy as np,onnxruntime as ort,sys
so=ort.SessionOptions();so.intra_op_num_threads=4
S=ort.InferenceSession('/home/claude/models/isnet.onnx',so)
for n in sys.argv[1:]:
    im=cv2.imread(f'in/{n}.png');h,w=im.shape[:2]
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5
    m=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1);m=np.clip((m-.12)*1.25,0,1)
    c,l,s,_=cv2.connectedComponentsWithStats((m>.4).astype(np.uint8));k=np.zeros((h,w),np.uint8)
    for i in range(1,c):
        if s[i,4]>.02*h*w:k|=(l==i).astype(np.uint8)
    m*=cv2.dilate(k,np.ones((9,9)));cv2.imwrite(f'in/{n}_a.png',(m*255).astype(np.uint8))
    o=im*m[...,None]+np.array([255,0,255])*(1-m[...,None]);cv2.imwrite(f'in/{n}_k.jpg',o)
