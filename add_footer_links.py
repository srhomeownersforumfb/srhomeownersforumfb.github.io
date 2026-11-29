import json,glob,os,re
docs=json.load(open('month_docs.json'));n=0
for f in sorted(glob.glob('2026-transcripts/2026-*.html')):
    mo=os.path.basename(f)[5:7];s=open(f,encoding='utf-8').read()
    s=re.sub(r' &middot; <a href="https://docs\.google[^"]*">[^<]*</a>| &middot; <a href="\.\./search\.html">[^<]*</a>','',s)
    add=' &middot; <a href="../search.html">&#128269; Search all transcripts</a>'
    if mo in docs: add=' &middot; <a href="https://docs.google.com/document/d/%s/edit?usp=sharing">Monthly summary &amp; breakdown (Google Doc)</a>'%docs[mo]+add
    t='<a href="../index.html">&larr; All transcripts</a>'
    if t in s: s=s.replace(t,t+add,1);open(f,'w',encoding='utf-8').write(s);n+=1
print(n)
