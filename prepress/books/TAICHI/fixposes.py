"""Поправки на позите в инфографиките (огледално копие на кадър), резултат в out/newimg/.
13: кадър 3 огледално (смяна на ролите); 17: кадър 1 = оригиналният кадър 3 (наляво), кадър 3 = огледален (надясно);
12: кадър 3 огледално (смяна на страната); 20 (нова схема упр. 7): кадър 3 огледално (смяна на ръцете).
Кутиите са под лентата със заглавието и над надписите, вътре в рамката."""
from PIL import Image, ImageOps
def mirror(im, b):
    r = im.crop(b); im.paste(ImageOps.mirror(r), b[:2])
im = Image.open('out/img/image16.png').convert('L'); mirror(im, (1062, 104, 1520, 815)); im.save('out/newimg/image16.png')
im = Image.open('out/img/image37.png').convert('L'); b = (1062, 104, 1520, 815); r = im.crop(b)
im.paste(r, (20, 104)); im.paste(ImageOps.mirror(r), b[:2]); im.save('out/newimg/image37.png')
im = Image.open('out/img/image13.png').convert('L'); mirror(im, (1006, 104, 1520, 800)); im.save('out/newimg/image13.png')
im = Image.open('out/newimg/image20.png').convert('L'); mirror(im, (1080, 0, im.width, im.height)); im.save('out/newimg/image20.png')
