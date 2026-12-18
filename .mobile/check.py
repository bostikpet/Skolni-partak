"""Offline regression checks. Run from the repository root with Python 3 and PyYAML."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
from unittest.mock import patch
import yaml

workflow = Path('.github/workflows/opencode-mobile.yml').read_text()
w = yaml.load(workflow, Loader=yaml.BaseLoader)
assert w['on']=={'push':{'branches':['setup/opencode-smoke'],'paths':['UKOL.txt']}}
assert w['permissions']=={} and 'secrets.' not in workflow and 'id-token' not in workflow
assert set(w['jobs'])=={'analyze','document'}
assert sum(int(j['timeout-minutes']) for j in w['jobs'].values())<=30
assert w['jobs']['analyze']['permissions']=={'contents':'read'}
assert w['jobs']['document']['permissions']=={'contents':'write'}
assert w['jobs']['document']['needs']=='analyze'
for j in w['jobs'].values():
    for value in ("github.actor_id == '35238586'",'github.triggering_actor == github.repository_owner',
                  "github.ref == 'refs/heads/setup/opencode-smoke'", "github.repository == 'bostikpet/Skolni-partak'"):
        assert value in j['if']
    for step in j['steps']:
        if 'run' in step:
            assert '${{' not in step['run']
            subprocess.run(['bash','-n'],input=step['run'],text=True,check=True)
            if "<<'PY'" in step['run']:
                compile(step['run'].split("<<'PY'\n",1)[1].rsplit('\nPY',1)[0],'workflow','exec')
assert 'unshare --net' in workflow and 'persist-credentials' in workflow
cfg=json.loads(Path('.mobile/local.json').read_text())
assert list(cfg['providers'])==['local'] and cfg['model']=='local/qwen'
assert cfg['providers']['local']['settings']['baseURL']=='http://127.0.0.1:18282/v1'
assert cfg['permissions']==[dict(action='*',resource='*',effect='deny')]
mod=runpy.run_path('.mobile/run.py')
prepare=mod['prepare']
real=mod['read']
def check(request):
    with patch.dict(prepare.__globals__,read=lambda path,limit:request if path=='UKOL.txt' else real(path,limit)):
        with contextlib.redirect_stdout(io.StringIO()):
            return prepare()
for bad in ('', 'DOKUMENT', 'PUSH\ntext', 'ANALYZA\nSOUBOR weekly/../../AGENTS.md\nx',
            'ANALYZA\nSOUBOR .github/workflows/release-0882.yml\nx','DOKUMENT\nSOUBOR /etc/passwd\nx',
            'ANALYZA\nx'+ '\nSOUBOR weekly/links/Follow.inc'*4):
    try:
        check(bad)
    except ValueError:
        continue
    raise AssertionError(bad)
marker='$(exit 19) <script> * /oc'
for mode in ('ANALYZA','DOKUMENT'):
    result,prompt=check(mode+'\nSOUBOR weekly/links/Follow.inc\n'+marker)
    assert result==mode and marker in prompt and 'goFromWeek' in prompt
    for p in [Path('AGENTS.md'),*Path('docs').glob('*.md')]:
        assert str(p) in prompt and p.read_text().splitlines()[0] in prompt
print('OK: syntax, permissions, paths, input handling, both modes, document excerpts')
