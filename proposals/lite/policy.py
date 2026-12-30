"""Shadow policy only. No signing, publishing or approval writes."""
import hashlib
import re
import subprocess
import sys
import json
from pathlib import Path


def require(value, reason):
    if not value:
        raise ValueError(reason)


class Diff(dict):
    def __init__(self):
        super().__init__()
        self.routine = set()
        self.data = set()


def same_scope(path, before, after):
    if not before or not after or '\0' in after:
        return False
    if path == 'docs/HANDOVER.md':
        return after.startswith(before.rstrip('\n') + '\n')
    if path == 'docs/ROADMAP.md':
        # Only the status field and explicit progress notes are operational.
        def protected(text):
            return [re.sub(r'^\*\*Stav — [^*\n]+\*\* ', '', line)
                    for line in text.splitlines() if line.strip() and not
                    re.fullmatch(r'(?:Průběh|Ověření|Větev) — [^<>]+', line)]
        return protected(before) == protected(after)
    if re.fullmatch(r'content/[a-z]+[0-9]+/[a-z0-9_-]+\.txt', path):
        def ids(t):
            return re.findall(r'^(?:@|## )([^|\s]+)|^([\w-]+ \d+)\|', t, re.M)
        return bool(ids(before)) and ids(before) == ids(after)
    if re.fullmatch(r'(?:books|ucivo|content)/[\w/-]+\.json', path):
        def structure(text):
            def obj(pairs):
                require(len(dict(pairs)) == len(pairs), 'duplicate JSON key')
                return dict(pairs)
            def strip(x):
                if isinstance(x, list):
                    return [strip(v) for v in x]
                if isinstance(x, dict):
                    return {k: (None if k in ('text','explanation','summary','caption','question')
                                and isinstance(v,str) and v.strip() else strip(v)) for k,v in x.items()}
                return x
            data = json.loads(text, object_pairs_hook=obj)
            require(isinstance(data,dict) and data.get('id'), 'chapter')
            return strip(data)
        try:
            return structure(before) == structure(after)
        except ValueError:
            return False
    return False


def changes(base, head):
    # No path filters, detect both halves of a move, including deletions.
    for ref in (base, head):
        require(re.fullmatch('[a-f0-9]{40}', ref), 'commit')
    subprocess.run(['git', 'merge-base', '--is-ancestor', base, head], check=True)
    raw = subprocess.check_output(['git', 'diff', '--raw', '-z', '--no-renames',
                                   '--no-ext-diff', base, head])
    fields = raw.decode().split('\0')
    result = Diff()
    for meta, path in zip(fields[::2], fields[1::2]):
        mode = meta.split()[1]
        result[path] = mode
        def read(ref):
            return subprocess.check_output(['git','cat-file','blob',ref+':'+path]).decode()
        modified = meta.startswith(':100644 100644 ') and meta.endswith(' M')
        if modified and path.endswith(('.md','.txt','.json')):
            if same_scope(path, read(base), read(head)):
                result.routine.add(path)
        if path.lower().endswith(('.java','.inc')):
            for ref, exists in ((base,not meta.startswith(':000000')), (head,mode!='000000')):
                if exists and re.search(r'profile|profil|backup|restore|sharedpreferences|fileoutput|'
                                        r'openfile|sqlite|import(?!\s)|writeBytes|FileInput|saveData|'
                                        r'getFilesDir|\.persist\(|\.putString\(',read(ref),re.I):
                    result.data.add(path)
    return result


def plan(files, release=False):
    require(files or release, 'empty diff')
    tests = {'project-rules-guard', 'regression'}
    risk = set()
    for path, mode in files.items():
        p = path.lower()
        if mode not in ('100644', '100755', '000000'):
            risk.add('special-file')
        if path in getattr(files, 'routine', ()):
            if p.startswith('docs/'):
                tests.add('docs')
            else:
                tests.update(('book-upgrades','content','hostile-imports'))
            continue
        if re.fullmatch(r'docs/notes/[a-z0-9_-]+\.md', p):
            tests.add('docs')
            continue
        if p.startswith(('app/', 'weekly/', 'plans/', 'reader/', 'student/', 'navigation/', 'ci/')):
            tests.add('source')
            tests.update(('privacy', 'hostile-imports'))
            if p.startswith(('weekly/', 'plans/', 'ci/')):
                tests.add('weekly')
            if (p.startswith(('app/data/', 'student/', 'ci/', 'plans/'))
                    or p in ('app/ui/school.inc','weekly/weekly.java','weekly/viewer.inc')
                    or path in getattr(files, 'data', ()) or any(
                    x in p for x in ('backup','restore','import','grade','reset','pdf','zip','json','profil','storage','database','persist','preferences'))):
                risk.add('data')
                tests.update(('privacy', 'migration', 'hostile-imports', 'restore'))
            if p.startswith(('app/ui/', 'reader/', 'navigation/')):
                tests.add('ui')
            if mode != '100644' or p.startswith('ci/') or 'test' in p or not p.endswith(('.java','.inc')):
                risk.add('controls')
            if p.startswith('app/') and not p.startswith(('app/logic/', 'app/ui/', 'app/data/')):
                risk.add('unclassified')
        elif p.startswith(('books/', 'ucivo/', 'content/', 'media/')) and p.endswith(
                ('.txt','.json','.webp','.jpg','.png','.zip','.pdf')):
            tests.update(('book-upgrades','content','hostile-imports'))
            risk.add('curriculum')
        else:
            risk.add('controls')
            tests.add('policy')
    if release:
        tests.update(('source','weekly','ui','privacy','migration','hostile-imports',
                      'restore','book-upgrades','clean-install','upgrade-previous','apk-identity'))
        tests.update('APP-%03d' % i for i in range(1,7))
    return dict(level='release' if release else 'sensitive' if risk else 'routine',
                tests=sorted(tests), reasons=sorted(risk))


def evidence(required, jobs):
    # Input ONLY from trusted CI adapter, never a file supplied by the PR.
    for name in required:
        matches = [j for j in jobs if j['name'] == name]
        require(len(matches) == 1, name)
        job = matches[0]
        require(job['status'] == 'completed' and job['conclusion'] == 'success', name)
        steps = job['steps']
        require(any(s['name'] == 'verify/' + name for s in steps) and
                all(s['conclusion'] == 'success' for s in steps), name)


def evaluate(files, jobs, *, audit_tree, owner_tree, tree, distribution=False):
    require(re.fullmatch('[0-9a-f]{40}', tree), 'tree')
    spec = plan(files, distribution)
    evidence(spec['tests'], jobs)
    if spec['level'] != 'routine':
        require(audit_tree == tree, 'Ferda')
        require(owner_tree == tree, 'owner')
    # No live release adapter is installed. A preview is never a release permit.
    require(not distribution, 'distribution locked')
    return 'preview'


PACKAGE = 'cz.skolnipartak.prototyp'
CERT = '50698721fa7eebaa599eef87c8f2c44714047d435b333292d3e2a9eb53c80038'


def identity(path):
    def output(*args):
        return subprocess.check_output([*args, str(path)], text=True)
    certs = re.findall(r'^Signer #\d+ certificate SHA-256 digest: ([0-9a-f]+)$',
                       output('apksigner','verify','--print-certs'), re.M)
    require(certs == [CERT], 'signer')
    package, code, version = re.findall(
        r"^package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'",
        output('aapt', 'dump', 'badging'), re.M)[0]
    require(package == PACKAGE, 'applicationId')
    return int(code), version


def candidate(previous, apk, tested_digest, version, baseline):
    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    require(sha(previous) == baseline['sha256'], 'baseline')
    require(sha(apk) == tested_digest, 'APK changed')
    old, old_name = identity(previous)
    new, name = identity(apk)
    require(old_name == baseline['version'] and name == version and new > old, 'version')
    def key(v):
        require(re.fullmatch(r'\d+(?:\.\d+){1,3}', v), 'version format')
        nums = list(map(int,v.split('.')))
        return nums + [0]*(4-len(nums))
    require(key(name) > key(old_name) and sha(apk) == tested_digest, 'rollback or changed')


def previous_release(get, registry, verify):
    # The protected FERS registry includes prereleases, unlike releases/latest.
    row = registry[-1]
    page = 1
    while True:
        releases = get(f'releases?per_page=100&page={page}')
        assets = [a for r in releases if not r['draft'] for a in r['assets']
                  if a['name'].lower().endswith('.apk')]
        if assets:
            require(assets[0]['id'] == row['asset'], 'stale APK registry')
            break
        require(len(releases) == 100, 'no previous APK')
        page += 1
    verify(get, row)
    return row


if __name__ == '__main__':
    print(json.dumps(plan(changes(*sys.argv[1:])), sort_keys=True))
