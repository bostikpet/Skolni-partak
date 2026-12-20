"""Non-distributable, in-memory fixtures. No APK, output ZIP or write token."""
import io
import json
import os
import tempfile
import zipfile
from pathlib import Path
from publication import validate, sha


def fixture(grade, key, version, bad=False, extra=False):
    subject, cid = key.split('/')
    path = f'books/{key}.json'
    body = json.dumps(dict(subject=subject, chapterId=cid, grade=grade, schema=1,
                           title="CI", version=version, media=[],
                           blocks=[dict(id='uvod',type='paragraph',text='CI')])).encode()
    m = dict(format='skolni-partak-book',grade=grade,schema=2,minReaderVersion='0.8.8.2',
             chapters=[dict(subject=subject,chapterId=cid,contentVersion=version)],
             entries=[dict(path=path,bytes=len(body),sha256=sha(body))])
    data = io.BytesIO()
    with zipfile.ZipFile(data,'w') as z:
        z.writestr('manifest.json',json.dumps(m))
        z.writestr(path,body.replace(b'CI',b'XX') if bad else body)
        if extra:
            z.writestr('unused','CI')
    return data


def run():
    published = []
    def submit(name, source):
        validate(source)
        published.append(name)  # Test double for upload, reachable only on success.

    submit('grade7',fixture(7,'test/new',2))
    for name, archive, reason in [
        ('digest',fixture(7,'test/new',2,bad=True),'books/test/new.json'),
        ('same-version',fixture(6,'dej/prameny',2),'version conflict'),
        ('rollback',fixture(6,'zem/zem-vesmir',1),'version conflict'),
        ('extra',fixture(7,'test/new',2,extra=True),'invalid manifest')]:
        try:
            submit(name,archive)
        except ValueError as exc:
            if reason not in str(exc):
                raise
            print('BLOCKED',name,str(exc))
        else:
            raise AssertionError(name)
    if published != ['grade7']:
        raise AssertionError(published)
    print('PASS upload calls: valid=1 invalid=0')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as root:
        os.environ['BOOK_RELEASES'] = root
        run()
