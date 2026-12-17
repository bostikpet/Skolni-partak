from pathlib import Path
for p in Path('.').glob('*test-*.py'):
    s=p.read_text().replace('0.8.7.7','0.8.7.8').replace("'0.8.7.6','0.8.7.8'","'0.8.7.6','0.8.7.7','0.8.7.8'")
    if p.name=='test-school.py':
        s=s.replace("    tap('Plán');tap(picker", """    assert 'Plán' not in texts(nodes())
    tap('Nastavení');tap('Archiv týdenních plánů');tap(picker""")
        s=s.replace("    snap('school-confirmed')","""    snap('school-confirmed')
    def check_pdf():
        for _ in range(6):
            if any(n.get('content-desc')=='Původní PDF' for n in nodes()): return
            time.sleep(.5)
        raise AssertionError(texts(nodes()))
    tap('Otevřít původní PDF');check_pdf();snap('pdf-portrait')
    adb('shell','wm','user-rotation','lock','1');time.sleep(2);check_pdf();snap('pdf-landscape')
    adb('shell','wm','user-rotation','lock','0');time.sleep(2)
    adb('shell','input','keyevent','4');expect('Otevřít původní PDF')
    tap('Otevřít původní PDF');check_pdf();assert tap_node(lambda n:n.get('content-desc')=='Zpět' and n.get('package')==pkg);expect('Otevřít původní PDF')
    tap('Domů');expect('Vybrat předmět')
    assert 'Plán' not in texts(nodes())
    log('PASS offline original PDF, rotation and both back controls')""")
    if p.name=='test-student.py':
        s=s.replace("    tap('Plán');expect('Archiv týdenních plánů')","""    assert 'Plán' not in texts(nodes())
    tap('Domů');tap('Nastavení');tap('Archiv týdenních plánů');expect('Archiv týdenních plánů')""")
    p.write_text(s)
    if p.name.startswith('weekly-test-'):
        Path('polish-'+p.name[7:]).write_text(s.replace('0.8.7.6','0.8.7.7').replace('Plan0876','Plan0877'))
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.6','0.8.7.7').replace('regression-weekly','regression-polish').replace('weekly-test-','polish-test-')
run.write_text(s[:a]+upgrade+s[a:])
