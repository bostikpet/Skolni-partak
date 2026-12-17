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
        marker="snap('pdf-landscape')"
        assert marker in s
        s=s.replace(marker, marker+"""
    def first_link():
        import struct
        view=next(n for n in nodes() if n.get('content-desc')=='Původní PDF')
        l,t,r,b=map(int,re.findall(r'\\d+',view.get('bounds')))
        raw=subprocess.check_output(['adb','exec-out','screencap'],timeout=30)
        width,height,fmt=struct.unpack_from('<III',raw)
        start=len(raw)-width*height*4
        assert start in (12,16) and fmt in (1,2), (start,fmt)
        x=l+round(.26*(r-l))
        hits=[]
        for y in range(t,b):
            i=start+4*(width*y+x)
            red,green,blue=raw[i:i+3]
            if red>green+10 and green>blue+6:hits.append(y)
        assert hits
        return (x,hits[0]+round((r-l)*5.8/595))
    adb('shell','input','swipe','780','580','780','400','1400')
    time.sleep(1)
    pos=first_link()
    adb('shell','input','tap',str(pos[0]),str(pos[1]))
    expect('Prvoci')
    adb('shell','input','keyevent','4');check_pdf()
    restored=first_link()
    assert abs(pos[1]-restored[1])<=2,(pos,restored)
    log('PASS landscape PDF scroll position after chapter '+str(pos)+' '+str(restored))""")
    p.write_text(s)
    if p.name.startswith('pdf-test-'):
        Path('legacy-'+p.name[4:]).write_text(s.replace('0.8.7.8','0.8.7.9').replace('Plan0878','Plan0879'))
run=Path('run-tests.sh')
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.8','0.8.7.9').replace('regression-pdf','regression-legacy').replace('pdf-test-','legacy-test-')
run.write_text(s[:a]+upgrade+s[a:])

for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.8.0','0.8.8.1').replace("'0.8.7.9','0.8.8.1'","'0.8.7.9','0.8.8.0','0.8.8.1'")
    if p.name=='test-navigation.py':
        archive="tap('Nastavení');tap('Zálohy a přenos učiva');tap('Starší kvízy a výsledky')"
        s=s.replace("tap('Nastavení');tap('Původní kvízy')",archive)
        old="tap('Vybrat předmět →')\n    tap('Dějepis',partial=True)"
        assert old in s
        s=s.replace(old,old+"""
    expect('Učivo tohoto předmětu zatím není připravené.')
    restart()
    """+archive+";tap('Původní dějepis a výsledky')")
    p.write_text(s)
    if p.name.startswith('legacy-test-'):
        Path('links-'+p.name[7:]).write_text(s.replace('0.8.7.9','0.8.8.0').replace('Plan0879','Plan0880'))
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.7.9','0.8.8.0').replace('regression-legacy','regression-links').replace('legacy-test-','links-test-')
run.write_text(s[:a]+upgrade+s[a:])

# Create a text plan on 0.8.8.1 and verify it still exports after upgrade.
for p in list(Path('.').glob('*test-*.py')):
    s=p.read_text().replace('0.8.8.1','0.8.8.2').replace("'0.8.8.0','0.8.8.2'","'0.8.8.0','0.8.8.1','0.8.8.2'")
    if p.name=='test-school.py':
        marker="    tap('Importovat týdenní plán PDF')"
        assert marker in s
        s=s.replace(marker,"    assert 'Zadat týdenní plán ručně' not in texts(nodes())\n"+marker)
    p.write_text(s)
    if p.name.startswith('links-test-'):
        Path('archive-'+p.name[6:]).write_text(s.replace('0.8.8.0','0.8.8.1').replace('Plan0880','Plan0881'))
s=run.read_text()
a=s.index('# Remove')
b=s.index('# Remove',a+1)
upgrade=s[a:b].replace('0.8.8.0','0.8.8.1').replace('regression-links','regression-archive').replace('links-test-','archive-test-')
run.write_text(s[:a]+upgrade+s[a:])
