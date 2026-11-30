import re,os,sys,json,glob,html,datetime
ROOT=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(ROOT)
ns={}; exec('\n'.join(l for l in open(os.path.join(ROOT,'add_footer_links.py'),encoding='utf-8').read().splitlines() if l.startswith(('CSS=','MOB=','BTN=','MN='))),ns)
CSS,MOB,BTN,MN=ns['CSS'],ns['MOB'],ns['BTN'],ns['MN']
MON={'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
SKIP=('motion activated',)
PARTS={'Q8uq_KfhtJI':1,'0Ab1tVzxcno':2,'b1lGDqCCW7A':1,'EnTm8IpF1pc':2}  # same-day split videos, ordered by content
OVERRIDE={'p8A8AmMeV-c':'2020-08-15'}  # annual meeting held the day of upload
CORR=[tuple(x.strip() for x in l.split('=>',1)) for l in open(os.path.join(SRC,'corrections.txt'),encoding='utf-8').read().splitlines() if '=>' in l and not l.startswith('#')]
def parse_name(fn):
    m=re.match(r'(\d\d)-(\d\d)-(\d{4}) (.*) \[([^\]]+)\]\.html$',fn)
    mo,d,y,body,vid=m.groups(); return datetime.date(int(y),int(mo),int(d)),body.replace('⧸','/'),vid
def title_date(body,year):
    m=re.search(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s*(\d{1,2})(?:st|nd|rd|th)?\b',body,re.I)
    if m: mo,d=MON[m.group(1).lower()],int(m.group(2))
    else:
        m=re.search(r'(?<!\d)(\d{1,2})\s*[/.\-]\s*(\d{1,2})(?!\d)',body)
        if not m: return None
        mo,d=int(m.group(1)),int(m.group(2))
    try: return datetime.date(year,mo,d)
    except ValueError: return None
def classify(body):
    b=body.lower(); part=None
    mp=re.search(r'\b(?:part|pt)\.?\s*([12])\b',b)
    if mp: part=int(mp.group(1))
    z=' (Zoom)' if 'zoom' in b else ''
    if 'enrichment' in b: lab='Owner Enrichment Committee Emergency Preparedness Workshop'
    elif 'capital projects' in b: lab='Capital Projects Forum'
    elif 'annual' in b: lab='Annual Meeting'
    elif 'special' in b: lab=('Special Zoom Meeting' if 'zoom' in b else 'Special Board Meeting' if 'board' in b else 'Special Meeting')+(' – Sewer Discussion' if 'sewer' in b else '')
    elif 'zoom meeting' in b: lab='Zoom Meeting'
    elif 'work plan' in b: lab='Work Plan Board Meeting'
    elif 'work' in b: lab='Board Work Session'+z
    elif 'meeting' in b: lab='Board Meeting'
    else: lab=re.sub(r'\s+',' ',body).strip()
    return lab,part
def plan():
    items=[]
    for y in range(2020,2026):
        for f in sorted(glob.glob(os.path.join(SRC,str(y),'*.html'))):
            fn=os.path.basename(f); fd,body,vid=parse_name(fn)
            if any(k in body.lower() for k in SKIP): items.append(dict(skip=True,fn=fn,body=body)); continue
            td=title_date(body,fd.year); how='title'
            if vid in OVERRIDE: dt=datetime.date.fromisoformat(OVERRIDE[vid]); how='override'
            elif td and abs((td-fd).days)<=3: dt=td
            else:
                lab0,_=classify(body)
                dt=fd if (fd.weekday() in (4,5) and 'Forum' not in lab0) else fd-datetime.timedelta(days=1); how='file' if dt==fd else 'file-1'
            lab,part=classify(body); flag=''
            if vid in PARTS: part=PARTS[vid]
            if lab=='Board Work Session' and dt.weekday()==5: lab='Board Meeting'; flag='Saturday "Work Session" relabeled Board Meeting'
            if lab=='Board Meeting' and dt.weekday()==4: lab='Board Work Session'; flag='Friday "Board Meeting" relabeled Work Session'
            items.append(dict(skip=False,f=f,fn=fn,vid=vid,date=dt,how=how,lab=lab,part=part,flag=flag,year=dt.year))
    # dedupe same date/label/part
    from collections import defaultdict
    g=defaultdict(list)
    for it in items:
        if not it['skip']: g[(it['date'],it['lab'],it['part'])].append(it)
    for k,v in g.items():
        if len(v)>1 and len({str(it['part']) for it in v})<len(v):
            v.sort(key=lambda it:(last_ts(it['f']),it['vid']))
            for i,it in enumerate(v): it['part']='%s%s'%(it['part'] or '',chr(97+i)) if it['part'] else i+1; it['flag']=(it['flag']+'; ' if it['flag'] else '')+'same-day videos numbered by length'
    for it in items:
        if it['skip']: continue
        it['title']='%s %d, %d – %s%s'%(MN[it['date'].month][:3],it['date'].day,it['date'].year,it['lab'],' (Part %s)'%it['part'] if it['part'] else '')
        sl=re.sub(r'[^a-z0-9]+','-',it['lab'].lower()).strip('-')+('-part-%s'%it['part'] if it['part'] else '')
        it['out']='%s-%s.html'%(it['date'].isoformat(),sl)
    return items
def last_ts(f):
    s=open(f,encoding='utf-8').read(); m=re.findall(r'&t=(\d+)s"',s); return int(m[-1]) if m else 0
def first_ts(f):
    s=open(f,encoding='utf-8').read(); m=re.search(r'&t=(\d+)s"',s); return int(m.group(1)) if m else 0
ROW=re.compile(r'<p><a href="https://www\.youtube\.com/watch\?v=([^&"]+)&t=(\d+)s" target="_blank">([^<]+)</a><span>(.*?)</span></p>',re.S)
def build_page(it,raw):
    title=it['title']; et=html.escape(title,quote=False); vid=it['vid']; vurl='https://www.youtube.com/watch?v='+vid
    st=re.search(r'<style>.*?</style>',raw,re.S).group(0)
    rows=raw[raw.find('<p><a href="'+vurl+'&t='):]
    for a,b in CORR: rows=rows.replace(a,b)
    mb=re.search(r'<button onclick=.*?</button>',raw,re.S).group(0)
    mb=re.sub(r"(setTimeout\(function\(\)\{b\.textContent=')[^']*('\},1500\)\}\)\">)[^<]*</button>",r'\g<1>'+BTN+r'\2'+BTN+'</button>',mb,count=1)
    inp='<input id=q placeholder="Search transcript for '+et.replace('&','&amp;') if False else '<input id=q placeholder="Search transcript for '+et+'" oninput="var v=this.value.toLowerCase();document.querySelectorAll(\'p\').forEach(function(p,i){if(i)p.classList.toggle(\'dim\',v&&p.textContent.toLowerCase().indexOf(v)<0)})">'
    css=st.replace('</style>',CSS+MOB+'</style>')
    tip='<div class=tip>&#128070; Tip: click any <b>timestamp</b> below (like <b>1:29</b>) to jump to that exact moment in the YouTube video.</div>'
    k='<!--k--><p><a href="%s">Video</a><span><a href="%s">Watch this video on YouTube in its entirety</a></span></p><div class=k><a href="../index.html">All</a><a href="../index.html">All transcripts</a></div><div class=k><a href="../search.html">Search</a><a href="../search.html">Search all transcripts</a></div><!--/k-->'%(vurl,vurl)
    disc='<div style="font-size:.8em;opacity:.75;margin:.2em 0 1em">Unofficial, unedited YouTube auto-caption transcript for convenience. Not official minutes; names and words may be wrong. </div>'
    return '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s | SROA Transcript</title>\n%s\n<h1>%s</h1>%s%s\n%s\n%s\n<!--t-->%s<!--/t-->%s'%(et,css,et,disc,k,mb,inp,tip,rows)
def main(mode):
    items=plan(); n=0
    for it in items:
        if it['skip']: print('SKIP',it['fn']); continue
        print(it['date'],it['date'].strftime('%a'),it['how'].ljust(8),it['out'].ljust(62),it['title'],'  !! '+it['flag'] if it['flag'] else '')
    if mode=='dry': return
    docs={}
    for it in items:
        if it['skip']: continue
        raw=open(it['f'],encoding='utf-8').read()
        d=os.path.join(ROOT,'%d-transcripts'%it['year']); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,it['out']),'w',encoding='utf-8').write(build_page(it,raw)); n+=1
        docs.setdefault(it['year'],[]).append((it,raw))
    for y,lst in docs.items():
        lst.sort(key=lambda x:x[0]['out']); D=[];R=[]
        for i,(it,raw) in enumerate(lst):
            D.append([it['out'],it['title'],it['vid']])
            for m in ROW.finditer(raw):
                t=html.unescape(m.group(4))
                for a,b in CORR: t=t.replace(a,b)
                R.append([i,int(m.group(2)),m.group(3),t])
        open(os.path.join(ROOT,'%d-transcripts'%y,'search-index.js'),'w',encoding='utf-8').write('window.IDX='+json.dumps({'docs':D,'rows':R},ensure_ascii=False,separators=(',',':'))+';')
    print('pages',n)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'dry')
