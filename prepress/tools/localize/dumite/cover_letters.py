"""Сменя двете големи кирилски букви (Д, И) в илюстрацията на корицата с латински (Е -> на мястото на Д; И огледално -> N).
Работи върху суровия CMYK JPEG (Adobe, инвертиран) само с пространствени операции."""
import numpy as np, cv2, sys
from PIL import Image
D = '/home/claude/dumite/cover'
im = Image.open(f'{D}/cv-000.jpg'); a = np.array(im).copy()  # stored = 255 - ink
def letter_mask(patch, thr=55, absthr=None):
    rk = 255 - patch[..., 3].astype(int)
    med = np.median(rk)
    m = ((rk < absthr) if absthr is not None else (rk < med - thr)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return m
def inpaint_region(y0, y1, x0, x1, thr=55, dil=7, absthr=None):
    p = a[y0:y1, x0:x1]
    m = letter_mask(p, thr, absthr)
    # само големият свързан компонент (буквата), не искрите
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 250: keep[lab == i] = 255
    keep = cv2.dilate(keep, np.ones((dil, dil), np.uint8))
    for c in range(4):
        a[y0:y1, x0:x1, c] = cv2.inpaint(np.ascontiguousarray(p[..., c]), keep, 9, cv2.INPAINT_TELEA)
    return keep
def lighten_paste(patch, y0, x0, absthr=None):
    """мастило = min(старо, ново)  <=> stored = max"""
    h, w = patch.shape[:2]
    m = letter_mask(patch, 35, absthr).astype(float) / 255
    m = cv2.GaussianBlur(m, (0, 0), 2.2)[..., None]
    dst = a[y0:y0 + h, x0:x0 + w].astype(float)
    mx = np.maximum(dst, patch.astype(float))
    a[y0:y0 + h, x0:x0 + w] = (dst * (1 - m) + mx * m).astype(np.uint8)
orig = a.copy()
# --- И -> N (огледално)
y0, y1, x0, x1 = 1630, 1760, 2780, 2900
src_i = orig[y0:y1, x0:x1][:, ::-1].copy()
inpaint_region(y0, y1, x0, x1, absthr=28, dil=11)
lighten_paste(src_i, y0, x0, absthr=22)
# --- Д -> E (копие на голямото Е, леко завъртяно и увеличено)
ey0, ey1, ex0, ex1 = 1500, 1615, 2748, 2842
E = orig[ey0:ey1, ex0:ex1].copy()
dy0, dy1, dx0, dx1 = 1432, 1595, 2505, 2640
inpaint_region(dy0, dy1, dx0, dx1)
sc = 1.3
E2 = cv2.resize(E, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
M = cv2.getRotationMatrix2D((E2.shape[1] / 2, E2.shape[0] / 2), 9, 1.0)
bgval = tuple(int(v) for v in np.median(orig[dy0:dy1, dx0:dx1].reshape(-1, 4), axis=0))
E3 = np.dstack([cv2.warpAffine(np.ascontiguousarray(E2[..., c]), M, (E2.shape[1], E2.shape[0]), borderValue=bgval[c]) for c in range(4)])
cy, cx = (dy0 + dy1) // 2, (dx0 + dx1) // 2
lighten_paste(E3, cy - E3.shape[0] // 2, cx - E3.shape[1] // 2)
# --- задна корица: П -> E (копие на Е от горния ляв ъгъл), отрязаното Д в ъгъла се маха
E = orig[235:385, 150:275].copy()
py0, py1, px0, px1 = 2200, 2395, 1690, 1855
inpaint_region(py0, py1, px0, px1, dil=9)
E2 = cv2.resize(E, None, fx=1.25, fy=1.25, interpolation=cv2.INTER_CUBIC)
M = cv2.getRotationMatrix2D((E2.shape[1] / 2, E2.shape[0] / 2), -6, 1.0)
bgval = tuple(int(v) for v in np.median(orig[py0:py1, px0:px1].reshape(-1, 4), axis=0))
E3 = np.dstack([cv2.warpAffine(np.ascontiguousarray(E2[..., c]), M, (E2.shape[1], E2.shape[0]), borderValue=bgval[c]) for c in range(4)])
cy, cx = (py0 + py1) // 2, (px0 + px1) // 2
lighten_paste(E3, cy - E3.shape[0] // 2, cx - E3.shape[1] // 2)
inpaint_region(0, 175, 0, 125, dil=9)
out = Image.fromarray(a, 'CMYK')
out.save(f'{D}/cv-rs.jpg', quality=95, dpi=(300, 300), **({'adobe': True} if True else {}))
# преглед
v = 255 - (255 - a[1350:1850, 2400:3000, 3])
Image.fromarray(a[1350:1850, 2400:3000, 3]).save('/tmp/zk.png')
print('ok')
