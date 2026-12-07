"""Fix baked-in captions in Ani's infographics (v05). Sources: out/img, output: out/newimg."""
from recap import recap
from PIL import Image, ImageDraw

def boxes(xs, y0, y1, inset=12):
    return [(a + inset, y0, b - inset, y1) for a, b in xs]

def clean(path, xs, y0, bottom):
    im = Image.open(path).convert('L'); p = im.load()
    for a, b in xs:
        for y in range(y0, bottom - 2):
            for x in range(a + 4, b - 3):
                if 238 <= p[x, y] <= 251:
                    p[x, y] = 254
    im.save(path)


def three(n, xs, y0, bottom, texts, size, wght=500, wdth=88, align='center', src=None):
    _three(n, xs, y0, bottom, texts, size, wght, wdth, align, src)
    clean(f'out/newimg/image{n}.png', xs, y0, bottom)


def _three(n, xs, y0, bottom, texts, size, wght=500, wdth=88, align='center', src=None):
    bx = boxes(xs, y0, bottom - 8)
    wp = [[(a + 7, y0, b - 7, bottom - 22), (a + 24, y0, b - 24, bottom - 4)] for a, b in xs]
    recap(src or f'out/img/image{n}.png', f'out/newimg/image{n}.png',
          [dict(box=b, wipe=w, text=t, size=size, wght=wght, wdth=wdth, align=align, pad=14) for b, w, t in zip(bx, wp, texts)], uniform=False)

# ex2
three(32, [(29, 475), (513, 993), (1029, 1505)], 878, 1003, [
    'Дланите са една към друга, на ширина на раменете.',
    'Бавно разтвори ръцете встрани, с длани нагоре.',
    'Бавно събери ръцете обратно, с длани една към друга.'], 32, align='left')
# ex3
three(33, [(26, 472), (505, 984), (1017, 1506)], 872, 1002, [
    'Дланите са надолу,\nна нивото на бедрата.',
    'Бавно повдигни дланите\nдо нивото на гърдите,\nс длани надолу.',
    'Бавно спусни дланите\nобратно до нивото на\nбедрата, с длани надолу.'], 32, align='left')
# ex7
three(25, [(27, 494), (520, 983), (1012, 1509)], 880, 1004, [
    'Едната длан е отгоре,\nдругата отдолу.',
    'Смени местата им\nпо малка плавна дъга.',
    'Дланите отново са\nедна към друга.'], 33)
# ex10 (1448x1086)
three(26, [(23, 476), (491, 957), (971, 1427)], 906, 1056, [
    'Оформи малка топка\nпред тялото,\nлеко встрани.',
    'Горната ръка се плъзга\nпо диагонал напред,\nа долната се спуска\nмеко към бедрото.',
    'Запази меките лакти\nи свободните рамене.'], 33, wght=650)
# ex11
three(11, [(27, 475), (515, 1002), (1037, 1508)], 875, 1000, [
    'Ръцете са отпуснати\nпред корема, дланите\nедна към друга.',
    'Повдигни дясната ръка\nвстрани, не над рамото,\nа лявата спусни към бедрото.',
    'Върни ръцете към\nсредата и смени\nстраната.'], 31)
# ex18: stray underline + rewrite body (edges)
im = Image.open('out/img/image36.png').convert('L'); p = im.load()
for y in range(868, 874):
    for x in range(336, 400):
        p[x, y] = 235
im.save('/tmp/image36_ul.png')
three(36, [(28, 483), (507, 989), (1012, 1511)], 878, 1001, [
    'Стъпалата са\nплътно на пода.',
    'Пръстите остават\nопрени на пода.',
    'Петите остават\nопрени на пода.'], 36, wght=650, src='/tmp/image36_ul.png')
# ex20
three(28, [(26, 504), (527, 1004), (1029, 1510)], 872, 1000, [
    'Повдигни леко\nпредмишниците\nпред тялото.',
    'Спусни плавно\nдланите към бедрата.',
    'Остави дланите върху\nбедрата и дишай\nспокойно.'], 34, wght=650)
# morning board (p85): cells 2 and 5
recap('out/img/image48.png', 'out/newimg/image48.png', [
    dict(box=(410, 486, 747, 545), text='Прави бавни, малки кръгове\nс раменете назад, после напред.', size=25, wght=400, wdth=100, align='center', fill=30, bg=249),
    dict(box=(28, 907, 368, 988), text='Оформи въображаема топка\nпред тялото. Ръцете\nсе движат заедно.', size=25, wght=400, wdth=100, align='center', fill=30, bg=248),
], uniform=False)
