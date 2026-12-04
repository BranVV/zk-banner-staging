# Тай чи на стол (TAICHI) - BG предпечат

Книга с упражнения (20) + сутрешна рутина (8) + 28 дни + приложения. Ръкописът е с много таблици
(блоковете на дните са таблица [схема | текст]) и стилове, на които не може да се вярва - conv.py чете параграфи и таблици по реда им.

```bash
python3 conv.py src/ms.docx                          # docx -> out/blocks.json + out/img (сиви)
python3 cropraw.py <zk-banner-staging>/BG/TAICHI/2026-12-04-schem*/_raw/*.png   # новите схеми -> out/newimg/imageN.png
python3 build.py 11.5 1.33                           # 162 стр. (подразбиране: DAYH=23 H2=38 H3=34 DTF=.88 TOCF=8.5 TOCL=1.15)
python3 build160.py BG/TAICHI/2026-12-04-bonus160/_raw/TAICHI_BG_BONUS160_illustration.png https://drive.google.com/drive/folders/1zTNyMUKEZ8lJf0K6yz983N5SpGZyyf8u
python3 build161.py BG/TAICHI/2026-12-04-ad161/_raw/TAICHI_BG_AD161_illustration.png "https://taichi.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=TAICHI_BG"
python3 assemble.py "" vNN                           # 160/161 -> CMYK -> preflight (PREFLIGHT_ISBN='' до ISBN)
python3 fill.py out/TAICHI_BG_162_PROBEN_NABOR_vNN.pdf ; ./sheets.sh <pdf>   # запълване по страници + контактни листове
```

## Решения на Bran (04.12.2026) - важат за всички книги, не се питат отново
- 162 стр. са задължителни; шрифтът, размерите и подредбата ги решава Claude. „Големи букви“ в офертата -> 11.5 pt.
- Схемите в смесен стил (и под 1500 px) се прерисуват през OpenAI: jobs/TAICHI_BG_2026-12-04-schem*.json
  (схемата = поза, реалистичната картинка на упражнението = стил и персонаж); _raw се реже по съдържанието (cropraw.py),
  не по pad кутията - моделът рисува и в полетата.
- Без автор (въпреки че фунията посочва Ивайло Стоянов).
- Текстът се оправя да съвпада с картинката: упр. 8 е „надясно -> център -> наляво“ (FIX в build.py).

## Как се стигна до 162
- Дните текат един след друг (не от нова страница); упражненията започват от нова страница.
- Схемите се мерят по височина (2 кадъра 38 мм, 3 кадъра 34 мм; в дните 23 мм).
- Обзорните картинки (S.E.A.T. и 8-те сутрешни движения) са на страницата на частта.
- Голямата цифра на частите е махната: preflight я чете като номер на страница.
- „Какво ще запазя или променя?“ и подобни въпроси с редове за писане не са заглавия (иначе „заглавие най-долу“).
- Иконките на h3: dedupe() в build.py с мярката на preflight.py (< 700 знака).
