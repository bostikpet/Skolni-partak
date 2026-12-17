"""Partition the generated serial suite. Refuse to silently drop new tests."""
import json
from pathlib import Path
import re
import sys

def split(script, quick=False, build=False):
    lines = [line for line in script.splitlines() if line.strip() and not line.startswith('#')]
    assert lines.pop(0) == 'set -euo pipefail'
    groups = {'school': ['bash .navigation-source/weekly/check.sh']}
    core = []
    while lines and lines[0].startswith('python3 '):
        core.append(lines.pop(0))
    assert core == ['python3 -u test-'+name+'.py' for name in
                    ('ui','navigation','book','import','student','media')], core
    groups['navigation'] = core[:2]
    # The book and backup tests require nonempty statistics from a real UI session.
    groups['books'] = core[:1] + core[2:]
    versions = set()
    while lines:
        # Keep the original emulator guard. A fresh AVD must have no installation.
        guard, uninstall, setup, before, upgrade, after = lines[:6]
        del lines[:6]
        assert guard == """test "$(adb shell getprop ro.kernel.qemu | tr -d '\\r')" = 1"""
        assert uninstall == 'adb uninstall cz.skolnipartak.prototyp'
        match = re.fullmatch(r'TEST_VERSION=([.0-9]+) TEST_APK=(regression[-a-z0-9]*/Skolni-partak.apk) python3 -u test-ui.py',setup)
        assert match, setup
        version, apk = match.groups()
        assert version not in versions
        versions.add(version)
        prefix = apk.split('/')[0].removeprefix('regression').lstrip('-')
        prefix = prefix+'-' if prefix else ''
        assert before == f'python3 -u {prefix}test-migration-books.py before'
        assert upgrade == f'python3 -u {prefix}test-upgrade.py'
        assert after == f'python3 -u {prefix}test-migration-books.py after'
        groups['from-'+version] = [guard,
            'installed=$(adb shell pm list packages cz.skolnipartak.prototyp)',
            'test -z "$installed"', setup, before, upgrade, after]
    assert versions == {'0.8.6.2','0.8.6.3',*('0.8.7.'+str(i) for i in range(1,10 if build else 6))} | ({'0.8.8.0','0.8.8.1'} if build else set())
    if quick:
        return {'school':groups['school'],'smoke':core[:1]}
    return groups

if __name__ == '__main__':
    mode = sys.argv[1]
    assert mode in ('full','quick')
    groups = split(Path('run-tests.sh').read_text(), mode=='quick', sys.argv[2]=='build')
    Path('shards').mkdir()
    matrix = []
    for name, commands in groups.items():
        api = 35 if name=='school' else 34
        script = ['set -euo pipefail',
                  """test "$(adb shell getprop ro.kernel.qemu | tr -d '\\r')" = 1""",
                  f"""test "$(adb shell getprop ro.build.version.sdk | tr -d '\\r')" = {api}""", *commands]
        Path('shards', name+'.sh').write_text('\n'.join(script)+'\n')
        matrix.append({'name':name,'api':api})
    print(json.dumps({'include':matrix},separators=(',',':')))
