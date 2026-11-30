import json,glob,os,re,sys
Y=sys.argv[1] if len(sys.argv)>1 else '2026'
docs=json.load(open('month_docs.json' if Y=='2026' else 'month_docs_%s.json'%Y));n=0
MN=['','January','February','March','April','May','June','July','August','September','October','November','December']
CSS='.k{display:flex;gap:.8em;margin:.2em 0;padding:.35em .4em;border-radius:6px}.k:hover{background:#f2f2f2}.k>a:first-child{flex:none;align-self:flex-start;font:600 .8em/1.6 ui-monospace,monospace;text-decoration:none;background:#e6e6e6;color:#333;border-radius:6px;padding:0 .5em}.k>a:first-child:hover{background:#cde}p>span>a{all:unset;cursor:pointer;color:#05c;text-decoration:underline}.tip{font-size:.85em;margin:.4em 0 .8em;padding:.5em .8em;border-radius:8px;background:#eef4ff;color:#124}@media(prefers-color-scheme:dark){.k:hover{background:#262626}.k>a:first-child{background:#333;color:#ccc}.k>a:first-child:hover{background:#444}p>span>a{color:#8cf}.tip{background:#22303f;color:#cde}}'
MOB='@media(max-width:600px){body{font-size:17px;margin:1em auto;padding:0 .8em}h1{font-size:1.2em}button{width:100%;padding:.7em 1em}input{font-size:16px}.k,p{gap:.6em}.k>a:first-child,p a{font-size:.75em}.tip{font-size:.8em}}'
BTN='Copy all transcript text from this meeting'
for f in sorted(glob.glob(Y+'-transcripts/'+Y+'-*.html')):
    b=os.path.basename(f);mo=int(b[5:7]);s=open(f,encoding='utf-8').read()
    vurl=re.search(r'<p><a href="(https://www\.youtube\.com/watch\?v=[^"&]*)">Video</a>',s).group(1)
    s=re.sub(r'<!--k-->.*?<!--/k-->','',s,flags=re.S)
    s=s.replace('</div><p><a href="'+vurl+'">Video</a><span>Watch on YouTube</span></p>','</div>')
    s=re.sub(r'<!--t-->.*?<!--/t-->','',s,flags=re.S)
    s=re.sub(r'<style>(.*?)\.k\{display.*?</style>',r'<style>\1</style>',s,count=1,flags=re.S) if '.k{display' in s and False else s
    s=re.sub(r'\.k\{display:flex.*?(?=</style>)','',s,count=1,flags=re.S)
    s=s.replace('</style>',CSS+MOB+'</style>',1)
    s=re.sub(r'<meta name="viewport"[^>]*>','',s)
    s=s.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',1)
    title=re.search(r'<h1>(.*?)</h1>',s).group(1)
    d=docs.get('%02d'%mo)
    top=(('<div class=k><a href="https://docs.google.com/document/d/%s/edit?usp=sharing">Summary</a><a href="https://docs.google.com/document/d/%s/edit?usp=sharing">%s '+Y+' summary &amp; breakdown (Google Doc)</a></div>')%(d,d,MN[mo])) if d else ''
    rows='<div class=k><a href="../index.html">All</a><a href="../index.html">All transcripts</a></div><div class=k><a href="../search.html">Search</a><a href="../search.html">Search all transcripts</a></div>'
    vp='<p><a href="%s">Video</a><span><a href="%s">Watch this video on YouTube in its entirety</a></span></p>'%(vurl,vurl)
    k='<!--k-->'+top+vp+rows+'<!--/k-->'
    e=s.find('</div>')+6
    s=s[:e]+k+s[e:]
    s=re.sub(r'(<button onclick="[^"]*?setTimeout\(function\(\)\{b\.textContent=\')[^\']*(\'\},1500\)\}\)">)[^<]*</button>',r'\g<1>'+BTN+r'\2'+BTN+'</button>',s,count=1)
    s=re.sub(r'<input id=q placeholder="[^"]*"','<input id=q placeholder="Search transcript for '+title.replace('&','&amp;')+'"',s,count=1)
    tip='<!--t--><div class=tip>&#128070; Tip: click any <b>timestamp</b> below (like <b>1:29</b>) to jump to that exact moment in the YouTube video.</div><!--/t-->'
    i=s.find('<p><a href="https://www.youtube.com/watch?v=',s.find('<input id=q'))
    s=s[:i]+tip+s[i:]
    open(f,'w',encoding='utf-8').write(s);n+=1
print(n)
