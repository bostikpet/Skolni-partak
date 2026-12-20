"""Build the identity ledger from actual distributed files. Never store their content."""
import hashlib
import json
from pathlib import Path
import sys
import os
import zipfile

LEDGER = Path(__file__).with_name('released.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def chapters(m, read):
    if m.get('schema') == 1:
        m = dict(m, chapters=[m])
    if m['format'] != 'skolni-partak-book' or not m['chapters']:
        raise ValueError('book format')
    entries = {}
    for e in m['entries']:
        p = e['path']
        data = read(p)
        if p in entries or len(data) != e['bytes'] or sha(data) != e['sha256']:
            raise ValueError(p)
        entries[p] = e['sha256']
    seen = set()
    for c in m['chapters']:
        key = f"{c['subject']}/{c['chapterId']}"
        p = 'books/' + key + '.json'
        b = json.loads(read(p))
        grade, v = m['grade'], c['contentVersion']
        if (key in seen or type(v) is not int or not 1 <= v <= 2147483647
                or b.get('version', v) != v or b.get('grade', grade) != grade
                or key != b['subject']+'/'+b['chapterId']):
            raise ValueError(key)
        seen.add(key)
        yield f'{grade}/{key}', v, entries[p]


def inventory(path):
    with zipfile.ZipFile(path) as z:
        if len(set(z.namelist())) != len(z.namelist()):
            raise ValueError(path)
        if path.suffix == '.apk':
            for p in z.namelist():
                if p.startswith('assets/books/') and p.endswith('.json'):
                    data = z.read(p)
                    b = json.loads(data)
                    key = b['subject']+'/'+b['chapterId']
                    if p != 'assets/books/'+key+'.json':
                        raise ValueError(p)
                    yield f"{b.get('grade',6)}/{key}", b['version'], sha(data)
        elif 'books/catalog.json' in z.namelist():
            for key, row in json.loads(z.read('books/catalog.json')).items():
                data = z.read('books/objects/'+row['hash'])
                b = json.loads(data)
                if sha(data) != row['hash'] or key != b['subject']+'/'+b['chapterId']:
                    raise ValueError(key)
                yield f"{b.get('grade',6)}/{key}", row['version'], sha(data)
        else:
            yield from chapters(json.loads(z.read('manifest.json')), z.read)


def check(m, read, ledger=LEDGER):
    history = json.loads(ledger.read_text())
    if not any(r['type']=='apk' for r in history.values()) or not any(r['type']=='zip' for r in history.values()):
        raise ValueError('Missing APK or book history')
    # Also inspect releases delivered since the last versioned snapshot.
    folder = Path(os.environ.get('BOOK_RELEASES', Path(__file__).resolve().parents[2] / 'shared'))
    if not folder.is_dir():
        raise ValueError('Set BOOK_RELEASES to the distribution directory')
    for path in sorted(folder.iterdir()):
        if path.suffix not in ('.apk', '.zip'):
            continue
        fingerprint = sha(path.read_bytes())
        if fingerprint in history:
            continue
        if path.suffix == '.zip':
            with zipfile.ZipFile(path) as z:
                if 'books/catalog.json' not in z.namelist() and ('manifest.json' not in z.namelist()
                        or json.loads(z.read('manifest.json')).get('format') != 'skolni-partak-book'):
                    continue
        history[fingerprint] = dict(chapters={k:[v,h] for k,v,h in inventory(path)})
    errors = []
    for key, v, h in chapters(m, read):
        prior = [r['chapters'][key] for r in history.values() if key in r['chapters']]
        if not prior and v == 1:
            errors.append(key+' unconfirmed v1')
        if any(v < n or (v == n and h != old) for n, old in prior):
            errors.append(key+' version conflict')
    if errors:
        raise ValueError(', '.join(errors))


if __name__ == '__main__':
    history = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for name in sys.argv[1:]:
        path = Path(name)
        rows = {k:[v,h] for k,v,h in inventory(path)}
        history[sha(path.read_bytes())] = dict(type=path.suffix[1:], chapters=rows)
    LEDGER.write_text(json.dumps(history, sort_keys=True, indent=1)+'\n')
