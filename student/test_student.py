from pathlib import Path
exec(compile(Path('test-import.py').read_text().split('try:\n    make_fixtures()',1)[0],'student-helpers','exec'))
def photo():
    for _ in range(4):
        for n in nodes():
            if n.get('content-desc','').startswith('Fotografie: '):return n.get('content-desc')
    raise AssertionError('No cover photo')
try:
    restart();expect('Pokračovat ve čtení','Měkkýši')
    snap('student-home')
    tap('Měkkýši');expect('Měkkýši • Přírodopis')
    adb('shell','input','keyevent','4');expect('Vybrat předmět')
    tap('Výsledky');tap('Přírodopis');expect('Statistiky • Přírodopis')
    tap('Plán');expect('Archiv týdenních plánů')
    tap('Domů');tap('Vybrat předmět →');snap('student-grid')
    tap('Přírodopis');tap('Měkkýši')
    with zipfile.ZipFile('candidate-v4.zip') as archive:
        manifest=json.loads(archive.read('manifest.json'))
        files={k:archive.read(k) for k in archive.namelist() if k!='manifest.json'}
    path='books/pri/mekkysi.json'
    book=json.loads(files[path])
    media={m['id']:m for m in book['media']}
    assert photo()=='Fotografie: '+media['photo_hlemyzd']['alt']
    snap('student-chapter')
    manifest['chapters']=[dict(subject='pri',chapterId='mekkysi',contentVersion=5)]
    del files['books/pri/prvoci.json']
    for name,value,ok in [('bad','missing',False),('schema','process_hlemyzd',False),('cover','photo_slimak',True)]:
        book['coverMediaId']=value
        files[path]=raw(book)
        bookzip(name+'.zip',files,manifest)
        import_book(name+'.zip',ok)
        if not ok:expect('Neplatná titulní fotografie')
    restart();bio();tap('Měkkýši')
    assert photo()=='Fotografie: '+media['photo_slimak']['alt']
    snap('student-updated')
    log('PASS home shortcut, tabs, restored photo, invalid cover rejection and explicit cover by stable ID')
except Exception:
    log(traceback.format_exc());snap('student-failure');raise
