# Word i PowerPoint za početnike - RS (едно издание за RS и BA)

Вход: BG печатният файл (InDesign, без docx) `Word_PPT_print_5mm_bleed.pdf` + корица `Cover_Word_PPT_print_5mm_bleed.pdf`.

Стъпки (папка с BG PDF-а като bg.pdf и cover_bg.pdf):
1. `ext2.py` - структура от BG PDF-а -> blocks_bg.json (стр. 5-160); картинките -> img/, после сиви и x2 (Lanczos) в img2/.
2. Превод: `tr/rs_00N.txt` (индекс|текст, латиница, екавица) -> tm_rs.json. `@@p@@` = нов абзац, празен ред = блокът отпада.
3. `python3 build.py 11.2 1.42 b` -> out/body_b.pdf (159 стр., Fira Sans, като BG оформлението).
4. `ad160.py` - стр. 160: BG илюстрацията (ad_bg.png от BG стр. 161) + сръбски текст + QR excelrs.zlatenkluch.eu/word/course-sales-page?utm_...WORD_RS.
5. `assemble.py v01 out/body_b.pdf` -> `to_cmyk.py` -> preflight:
   `PREFLIGHT_UI_SCREENSHOTS=1 PREFLIGHT_NO_BONUS=1 PREFLIGHT_AD=excelrs.zlatenkluch.eu/word/course-sales-page,utm_source=book,utm_campaign=WORD_RS PREFLIGHT_TITLE="Word i PowerPoint za početnike" python3 preflight.py ФАЙЛ.pdf rs out/body_b.html`
6. Корица: `patch_mock.py` (превежда надписите в макета на Word в CMYK фона) -> `cover.py` (текст с fonts/OSC-*, Open Sans condensed) -> to_cmyk.py. 315x220 мм, гръб 9 мм, без баркод (RS без ISBN).

Решения: няма бонус страница (и BG няма) - решено от Bran 04.12.2026; снимките на екрана са на английския интерфейс като в BG; гърбът на BG корицата има грешна точка от „Просто нарисувай“ (FLOW) - в RS е заменена с C.L.E.A.R.
Статус: v02 (04.12.2026) - v01 + „Sofija 2026“ на титулната страница; preflight 22/22; одобрено за печат без бонус страница.
