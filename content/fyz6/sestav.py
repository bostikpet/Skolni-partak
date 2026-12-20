"""Argumenty: kořen ověřených nástrojů f7a254b, učivo 0890, vstup WebP, cílový ZIP."""
from pathlib import Path
import io,sys,json,zipfile,hashlib
from PIL import Image
here=Path(__file__).resolve().parent
tools,pack,img,out=map(Path,sys.argv[1:])
sys.path[:0]=[str(here.parents[1]/'media'),str(tools/'media')]
from pri_export import require,encode,digest
from check_book_media import audit,check_upgrade
from release_guard import check
from publication import validate
require(digest(pack.read_bytes())=='223a4fb37836dee4cf4d6aeba059c3621b04c74fc904a893d50fee6d8055eeac','Revidovat změnu databáze')
z=zipfile.ZipFile(pack)
raw=z.read('ucivo/fyz.json')
cs=json.loads(raw)['chapters']
photos=json.loads((here/'zdroje.json').read_text())
texts=[s.strip().splitlines()for s in (here/'kniha.txt').read_text().split('@')[1:]]
# Pořadí otázek od nuly, vázané na přesný otisk exportu. Jeden řádek na oddíl.
groups=[
['0 1 20-26 56-58','2-6 9 16 19 27-32','7 8 18 33-36 59','10-12 17 37-45','13-15 46-55'],
['0 1 5 7 20 22 27 31','2-4 6 21 23 24 32 36 39 43 46 50 53 57','8-19 28-30 33 37 38 40 44 45 47 51 52 54 58 59','25 26 34 35 41 42 48 49 55 56'],
['0-2 4 6 19-22 26 27 31','3 7-18 24 25 33 35 36 41 42 48 49 55 56 62 63','5 23 28-30 32 34 37-40 43-47 50-54 57-61 64'],
['0 1 4 7 20-22 33 36 41 43 48 50 55 57 62 64','8-19 23-28 34 35 37 39 40 42 44 46 47 49 51 53 54 56 58 60 61 63','2 3 29 30','5 6 31 32 38 45 52 59'],
['0-2 7 24 27-29 31 33 36','3 4 22 30 32 37 44 51 58','8-21 23 25 26 35 38-43 45-50 52-57 59-64','5 6 34'],
['0-3 6 7 10-12 43 44 48','8 9 14-24 41 47 50-52 55-57 60-62 65-67','4 5 25-40 46 53 54 58 59 63 64 68 69','13 42 45 49'],
['0-6 11 43','12 13 15-24 35-39 44-46 48 51 54 57','14 25-34 47 49 50 52 53 55 56 58 59','7-10 40-42'],
['0-2 6 40 41 43','3-5 9-31 44-47','32-36 48-54','7 8 37-39 42']]
legacy=['12245141','1123224','1213223','1213224','1312344','11232132','1114223423','12123232']
files={};sources=set();allids=set();used=set()
m=dict(format='skolni-partak-book',grade=6,schema=2,minReaderVersion='0.8.8.2',chapters=[])
for c,lines,ranges,mapping in zip(cs,texts,groups,legacy,strict=True):
 cid=lines[0];require(cid==c['id'] and len(mapping)==len(c['lesson']),cid)
 blocks=[];media=[];sections=[]
 def add(t,s,bid=None):
  require(0<len(s)<=12000,cid)
  blocks.append(dict(type=t,text=s,id=bid or f'b-{len(blocks):03}'))
 add('heading',c['title'],'uvod');add('paragraph',lines[1],'cil')
 for line in lines[2:]:
  a,t=line[0],line[1:]
  if a=='#':
   sections.append('sekce-%02d'%(len(sections)+1));add('heading',t,sections[-1])
  elif a=='*':
   k,alt=t.split('|');require(k not in used,k);used.add(k)
   mid='fyz_'+cid+'_'+k;path='books/media/'+mid+'.webp'
   data=files[path]=(img/(k+'.webp')).read_bytes()
   im=Image.open(io.BytesIO(data))
   if k in photos:
    meta=photos[k].copy();meta.pop('download');meta.pop('sha256')
    meta.update(kind='photo',changes='Náhled Wikimedia Commons převedený do WebP bez ořezu.')
   else:
    src='https://github.com/bostikpet/Skolni-partak/blob/content/fyz6/content/fyz6/diagramy.py#L'+str(next(i for i,s in enumerate((here/'diagramy.py').read_text().splitlines(),1) if s=="save('"+k+"')"))
    sources.add(src);meta=dict(kind='reference',source=src,credit='Školní parťák',license='CC0',changes='Vlastní výukové schéma, modelové údaje.')
   lic=meta['license']
   meta['licenseUrl']='https://creativecommons.org/'+('publicdomain/zero/1.0' if lic=='CC0' else 'licenses/'+lic.split()[1].lower()+'/'+lic.split()[2])+'/'
   media.append(dict(meta,id=mid,path=path,sha256=digest(data),width=im.width,height=im.height,alt=alt))
   blocks.append(dict(type='image',id='obr-'+k,mediaId=mid))
  elif a in '?+':
   q,ans=t.split('|')
   add('heading','Vyzkoušej si' if a=='?' else 'Rozšíření • '+q)
   if a=='?':add('paragraph',q)
   add('extra',('Řešení – ' if a=='?' else '')+ans)
  elif a in '!=~':add({'!':'definition','=':'definition','~':'summary'}[a],('Častá chyba • ' if a=='!' else '')+t)
  else:add('paragraph',line)
 qs=c['questions'];links={}
 for section,group in zip(sections,ranges,strict=True):
  for spec in group.split():
   n=list(map(int,spec.split('-')))
   for i in range(n[0],n[-1]+1):
    q=qs[i];key=q['id']
    require(key not in allids and q['options'][q['correct']] and q['explanation'] and len(set(q['options']))==len(q['options']),key)
    links[key]=section;allids.add(key)
 require(len(qs)==len(links) and blocks[-1]['type']=='summary',cid)
 aliases={'text_'+str(i):sections[int(n)-1] for i,n in enumerate(mapping)}
 aliases.update({f'sekce-{i:02}':'uvod'for i in range(len(sections)+1,251)})
 b=dict(schema=1,version=2,subject='fyz',grade=6,chapterId=cid,title=c['title'],blocks=blocks,media=media,coverMediaId=media[0]['id'],anchorAliases=aliases,
        questionAudit=dict(sourcePackSHA256=digest(raw),sectionByQuestion=links,questionIds=[q['id']for q in qs]))
 files['books/fyz/'+cid+'.json']=encode(b)
 m['chapters'].append(dict(subject='fyz',chapterId=cid,contentVersion=2))
require(len(allids)==500 and len(sources)==8 and set(photos)<=used,'pokrytí')
m['entries']=[dict(path=k,bytes=len(v),sha256=digest(v)) for k,v in sorted(files.items())]
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w')as dst:
 for k,v in [('manifest.json',encode(m)),*sorted(files.items())]:dst.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(buf)as book:
 audit('fyz',z,None,book,original_sources=sources,first_release=True)
 check_upgrade(book,book)
validate(buf)
print(len(allids),digest(encode(m)),digest(buf.getvalue()))
with out.open('xb') as f:f.write(buf.getvalue())
