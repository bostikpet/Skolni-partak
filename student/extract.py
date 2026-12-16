"""Re-use the pinned build and test setup, including all 0.8.7.1 assertions."""
from pathlib import Path
from textwrap import dedent
import subprocess
base=Path(__file__).resolve().parents[1]/'.github/workflows/skolni-v0871-navigace.yml'
if subprocess.check_output(['git','hash-object',str(base)],text=True).strip()!='a4d470cb5182d3fef890b02d0a3979d03119f058':
    raise ValueError('Unexpected 0.8.7.1 workflow')
steps=base.read_text().split('\n      - name: ')[1:]
for output,indexes in [('base.sh',[3,4,5,6,7,9]),('old-download.sh',[11]),('old-tests.sh',[12])]:
    script=''
    for i in indexes:
        script+=dedent(steps[i].split('        run: |\n',1)[1])+'\n'
    Path(output).write_text(script)
    subprocess.run(['bash','-n',output],check=True)
