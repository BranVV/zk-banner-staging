"""Картинка i022 (урок 5): фонетичната подредба става традиционната ЯВЕРТЪ (решение на Bran 04.12.2026).
Пуска се след fix_images.py. Пипа само долния панел: големите букви по клавишите, заглавието на панела и реда за ѝ."""
from PIL import Image, ImageDraw, ImageFont
P = 'out/img/i022.png'
im = Image.open(P).convert('L'); d = ImageDraw.Draw(im)
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F = ImageFont.truetype(B, 44)
# Windows „Bulgarian (Phonetic Traditional)“ - ЯВЕРТЪ
ROWS = [  # (лява граница на първия клавиш, горна, долна, букви)
    (95, 715, 799, ['ч', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=']),
    (150, 809, 893, ['я', 'в', 'е', 'р', 'т', 'ъ', 'у', 'и', 'о', 'п', 'ш', 'щ']),
    (175, 904, 988, ['а', 'с', 'д', 'ф', 'г', 'х', 'й', 'к', 'л', ';', "'", 'ю']),
    (235, 997, 1081, ['з', 'ь', 'ц', 'ж', 'б', 'н', 'м', ',', '.', '/']),
]
for x0, top, bot, keys in ROWS:
    for i, ch in enumerate(keys):
        x = x0 + 122 * i
        d.rectangle((x + 5, top + 30, x + 105, bot - 5), fill=255)
        d.text((x + 55, top + 55), ch, font=F, fill=0, anchor='mm')
# заглавие на панела
d.rectangle((60, 655, 1500, 703), fill=255)
d.text((70, 677), 'Фонетична  -  Bulgarian (Phonetic Traditional)', font=ImageFont.truetype(B, 38), fill=0, anchor='lm')
# долният ред: само БДС (за ѝ при традиционната фонетична не даваме клавиш)
d.rectangle((40, 1190, 1760, 1228), fill=255)
d.text((45, 1208), 'При БДС: Shift + A → ѝ (при изключен Caps Lock).', font=ImageFont.truetype(R, 24), fill=0, anchor='lm')
im.save(P); print('i022 ЯВЕРТЪ ok')
