# Компютърът без страх (PC) - BG предпечат

Книга с уроци (не с проекти): 38 урока в 4 части по E.A.S.Y. + справочник. Стилове на ръкописа:
LessonKicker / Heading 1 / SmallText (име на урока) / StepText / NoteText / TOCLine.

```bash
python3 conv_lessons.py src/ms.docx        # docx -> out/blocks.json + out/img (сиви, с контраст)
python3 fix_images.py                      # празни квадратчета и дълги тирета в 10 картинки (оригиналите в out/img_orig)
TRACK2=1 SUF=u python3 build_lessons.py 11.8 1.33 0   # 162 стр.; дневникът „Моят напредък“ на 2 стр. (158-159)
python3 chk.py out/vu.pdf                  # брой стр., самотни редове, стр. 159
python3 build160.py BG/PC/2026-12-01-bonus160/_raw/PC_BG_BONUS160_illustration.png https://drive.google.com/drive/folders/1dYU2Y5vVVdIbQS90OY-kHSpOwtDbnjE9
python3 build161.py BG/PC/2026-12-01-ad161/_raw/PC_BG_AD161_illustration.png "https://pc.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=PC_BG"
PREFLIGHT_ISBN= PREFLIGHT_BONUS=1dYU2Y5vVVdIbQS90OY-kHSpOwtDbnjE9 PREFLIGHT_AD=pc.zlatenkluch.eu/course-sales-page,utm_source=book,utm_campaign=PC_BG \
  python3 assemble_pc.py u vNN             # 160/161 -> CMYK -> preflight
./sheets.sh out/PC_BG_162_PROBEN_NABOR_vNN.pdf   # контактни листове по 24 стр. за визуалния преглед
```
- Шрифт 11.8 pt / 1.33 (едри букви по офертата); при промяна на текста се пробват 11.7-11.8 и 1.33-1.35, докато стане 162.
- Автор: Петър Илиев (стр. 1, 2, 162). ISBN се слага накрая (env ISBN за build_lessons.py, PREFLIGHT_ISBN за проверката).
- Средното тире (–) в текста става късо (-); “…” -> „…“.

preflight.py (tools/localize) вече поддържа и книги с уроци (`class="lnum"`), справочник като страница на част,
и пазар/книга през env: PREFLIGHT_ISBN, PREFLIGHT_BONUS, PREFLIGHT_AD. Английските думи в картинките се броят само при OCR увереност ≥ 60.

## 04.12.2026 - v05 (Ани прати нов Word, минал през Google Docs)
- Ред: conv_lessons.py → fix_images.py → **kbd_fix.py** → **restyle.py** → `SUF=f build_lessons.py 11.8 1.33 0` (дневник на 1 стр.) → build160/161 → `assemble_pc.py f v05`.
- restyle.py: връща стиловете, когато всичко е „normal“ (иначе 0 урока).
- kbd_fix.py: фонетичната клавиатура в i022 = ЯВЕРТЪ (Phonetic Traditional), решение на Bran 04.12.
- build_lessons.py: последните 2 блока на урок заедно (без самотно каре); дневник на 1 стр. с 8 pt редове.
- Оставени по решение на Bran: стр. 16 („Вие“ в картинката) и „клик“ (стр. 132, мишка, тъчпад).

## 15.12.2026 - v07 (ISBN, без автор)
- Авторът е махнат отвсякъде (решение на Bran 07.12): build_lessons.py вече няма „Автор:“ на стр. 2 и името на стр. 162.
- `ISBN='ISBN 978-619-7808-49-0' SUF=f python3 build_lessons.py 11.8 1.33 0`; preflight с PREFLIGHT_ISBN=978-619-7808-49-0.
- Ръкописът: Kompyutarat_bez_strah_Word.docx (Downloads на Bran, 04.12.2026).

## 15.12.2026 - v08 (поправки на Bran)
- Съдържанието: междуредие 1.32 (`TOCLH=1.32`), Част 4 започва на втората страница на съдържанието (li.brk).
- Бързи решения: +6 нови (add_quickfix.py, пуска се след restyle.py), стр. 155 е пълна до долу.
- Bran прегледа стр. 38, 126, 151 и таблицата „Провери какво умееш“ - остават така (preflight 21/23 по негово решение).
- Ред: conv_lessons → fix_images → kbd_fix → restyle → add_quickfix → `TOCLH=1.32 ISBN='ISBN 978-619-7808-49-0' SUF=f build_lessons.py 11.8 1.33 0` → build160/161 → assemble_pc.py f v08.
