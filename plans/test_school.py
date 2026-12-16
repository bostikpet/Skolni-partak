"""Disposable API 35 device. A synthetic PDF contains no student data."""
from pathlib import Path
exec(compile(Path('test-import.py').read_text().split('try:\n    make_fixtures()',1)[0],'helpers','exec'))
def make_plan():
    stream=b'BT /F1 14 Tf 50 700 Td (14.12. - 18.12.2026) Tj 0 -35 Td (1. Mat test - geometrie) Tj ET'
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
        b'<< /Length %d >>\nstream\n'%len(stream)+stream+b'\nendstream']
    pdf=b'%PDF-1.4\n'
    offsets=[]
    for i,body in enumerate(objects,1):
        offsets.append(len(pdf))
        pdf+=b'%d 0 obj\n'%i+body+b'\nendobj\n'
    pos=len(pdf)
    pdf+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(b'%010d 00000 n \n'%n for n in offsets)
    pdf+=b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%pos
    Path('school.pdf').write_bytes(pdf)
try:
    assert adb('shell','getprop','ro.kernel.qemu').strip()=='1'
    assert adb('shell','getprop','ro.build.version.sdk').strip()=='35'
    adb('shell','cmd','connectivity','airplane-mode','enable')
    adb('install','-r','Skolni-partak.apk')
    launch();tap('Nastavení');tap('Plány z webu školy')
    expect('ZŠ Nečín • 6. třída','2026/2027','Zapnout denní kontrolu','Zapnout upozornění')
    snap('school-options')
    tap('Libovolná síť včetně mobilních dat');expect('Pouze neměřená síť')
    tap('Zapnout denní kontrolu');expect('Vypnout denní kontrolu')
    assert 'MainActivity$WeeklyJob' in adb('shell','dumpsys','jobscheduler')
    tap('Vypnout denní kontrolu');expect('Zapnout denní kontrolu')
    make_plan();send_file('school.pdf');restart();tap('Nastavení')
    tap('Importovat týdenní plán PDF');select_file('school.pdf')
    expect('Kontrola týdenního plánu','geometrie')
    snap('school-review')
    tap('Potvrdit a uložit do archivu');expect('Týdenní plán potvrzen')
    tap('Plán');tap(picker_names['school.pdf'],partial=True)
    expect('Potvrzené písemky','Pondělí 14.12.2026','geometrie','Potvrzené učivo')
    snap('school-confirmed')
    log('PASS API 35 school scope, opt-in and scheduler, local PDF, assessment and archive')
except Exception:
    log(traceback.format_exc());snap('school-failure');raise
