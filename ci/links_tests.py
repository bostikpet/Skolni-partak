from pathlib import Path
for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.7.9','0.8.8.0').replace("'0.8.7.8','0.8.8.0'","'0.8.7.8','0.8.7.9','0.8.8.0'")
    if p.name=='test-school.py':
        marker='(1. Mat test - geometrie) Tj ET'
        assert marker in s
        s=s.replace(marker,marker+' BT /F1 11 Tf 133 600 Td (Pri) Tj 42 0 Td (Prvoci) Tj ET BT /F1 11 Tf 133 570 Td (Pri) Tj 42 0 Td (Prvoci a Zahavci) Tj ET BT /F1 11 Tf 133 540 Td (Fyz) Tj 42 0 Td (Hmotnost) Tj ET BT /F1 11 Tf 133 510 Td (Mat) Tj 42 0 Td (Exkurze) Tj ET')
        marker="    adb('shell','wm','user-rotation','lock','1');time.sleep(2);check_pdf()"
        assert marker in s
        s=s.replace(marker,"""    def pick_row(y):
        view=next(n for n in nodes() if n.get('content-desc')=='Původní PDF')
        l,t,r,b=map(int,re.findall(r'\\d+',view.get('bounds')))
        scale=(r-l)/595
        adb('shell','input','tap',str(round(l+141*scale)),str(round(t+max(0,(b-t-842*scale)/2)+y*scale)))
        time.sleep(.8)
    pick_row(328);check_pdf()
    pick_row(238);expect('Prvoci');snap('pdf-chapter')
    adb('shell','input','keyevent','4');check_pdf()
    pick_row(268);expect('Prvoci','Žahavci');tap('Žahavci');expect('Žahavci')
    assert tap_node(lambda n:n.get('content-desc')=='Zpět' and n.get('package')==pkg)
    check_pdf()
    pick_row(298);expect('Fyzika')
    adb('shell','input','keyevent','4');check_pdf()
    log('PASS topic, choice, fallback, inactive school event and PDF return')
"""+marker)
    p.write_text(s)
    if p.name.startswith('pdf-test-'):
        Path('legacy-'+p.name[4:]).write_text(s.replace('0.8.7.8','0.8.7.9').replace('Plan0878','Plan0879'))
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.8','0.8.7.9').replace('regression-pdf','regression-legacy').replace('pdf-test-','legacy-test-')
run.write_text(s[:a]+upgrade+s[a:])
