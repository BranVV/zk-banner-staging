# Щастливо куче, щастлив стопанин (DOGS) - BG предпечат

Ръкопис: docx на Ани (63 картинки, стилове Heading 1/2/3, Word списъци). Фуния: dogs.zlatenkluch.eu (тест book.zlatenkluch.eu/kucheta, T002).

```bash
python3 conv.py src/ms.docx                      # docx -> out/blocks.json + out/img (сиви); списъците от numbering.xml
# out/newimg/image1.png - фиг. 1, прерисувана в стила на книгата (BG/DOGS/2026-12-05-fig1, + надписи „Душене“/„Наблюдение“)
IMGW=108 python3 fit.py 9.5 1.3 8                # набор + запълване на празнините пред картинките -> out/figfit.json, out/vfit.pdf (162 стр.)
python3 build160.py BG/DOGS/2026-12-05-bonus160/_raw/DOGS_BG_BONUS160_illustration.png https://drive.google.com/drive/folders/1lTLD-WyG64PnEnINpKVXFg1nDkJYVfj6
python3 build161.py BG/DOGS/2026-12-05-ad161/_raw/DOGS_BG_AD161_illustration.png "https://dogs.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=DOGS_BG"
python3 assemble.py fit vNN                       # 160/161 -> CMYK -> preflight
cd cov && python3 cover.py                        # корица 315x220 (гръб 9 мм), фон = BG/DOGS/2026-12-05-coverart (2x Lanczos), текст вектор, лого CMYK
```

## Как се стигна до 162 (решено от Claude, 05.12.2026)
- Ръкописът е дълъг (≈190 000 знака + 63 картинки): при 10 pt излизаше 197 стр.
- Главите текат една след друга (т. 5 на процеса); полета 12/14 мм, вътрешно 16, външно 11; Lora 9.5 pt / 1.3; картинките 108 мм, снимките без надписи 88 мм.
- fit.py: картинка, избутана на нова страница, се смалява до празнината (до 72% от височината) или се мести след следващия абзац, без да минава през заглавие.
- Заглавие + каре/стъпки: с заглавието се държат само първите 2 реда, останалото продължава (иначе празнини).
- Картинка точно след заглавие се мести след първия абзац.

## QR на стр. 160/161
- QR = 70% от бялото квадратче (с 86% ъгловите скоби опираха в кода и детекторът не го хващаше).
- preflight.py вече пробва и по-малки мащаби (OpenCV не хваща голям QR върху снимка при 300 dpi).
