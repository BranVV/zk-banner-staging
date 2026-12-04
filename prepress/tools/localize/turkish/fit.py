"""Донагласяне: без самотни редове (≤5 реда на страница в глава) + точен брой страници (бележки ≤1 стр.).
python3 fit.py LANG FONT LEAD TARGET
- къса страница точно преди картинка на цяла страница: картинката се мести напред (d<стр>), а в края на глава се смалява (f<стр>);
- иначе: междуредието на главата ±0.04 спрямо общото (c<N>);
- накрая общото междуредие се качва/сваля, докато бележките станат 0-1 страница."""
import sys, json, subprocess
L, FONT, LEAD, TARGET = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
cand = [-0.01, 0.01, -0.02, 0.02, -0.03, 0.03, -0.04, 0.04]
zc = [-0.1, 0.1, -0.2, 0.2, -0.3, 0.3]
adj = {}; step = {}
def build(lead, notes=0):
    json.dump(adj, open(f'adj_{L}.json', 'w'))
    o = subprocess.run(['python3', 'build.py', L, FONT, str(lead), str(notes)], capture_output=True, text=True)
    if 'pages' not in o.stdout: print(o.stderr[-800:]); sys.exit(2)
    return int(o.stdout.split('pages')[-1]), json.load(open(f'out/pages_{L}.json'))
def settle(lead):
    for it in range(26):
        n, I = build(lead)
        bad = [k for k, p in enumerate(I) if p['ch'] and not p['img'] and (p['lines'] <= 3 or (p['lines'] <= 5 and k + 1 < len(I) and I[k + 1]['ch'][:1] == p['ch'][-1:]))]
        print(lead, it, n, 'bad', [(k + 1, I[k]['ch'][-1]) for k in bad], flush=True)
        if not bad: return n, True
        for k in bad:
            nx = I[k + 1] if k + 1 < len(I) else {}
            if nx.get('ip') and nx.get('img') and nx.get('lines', 0) == 0:
                if nx.get('iend'):
                    kf = f'f{nx["ip"]}'
                    adj[kf] = round(adj[kf] - 10, 1) if kf in adj else round(176 - I[k]['lines'] * 6.0 - 8, 1); continue
                key = f'd{nx["ip"]}'
                if adj.get(key, 0) < 60: adj[key] = adj.get(key, 0) + max(1, 20 - I[k]['lines']); continue
            c = I[k]['ch'][-1]; s = step.get(c, 0)
            if s < len(cand): adj[c] = cand[s]; step[c] = s + 1
            elif s < len(cand) + len(zc):   # междуредието не стига: шрифтът на главата ±0.1-0.3 pt
                adj.pop(c, None); adj['z' + c[1:]] = zc[s - len(cand)]; step[c] = s + 1
    return n, False
tried = set()
while True:
    n, ok = settle(LEAD); tried.add(LEAD)
    if ok and TARGET - 1 <= n <= TARGET: break
    nl = round(LEAD + (0.01 if n < TARGET - 1 else -0.01), 3)
    if nl in tried or not (1.30 <= nl <= 1.60): print('НЕ СЕ НАГЛАСЯ', n, ok); break
    LEAD = nl
nn = n
n, I = build(LEAD, TARGET - nn)
for p in I:   # смалена картинка, която пак е сама на страница - връща се в цял размер
    if p['ip'] and p['lines'] == 0: adj.pop(f"f{p['ip']}", None)
n, I = build(LEAD, TARGET - nn)
json.dump(dict(font=FONT, lead=LEAD, notes=TARGET - n + 0, adj=adj), open(f'out/fit_{L}.json', 'w'))
print('FINAL', L, FONT, LEAD, 'pages', n, adj)
