from pathlib import Path
import shutil
for path in Path('.').glob('test-*.py'):
    source=path.read_text().replace('0.8.6.3','0.8.7.1')
    if path.name=='test-ui.py':
        source=source.replace("'0.8.6.2','0.8.7.1')","'0.8.6.2','0.8.6.3','0.8.7.1')")
        # Existing tests also search for items above a restored scroll position.
        source=source.replace('if scroll: swipe()', '''if scroll:
            if i==6:
                adb('shell','input','swipe','400','400','400','1500','120')
                time.sleep(.8)
            else: swipe()''')
    if path.name=='test-import.py':
        source=source.replace("adb('push',name,remote)", "adb('push',name,remote);adb('shell','touch',remote)")
    if path.name=='test-book.py':
        # The two migration paths and cancellation exports can fill the entire Recent list.
        # Load the same exact-title DocumentsUI picker as ZIP tests, including scroll and app return.
        a=source.index('def choose_file():')
        b=source.index("    tap('Potvrdit import')",a)
        source=source[:a]+"""def choose_file():
    helpers=Path('test-import.py').read_text().split('try:\\n    make_fixtures()',1)[0]
    picker={}
    exec(compile(helpers,'import-helpers','exec'),picker)
    name='book-test-fixture.json'
    picker['send_file'](name)
    tap('Importovat učivo ze souboru')
    picker['select_file'](name)
"""+source[b:]
        source=source.replace("tap('Zavřít obrázek')","""tap('Zavřít obrázek')
    assert tap_node(lambda n:n.get('content-desc')=='Hlemýžď zahradní (Helix pomatia)',2)
    expect('Zavřít obrázek')
    adb('shell','input','keyevent','4');expect('Postup čtení:')""")
        source=source.replace("expect('Automatická')","""expect('Automatická')
    adb('shell','input','keyevent','4');expect('Chobotnice – mořský hlavonožec')
    assert tap_node(lambda n:n.get('content-desc')=='Zpět' and n.get('package')==ns['pkg'])
    expect('Přírodopis • 6. ročník')
    log('PASS back from difficulty after orientation change returns to bookmark and then subject')""")
    path.write_text(source)
    if path.name in ('test-migration-books.py','test-upgrade.py'):
        path.with_name('r4-'+path.name).write_text(source.replace('0.8.6.2','0.8.6.3'))
shutil.copy(Path(__file__).with_name('test_navigation.py'),'test-navigation.py')
path=Path('run-tests.sh')
source=path.read_text()
start=source.index('TEST_VERSION=')
end=source.index('\npython3 -u test-ui.py',start)
migration=source[start:end]
r4=migration.replace('0.8.6.2','0.8.6.3').replace('regression/','regression-r4/').replace('python3 -u test-migration','python3 -u r4-test-migration').replace('python3 -u test-upgrade','python3 -u r4-test-upgrade')
source=source[:end]+"""
# Remove only the test installation on the disposable emulator between independent upgrades.
test "$(adb shell getprop ro.kernel.qemu | tr -d '\\r')" = 1
adb uninstall cz.skolnipartak.prototyp
"""+r4+source[end:]
path.write_text(source.replace('python3 -u test-book.py','python3 -u test-navigation.py\npython3 -u test-book.py'))
