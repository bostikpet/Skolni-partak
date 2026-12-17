"""Generate independent word-centre controls with Poppler. No student data."""
import subprocess,xml.etree.ElementTree as ET,re
from pathlib import Path
for pdf in sorted(Path('.').glob('*.pdf')):
    page=ET.fromstring(subprocess.check_output(['pdftotext','-bbox',pdf,'-'])).find('.//{*}page')
    with pdf.with_suffix('.tsv').open('w') as f:
        for i,w in enumerate(page.findall('.//{*}word')):
            x,y=[sum(float(w.get(d+edge)) for edge in ('Min','Max'))/2 for d in 'xy']
            if 65<y<590 and x>115 and len(re.sub('[^a-zA-ZÀ-ž]','',w.text))>=3:
                print(i,x,y,w.text,sep='\t',file=f)
