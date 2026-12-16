"""Extend the generated student suite, keeping all older migration paths."""
from pathlib import Path
for p in Path('.').glob('*test-*.py'):
    s=p.read_text().replace('0.8.7.2','0.8.7.3')
    for key in ["ns['version']", 'version']:
        s=s.replace(key+"=='0.8.7.3'",key+" in ('0.8.7.2','0.8.7.3')")
    s=s.replace("version!='0.8.7.3'","version not in ('0.8.7.2','0.8.7.3')")
    s=s.replace("'0.8.7.1','0.8.7.3'","'0.8.7.1','0.8.7.2','0.8.7.3'")
    if p.name=='test-ui.py':
        s=s.replace("        tap('Pokračovat')\n    expect('Výsledek: 5", """        if version=='0.8.7.3':
            current=nodes()
            assert q in texts(current) and answers[q] in texts(current)
            if i==0: assert candidates[0] in texts(current)
            assert all(n.get('clickable')=='false' for n in current if n.get('text')==answers[q])
            if i<2:snap('feedback-'+str(i))
            tap('Zobrazit výsledek' if i==5 else 'Další otázka →')
        else: tap('Pokračovat')
    expect('Výsledek: 5""")
        s=s.replace("    tap('Opakovat otázky s chybou')","""    if version=='0.8.7.3':
        expect('83 %','Projít chyby (1)')
        tap('Projít chyby (1)');expect('Tvoje odpověď:','Správně:')
        tap('Projít chyby (1)')
    tap('Opakovat otázky s chybou')""")
        s=s.replace("; tap('Pokračovat')\n    expect('Výsledek: 1", "; tap('Zobrazit výsledek' if version=='0.8.7.3' else 'Pokračovat')\n    expect('Výsledek: 1")
        s=s.replace(";tap('Pokračovat')", ";tap(('Zobrazit výsledek' if i==7 else 'Další otázka →') if version=='0.8.7.3' else 'Pokračovat')")
    if p.name=='test-navigation.py':
        s=s.replace("'Pokračovat'","'Další otázka →'",2)
    if p.name=='test-book.py':
        s=s.replace("tap('Větší • 21 sp')","expect('Menší','Střední','Větší');snap('font');tap('Větší')")
        s=s.replace("tap('Test');tap('Procvičování", "tap('Procvičovat');expect('Zkušební písemka • 10 otázek');snap('mode');tap('Procvičování")
    p.write_text(s)
    if p.name.startswith('nav-test-'):
        old=s.replace('0.8.7.1','0.8.7.2').replace('Plan0871','Plan0872')
        old=old.replace("    ns['restart']()", "    ns['restart']();ns['tap']('Nastavení')")
        old=old.replace("ns['tap']('Archiv týdenních plánů')","ns['tap']('Plán')")
        Path('student-'+p.name[4:]).write_text(old)
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.1','0.8.7.2').replace('regression-nav','regression-student').replace('nav-test-','student-test-')
run.write_text(s[:a]+upgrade+s[a:])
