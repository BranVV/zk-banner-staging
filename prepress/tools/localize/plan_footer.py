"""Чисто долно поле на двата плана за разкрой (image30 = пейка с ракла, image61 = нощно шкафче)."""
import sys
from PIL import Image, ImageDraw, ImageFont
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
T = {
 'rs': {'b30': ['Svaki unutrašnji pregradak ima 473 mm; dna su široka 471 mm.', 'Pregrada dopire do poda i podupire srednji deo poklopca.'],
        'b61': ['Kutija fioke: spoljna širina 458 mm.'],
        'foot': 'Šema za preliminarno planiranje • Mere su u mm • Proverite stvarni format i greške materijala.', 'nos': 'ŠEMA BEZ RAZMERE'},
 'ro': {'b30': ['Fiecare compartiment interior are 473 mm; fundurile au 471 mm lățime.', 'Despărțitura ajunge la podea și susține zona centrală a capacului.'],
        'b61': ['Cutia sertarului: lățime exterioară 458 mm.'],
        'foot': 'Schiță pentru planificare preliminară • Dimensiunile sunt în mm • Verificați formatul real și defectele materialului.', 'nos': 'SCHIȚĂ FĂRĂ SCARĂ'}}
K = 1.05
def fix(path, lang, which):
    im = Image.open(path).convert('L'); w, h = im.size; off = h - 330
    d = ImageDraw.Draw(im); bg = 253; gray = 120
    top = off + (100 if which == 'b30' else 160) * K
    d.rectangle((0, top, w, h), fill=bg)
    fb = ImageFont.truetype(FR, 23); ff = ImageFont.truetype(FR, 20)
    ys = [116, 156] if which == 'b30' else [180]
    for y, t in zip(ys, T[lang][which]):
        d.text((122 * K, off + y * K), '• ' + t, font=fb, fill=gray, anchor='lm')
    d.text((116 * K, off + 233 * K), T[lang]['foot'], font=ff, fill=gray, anchor='lm')
    d.text((1820 * K, off + 233 * K), T[lang]['nos'], font=ff, fill=gray, anchor='rm')
    im.save(path)
for L in ('rs', 'ro'):
    fix(f'out/img2_{L}/image30.png', L, 'b30'); fix(f'out/img2_{L}/image61.png', L, 'b61')
    Image.open(f'out/img2_{L}/image61.png').crop((0, 2978 - 600, 2105, 2978)).save(f'chk/f61_{L}.png')
