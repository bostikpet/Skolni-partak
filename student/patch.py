"""Transform the generated, verified 0.8.7.1 source before signing."""
from pathlib import Path
build=Path("build-v086.sh")
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old[:100])
    s=s.replace(old,new)
def whole(prefix,new):
    change(next(line for line in s.splitlines() if line.strip().startswith(prefix)),new)

change('android:versionName="0.8.7.1"','android:versionName="0.8.7.2"')
change('91000 + GITHUB_RUN_NUMBER','92000 + GITHUB_RUN_NUMBER')
change('bookMinVersion("0.8.7.1")','bookMinVersion("0.8.7.2")')
change('case "home": home(); return;', '''case "home": home(); return;
            case "settings": settingsPage(); return;
            case "results": resultsPage(); return;
            case "extras": extras(); return;''')
change('trail.addAll(b.getStringArrayList','expanded=b.getString("student.expanded","");trail.addAll(b.getStringArrayList')
change('b.putStringArrayList("nav.routes"', 'b.putString("student.expanded",expanded);b.putStringArrayList("nav.routes"')
change('frame.setBackgroundColor(Color.rgb(242,249,245));','frame.setBackgroundColor(PAPER);')
change('''        if (!root) {
            TextView title=new TextView(this);
            title.setText("Školní parťák • "+version());
            title.setTextSize(18);
            title.setTextColor(Color.rgb(23,54,43));
            frame.addView(titleBar(title));
        }''','''        String caption="Školní parťák";
        if("subjects".equals(route))caption="6. třída";
        if("settings".equals(route))caption="Nastavení";
        if("results".equals(route))caption="Výsledky";
        if("extras".equals(route))caption="Další procvičování";
        if(route!=null && route.startsWith("subject:"))caption=uTitle(route.substring(8));
        frame.addView(studentHeader(caption,root));''')
change('panel.setPadding(dp(20),dp(root?24:4),dp(20),dp(24));','panel.setPadding(dp(14),dp(6),dp(14),dp(18));')
change('setContentView(frame);','footer(frame,route);setContentView(frame);')
change('if (root) text("Školní parťák • "+version(),24);','')
whole('void home(){', Path(__file__).with_name('Student.java.inc').read_text())
s=s[:s.index('    void subjectsHome(){\n        base("subjects");\n        text(')]+s[s.index('    private static final int PICK_U='):]
change('base("subject:"+id);text(title+" • 6. ročník",24);bookContinue(id);','base("subject:"+id);')
whole('text(p.optString("title")+" • v"', '''            if(!expanded.startsWith(id+"/"))expanded="";
            chapters(id,p.optJSONArray("chapters"));
            text(p.optString("title")+" • v"+p.optInt("version")+" • "+uQuestions(p,null).size()+" otázek",16);''')
whole('JSONArray cs=p.optJSONArray("chapters");for(int k=0;k<cs.length();k++){final JSONObject c=', '')
whole('button("Zkušební písemka • 10 otázek",()->uStart(id,null,1));button("Statistiky','')
change('button("Importovat učivo ze souboru",()->uPick(id));button("Zpět na předměty",()->subjectsHome());','button("Zpět na předměty",()->subjectsHome());')
change('if(bookOpen(id,c))return;base("chapter:', '''getPreferences(0).edit().putString(RECENT,id+"/"+c.optString("id")).apply();
        if(bookOpen(id,c))return;base("chapter:''')
change('bookValidate(k,h,get);incoming.put','''bookValidate(k,h,get);
                if(data.has("coverMediaId"))bookRequire(chooseCover(data)!=null,"Neplatná titulní fotografie kapitoly");
                incoming.put''')
change('private void bRefresh(){recoveryBlocked=false;', 'private void bRefresh(){expanded="";recoveryBlocked=false;')
change('private void uInstall(String id,JSONObject p){','private void uInstall(String id,JSONObject p){expanded="";')
change('uNotice="Učivo uloženo. Funguje offline.";','uNotice="Učivo uloženo. Funguje offline. • "+uQuestions(p,null).size()+" otázek";')
change('text("Statistiky • "+uTitle(id),24);','''text("Statistiky • "+uTitle(id),24);
        link("Přehled znalostí","results",()->mHome(id));''')
change('button("Historie odpovědí",()->sHistory(id));','''button("Historie odpovědí",()->sHistory(id));
            if(!uErrors(id).isEmpty())button("Procvičit chyby",()->uStart(id,null,2));''')
change('void text(String v,int size){TextView t=new TextView(this);','void text(String v,int size){TextView t=new TextView(this);if(size>=20)t.setTypeface(android.graphics.Typeface.SERIF,1);')
change('b.setText(v);b.setAllCaps(false);','''b.setText(v);b.setAllCaps(false);b.setBackground(surface(0xfffffaf3,LINE));b.setTextColor(INK);
        b.setMinHeight(dp(48));b.setPadding(dp(8),dp(10),dp(8),dp(10));''')
change('panel.addView(b);}', 'block(panel,b);}')
s=s.replace('Color.rgb(23,54,43)','INK')
build.write_text(s)
