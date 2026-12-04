import json,re
R=json.load(open('raw.json'))
SH='\xad'
def runs_text(runs):
    return ''.join(f"<b>{t}</b>" if c in('b','BLK') else (f"<i>{t}</i>" if c=='i' else t) for c,t in runs)
def norm(h):
    h=h.replace('</b><b>','').replace('<b></b>','')
    h=re.sub(r'<b>(\s+)</b>',r'\1',h)
    h=re.sub(r'\s+',' ',h).strip()
    h=h.replace('‒','-').replace('—','-').replace('–','-')
    return h
els=[]
for pg in R:
    p=pg['p']
    if p<5 or p>157: continue
    items=[]
    for b in pg['blocks']: items.append(('t',b['bbox'][1],b))
    for im in pg['imgs']: items.append(('i',im['bbox'][1],im))
    items.sort(key=lambda x:x[1])
    for kind,y,o in items:
        if kind=='i':
            els.append({'t':'img','p':p,'xref':o['xref'],'bbox':o['bbox']}); continue
        lines=o['lines']; cl0=lines[0][0][0]
        txt=''.join(t for l in lines for c,t in l).strip()
        if cl0=='H1' or cl0=='H1b':
            els.append({'t':'H','p':p,'cls':cl0,'text':norm(' '.join(''.join(t for c,t in l) for l in lines)),'box':o['box']}); continue
        if cl0=='H2':
            els.append({'t':'h2','p':p,'text':norm(' '.join(''.join(t for c,t in l) for l in lines))}); continue
        # build paragraph with line logic
        segs=[]; cur=''
        for i,l in enumerate(lines):
            lt=runs_text(l)
            if not cur: cur=lt; continue
            prev=cur
            starts_b = l[0][0] in('b','BLK') and l[0][1].strip()!=''
            soft = prev.rstrip('</b>').endswith(SH) or prev.endswith(SH+'</b>')
            hard = (starts_b and not soft and re.search(r'[.!?)\t:]\s*(</b>)?\s*$',prev)) or prev.rstrip().endswith('\t') or lt.lstrip().startswith(('•','‒')) or re.sub(r'^<b>','',lt.lstrip()).startswith(('•','‒'))
            if hard: segs.append(cur); cur=lt
            elif soft: cur=re.sub(SH+r'(</b>)?\s*$',r'\1',cur)+lt
            else: cur=cur.rstrip()+' '+lt.lstrip()
        segs.append(cur)
        segs=[norm(s.replace(SH,'')) for s in segs if norm(s)]
        els.append({'t':'p','p':p,'box':o['box'],'lines':segs})

# merge split headings
M=[]
for e in els:
    if M and e['t'] in('H','h2') and M[-1]['t']==e['t'] and M[-1]['p']==e['p'] and M[-1].get('cls')==e.get('cls'):
        M[-1]['text']=(M[-1]['text']+' '+e['text']).strip(); continue
    M.append(e)
# cross-page continuation
N=[]
for e in M:
    if N and e['t']=='p' and N[-1]['t']=='p' and N[-1]['p']==e['p']-1 and not e['box'] and not N[-1]['box']:
        last=N[-1]['lines'][-1]; first=e['lines'][0]
        plain=lambda x: re.sub(r'<[^>]+>','',x)
        if not re.search(r'[.!?:…“”"]\s*$',plain(last)) and re.match(r'^[a-zа-яçşğıöü(]',plain(first)):
            N[-1]['lines'][-1]=last+' '+first; N[-1]['lines']+=e['lines'][1:]; N[-1]['cont']=True; continue
    N.append(e)
els=N
# merge broken single blocks within a page; split underscores
plain=lambda x: re.sub(r'<[^>]+>','',x)
O=[]
for e in els:
    if e['t']=='p':
        L=[]
        for ln in e['lines']:
            parts=re.split(r'(_{5,})',ln)
            for x in parts:
                x=x.strip()
                if not x: continue
                L.append('___' if re.fullmatch(r'_{5,}',x) else x)
        e['lines']=L
    if O and e['t']=='p' and O[-1]['t']=='p' and O[-1]['p']==e['p'] and O[-1]['box']==e['box'] and e['lines'] and O[-1]['lines']:
        last=O[-1]['lines'][-1]; first=e['lines'][0]
        if last!='___' and first!='___' and not (plain(last).strip()==plain(last).strip().upper() and len(plain(last).strip())>3) and not re.search(r'[.!?:…“”"\t)]\s*$',plain(last)) and not plain(first).lstrip().startswith(('•','-')) and not plain(last).lstrip().startswith('•') and re.match(r'^[a-zа-яçşğıöü(„]',plain(first).lstrip()):
            sep='' if re.search(r'[а-яa-z]$',plain(last)) and re.match(r'^[а-я]',plain(first)) and last.rstrip().endswith(plain(last).rstrip()[-1]) and False else ' '
            # word broken without hyphen marker (e.g. 'ре' + 'довно'): join without space if last word is very short fragment
            lw=re.findall(r'(\w+)\s*(?:</b>)?$',last)
            if lw and len(lw[0])<=3 and re.match(r'^[а-я]',plain(first)) and not re.search(r'\s(и|а|в|с|на|за|от|по|до|не|да|се|е|си|ли|ще|го|му|й|ги|им|са|ти|ми)\s*(</b>)?$',' '+last):
                sep=''
            O[-1]['lines'][-1]=re.sub(r'\s+$','',last)+sep+first.lstrip(); O[-1]['lines']+=e['lines'][1:]; continue
    O.append(e)
els=O
json.dump(els,open('els.json','w'),ensure_ascii=False,indent=0)
print(len(els))
