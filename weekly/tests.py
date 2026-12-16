"""Preserve all suites and add the last signed APK for migration."""
from pathlib import Path
for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.7.5','0.8.7.6')
    s=s.replace("'0.8.7.4','0.8.7.6'","'0.8.7.4','0.8.7.5','0.8.7.6'")
    if p.name=='test-school.py':
        s=s.replace("    launch();tap('Nastavení')","    launch();expect('Plán zatím není k dispozici');snap('week-empty');tap('Nastavení')")
    p.write_text(s)
    if p.name.startswith('media-test-'):
        Path('school-'+p.name[6:]).write_text(s.replace('0.8.7.4','0.8.7.5').replace('Plan0874','Plan0875'))
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.4','0.8.7.5').replace('regression-media','regression-school').replace('media-test-','school-test-')
run.write_text(s[:a]+upgrade+s[a:])
