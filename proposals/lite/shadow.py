"""Consume real Actions steps from the protected checkout. Never issue releases."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

import policy
from policy import require

base, head = sys.argv[1:]
number = int(os.environ['PR_NUMBER'])
rules = runpy.run_path('fers/check.py')
api = rules['api']
repo = rules['REPO']


def current(n, start, end):
    pr = api(f'pulls/{n}')
    require(pr['state'] == 'open' and pr['base']['sha'] == start and pr['head']['sha'] == end
            and all(pr[k]['repo']['full_name'] == repo for k in ('base','head')), 'stale or foreign PR')


def latest(n, start, end, path):
    data = api(f'actions/runs?event=pull_request&head_sha={end}&per_page=100')
    require(data['total_count'] <= 100, 'ambiguous history')
    runs = [r for r in data['workflow_runs'] if r['path'] == path and r['event'] == 'pull_request'
            and r['head_sha'] == end and r['repository']['full_name'] == repo
            and r['head_repository']['full_name'] == repo and any(
                p['number'] == n and p['base']['sha'] == start and p['head']['sha'] == end
                for p in r['pull_requests'])]
    require(runs, 'missing Actions run: ' + path)
    return max(runs, key=lambda r: r['id'])


def verify(n, start, end, workflow, name, step):
    path = '.github/workflows/' + workflow
    if n == number:
        subprocess.run(['git','cat-file','-e',start+':'+path],check=True)
        subprocess.run(['git','diff','--exit-code','--quiet',start,end,'--',path],check=True)
    run = latest(n, start, end, path)
    rid, attempt = run['id'], run['run_attempt']
    url = f'actions/runs/{rid}/attempts/{attempt}/jobs?per_page=100'
    # The independent owner gate can still be waiting. Only consume its prerequisite.
    for _ in range(30):
        result = api(url)
        require(result['total_count'] <= 100, 'ambiguous jobs')
        jobs = [j for j in result['jobs'] if j['name'] == name]
        if jobs and jobs[0]['status'] == 'completed':
            break
        time.sleep(4)
    require(len(jobs) == 1, 'missing or duplicate ' + name)
    job = jobs[0]
    require(job['head_sha'] == end and job['run_id'] == rid and job['run_attempt'] == attempt
            and job['status'] == 'completed' and job['conclusion'] == 'success', name)
    require(sum(s['name'] == step for s in job['steps']) == 1 and
            all(s['status'] == 'completed' and s['conclusion'] == 'success'
                for s in job['steps']), 'failed or skipped step: ' + step)
    again = latest(n, start, end, path)
    require((again['id'],again['run_attempt']) == (rid,attempt), 'superseded attempt')
    current(n, start, end)
    print(json.dumps(dict(pr=n, head=end, run=rid, attempt=attempt, job=name, step=step)))
    return job['html_url']


current(number, base, head)
row = policy.previous_release(api, json.loads(Path('fers/apk.json').read_text()), rules['baseline'])
spec = policy.plan(policy.changes(base, head))
links = {}
links['project-rules-guard'] = verify(number,base,head,'project-rules-guard.yml',
                                     'project-rules-guard','Check approved project rules')
links['regression'] = verify(number,base,head,'fers.yml','checks','Approved rules and committed evidence')
# In this transition checks runs the existing regression suite and validates the
# task, policy hashes and requirement history. The owner decision stays separate.
links['policy'] = links['regression']
if 'docs' in spec['tests']:
    subprocess.run(['git','diff','--check',base,head,'--','docs/'],check=True)
    links['docs'] = links['regression']
if number == 10:
    # Companion evidence only. Never count another PR's tests for this HEAD.
    app = verify(9,'22b96cff98c444153366afb6a2c5b6eb7fa8ba78',
                 'd0c50e287bdb55318b52dbb235d88ab1906e5fc6','app-source.yml',
                 'source','Compile and run application regressions')
if 'source' in spec['tests']:
    # A change to the command list or test harness needs fresh review.
    subprocess.run(['git','diff','--quiet',base,head,'--','tools/check-source.sh',
                    'app/tests','weekly/WeeklyTest.java','plans/SchoolTest.java'],check=True)
    links['source'] = verify(number,base,head,'app-source.yml','source',
                             'Compile and run application regressions')
    for covered in ('migration','restore','weekly'):
        links[covered] = links['source']
missing = sorted(set(spec['tests']) - links.keys())
with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
    print('### FERS LITE • výsledky Actions', file=summary)
    print(head, spec['level'], '· předchozí APK', row['version'], file=summary)
    for name in spec['tests']:
        print(f'- [{name}]({links[name]})' if name in links else '- CHYBÍ ' + name,file=summary)
    if number == 10:
        print(f'- [Aplikační testy PR 9, samostatný commit]({app})',file=summary)
    print('Bez povolení k distribuci nebo sloučení.',file=summary)
require(not missing, 'missing trusted results: ' + ', '.join(missing))
