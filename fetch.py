import json,re,html,time,urllib.request,urllib.error,urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone

UA={'User-Agent':'Mozilla/5.0 (compatible; NachrichtenApp/1.0; +https://hadynagy8-dev.github.io/Nachrichten/)'}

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
    
    s=re.sub(r'(?i)<br\s*/?>','\n',s or '')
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

# ---------------------------------------------------------------- Themen
TOPICS=['Politik','Wirtschaft','Sport','Kultur','Wissen','Technik','Panorama','Regional','Sonstiges']

CATMAP={
 'politik':'Politik','inland':'Politik','ausland':'Politik','international':'Politik','internationales':'Politik',
 'bundespolitik':'Politik','europa':'Politik','eu':'Politik','meinung':'Politik','investigativ':'Politik',
 'deutschland':'Politik','schweiz':'Politik','österreich':'Politik','luxemburg':'Politik','ostbelgien':'Politik',
 'innenpolitik':'Politik','außenpolitik':'Politik','aussenpolitik':'Politik','zeitgeschichte':'Politik',
 'wirtschaft':'Wirtschaft','finanzen':'Wirtschaft','unternehmen':'Wirtschaft','geld':'Wirtschaft','börse':'Wirtschaft',
 'konjunktur':'Wirtschaft','arbeitsmarkt':'Wirtschaft','märkte':'Wirtschaft','wirtschaftspolitik':'Wirtschaft',
 'wirtschaft & geld':'Wirtschaft','wirtschaft und geld':'Wirtschaft',
 'sport':'Sport','fussball':'Sport','fußball':'Sport','bundesliga':'Sport','tennis':'Sport','formel 1':'Sport',
 'olympia':'Sport','handball':'Sport','basketball':'Sport','eishockey':'Sport','sportpolitik':'Sport','ski':'Sport',
 'kultur':'Kultur','feuilleton':'Kultur','literatur':'Kultur','musik':'Kultur','kunst':'Kultur','theater':'Kultur',
 'film':'Kultur','medien':'Kultur','design':'Kultur','mode':'Kultur','architektur':'Kultur','leute & stars':'Panorama',
 'wissen':'Wissen','wissenschaft':'Wissen','forschung':'Wissen','gesundheit':'Wissen','medizin':'Wissen',
 'klima':'Wissen','umwelt':'Wissen','psychologie':'Wissen','bildung':'Wissen','schule':'Wissen','technik & wissen':'Wissen',
 'technik':'Technik','technologie':'Technik','digital':'Technik','netzwelt':'Technik','internet':'Technik',
 'auto':'Technik','motor':'Technik','mobilität':'Technik','computer':'Technik','ki':'Technik',
 'panorama':'Panorama','vermischtes':'Panorama','leute':'Panorama','gesellschaft':'Panorama','chronik':'Panorama',
 'unterhaltung':'Panorama','reise':'Panorama','reisen':'Panorama','leben':'Panorama','promis':'Panorama','kurioses':'Panorama',
 'regional':'Regional','berlin':'Regional','hamburg':'Regional','bayern':'Regional','nordrhein-westfalen':'Regional',
 'hessen':'Regional','sachsen':'Regional','sachsen-anhalt':'Regional','thüringen':'Regional','brandenburg':'Regional',
 'baden-württemberg':'Regional','rheinland-pfalz':'Regional','saarland':'Regional','niedersachsen':'Regional',
 'bremen':'Regional','schleswig-holstein':'Regional','mecklenburg-vorpommern':'Regional','wien':'Regional',
 'niederösterreich':'Regional','oberösterreich':'Regional','steiermark':'Regional','kärnten':'Regional',
 'salzburg':'Regional','tirol':'Regional','vorarlberg':'Regional','burgenland':'Regional','oberkärnten':'Regional',
 'osttirol':'Regional','zürich':'Regional','basel':'Regional','bern':'Regional','graubünden':'Regional',
 'luzern':'Regional','st. gallen':'Regional','aargau':'Regional','wallis':'Regional','waadt':'Regional',
 'genf':'Regional','tessin':'Regional','kanton':'Regional',
}

PATHMAP={'politik':'Politik','inland':'Politik','ausland':'Politik','international':'Politik','internationales':'Politik',
 'wirtschaft':'Wirtschaft','finanzen':'Wirtschaft','unternehmen':'Wirtschaft','maerkte':'Wirtschaft','geld':'Wirtschaft',
 'sport':'Sport','fussball':'Sport','tennis':'Sport','formel-1':'Sport','olympia':'Sport',
 'kultur':'Kultur','feuilleton':'Kultur','literatur':'Kultur','musik':'Kultur','kunst':'Kultur','medien':'Kultur','film':'Kultur',
 'wissen':'Wissen','wissenschaft':'Wissen','gesundheit':'Wissen','klima':'Wissen','umwelt':'Wissen','bildung':'Wissen',
 'netzwelt':'Technik','technik':'Technik','digital':'Technik','auto':'Technik','mobilitaet':'Technik','computer':'Technik',
 'panorama':'Panorama','vermischtes':'Panorama','leute':'Panorama','reise':'Panorama','gesellschaft':'Panorama',
 'chronik':'Panorama','berlin':'Regional','hamburg':'Regional','bayern':'Regional',
 'schweiz':'Politik','oesterreich':'Politik'}

KEYWORDS=[
 ('Sport',r'(?i)(Bundesliga|DFB|Champions League|Europa League|Bayern|Borussia|Dortmund|Schalke|Werder|Eintracht|Tennis|Formel 1|Grand Prix|Olympia|Handball|Basketball|Eishockey|Skifahr|Nationalmannschaft|Trainer|Pokal|Verein|Schach-WM|Weltcup|Meisterschaft|Aufsteiger|Absteiger|Ligaspiel|Spieltag|Torschütze|Nationalspieler|\bEM\b|\bWM\b|\bSieg\b|\bNiederlage\b|\bSpiel\b|\bTor\b|\bLiga\b|\bKader\b|\bRennen\b|\bTeam\b)'),
 ('Technik',r'(?i)(\bKI\b|künstliche[nr]? Intelligenz|Software|\bApple\b|Google|Microsoft|Smartphone|ChatGPT|OpenAI|Nvidia|Cyber|Hacker|Algorithmus|Datenleck|\bApp\b|iPhone|Android|Server|\bCloud\b|Quantencomputer|Roboter|Halbleiter|\bChip|Plattform|Glasfaser|Mobilfunk|Datencenter|Internet)'),
 ('Wissen',r'(?i)(Studie|Forschung|Forscher|Wissenschaft|Weltraum|Weltall|Klima|Erderwärmung|Medizin|Gesundheit|Psychologie|Archäolog|Physik|Biologie|Artenschutz|Impfung|Krebs|Demenz|Astronom|Universität|Virus|Chemie)'),
 ('Wirtschaft',r'(?i)(Börse|Dax|Aktie|Konjunktur|Inflation|EZB|Zinsen|Unternehmen|Milliarden|Millionen Euro|Gewinn|Umsatz|Insolvenz|Arbeitsmarkt|Tarif|Wirtschaft|Preise|Zölle|Export|Handelsstreit|Ölpreis|Bitcoin|Konzern|Bank|Steuer|Rente|Miete|Energie|Schulden|Budget|Haushalt|Krise|Gehalt)'),
 ('Kultur',r'(?i)(\bFilm\b|\bKino\b|\bSerie\b|Musik|Album|Theater|Oper|Literatur|Roman|\bBuch\b|Kunst|Museum|Ausstellung|Schauspieler|Regisseur|Design|Mode|Konzert|Festival|Feuilleton|Autor|Bestseller)'),
 ('Politik',r'(?i)(Bundestag|Bundesrat|Regierung|Koalition|Minister|Kanzler|Ministerpräsident|Landesregierung|Senat|Wahl|AfD|SPD|CDU|CSU|Grüne|FDP|Linke|FPÖ|ÖVP|SPÖ|SVP|Trump|Putin|Nato|Asyl|Migration|Gesetz|Partei|Präsident|Ukraine|Gaza|Nahost|\bEU\b|Landtag|Volksabstimmung|Nationalrat|Bundesrat|Diplomat|Botschafter|Sanktionen|Bundeswehr|Verteidigung|Opposition|Fraktion|Gipfel|Bürgermeister|Verfassung|Justiz)'),
 ('Panorama',r'(?i)(Unfall|Polizei|Feuerwehr|Gericht|Prozess|Urteil|Haft|Feuer|Sturm|Hochwasser|\bTier\b|Kurios|Vermisst|Leiche|Reise|Urlaub|Bahnhof|Flugzeug|Unglück|Explosion|Anschlag|Kriminal|Überfall|Diebstahl|Brand|Verletzte|Tote|Rettung|Wetter)'),
 ('Regional',r'(?i)(Wien|Zürich|Berlin|Hamburg|München|Graz|Linz|Salzburg|Innsbruck|Klagenfurt|Basel|Bern|Luzern|St\. Gallen|Luxemburg|Eupen|Potsdam|Dresden|Leipzig|Köln|Frankfurt|Stuttgart|Hannover|Bremen|Kiel|Mainz|Saarbrücken|Erfurt|Magdeburg|Schwerin|Düsseldorf)'),
]

SRC_DEFAULT={'heise':'Technik','golem':'Technik'}

def norm(s):
    return re.sub(r'\s+',' ',(s or '').strip().lower())

def topic_of(title,cats,url,ressort='',hint='',desc='',src=''):
    if hint:return hint
    for c in ([ressort] if ressort else [])+list(cats or []):
        t=CATMAP.get(norm(c))
        if t:return t
    try:
        segs=[s for s in urllib.parse.urlparse(url or '').path.split('/') if s]
    except Exception:
        segs=[]
    for s in segs[:3]:
        t=PATHMAP.get(norm(s))
        if t:return t
    for hay in (title or '',desc or ''):
        for topic,pat in KEYWORDS:
            if re.search(pat,hay):return topic
    return SRC_DEFAULT.get(src,'Sonstiges')

# ------------------------------------------------------- Bezahl-/frei-Erkennung
# 'paid' = Quelle kennzeichnet den Artikel als Abo-Inhalt
# 'free' = öffentlich-rechtliches/freies Angebot ohne Bezahlschranke
# ''     = die Quelle sagt es im Feed nicht (dann zeigt die App nichts an)
FREE_SRC={'tagesschau','dw','orf','srf','taz','brf'}

def paid_of(src,title,url,flags,cats=None):
    t=title or ''
    if (flags or {}).get('premium'):return 'paid'
    if re.search(r'(?i)\[\s*premium\s*\]',t):return 'paid'
    if re.search(r'(?i)\[\s*plus\s*\]',t):return 'paid'
    for c in (cats or []):
        if re.match(r'(?i)^plus\b',c.strip()):return 'paid'
    u=url or ''
    if '/premium/' in u or 'beitrag_plus' in u or '/plus/' in u:return 'paid'
    if src in FREE_SRC:return 'free'
    return ''

def strip_flags(t):
    t=re.sub(r'(?i)\s*\[\s*(premium|plus)\s*\]\s*$','',t or '').strip()
    return t

# ---------------------------------------------------------------- RSS/Atom
def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:el.tag=el.tag.split('}',1)[1]
    return root

def child_text(el,names):
    for n in names:
        c=el.find(n)
        if c is not None:
            if c.text and c.text.strip():return c.text
            if len(c):return ''.join(c.itertext())
    return ''

def parse_feed(raw):
    root=strip_ns(ET.fromstring(raw))
    items=root.findall('.//item') or root.findall('.//entry')
    out=[]
    for it in items:
        title=child_text(it,['title'])
        link=''
        for c in it.findall('link'):
            if c.text and c.text.strip():link=c.text.strip();break
            if c.get('href'):link=c.get('href').strip();break
        if not link:
            g=it.find('guid')
            if g is not None and g.text and g.text.strip().startswith('http'):link=g.text.strip()
        desc=child_text(it,['description','summary','encoded','content'])
        date=child_text(it,['pubDate','date','published','updated'])
        cats=[]
        for c in it.findall('category')+it.findall('subject'):
            if c.get('term'):cats.append(c.get('term'))
            if c.get('label') and (c.text or '').strip():cats.append(c.get('label'))
            if c.text and c.text.strip():cats.append(c.text.strip())
        flags={}
        for c in it.findall('premium'):
            if (c.text or '').strip().lower()=='true':flags['premium']=True
        for c in it.findall('paid-content'):
            if (c.text or '').strip().lower()=='true':flags['premium']=True
        for c in it.findall('category'):
            if (c.get('label') or '')=='accessCategory' and 'PLUS' in (c.text or '').upper():flags['premium']=True
        guid=child_text(it,['guid','id']) or link
        out.append({'title':oneline(title),'link':link,'desc':desc,'date':date,'cats':cats,'flags':flags,'guid':guid})
    return out

def rss(src,u,limit,hint=''):
    out=[]
    for it in parse_feed(getraw(u)):
        if len(out)>=limit:break
        title=strip_flags(oneline(it['title']))
        link=it['link']
        if not title or not link:continue
        cats=[]
        for c in it['cats']:
            c=re.sub(r'(?i)^plus\s*-\s*','',c.strip())
            if c and len(c)<40:cats.append(c)
        top=cats[0] if cats else ''
        desc=it['desc'] or ''
        paid=paid_of(src,it['title'],link,it['flags'],it['cats'])
        out.append({'id':src+':'+(it['guid'] or link),'src':src,'source':SRCNAME.get(src,src),'title':title,
          'topline':top,'text':teaser(desc) if desc else '','url':link,
          'time':iso(when(it['date'])) or iso(datetime.now(timezone.utc)),
          'ressort':top,'topic':topic_of(title,cats,link,'',hint,desc,src),'paid':paid,'teaser':True})
    return out

def src_of(u):
    h=(urllib.parse.urlparse(u or '').hostname or '').replace('www.','')
    for k,v in (('spiegel.','spiegel'),('sueddeutsche.','sz'),('faz.net','faz'),('tagesschau.','tagesschau'),
                ('dw.com','dw'),('orf.at','orf'),('derstandard.','derstandard'),('diepresse.','presse'),
                ('kurier.at','kurier'),('kleinezeitung.','kleinezeitung'),('nzz.ch','nzz'),('srf.ch','srf'),
                ('watson.ch','watson'),('blick.ch','blick'),('wort.lu','wort'),('brf.be','brf'),
                ('zeit.de','zeit'),('taz.de','taz'),('handelsblatt.','handelsblatt'),('tagesspiegel.','tagesspiegel'),
                ('stern.de','stern'),('heise.de','heise'),('golem.de','golem')):
        if k in h:return v
    return 'tagesschau'

SRCNAME={'tagesschau':'Tagesschau','dw':'DW','spiegel':'Spiegel','sz':'SZ','faz':'FAZ','zeit':'Zeit','taz':'taz',
 'handelsblatt':'Handelsblatt','tagesspiegel':'Tagesspiegel','stern':'stern','heise':'heise','golem':'Golem',
 'orf':'ORF','derstandard':'Standard','presse':'Presse','kurier':'Kurier','kleinezeitung':'Kleine Zeitung',
 'nzz':'NZZ','srf':'SRF','watson':'watson','blick':'Blick','wort':'Luxemburger Wort','brf':'BRF'}

# Quelle: (Feeds mit optionalem Themen-Hinweis, max. Artikel pro Lauf)
FEEDS=[
 ('dw',[('https://rss.dw.com/rdf/rss-de-all','')],20),
 ('spiegel',[('https://www.spiegel.de/schlagzeilen/index.rss','')],22),
 ('sz',[('https://rss.sueddeutsche.de/rss/Topthemen',''),('https://rss.sueddeutsche.de/alles','')],18),
 ('faz',[('https://www.faz.net/rss/aktuell/','')],25),
 ('zeit',[('https://newsfeed.zeit.de/index','')],14),
 ('taz',[('https://taz.de/!p4608;rss/','')],14),
 ('handelsblatt',[('https://www.handelsblatt.com/contentexport/feed/schlagzeilen','')],14),
 ('tagesspiegel',[('https://www.tagesspiegel.de/contentexport/feed/home','')],14),
 ('stern',[('https://www.stern.de/feed/standard/all/','')],10),
 ('heise',[('https://www.heise.de/rss/heise-atom.xml','')],14),
 ('golem',[('https://www.golem.de/rss.php?feed=RSS2.0','')],10),
 ('orf',[('https://rss.orf.at/news.xml','')],16),
 ('derstandard',[('https://www.derstandard.at/rss',''),('https://www.derstandard.at/rss/inland','Politik'),
                 ('https://www.derstandard.at/rss/wirtschaft','Wirtschaft'),('https://www.derstandard.at/rss/sport','Sport'),
                 ('https://www.derstandard.at/rss/kultur','Kultur'),('https://www.derstandard.at/rss/wissenschaft','Wissen')],20),
 ('presse',[('https://www.diepresse.com/rss',''),('https://www.diepresse.com/rss/politik','Politik'),
            ('https://www.diepresse.com/rss/wirtschaft','Wirtschaft'),('https://www.diepresse.com/rss/sport','Sport'),
            ('https://www.diepresse.com/rss/kultur','Kultur'),('https://www.diepresse.com/rss/meinung','')],16),
 ('kurier',[('https://kurier.at/xml/rss','')],14),
 ('kleinezeitung',[('https://www.kleinezeitung.at/rss','')],10),
 ('nzz',[('https://www.nzz.ch/recent.rss','')],16),
 ('srf',[('https://www.srf.ch/news/bnf/rss/1646','')],16),
 ('watson',[('https://www.watson.ch/api/1.0/rss/index.xml','')],10),
 ('blick',[('https://www.blick.ch/rss.xml','')],14),
 ('wort',[('https://www.wort.lu/de/rss','')],10),
 ('brf',[('https://brf.be/feed/','')],8),
]

CAP={'tagesschau':50}
for s,feeds,l in FEEDS:CAP[s]=l

try: old={o['id']:o for o in json.load(open('data.json',encoding='utf-8'))['items']}
except Exception: old={}

new={}

# Tagesschau (ARD-aktuell API): Volltext, wie bisher
try:
    news=[n for n in get('https://www.tagesschau.de/api2u/news/')['news'] if n.get('type')=='story'][:55]
    items=[]
    for n in news:
        iid=n['sophoraId']
        if iid in old and old[iid].get('text'):
            old[iid]['title']=n['title']
            old[iid]['ressort']=n.get('ressort','')
            old[iid]['topic']=topic_of(n['title'],[],n.get('shareURL') or '',n.get('ressort',''),'','','tagesschau')
            old[iid]['paid']='free'
            old[iid]['source']='Tagesschau'
            items.append(old[iid]);continue
        text=''
        try:
            d=get(n['details']);parts=[]
            for c in d.get('content',[]):
                if c.get('type')=='text':parts.append(clean(c['value']))
                elif c.get('type')=='headline':parts.append('## '+clean(c['value']))
            text='\n'.join(p for p in parts if p)
            time.sleep(0.15)
        except Exception as e:print('fail',iid,e)
        url=n.get('shareURL') or n.get('detailsweb')
        items.append({'id':iid,'src':'tagesschau','source':'Tagesschau','title':n['title'],'topline':n.get('topline',''),
          'text':text or n.get('firstSentence',''),'url':url,'time':n['date'],'ressort':n.get('ressort',''),
          'topic':topic_of(n['title'],[],url,n.get('ressort',''),'','','tagesschau'),'paid':'free'})
    new['tagesschau']=items
    print('tagesschau',len(items))
except Exception as e:
    print('tagesschau failed',e)

# RSS-Feeds: Überschrift + Vorspann der Verlage, Volltext nur beim Original
for src,feeds,limit in FEEDS:
    got=[];seen=set()
    for u,hint in feeds:
        try:
            for it in rss(src,u,limit,hint):
                if it['id'] in seen:continue
                seen.add(it['id']);got.append(it)
        except Exception as e:print(src,'feed failed',u,e)
    got.sort(key=key,reverse=True)
    new[src]=got[:limit]
    print(src,len(new[src]))

by_id={}
for src,items in new.items():
    for it in items:by_id[it['id']]=it
for o in old.values():
    if o['id'] in by_id:continue
    o['src']=o.get('src') or src_of(o.get('url'))
    o['source']=o.get('source') or SRCNAME.get(o['src'],o['src'])
    if not o.get('topic'):o['topic']=topic_of(o.get('title',''),[o.get('topline','')],o.get('url',''),'','',o.get('text',''),o['src'])
    p=paid_of(o['src'],o.get('title',''),o.get('url',''),{},[o.get('topline','')])
    o['paid']=o.get('paid') or p
    by_id[o['id']]=o

out=[]
for src,cap in CAP.items():
    lst=sorted([i for i in by_id.values() if i.get('src')==src],key=key,reverse=True)[:cap]
    out+=lst
out.sort(key=key,reverse=True)
out=out[:380]
json.dump({'items':out},open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

from collections import Counter
print('items',len(out))
print('sources',dict(Counter(i.get('src') for i in out)))
print('topics',dict(Counter(i.get('topic') for i in out)))
print('paid',dict(Counter(i.get('paid') for i in out)))
