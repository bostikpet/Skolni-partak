"""Fresh Actions emulator only. Reuse the pinned picker, quiz and backup tests."""
import os
from pathlib import Path
import subprocess
import json
import zipfile

assert subprocess.check_output(['adb','shell','getprop','ro.kernel.qemu']).strip()==b'1'
assert not subprocess.check_output(['adb','shell','pm','list','packages','cz.skolnipartak.prototyp']).strip()
assert os.environ['TEST_VERSION']
import android_picker as ui
ui.seed()

# Reuse two existing WebPs. One object belongs to both books.
with zipfile.ZipFile('Skolni-partak.apk') as apk:
    media = json.loads(apk.read('assets/books/pri/mekkysi.json'))['media']
    photos = [m for m in media if m['id'] in ('photo_hlemyzd','photo_slimak')]
    assert len(photos)==2
    data = {m['path']:apk.read('assets/'+m['path']) for m in photos}

def fixture(name, updated, only=None):
    rows, files = [], {}
    for subject,cid,v in [('pri','prvoci',9),('zem','zem-vesmir',1)]:
        if only and subject!=only:
            continue
        row=dict(subject=subject,chapterId=cid)
        rows.append(dict(row,contentVersion=v+int(updated)))
        blocks=[dict(id='zacatek' if updated else 'uvod',type='heading',text='Úvod kapitoly')]
        if updated:
            blocks += [dict(id='p'+str(i),type='paragraph',text='Další věta. '*14) for i in range(22)]
            blocks += [dict(id='nove',type='heading',text='Obnovená poloha')]
        else:
            blocks += [dict(id='stare',type='heading',text='Původní poloha'),
                       dict(id='pryc',type='paragraph',text='Odstraněný text'),
                       dict(id='cil',type='paragraph',text='Cíl'),
                       dict(id='sekce-01',type='paragraph',text='První část')]
        blocks += [dict(id='k'+str(i),type='paragraph',text='Cvičení. '*16) for i in range(20)]
        aliases={'stare':'nove','pryc':'zacatek'} if updated else {'historie':'cil'}
        used=photos if subject=='pri' else photos[:1]
        for m in used:
            files[m['path']]=data[m['path']]
            blocks.append(dict(type='image',id=m['id'],mediaId=m['id']))
        b=dict(row,schema=1,grade=6,title='Prvoci' if subject=='pri' else 'Vesmír',
               blocks=blocks,media=used,anchorAliases=aliases)
        files[f'books/{subject}/{cid}.json']=ui.raw(b)
    ui.bookzip(name,files,dict(format='skolni-partak-book',grade=6,schema=2,
                                   minReaderVersion='0.8.8.2',chapters=rows))
def snapshot(name):
    ui.export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-',name)
    with zipfile.ZipFile(name) as z:
        state=json.loads(z.read('nastaveni.json'))
        catalog=json.loads(z.read('books/catalog.json'))
        if 'pri/prvoci' in catalog and name in ('before.zip','update.zip','repeat.zip'):
            assert 'u3.stats.pri' in state and 'book.anchor.pri.prvoci' in state
        return state,catalog,{p:ui.sha(z.read(p)) for p in z.namelist() if p.startswith(('ucivo/','plany/'))}
def open_book():
    ui.restart()
    ui.bio()
    ui.tap('Prvoci')
    ui.tap('Učivo')

# The APK bundles biology only. Install a matching geography chapter first.
question=dict(id='star',question='Co je Slunce?',options=['Hvězda','Planeta'],
              correct=0,difficulty=1,keywords=['Slunce'],explanation='Slunce je hvězda.')
chapter=dict(id='zem-vesmir',title='Vesmír',keywords=['vesmír'],
             lesson=['Slunce je hvězda.'],questions=[question])
Path('zem.json').write_bytes(ui.raw(dict(schema=2,grade=6,subject='zem',
    title='Zeměpis',version=1,source='Test migrace',chapters=[chapter])))
def lesson(filename):
    ui.send_file(filename)
    ui.restart()
    ui.tap('Nastavení')
    ui.tap('Importovat učivo ze souboru')
    ui.select_file(filename)
    ui.tap('Potvrdit import')
    ui.expect('Učivo uloženo')
lesson('zem.json')
fixture('old.zip',False)
fixture('new.zip',True)
ui.import_book('old.zip',True)
open_book()
ui.expect('Původní poloha')
ui.tap('Obsah',partial=True)
ui.tap('Původní poloha')
ui.adb('shell','input','keyevent','4')
before=snapshot('before.zip')
assert 'stare|' in str(before[0])
for stage in ('update','repeat'):
    ui.import_book('new.zip',True)
    current=snapshot(stage+'.zip')
    assert current[0]==before[0] and current[2]==before[2], 'Persistent data changed'
    assert current[1]['pri/prvoci']['version']==10 and current[1]['zem/zem-vesmir']['version']==2
    if stage=='repeat':
        assert current==after
    after=current
    print('PASS',stage,flush=True)
open_book()
ui.expect('Obnovená poloha')
ui.restart()
ui.bio()
ui.stats()
ui.expect('Procvičeno různých otázek: 6 / 24','Správně: 6 • Chybně: 1')
print('PASS bookmark, results and progress')

# Extend the emulator's own snapshot with a synthetic plan and sentinel values.
with zipfile.ZipFile('repeat.zip') as z:
    files={p:z.read(p) for p in z.namelist() if p!='manifest.json'}
    manifest=json.loads(z.read('manifest.json'))
for subject in ('mat','ces','ang','dej','fyz','inf'):
    files['ucivo/'+subject+'.json']=ui.raw(dict(json.loads(files['ucivo/zem.json']),subject=subject))
plan='plany/123-00000000-0000-0000-0000-000000000001/plan.json'
files[plan]=ui.raw(dict(name='Test',text='Test',originalText='Test',tests='',confirmedAt=123,hasPdf=False))
prefs=json.loads(files['nastaveni.json'])
for key in ('profile.nickname','u2.test.zem','book.anchor.zem.zem-vesmir','u2.test.pri'):
    prefs[key]=dict(type='string',value='Test')
prefs['book.font']=dict(type='int',value=17)
files['nastaveni.json']=ui.raw(prefs)
manifest['entries']={p:dict(bytes=len(v),sha256=ui.sha(v)) for p,v in files.items()}
ui.writezip('seed.zip',files,manifest)
ui.send_file('seed.zip')
ui.backups()
ui.tap('Obnovit zálohu / importovat učivo')
ui.select_file('seed.zip')
ui.tap('Potvrdit nahrazení všech dat')
ui.expect('Obnova úspěšná.')
baseline=snapshot('baseline.zip')
assert plan in baseline[2] and 'u3.stats.pri' in baseline[0]
for confirm in (False,True):
    ui.manager()
    ui.tap('Resetovat předmět')
    ui.tap('Přírodopis • 6. ročník')
    ui.expect('Reset je nevratný')
    action='android:id/button1' if confirm else 'android:id/button2'
    assert ui.tap_node(lambda n:n.get('resource-id')==action)
    if not confirm:
        assert snapshot('cancel.zip')==baseline
        print('PASS cancel')
ui.expect('Předmět byl resetován')
empty=snapshot('empty.zip')
preserved={k:v for k,v in baseline[0].items() if not (k.endswith('.pri') or
           k.startswith('book.anchor.pri.') or k=='reader.latest')}
assert empty[0]==dict(preserved,**{'reset.6.pri':dict(type='boolean',value=True)}),set(empty[0])^set(preserved)
assert empty[1]=={'zem/zem-vesmir':baseline[1]['zem/zem-vesmir']}
assert empty[2]=={k:v for k,v in baseline[2].items() if k!='ucivo/pri.json'}
with zipfile.ZipFile('empty.zip') as z:
    assert z.read('books/objects/'+photos[0]['sha256'])==data[photos[0]['path']]
    assert 'books/objects/'+photos[1]['sha256'] not in z.namelist()
print('PASS reset, shared media, unrelated preferences, questions and plan')
Path('pri.json').write_bytes(files['ucivo/pri.json'])
lesson('pri.json')
fixture('clean.zip',False,'pri')
ui.import_book('clean.zip',True)
clean=snapshot('clean-state.zip')
assert clean[0]==empty[0] and set(clean[2])==set(baseline[2])
assert all(clean[2][k]==v for k,v in empty[2].items())
with zipfile.ZipFile('clean-state.zip') as restored:
    assert json.loads(restored.read('ucivo/pri.json'))==json.loads(files['ucivo/pri.json'])
assert clean[1]['pri/prvoci']['version']==9
assert clean[1]['zem/zem-vesmir']==empty[1]['zem/zem-vesmir']
open_book()
ui.expect('Původní poloha')
ui.restart()
ui.bio()
ui.stats()
ui.expect('Procvičeno různých otázek: 0 / 24','Správně: 0 • Chybně: 0')
print('PASS clean import of earlier version and zero progress')
