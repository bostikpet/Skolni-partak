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


def changes(base, head):
    # No path filters, detect both halves of a move, including deletions.
    for ref in (base, head):
        require(re.fullmatch('[a-f0-9]{40}', ref), 'commit')
    subprocess.run(['git', 'merge-base', '--is-ancestor', base, head], check=True)
    raw = subprocess.check_output(['git', 'diff', '--raw', '-z', '--no-renames',
                                   '--no-ext-diff', base, head])
    fields = raw.decode().split('\0')
    return {path: meta.split()[1] for meta, path in zip(fields[::2], fields[1::2])}


def plan(files, release=False):
    require(files or release, 'empty diff')
    tests = {'project-rules-guard', 'regression'}
    risk = set()
    for path, mode in files.items():
        p = path.lower()
        if mode not in ('100644', '100755', '000000'):
            risk.add('special-file')
        if re.fullmatch(r'docs/notes/[a-z0-9_-]+\.md', p):
            tests.add('docs')
            continue
        if p.startswith(('app/', 'weekly/', 'plans/', 'reader/', 'student/', 'navigation/', 'ci/')):
            tests.add('source')
            tests.update(('privacy', 'hostile-imports'))
            if p.startswith(('weekly/', 'plans/', 'ci/')):
                tests.add('weekly')
            if p.startswith(('app/data/', 'student/', 'ci/')) or any(
                    x in p for x in ('backup','restore','import','grade','reset','pdf','zip','json','profile','storage')):
                risk.add('data')
                tests.update(('privacy', 'migration', 'hostile-imports', 'restore'))
            if p.startswith(('app/ui/', 'reader/', 'navigation/')):
                tests.add('ui')
            if mode != '100644' or p.startswith('ci/') or 'test' in p or not p.endswith(('.java','.inc')):
                risk.add('controls')
            if p.startswith('app/') and not p.startswith(('app/logic/', 'app/ui/', 'app/data/')):
                risk.add('unclassified')
        elif p.startswith(('books/', 'ucivo/', 'content/', 'media/')) and p.endswith(
                ('.json','.webp','.jpg','.png','.zip','.pdf')):
            tests.update(('book-upgrades','content','hostile-imports'))
            risk.add('curriculum')
        else:
            risk.add('controls')
            tests.add('policy')
    if release:
        tests.update(('source','weekly','ui','privacy','migration','hostile-imports',
                      'restore','book-upgrades','clean-install','upgrade-0894','apk-identity'))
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


def candidate(previous, apk, tested_digest, version='0.9.0'):
    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    baseline = json.loads(Path('fers/apk.json').read_text())[-1]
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


if __name__ == '__main__':
    print(json.dumps(plan(changes(*sys.argv[1:])), sort_keys=True))
