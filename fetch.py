import json,re,html,time,urllib.request
UA={'User-Agent':'Mozilla/5.0'}
import urllib.error,urllib.parse
def get(u,depth=4):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read())
    except urllib.error.HTTPError as e:
        if e.code in (301,302,303,307,308) and depth:
            return get(urllib.parse.urljoin(u,e.headers['Location']),depth-1)
        raise
def clean(s):
    s=re.sub(r'(?i)<br\s*/?>','\n',s)
    return re.sub(r'[ \t]+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip()
try: old={o['id']:o for o in json.load(open('data.json',encoding='utf-8'))['items']}
except Exception: old={}
news=[n for n in get('https://www.tagesschau.de/api2u/news/')['news'] if n.get('type')=='story'][:60]
out=[]
for n in news:
    iid=n['sophoraId']
    if iid in old and old[iid].get('text'):
        old[iid]['title']=n['title']; out.append(old[iid]); continue
    text=''
    try:
        d=get(n['details']); parts=[]
        for c in d.get('content',[]):
            if c.get('type')=='text': parts.append(clean(c['value']))
            elif c.get('type')=='headline': parts.append('## '+clean(c['value']))
        text='\n'.join(p for p in parts if p)
        time.sleep(0.15)
    except Exception as e: print('fail',iid,e)
    out.append({'id':iid,'title':n['title'],'topline':n.get('topline',''),'text':text or n.get('firstSentence',''),
      'url':n.get('shareURL') or n.get('detailsweb'),'time':n['date'],'ressort':n.get('ressort','')})
for o in old.values():
    if o['id'] not in {x['id'] for x in out}: out.append(o)
out.sort(key=lambda o:o['time'],reverse=True)
json.dump({'items':out[:300]},open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('items',len(out[:300]))
