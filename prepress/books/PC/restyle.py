"""Връща стиловете на ръкописа, когато Ани го е минала през Google Docs и всичко е станало 'normal'
(04.12.2026, Компютърът без страх). Пуска се след conv_lessons.py, преди build_lessons.py.
Разпознава по текст: етикет на урок/раздел -> LessonKicker; първия абзац след Heading 1 на нов урок -> SmallText (име на урока);
'<b>N. </b>…' -> StepText; 'За Windows 10:' + следващите кратки редове -> StepText (подзаглавие + точки);
справочник: клавиши -> TOCLine, бързи решения/речник/□ -> NoteText."""
import json, re
B = json.load(open('out/blocks.json', encoding='utf-8'))
strip = lambda s: re.sub(r'<[^>]+>', '', s).strip()
KICK_SEC = ('ВЪВЕДЕНИЕ', 'СЪДЪРЖАНИЕ', 'КАК ДА ИЗПОЛЗВАШ КНИГАТА', 'СПРАВОЧНИ МАТЕРИАЛИ', 'БЪРЗИ РЕШЕНИЯ', 'РЕЧНИК', 'ЗАКЛЮЧЕНИЕ')
sec = None; want_name = False; seen = set(); in_colon = False; c = {}
for b in B:
    if b['t'] == 'img': continue
    x = b['x']; s = re.sub(r'\s+', ' ', strip(x)).strip(' •')
    if b['t'] == 'normal' and re.fullmatch(r'(\s*<b>[^<]*</b>\s*)+', x) and (re.match(r'[EASY] · .*УРОК \d+', s) or s in KICK_SEC):
        b['t'] = 'LessonKicker'; sec = s; in_colon = False
        m = re.search(r'УРОК (\d+)', s)
        want_name = bool(m) and m.group(1) not in seen
        if m: seen.add(m.group(1))
        continue
    if b['t'] == 'Heading 1':
        in_colon = False; continue
    if b['t'] != 'normal': continue
    if want_name:
        b['t'] = 'SmallText'; want_name = False; continue
    if sec in ('СПРАВОЧНИ МАТЕРИАЛИ',) and re.match(r'<b>[^<]+</b>\s*\S', x) and not re.match(r'<b>\s*(Как се използват|Внимавай|Важно)', x):
        b['t'] = 'TOCLine'; continue
    if sec in ('БЪРЗИ РЕШЕНИЯ', 'РЕЧНИК') and re.match(r'<b>[^<]+</b>\s*\S', x) and not re.match(r'<b>\s*(Как се използват|Внимавай|Важно)', x):
        b['t'] = 'NoteText'; continue
    if x.startswith('□'):
        b['t'] = 'NoteText'; continue
    if re.fullmatch(r'(<b>)?[^<]{3,40}:(</b>)?', x.strip()):
        b['t'] = 'StepText'; in_colon = True; continue
    if in_colon and '<b>' not in x and len(s) < 160:
        b['t'] = 'StepText'; continue
    in_colon = False
    if re.match(r'<b>\s*\d+\.\s*</b>', x):
        b['t'] = 'StepText'
for b in B:
    if b['t'] == 'normal': b['t'] = 'Normal'
for b in B: c[b['t']] = c.get(b['t'], 0) + 1
json.dump(B, open('out/blocks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(c, 'lessons', len(seen))
