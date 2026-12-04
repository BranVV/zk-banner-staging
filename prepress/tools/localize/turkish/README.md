# Турски за начинаещи - RS (160 стр.) / RO (162 стр.)
Работна папка: /home/claude/tur (bg.pdf, cover_bg.pdf, img/, gen/ не са в репото).
1. extract.py -> raw.json; mkstruct.py -> els.json (1509 елемента); превод в tr/tm_<lang>.json (ключ = BG сегментът).
2. imgfix.py -> img_rs/, img_ro/ (6 картинки с BG надписи).
3. fit.py LANG FONT LEAD TARGET -> adj_<lang>.json (без самотни редове, точен брой страници). Финал: RS 11.6/1.52 бележки 0; RO 11.6/1.52 бележки 1.
4. build.py LANG FONT LEAD NOTES -> tur_<lang>.html + out/tur_<lang>.pdf
5. deliver.py out/tur_<lang>.pdf <lang> tur_<lang>.html TURKISH_<LANG>_<N>_PROBEN_NABOR_vNN.pdf
   с PREFLIGHT_TITLE / PREFLIGHT_AD / PREFLIGHT_BONUS / PREFLIGHT_ISBN="" / PREFLIGHT_BG_HTML=tur_bg.html / PREFLIGHT_LATIN_LANG=eng+tur
6. cover.py LANG -> фон от BG корицата (картината без векторния текст) + нов текст; после to_cmyk.py.
