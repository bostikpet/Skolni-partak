"""Apply the navigation layer to the exact generated R4 Android source."""
from pathlib import Path
import re

build = Path('build-v086.sh')
src = build.read_text()
def replace(before, after):
    global src
    if src.count(before) != 1:
        raise ValueError(f'Unexpected R4 source: {before[:90]}')
    src = src.replace(before, after)

def line(prefix, replacement):
    replace(next(x for x in src.splitlines() if x.strip().startswith(prefix)), replacement)

replace('android:versionName="0.8.6.3"', 'android:versionName="0.8.7.1"')
replace('90000 + GITHUB_RUN_NUMBER','91000 + GITHUB_RUN_NUMBER')
replace('bookMinVersion("0.8.6.3")','bookMinVersion("0.8.7.1")')
replace('<activity android:name=".MainActivity"', '''<activity android:name=".MainActivity"
      android:enableOnBackInvokedCallback="true"
      android:configChanges="orientation|screenSize|smallestScreenSize|keyboardHidden"''')
line('void base(){', Path(__file__).with_name('Navigation.java.inc').read_text())
line('@Override public void onBackPressed(){','')
# Routes are stable IDs, read from the current content on each return.
for method, route in {
    'home()':'"home"', 'subjectsHome()':'"subjects"', 'subjectHome(String id,String title,String hours)':'"subject:"+id',
    'sHome(String id)':'"stats:"+id','sHistory(String id)':'"answers:"+id','mHome(String id)':'"review:"+id',
    'historyHome()':'"history"', 'historyLesson(int topic)':'"lesson:"+topic',
    'atlasHome()':'"atlas"', 'atlasLesson(int index)':'"picture:"+index',
    'bHome()':'"backup"', 'bookManager()':'"books"', 'planArchive()':'"plans"',
    'showPlan(File dir)':'"plan:"+dir.getName()',
    'dMenu(String id,String cid,int mode)':'"level:"+id+":"+(cid==null?"":cid)+":"+mode',
}.items():
    start=src.index('void '+method+'{')
    end=src.index('base();',start)
    assert end-start<500, method
    src=src[:end]+'base('+route+');'+src[end+7:]

replace('if(bookOpen(id,c))return;base();','if(bookOpen(id,c))return;base("chapter:"+id+":"+c.optString("id"));')
replace('bookScreen=next;next.show();','bookScreen=next;enter("chapter:"+subject+":"+cid);updateBack(true);next.show();')
replace('header.addView(label(chapter.optString("title")+" • "+uTitle(subject),16,true));',
        'header.addView(titleBar(label(chapter.optString("title")+" • "+uTitle(subject),16,true)));')
replace('if(bookResume(b))return;home();','''if(b!=null && b.containsKey("nav.routes")){
            trail.addAll(b.getStringArrayList("nav.routes"));
            offsets.addAll(b.getIntegerArrayList("nav.scroll"));
            if(bookResume(b))return;
            renderTop();return;
        }home();''')
replace('onSaveInstanceState(Bundle b){if(bookScreen', '''onSaveInstanceState(Bundle b){
        if(!busy() && !recoveryBlocked){
            if(ordinary!=null && !transientPage && !trail.isEmpty()) offsets.set(trail.size()-1,ordinary.getScrollY());
            b.putStringArrayList("nav.routes",new java.util.ArrayList<>(trail));
            b.putIntegerArrayList("nav.scroll",new java.util.ArrayList<>(offsets));
        }
        if(bookScreen''')
replace('base();text("Kontrola týdenního plánu"', 'base();editingPlan=true;text("Kontrola týdenního plánu"')
replace('bRecoveryError(String error){base();','bRecoveryError(String error){recoveryBlocked=true;base();')
replace('private void bRefresh(){','private void bRefresh(){recoveryBlocked=false;')
replace('if(loading)return;loading=true;status="Načítám balíček', 'if(busy())return;loading=true;status="Načítám balíček')
replace('b.setOnClickListener(w->r.run());panel.addView(b);','b.setOnClickListener(w->{if(!busy() && w.isAttachedToWindow())r.run();});panel.addView(b);')
# All quiz paths use the same cancellation policy, including answer feedback.
replace('active=q;quizRevision=revision;', 'beginQuiz();active=q;quizRevision=revision;')
replace('void feedback(String a){', 'void feedback(String a){answered=true;')
replace('void finishQuiz(){', 'void finishQuiz(){inQuiz=false;')
replace('uSubject=id;uMode=mode;', 'beginQuiz();uSubject=id;uMode=mode;')
replace('if(!sAwaiting)return;sAwaiting=false;', 'if(!sAwaiting)return;answered=true;sAwaiting=false;')
replace('void uFinish(){','void uFinish(){inQuiz=false;')
replace('histErrors=new java.util.ArrayList<>();','beginQuiz();histErrors=new java.util.ArrayList<>();')
replace('getPreferences(0).edit().putBoolean("history.missed."+q[1],!ok).apply();',
        'answered=true;historyChanges.put("history.missed."+q[1],!ok);')
replace('boolean saved=getPreferences(0).edit().putString(histMode==1?', '''inQuiz=false;
        android.content.SharedPreferences.Editor writer=getPreferences(0).edit();
        for(java.util.Map.Entry<String,Boolean> change:historyChanges.entrySet())
            writer.putBoolean(change.getKey(),change.getValue());
        historyChanges.clear();
        boolean saved=writer.putString(histMode==1?''')
for label, callback in [('Ukončit bez uložení','subjectHome(uSubject,uTitle(uSubject),"")'),
                         ('Ukončit kvíz','home()'), ('Ukončit a vrátit se','historyHome()')]:
    replace(f'button("{label}",()->{callback});',f'button("{label}",this::navigateBack);')
# The content and section sizes change after import. Show the status and the new summary.
replace('base("subject:"+id);text(title+', 'if(!uNotice.isEmpty() && trail.contains("subject:"+id)) offsets.set(trail.indexOf("subject:"+id),0);base("subject:"+id);text(title+')
build.write_text(src)
