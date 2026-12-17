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

# Keep legacy quizzes and saved scores accessible only from backups.
build=Path('build-v086.sh')
s=build.read_text()
a=s.index('        heading("Původní balíček učiva");')
b=s.index('        text("Školní parťák • "',a)
actions=s[s.index('        link("Stáhnout / aktualizovat',a):s.index('        text("Internet je potřeba',a)]
s=s[:a]+s[b:]
history='        link("Původní dějepis a výsledky","dej",this::historyHome);'
s=s.replace(history+'\n','').replace('        if(id.equals("dej"))button("Původní dějepis a výsledky",()->historyHome());\n','')
s=s.replace('if(id.equals("dej")&&p==null){historyHome();return;}','')
s=s.replace('        base("extras");heading(', '        base("extras");\n'+history+'\n        heading(')
end=s.index('    }\n    private void resultsPage()')
s=s[:end]+actions+s[end:]
end=s.index('\n',s.index('        text("Učebnicový ZIP patří'))
s=s[:end]+'\n        link("Starší kvízy a výsledky","practice",this::extras);'+s[end:]
assert s.count('Původní dějepis a výsledky')==1 and 'p==null){historyHome()' not in s
assert s.count('0.8.8.0')==2 and '100000 + GITHUB_RUN_NUMBER' in s
build.write_text(s.replace('0.8.8.0','0.8.8.1').replace('100000 + GITHUB_RUN_NUMBER','101000 + GITHUB_RUN_NUMBER'))
