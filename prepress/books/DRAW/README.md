# Просто нарисувай -> RS „Crtaj sa lakoćom!“ (едно издание за RS и BA), 160 стр., Eurodream

Вход: BG печатният PDF от InDesign (без docx) `Draw_print_5mm_bleed.pdf` (като bg.pdf) + корица `Cover_Draw_print_5mm_bleed.pdf` (като cover_bg.pdf).
Работна папка: /home/claude/draw (bg.pdf, cover_bg.pdf, img/, out/, deliver/ не са в репото). Скриптовете се пускат от работната папка.

1. `tools/ext.py` -> blocks_bg.json (стр. 5-158) + img/ (33 сиви картинки, без надписи - OCR rus: 0 думи).
   Типове по шрифт: Extrabold 18 = част, Extrabold 14 = упражнение (между две линии), Bold 14 = „ЧАСТ N.“ в упражнение (подчертано),
   Light 14 = стъпка, изцяло удебелен ред 11 = подзаглавие, редове само с „•“ = точки за упражненията (dots).
2. Превод: `tr/rs_0N.txt` (индекс|текст; латиница, екавица, на „ти“) -> tm_rs.json. Проверки: 0 липсващи, 0 кирилица, 0 дълги тирета, балансирани <b>.
3. `tools/fit.py 11.0 1.40 5` -> fit.json (картинка, избутана на нова страница при празнина ≥ 72% от височината ѝ, се смалява до празнината);
   `build.py 11.0 1.40 w 0` -> out/body_w.pdf (158 стр., Fira Sans вместо Apparat, полета 12/11.5/19/18 мм като BG).
   Бележките BELEŠKE (NOTES=0-2) пълнят до 158, ако тялото е по-кратко.
4. `ad/bonus159.py` - стр. 159: генерираната илюстрация (jobs/DRAW_BG_2026-12-04-bonus159.json -> BG/DRAW/2026-12-04-bonus159/_raw), x2 Lanczos,
   махнати скобите и сивата лента; каре „BONUS - Još 31 vežba u PDF-u“ + QR към 02_Serbian Books/Просто нарисувай/Bonuses (1iLH1gX9svGiJM5j-sbRrWr6kRbMwyZ3S).
5. `ad/ad160.py` - стр. 160: BG стр. 161 като вектор (мащаб 1.033 до пълен bleed), надписите махнати с redaction (graphics=1, fill=False),
   сръбски заглавия + нов векторен QR https://drawrs.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=DRAW_RS.
6. `assemble.py v01 out/body_w.pdf` -> `deliver.py out/DRAW_RS_160_raw_v01.pdf rs out/body_w.html Draw_SR_160_print_5mm_bleed.pdf` с
   PREFLIGHT_TITLE="Crtaj sa lakoćom!" PREFLIGHT_AD=drawrs.zlatenkluch.eu/course-sales-page,utm_source=book,utm_campaign=DRAW_RS
   PREFLIGHT_BONUS=1iLH1gX9svGiJM5j-sbRrWr6kRbMwyZ3S PREFLIGHT_BG_HTML=out/bg_text.html -> 22/22.
7. Корица: `cov/strip.py` (маха пътищата с цвета на текста K100, баркода и бялото му поле; фонът, картините и златните рамки остават)
   -> `cov/cover.py` (Liberation Serif Bold за заглавията като BG, Fira Sans за текста; на гърба вместо автора е издателят GOLDEN KEY PUBLISHING LTD - решено от Bran 04.12.2026) -> to_cmyk.py. 315x220 мм, гръб като BG, без баркод.

Решения: заглавието е като в RS офертата („Crtaj sa lakoćom!“); без автор в книгата и на корицата, издател Golden Key Publishing Ltd. (Bran, 04.12.2026), не „Samo nacrtaj!“ от таблицата;
последният ред на книгата („ПРОСТО НАРИСУВАЙ!“) е „SAMO CRTAJ!“.
Статус: v02 (04.12.2026) = v01 без автора на титулната страница (решено от Bran), неразделими редици от знаци (- | / \\), поправени 2 слепени абзаца от BG (1798, 1997); preflight 22/22, чака одобрение.

v03 (04.12.2026) = v02 + издател Golden Key Publishing Ltd. на стр. 2 (вместо „Izdavačka kuća Zlatni Ključ“) - решено от Bran, както на корицата; preflight 22/22.
v04 (04.12.2026) = v03 + пренасянето е с обикновено тире (hyphenate-character: "-"); преди WeasyPrint слагаше U+2010, което Fira Sans няма, и тирето в края на реда излизаше от резервен шрифт (Inter). Същото и в текста на корицата. Preflight 22/22.
