"""Read-only Actions observation. Run from a trusted checkout, never sign."""
import json
import os
from pathlib import Path
import runpy
import sys
import policy

base, head = sys.argv[1:]
rules = runpy.run_path('fers/check.py')
api = rules['api']
pr = api('pulls/' + str(int(os.environ['PR_NUMBER'])))
policy.require(pr['base']['sha'] == base and pr['head']['sha'] == head, 'stale PR')
registry = json.loads(Path('fers/apk.json').read_text())
row = policy.previous_release(api, registry, rules['baseline'])
spec = policy.plan(policy.changes(base, head))
print(json.dumps(dict(base=base, head=head, previous=row['version'],
                      previous_sha256=row['sha256'], **spec), sort_keys=True))
with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
    print('### FERS LITE • souběžné měření', file=summary)
    print(head, spec['level'], '· předchozí APK', row['version'], file=summary)
    print('Vyžadováno:', ', '.join(spec['tests']), file=summary)
    print('Bez povolení k distribuci nebo sloučení.', file=summary)
