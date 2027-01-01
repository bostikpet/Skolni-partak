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
if os.getenv("PREVIOUS_APK"):
    # This emulator was checked empty above. Never uninstall on a populated device.
    candidate=ui.version
    assert candidate in ('0.9.1','0.9.2','0.9.3','0.9.4','0.9.5','0.9.6') and not os.getenv('TEST_APK')
    ui.adb('install','Skolni-partak.apk')
    try:
        ui.launch()
    except AssertionError:
        print(ui.adb('logcat','-d','-s','AndroidRuntime:E'),flush=True)
        raise
    if candidate in ('0.9.3','0.9.4','0.9.5','0.9.6'):
        ui.tap('Nastavení')
        ui.tap('Přehled učiva')
        ui.tap('Přírodopis',partial=True)
        ui.expect('Verze:','Počet otázek: 24','Zdroje a poznámky')
        ui.restart()
        ui.bio()
        ui.tap('Výsledky')
        ui.tap('Přírodopis')
        ui.expect('Dosud neprocvičeno: 24','Zvládnuto: 0')
        ui.tap('Prvoci')
        ui.expect('K opakování dnes: 0')
        ui.tap('Podrobné statistiky a historie')
        ui.tap('Historie odpovědí')
        ui.expect('Zatím žádné dokončené procvičování.')
        ui.restart()
        print('PASS 0.9.3 metadata, subject and chapter overview, details and empty history')
    ui.bio()
    ui.stats()
    ui.expect('Procvičeno různých otázek: 0 / 24')
    if os.getenv("BUNDLED_FIXTURE"):
        ui.export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-','bundled-fresh.zip')
        with zipfile.ZipFile('bundled-fresh.zip') as installed, zipfile.ZipFile('atlas-assets/default-curriculum.zip') as expected:
            for name in expected.namelist():
                if name.startswith('ucivo/'):
                    assert json.loads(installed.read(name))==json.loads(expected.read(name)),name
            assert 'mat/seed' in json.loads(installed.read('books/catalog.json'))
        print('PASS fresh install automatically loaded all catalog subjects and textbook')
    if candidate in ('0.9.4','0.9.5','0.9.6'):
        ui.restart()
        ui.tap('Vybrat předmět →')
        ui.tap('Český jazyk',partial=True)
        ui.tap('Diktáty')
        ui.tap('Vyjmenovaná slova')
        ui.tap('Po B')
        assert ui.tap_node(lambda n: n.get('text','').casefold()=='procvičovat' and n.get('enabled')=='true')
        ui.expect('Otázka 1 / 20','Cvičení b ')
        answers=[t for t in ui.texts(ui.nodes()) if t in ('i','í','y','ý')]
        assert answers==['i','í','y','ý'],answers
        ui.tap('Ukončit bez uložení')
        ui.restart()
        ui.tap('Vybrat předmět →')
        ui.tap('Český jazyk',partial=True)
        ui.tap('Diktáty')
        ui.tap('Vyjmenovaná slova')
        ui.tap('Po L')
        assert ui.tap_node(lambda n: n.get('text','').casefold()=='procvičovat' and n.get('enabled')=='true')
        seen=set()
        for i in range(2):
            ui.expect('Otázka '+str(i+1)+' / 2','Cvičení l ')
            q=next(t for t in ui.texts(ui.nodes()) if t.startswith('Cvičení l '))
            assert q not in seen;seen.add(q)
            ui.tap('ý',scroll=False)
            ui.expect('Správně!')
            ui.tap('Zobrazit výsledek' if i==1 else 'Další otázka →')
        ui.expect('Výsledek: 2 / 2')
        print('PASS targeted spelling sessions, 20-question cap, stable answer order, score')
    if candidate in ('0.9.5','0.9.6'):
        ui.restart()
        ui.tap('Vybrat předmět →')
        ui.tap('Anglický jazyk',partial=True)
        ui.tap('Slovíčka podle učebnice')
        ui.tap('3C • neúplný seznam')
        ui.expect('Připravená část slovní zásoby','testword')
        ui.tap('Procvičovat')
        ui.expect('Napiš anglicky: zkušební heslo')
        assert ui.tap_node(lambda n:n.get('class')=='android.widget.EditText')
        ui.adb('shell','input','text','testword')
        ui.adb('shell','input','keyevent','4')
        assert any(n.get('class')=='android.widget.EditText' and n.get('text')=='testword' for n in ui.nodes()), 'Input text differs'
        ui.tap('Zkontrolovat')
        ui.expect('Správně!')
        ui.tap('Zobrazit výsledek')
        ui.expect('Výsledek: 1 / 1')
        ui.restart()
        ui.tap('Vybrat předmět →')
        ui.tap('Anglický jazyk',partial=True)
        ui.tap('Slovíčka podle učebnice')
        ui.tap('4A')
        ui.tap('Procvičovat')
        assert ui.tap_node(lambda n:n.get('class')=='android.widget.EditText')
        ui.adb('shell','input','text','testwrod')
        ui.adb('shell','input','keyevent','4')
        assert any(n.get('class')=='android.widget.EditText' and n.get('text')=='testwrod' for n in ui.nodes()), 'Input text differs'
        ui.tap('Zkontrolovat')
        ui.expect('Správná odpověď: testword')
        ui.tap('Zobrazit výsledek')
        ui.expect('Výsledek: 0 / 1','Projít chyby (1)')
        ui.tap('Projít chyby (1)')
        ui.expect('Tvoje odpověď: testwrod','Správně: testword')
        print('PASS vocabulary group, incomplete list label, correct and incorrect typed answers')
    assert 'Success' in ui.adb('uninstall',ui.pkg)
    ui.version=os.environ['PREVIOUS_VERSION']
    os.environ['TEST_APK']=os.environ['PREVIOUS_APK']
    ui.seed()
    del os.environ['TEST_APK']
    ui.version=candidate
    assert 'Success' in ui.adb('install','-r','Skolni-partak.apk')
    ui.restart()
    ui.bio()
    ui.stats()
    ui.expect('Procvičeno různých otázek: 6 / 24','Správně: 6 • Chybně: 1')
    if os.getenv("BUNDLED_FIXTURE"):
        ui.export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-','bundled-upgrade.zip')
        with zipfile.ZipFile('bundled-upgrade.zip') as installed:
            assert 'ucivo/mat.json' not in installed.namelist()
            assert 'mat/seed' not in json.loads(installed.read('books/catalog.json'))
        print('PASS upgrade did not replace or seed existing data')
    print('PASS clean install and signed upgrade from',os.environ['PREVIOUS_VERSION'])
else:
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
    ui.manager()
    ui.tap('Importovat učivo nebo učebnici')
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
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
today=datetime.now(ZoneInfo("Europe/Prague")).date()
def plan_bytes(grade,offset):
    start=today-timedelta(days=today.weekday())+timedelta(weeks=offset)
    end=start+timedelta(days=4)
    raw=f"{grade}. ročník {start.day}.{start.month}.–{end.day}.{end.month}.{end.year}"
    tests=f"Pátek {end.day}.{end.month}.{end.year} • Mat • Zkušební téma" if offset==1 else ""
    return ui.raw(dict(grade=grade,name="Test",text=raw,originalText=raw,tests=tests,confirmedAt=123,hasPdf=False))
files[plan]=plan_bytes(6,0)
files['plany/124-00000000-0000-0000-0000-000000000002/plan.json']=plan_bytes(6,1)
prefs=json.loads(files['nastaveni.json'])
for key in ('profile.name','u2.test.zem','book.anchor.zem.zem-vesmir','u2.test.pri'):
    prefs[key]=dict(type='string',value='Test')
prefs['book.font']=dict(type='int',value=17)
files['nastaveni.json']=ui.raw(prefs)
manifest.pop('absent',None)  # all eight subjects are present in this legacy fixture
manifest['entries']={p:dict(bytes=len(v),sha256=ui.sha(v)) for p,v in files.items()}
ui.writezip('seed.zip',files,manifest)
ui.send_file('seed.zip')
ui.backups()
ui.tap('Obnovit úplnou zálohu')
ui.select_file('seed.zip')
ui.tap('Potvrdit nahrazení všech dat')
ui.expect('Obnova úspěšná.')
ui.restart()
ui.expect('Nadcházející písemky','Zkušební téma','Test')
ui.tap('Aktuální týdenní plán',partial=True)
ui.restart()
baseline=snapshot('baseline.zip')
assert plan in baseline[2] and 'u3.stats.pri' in baseline[0]
for confirm in (False,True):
    ui.manager()
    ui.tap('Resetovat předmět')
    ui.tap('Přírodopis • 6. třída')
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

# Use the same throwaway emulator after the baseline and reset regressions.
import io
year_files={'books/catalog.json':b'{}'}
for code in ('mat','chemie'):
    year_files['ucivo/'+code+'.json']=ui.raw(dict(json.loads(files['ucivo/mat.json']),grade=7,subject=code))
chapters=[dict(chapter,id=key,title="Pokus "+key,questions=[dict(question,id=key)]) for key in ("a","b")]
year_files["ucivo/chemie.json"]=ui.raw(dict(json.loads(year_files["ucivo/chemie.json"]),chapters=chapters))
year_files[plan]=plan_bytes(7,1)
year_manifest=dict(manifest,mode='content-plans',catalog=dict(schema=1,grade=7,program='necin',version=1,
    subjects=[dict(id='mat',title='Matematika',hours=4),dict(id='chemie',title='Chemie',hours=2,aliases=['Ch'])]),
    entries={p:dict(bytes=len(v),sha256=ui.sha(v)) for p,v in year_files.items()})
ui.writezip('year-seven.zip',year_files,year_manifest)
for attempt in range(2):
    ui.send_file('year-seven.zip')
    ui.manager()
    ui.tap('Importovat učivo nebo učebnici')
    ui.select_file('year-seven.zip')
    ui.tap('Potvrdit import učiva')
    ui.expect('Obnova úspěšná.')
    ui.restart()
    ui.expect('7. ročník' if candidate=='0.9.6' else '7. třída','Test','Nadcházející týdenní plán')
    ui.tap('Vybrat předmět →')
    ui.expect('Chemie','Matematika')
    if candidate in ('0.9.3','0.9.4'):
        ui.tap('Výsledky')
        ui.expect('Chemie','Matematika')
        ui.tap('Chemie')
        ui.expect('Dosud neprocvičeno: 2','Zvládnuto: 0')
        ui.restart()
# Two chapters with independent saved positions. No new pictures.
rows=[]
reader={}
for key in ('a','b'):
    row=dict(subject='chemie',chapterId=key,contentVersion=1)
    rows.append(row)
    blocks=[dict(id='uvod',type='heading',text='Začátek '+key)]
    blocks.extend(dict(type='paragraph',id='p'+str(n),text='Text. '*48) for n in range(12))
    blocks.append(dict(id='middle',type='heading',text='Střed '+key))
    blocks.extend(dict(type='paragraph',id='t'+str(n),text='Text. '*48) for n in range(12))
    reader['books/chemie/'+key+'.json']=ui.raw(dict(row,schema=1,grade=7,title='Pokus '+key,media=[],blocks=blocks))
ui.bookzip('reader.zip',reader,dict(format='skolni-partak-book',grade=7,schema=2,
                                   minReaderVersion='0.8.8.2',chapters=rows))
ui.import_book('reader.zip',True)
ui.restart()
ui.tap('Vybrat předmět →')
ui.tap('Chemie')
ui.tap('Pokus a')
ui.tap('Učivo')
def arrow(forward):
    label,desc=('Další ›','Další kapitola') if forward else ('‹ Předchozí','Předchozí kapitola')
    assert ui.tap_node(lambda n:n.get('text')==label or n.get('content-desc')==desc)
    ui.expect('Začátek '+('b' if forward else 'a'))
for key in ('a','b','a'):
    ui.tap('Obsah',partial=True)
    ui.tap('Střed '+key)
    ui.expect('Střed '+key)
    arrow(key=='a')
ui.tap('Obsah',partial=True)
ui.tap('Střed b')
ui.adb('shell','input','keyevent','4')
ui.restart()
ui.tap('Pokus b')
ui.expect('Střed b')
ui.tap('Procvičovat')
ui.tap('Procvičování • 8 otázek')
ui.tap('Hvězda')
ui.tap('Zobrazit výsledek')
ui.tap('Zpět k učivu')
ui.expect('Střed b')
print('PASS arrows, resume and return from practice')
ui.export_zip('Exportovat pouze učivo','skolni-partak-ucivo-','shared.zip')
with zipfile.ZipFile('shared.zip') as shared:
    assert 'nastaveni.json' not in shared.namelist()
    assert json.loads(shared.read('manifest.json'))['catalog']['grade']==7
def years(name):
    ui.export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-',name)
    with zipfile.ZipFile(name) as all_years:
        assert json.loads(all_years.read('manifest.json'))['active']=='necin.7'
        result=[]
        for grade in (6,7):
            with zipfile.ZipFile(io.BytesIO(all_years.read(f'necin.{grade}.zip'))) as part:
                assert json.loads(part.read('ucivo/mat.json'))['grade']==grade
                result.append(json.loads(part.read('nastaveni.json')))
        assert result[0]['profile.name']['value']=='Test' and 'profile.name' not in result[1]
        assert result[0]['u2.test.zem']['value']=='Test' and 'u2.test.zem' not in result[1]
        return result
saved=years('both.zip')
ui.restart()
ui.tap('Nastavení')
ui.tap('Vybrat ročník')
ui.tap('6. třída')
ui.expect('6. ročník' if candidate=='0.9.6' else '6. třída','Test')
ui.send_file('both.zip')
ui.backups()
ui.tap('Obnovit úplnou zálohu')
ui.select_file('both.zip')
ui.tap('Potvrdit nahrazení všech dat')
ui.expect('Obnova úspěšná.')
assert years('restored.zip')==saved
print('PASS grade isolation, restart, profile privacy, shared export, full restore')

