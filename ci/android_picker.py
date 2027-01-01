"""UI helpers from kit-1 (50446548681), limited to current navigation and a fresh emulator."""
import json, hashlib, zipfile, copy, uuid
import subprocess, time, re, os, xml.etree.ElementTree as ET
from pathlib import Path
out = Path('test-output') / os.environ['TEST_VERSION']
out.mkdir(parents=True, exist_ok=True)
version = os.environ['TEST_VERSION']
pkg = 'cz.skolnipartak.prototyp'

def adb(*args):
    return subprocess.check_output(['adb', *args], text=True, timeout=45)

def log(s):
    print(s, flush=True)
    with (out / 'report.txt').open('a', encoding='utf-8') as f:
        f.write(s + '\n')

def nodes():
    for attempt in range(4):
        try:
            adb('shell', 'uiautomator', 'dump', '/sdcard/skolni-ui.xml')
            raw = adb('shell', 'cat', '/sdcard/skolni-ui.xml')
            root = ET.fromstring(raw)
            (out / 'last-ui.xml').write_text(raw, encoding='utf-8')
            return list(root.iter('node'))
        except (subprocess.SubprocessError, ET.ParseError):
            time.sleep(1)
    raise AssertionError('Cannot read Android UI')

def texts(ns):
    return [n.get('text', '') for n in ns if n.get('text')]

def swipe():
    size = adb('shell', 'wm', 'size')
    w, h = map(int, re.findall('(\\d+)x(\\d+)', size)[-1])
    adb('shell', 'input', 'swipe', str(w // 2), str(int(h * 0.78)), str(w // 2), str(int(h * 0.26)), '400')
    time.sleep(0.35)

def tap(label, scroll=True, partial=False):
    for i in range(18 if scroll else 4):
        ns = nodes()
        for n in ns:
            t = n.get('text', '') or n.get('content-desc', '')
            if (label in t if partial else label == t) and n.get('enabled') == 'true':
                a, b, c, d = map(int, re.findall('\\d+', n.get('bounds', '')))
                if c > a and d > b and (d - b >= 12):
                    adb('shell', 'input', 'tap', str((a + c) // 2), str((b + d) // 2))
                    time.sleep(0.5)
                    return
        if scroll:
            if i == 6:
                adb('shell', 'input', 'swipe', '400', '400', '400', '1500', '120')
                time.sleep(0.8)
            else:
                swipe()
        else:
            time.sleep(0.4)
    raise AssertionError('Button not found: ' + label + ' | ' + str(texts(ns)))

def expect(*phrases):
    for _ in range(5):
        current = '\n'.join(texts(nodes()))
        if all((x in current for x in phrases)):
            return
        time.sleep(0.5)
    raise AssertionError('Expected ' + str(phrases) + '; got ' + current)

def snap(name):
    with (out / (name + '.png')).open('wb') as f:
        subprocess.run(['adb', 'exec-out', 'screencap', '-p'], stdout=f, check=True, timeout=30)

def launch():
    adb('shell', 'am', 'start', '-W', '-n', pkg + '/.MainActivity')
    time.sleep(1)
    assert 'versionName=' + version in adb('shell', 'dumpsys', 'package', pkg)
    expect('Školní parťák', 'Vybrat předmět')

def bio():
    tap('Vybrat předmět →')
    tap('Přírodopis', partial=True)

def stats():
    if version in ('0.9.3','0.9.4','0.9.5','0.9.6'):
        tap('Výsledky')
        tap('Přírodopis')
        expect('Celý předmět','Zvládnuto:','Dosud neprocvičeno:')
        tap('Podrobné statistiky a historie')
    else:
        tap('Statistiky znalostí a historie')
answers = {'Kolik buněk tvoří tělo typického prvoka?': 'Jedna', 'Jak se pohybuje měňavka?': 'Panožkami', 'Čím se pohybuje trepka?': 'Brvami', 'K čemu slouží potravní vakuola?': 'K trávení potravy', 'Jak se mnozí prvoci nepohlavně rozmnožují?': 'Dělením buňky', 'Které onemocnění způsobují zimničky?': 'Malárii'}

def seed():
    log('START clean emulator; no personal data')
    adb('install', '-r', os.environ.get('TEST_APK', 'Skolni-partak.apk'))
    adb('shell', 'input', 'keyevent', '82')
    adb('shell', 'svc', 'wifi', 'disable')
    adb('shell', 'svc', 'data', 'disable')
    launch()
    bio()
    stats()
    expect('Procvičeno různých otázek: 0 / 24', 'Správně: 0 • Chybně: 0')
    log('PASS clean install, offline UI, initial statistics')
    snap('01-initial')
    tap('Zpět na předmět')
    tap('Prvoci')
    tap('Učivo')
    tap('Procvičovat kapitolu • 8 otázek')
    expect('Automatická • hlavně lehká', 'Lehká • 6 otázek')
    tap('Lehká • 6 otázek')
    seen = set()
    for i in range(6):
        ns = nodes()
        ts = texts(ns)
        found = [q for q in answers if q in ts]
        assert len(found) == 1, 'Unexpected question ' + str(ts)
        q = found[0]
        assert q not in seen
        seen.add(q)
        expect('Otázka ' + str(i + 1) + ' / 6 • Lehká')
        if i == 0:
            candidates = [n.get('text', '') for n in ns if n.get('class') == 'android.widget.Button' and n.get('text') not in (answers[q], 'Ukončit bez uložení', '')]
            assert candidates, 'No wrong answer available'
            tap(candidates[0])
            expect('Správná odpověď: ' + answers[q])
        else:
            tap(answers[q])
            expect('Správně!')
        current = nodes()
        assert q in texts(current) and answers[q] in texts(current)
        if i == 0:
            assert candidates[0] in texts(current)
        assert all((n.get('clickable') == 'false' for n in current if n.get('text') == answers[q]))
        if i < 2:
            snap('feedback-' + str(i))
        tap('Zobrazit výsledek' if i == 5 else 'Další otázka →')
    expect('Výsledek: 5 / 6')
    snap('02-result')
    log('PASS manual difficulty, six unique light questions, 5 correct / 1 wrong')
    expect('83 %', 'Projít chyby (1)')
    tap('Projít chyby (1)')
    expect('Tvoje odpověď:', 'Správně:')
    tap('Projít chyby (1)')
    tap('Procvičit všechny dosavadní chyby')
    expect('Otázka 1 / 1 • Lehká')
    ns = nodes()
    found = [q for q in answers if q in texts(ns)]
    assert len(found) == 1
    tap(answers[found[0]])
    expect('Správně!')
    tap('Zobrazit výsledek')
    expect('Výsledek: 1 / 1')
    tap('Zpět na předmět')
    stats()
    expect('Procvičeno různých otázek: 6 / 24', 'Správně: 6 • Chybně: 1', 'Úspěšnost odpovědí: 86 %')
    snap('03-statistics')
    log('PASS repeated question, distinct count, accumulated accuracy')
    adb('shell', 'am', 'force-stop', pkg)
    launch()
    bio()
    stats()
    expect('Procvičeno různých otázek: 6 / 24', 'Správně: 6 • Chybně: 1', 'Úspěšnost odpovědí: 86 %')
    snap('04-restart')
    log('PASS persistence after process restart')

def sha(x):
    return hashlib.sha256(x).hexdigest()

def raw(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()

def writezip(p, files, m):
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
        z.writestr('manifest.json', raw(m))

def bookzip(p, files, m):
    m = copy.deepcopy(m)
    m['entries'] = [dict(path=k, bytes=len(v), sha256=sha(v)) for k, v in sorted(files.items())]
    writezip(p, files, m)

def tap_node(match, attempts=8):
    for _ in range(attempts):
        for n in nodes():
            if match(n):
                b = list(map(int, re.findall('\\d+', n.get('bounds', ''))))
                if len(b) == 4 and b[2] > b[0] and (b[3] > b[1]):
                    adb('shell', 'input', 'tap', str((b[0] + b[2]) // 2), str((b[1] + b[3]) // 2))
                    time.sleep(0.6)
                    return True
        time.sleep(0.5)
    return False

def restart():
    adb('shell', 'am', 'force-stop', pkg)
    launch()

def backups():
    restart()
    tap('Nastavení')
    tap('Zálohy a přenos učiva')

def manager():
    restart()
    tap('Nastavení')
    tap('Správa obsahu')
picker_names = {}

def document_title(n, actual):
    return n.get('package', '').endswith('.documentsui') and n.get('resource-id') == 'android:id/title' and (n.get('enabled') == 'true') and (n.get('text') == actual)

def select_file(name):
    actual = picker_names[name]

    def choose(attempts):
        if not tap_node(lambda n: document_title(n, actual), attempts):
            return False
        for _ in range(5):
            ui = nodes()
            if any((n.get('package') == pkg for n in ui)):
                log('Selected document title ' + actual + ' and returned to ' + pkg)
                return True
            time.sleep(0.5)
        raise AssertionError('No app return after selecting ' + actual + ': ' + repr(texts(ui)))
    if choose(3):
        return
    if not tap_node(lambda n: n.get('content-desc', '') in ('Show roots', 'Open navigation drawer', 'Show navigation drawer'), 3):
        adb('shell', 'input', 'tap', '35', '100')
        time.sleep(0.5)
    tap('Downloads', partial=True)
    for attempt in range(12):
        if choose(2):
            return
        swipe()
    log('Picker could not find ' + actual + ' for ' + name + '; visible labels: ' + repr(texts(nodes())))
    raise AssertionError('Cannot select ' + name + ' as ' + actual)

def send_file(name):
    actual = 'q' + uuid.uuid4().hex[:8] + Path(name).suffix
    picker_names[name] = actual
    remote = '/sdcard/Download/' + actual
    adb('push', name, remote)
    adb('shell', 'touch', remote)
    adb('shell', 'am', 'broadcast', '-a', 'android.intent.action.MEDIA_SCANNER_SCAN_FILE', '-d', 'file://' + remote)
    log('Picker fixture ' + name + ' -> ' + actual)

def import_book(name, ok):
    send_file(name)
    manager()
    tap('Importovat učivo nebo učebnici')
    select_file(name)
    expect('Import učebnic dokončen.' if ok else 'Import nebyl dokončen.')

def export_zip(label, prefix, dest):
    backups()
    tap(label)
    time.sleep(0.5)
    if tap_node(lambda n: n.get('content-desc', '') in ('Show roots', 'Open navigation drawer', 'Show navigation drawer'), 2):
        tap('Downloads', partial=True)
    assert tap_node(lambda n: n.get('text', '').lower() == 'save'), 'Save not found'
    expect('Soubor byl uložen.', 'Kontrolní součty všech položek souhlasí.')
    names = [n for n in adb('shell', 'ls', '-t', '/sdcard/Download').splitlines() if n.startswith(prefix) and n.endswith('.zip')]
    assert names, 'Export not found in Downloads'
    adb('pull', '/sdcard/Download/' + names[0], dest)
    return names[0]
