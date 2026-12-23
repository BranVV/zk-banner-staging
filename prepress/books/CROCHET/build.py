"""Набор „Плетене на една кука за начинаещи“ (BG), WeasyPrint.
Единица = въведение / глава / техника / проект; всяка се рендира и напасва отделно (fit.py), после build.py all -> out/vfit.html/pdf"""
import re,sys,html,json,os
from PIL import Image
from weasyprint import HTML
from caps import CAP
TITLE='Плетене на една кука за начинаещи'
SUB='Овладей 12 основни техники на плетене и изплети първите си 20 проекта със системата С.Т.Е.П.И.'
ISBN=('ISBN '+os.environ['ISBN']) if os.environ.get('ISBN') else 'ISBN: [чака Националната библиотека]'
CFG=json.load(open('cfg.json')) if os.path.exists('cfg.json') else {}
PT=CFG.get('pt',9.6); LD=CFG.get('ld',1.32); SC=CFG.get('sc',1.0)
MO,MI,MT,MB=11,16,12,14; TW=148-MO-MI
strip=lambda s:re.sub(r'<[^>]+>','',s).strip()
def fix(x):
    x=x.replace('–','-').replace('—','-').replace('−','-').replace('“','“')
    x=x.replace('бримкижвъв','бримки във')
    if 'последвано от mm' not in x or True:
        x=x.replace('последвано от mm','последвано от \u0001')
        x=re.sub(r'\bcm\b','см',x); x=re.sub(r'\bmm\b','мм',x); x=re.sub(r'(?<=\d )g\b','г',x); x=re.sub(r'(?<=\d )m\b','м',x)
        x=x.replace('\u0001','mm').replace('cm²','см²').replace('(g)','(г)').replace('(m)','(м)')
    x=re.sub(r'\s{2,}',' ',x); x=re.sub(r'\s+</b>','</b> ',x)
    x=re.sub(r'(\d) (см|мм|г|м|НП|ВБ|ВП|ПВП|реда|ВБ)\b','\\1\u00a0\\2',x); x=x.replace(' × ','\u00a0×\u00a0')
    return x
B=json.load(open('out/blocks.json',encoding='utf-8'))
def fb(b):
    if 'x' in b: b['x']=fix(b['x'])
    if b['t']=='table':
        for r in b['rows']:
            for c in r:
                for q in c: fb(q)
for b in B: fb(b)
# ---------- картинки ----------
NUM={int(k):v for k,v in {5:6,6:5,63:64,64:63,67:65,65:67,129:132,127:133,128:134}.items()}  # фигури, преместени до своята точка
W={1:84,2:78,3:92,4:92,5:92,6:70,7:96,8:80,9:96,10:108,11:84,12:104,13:84,14:108,15:78,17:92,18:84,20:84,21:78,23:108,24:56,25:24,27:104,28:80,29:22,31:104,32:74,33:42,35:106,36:58,37:56,38:98,39:88,40:100,41:90,42:60,43:108,44:88,45:92,46:78,47:92,48:46,49:88,50:72,51:96,52:112,53:104,54:92,55:118,56:100,57:96,58:88,59:98,60:104,61:88,62:96,63:108,64:88,65:84,66:88,67:108,68:78,69:112,70:121,71:84,72:84,73:112,74:54,75:96,76:100,77:56,78:108,79:94,80:78,81:100,82:88,83:100,84:46,85:78,86:76,87:96,88:104,89:1,90:96,91:112,92:76,93:96,94:108,95:100,96:88,97:120,98:76,99:88,100:108,101:80,102:104,103:78,104:104,105:78,106:92,107:100,108:96,109:120,110:106,111:104,112:70,113:100,114:92,115:88,116:100,117:96,118:96,119:84,120:100,121:104,122:108,123:84,124:108,125:96,126:90,127:66,128:62,129:76,130:108,131:108,132:100,133:104,134:100,135:84}
MINW=json.load(open('minw.json')) if os.path.exists('minw.json') else {}
PAIR={24:25,28:29,32:33,36:37}
CAP2={45:'V-образна плетка: два високи пълнежа в една основа, разделени с въздушна бримка',54:'Свивка - събиране на две бримки в една; броят на бримките намалява с 1',65:'Мотиви за композиция. Избери подреждане според проекта: покривало, шал, чанта, жилетка или декоративен аксесоар'}
SIZE={}; CU=''
def isz(n):
    if n not in SIZE: SIZE[n]=Image.open(f'out/crop/image{n}.png').size
    return SIZE[n]
def cap_of(n,extra=None):
    if n in CAP: k,t=CAP[n]; t=CAP2.get(n,t)
    else:
        m=re.match(r'Фиг\. (\d+)\.\s*(.*)',strip(extra or '')); k,t=int(m[1]),m[2].rstrip('.')
    return f'<b>Фиг. {NUM.get(n,k)}.</b> {t}.'.replace('..','.')
def im(n,sc):
    w,h=isz(n); mw=min(TW,max(MINW.get(str(n),0)*(.9 if CU in ('p6','p7','p9','p17','ch4') else 1),W.get(n,88)*SC*sc)); mh=mw*h/w
    if mh>168: mh=168; mw=mh*w/h
    return f'<img src="crop/image{n}.png" style="width:{mw:.2f}mm;height:{mh:.2f}mm">'
# ---------- икони ----------
S='fill="none" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
IC={
'needle':f'<path d="M4 20L19 5" {S}/><path d="M17 7.5a2.6 2.6 0 1 1 1.2-4.6 M4 20c4 1 7-1 9-1s4 2 7 1" {S}/>',
'error':f'<circle cx="12" cy="12" r="9" {S}/><path d="M9 9l6 6 M15 9l-6 6" {S}/>',
'idea':f'<path d="M9 18h6 M10 21h4 M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z" {S}/>',
'check':f'<circle cx="10" cy="10" r="7" {S}/><path d="M15 15l6 6" {S}/><path d="M7 10.2l2 2 3.5-4" {S}/>',
'steps':f'<path d="M2.5 21h5v-5h5v-5h5V6h4" {S}/><path d="M17 3l4 3-4 3" {S}/>',
'clock':f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 7v5l3 2" {S}/>',
'yarn':f'<circle cx="11" cy="11" r="8" {S}/><path d="M4.5 7c5 0 10 4 11.5 10.5 M8 3.8c4.5 1 9 5 10.5 9 M3.5 13c3 .5 6 2.5 7.5 6 M11 19c3 2.5 6 2.5 10 1.5" {S}/>',
'ruler':f'<path d="M3 16L16 3l5 5L8 21z M7 12l2 2 M10 9l3 3 M13 6l2 2" {S}/>',
'grid':f'<rect x="4" y="4" width="16" height="16" rx="1.5" {S}/><path d="M4 9.5h16 M4 14.5h16 M9.5 4v16 M14.5 4v16" {S}/>',
'hook':f'<path d="M5 21L17.5 8.500 M17.500 8.500c2-2 2.500-4 1-5.200c-1.500-1.200-3.500 0-3.500 1.700" {S}/>',
'target':f'<circle cx="12" cy="12" r="9" {S}/><circle cx="12" cy="12" r="5" {S}/><circle cx="12" cy="12" r="1.2" fill="#000"/>',
'bear':f'<circle cx="12" cy="13.500" r="7.500" {S}/><circle cx="5.500" cy="6" r="2.500" {S}/><circle cx="18.500" cy="6" r="2.500" {S}/><path d="M9.500 12v.3 M14.500 12v.3 M10 16c1.300 1.200 2.700 1.200 4 0" {S}/>',
'book':f'<path d="M12 6c-2-1.700-5-2-9-2v14c4 0 7 .3 9 2 2-1.700 5-2 9-2V4c-4 0-7 .3-9 2z M12 6v14" {S}/>',
'list':f'<rect x="4" y="4" width="16" height="18" rx="2" {S}/><path d="M9 2.500h6v3H9z" fill="#000"/><path d="M7.500 11l1.500 1.500 2.500-3 M7.500 17l1.500 1.500 2.500-3 M14 11h3 M14 17h3" {S}/>',
'level':f'<path d="M5 20v-5 M12 20V10 M19 20V4" fill="none" stroke="#000" stroke-width="4"/>',
}
ico=lambda k,c='hi':f'<svg viewBox="0 0 24 24" class="{c}">{IC[k]}</svg>'
H4={'Сглобяване и завършване':'needle','Ако не се получава':'error','Вариант и персонализиране':'idea','Финална проверка':'check'}
def h3(t,k): return f'<div class="h3">{ico(k)}<span>{html.escape(t)}</span></div>'
MI_={'Приложение':'yarn','Начална проба':'steps','Място за вкарване':'target','Бримки върху куката':'hook','Цял ред и следващ ред':'grid','Типична грешка и поправка':'error','Къде ще го използваш':'idea','На английски':'book','Материали':'yarn','Размер':'ruler','Плътност':'grid','Бримки и техники':'hook','Ниво':'level','Ориентировъчно време':'clock'}
LAB=re.compile(r'<b>\s*([^<:]+?)\s*:\s*</b>\s*(.*)$',re.S)
def lab(b):
    m=LAB.match(b.get('x','')) if b['t']=='Normal' else None
    return (m[1],m[2]) if m else None
def table(b,cls=''):
    R=[[' '.join(q.get('x','') for q in c) for c in r] for r in b['rows']]
    if strip(R[0][0])=='Български' and len(R[0])==4:
        k=next(i for i,r in enumerate(R) if strip(r[0])=='Съкращение')
        return tb([[r[0],r[1],r[3]] for r in R[:k]],'c3x')+tb([[r[0],r[2]] for r in R[k:]],'ab')
    if strip(R[0][0])=='Ред/кръг': cls='pat'
    if strip(R[0][0])=='Понятие':   # речникът: по азбучен ред, две таблици на две страници
        D=sorted(R[1:],key=lambda r:strip(r[0]).lower()); k=int(CFG.get('gl',16))
        return tb([R[0]]+D[:k],cls)+'<div style="break-before:page"></div>'+tb([R[0]]+D[k:],cls)
    return tb(R,cls)
def tb(R,cls=''):
    n=len(R[0]); h=''.join(f'<th>{strip(c)}</th>' for c in R[0])
    body=''.join('<tr>'+''.join(f'<td>{re.sub("</?b>","",c)}</td>' for c in r)+'</tr>' for r in R[1:])
    long=' long' if len(R)>14 else ''
    return f'<table class="n{n} {cls}{long}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'
# ---------- блокове -> елементи; елемент = [html, вид, id] ----------
def items(bs,kind,P):
    """P = настройки на единицата: sc (мащаб по картинка), mv (преместване)"""
    out=[];k=0
    def meta(rows,cls=''):
        return '<div class="meta '+cls+'">'+''.join(f'<div class="mi">{ico(MI_[a],"mic")}<b>{a}:</b> {t}</div>' for a,t in rows)+'</div>'
    while k<len(bs):
        b=bs[k];s=strip(b.get('x',''))
        if b['t']=='img':
            n=int(b['name'][5:]); nx=bs[k+1] if k+1<len(bs) else {}
            ex=None; step=1
            if nx.get('t')=='Normal' and strip(nx.get('x','')).startswith('Фиг.'): ex=nx['x']; step=2
            sc=P.get('sc',{}).get(str(n),1)*P.get('s',1)
            if n in PAIR and step==1 and nx.get('t')=='img':
                m=PAIR[n]; h=f'<div class="fig"><div class="pair"><div style="width:{70 if m in(25,29) else 58}mm">{im(n,sc)}<div class="cap">{cap_of(n)}</div></div><div style="width:{44 if m in(25,29) else 56}mm">{im(m,sc)}<div class="cap">{cap_of(m)}</div></div></div></div>'; step=2
            else:
                h=f'<div class="fig">{im(n,sc)}<div class="cap">{cap_of(n,ex)}</div></div>'
            if n==122:
                h+='<div class="note">ВБ - въздушна бримка; ВП - висок пълнеж. * Трите начални ВБ се броят за първия ВП във всеки кръг. Условна схема, без основите и съединителните бримки.</div>'
            out.append([h,'fig',n]);k+=step;continue
        if b['t']=='table': out.append([table(b),'tab',0]);k+=1;continue
        if b['t']=='Heading 3' and not b['x'].startswith('<b>'): b=dict(b,t='Normal')   # абзац в стил заглавие (2.3)
        if b['t']=='Heading 3':
            m=re.match(r'(\d+\.\d+)\.\s*(.*)',s); q=re.match(r'(\d+)\.\s*(.*)',s); d=re.match(r'Ден (\d+)\.\s*(.*)',s)
            if m: h=f'<div class="h2"><span class="sn">{m[1]}</span><span>{html.escape(m[2])}</span></div>'
            elif d: h=f'<div class="dh"><span class="dn">Ден {d[1]}</span><span class="dt">{html.escape(d[2])}</span></div>'
            elif q: h=f'<div class="qh"><span class="qn">{q[1]}</span><span>{html.escape(q[2])}</span></div>'
            else: h=h3(s,{'Бримки и съкращения':'hook','Размери на куките':'ruler','Дебелина на преждата':'yarn','Кратка таблица за поправяне на грешки':'error','Формули за размери и количества':'grid','Преди да започнеш нов проект':'list','Празен работен запис за собствен модел':'steps'}.get(s,'yarn'))
            if s=='Преди да започнеш нов проект': h=h.replace('class="h3"','class="h3 brk"')
            out.append([h,'h',0]);k+=1;continue
        if b['t']=='Heading 4' and len(s)>70: b=dict(b,t='Normal',x=re.sub('</?b>','',b['x']))
        if b['t']=='Heading 4':
            out.append([h3(s,H4[s]) if s in H4 else f'<div class="h3 pt"><span>{html.escape(s)}</span></div>','h',0]);k+=1;continue
        L=lab(b)
        if kind=='days' and L and L[0]=='Време':
            r=lab(bs[k+1]); out.append([f'<div class="dm">{ico("clock","mic2")} {L[1]} {ico("book","mic2")} {r[1]}</div>','m',0]);k+=2;continue
        if kind=='days' and L and L[0]=='Цел':
            out.append([f'<div class="goal">{ico("target","mic2")} <b>Цел:</b> {L[1]}</div>','p',0]);k+=1;continue
        if L and L[0]=='Изпълнение': out.append([f'<div class="p"><b class="lb">Изпълнение:</b> {L[1]}</div>','p',0]);k+=1;continue
        if L and L[0] in MI_:
            rows=[]
            while k<len(bs) and lab(bs[k]) and lab(bs[k])[0] in MI_: rows.append(lab(bs[k]));k+=1
            out.append([meta(rows),'m',0]);continue
        if re.match(r'<b>[^<]+</b>$',b.get('x','')) and len(s)<80: out.append([h3(s,'book'),'h',0]);k+=1;continue
        if kind=='ref' and re.search(r'[=:]',s) and len(s)<170 and re.match(r'(Брой|Размер|При |Ориент|Метраж)',s): out.append([f'<div class="bullet">{b["x"]}</div>','p',0]);k+=1;continue
        out.append([f'<div class="p">{b["x"]}</div>','p',0]);k+=1
    for n,d in P.get('mv',{}).items():
        j=next((i for i,x in enumerate(out) if x[1]=='fig' and x[2]==int(n)),None)
        if j is None: continue
        x=out.pop(j); t=max(0,min(len(out),j+d))
        while 0<t<len(out) and out[t-1][1]=='h': t+=1      # не след заглавие
        out.insert(t,x)
    return out
# ---------- местене на фигурите до точките, за които са ----------
PLACE={1:{1:'1.1',2:'1.10',3:'1.12','T':'1.6'},2:{4:'2.3',6:'2.5',5:'2.7'},3:{7:'3.3',8:'3.4',9:'3.6',10:'3.10',11:'3.11'},5:{52:'5.3',53:'5.5',54:'5.6',55:'5.13'},
6:{56:'6.2',57:'6.5',58:'6.9',59:'6.10'},7:{60:'7.2',61:'7.6',62:'7.7',64:'7.9',63:'7.11'},8:{67:'8.4',66:'8.7',65:'8.8',68:'8.9'},9:{69:'9.3',70:'9.10'},
11:{129:'11.2',127:'11.5',128:'11.6',130:'11.7',131:'11.8','T':'11.12'},12:{132:'12.1','T':'12.4',133:'12.5',134:'12.13'}}
def place(c,bs):
    if c not in PLACE: return bs
    mv={};rest=[];k=0
    while k<len(bs):
        b=bs[k]
        if b['t']=='img':
            g=[b];k+=1
            if k<len(bs) and strip(bs[k].get('x','')).startswith('Фиг.'): g.append(bs[k]);k+=1
            mv.setdefault(PLACE[c][int(b['name'][5:])],[]).extend(g);continue
        if b['t']=='table' and 'T' in PLACE[c]: mv.setdefault(PLACE[c]['T'],[]).append(b);k+=1;continue
        rest.append(b);k+=1
    out=[];cur=None
    for b in rest:
        m=re.match(r'(\d+\.\d+)\.',strip(b.get('x',''))) if b['t']=='Heading 3' else None
        if m:
            if cur in mv: out+=mv.pop(cur)
            cur=m[1]
        out.append(b)
    if cur in mv: out+=mv.pop(cur)
    assert not mv,mv
    return out
# ---------- единици ----------
i0=next(i for i,b in enumerate(B) if strip(b.get('x',''))=='Въведение' and b['t']=='Heading 1')
U=[];part=None;lvl=None
for b in B[i0:]:
    s=strip(b.get('x',''))
    if b['t']=='Heading 1':
        m=re.match(r'ЧАСТ (\d)\. (\S+) - (.*)',s)
        if m: part=(int(m[1]),m[2],m[3].capitalize()); U.append({'id':f'part{m[1]}','k':'part','p':part,'b':[]})
        elif s.startswith('ДОПЪЛН'): U.append({'id':'extra','k':'extra','b':[]})
        else: U.append({'id':'intro' if s=='Въведение' else 'end','k':'plain','h':s,'b':[]})
        continue
    if b['t']=='Heading 2':
        m=re.match(r'Глава (\d+)\.\s*(.*)',s)
        if m: U.append({'id':f'ch{m[1]}','k':'ch','n':int(m[1]),'h':m[2],'b':[]})
        else: lvl=re.match(r'Ниво (\d) - (.*)',s).groups()
        continue
    if b['t']=='Heading 3':
        m=re.match(r'Техника (\d+)\.\s*(.*)',s); q=re.match(r'Проект №(\d+)\.\s*(.*)',s)
        if m: U.append({'id':f't{m[1]}','k':'tech','n':int(m[1]),'h':m[2],'b':[]});continue
        if q: U.append({'id':f'p{q[1]}','k':'proj','n':int(q[1]),'h':q[2],'lvl':lvl,'b':[]});continue
    U[-1]['b'].append(b)
U=[u for u in U if u['k']!='extra']
UT=[u for u in U if u['k']=='tech']; U=[u for u in U if u['k']!='tech']
UD={u['id']:u for u in U}
for u in U:
    if u['k']=='ch': u['b']=place(u['n'],u['b'])
LV={'Начинаещ':1,'Начинаещ с основни умения':2,'Напредващ начинаещ':3}
STEP=[('С','Старт','Избираш куката и преждата и правиш първите си бримки.'),('Т','Техника','Научаваш 12-те основни техники и поправяш грешките.'),('Е','Елементи','Плетеш форми, мотиви и кантове и ги съединяваш.'),('П','Проекти','Изплиташ 20 проекта - от разделител за книга до бебешко одеяло.'),('И','Измисляне','Четеш схеми и създаваш свои модели.')]
def uhtml(u,P=None):
    P=P if P is not None else CFG.get('u',{}).get(u['id'],{}); ld=P.get('ld'); st=f' style="line-height:{ld or LD};--pm:{P.get("pm",.5)}em;--fm:{P.get("fm",.7)}em"'
    if u['id']=='ch4' and not P.get('solo'):   # 12-те техники текат една след друга в главата
        return uhtml(u,dict(P,solo=1)).replace('</section>','')+''.join(re.sub(r'<section class="u"[^>]*>','',uhtml(v,P)).replace('</section>','') for v in UT)+'</section>'
    if u['k']=='part':
        n,L,name=u['p']; chs=[]; on=False
        for v in U:
            if v is u: on=True;continue
            if on and v['k']=='part': break
            if on and v['k']=='ch': chs.append(v)
        rows=''.join(f'<div class="sr{" on" if i==n-1 else ""}"><span class="sl">{a}</span><div><b>{b}</b><br>{c}</div></div>' for i,(a,b,c) in enumerate(STEP))
        lvs={'part4':['Ниво 1 - Първи стъпки: проекти 1-5','Ниво 2 - Практични аксесоари: проекти 6-10','Ниво 3 - Красиви и полезни плетива: проекти 11-15','Ниво 4 - Надграждане на уменията: проекти 16-20']}.get(u['id'],[])
        cl=''.join(f'<div class="pc"><b>Глава {v["n"]}</b> {html.escape(v["h"])}</div>' for v in chs)+''.join(f'<div class="pc">{x}</div>' for x in lvs)
        return f'<section class="partp" id="{u["id"]}"><div class="pt1">ЧАСТ {n}</div><div class="pt2">{name}</div><div class="srs">{rows}</div><div class="pcs"><div class="pch">В тази част</div>{cl}</div></section>'
    kind={'ch13':'days','ch15':'ref'}.get(u['id'],'')
    it=items(u['b'],kind,P)
    if u['k']=='proj':
        F=dict(lab(b) for b in u['b'] if lab(b) and lab(b)[0] in ('Ниво','Ориентировъчно време'))
        u['F']=F
        # карето: ниво + време на един ред, останалите полета отдолу
        j=next(i for i,x in enumerate(it) if x[1]=='m')
        rows=[lab(b) for b in u['b'] if lab(b) and lab(b)[0] in ('Материали','Размер','Плътност','Бримки и техники')]
        it=[x for x in it if x[1]!='m']
        n_=LV[strip(F['Ниво'])]; bars=''.join(f'<rect x="{3+i*7}" y="{15-i*5.5}" width="5" height="{6+i*5.5}" fill="{"#000" if i<n_ else "none"}" stroke="#000" stroke-width="1.3"/>' for i in range(3))
        card=f'<div class="card"><div class="cr"><div><svg viewBox="0 0 24 24" class="cic">{bars}</svg><span><b>Ниво</b><br>{F["Ниво"]}</span></div><div>{ico("clock","cic")}<span><b>Време</b><br>{F["Ориентировъчно време"]}</span></div></div>'+''.join(f'<div class="mi">{ico(MI_[a],"mic")}<b>{a}:</b> {t}</div>' for a,t in rows)+'</div>'
        head=f'<div class="ph" id="P{u["n"]}"><div class="num">{u["n"]}</div><div><div class="pl">Ниво {u["lvl"][0]} · {html.escape(u["lvl"][1])}</div><div class="pn">{html.escape(u["h"])}</div></div></div>'
        it.insert(0,[card,'m',0])
        body=''.join(x[0] for x in it)
        return f'<section class="u"{st}>{head}{body}</section>'
    if u['k']=='tech': head=f'<div class="th" id="{u["id"]}"><div class="tn">{u["n"]}</div><div><div class="pl">Техника {u["n"]} от 12</div><div class="pn">{html.escape(u["h"])}</div></div></div>'
    elif u['k']=='ch':
        lb=f'Глава {u["n"]}'; head=f'<div class="chh" id="{u["id"]}"><div class="cl">{lb}</div><div class="ct">{html.escape(u["h"])}</div></div>'
    else: head=f'<div class="chh" id="{u["id"]}"><div class="ct">{html.escape(u["h"])}</div></div>'
    body=''.join(x[0] for x in it)
    if u['k'] in('plain',): body=f'<div class="plain">{body}</div>'
    return f'<section class="u"{st}>{head}{body}</section>'
CSS=f"""
@page {{ size:148mm 210mm; bleed:5mm; margin:{MT}mm 12mm {MB}mm 12mm; @bottom-center {{ content:counter(page); font:8.5pt Inter; }} }}
@page :left {{ margin-left:{MO}mm; margin-right:{MI}mm; }} @page :right {{ margin-left:{MI}mm; margin-right:{MO}mm; }}
@page nonum {{ @bottom-center {{ content:none; }} }} @page full {{ margin:0; @bottom-center {{ content:none; }} }}
@page part {{ background:#ebebeb; }}
html {{ font-family:Lora; font-size:{PT}pt; line-height:{LD}; color:#000; hyphens:auto; hyphenate-limit-chars:6 3 3; hyphenate-character:"-"; font-variant-numeric:lining-nums; }} body {{ margin:0; }}
.p {{ margin:0 0 var(--pm,.5em); orphans:3; widows:3; text-align:justify; }} .plain .p {{ margin-bottom:var(--pm,.5em); }}
.lb {{ font-family:Inter; font-size:.94em; }}
.bullet {{ position:relative; padding-left:1.4em; margin:0 0 .3em; break-inside:avoid; }} .bullet::before {{ content:''; position:absolute; left:.35em; top:.55em; width:.4em; height:.4em; background:#000; border-radius:50%; }}
.h2,.h3,.dh,.qh {{ font-family:Inter; break-after:avoid; line-height:1.2; hyphens:manual; }}
.h2 {{ display:flex; gap:2.4mm; align-items:baseline; font-size:1.14em; font-weight:800; margin:1.05em 0 .4em; }}
.h2>span+span,.qh>span+span {{ flex:1; min-width:0; }} .h2 .sn {{ flex:none; font-size:.8em; background:#000; color:#fff; border-radius:1.2mm; padding:.5mm 1.6mm; }}
.h3.pt span {{ border-left:1.1mm solid #000; padding-left:2mm; font-size:1.06em; }} .brk {{ break-before:page; }} .h3 {{ display:flex; align-items:center; gap:2mm; font-size:1.02em; font-weight:700; margin:.85em 0 .3em; }} .h3 .hi {{ width:5mm; height:5mm; flex:none; }}
.u {{ break-before:page; }}
.chh {{ padding-bottom:3mm; border-bottom:1.4pt solid #000; margin:4mm 0 5mm; break-after:avoid; }} .chh .cl {{ font:700 9pt Inter; letter-spacing:.22em; text-transform:uppercase; margin-bottom:2mm; }} .chh .ct {{ font:800 20pt/1.1 Inter; hyphens:none; }}
.th,.ph {{ display:flex; align-items:center; gap:3.5mm; margin:0 0 3.2mm; padding-bottom:2.4mm; border-bottom:1.4pt solid #000; break-after:avoid; }}
.tn,.num {{ flex:none; width:13mm; height:13mm; border-radius:2mm; background:#000; color:#fff; font:800 20pt/13mm Inter; text-align:center; }} .tn {{ border-radius:50%; }} .th {{ margin-top:7mm; border-top:1.4pt solid #000; border-bottom:none; padding-top:3mm; padding-bottom:0; }}
.pl {{ font:600 7.6pt Inter; letter-spacing:.1em; text-transform:uppercase; margin-bottom:.8mm; }} .pn {{ font:800 15pt/1.12 Inter; hyphens:none; }}
.meta,.card {{ background:#ebebeb; border-radius:1.6mm; padding:2mm 3mm; margin:.4em 0 .7em; font-size:.95em; line-height:1.3; break-inside:avoid; }}
.mi {{ position:relative; padding-left:6.2mm; margin:.2em 0; break-inside:avoid; }} .mic {{ position:absolute; left:0; top:.1em; width:4.2mm; height:4.2mm; }} .mi b {{ font-family:Inter; font-size:.92em; }}
.cr {{ display:flex; gap:6mm; border-bottom:.6pt solid #000; padding-bottom:1.4mm; margin-bottom:1.4mm; }} .cr>div {{ flex:1; display:flex; gap:2mm; align-items:center; line-height:1.2; }} .cr b {{ font:700 .82em Inter; }} .cic {{ width:7mm; height:7mm; flex:none; }}
.dh {{ display:flex; align-items:baseline; gap:2.5mm; margin:1em 0 .25em; padding-top:.4em; border-top:.5pt solid #000; }} .dh .dn {{ flex:none; font:800 .82em Inter; background:#000; color:#fff; border-radius:1mm; padding:.5mm 1.8mm; text-transform:uppercase; }} .dh .dt {{ font-weight:800; font-size:1.06em; }}
.dm {{ font:500 .84em Inter; margin:0 0 .3em; break-after:avoid; }} .mic2 {{ width:3.4mm; height:3.4mm; vertical-align:-.7mm; margin-left:0; }} .dm .mic2:nth-of-type(2) {{ margin-left:3mm; }}
.goal {{ background:#ebebeb; border-radius:1.2mm; padding:1mm 2mm; margin:0 0 .5em; font-size:.95em; line-height:1.28; break-inside:avoid; break-before:avoid; }} .goal b {{ font-family:Inter; font-size:.92em; }}
.qh {{ display:flex; gap:2.4mm; align-items:baseline; font-weight:700; font-size:1.05em; margin:.95em 0 .3em; }} .qh .qn {{ flex:none; min-width:4.6mm; text-align:center; font-size:.8em; background:#000; color:#fff; border-radius:1.2mm; padding:.5mm 1.2mm; }}
.fig {{ margin:var(--fm,.7em) 0 calc(var(--fm,.7em) + .15em); break-inside:avoid; text-align:center; }} .fig img {{ display:inline-block; }} .cap {{ font:italic .88em/1.28 Lora; text-align:center; margin-top:.3em; hyphens:manual; }}
.pair {{ display:flex; justify-content:center; align-items:flex-end; gap:5mm; }} .pair>div {{ flex:none; }}
.note {{ font:.82em/1.3 Inter; margin:-.4em 0 .8em; text-align:center; }}
table {{ border-collapse:collapse; width:100%; break-inside:avoid; font:400 .86em/1.25 Inter; margin:.5em 0 .8em; hyphens:manual; }} table.long {{ break-inside:auto; }} tr {{ break-inside:avoid; }}
td,th {{ border:.5pt solid #000; padding:1mm 1.8mm; text-align:left; vertical-align:top; }} th {{ background:#dedede; font-weight:700; }}
.pat th:first-child {{ white-space:nowrap; padding-left:.3mm; padding-right:.3mm; }} .pat td:first-child,.pat th:first-child {{ width:13%; text-align:center; font-weight:700; }} .pat td:last-child,.pat th:last-child {{ width:15%; text-align:center; }}
.ab td:first-child {{ width:30%; font-weight:600; }} .n2 td:first-child {{ width:32%; font-weight:600; }} .trk td {{ padding:1.45mm 1.8mm; }} .trk td:first-child,.trk td:last-child {{ width:7%; text-align:center; }}
.cb {{ display:inline-block; width:3.4mm; height:3.4mm; border:.9pt solid #000; vertical-align:-.5mm; background:#fff; }}
.partp {{ page:part; break-before:page; hyphens:manual; }} .pt1 {{ font:700 11pt Inter; letter-spacing:.3em; margin-top:10mm; }} .pt2 {{ font:800 36pt/1.1 Inter; margin:1mm 0 8mm; padding-bottom:4mm; border-bottom:2pt solid #000; }}
.sr {{ display:flex; gap:4mm; align-items:center; margin:0 0 3mm; font:400 9.6pt/1.35 Inter; color:#666; }} .sr b {{ font-weight:700; }} .sl {{ flex:none; width:12mm; height:12mm; border-radius:50%; border:1.2pt solid #666; font:800 17pt/12mm Inter; text-align:center; }}
.sr.on {{ color:#000; font-size:11pt; }} .sr.on .sl {{ background:#000; color:#fff; border-color:#000; width:17mm; height:17mm; line-height:17mm; font-size:25pt; }}
.pcs {{ margin-top:7mm; background:#fff; border-radius:2mm; padding:3.500mm 5mm; }} .pch {{ font:800 9pt Inter; letter-spacing:.12em; text-transform:uppercase; margin-bottom:1.500mm; }} .pc {{ font:400 10pt/1.4 Inter; margin-bottom:1mm; }}
.front {{ page:nonum; break-after:page; }} .title {{ text-align:center; padding-top:46mm; height:130mm; position:relative; }} .title .t {{ font:800 30pt/1.1 Inter; text-transform:uppercase; hyphens:none; }} .title .s {{ font:400 13pt/1.45 Lora; margin-top:9mm; hyphens:none; }} .title .pub {{ position:absolute; bottom:0; width:100%; font:400 10pt Inter; }}
.imprint {{ font-size:8pt; line-height:1.4; padding-top:70mm; }} .imprint .p {{ text-align:left; }}
.toc {{ page:nonum; break-after:page; }} .toc .sk {{ font:800 18pt/1.05 Inter; padding-bottom:2mm; border-bottom:1.4pt solid #000; margin:0 0 2.500mm; }}
.toc ul {{ list-style:none; padding:0; margin:0; font:400 8.2pt/1.16 Inter; }} .toc li {{ margin:0 0 .22mm; }} .toc li.pp {{ font-weight:800; margin-top:.8mm; }} .toc li.sub {{ padding-left:5mm; }} .toc li.lv {{ padding-left:5mm; font-weight:700; font-size:7.800pt; margin-top:.5mm; }}
.toc a {{ color:#000; text-decoration:none; }} .toc a::after {{ content:leader('.') target-counter(attr(href),page); }}
.slot {{ page:full; break-before:page; height:210mm; }} .last {{ page:nonum; break-before:page; text-align:center; padding-top:60mm; font:400 9pt/1.5 Inter; }} .last .t {{ font-weight:800; font-size:12pt; text-transform:uppercase; }}
"""
def doc(inner,css=''): return f'<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{CSS}{css}</style></head><body>{inner}</body></html>'
def leaves(b):
    ch=getattr(b,'children',None)
    if type(b).__name__ in('LineBox','InlineReplacedBox','BlockReplacedBox') or not ch: yield b;return
    for c in ch: yield from leaves(c)
def fills(d):
    r=[]
    for pg in d.pages:
        pb=pg._page_box;top=pb.content_box_y()
        ls=[l for c in pb.children if type(c).__name__!='MarginBox' for l in leaves(c) if getattr(l,'height',0) and l.height>0]
        r.append((max(l.position_y+l.height for l in ls)-top)/pb.height if ls else 0)
    return r
def measure(u,P=None):
    return fills(HTML(string=doc(uhtml(u,P)),base_url='out/').render())
# ---------- цялата книга ----------
def book():
    toc=[]
    def li(a,t,c=''): toc.append(f'<li class="{c}"><a href="#{a}">{html.escape(t)}</a></li>')
    lv=None
    for u in U:
        if u['k']=='part': li(u['id'],f'Част {u["p"][0]} · {u["p"][2]}','pp')
        elif u['k']=='ch': li(u['id'],f'Глава {u["n"]} · {u["h"]}','sub')
        elif u['k']=='proj':
            if u['lvl']!=lv: lv=u['lvl']; toc.append(f'<li class="lv">Ниво {lv[0]} - {lv[1]}</li>')
            li(f'P{u["n"]}',f'{u["n"]}. {u["h"]}','sub')
        else: li(u['id'],u['h'],'pp')
    front=f"""<section class="front title"><div class="t">Плетене на<br>една кука<br>за начинаещи</div><div class="s">Овладей 12 основни техники на плетене<br>и изплети първите си 20 проекта<br>със системата С.Т.Е.П.И.</div><div class="pub">Издателство Златен Ключ<br>София, 2026</div></section>
<section class="front imprint"><div class="p"><b>{TITLE.upper()}</b><br>{SUB}</div><div class="p">Първо издание</div><div class="p">{ISBN}<br>София, 2026</div>
<div class="p">Всички права запазени © Издателство Златен Ключ, 2026<br>Моля, не възпроизвеждай, не копирай и не разпространявай съдържанието на тази книга по какъвто и да е начин без изричното съгласие на издателството!</div></section>
<section class="toc"><div class="sk">Съдържание</div><ul>{''.join(toc)}</ul></section>"""
    back=f"""<section class="slot"></section><section class="slot"></section><section class="last"><div class="t">Плетене на една кука<br>за начинаещи</div><div>Овладей 12 основни техники на плетене и изплети<br>първите си 20 проекта със системата С.Т.Е.П.И.</div><br><div>Първо издание</div><div>{ISBN}</div><div>София, 2026</div><br><div>Всички права запазени © Издателство Златен Ключ, 2026</div></section>"""
    H=doc(front+'<main>'+''.join(uhtml(u) for u in U)+'</main>'+back)
    open('out/vfit.html','w',encoding='utf-8').write(H)
    d=HTML('out/vfit.html',base_url='out/').render(); d.metadata.title=TITLE; d.write_pdf('out/vfit.pdf'); print('pages',len(d.pages))
    return fills(d)
if __name__=='__main__':
    r=book(); print(' '.join(f'{i}:{x:.2f}' for i,x in enumerate(r,1) if x<.8))
