"""Preserve all suites and add an independent migration from 0.8.7.4."""
from pathlib import Path
import shutil
for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.7.4','0.8.7.5')
    s=s.replace("'0.8.7.3','0.8.7.5'","'0.8.7.3','0.8.7.4','0.8.7.5'")
    s=s.replace("version=='0.8.7.5'","version in ('0.8.7.4','0.8.7.5')")
    p.write_text(s)
    if p.name.startswith('reader-test-'):
        Path('media-'+p.name[7:]).write_text(s.replace('0.8.7.3','0.8.7.4').replace('Plan0873','Plan0874'))
shutil.copy(Path(__file__).with_name('test_school.py'),'test-school.py')
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.3','0.8.7.4').replace('regression-reader','regression-media').replace('reader-test-','media-test-')
run.write_text(s[:a]+upgrade+s[a:])
