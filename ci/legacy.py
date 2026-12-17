"""Move both old quiz entry points to the original package settings."""
from pathlib import Path
build=Path('build-v086.sh')
s=build.read_text()
link='        link("Další procvičování","practice",this::extras);\n'
heading='        heading("Původní balíček učiva");\n'
assert s.count(link)==2 and s.count(heading)==1
assert s.count('0.8.7.8')==2 and s.count('98000 + GITHUB_RUN_NUMBER')==1
s=s.replace(link,'').replace(heading,heading+link)
build.write_text(s.replace('Další procvičování','Původní kvízy').replace('0.8.7.8','0.8.7.9').replace('98000 + GITHUB_RUN_NUMBER','99000 + GITHUB_RUN_NUMBER'))
