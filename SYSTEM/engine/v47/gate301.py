"""still 301: the open, glowing gateway becomes the closed double door of the gate shot, so the picture agrees with "the town gate swung shut" """
import cv2, numpy as np, os, shutil, sys
V = '/home/claude/v47/st/up/'; K = '/home/claude/v47/st/raw/301_open.jpg'
if not os.path.exists(K): shutil.copy(V + '301.jpg', K)
a = cv2.imread(K).astype(np.float32); d = cv2.imread(sys.argv[1]).astype(np.float32); H, W = a.shape[:2]
M = cv2.getPerspectiveTransform(np.float32([[1117, 420], [1443, 420], [1443, 842], [1117, 842]]), np.float32([[1600, 588], [1780, 578], [1778, 936], [1600, 942]]))
w = cv2.warpPerspective(cv2.GaussianBlur(d, (0, 0), .8), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
P = np.array([[1608, 942], [1606, 700], [1614, 668], [1628, 636], [1650, 608], [1678, 592], [1705, 588], [1728, 596], [1752, 620], [1770, 652], [1778, 690], [1777, 936]], np.int32)
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1.3).astype(np.float32) / 255
c = np.zeros((H, W), np.uint8); cv2.polylines(c, [np.array([[1727, 497], [1708, 575], [1686, 640], [1662, 690], [1642, 735], [1617, 785], [1592, 835], [1567, 885], [1537, 935]], np.int32)], False, 255, 17, cv2.LINE_AA)
k = cv2.GaussianBlur(c, (0, 0), 1.5).astype(np.float32) / 255 * np.clip((105 - a.mean(2)) / 40, 0, 1)
yy, xx = np.mgrid[:H, :W].astype(np.float32); light = 1.15 + .9 * np.exp(-((xx - 1610) / 90) ** 2 - ((yy - 900) / 190) ** 2); door = w * light[..., None] * np.float32([.8, .95, 1.25])
edge = np.clip(m * 1.0 - cv2.erode(m, np.ones((9, 9))), 0, 1); door *= (1 - .55 * cv2.GaussianBlur(edge, (0, 0), 2))[..., None]
o = a * (1 - (m * (1 - k))[..., None]) + door * (m * (1 - k))[..., None]
sill = np.exp(-((yy - 938) / 5) ** 2) * (xx > 1604) * (xx < 1780) * .6; o *= (1 - sill)[..., None]
cv2.imwrite(V + '301.jpg', np.clip(o, 0, 255).astype(np.uint8), [1, 95])
