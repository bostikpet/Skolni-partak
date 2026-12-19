from pathlib import Path
build=Path('build-v086.sh')
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
def include(name):
    return Path(__file__).with_name(name+'.inc').read_text()
change('93000 + GITHUB_RUN_NUMBER','94000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.3')==2
s=s.replace('0.8.7.3','0.8.7.4')
change('schema==1||schema==2,"Nepodporovaný formát učebnice"', 'schema==1||schema==2||schema==3,"Nepodporovaný formát učebnice"')
change('JSONArray chapters=schema==1?new JSONArray().put(m):m.getJSONArray("chapters");','JSONArray chapters=schema==2?m.getJSONArray("chapters"):new JSONArray().put(m);')
change('            for(int i=0;i<chapters.length();i++){JSONObject c=chapters.getJSONObject(i);String k=bookKey', '''            if(schema==3)return mediaUpdate(m,byPath,get);
            for(int i=0;i<chapters.length();i++){JSONObject c=chapters.getJSONObject(i);String k=bookKey''')
change('        return refs;\n    }\n    private void bookCheckAnchors','''        checkSlots(p,media,blocks);
        return refs;
    }
'''+include('Media')+'    private void bookCheckAnchors')
# The reader restores unknown anchors at the chapter start. Keep strict
# migration checks for all other subjects and leave signed content intact.
change('JSONArray prev=old.getJSONArray("blocks");', '''
        if ("pri".equals(next.optString("subject")) && "pri".equals(old.optString("subject"))
                && next.getString("chapterId").equals(old.getString("chapterId")) && !ids.isEmpty()) return;
        JSONArray prev=old.getJSONArray("blocks");''')
change('float s=Math.min(getWidth(),getHeight())/32f;', 'float s=Math.min(getWidth(),getHeight())/("settings".equals(key)?56f:32f);')
change('if(roomy())card.addView(new Mark("banner",INK),dp(104),dp(116));','card.addView(new Mark("banner",INK),dp(roomy()?88:60),dp(100));')
change('return cfg.screenWidthDp>=350 && cfg.fontScale<=1.15f;', '''TextView probe=type("Matematika",17,false,INK);
        float needed=Math.max(probe.getPaint().measureText("Matematika"),probe.getPaint().measureText("Informatika"));
        return cfg.screenWidthDp>=300 && needed*2+dp(64)<=dp(cfg.screenWidthDp);''')
change('roomy()?96:56','roomy()?96:76')
change('open?"−":"+"','open?"⌃":"⌄"')
change('base("settings");text("Správa pro rodiče",16);','''base("settings");heading("Vzhled a čtení");
        link("Velikost písma","ces",this::readingOptions);
        text("Správa pro rodiče",16);''')
change('bar.addView(action("Písmo",this::fontDialog));','')
change(s[s.index('        void fontDialog(){'):s.index('        void testDialog(){')],'')
change('header.addView(bar);readingMeter=meter(header,0);','''header.addView(bar);LinearLayout track=row();readingMeter=meter(track,0);
            track.removeView(readingMeter);track.addView(readingMeter,new LinearLayout.LayoutParams(0,dp(9),1));''')
change('header.addView(progress);root.addView(header','progress.setPadding(dp(8),0,0,0);track.addView(progress);header.addView(track);root.addView(header')
change('LinearLayout footer=new LinearLayout(MainActivity.this);rowButton','LinearLayout footer=new LinearLayout(MainActivity.this);footer.setPadding(dp(6),dp(4),dp(6),dp(4));rowButton')
change('footer.addView(test,new LinearLayout.LayoutParams(0,-1,1.25f));','LinearLayout.LayoutParams center=new LinearLayout.LayoutParams(0,-1,1.25f);center.setMargins(dp(4),0,dp(4),0);footer.addView(test,center);')
change('private java.util.ArrayList<String> uWrong;', 'private java.util.ArrayList<String[]> uWrong;')
a=s.index('uWrong.add(')
change(s[a:s.index(';',a)],'uWrong.add(new String[]{q.optString("question"),opts.optString(ix),opts.optString(correct),q.optString("explanation")})')
change(s[s.index('    private void reviewErrors()'):s.index('    private void uQuestion()')],include('Layout'))
change('String caption="Školní parťák";','''String caption="Školní parťák";
        if(route==null&&inQuiz&&uActive!=null&&uSubject!=null){
            JSONObject lesson=quizChapter==null?null:bookChapter(uSubject,quizChapter);
            caption=lesson==null?uTitle(uSubject):lesson.optString("title");
        }''')
change('text(q.optString("explanation"),17);\n        Button next','''TextView why=type(q.optString("explanation"),17,false,INK);
        why.setPadding(dp(10),dp(10),dp(10),dp(10));why.setBackground(surface(SAND,LINE));block(panel,why);
        Button next''')
change('frame.addView(next,new LinearLayout.LayoutParams(-1,-2));','block(frame,next);((LinearLayout.LayoutParams)next.getLayoutParams()).setMargins(dp(12),dp(4),dp(12),dp(8));')
change('button("Opakovat otázky s chybou",()->uStart(uSubject,null,2))','link("Procvičit všechny dosavadní chyby","practice",()->uStart(uSubject,null,2))')
build.write_text(s)
