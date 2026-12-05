# Думите, които продават - RS (Reči koje prodaju)

Работна папка на сесията: /home/claude/dumite (src/, img_bg/, img_spec/, tr/, fonts/, out/).
Ред:
1. extract.py - BG PDF -> out/bg.json (части, глави, секции, карета, списъци, таблици).
2. Превод в tr/tm_rs.json (ключ = индекс на сегмента от out/segs.json).
3. imgr.py - превод на картинките по img_spec/i-NNN.json -> img_rs/.
4. build_rs.py 12.5 1.2 out/fit.json ({"chap":{"22":0.03}}) -> out/rs_body.pdf (158 стр.); chk_rs.py.
5. build_bonus.py gen/bonus_bg.png 0 -> out/bonus159.pdf (илюстрация от jobs/DUMITE_BG_2026-12-05-bonus159.json, квадратчето махнато с inpaint, в сиво).
6. build_ad.py -> out/ad160.pdf.
7. assemble.py vNN -> to_cmyk.py -> preflight.py (PREFLIGHT_TITLE, PREFLIGHT_AD, PREFLIGHT_BONUS).
Корица: cover_letters.py -> build_cover.py -> to_cmyk.py.
