import numpy as np, cv2
from render import W, H
def texture(fr):
    sm = cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    lum = sm.max(-1, keepdims=True)
    hal = cv2.GaussianBlur(np.clip(lum - 0.72, 0, 1) * sm, (0, 0), 9) * np.array([1.0, 0.55, 0.3])
    st = np.clip(lum - 0.9, 0, 1) * 6
    st = cv2.blur(st, (161, 1))[..., None] if st.ndim == 2 else cv2.blur(st[..., 0], (161, 1))[..., None]
    st = st * np.array([0.35, 0.6, 1.0])
    add = cv2.resize(hal * 0.55 + st * 0.5, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(fr.astype(np.float32) + add * 255, 0, 255).astype(np.uint8)
