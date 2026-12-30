    // The schema 2 store has a single grade. Never reuse these unqualified
    // file names for another grade without migrating the storage first.
    private String resetFlag(String id){return "reset.6."+id;}
    private boolean wasReset(String id){
        return Boolean.TRUE.equals(getPreferences(0).getAll().get(resetFlag(id)));
    }
    private void resetPicker(){
        if(busy())return;
        String[] names=new String[SUBJECTS.length];
        for(int i=0;i<names.length;i++)names[i]=SUBJECTS[i][1]+" • 6. ročník";
        new android.app.AlertDialog.Builder(this).setTitle("Vyber předmět")
            .setItems(names,(dialog,i)->{
                String id=SUBJECTS[i][0];
                new android.app.AlertDialog.Builder(this).setTitle(names[i])
                    .setMessage("Reset je nevratný. Z tohoto telefonu odstraní učivo, otázky, učebnici, verze, záložky, historii, statistiky a výsledky tohoto předmětu. Ostatní předměty, nastavení, uložené zálohy a týdenní plány zůstanou zachované. Pro návrat k výuce bude potřeba znovu importovat učivo.")
                    .setNegativeButton("Zrušit",null)
                    .setPositiveButton("Resetovat nevratně",(confirm,which)->resetStart(id,6)).show();
            }).setNegativeButton("Zrušit",null).show();
    }
    private boolean resetKey(String key,String id){
        return key.equals(sKey(id))||key.equals("u2.missed."+id)
            ||key.equals("u2.test."+id)||key.equals("u2.practice."+id)
            ||key.equals("book.last."+id)||key.startsWith("book.anchor."+id+".");
    }
    private void resetPreferences(String id)throws Exception{
        android.content.SharedPreferences prefs=getPreferences(0);
        android.content.SharedPreferences.Editor edit=prefs.edit();
        for(String key:prefs.getAll().keySet()){
            if(resetKey(key,id)
                ||("pri".equals(id)&&(resetKey(key,ATLAS_SUBJECT)||key.equals("atlas.mekkysi.v1.seen")))
                ||("dej".equals(id)&&(key.startsWith("history.missed.")||key.equals("history.lastPractice")||key.equals("history.lastTest"))))
                edit.remove(key);
        }
        if(preference(RECENT).startsWith(id+"/"))edit.remove(RECENT);
        bookRequire(edit.putBoolean(resetFlag(id),true).commit(),"Nelze uložit výsledky resetu");
    }
    private void resetApply(String id,int grade)throws Exception{
        bookRequire(grade==6&&uTitle(id)!=null&&!ATLAS_SUBJECT.equals(id),"Neznámý předmět nebo ročník");
        JSONObject catalog=bookCatalog();
        java.util.Set<String> drop=bookCatalogRefs(catalog,this::bookReadObject);
        java.util.Iterator<String> keys=catalog.keys();
        while(keys.hasNext())if(keys.next().startsWith(id+"/"))keys.remove();
        java.util.Set<String> keep=bookCatalogRefs(catalog,this::bookReadObject);
        drop.removeAll(keep);
        // Earlier imports can leave obsolete chapter objects. Only collect
        // identifiable versions of this subject, never unrelated files.
        File dir=new File(bookRoot(),"objects");
        File[] objects=dir.listFiles();
        bookRequire(!dir.exists()||objects!=null,"Knihovnu nelze přečíst");
        if(objects!=null)for(File file:objects){
            String h=file.getName();
            if(!h.matches("[a-f0-9]{64}")||keep.contains(h)||drop.contains(h)||!file.isFile())continue;
            try(FileInputStream in=new FileInputStream(file)){if(in.read()!='{')continue;}
            JSONObject old=bJson(bookReadObject(h));
            if(!id.equals(old.optString("subject"))||old.optInt("grade",6)!=grade)continue;
            drop.add(h);
            JSONArray media=old.getJSONArray("media");
            for(int i=0;i<media.length();i++){
                String hash=bookHashId(media.getJSONObject(i).getString("sha256"));
                if(!keep.contains(hash))drop.add(hash);
            }
        }
        bookCommit(catalog);
        uFile(id).delete();
        File base=uFile(id).getBaseFile();
        for(String suffix:new String[]{"",".bak",".new"})
            bookRequire(!new File(base.getPath()+suffix).exists(),"Nelze odstranit soubor učiva");
        resetPreferences(id);
        for(String h:drop){
            File f=bookObject(h);
            bookRequire(!keep.contains(h)&&(!f.exists()||f.delete()),"Nelze uvolnit objekt učebnice");
        }
    }
    private void resetStart(String id,int grade){
        if(busy()||recoveryBlocked)return;
        bookLeave();
        loading=true;bRestoring=true;base();text("Resetuji předmět…",20);
        new Thread(()->{
            String result;boolean blocked=false;
            synchronized(B_LOCK){
                File tmp=null;
                try{
                    bookRequire(!bPending().exists(),"Nejdříve dokonči obnovu");
                    tmp=File.createTempFile("reset-safety-",".zip",getFilesDir());
                    bPrefValues(bPrefs());bMake(tmp,B_FULL);bVerify(tmp);bSync(tmp);
                    bookRequire(tmp.renameTo(bPending()),"Nelze zajistit návrat dat");tmp=null;
                    resetApply(id,grade);
                    bookRequire(bPending().delete(),"Nelze uzavřít reset");
                    result="Předmět byl resetován. "+uTitle(id)+" • 6. ročník";
                }catch(Exception e){
                    result="Reset se nezdařil. "+e.getMessage();
                    try{bRollback();}catch(Exception failure){blocked=true;result+=" "+failure.getMessage();}
                }finally{if(tmp!=null)tmp.delete();bRestoring=false;}
            }
            final String message=result;final boolean unsafe=blocked;
            runOnUiThread(()->{
                if(isFinishing()||isDestroyed())return;
                loading=false;
                if(unsafe){bRecoveryError(message);return;}
                bRefresh();atlasData=null;
                if(id.equals(uSubject)||("pri".equals(id)&&ATLAS_SUBJECT.equals(uSubject))){
                    uActive=null;uWrong=null;uPending=null;uSubject=null;sSession=new JSONArray();
                }
                trimTrail(0);bResult(message);
            });
        }).start();
    }
