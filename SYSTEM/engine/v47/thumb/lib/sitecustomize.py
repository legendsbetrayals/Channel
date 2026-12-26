import cv2,os,json,numpy as np
class _D:
    def detect(s,im): return 1,np.array(json.loads(os.environ.get('FACES','[]')),np.float32)
class FaceDetectorYN:
    create=staticmethod(lambda *a,**k:_D())
cv2.FaceDetectorYN=FaceDetectorYN
