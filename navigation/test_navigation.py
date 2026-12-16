"""Run on the disposable API 34 emulator after the smart-review suite."""
from pathlib import Path
import os, re, time, traceback, zipfile, json
helpers = Path('test-import.py').read_text().split('try:\n    make_fixtures()',1)[0]
exec(compile(helpers,'import-helpers','exec'))

def back():
    adb('shell','input','keyevent','4')
    time.sleep(.6)

def bounds(n):
    return list(map(int,re.findall(r'\d+',n.get('bounds',''))))

def arrow():
    assert tap_node(lambda n:n.get('content-desc')=='Zpět' and n.get('package')==pkg,2)

def dialog_action(discard):
    expect('Ukončit test?', 'Rozpracovaný test se neuloží.')
    label='Ukončit bez uložení' if discard else 'Pokračovat v testu'
    resource='android:id/button1' if discard else 'android:id/button2'
    buttons=[(n.get('resource-id'),n.get('text')) for n in nodes() if n.get('class')=='android.widget.Button']
    log('Dialog actions: '+repr(buttons))
    assert tap_node(lambda n:n.get('resource-id')==resource
                    and n.get('text','').casefold()==label.casefold()
                    and n.get('enabled')=='true', 2), buttons

def view(label):
    matches=[n for n in nodes() if n.get('text')==label]
    assert len(matches)==1, label
    return bounds(matches[0])

def snapshot(name):
    export_zip('Vytvořit kompletní zálohu','skolni-partak-zaloha-',name)
    with zipfile.ZipFile(name) as z:
        return json.loads(z.read('nastaveni.json'))

def answer():
    choices=[n.get('text') for n in nodes() if n.get('class')=='android.widget.Button'
             and not n.get('text','').startswith('Ukončit')]
    assert len(choices)>=2,choices
    tap(choices[0])

def edge():
    adb('shell','cmd','overlay','enable-exclusive','--category','com.android.internal.systemui.navbar.gestural')
    time.sleep(2)
    assert adb('shell','settings','get','secure','navigation_mode').strip()=='2'
    restart()
    tap('Předměty – 6. ročník')
    expect('8 předmětů')
    w,h=map(int,re.findall(r'(\d+)x(\d+)',adb('shell','wm','size'))[-1])
    adb('shell','input','swipe','1',str(h//2),str(w*2//3),str(h//2),'320')
    expect('Moje příprava do školy')
    log('PASS edge swipe returns to home')

try:
    before=snapshot('nav-before.zip')
    assert 'u3.stats.pri' in before
    edge()
    bio()
    expect('Přírodopis • 6. ročník')
    tap('Prvoci')
    expect('Prvoci')
    back()
    expect('Přírodopis • 6. ročník')
    arrow()
    expect('8 předmětů')
    arrow()
    expect('Moje příprava do školy')
    log('PASS system Back and fixed arrow')
    tap('Spustit původní kvíz')
    arrow()
    expect('Moje příprava do školy')
    tap('Spustit původní kvíz')
    tap('100')
    back()
    dialog_action(True)
    expect('Moje příprava do školy')
    bio()
    tap('Prvoci')
    ns['swipe']()
    target='Procvičovat kapitolu • 8 otázek'
    pos=view(target)
    tap(target)
    arrow()
    assert view(target)==pos
    tap(target)
    tap('Lehká • 6 otázek')
    expect('Otázka 1 / 6')
    back()
    expect('Obtížnost • Přírodopis')
    tap('Lehká • 6 otázek')
    answer()
    expect('Pokračovat')
    arrow()
    expect('Ukončit test?')
    dialog_action(False)
    tap('Pokračovat')
    expect('Otázka 2 / 6')
    original=texts(nodes())
    back()
    dialog_action(False)
    assert texts(nodes())==original
    tap('Ukončit bez uložení')
    dialog_action(True)
    expect('Obtížnost • Přírodopis')
    log('PASS chapter position, quiz cancellation and unchanged question order')
    restart()
    tap('Předměty – 6. ročník')
    tap('Dějepis',partial=True)
    tap('Zkušební písemka • 10 otázek')
    answer()
    expect('Otázka 2 /')
    back()
    dialog_action(True)
    expect('Dějepis • 6. ročník')
    assert snapshot('nav-after.zip')==before, 'Cancellation changed preferences or review state'
    log('PASS cancelled history, original and modern quizzes leave all preferences unchanged')
    restart()
    tap('Předměty – 6. ročník')
    ns['swipe']()
    target='Zálohy a přenos učiva'
    pos=view(target)
    tap(target)
    arrow()
    assert view(target)==pos
    log('PASS list scroll restoration')
    restart()
    tap('Spustit původní kvíz')
    for index,correct in enumerate(['100','Měď a cín','Váhami','Keltové','6'],1):
        expect('Otázka '+str(index)+' / 5')
        tap(correct)
        expect('Správně!')
        tap('Pokračovat')
    expect('Výsledek: 5 / 5')
    back()
    expect('Moje příprava do školy','Poslední výsledek: 5 / 5')
    log('PASS completed quiz never reopens a question on Back')
except Exception:
    log(traceback.format_exc())
    snap('navigation-failure')
    raise
