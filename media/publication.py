"""Validate the exact archive before either Actions upload or GitHub Release."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

from release_guard import LEDGER, check, sha


def distributed(folder):
    known = json.loads(LEDGER.read_text())
    repo = os.environ['GITHUB_REPOSITORY']
    args = ['gh', 'api', '--paginate', '--jq','@json', f'repos/{repo}/releases?per_page=100']
    for page in map(json.loads, subprocess.check_output(args).splitlines()):
        for release in page:
            if release['draft']:
                continue
            for asset in release['assets']:
                suffix = Path(asset['name']).suffix.lower()
                if suffix not in ('.apk', '.zip'):
                    continue
                digest = (asset.get('digest') or '').removeprefix('sha256:')
                if digest in known:
                    continue
                dest = folder / (str(int(asset['id'])) + suffix)
                with dest.open('xb') as f:
                    subprocess.run(['gh','api','-H','Accept: application/octet-stream',
                                    f"repos/{repo}/releases/assets/{asset['id']}"],stdout=f,check=True)
                if dest.stat().st_size != asset['size'] or digest and sha(dest.read_bytes()) != digest:
                    raise ValueError('release digest mismatch')


def validate(source):
    with zipfile.ZipFile(source) as z:
        m = json.loads(z.read('manifest.json'))
        names = z.namelist()
        listed = {e['path'] for e in m['entries']}
        if (m['schema'] not in (1, 2) or type(m['grade']) is not int or m['grade'] < 1
                or len(names) != len(set(names)) or set(names) != listed | {'manifest.json'}
                or 'manifest.json' in listed):
            raise ValueError('invalid manifest')
        paths = set()
        for row in ([m] if m['schema'] == 1 else m['chapters']):
            key = row['subject'] + '/' + row['chapterId']
            if not re.fullmatch(r'[a-z0-9_-]+/[a-z0-9_-]+', key):
                raise ValueError('invalid key')
            path = 'books/' + key + '.json'
            paths.add(path)
            b = json.loads(z.read(path))
            if not b.get('blocks'):
                raise ValueError('empty chapter')
            for pic in b.get('media', []):
                p = pic['path']
                if not re.fullmatch(r'books/media/[a-zA-Z0-9_-]+\.webp', p) or sha(z.read(p)) != pic['sha256']:
                    raise ValueError('media mismatch')
                paths.add(p)
        if paths != listed:
            raise ValueError('unreferenced or missing entries')
        check(m,z.read)


if __name__ == '__main__':
    candidate, = map(Path,sys.argv[1:])
    with tempfile.TemporaryDirectory() as temp:
        distributed(Path(temp))
        os.environ['BOOK_RELEASES'] = temp
        validate(candidate)
        print('PASS', sha(candidate.read_bytes()))
