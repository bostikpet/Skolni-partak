from pathlib import Path
build=Path('build-v086.sh')
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
change('97000 + GITHUB_RUN_NUMBER','98000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.7')==2
s=s.replace('0.8.7.7','0.8.7.8')
change('        tab(tabs,"Plán","plan",plan,this::planArchive);\n','')
change('clickable(target,()->{if(week==null)planArchive();else showPlan(dir);});','''target.setOnClickListener(null);
                target.setClickable(false);target.setFocusable(false);
                if(week!=null)clickable(target,()->openWeek(dir));''')
change('TextView dot=type("●",18,false','TextView dot=type("●  ›",18,false')
change('    void planArchive(){',Path(__file__).resolve().parents[1].joinpath('weekly/Viewer.inc').read_text()+'    void planArchive(){')
change('text(new File(dir,"original.pdf").isFile()?"Původní PDF je archivováno beze změny v telefonu.":"Ručně zadaný plán.",14);',
       'if(new File(dir,"original.pdf").isFile())button("Otevřít původní PDF",()->openWeek(dir));else text("Ručně zadaný plán.",14);')
change('ZoomPicture(android.graphics.Bitmap b){','boolean document; ZoomPicture(android.graphics.Bitmap b){')
change('fit=Math.min(w/(float)bmp.getWidth(),h/(float)bmp.getHeight());','fit=document?w/(float)bmp.getWidth():Math.min(w/(float)bmp.getWidth(),h/(float)bmp.getHeight());')
change('ty=(h-bmp.getHeight()*fit)/2;update();','ty=document?0:(h-bmp.getHeight()*fit)/2;update();')
build.write_text(s)
