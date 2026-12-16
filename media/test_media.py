"""Run after student tests on the disposable emulator, using the restored v5 book."""
from pathlib import Path
exec(compile(Path('test-import.py').read_text().split('try:\n    make_fixtures()',1)[0],'helpers','exec'))
assert adb('shell','getprop','ro.kernel.qemu').strip()=='1'

def snapshot(name):
    export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-',name)
    with zipfile.ZipFile(name) as z:
        catalog=json.loads(z.read('books/catalog.json'))
        book=json.loads(z.read('books/objects/'+catalog['pri/mekkysi']['hash']))
        for im in book['media']:
            assert sha(z.read('books/objects/'+im['sha256']))==im['sha256']
        return catalog,book,json.loads(z.read('nastaveni.json')),{k:z.read(k) for k in z.namelist() if k.startswith(('ucivo/','plany/'))}

def patch(name,base,reserve,images,files,ok=True):
    m=dict(format='skolni-partak-book',grade=6,schema=3,minReaderVersion='0.8.7.4',
           subject='pri',chapterId='mekkysi',baseVersion=base,contentVersion=base+1,
           reserve=reserve,media=images)
    bookzip(name,files,m);import_book(name,ok)

try:
    cat,book,prefs,other=snapshot('origin.zip')
    assert cat['pri/mekkysi']['version']==5
    slot=dict(id='photo_extra',blockId='extra_block',after=book['blocks'][0]['id'])
    patch('duplicate.zip',5,[slot,slot],[],{},False);expect('Duplicitní obrázek')
    patch('reserve.zip',5,[slot],[],{})
    reserved=snapshot('reserved.zip')
    assert reserved[1]['blocks']==book['blocks'] and reserved[1]['mediaSlots']==[slot]
    media={i['id']:i for i in book['media']}
    old=media['photo_slimak']
    new=dict(media['photo_hlemyzd'],id=old['id'],path=old['path'],replacesSha256=old['sha256'])
    extra=dict(media['photo_sepie'],id=slot['id'],path='books/media/photo_extra.webp')
    with zipfile.ZipFile('origin.zip') as z:
        files={i['path']:z.read('books/objects/'+i['sha256']) for i in (new,extra)}
    patch('wrong.zip',6,[],[extra,dict(new,replacesSha256='0'*64)],files,False)
    expect('Jiný původní obrázek')
    patch('badlicense.zip',6,[],[extra,dict(new,license='invalid')],files,False)
    expect('Nepodporovaná licence')
    assert snapshot('rejected.zip')==reserved
    patch('replace.zip',6,[],[extra,new],files)
    patch('stale.zip',6,[],[extra,new],files,False);expect('Jiná výchozí verze')
    after=snapshot('updated.zip')
    c,b,p,o=after
    assert c['pri/mekkysi']['version']==7 and c['pri/prvoci']==cat['pri/prvoci']
    assert p==prefs and o==other
    assert not b['mediaSlots'] and b['blocks'][1]==dict(type='image',id=slot['blockId'],mediaId=slot['id'])
    assert b['blocks'][:1]+b['blocks'][2:]==book['blocks']
    del new['replacesSha256']
    assert {i['id']:i for i in b['media']}=={**media,new['id']:new,extra['id']:extra}
    log('PASS media-only replacement, reservation, duplicate, stale and license rejection, other chapter and preferences unchanged')
    adb('shell','pm','clear',pkg);send_file('updated.zip');launch();tap('Nastavení');tap('Zálohy a přenos učiva')
    tap('Obnovit zálohu / importovat učivo');select_file('updated.zip');tap('Potvrdit nahrazení všech dat');expect('Výsledky a nastavení obnoveny.')
    assert snapshot('roundtrip.zip')==after
    restart();bio();tap('Měkkýši')
    assert any(n.get('content-desc')=='Fotografie: '+new['alt'] for _ in range(5) for n in nodes())
    log('PASS restored updated book and cover by original ID')
except Exception:
    log(traceback.format_exc());snap('media-failure');raise
