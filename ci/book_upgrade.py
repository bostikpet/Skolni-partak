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

def fixture(name, updated):
    rows, files = [], {}
    for subject,cid,v in [('pri','prvoci',9),('zem','zem-vesmir',1)]:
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
        b=dict(row,schema=1,grade=6,title='Prvoci' if subject=='pri' else 'Vesmír',
               blocks=blocks,media=[],anchorAliases=aliases)
        files[f'books/{subject}/{cid}.json']=ui.raw(b)
    ui.bookzip(name,files,dict(format='skolni-partak-book',grade=6,schema=2,
                                   minReaderVersion='0.8.8.2',chapters=rows))
def snapshot(name):
    ui.export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-',name)
    with zipfile.ZipFile(name) as z:
        state=json.loads(z.read('nastaveni.json'))
        catalog=json.loads(z.read('books/catalog.json'))
        assert 'u3.stats' in str(state) and 'book.anchor' in str(state), list(state)[:10]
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
ui.send_file('zem.json')
ui.restart()
ui.tap('Nastavení')
ui.tap('Importovat učivo ze souboru')
ui.select_file('zem.json')
ui.tap('Potvrdit import')
ui.expect('Učivo uloženo')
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
