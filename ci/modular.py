"""Bridge from the frozen 0.8.8.2 generator to editable Java modules."""
from hashlib import sha256
from pathlib import Path
import shutil
import runpy

ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    'logic': ('SmartReview', 'Quiz', 'TextbookPages', 'Diktaty', 'VocabularyScope', 'PlanTopics', 'VocabularyData', 'AssessmentLink'),
    'data': ('JsonValues', 'Grade', 'SchoolBackup', 'VideoPack', 'Lessons', 'Statistics', 'PlanSource'),
    'ui': ('Widgets', 'BookEmphasis', 'WeekPosition'),
}


def activity(source):
    # Inclusive line ranges refer only to this exact historical input.
    # Abort before removing anything if any upstream patch has changed.
    if sha256(source.encode()).hexdigest() != '707aad45ca9876e13f257bdd8b656caac7e6b87420f16a6ea1020c9e7f87cecc':
        raise ValueError('MainActivity baseline changed. Review extraction boundaries.')
    lines = source.splitlines(keepends=True)

    removed = set()

    def replace(first, last, code=''):
        span = range(first, last+1)
        if not (1 <= first <= last <= len(lines)) or removed.intersection(span):
            raise ValueError(f'Invalid or overlapping extraction {first}-{last}')
        removed.update(span)
        lines[first-1:last] = [code] + [''] * (last-first)

    lines[1] = ''.join('import static cz.skolnipartak.prototyp.' + name + '.*;\n'
                       for name in ('Quiz', 'JsonValues', 'Grade', 'SchoolBackup', 'Lessons', 'Statistics', 'PlanSource', 'Widgets'))
    # Review calendar and selection
    replace(1626, 1675)
    replace(1406, 1406)
    replace(1582, 1588)
    replace(1598, 1613)
    # Schema, subject catalog and atomic storage. Cache and notices stay in the activity.
    replace(656, 657)
    replace(1131, 1132)
    replace(1088, 1097)
    replace(1724, 1724)
    replace(1345, 1345, '    private static final int PICK_U=73;\n')
    replace(1350, 1377, '    private android.util.AtomicFile uFile(String id){return Lessons.file(getFilesDir(),id);}\n')
    replace(1380, 1380, '        try{uCache.put(id,Lessons.load(uFile(id),id));}\n')
    replace(1402, 1402, lines[1401].split('android.util.AtomicFile af=')[0] + '\n')
    lines[1402] = '        try{Lessons.save(uFile(id),p);' + lines[1402][lines[1402].index('uCache.put'):]
    lines[1403] = lines[1403].replace('if(o!=null)af.failWrite(o);', '')
    replace(1464, 1484)
    # Keep session completion guard and preference writes in the activity.
    replace(1429, 1432)
    replace(1437, 1437)
    replace(1443, 1463)
    replace(1492, 1520)
    replace(1532, 1555, '        return Statistics.merge(sRead(subject),sSession);\n    }\n')
    replace(1676, 1699)
    # PDF input, school network and reader state
    replace(677, 693)
    replace(762, 765)
    replace(898, 916)
    replace(952, 959)
    # Reusable views, independent of navigation and session state
    replace(2002, 2013)
    replace(235, 236)
    replace(42, 42, '    private final Widgets widgets=new Widgets(this);\n    int dp(int n){return widgets.dp(n);}\n')
    replace(243, 266, """    private android.graphics.drawable.GradientDrawable surface(int c,int b){return widgets.surface(c,b);}
    private TextView type(String t,int s,boolean h,int c){return widgets.type(t,s,h,c);}
    private LinearLayout row(){return widgets.row();}
    private LinearLayout.LayoutParams fill(){return widgets.fill();}
    private void block(LinearLayout p,android.view.View v){widgets.block(p,v);}
""")
    replace(2267, 2273, '    private ProgressBar meter(LinearLayout p,int n){return widgets.meter(p,n);}\n')
    replace(2282, 2290, '    private android.graphics.drawable.Drawable badge(String m,int c){return widgets.badge(m,c);}\n')
    main = ''.join(lines)
    call = 'link.find(uPack(link.subject),null)'
    if main.count(call) != 1:
        raise ValueError('Week link dispatch changed')
    shuffle = 'java.util.Collections.shuffle(out);return out;'
    hint = 'Při procvičování střídá nové a splatné otázky.'
    if main.count(shuffle) != 1 or main.count(hint) != 1:
        raise ValueError('Smart practice changed')
    main = main.replace(shuffle, 'java.util.Collections.shuffle(out);Quiz.missedFirst(out,uPending);return out;')
    main = main.replace(hint, 'Střídá nové otázky s opakováním. Ve vybrané sadě dostaneš nejdřív své chyby.')
    # Keep persistent quiz IDs. The atlas and reader share one copy of each photo.
    main = main.replace('"atlas/"+id+".webp"', '"books/media/photo_"+id.split("_")[2]+".webp"')
    main = main.replace('bRead(im,128*1024)', 'bRead(im,BOOK_OBJECT_MAX)')
    main = main.replace('android.graphics.Bitmap b=android.graphics.BitmapFactory.decodeStream(in);if(b==null)throw new IOException("atlas decode");',
        'android.graphics.BitmapFactory.Options opts=new android.graphics.BitmapFactory.Options();opts.inSampleSize=2;'
        'android.graphics.Bitmap b=android.graphics.BitmapFactory.decodeStream(in,null,opts);if(b==null)throw new IOException("atlas decode");')
    main = main.replace('Pilotní knihovna: barevné školní ilustrace, nikoli fotografie ani přesný druhový atlas.',
                        'Porovnej tvar těla, schránku a ramena.')
    main = main.replace('6 ilustrací', '6 fotografií').replace('Ilustraci nelze', 'Fotografii nelze')
    main = main.replace('text(m.getString("description"),18);',
        'text(m.getString("description"),18);text(m.optString("credit")+" • "+m.optString("license")+" • Wikimedia Commons",13);')
    main = main.replace('actions.addView(buttons,fill());box.addView(actions);',
        'if("pri/mekkysi".equals(key))block(buttons,actionLabel("Fotopoznávačka",false,this::atlasHome));'
        'actions.addView(buttons,fill());box.addView(actions);')
    main = main.replace('"pri/mekkysi".equals(key)?3:0', '"pri/mekkysi".equals(key)?4:0')
    # bookValidate already checks the target blocks and every alias. The
    # reader resolves exact ID, then alias, then the start of this chapter.
    start = main.index('    private void bookCheckAnchors(')
    end = main.index('    private int bookBundledVersion(', start)
    if main[start:end].count('JSONArray prev=old.getJSONArray("blocks");') != 1:
        raise ValueError('Unexpected bookCheckAnchors implementation')
    main = main[:start] + """
    private void bookCheckAnchors(JSONObject old,JSONObject next)throws Exception{
        if(old==null)return;
        bookRequire(old.getString("subject").equals(next.getString("subject"))
                && old.getString("chapterId").equals(next.getString("chapterId"))
                && old.optInt("grade",6)==next.optInt("grade",6)
                && next.getJSONArray("blocks").length()>0,"Nesouhlasí kapitola při migraci záložek");
        // Missing historical positions are resolved by BookScreen.restore().
    }
""" + main[end:]
    # Subject-scoped reset. Fail the build on upstream changes to storage or fallback paths.
    def patch(old, new):
        nonlocal main
        if main.count(old) != 1:
            raise ValueError('Reset integration changed: ' + old)
        main = main.replace(old, new)
    patch('    private void bookManager(){', (ROOT / 'student/Reset.inc').read_text() + '    private void bookManager(){')
    patch('        button("Importovat učebnicový balíček",', '        button("Resetovat předmět",this::resetPicker);\n        button("Importovat učebnicový balíček",')
    patch('if(id.equals("pri"))raw=U_PILOT', 'if(id.equals("pri")&&!wasReset(id))raw=U_PILOT')
    patch('!uCache.containsKey(id)&&id.equals("pri")', '!uCache.containsKey(id)&&id.equals("pri")&&!wasReset(id)')
    patch('if(!"pri".equals(a[0]))throw e;', 'if(!"pri".equals(a[0])||wasReset(a[0]))throw e;')
    patch('return "pri/mekkysi".equals(key)?4:0;', 'return "pri/mekkysi".equals(key)&&!wasReset("pri")?4:0;')
    patch('return getAssets().open("books/"+k+".json");', 'if(wasReset(subject))throw new FileNotFoundException();return getAssets().open("books/"+k+".json");')
    patch('link("Původní dějepis a výsledky",', 'if(!wasReset("dej"))link("Původní dějepis a výsledky",')
    patch('if(!undo)throw new IOException("Chybí učivo:', 'if(!undo&&!(full&&Boolean.TRUE.equals(prefs.get(resetFlag(id)))))throw new IOException("Chybí učivo:')
    patch('for(String[] subject:SUBJECTS)if(!entries.has("ucivo/"+subject[0]+".json"))throw new IOException("Chybí předmět: "+subject[1]);if(mode.equals("full"))bPrefValues(bJson(bZipRead(z,"nastaveni.json",U_LIMIT)));',
          'java.util.Map<String,Object> stored=mode.equals("full")?bPrefValues(bJson(bZipRead(z,"nastaveni.json",U_LIMIT))):java.util.Collections.emptyMap();'
          'for(String[] subject:SUBJECTS)if(!entries.has("ucivo/"+subject[0]+".json")&&!Boolean.TRUE.equals(stored.get(resetFlag(subject[0]))))throw new IOException("Chybí předmět: "+subject[1]);')
    main = runpy.run_path(str(ROOT / 'ci/school.py'))['integrate'](main.replace(call, 'TextbookPages.resolve(link,uPack(link.subject))'))
    main = runpy.run_path(str(ROOT / 'ci/plan_topics.py'))['integrate'](main)
    main = runpy.run_path(str(ROOT / 'ci/vocabulary.py'))['integrate'](main)
    main = runpy.run_path(str(ROOT / 'ci/assessment_links.py'))['integrate'](main)
    main = runpy.run_path(str(ROOT / 'ci/design.py'))['integrate'](main)
    return runpy.run_path(str(ROOT / 'ci/video.py'))['integrate'](main)


def assemble():
    runpy.run_path(str(ROOT / 'media/photos.py'))['bundle'](Path('atlas-assets'))
    # The private, optional pack never belongs in the repository or public CI.
    runpy.run_path(str(ROOT / 'ci/bundled_curriculum.py'))['stage'](Path('atlas-assets'))
    runpy.run_path(str(ROOT / 'ci/design.py'))['stage'](Path('atlas-assets'))
    path = Path('build-v086.sh')
    original = path.read_text()
    prefix, rest = original.split("cat > MainActivity.java <<'JAVA'\n")
    source, suffix = rest.split('\nJAVA\n')
    main = activity(source + '\n')
    files = []
    for folder, names in MODULES.items():
        for name in names:
            filename = name + '.java'
            shutil.copyfile(ROOT / 'app' / folder / filename, filename)
            files.append(filename)
    anchor = ' Weekly.java WeekLinks.java\n'
    if suffix.count(anchor) != 1:
        raise ValueError('Unexpected compiler invocation')
    suffix = suffix.replace(anchor, anchor.rstrip() + ' ' + ' '.join(files) + '\n')
    Path('baseline-0882.sh').write_text(original)
    prefix = prefix.replace('android:versionName="0.8.8.2"', 'android:versionName="0.9.6"')
    suffix = suffix.replace('102000 + GITHUB_RUN_NUMBER', '109500 + GITHUB_RUN_NUMBER')
    prefix = prefix.replace('android:label="Školní parťák"', 'android:label="Školní parťák" android:icon="@mipmap/partak_icon"')
    anchor = '"$BT/aapt2" link -I "$JAR" --manifest AndroidManifest.xml -A atlas-assets -o base.apk'
    assert suffix.count(anchor) == 1
    suffix = suffix.replace(anchor, '"$BT/aapt2" compile --dir design-res -o design-res.zip\n' + anchor + ' design-res.zip')
    path.write_text(prefix + "cat > MainActivity.java <<'JAVA'\n" + main + 'JAVA\n' + suffix)


if __name__ == '__main__':
    assemble()

