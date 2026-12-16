from pathlib import Path
for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.7.3','0.8.7.4')
    s=s.replace("'0.8.7.2','0.8.7.4'","'0.8.7.2','0.8.7.3','0.8.7.4'")
    s=s.replace("version=='0.8.7.4'","version in ('0.8.7.3','0.8.7.4')")
    if p.name=='test-ui.py':
        s=s.replace("tap('Opakovat otázky s chybou')","tap('Procvičit všechny dosavadní chyby' if version=='0.8.7.4' else 'Opakovat otázky s chybou')")
    if p.name=='test-book.py':
        s=s.replace("tap('Písmo');expect", """assert 'Písmo' not in texts(nodes())
    adb('shell','input','keyevent','4');expect('Přírodopis','Měkkýši','Učivo','Procvičovat')
    snap('restored-expanded-chapter')
    for _ in range(5):
        if 'Kapitoly' in texts(nodes()):break
        adb('shell','input','swipe','400','400','400','1500','220');time.sleep(.6)
    expect('Přírodopis','Kapitoly')
    adb('shell','am','force-stop',ns['pkg']);launch();tap('Nastavení');tap('Velikost písma');expect""")
        s=s.replace("tap('Větší');expect('Chobotnice", """tap('Větší');tap('Hotovo')
    tap('Velikost písma');assert any(n.get('text')=='Větší' and n.get('selected')=='true' for n in nodes())
    tap('Hotovo');adb('shell','am','force-stop',ns['pkg']);launch();bio();tap('Pokračovat ve čtení • Měkkýši');expect('Chobotnice""")
    p.write_text(s)
    if p.name.startswith('student-test-'):
        Path('reader-'+p.name[8:]).write_text(s.replace('0.8.7.2','0.8.7.3').replace('Plan0872','Plan0873'))
Path('test-media.py').write_text(Path(__file__).with_name('test_media.py').read_text())
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.2','0.8.7.3').replace('regression-student','regression-reader').replace('student-test-','reader-test-')
run.write_text(s[:a]+'python3 -u test-media.py\n'+upgrade+s[a:])
