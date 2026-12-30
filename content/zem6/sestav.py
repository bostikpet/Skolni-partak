"""python sestav.py UCIVO.zip PREDCHOZI.zip NOVY.zip"""
import io, json, re, sys, zipfile
from pathlib import Path
from PIL import Image

here = Path(__file__).resolve().parent
repo = here.parents[1]
sys.path.insert(0, str(repo / 'media'))
from pri_export import digest, encode, require
from check_book_media import audit, next_chapter

pack, baseline, out = map(Path, sys.argv[1:])
require(digest(baseline.read_bytes()) == '6172a1725c046e14a6bb92f981e3a06ab2715b24d33d3136a721fd205e2860ab', 'Očekáván ověřený Zemepis-6-v1.zip')
previous = zipfile.ZipFile(baseline)
lessons = zipfile.ZipFile(pack)
raw = lessons.read('ucivo/zem.json')
require(digest(raw) == '5b097c90a39999711ff32d33e32e05689cb110c65043434992358919f90814d9',
        'Změněná databáze – znovu posoudit vazby otázek')
chapters = json.loads(raw)['chapters']
photos = json.loads((here / 'zdroje.json').read_text())
origin = 'https://github.com/bostikpet/Skolni-partak/blob/37be67ea67b79c0a6db2e5a2cef3d02527cef0f5/content/zem6/grafy.py#L'
charts = dict(zip('poradi stin faze pasma sit kopec plan azimut'.split(), (27,40,56,66,76,92,104,123)))
sources = {origin + str(i) for i in charts.values()}
files, used, texts = {}, set(), {}
for name in ['vesmir.txt', 'mapy.txt']:
    for line in (here / name).read_text().splitlines():
        if line.startswith('@'):
            cid = 'zem-' + line[1:]
            require(cid not in texts, cid)
            texts[cid] = []
        elif line.strip():
            texts[cid].append(line)
require(list(texts) == [c['id'] for c in chapters], 'Pořadí kapitol')
# Číslo oddílu pro každou otázku v ověřeném pořadí databáze. Rozsahy zahrnují obě meze.
groups = {
 'vesmir':['1-2 9 12 17 19 25','0 4 6 8 11 13 15 16 18 27','3 5 14 26 30-39','7 10 20-24 28-29'],
 'planety':['0 14 24 25 29 30-39','7 9 13 15 17 20 21 22 28','1 2 5 6 8 12 16 18 19 23','3 4 10 11 26 27'],
 'zeme':['0 7 8 19 22 23','3 9-11 14 16 24','1 2 4 15 18 28 30-39','5 6 12 13 17 20 21 25-27 29'],
 'pohyby':['0-2 12 20 21 28 30-39','3-5 11 13 14 22 25 29','6-10 15-19 23 24 26 27'],
 'mesic':['0-2 13 15','3-5 14 16-19 28 30-39','6-10 20-22','11 12 23-27 29'],
 'cas':['1-3 11 42-53','0 4-6 10','12-41','7-9 54-59'],
 'sit':['1 2 5 7-10','0 3 4 6','12-31 44-59','11 32-43 60-62'],
 'mapy':['0 1 9','2-5','6-8 28-59','10-27'],
 'meritko':['0 1 9','2-4 10-53','5 6','7 8 54-59'],
 'teren':['0-4 57','12-43','5-7 44-52 55 58','8-11 53 54 56 59 60']}
def picture(key, alt, mid):
    require(key not in used, key)
    used.add(key)
    if key in photos:
        meta = photos[key].copy()
        meta.pop('download')
        meta.pop('sha256')
        meta.update(kind='reference' if key in ('7.0','7.2') else 'photo',
                    changes='Náhled Wikimedia Commons převeden do WebP bez ořezu.')
    else:
        meta = dict(kind='reference', source=origin+str(charts[key]), credit='Školní parťák',
                    license='CC0', licenseUrl='https://creativecommons.org/publicdomain/zero/1.0/',
                    changes='Původní výukové schéma vytvořené pro tuto kapitolu.')
    path = 'books/media/' + mid + '.webp'
    files[path] = previous.read(path)
    with Image.open(io.BytesIO(files[path])) as im:
        return dict(meta, id=mid, path=path, sha256=digest(files[path]), width=im.width, height=im.height, alt=alt)

manifest = dict(format='skolni-partak-book', schema=2, grade=6, minReaderVersion='0.8.8.2', chapters=[])
ids = set()
for c in chapters:
    cid = c['id']
    key = cid[4:]
    lines = texts[cid]
    blocks, media, sections = [], [], []
    def add(t, s, bid=None):
        blocks.append(dict(id=bid or f'b-{len(blocks):03}', type=t, text=s))
    add('heading', c['title'], 'uvod')
    add('paragraph', lines[0], 'cil')
    for line in lines[1:]:
        mark, s = line[0], line[1:]
        if mark == '#':
            sections.append(f'sekce-{len(sections)+1:02}')
            add('heading', s, sections[-1])
        elif mark == '*':
            k, alt = s.split('|')
            mid = f'zem_{key}_{len(media)+1:02}'
            media.append(picture(k, alt, mid))
            blocks.append(dict(type='image', id='obr-'+mid, mediaId=mid))
        elif mark == '?':
            q, ans = s.split('|')
            add('heading', 'Zkus odpovědět')
            add('paragraph', q)
            add('paragraph', 'Řešení – '+ans)
        elif mark in '=+!':
            add({'=':'definition','+':'extra','!':'summary'}[mark], s)
        else:
            add('paragraph', line)
    require(blocks[-1]['type']=='summary' and len(sections)==len(groups[key]), cid)
    qs = c['questions']
    links = {}
    for section, group in zip(sections, groups[key]):
        for term in group.split():
            ends = term.split('-')
            require(len(ends) <= 2 and int(ends[0]) <= int(ends[-1]) < len(qs), term)
            for n in range(int(ends[0]), int(ends[-1])+1):
                q = qs[n]
                require(q['id'] not in ids and q['options'][q['correct']] and q['explanation'], cid)
                ids.add(q['id'])
                links[q['id']] = section
    require(len(links)==len(qs),cid)
    aliases = {'text_'+str(n):sections[min(n,len(sections)-1)] for n in range(len(c['lesson']))}
    b = dict(schema=1,grade=6,subject='zem',chapterId=cid,title=c['title'],
             coverMediaId=next(m['id'] for m in media if m['kind']=='photo'),media=media,blocks=blocks,
             anchorAliases=aliases,questionAudit=dict(sourcePackSHA256=digest(raw),
             questionIds=[q['id'] for q in qs],sectionByQuestion=links))
    path = f'books/zem/{cid}.json'
    old = previous.read(path)
    require(media == json.loads(old)['media'], 'Ověř změnu médií ' + cid)
    files[path] = next_chapter(old, b, legacy_sections=True)
    version = json.loads(files[path])['version']
    manifest['chapters'].append(dict(subject='zem',chapterId=cid,contentVersion=version))
require(used==set(photos)|set(charts) and len(ids)==504,'Pokrytí')
routes = re.findall(r'"[0-9-]+ (zem-[a-z]+) ',(repo/'app/logic/TextbookPages.java').read_text())
require(len(routes)==7 and set(routes)<=texts.keys(),'Stránky')
manifest['entries'] = [dict(path=p,bytes=len(v),sha256=digest(v)) for p,v in sorted(files.items())]
buf = io.BytesIO()
with zipfile.ZipFile(buf,'w') as z:
    for p,v in [('manifest.json',encode(manifest)), *sorted(files.items())]:
        z.writestr(zipfile.ZipInfo(p),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(buf) as z:
    audit('zem',lessons,previous,z,original_sources=sources)
    # Released manifest pins chapter and media hashes independently of ZIP compression.
    require(digest(z.read('manifest.json')) == '592bc28e2e3261ccf4fa5f7da92cc0ce05be2f9f02d0da7618ce5271133be89c',
            'Změna vydané v2 vyžaduje jako základ v2 a novou verzi.')
with out.open('xb') as f:
    f.write(buf.getvalue())
print(len(ids),len(routes),digest(buf.getvalue()))
