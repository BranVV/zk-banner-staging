"""Изрязва суровите кадри от OpenAI по съдържанието (+ поле), сиви -> out/newimg/imageN.png"""
import sys, glob, os
import numpy as np
from PIL import Image
for f in sys.argv[1:]:
    n = int(os.path.basename(f).split('_s')[1][:2])
    g = Image.open(f).convert('L'); a = np.array(g)
    ys, xs = np.where(a < 235)
    m = int(0.03 * max(g.size))
    box = (max(0, xs.min() - m), max(0, ys.min() - m), min(g.width, xs.max() + m), min(g.height, ys.max() + m))
    g.crop(box).save(f'/home/claude/taichi/out/newimg/image{n}.png', optimize=True)
    print(n, box, g.crop(box).size)
