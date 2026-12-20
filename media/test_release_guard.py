"""python3 media/test_release_guard.py DIRECTORY"""
import json
from pathlib import Path
import sys
import zipfile
from release_guard import check, sha

root = Path(sys.argv[1])
with zipfile.ZipFile(root/'Dejepis-6-v2.zip') as current, zipfile.ZipFile(root/'Dejepis-6-v1.zip') as old:
    m = json.loads(current.read('manifest.json'))
    check(m, current.read)
    assert len(m['chapters']) == 22
    assert set(current.namelist()) == set(old.namelist())
    for row in m['chapters']:
        path = 'books/dej/'+row['chapterId']+'.json'
        assert row['contentVersion'] == 2
        assert dict(json.loads(old.read(path)),version=2) == json.loads(current.read(path))
    for p in current.namelist():
        if p.endswith('.webp'):
            assert current.read(p) == old.read(p)
    def reject(manifest, read, reason):
        try:
            check(manifest, read)
        except ValueError as exc:
            assert reason in str(exc), exc
        else:
            raise AssertionError(reason)
    reject(json.loads(old.read('manifest.json')),old.read,'version conflict')
    path='books/dej/prameny.json'
    data=current.read(path)+b' '
    def read(p):
        return data if p==path else current.read(p)
    reject(m,read,path)
    next(e for e in m['entries'] if e['path']==path).update(bytes=len(data),sha256=sha(data))
    reject(m,read,'6/dej/prameny version conflict')
print('PASS 22 versions, unchanged payloads, stale, checksum, conflict')
