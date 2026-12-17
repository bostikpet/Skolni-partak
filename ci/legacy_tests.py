from pathlib import Path

for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.7.8','0.8.7.9').replace("'0.8.7.7','0.8.7.9'","'0.8.7.7','0.8.7.8','0.8.7.9'")
    if p.name=='test-navigation.py':
        s=s.replace("tap('Vybrat předmět →');tap('Další procvičování')","tap('Nastavení');tap('Původní kvízy')")
        s=s.replace("target='Další procvičování'", """assert 'Další procvičování' not in texts(nodes())
    target='Informatika'""")
        s=s.replace("expect('Další procvičování',","expect('Původní kvízy',")
    if p.name=='test-student.py':
        s=s.replace("tap('Výsledky');tap('Přírodopis')","tap('Výsledky');assert 'Další procvičování' not in texts(nodes());tap('Přírodopis')")
    p.write_text(s)
    if p.name.startswith('polish-test-'):
        old=s.replace('0.8.7.7','0.8.7.8').replace('Plan0877','Plan0878')
        old=old.replace("ns['tap']('Plán')","ns['tap']('Nastavení');ns['tap']('Archiv týdenních plánů')")
        Path('pdf-'+p.name[7:]).write_text(old)
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.7','0.8.7.8').replace('regression-polish','regression-pdf').replace('polish-test-','pdf-test-')
run.write_text(s[:a]+upgrade+s[a:])
