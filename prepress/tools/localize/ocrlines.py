"""OCR на картинка -> редове (групи думи на една линия) с кутии."""
import subprocess, csv, io, re, sys, json
CYR = re.compile('[А-Яа-яЁё]')


def ocr(path, psm=11):
    out = subprocess.run(['tesseract', path, '-', '-l', 'rus+eng', '--psm', str(psm), 'tsv'],
                         capture_output=True, text=True, errors='replace').stdout
    rows = []
    for r in csv.DictReader(io.StringIO(out), delimiter='\t', quoting=csv.QUOTE_NONE):
        t = (r.get('text') or '').strip()
        if not t:
            continue
        for k in ('left', 'top', 'width', 'height', 'conf'):
            r[k] = float(r[k])
        if r['conf'] < 40 or r['height'] > 60 or r['height'] < 7:
            continue
        r['text'] = t
        rows.append(r)
    return rows


def lines(rows):
    rows = sorted(rows, key=lambda r: r['top'] + r['height'] / 2)
    bands = []
    for r in rows:
        cy = r['top'] + r['height'] / 2
        for b in bands:
            bcy = sum(q['top'] + q['height'] / 2 for q in b) / len(b)
            h = max(q['height'] for q in b)
            if abs(cy - bcy) < max(h, r['height']) * 0.5:
                b.append(r)
                break
        else:
            bands.append([r])
    L = []
    for b in bands:
        b.sort(key=lambda q: q['left'])
        cur = [b[0]]
        for r in b[1:]:
            last = cur[-1]
            h = max(q['height'] for q in cur + [r])
            if r['left'] - (last['left'] + last['width']) < h * 1.6:
                cur.append(r)
            else:
                L.append(cur)
                cur = [r]
        L.append(cur)
    out = []
    for ln in L:
        txt = ' '.join(q['text'] for q in ln)
        x0 = min(q['left'] for q in ln); y0 = min(q['top'] for q in ln)
        x1 = max(q['left'] + q['width'] for q in ln); y1 = max(q['top'] + q['height'] for q in ln)
        out.append({'text': txt, 'box': [x0, y0, x1, y1], 'h': max(q['height'] for q in ln),
                    'cyr': bool(CYR.search(txt)), 'words': ln})
    return out


if __name__ == '__main__':
    res = {}
    for f in sys.argv[1:]:
        res[f] = [l for l in lines(ocr(f)) if l['cyr']]
    json.dump(res, sys.stdout, ensure_ascii=False, indent=0)
