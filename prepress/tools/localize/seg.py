"""Сегменти за превод от out/v3.html: листови блокове (без вложени блокове), svg заменени с маркер."""
import re, json, html
from lxml import html as LH, etree
BLOCK = {'div', 'section', 'td', 'th', 'li', 'table', 'tr', 'tbody', 'thead', 'ul', 'main', 'body', 'html', 'head', 'style'}
CYR = re.compile('[А-Яа-я]')
def inner(el):
    s = (html.escape(el.text) if el.text else '')
    for c in el:
        s += etree.tostring(c, encoding='unicode', method='html', with_tail=True)
    return s
def leaves(root):
    for el in root.iter():
        if not isinstance(el.tag, str) or el.tag not in BLOCK or el.tag in ('style', 'head', 'html', 'body', 'main'): continue
        if any(isinstance(d.tag, str) and d.tag in BLOCK for d in el.iterdescendants()): continue
        yield el
SVG = re.compile(r'<svg\b.*?</svg>', re.S)
def key_of(s):
    return re.sub(r'\s+', ' ', SVG.sub('⟦I⟧', s)).strip()
if __name__ == '__main__':
    doc = LH.fromstring(open('out/v3.html', encoding='utf-8').read())
    segs = {}
    for el in leaves(doc):
        k = key_of(inner(el))
        if CYR.search(k): segs[k] = segs.get(k, 0) + 1
    json.dump(list(segs), open('out/segs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(segs), sum(len(k) for k in segs))
