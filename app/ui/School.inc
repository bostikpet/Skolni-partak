    // Background validation can inspect another year without switching the UI.
    private Grade selectedGrade=Grade.SIX;
    private final ThreadLocal<Grade> workerGrade=new ThreadLocal<>();
    private Grade grade(){Grade g=workerGrade.get();return g==null?selectedGrade:g;}
    private android.content.SharedPreferences school(){return getSharedPreferences("school-v1",0);}
    private java.util.Map<String,Grade> grades()throws Exception{
        return Grade.registry(school().getString("catalogs","[]"));
    }
    private void readSelection(){
        try{
            Grade g=grades().get(school().getString("active",Grade.SIX.key));
            selectedGrade=g==null?Grade.SIX:g;
        }catch(Exception e){throw new IllegalStateException("Nelze načíst katalog ročníků",e);}
    }
    // A failed import into a previously unknown scope must never supply data
    // to the next import. Activate its private storage with the registry only.
    private final ThreadLocal<java.util.Map<String,String>> pendingSlots=new ThreadLocal<>();
    private String storage(){
        String key=grade().key;
        java.util.Map<String,String> staged=pendingSlots.get();
        if(staged!=null&&staged.containsKey(key))return staged.get(key);
        return school().getString("slot."+key,"grade."+key);
    }
    private void prepareSlot(Grade g)throws Exception{
        if(!g.legacy()&&!grades().containsKey(g.key)){
            if(pendingSlots.get()==null)pendingSlots.set(new java.util.HashMap<>());
            pendingSlots.get().put(g.key,"grade."+g.key+"."+java.util.UUID.randomUUID());
        }
    }
    private File gradeDir(){
        return grade().legacy()?getFilesDir():getDir(storage(),0);
    }
    private android.content.SharedPreferences progress(){
        return grade().legacy()?getPreferences(0):getSharedPreferences(storage(),0);
    }
    private String uTitle(String id){
        return grade().legacy()&&ATLAS_SUBJECT.equals(id)?Lessons.uTitle(id):grade().title(id);
    }
    private JSONObject uValidate(String raw)throws JSONException{
        return Lessons.uValidate(raw,grade().number,grade().subjects);
    }
    private void chooseGrade(){
        if(busy())return;
        try{
            Grade[] all=grades().values().toArray(new Grade[0]);
            String[] labels=new String[all.length];
            for(int i=0;i<all.length;i++)labels[i]=all[i].label();
            new android.app.AlertDialog.Builder(this).setTitle("Vybrat ročník")
                .setItems(labels,(d,i)->{
                    if(school().edit().putString("active",all[i].key).commit()){
                        bookLeave();finish();startActivity(new Intent(this,MainActivity.class));
                    }else text("Ročník nelze uložit.",16);
                }).setNegativeButton("Zrušit",null).show();
        }catch(Exception e){text("Katalog nelze načíst.",16);}
    }
    private String nickname(){return getPreferences(0).getString("profile.name","");}
    private void editProfile(){
        EditText name=new EditText(this);
        name.setSingleLine(true);name.setHint("Jméno nebo přezdívka");
        name.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(40)});
        name.setText(nickname());
        new android.app.AlertDialog.Builder(this).setTitle("Profil žáka").setView(name)
            .setMessage("Jen v telefonu a úplné záloze. Prázdné pole jméno odstraní.")
            .setPositiveButton("Uložit",(d,i)->{
                if(getPreferences(0).edit().putString("profile.name",name.getText().toString().trim()).commit())home();
                else text("Jméno nelze uložit.",16);
            }).setNegativeButton("Zrušit",null).show();
    }
    private void identify(android.net.Uri uri){
        if(busy())return;
        loading=true;
        new Thread(()->{
            File file=null;
            Runnable action;
            try{
                file=bReadUri(uri);
                int first;
                try(InputStream in=new FileInputStream(file)){first=in.read();}
                if(first=='P'){
                    try(java.util.zip.ZipFile z=new java.util.zip.ZipFile(file)){
                        JSONObject m=bManifest(z);
                        String format=m.getString("format");
                        if("skolni-partak-book".equals(format))action=()->bookImportUri(uri);
                        else if(B_FORMAT.equals(format)&&!"full".equals(m.getString("mode")))action=()->bReview(uri,false);
                        else throw new IOException();
                    }
                }else{
                    JSONObject m=bJson(bReadFile(file,U_LIMIT));
                    if(m.has("subject"))action=()->uImport(uri);
                    else{
                        bookRequire(grade().legacy(),"Starší kvíz patří do šesté třídy");
                        parse(m.toString());
                        action=()->load(()->{try(InputStream in=getContentResolver().openInputStream(uri)){return read(in);}});
                    }
                }
            }catch(Exception e){action=()->{bookManager();text("Soubor nelze importovat. Úplnou zálohu otevři v Zálohách.",16);};}
            finally{if(file!=null)file.delete();}
            final Runnable next=action;
            runOnUiThread(()->{loading=false;if(!isDestroyed()&&!isFinishing())next.run();});
        }).start();
    }
    private Grade packageGrade(JSONObject m)throws Exception{
        return m.has("catalog")?Grade.parse(m.getJSONObject("catalog")):Grade.SIX;
    }
    private void saveRegistry(java.util.Map<String,Grade> all,String active)throws Exception{
        JSONArray list=new JSONArray();
        for(Grade g:all.values())list.put(g.json());
        android.content.SharedPreferences.Editor transaction=school().edit();
        if(pendingSlots.get()!=null)for(java.util.Map.Entry<String,String> slot:pendingSlots.get().entrySet())
            transaction.putString("slot."+slot.getKey(),slot.getValue());
        bookRequire(transaction.putString("catalogs",list.toString()).putString("active",active).commit(),
            "Katalog se nepodařilo uložit");
    }
    private void bMake(File out,int mode)throws Exception{
        java.util.Map<String,Grade> all=grades();
        if(mode!=B_FULL||all.size()==1){bMakeOne(out,mode);return;}
        try{
            SchoolBackup.write(out,getCacheDir(),B_FORMAT,getPackageName(),selectedGrade.key,all.values(),
                (g,f)->{workerGrade.set(g);bMakeOne(f,B_FULL);});
        }finally{workerGrade.remove();}
    }
    private void verifyPart(Grade g,File part)throws Exception{
        workerGrade.set(g);
        try(java.util.zip.ZipFile z=new java.util.zip.ZipFile(part)){
            JSONObject m=bManifest(z);
            bookRequire("full".equals(m.getString("mode"))&&g.json().toString().equals(packageGrade(m).json().toString()),
                "Nesouhlasí ročník zálohy");
            bVerifyOne(part);
            requireSubjects(m,z);
        }
    }
    private String bVerify(File f)throws Exception{return checkSchool(f,false,false);}
    private String bApply(File f,boolean undo)throws Exception{return checkSchool(f,true,undo);}
    private String checkSchool(File f,boolean apply,boolean undo)throws Exception{
        try(java.util.zip.ZipFile z=new java.util.zip.ZipFile(f)){
            JSONObject m=bManifest(z);
            if(m.has("years")){
                java.util.Map<String,Grade> restored=SchoolBackup.read(z,getCacheDir(),m,B_FORMAT,getPackageName(),
                    this::verifyPart,apply?(g,part)->{workerGrade.set(g);prepareSlot(g);bApplyOne(part,undo);}:null);
                if(apply)saveRegistry(restored,m.getString("active"));
                return "Úplná záloha • počet ročníků: "+restored.size()+" • "+restored.get(m.getString("active")).label()
                    +"\nKontrolní součty všech položek souhlasí.";
            }
            Grade g=packageGrade(m);
            workerGrade.set(g);
            boolean full="full".equals(m.getString("mode"));
            java.util.Map<String,Grade> all=grades();
            if(!full)g.checkUpdate(all.get(g.key));
            bookRequire(all.containsKey(g.key)||all.size()<32,"Příliš mnoho ročníků");
            if(!apply){
                String summary=bVerifyOne(f);
                if(m.has("absent")||!full)requireSubjects(m,z);
                return g.label()+" • "+summary;
            }
            prepareSlot(g);
            String result=bApplyOne(f,undo);
            all.put(g.key,g);
            saveRegistry(all,g.key);
            return result;
        }finally{workerGrade.remove();pendingSlots.remove();}
    }
    private void requireSubjects(JSONObject m,java.util.zip.ZipFile z)throws Exception{
        if(m.has("years"))return;
        Grade g=packageGrade(m);
        workerGrade.set(g);
        try{
            JSONObject entries=m.getJSONObject("entries");
            java.util.Map<String,Object> stored="full".equals(m.getString("mode"))
                ?bPrefValues(bJson(bZipRead(z,"nastaveni.json",U_LIMIT))):java.util.Collections.emptyMap();
            SchoolBackup.checkSubjects(g,entries,m.has("absent")?m.getJSONObject("absent"):null,
                "full".equals(m.getString("mode")),stored);
        }finally{workerGrade.remove();}
    }

    // Optional bundled grade-six curriculum: only a never-used, fresh installation.
    private boolean seedBundledCurriculum(){
        try{
            android.content.pm.PackageInfo info=getPackageManager().getPackageInfo(getPackageName(),0);
            File[] files=getFilesDir().listFiles();
            if(info.firstInstallTime!=info.lastUpdateTime||files==null||files.length!=0
                    ||!getPreferences(0).getAll().isEmpty()||!school().getAll().isEmpty())return false;
            String[] assets=getAssets().list("");
            if(assets==null||!java.util.Arrays.asList(assets).contains("default-curriculum.zip"))return false;
            bRestore(null,null,true);
            return true;
        }catch(Exception e){return false;}
    }
    private File readBundledCurriculum()throws Exception{
        File f=File.createTempFile("skolni-default-",".zip",getCacheDir());
        boolean ok=false;
        try{
            try(InputStream in=getAssets().open("default-curriculum.zip");OutputStream out=new FileOutputStream(f)){
                copyLimit(in,out,(int)(B_TOTAL+4*1024*1024));
            }
            try(java.util.zip.ZipFile z=new java.util.zip.ZipFile(f)){
                JSONObject m=bManifest(z);
                Grade bundled=packageGrade(m);
                bookRequire("content".equals(m.getString("mode"))&&!m.has("years")&&bundled.legacy(),"Neplatný vestavěný obsah");
                bundled.checkUpdate(Grade.SIX);
                requireSubjects(m,z);
            }
            ok=true;return f;
        }finally{if(!ok)f.delete();}
    }
