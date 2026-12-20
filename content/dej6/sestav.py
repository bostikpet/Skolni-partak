"""python3 sestav.py UCIVO.zip DEJEPIS_V1.zip VYSTUP.zip"""
import io, json, sys, zipfile
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'media'))
from pri_export import require,digest,encode
from check_book_media import audit,check_upgrade,LICENSES
pack,baseline,out=map(Path,sys.argv[1:])
require(digest(pack.read_bytes())=='223a4fb37836dee4cf4d6aeba059c3621b04c74fc904a893d50fee6d8055eeac','Změněná databáze')
require(digest(baseline.read_bytes())=='0251d8b44f222776f534346ea8205f84b19ff9fa5dfe1f9a661eb0b8d955cf87','Očekáván Dejepis-6-v1.zip')
previous=zipfile.ZipFile(baseline)
lessons=zipfile.ZipFile(pack)
raw=lessons.read('ucivo/dej.json')
chapters=json.loads(raw)['chapters']
parts=[s.strip().splitlines() for s in (here/'text.txt').read_text().split('@')[1:]]
require([s[0] for s in parts]==[c['id'] for c in chapters],'kapitoly')
photos=json.loads((here/'zdroje.json').read_text())
alts=dict(line.split('|') for line in (here/'foto.txt').read_text().splitlines())
alts.update(osa='Na ose sleduj šest po sobě jdoucích let. Každá mezera odpovídá jednomu roku.',
 vychod='Najdi čtyři centra od západu k východu. Pocházejí z různých dob.',
 recke='Sleduj námořní cestu z Kréty k pevnině a dál k Tróji.',
 rim='Které moře musela překonat flotila z Kartága na Sicílii?')
keys=['0 0-1','1 osa','2-1','3','4','5','6-5','7-5 26-0','8-6 vychod','9-3','10','23-1','12-5 recke','13','22-0','15','16','17-1','18 rim','19-3','20 25-0','21']
files={};sources=set();questions=set()
manifest=dict(format='skolni-partak-book',schema=2,grade=6,minReaderVersion='0.8.8.2',chapters=[])
for c,lines,pics in zip(chapters,parts,keys,strict=True):
 cid,h1,p1,h2,p2,task,h3,p3,summary=lines
 blocks=[];media=[];links={};aliases={'text_0':'zaklad'}
 def add(i,t,s):
  blocks.append(dict(id=i,type=t,text=s))
 def photo(k):
  mid='dej_'+cid+'_'+str(len(media)+1)
  path='books/media/'+mid+'.webp'
  data=files[path]=previous.read(path)
  im=Image.open(io.BytesIO(data))
  if k in photos:
   meta=photos[k].copy()
   meta.pop('download')
   meta.pop('sha256')
   meta.update(kind='photo',changes='Zmenšený náhled z Wikimedia Commons převedený do WebP bez ořezu.')
  else:
   src='https://github.com/bostikpet/Skolni-partak/blob/content/dej6/content/dej6/mapy.py#'+k
   sources.add(src)
   meta=dict(source=src,kind='reference',license='CC0',credit='Školní parťák',changes='Původní časová osa.')
   if k!='osa':
    meta.update(credit='Školní parťák • Natural Earth, naturalearthdata.com (public domain)',changes='Vlastní orientační mapa na podkladu dnešního pobřeží Natural Earth 1:50 mil.')
  media.append(dict(meta,id=mid,path=path,sha256=digest(data),width=im.width,height=im.height,alt=alts[k],
                    licenseUrl='https://creativecommons.org/'+LICENSES[meta['license']]+'/'))
  blocks.append(dict(id='obr-'+k,type='image',mediaId=mid))
  if k in ('vychod','recke','rim'):
   add('legenda','paragraph','Červené body označují místa, modrá vodu. Sever je nahoře. Pro orientaci používáme dnešní pobřeží bez státních hranic. '+alts[k])
 add('uvod','heading',c['title'])
 add('cil','paragraph',h1 if h1.endswith('?') else 'Základní učivo • '+h1)
 photo(pics.split()[0])
 add('sekce-01','paragraph',p1)
 add('sekce-02','heading',h2)
 if len(pics.split())>1:photo(pics.split()[1])
 add('vyklad','paragraph',p2)
 add('zaklad','paragraph',c['lesson'][0].removeprefix('Dějepis 6, SPN, s. 21–35 a 43–44. '))
 add('sekce-03','heading','Rozšíření • '+h3)
 add('dale','extra',p3)
 add('sekce-04','heading','Zkus odpovědět')
 q,a=task.split('|')
 add('ukol','paragraph',q)
 add('reseni','extra','Možné řešení – '+a)
 for j,lesson in enumerate(c['lesson'][1:],1):
  bid='sekce-%02d'%(4+j)
  aliases['text_'+str(j)]=bid
  title,_,body=lesson.partition('\n')
  add(bid,'heading',['','Základní pojmy','Důležité souvislosti','Pojmy k procvičení','Jak látku pochopit'][j] if body else 'Proč vznikalo písmo?')
  add('pojmy-'+str(j),'definition' if body else 'paragraph',body or lesson)
 add('souhrn','summary',summary)
 for i,q in enumerate(c['questions']):
  answer=q['options'][q['correct']]
  require(answer and q['explanation'] and q['id'] not in questions,q['id'])
  questions.add(q['id'])
  if cid=='obdobi':
   bid=['zaklad','sekce-05','zaklad','sekce-05','sekce-05','zaklad','zaklad','zaklad','sekce-05','sekce-01'][i]
  else:
   j=1+(i%15)//5 if i<25 else 4
   if i<25:require(q['keywords'][0] in c['lesson'][j],q['id'])
   if i<15:require(answer.strip(' .').lower() in c['lesson'][j].lower(),q['id'])
   bid=aliases['text_'+str(j)]
  links[q['id']]=bid
 require(set(links.values())<={b['id']for b in blocks},cid)
 b=dict(schema=1,grade=6,subject='dej',chapterId=cid,version=2,title=c['title'],coverMediaId=media[0]['id'],
        media=media,blocks=blocks,anchorAliases=aliases,questionAudit=dict(sourcePackSHA256=digest(raw),questionIds=list(links),sectionByQuestion=links))
 path='books/dej/'+cid+'.json'
 old=json.loads(previous.read(path))
 require(old['version']==1 and dict(old,version=2)==b,cid)
 files[path]=encode(b)
 manifest['chapters'].append(dict(subject='dej',chapterId=cid,contentVersion=2))
require(len(questions)==610 and len(files)==51,'pokrytí')
manifest['entries']=[dict(path=k,bytes=len(v),sha256=digest(v))for k,v in sorted(files.items())]
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w')as z:
 for k,v in [('manifest.json',encode(manifest)),*sorted(files.items())]:
  z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(buf)as book:
 audit('dej',lessons,previous,book,original_sources=sources)
 check_upgrade(book,book)
 require(digest(book.read('manifest.json'))=='c6a49295ace0f16bef7de0092b06758f7c6e1d4eef6c35bf2b0ce287158d54e9','Další změny vyžadují základ v2')
 print(digest(buf.getvalue()))
with out.open('xb')as f:f.write(buf.getvalue())
