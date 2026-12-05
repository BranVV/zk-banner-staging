"""Бърза проверка на набора: самотни 1-3 реда, заглавие като последен ред, номер на страница."""
import subprocess, re, sys, collections
PDF = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/dumite/out/rs_body.pdf'
HT = open('/home/claude/dumite/out/rs.html', encoding='utf-8').read()
NORM = lambda x: re.sub(r'\s+', '', x).upper()
heads = {NORM(re.sub(r'<[^>]+>', '', h)) for h in re.findall(r'<div class="(?:h1|h2|h3|h4)[^"]*"[^>]*>(.*?)</div>', HT)} - {''}
N = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', PDF], capture_output=True, text=True).stdout).group(1))
lst = subprocess.run(['pdfimages', '-list', PDF], capture_output=True, text=True).stdout.split('\n')[2:]
imgp = collections.Counter(int(l.split()[0]) for l in lst if len(l.split()) > 2)
bad = []
for i in range(1, N + 1):
    L = subprocess.run(['pdftotext', '-layout', '-f', str(i), '-l', str(i), PDF, '-'], capture_output=True, text=True).stdout
    lines = [l for l in L.split('\n') if l.strip() and not re.fullmatch(r'\s*\d{1,3}\s*', l)]
    if 0 < len(lines) <= 3 and not imgp[i] and not NORM(lines[0]).startswith('DEO'):
        bad.append(('ORPH', i, lines[0].strip()[:50]))
    if len(lines) == 0 and not imgp[i]: bad.append(('EMPTY', i, ''))
    T = subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), PDF, '-'], capture_output=True, text=True).stdout
    tl = [l.strip() for l in T.split('\n') if l.strip() and not re.fullmatch(r'\d{1,3}', l.strip())]
    if tl and NORM(tl[-1]) in heads: bad.append(('HEADLAST', i, tl[-1][:50]))
    # заглавие на 2 реда: последните 2 реда = заглавие
    if len(tl) > 1 and NORM(tl[-2] + tl[-1]) in heads: bad.append(('HEADLAST2', i, tl[-1][:50]))
print('pages', N)
for b in bad: print(*b)
