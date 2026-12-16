from pathlib import Path
import shutil
build=Path('build-v086.sh')
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
change('94000 + GITHUB_RUN_NUMBER','95000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.4')==2
s=s.replace('0.8.7.4','0.8.7.5')
change('  <application android:label=', '''  <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
  <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
  <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
  <application android:label=''')
change('    <activity android:name=".MainActivity"', '''    <service android:name=".MainActivity$WeeklyJob" android:permission="android.permission.BIND_JOB_SERVICE" android:exported="true"/>
    <activity android:name=".MainActivity"''')
change('MainActivity.java HistoryPilot.java','MainActivity.java HistoryPilot.java School.java')
shutil.copy(Path(__file__).with_name('School.java'),'School.java')
change('case "plans": planArchive(); return;', 'case "school": syncPage(); return;\n            case "plans": planArchive(); return;')
change('heading("Týdenní plány");','heading("Týdenní plány");link("Plány z webu školy","plan",this::syncPage);')
change('resumeReading();\n        File[] plans','resumeReading();pendingPlans();\n        File[] plans')
change('base("plans");text("Archiv týdenních plánů",22);','base("plans");pendingPlans();text("Archiv týdenních plánů",22);')
change('    private File draftPdf;',Path(__file__).with_name("Sync.inc").read_text()+'    private File draftPdf;')
change('void manualPlan(){draftPdf=null;', 'void manualPlan(){draftPending=null;draftPdf=null;')
change('draftPdf=file;draftName=title;', 'draftPending=null;draftPdf=file;draftName=title;')
change('        text("Načtené učivo', '''        String notes=School.hints(body);
        if(!notes.isEmpty()){heading("Pomůcky a akce • ověř");text(notes,16);}
        text("Načtené učivo''')
change('j.put("hasPdf",draftPdf!=null);','''j.put("hasPdf",draftPdf!=null);
            School.Week week=School.document(draftRaw);
            if(week!=null)j.put("weekId",week.id).put("grade",6).put("schoolYear","2026/2027");
            if(draftPending!=null)j.put("pdfSha256",draftHash);''')
change('if(draftPdf!=null)draftPdf.delete();draftPdf=null;status="Týdenní plán potvrzen','''if(draftPending!=null){
                final File pending=draftPending;final String hash=draftHash;draftPending=null;
                new Thread(()->{synchronized(INBOX_LOCK){try{
                    if(pending.exists()&&hash.equals(hashPdf(pending)))pending.delete();
                }catch(Exception ignored){}}}).start();
            }
            if(draftPdf!=null)draftPdf.delete();draftPdf=null;status="Týdenní plán potvrzen''')
change('text("Potvrzené učivo",18);','''String notes=School.hints(j.getString("text"));if(!notes.isEmpty()){heading("Pomůcky a akce • návrh");text(notes,16);}text("Potvrzené učivo",18);''')
a=s.index('    static String assessments(')
b=s.index('    EditText editPlanText',a)
change(s[a:b], '    static String assessments(String raw){return School.assessments(raw); }\n')
change('reviewPlan(raw,assessments(raw))','reviewPlan(School.arrange(raw),assessments(raw))')
change('reviewPlan(body,assessments(body))','reviewPlan(School.arrange(body),assessments(body))')
build.write_text(s)
