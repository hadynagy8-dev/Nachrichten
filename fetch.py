import json,re,html,time,urllib.request,urllib.error,urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone
UA={'User-Agent':'Mozilla/5.0'}
CONTENT='{http://purl.org/rss/1.0/modules/content/}encoded'
DCDATE='{http://purl.org/dc/elements/1.1/}date'

def get(u,depth=4):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read())
    except urllib.error.HTTPError as e:
        if e.code in (301,302,303,307,308) and depth:
            return get(urllib.parse.urljoin(u,e.headers['Location']),depth-1)
        raise

def getraw(u,depth=3):
    try:
        return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
    except urllib.error.HTTPError as e:
        if e.code in (301,302,303,307,308) and depth:
            return getraw(urllib.parse.urljoin(u,e.headers['Location']),depth-1)
        raise

def clean(s):
    s=re.sub(r'(?i)<br\s*/?>','\n',s)
    return re.sub(r'[ \t]+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip()

def oneline(s):
    return re.sub(r'\s+',' ',clean(s)).strip()

def teaser(s,limit=420):
    s=oneline(s)
    if len(s)<=limit:return s
    cut=s[:limit]
    p=max(cut.rfind('. '),cut.rfind('! '),cut.rfind('? '))
    if p>120:return cut[:p+1]
    p=cut.rfind(' ')
    return (cut[:p] if p>0 else cut).rstrip(',;:')+' …'

def when(s):
    s=(s or '').strip()
    if not s:return None
    try:return parsedate_to_datetime(s)
    except Exception:pass
    try:return datetime.fromisoformat(s.replace('Z','+00:00'))
    except Exception:return None

def iso(dt):
    if dt is None:return None
    if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat(timespec='seconds')

def key(o):
    dt=when(o.get('time'))
    return dt.timestamp() if dt else 0

RESSORT={'politik':'Politik','wirtschaft':'Wirtschaft','finanzen':'Finanzen','sport':'Sport','feuilleton':'Feuilleton','gesellschaft':'Gesellschaft','wissen':'Wissen','technik-motor':'Technik','stil':'Stil','reise':'Reise','rhein-main':'Rhein-Main','karriere-hochschule':'Karriere','panorama':'Panorama','kultur':'Kultur','medien':'Medien','muenchen':'München','bayern':'Bayern','leben':'Leben','auto':'Auto','reise':'Reise'}

def rss(src,u,limit):
    out=[]
    root=ET.fromstring(getraw(u))
    ch=root.find('channel')
    items=ch.findall('item') if ch is not None else root.findall('.//item')
    for it in items:
        if len(out)>=limit:break
        def f(tag):
            e=it.find(tag)
            return (e.text or '').strip() if e is not None and e.text else ''
        title=oneline(f('title'))
        link=f('link')
        if not title or not link:continue
        desc=oneline(f('description')) or oneline(f(CONTENT))
        if not desc:continue
        cat=oneline(f('category'))
        path=[p for p in urllib.parse.urlparse(link).path.split('/') if p]
        ressort=cat or RESSORT.get(path[1] if len(path)>1 and path[0]=='aktuell' else (path[0] if path else ''),'')
        out.append({'id':src+':'+(f('guid') or link),'src':src,'title':title,'topline':ressort,
          'text':teaser(desc),'url':link,'time':iso(when(f('pubDate') or f(DCDATE))) or iso(datetime.now(timezone.utc)),
          'ressort':ressort,'teaser':True})
    return out

def src_of(u):
    h=urllib.parse.urlparse(u or '').hostname or ''
    if 'spiegel' in h:return 'spiegel'
    if 'sueddeutsche' in h:return 'sz'
    if 'faz.net' in h:return 'faz'
    return 'tagesschau'

try: old={o['id']:o for o in json.load(open('data.json',encoding='utf-8'))['items']}
except Exception: old={}

new={}
# Tagesschau (ARD-aktuell API): full text, as before
try:
    news=[n for n in get('https://www.tagesschau.de/api2u/news/')['news'] if n.get('type')=='story'][:60]
    items=[]
    for n in news:
        iid=n['sophoraId']
        if iid in old and old[iid].get('text'):
            old[iid]['title']=n['title'];items.append(old[iid]);continue
        text=''
        try:
            d=get(n['details']);parts=[]
            for c in d.get('content',[]):
                if c.get('type')=='text':parts.append(clean(c['value']))
                elif c.get('type')=='headline':parts.append('## '+clean(c['value']))
            text='\n'.join(p for p in parts if p)
            time.sleep(0.15)
        except Exception as e:print('fail',iid,e)
        items.append({'id':iid,'src':'tagesschau','title':n['title'],'topline':n.get('topline',''),'text':text or n.get('firstSentence',''),
          'url':n.get('shareURL') or n.get('detailsweb'),'time':n['date'],'ressort':n.get('ressort','')})
    for o in items:o['src']='tagesschau'
    new['tagesschau']=items
    print('tagesschau',len(items))
except Exception as e:
    print('tagesschau failed',e)

# RSS feeds: headline + teaser from the publisher's own feed, link out for the full text
FEEDS=[('spiegel',['https://www.spiegel.de/schlagzeilen/index.rss'],30),
       ('sz',['https://rss.sueddeutsche.de/rss/Topthemen','https://rss.sueddeutsche.de/alles'],30),
       ('faz',['https://www.faz.net/rss/aktuell/'],40)]
for src,urls,limit in FEEDS:
    got=[];seen=set()
    for u in urls:
        try:
            for it in rss(src,u,limit):
                if it['id'] in seen:continue
                seen.add(it['id']);got.append(it)
        except Exception as e:print(src,'feed failed',u,e)
    got.sort(key=key,reverse=True)
    new[src]=got[:limit]
    print(src,len(new[src]))

CAP={'tagesschau':80,'spiegel':40,'sz':30,'faz':50}
by_id={}
for src,items in new.items():
    for it in items:by_id[it['id']]=it
for o in old.values():
    if o['id'] in by_id:continue
    o['src']=o.get('src') or src_of(o.get('url'))
    by_id[o['id']]=o
out=[]
for src,cap in CAP.items():
    lst=sorted([i for i in by_id.values() if i.get('src')==src],key=key,reverse=True)[:cap]
    out+=lst
out.sort(key=key,reverse=True)
out=out[:300]
json.dump({'items':out},open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
from collections import Counter
print('items',len(out),dict(Counter(i.get('src') for i in out)))
