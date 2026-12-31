"""Checked adaptations of the frozen 0.8.9.4 activity. No APK operations."""
from pathlib import Path


def integrate(main):
    def edit(old,new,count=1):
        nonlocal main
        if main.count(old)!=count:
            raise ValueError((old,main.count(old)))
        main=main.replace(old,new)

    edit('!key.equals(visibleWeek))return;', '!key.equals(visibleWeek)||generation!=planGeneration)return;')
    edit(r'week==null?"Plán zatím není k dispozici":"Týdenní plán\n"+week.label','Weekly.title(week,key)')
    edit('School.SCOPE+"202[67]-','"necin-6-[0-9]{4}-[0-9]{4}-')
    edit('substring(School.SCOPE.length(),School.SCOPE.length()+10)','substring(f.getName().length()-14,f.getName().length()-4)')
    edit('key.substring(School.SCOPE.length())','key.substring(key.length()-10)')
    edit('"Školní rok 2026/2027"','"Školní rok "+School.schoolYear(new java.util.Date())')
    edit('"schoolYear","2026/2027"','"schoolYear",School.schoolYear(week.start)')
    edit('dot.setContentDescription("Aktuální týden")','dot.setContentDescription(key.equals(week.id)?"Aktuální týden":"Příští plán")')
    edit('if(draftPdf!=null)try(InputStream', '''if(Weekly.duplicate(root,j,draftPdf)){
                stage.delete();if(draftPdf!=null)draftPdf.delete();draftPdf=null;
                status="Tento plán už je uložen.";planGeneration++;home();return;
            }
            if(draftPdf!=null)try(InputStream''')
    edit('bookLeave();uChapter(subject,cs.optJSONObject(n));',
         'bookLeave();fromArrow=true;try{uChapter(subject,cs.optJSONObject(n));}finally{fromArrow=false;}')
    edit('logicalAnchor=readAnchor();','logicalAnchor=fromArrow?"":readAnchor();')
    edit('private boolean bookOpen(', 'private boolean fromArrow;\n    private boolean bookOpen(')

    main=main.replace('getPreferences(0)','progress()').replace('SUBJECTS','grade().subjects')
    edit('private static final int[] ORDER={0,1,2,3,5,4,6,7};','')
    main=main.replace('ORDER','grade().order')
    edit('type(names[i],17','type(grade()==Grade.SIX?names[i]:sub[1],17')
    edit('super.onCreate(b);','super.onCreate(b);readSelection();')
    edit('private void bRefresh(){','private void bRefresh(){readSelection();')
    edit('caption="6. třída"','caption=grade().label()')
    edit('type("6. třída",31','type(grade().label(),31')
    edit('info.addView(type("ZŠ Nečín",17,false,Color.WHITE));','''info.addView(type("ZŠ Nečín",17,false,Color.WHITE));
        if(!nickname().isEmpty())info.addView(type(nickname(),17,false,Color.WHITE));''')
    edit('        resumeReading();\n        weeklyHome();','''        weeklyHome();
        resumeReading();''')
    edit('heading("Vzhled a čtení");','link("Profil žáka","ces",this::editProfile);link("Vybrat ročník","ces",this::chooseGrade);heading("Vzhled a čtení");')
    edit('link("Importovat učivo ze souboru","ces",()->uPick("pri"));\n        link("Správa učebnic"', 'link("Správa obsahu"')
    edit('heading("Týdenní plány");link','heading("Týdenní plány");if(grade().legacy())link')
    edit('Weekly.current(archiveRoot(),now)','Weekly.current(archiveRoot(),now,grade().number,grade().program)')
    edit('Weekly.week(Weekly.read(selected))','Weekly.week(Weekly.read(selected),grade().number,grade().program)')
    edit('School.Week week=School.document(draftRaw);','j.put("grade",grade().number).put("program",grade().program);School.Week week=Weekly.week(j,grade().number,grade().program);')
    edit('.put("grade",6).put("schoolYear"', '.put("schoolYear"')
    edit('WeekLinks.Scan.read(sheet,image)','WeekLinks.Scan.read(sheet,image,grade().labels())')
    edit('TextbookPages.resolve(link,uPack(link.subject))','TextbookPages.resolve(link,uPack(link.subject),grade())')
    edit('if(!dialog.isShowing()||busy())return;', 'if(!dialog.isShowing()||busy()||grade().title(link.subject)==null)return;')
    edit('JSONObject p=bJson(raw);p.getString("name");','JSONObject p=bJson(raw);bookRequire(p.optInt("grade",6)==grade().number&&grade().program.equals(p.optString("program","necin")),"Plán z jiného ročníku");p.getString("name");')
    edit('link("Starší kvízy a výsledky"', 'if(grade().legacy())link("Starší kvízy a výsledky"')
    edit('button("Správa učebnic",()->bookManager());','')
    edit('Kompletní záloha obsahuje učivo','Soukromá záloha všech ročníků obsahuje profil, výběr ročníku, učivo')
    edit('Přenos učiva je určen','Přenos aktuálního ročníku bez profilu je určen')
    edit('text("Správa učebnic",24);text("Importuj ZIP s výkladem a obrázky. Otázky a výsledky se nemění.",16);',
         'text("Správa obsahu",24);text(grade().label()+" • Učivo, otázky a učebnice. Typ souboru poznám automaticky.",16);')
    main=main.replace('Správa učebnic','Správa obsahu').replace('Správy učebnic','Správy obsahu')
    edit('button("Importovat učebnicový balíček"', 'button("Importovat učivo nebo učebnici"')
    edit('bookImportUri(data.getData())','identify(data.getData())')
    edit('Lessons.load(uFile(id),id)','loadLesson(id)')
    for part in ['"weeklyPlans"','"books-v0862"','"ucivo2-"+id+".json"']:
        main=main.replace('new File(getFilesDir(),'+part,'new File(gradeDir(),'+part)
    edit('Lessons.file(getFilesDir(),id)','Lessons.file(gradeDir(),id)')
    main=main.replace('id.equals("pri")&&!wasReset','grade().legacy()&&id.equals("pri")&&!wasReset')
    edit('if(!"pri".equals(a[0])||wasReset','if(!grade().legacy()||!"pri".equals(a[0])||wasReset')
    edit('return "pri/mekkysi".equals(key)', 'return grade().legacy()&&"pri/mekkysi".equals(key)')
    edit('if(wasReset(subject))throw new FileNotFoundException()', 'if(!grade().legacy()||wasReset(subject))throw new FileNotFoundException()')
    edit('if("pri/mekkysi".equals(key))block','if(grade().legacy()&&"pri/mekkysi".equals(key))block')
    edit('java.util.Arrays.asList("ces","mat","ang","dej","pri","fyz","zem","inf").contains(subject)','grade().title(subject)!=null')
    edit('m.getInt("grade")==6','integer(m,"grade")==grade().number&&grade().program.equals(m.has("program")?m.getString("program"):"necin")')
    edit('p.getInt("grade")==6','integer(p,"grade")==grade().number')
    main=main.replace('[a-z]{3}','[a-z0-9][a-z0-9_-]{0,39}').replace('name.substring(6,9)','name.substring(6,name.length()-5)')
    edit('return "reset.6."+id','return "reset."+grade().number+"."+id')
    edit('resetStart(id,6)','resetStart(id,grade().number)')
    edit('bookRequire(grade==6&&','bookRequire(grade==grade().number&&')
    main=main.replace('+" • 6. ročník"','+" • "+grade().label()')
    edit('bReview(data.getData())','bReview(data.getData(),true)')
    edit('private void bReview(android.net.Uri uri)', 'private void bReview(android.net.Uri uri,boolean restoring)')
    edit('Obnovit zálohu / importovat učivo','Obnovit úplnou zálohu',2)
    edit('if(!undo&&!(full&&Boolean.TRUE.equals(prefs.get(resetFlag(id)))))',
         'if(!undo&&!(full&&(Boolean.TRUE.equals(prefs.get(resetFlag(id)))||(m.has("absent")&&m.getJSONObject("absent").optBoolean(id)))))')
    edit('m.put("appVersion",version());',"""m.put("appVersion",version());
            if(mode==B_FULL){
                JSONObject absent=new JSONObject();
                for(String[] row:grade().subjects)if(!entries.has("ucivo/"+row[0]+".json"))absent.put(row[0],true);
                m.put("absent",absent);
            }""")
    edit('private void bMake(File' ,'private void bMakeOne(File')
    edit('private String bVerify(File','private String bVerifyOne(File')
    edit('}change.add(id);','}if(!full)bookCheckSubjectReplacement(id,next);change.add(id);')
    edit('if(full){for(String[] subject:grade().subjects)', 'if(!full&&entries.has(BOOK_INDEX))bookMerge(bookCatalog(),bookBackupCatalog(z,entries),h->bZipRead(z,BOOK_OBJECT_PREFIX+bookHashId(h),BOOK_OBJECT_MAX));if(full){for(String[] subject:grade().subjects)')
    edit('if(b!=null && b.containsKey("nav.routes"))', 'if(b!=null && grade().key.equals(b.getString("school.scope",Grade.SIX.key)) && b.containsKey("nav.routes"))')
    edit('@Override protected void onSaveInstanceState(Bundle b){','@Override protected void onSaveInstanceState(Bundle b){b.putString("school.scope",grade().key);')
    edit('private void bRefresh(){readSelection();','private void bRefresh(){readSelection();trimTrail(0);weekReturn=null;')
    edit('private void bValidatePrefs(JSONObject p)throws Exception{','private void bValidatePrefs(JSONObject p)throws Exception{if(p.has("profile.name")){Object name=p.getJSONObject("profile.name").get("value");bookRequire(grade().legacy()&&name instanceof String&&((String)name).length()<=40,"Neplatný profil");}')
    edit('if(p.has("grade"))bookRequire(integer(p,"grade")==grade().number','if(!grade().legacy()||p.has("grade"))bookRequire(integer(p,"grade")==grade().number')
    edit('private String bApply(File','private String bApplyOne(File')
    edit('bVerify(input);int installed','bVerifyOne(input);int installed')
    edit('m.put("format",B_FORMAT);','m.put("format",B_FORMAT);if(grade()!=Grade.SIX)m.put("catalog",grade().json());')
    start=main.index('JSONObject entries=',main.index('mode=m.getString("mode");',main.index('info=bVerify(f);hash=')))
    main=main[:start]+'bookRequire(restoring==mode.equals("full"),restoring?"Pro učivo použij Správu obsahu.":"Pro obnovu použij Zálohy.");requireSubjects(m,z);}}'+main[main.index('\n',start):]
    edit('private void settingsPage(){', (Path(__file__).resolve().parents[1]/'app/ui/School.inc').read_text()+
         '''    private JSONObject loadLesson(String id)throws Exception{
        JSONObject p=uValidate(new String(uFile(id).readFully(),StandardCharsets.UTF_8));
        if(!id.equals(p.getString("subject")))throw new JSONException("subject");
        return p;
    }
    private void settingsPage(){''')

    # Route a first-install asset through the existing persistent rollback journal.
    edit('if(bStartupRecovery())return;', 'if(bStartupRecovery())return;if(seedBundledCurriculum())return;')
    restore_start=main.index('private void bRestore(android.net.Uri uri,String digest){')
    restore_end=main.index('private void bSaveSafety(',restore_start)
    before_restore,after_restore=main[:restore_start],main[restore_end:]
    main=main[restore_start:restore_end]
    edit('private void bRestore(android.net.Uri uri,String digest){', '''private void bRestore(android.net.Uri uri,String digest){bRestore(uri,digest,false);}
    private void bRestore(android.net.Uri uri,String digest,boolean bundled){''')
    edit('File incoming=null,tmp=null;String result;boolean blocked=false;',
         'File incoming=null,tmp=null;String result;boolean blocked=false,seeded=false;')
    edit('incoming=bReadUri(uri);if(!digest.equals(bFileHash(incoming)))',
         'incoming=bundled?readBundledCurriculum():bReadUri(uri);if(!bundled&&!digest.equals(bFileHash(incoming)))')
    edit('if(!bPending().renameTo(bLast()))throw new IOException("Nelze uzavřít obnovu");',
         'if(!bPending().renameTo(bLast()))throw new IOException("Nelze uzavřít obnovu");seeded=bundled;')
    edit('final String message=result;final boolean unsafe=blocked;',
         'final String message=result;final boolean unsafe=blocked,installed=seeded;')
    edit('if(unsafe)bRecoveryError(message);else{bRefresh();bResult(message);}',
         'if(unsafe)bRecoveryError(message);else{bRefresh();if(installed)home();else bResult(message);}')
    main=before_restore+main+after_restore
    # 0.9.2: preserve legacy routes, normal practice starts without a difficulty menu.
    start=main.index('    private void dMenu(')
    end=main.index('    private void uStart(String id,String cid,int mode)',start)
    menu=main[start:end]
    if 'Automatická' not in menu or 'Smíšená' not in menu:
        raise ValueError('Difficulty menu changed')
    main=main[:start]+'''    private void dMenu(String id,String cid,int mode){
        base("level:"+id+":"+(cid==null?"":cid)+":"+mode);
        button(mode==0?"Procvičovat":"Zkušební písemka",()->uStart(id,cid,mode,mode==0?D_AUTO:D_MIXED));
        button("Zpět",this::navigateBack);
    }
'''+main[end:]
    edit('if(mode==2)uStart(id,cid,mode,D_MIXED);else dMenu(id,cid,mode);',
         'uStart(id,cid,mode,mode==0?D_AUTO:D_MIXED);')
    edit('}return dTarget(n,yes);','}return Quiz.dTarget(n,yes,pool);')
    edit('status="Týdenní plán potvrzen a uložen v telefonu.";','status="";android.widget.Toast.makeText(this,"Týdenní plán uložen.",android.widget.Toast.LENGTH_SHORT).show();')
    edit('button("Přepočítat návrh písemek z textu",()->exam.setText(assessments(plan.getText().toString())));',
         '''final String[] proposed={tests};
        final Runnable refreshProposal=()->{
            String next=assessments(plan.getText().toString());
            String merged=Weekly.mergeAssessmentDraft(proposed[0],next,exam.getText().toString());
            proposed[0]=next;
            if(!merged.equals(exam.getText().toString()))exam.setText(merged);
        };
        plan.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            public void onTextChanged(CharSequence s,int start,int before,int count){}
            public void afterTextChanged(android.text.Editable s){
                plan.removeCallbacks(refreshProposal);plan.postDelayed(refreshProposal,400);
            }
        });''')
    edit('()->savePlan(plan.getText().toString(),exam.getText().toString())',
         '()->{plan.removeCallbacks(refreshProposal);refreshProposal.run();savePlan(plan.getText().toString(),exam.getText().toString());}')
    # Plan opens at the top without moving the existing bookmark until real navigation.
    edit('private boolean fromArrow;', 'private boolean fromArrow,fromPlan;')
    edit('if(chapter!=null)uChapter(subject,chapter);','if(chapter!=null){fromPlan=true;try{uChapter(subject,chapter);}finally{fromPlan=false;}}')
    begin=main.index('        }else{\n            String[] titles=',main.index('private void followWeek('))
    stop=main.index('\n        }',begin+15)
    main=main[:begin]+'''        }else{
            goFromWeek(dialog,origin,link.subject,null);'''+main[stop:]
    edit('logicalAnchor=fromArrow?"":readAnchor();','logicalAnchor=(fromArrow||planPreview)?"":readAnchor();')
    edit('private final class BookScreen {','private final class BookScreen {\n        boolean planPreview=fromPlan;')
    edit('progress().edit().putString(RECENT,id+"/"+c.optString("id")).apply();','if(!fromPlan)progress().edit().putString(RECENT,id+"/"+c.optString("id")).apply();')
    edit('if(!ready||logicalAnchor.isEmpty())return;String v=logicalAnchor;',
         'if(planPreview||!ready||logicalAnchor.isEmpty())return;String v=logicalAnchor;')
    edit('putString(key,v).putString("book.last."+subject,cid);','putString(key,v).putString("book.last."+subject,cid).putString(RECENT,subject+"/"+cid);')
    edit('if(ready&&!layingOut&&geometryMatches()){capture();refresh();save(false);}',
         'if(ready&&!layingOut&&geometryMatches()){if(y!=oy)planPreview=false;capture();refresh();save(false);}')
    edit('int i=headingIndices.get(n);logicalAnchor=ids.get(i)+"|0.000";','int i=headingIndices.get(n);planPreview=false;logicalAnchor=ids.get(i)+"|0.000";')
    edit('b.putString("book.anchor",bookScreen.logicalAnchor);','b.putString("book.anchor",bookScreen.planPreview?"":bookScreen.logicalAnchor);b.putBoolean("book.preview",bookScreen.planPreview);')
    edit('return bookOpen(s,bookChapter(s,c));','fromPlan=b.getBoolean("book.preview",false);try{return bookOpen(s,bookChapter(s,c));}finally{fromPlan=false;}')
    # Add a second visible row using the same refresh and scope as the plan.
    edit("    private LinearLayout weekRow;",
         "    private LinearLayout weekRow,assessmentRows;\n    private String visibleDay=\"\";")
    edit("        weekRow=row();\n        block(panel,weekRow);",
         "        assessmentRows=new LinearLayout(this);assessmentRows.setOrientation(1);\n        block(panel,assessmentRows);assessmentRows.setVisibility(android.view.View.GONE);\n        weekRow=row();\n        block(panel,weekRow);")
    edit("        final String key=Weekly.monday(now,0);",
         "        final String key=Weekly.monday(now,0),day=Weekly.dayKey(now);\n        final LinearLayout assessmentTarget=assessmentRows;\n        final Grade scope=grade();")
    edit("        if(key.equals(visibleWeek)&&generation==visibleGeneration)return;\n        visibleWeek=key;visibleGeneration=generation;",
         "        if(key.equals(visibleWeek)&&day.equals(visibleDay)&&generation==visibleGeneration)return;\n        visibleWeek=key;visibleDay=day;visibleGeneration=generation;")
    edit("            File selected=null;School.Week dates=null;",
         "            File selected=null;School.Week dates=null;\n            java.util.List<String> upcoming=new java.util.ArrayList<>();")
    edit("                    if(selected!=null)dates=Weekly.week(Weekly.read(selected),grade().number,grade().program);",
         "                    if(selected!=null)dates=Weekly.week(Weekly.read(selected),scope.number,scope.program);\n                    upcoming=Weekly.upcoming(archiveRoot(),now,scope.number,scope.program);")
    edit("            final School.Week week=dates;",
         "            final School.Week week=dates;\n            final java.util.List<String> exams=upcoming;")
    edit("                target.removeAllViews();\n                target.setBackground",
         "                if(scope!=grade()||assessmentTarget!=assessmentRows||!day.equals(visibleDay))return;\n                assessmentTarget.removeAllViews();\n                assessmentTarget.setVisibility(exams.isEmpty()?android.view.View.GONE:android.view.View.VISIBLE);\n                if(!exams.isEmpty()){\n                    assessmentTarget.addView(type(\"Nadcházející písemky\",20,true,INK));\n                    for(String exam:exams){\n                        TextView item=type(exam,16,false,INK);\n                        item.setPadding(dp(8),dp(6),dp(8),dp(6));block(assessmentTarget,item);\n                    }\n                }\n                target.removeAllViews();\n                target.setBackground")
    # A recreated Activity must wait for an in-process restore, never roll it back
    # or show a false interrupted-operation notice while the original worker owns it.
    edit('if(!bPending().isFile()&&!bRestoring)return false;',
         '''if(bRestoring){
            loading=true;base();text("Dokončuji načtení dat…",20);
            new android.os.Handler(android.os.Looper.getMainLooper()).post(new Runnable(){
                public void run(){
                    if(isFinishing()||isDestroyed())return;
                    if(bRestoring){new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(this,150);return;}
                    loading=false;
                    if(!bStartupRecovery()){bRefresh();home();}
                }
            });
            return true;
        }
        if(!bPending().isFile())return false;''')
    # 0.9.3: read-only presentation. Keep original state calculations and storage.
    def replace_method(signature,new):
        nonlocal main
        start=main.index(signature)
        end=main.index('\n    }',start)+len('\n    }')
        main=main[:start]+new+main[end:]
    replace_method('    private void mHome(String id){','')
    replace_method('    private void resultsPage(){',(Path(__file__).resolve().parents[1]/'app/ui/ReviewOverview.inc').read_text())
    edit('case "results": resultsPage(); return;', 'case "results": resultsPage(); return;\n            case "curriculum": curriculumPage(id); return;')
    edit('if("results".equals(route))caption="Výsledky";','if("results".equals(route))caption="Výsledky";\n        if(route!=null&&(route.equals("curriculum")||route.startsWith("curriculum:")))caption="Přehled učiva";')
    edit('link("Vybrat ročník","ces",this::chooseGrade);','link("Vybrat ročník","ces",this::chooseGrade);link("Přehled učiva","ces",()->curriculumPage(""));')
    edit('link("Chytré procvičování předmětu","practice",','link("Procvičovat","practice",')
    edit('link("Statistiky znalostí a historie","results",()->sHome(id));','')
    edit('link("Přehled znalostí","results",()->mHome(id));','',2)
    edit('text(p.optString("title")+" • v"+p.optInt("version")+" • "+uQuestions(p,null).size()+" otázek",16);','')
    edit('text(p.optString("source"),14);','')
    # Move the existing last-result lines to the overview, not the subject menu.
    start=main.index('    void subjectHome(')
    end=main.index('\n    }',start)+len('\n    }')
    subject=main[start:end]
    import re
    for pattern in (r'text\("Poslední písemka: "[^;]+;', r'text\("Poslední procvičování: "[^;]+;',
                    r'int n=uErrors\(id\)\.size\(\);text\("Otázky k opakování: "[^;]+;(?:if\(n>0\)button\([^;]+;)?'):
        subject,count=re.subn(pattern,'',subject)
        if count!=1: raise ValueError(('subject overview line',pattern,count))
    main=main[:start]+subject+main[end:]
    # Keep detailed history and targeted repeat accessible, but return to the overview.
    start=main.index('    private void sHome(String id){')
    end=main.index('\n    }',start)+len('\n    }')
    stats=main[start:end]
    target='button("Zpět na předmět",()->subjectHome(id,uTitle(id),""));'
    if stats.count(target)!=1: raise ValueError('Statistics return route changed')
    main=main[:start]+stats.replace(target,'button("Zpět na přehled",this::navigateBack);')+main[end:]
    import runpy
    return runpy.run_path(str(Path(__file__).with_name("diktaty.py")))["integrate"](main)
