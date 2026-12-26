"""small stand-in for rembg: every model name maps to the local isnet network"""
import sys, cv2, numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/v47/code')
def new_session(*a, **k): return None
def remove(im, session=None, only_mask=False, **k):
    import px2; a = np.array(im.convert('RGB'))[..., ::-1]; m = px2.isnet(a)
    return Image.fromarray(m) if only_mask else Image.fromarray(np.dstack([a[..., ::-1], m]))
