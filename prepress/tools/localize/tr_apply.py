"""Превод на готовия HTML (out/v3.html от build4) по памет tr/tm_<lang>.json, по листови блокове."""
import re, json, html as H
from lxml import html as LH, etree
from seg import leaves, inner, key_of, SVG, CYR

def load(lang):
    tm = json.load(open(f'tr/tm_{lang}.json', encoding='utf-8'))
    segs = json.load(open('out/segs.json', encoding='utf-8'))
    return {segs[int(i)]: t for i, t in tm.items()}

def set_inner(el, s):
    for c in list(el): el.remove(c)
    el.text = None
    frag = LH.fragment_fromstring(f'<div>{s}</div>')
    el.text = frag.text
    for c in frag: el.append(c)

def translate(src_html, lang, miss=None):
    MAP = load(lang)
    doc = LH.fromstring(src_html)
    for el in list(leaves(doc)):
        raw = inner(el); k = key_of(raw)
        if not CYR.search(k): continue
        if k not in MAP:
            if miss is not None: miss.append(k)
            continue
        t = MAP[k]
        svgs = SVG.findall(raw)
        parts = t.split('⟦I⟧')
        out = parts[0]
        for j, p in enumerate(parts[1:]):
            out += (svgs[j] if j < len(svgs) else '') + p
        set_inner(el, out)
    return '<!doctype html>' + etree.tostring(doc, encoding='unicode', method='html')
