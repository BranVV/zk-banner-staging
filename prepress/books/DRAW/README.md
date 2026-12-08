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

## RO „Desenează cu ușurință!“ - 162 стр. (08.12.2026)

Същият вход и работна папка. Заглавие като в RO офертата; без автор (офертата има Andrei Popescu, но важи решението за RS), издател Golden Key Publishing Ltd., Sofia, 2026.
1. Превод `tr_ro/ro_0N.txt` (на „tu“, ș/ț със запетайка, кавички „…”) -> tm_ro.json. Проверки: 0 липсващи (2006), 0 кирилица, 0 седили, 0 дълги тирета, числата и <b> като RS, @@p@@ на 1798 и 1997; правопис с ro_RO (LibreOffice) през spylls - 0 грешки извън FLOW/HB/liner.
2. `tools/fit_ro.py 11.0 1.40 6` -> fit_ro.json; `build_ro.py 11.0 1.40 ro 0` -> out/body_ro.pdf (159 стр., шрифт и полета като RS; CUPRINS, PRIMA EDIȚIE, lang ro).
3. `ad/bonus160_ro.py` (стр. 160, QR към 04_Romanian Books/Просто нарисувай/Bonuses 1iS_v7hEHESc9pkqgYzWT_RdwutdKS5Wu),
   `ad/ad161_ro.py` (стр. 161, QR https://rodraw.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=DRAW_RO),
   `ad/last162_ro.py` (стр. 162: заглавие, подзаглавие, Prima ediție, ISBN - празно, още няма RO ISBN, град, права).
4. `assemble_ro.py v01 out/body_ro.pdf` -> `deliver.py out/DRAW_RO_162_raw_v01.pdf ro out/body_ro.html Draw_RO_162_print_5mm_bleed.pdf` с
   PREFLIGHT_TITLE="Desenează cu ușurință!" PREFLIGHT_AD=rodraw.zlatenkluch.eu/course-sales-page,utm_source=book,utm_campaign=DRAW_RO
   PREFLIGHT_BONUS=1iS_v7hEHESc9pkqgYzWT_RdwutdKS5Wu PREFLIGHT_ISBN="" PREFLIGHT_BG_HTML=out/bg_text.html -> 23/23.
5. Корица `cov/cover_ro.py` (заглавие 43 pt, текстът на гърба 8.9 pt, за да не влиза в котето; гръб 13 pt + GOLDEN KEY PUBLISHING LTD) -> to_cmyk.py -> Cover_Draw_RO_print_5mm_bleed.pdf. Без баркод, докато няма ISBN.
Статус: RO v01 (08.12.2026), preflight 23/23, чака одобрение. Когато дойде ISBN: ISBN в ad/last162_ro.py + баркод на корицата + preflight с PREFLIGHT_ISBN.
RO v02 (08.12.2026) = v01 + знаците „///////“ и „\\\\\\\“ в Упр. 13 стъпка 4 не се чупят на два реда (nowrap); 1 по-естествен словоред (976). Проверка: упражнения 1-44 и стъпките поред, 0 двойни интервали, 0 интервали пред препинателни знаци, всички страници прегледани; preflight 23/23.
