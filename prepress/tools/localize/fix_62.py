"""image62/69: десният надпис „13 mm“ се местеше върху тъмния панел - местим го вляво от панела."""
import numpy as np
from PIL import Image
for L in ('rs', 'ro'):
    for n in ('image62', 'image69'):
        p = f'out/img2_{L}/{n}.png'
        a = np.array(Image.open(p).convert('L'))
        lab = a[216:246, 236:333].copy()
        a[214:246, 560:630] = 246
        a[214:246, 630:635] = 56
        a[214:246, 635:736] = 125
        w = lab.shape[1]
        a[216:246, 624 - w:624] = lab
        Image.fromarray(a).save(p)
        print('ok', p)
