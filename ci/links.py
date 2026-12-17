from pathlib import Path
import shutil
links=Path(__file__).resolve().parents[1]/'weekly/links'
shutil.copy(links/'WeekLinks.java','WeekLinks.java')
p=Path('build-v086.sh')
s=p.read_text()
def change(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
change('99000 + GITHUB_RUN_NUMBER','100000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.9')==2
s=s.replace('0.8.7.9','0.8.8.0')
change('HistoryPilot.java School.java Weekly.java','HistoryPilot.java School.java Weekly.java WeekLinks.java')
change('    private void openWeek(File dir){',(links/'Follow.inc').read_text()+'    private void openWeek(File dir){')
change('            trail.remove(trail.size()-1);','            if("weekpdf".equals(trail.remove(trail.size()-1)))weekReturn=null;')
change('            case "home": home(); return;', '''            case "weekpdf":{
                WeekPosition saved=weekReturn;
                trimTrail(trail.size()-1);
                renderTop();
                if(saved!=null)openWeek(saved.dir,saved);
                return;
            }
            case "home": home(); return;''')
change('        boolean document; ZoomPicture', (links/'Tap.inc').read_text()+'        boolean document; ZoomPicture')
change('ty=document?0:(h-bmp.getHeight()*fit)/2;update();','ty=document?0:(h-bmp.getHeight()*fit)/2;if(restorePdf!=null&&w>0){restorePdf.run();restorePdf=null;}update();')
change('pinch.onTouchEvent(e);if(e.getActionMasked()', 'if(onLink!=null)detectTap(e);pinch.onTouchEvent(e);if(e.getActionMasked()')
p.write_text(s)
