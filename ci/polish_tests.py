from pathlib import Path

for p in list(Path('.').glob('*test-*.py')):
    s = p.read_text().replace('0.8.7.6','0.8.7.7')
    s = s.replace("'0.8.7.5','0.8.7.7'", "'0.8.7.5','0.8.7.6','0.8.7.7'")
    if p.name == 'test-book.py':
        marker = "    adb('shell','wm','size','1080x1920')"
        assert marker in s
        s = s.replace(marker,'''    adb('shell','wm','size','640x1280');time.sleep(2)
    expect('Měkkýši • Přírodopis','Procvičovat')
    controls = {n.get('content-desc') or n.get('text'): n for n in nodes()}
    print('Reader controls', [(k,n.get('bounds')) for k,n in controls.items() if n.get('class')=='android.widget.Button'],flush=True)
    edge = 0
    for title in ('Předchozí kapitola','Procvičovat','Další kapitola'):
        left,top,right,bottom = map(int,re.findall(r'-?[0-9]+',controls[title].get('bounds')))
        assert edge <= left and right <= 640 and right-left>=96 and bottom-top>=96, controls[title].attrib
        edge = right+16
    snap('reader-320dp')
''' + marker,1)
    p.write_text(s)
    if p.name.startswith('school-test-'):
        Path('weekly-'+p.name[7:]).write_text(s.replace('0.8.7.5','0.8.7.6').replace('Plan0875','Plan0876'))
run = Path('run-tests.sh')
s = run.read_text()
a = s.index('# Remove')
b = s.index('# Remove',a+1)
upgrade = s[a:b].replace('0.8.7.5','0.8.7.6').replace('regression-school','regression-weekly').replace('school-test-','weekly-test-')
run.write_text(s[:a]+upgrade+s[a:])
