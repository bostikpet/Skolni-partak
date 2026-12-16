"""Rebind the 0.8.7.1 regression suite to the student UI, keeping legacy APK paths."""
from pathlib import Path
import shutil
for path in Path('.').glob('*test-*.py'):
    if path.name.startswith('nav-'): continue
    source=path.read_text().replace('0.8.7.1','0.8.7.2')
    if path.name=='test-ui.py':
        source=source.replace("'0.8.6.3','0.8.7.2')","'0.8.6.3','0.8.7.1','0.8.7.2')")
        source=source.replace("    expect('Školní parťák • '+version)", """    if version=='0.8.7.2':
        assert 'versionName='+version in adb('shell','dumpsys','package',pkg)
        expect('Školní parťák','Vybrat předmět')
    else: expect('Školní parťák • '+version)""")
        source=source.replace("    tap('Předměty – 6. ročník')","    tap('Vybrat předmět →' if version=='0.8.7.2' else 'Předměty – 6. ročník')")
        source=source.replace("tap('Prvoci'); tap('Procvičovat kapitolu", "tap('Prvoci'); tap('Učivo') if version=='0.8.7.2' else None; tap('Procvičovat kapitolu")
        source=source.replace("t=n.get('text','')","t=n.get('text','') or n.get('content-desc','')")
        source=source.replace("if c>a and d>b:", "if c>a and d>b and (version!='0.8.7.2' or d-b>=12):")
    elif path.name=='test-import.py':
        source=source.replace("def backups():restart();tap('Předměty – 6. ročník')","def backups():restart();tap('Nastavení' if ns['version']=='0.8.7.2' else 'Předměty – 6. ročník')")
        source=source.replace("tap('Předměty – 6. ročník');tap(","tap('Nastavení');tap(")
        source=source.replace("tap('Měkkýši');tap('Obsah')","tap('Měkkýši');tap('Učivo');tap('Obsah')")
    elif path.name=='test-book.py':
        source=source.replace("launch();bio();choose_file()", "launch();tap('Nastavení');choose_file()")
        source=source.replace("tap('Měkkýši');expect", "tap('Měkkýši');expect('Učivo');snap('chapter-cover');tap('Učivo');expect")
        source=source.replace("expect('Přírodopis • 6. ročník')","expect('Přírodopis','Kapitoly')")
    elif path.name=='test-navigation.py':
        source=source.replace("tap('Předměty – 6. ročník')","tap('Vybrat předmět →')")
        source=source.replace("expect('8 předmětů')","expect('6. třída','Čeština','Matematika')")
        source=source.replace("expect('Přírodopis • 6. ročník')","expect('Přírodopis','Kapitoly')")
        source=source.replace("expect('Moje příprava do školy','Poslední výsledek: 5 / 5')","expect('Další procvičování','Poslední výsledek: 5 / 5')")
        source=source.replace("expect('Moje příprava do školy')","expect('Vybrat předmět')")
        source=source.replace("    tap('Prvoci')","    tap('Prvoci');expect('Učivo');tap('Učivo')")
        source=source.replace("    before=snapshot", """    restart();bio();tap('Prvoci')
    assert any(n.get('content-desc')=='Symbol předmětu Přírodopis' for n in nodes())
    snap('student-symbol')
    tap('Učivo');expect('Prvoci')
    before=snapshot""")
        a=source.index("    tap('Spustit původní kvíz')")
        b=source.index("    bio()",a)
        part=source[a:b].replace("expect('Vybrat předmět')","expect('Další procvičování','Spustit původní kvíz')")
        go="    tap('Vybrat předmět →');tap('Další procvičování')\n"
        source=source[:a]+go+part+"    restart()\n"+source[b:]
        source=source.replace("target='Zálohy a přenos učiva'","target='Další procvičování'")
        source=source.replace("    restart()\n    tap('Spustit původní kvíz')","    restart()\n"+go+"    tap('Spustit původní kvíz')")
    path.write_text(source)
    if path.name in ('test-migration-books.py','test-upgrade.py'):
        candidate=source.replace('0.8.6.2','0.8.7.1')
        if path.name=='test-migration-books.py':
            candidate=candidate.replace("    ns['make_fixtures']()", """    ns['restart']()
    ns['tap']('Zadat týdenní plán ručně')
    assert ns['tap_node'](lambda n:n.get('class')=='android.widget.EditText')
    ns['adb']('shell','input','text','Plan0871')
    if 'mInputShown=true' in ns['adb']('shell','dumpsys','input_method'):
        ns['adb']('shell','input','keyevent','4')
    ns['tap']('Potvrdit a uložit do archivu')
    ns['tap']('Archiv týdenních plánů')
    ns['expect']('Ruční týdenní plán')
    ns['make_fixtures']()""").replace("        for k in a.namelist():","""        assert any(k.startswith('plany/') and b'Plan0871' in a.read(k) for k in a.namelist())
        for k in a.namelist():""")
        path.with_name('nav-'+path.name).write_text(candidate)
shutil.copy(Path(__file__).with_name('test_student.py'),'test-student.py')
path=Path('run-tests.sh')
source=path.read_text()
a=source.index('TEST_VERSION=')
b=source.index('# Remove')
c=source.index('TEST_VERSION=0.8.6.3')
d=source.index('\npython3 -u test-ui.py',c)
reset=source[b:c]
nav=source[a:b].replace('0.8.6.2','0.8.7.1').replace('regression/','regression-nav/').replace('python3 -u test-migration','python3 -u nav-test-migration').replace('python3 -u test-upgrade','python3 -u nav-test-upgrade')
path.write_text(source[:a]+source[d:]+'\npython3 -u test-student.py\n'+reset+nav+reset+source[a:d]+'\n')
