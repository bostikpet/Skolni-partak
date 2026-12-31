"""Checked final-stage integration of the independent spelling practice screen."""
def integrate(main):
    def edit(old,new):
        nonlocal main
        if main.count(old)!=1:
            raise ValueError(("0.9.4 anchor", old, main.count(old)))
        main=main.replace(old,new)

    edit('private void uStart(String id,String cid,int mode,int choice){',
    '''private java.util.Set<String> dictSelected=null;
    private void diktatyHome(){
        diktatyMenu("");
    }
    private void diktatyMenu(String area){
        if(!Diktaty.available(uPack("ces")))return;
        base("diktaty:ces");
        heading("Diktáty");
        button("Vyjmenovaná slova",this::dictLetters);
        button("S / Z",this::dictSz);
        button("Mě / mně",this::dictMemne);
        if("letters".equals(area))dictLetters();
        else if("sz".equals(area))dictSz();
        else if("memne".equals(area))dictMemne();
    }
    private void dictLetters(){
        String[] labels={"Po B","Po L","Po M","Po P","Po S","Po V","Po Z"};
        boolean[] chosen={false,false,false,false,false,false,false};
        android.app.AlertDialog d=new android.app.AlertDialog.Builder(this)
            .setTitle("Vyjmenovaná slova")
            .setMultiChoiceItems(labels,chosen,(dialog,i,checked)->chosen[i]=checked)
            .setNeutralButton("Všechna",(dialog,i)->dictStart(Diktaty.groups(Diktaty.LETTERS)))
            .setPositiveButton("Procvičovat",null).setNegativeButton("Zpět",null).create();
        d.setOnShowListener(v->d.getButton(-1).setOnClickListener(w->{
            java.util.Set<String> selected=new java.util.LinkedHashSet<>();
            for(int i=0;i<chosen.length;i++)if(chosen[i])selected.add(Diktaty.LETTERS[i]);
            if(selected.isEmpty()){
                android.widget.Toast.makeText(this,"Vyber alespoň jedno písmeno.",0).show();return;
            }
            d.dismiss();dictStart(selected);
        }));
        d.show();
    }
    private void dictSz(){
        new android.app.AlertDialog.Builder(this).setTitle("S / Z")
            .setItems(new String[]{"Předpony s-, z-, vz-","Předložky s/se, z/ze","Vše"},(d,i)->
                dictStart(i==2?Diktaty.groups("sz-predpony","sz-predlozky"):Diktaty.groups(i==0?"sz-predpony":"sz-predlozky")))
            .setNegativeButton("Zpět",null).show();
    }
    private void dictMemne(){
        new android.app.AlertDialog.Builder(this).setTitle("Mě / mně")
            .setItems(new String[]{"Zájmeno já","Uvnitř slov","Vše"},(d,i)->
                dictStart(i==2?Diktaty.groups("memne-zajmeno","memne-slova"):Diktaty.groups(i==0?"memne-zajmeno":"memne-slova")))
            .setNegativeButton("Zpět",null).show();
    }
    private void dictStart(java.util.Set<String> groups){
        if(Diktaty.pool(uPack("ces"),groups).isEmpty()){
            android.widget.Toast.makeText(this,"Pro tento výběr nejsou otázky.",0).show();return;
        }
        uStartPool("ces",Diktaty.CHAPTER,0,D_AUTO,new java.util.LinkedHashSet<>(groups));
    }
    private void uStart(String id,String cid,int mode,int choice){
        if(Diktaty.isChapter(id,cid)&&Diktaty.available(uPack(id))){diktatyHome();return;}
        uStartPool(id,cid,mode,choice,null);
    }
    private void uStartPool(String id,String cid,int mode,int choice,java.util.Set<String> groups){
        dictSelected=groups;''')
    edit('java.util.ArrayList<JSONObject> a=mode==2?uErrors(id):uQuestions(uPack(id),cid);',
         'java.util.ArrayList<JSONObject> a=groups!=null?Diktaty.pool(uPack(id),groups):(mode==2?uErrors(id):uQuestions(uPack(id),cid));\n'
         '        if(groups==null&&mode!=2&&cid==null&&Diktaty.available(uPack(id)))a.removeAll(uQuestions(uPack(id),Diktaty.CHAPTER));')
    edit('int cap=mode==0?8:mode==1?10:a.size();','int cap=groups!=null?Diktaty.SESSION_SIZE:mode==0?8:mode==1?10:a.size();')
    edit('java.util.Collections.shuffle(order);for(final int ix:order)quizChoice(ix,opts.optString(ix));',
         'if(dictSelected!=null)Diktaty.order(order,opts);else java.util.Collections.shuffle(order);for(final int ix:order)quizChoice(ix,opts.optString(ix));')
    edit('()->uStart(uSubject,quizChapter,uMode,quizDifficulty)',
         '()->{if(dictSelected!=null)dictStart(dictSelected);else uStart(uSubject,quizChapter,uMode,quizDifficulty);}')
    edit('private void uChapter(String id,JSONObject c){',
         'private void uChapter(String id,JSONObject c){if(c!=null&&Diktaty.isChapter(id,c.optString("id"))&&Diktaty.available(uPack(id))){diktatyHome();return;}')
    edit('String cid=ch.optString("id"),key=id+"/"+cid;',
         'String cid=ch.optString("id"),key=id+"/"+cid;\n            if(Diktaty.isChapter(id,cid)&&Diktaty.available(uPack(id))){link("Diktáty","ces",this::diktatyHome);continue;}')
    edit('case "curriculum": curriculumPage(id); return;',
         'case "curriculum": curriculumPage(id); return;\n            case "diktaty": diktatyHome(); return;')
    edit('        if(route!=null&&(route.equals("curriculum")',
         '        if(route!=null&&route.startsWith("diktaty:"))caption="Diktáty";\n        if(route!=null&&(route.equals("curriculum")')
    # A single practice entry remains in the persistent footer. Keep Back and
    # the distinct mock exam available in its existing bottom sheet.
    edit('body.addView(action("Procvičovat kapitolu • 8 otázek",()->start(0)));body.addView(action("Písemka z kapitoly • 10 otázek",()->start(1)));','')
    # Only a strong explicit match can offer two destinations. Unknown or
    # ambiguous rows continue to use the verified conservative fallback.
    edit('java.util.List<JSONObject> found=TextbookPages.resolve(link,uPack(link.subject),grade());',
    '''if("ces".equals(link.subject)&&grade().legacy()&&Diktaty.available(uPack("ces"))){
            String area=Diktaty.planArea(link.text);
            if(!area.isEmpty()){
                JSONObject noun=Diktaty.nounTopic(link.text)?Diktaty.chapter(uPack("ces"),"podstatna"):null;
                if(noun!=null){
                    new android.app.AlertDialog.Builder(this).setTitle("Vyber učivo")
                        .setItems(new String[]{"Diktáty",noun.optString("title")},(d,i)->{
                            if(i==0)goDictFromWeek(dialog,origin,area);
                            else goFromWeek(dialog,origin,"ces",noun);
                        }).show();
                }else goDictFromWeek(dialog,origin,area);
                return;
            }
        }
        java.util.List<JSONObject> found=TextbookPages.resolve(link,uPack(link.subject),grade());''')
    edit('private void goFromWeek(android.app.Dialog dialog,WeekPosition pos,String subject,JSONObject chapter){',
         '''private void goDictFromWeek(android.app.Dialog dialog,WeekPosition pos,String area){
        if(!dialog.isShowing())return;
        dialog.dismiss();enter("weekpdf");weekReturn=pos;
        diktatyMenu(area);
    }
    private void goFromWeek(android.app.Dialog dialog,WeekPosition pos,String subject,JSONObject chapter){''')
    return main
