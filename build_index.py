import re,os,glob,html
ROOT=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
head=old[:old.find('<h2>')]
head=head.replace('Each page has a search box','Covers 2020 to present. Each page has a search box')
out=[head.rstrip('\n')]
for y in range(2026,2019,-1):
    fs=sorted(glob.glob(os.path.join(ROOT,'%d-transcripts'%y,'%d-*.html'%y)),key=lambda p:os.path.basename(p)[:-5],reverse=True)
    if not fs: continue
    out.append('<h2>%d</h2>'%y)
    for f in fs:
        t=re.search(r'<h1>(.*?)</h1>',open(f,encoding='utf-8').read()).group(1)
        out.append('<p class=r><a href="%d-transcripts/%s">%s</a></p>'%(y,os.path.basename(f),t))
open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write('\n'.join(out)+'\n')
print('index rows',sum(1 for l in out if l.startswith('<p class=r>')))
