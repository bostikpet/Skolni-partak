from pathlib import Path
import shutil
build=Path("build-v086.sh")
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
def span(a,b,new):
    start=s.index(a)
    change(s[start:s.index(b,start)],new)
change('95000 + GITHUB_RUN_NUMBER','96000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.5')==2
s=s.replace('0.8.7.5','0.8.7.6')
shutil.copy(Path(__file__).with_name('Weekly.java'),'Weekly.java')
change('HistoryPilot.java School.java','HistoryPilot.java School.java Weekly.java')
span('        resumeReading();pendingPlans();','    private boolean roomy()', '''        resumeReading();
        weeklyHome();
    }
'''+Path(__file__).with_name('Home.inc').read_text())
span('    private static String hashPdf(', '    private static void fetchSchool(', '')
change('hashPdf(pending)','Weekly.hash(pending)')
change('hashPdf(tmp);\n                School.Week','Weekly.hash(tmp);\n                School.Week')
change('private static String fetchPlan(', 'private static File fetchPlan(')
span('            School.Week week=School.document(readPdf(tmp));','        }finally{tmp.delete();}', '''            String raw=readPdf(tmp);
            School.Week week=School.document(raw);
            if(week==null||!id.equals(week.id))throw new IOException("Nesouhlasí třída nebo týden");
            Weekly.Result result;
            synchronized(INBOX_LOCK){
                synchronized(B_LOCK){
                    if(background&&(!syncPrefs(c).getBoolean("daily",false)||Thread.currentThread().isInterrupted()))return null;
                    if(bRestoring||new File(c.getFilesDir(),"restore-pending.zip").exists())throw new IOException();
                    result=Weekly.store(new File(c.getFilesDir(),"weeklyPlans"),id,tmp,raw);
                    if(result.created)planGeneration++;
                }
                File pending=new File(dir,id+".pdf");
                if(pending.exists()&&Weekly.hash(pending).equals(Weekly.hash(tmp)))pending.delete();
            }
            if(background&&result.created)notifyPlan(c);
            return result.dir;
''')
change('Týdenní plán čeká na kontrolu.', 'Nový týdenní plán je uložený.')
span('    private static boolean nearNow(', '    private File draftPending;', '''    private static boolean nearNow(String id){
        java.util.Date now=new java.util.Date();
        return id.equals(Weekly.monday(now,0))||id.equals(Weekly.monday(now,1));
    }
''')
change('Stažené návrhy čekají na potvrzení.', 'Ověřené plány uloží automaticky.')
change('String message=fetchPlan(this,id,url,false);','File saved=fetchPlan(this,id,url,false);')
change('loading=false;syncPage();android.widget.Toast.makeText(this,message,1).show();','loading=false;showPlan(saved);')
change('base("plans");pendingPlans();','base("plans");')
change('text("Potvrzené písemky",18);','text(j.optBoolean("schoolDownload")?"Písemky podle plánu":"Potvrzené písemky",18);')
change('text("Potvrzené učivo",18);','text(j.optBoolean("schoolDownload")?"Učivo":"Potvrzené učivo",18);')
change('if(draftPdf!=null)draftPdf.delete();draftPdf=null;status="Týdenní plán potvrzen','planGeneration++;if(draftPdf!=null)draftPdf.delete();draftPdf=null;status="Týdenní plán potvrzen')
change('private void bRefresh(){expanded=', 'private void bRefresh(){planGeneration++;expanded=')
change('super.onPause();','if(weekRow!=null)weekRow.removeCallbacks(tick);super.onPause();')
build.write_text(s)
