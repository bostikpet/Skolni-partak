"""Vocabulary group views and shared quiz sessions, layered after plan routing."""
def integrate(main):
    def edit(old,new):
        nonlocal main
        if main.count(old)!=1:
            raise ValueError(("0.9.5 vocabulary anchor",old,main.count(old)))
        main=main.replace(old,new)
    edit('private java.util.Set<String> dictSelected=null;',
    '''private java.util.Set<String> dictSelected=null;
    private java.util.Set<String> vocabSelected=null;
    private void vocabHome(){
        JSONObject pack=uPack("ang");
        base("vocabulary:ang");heading("Slovíčka podle učebnice");
        if(!VocabularyData.available(pack)){text("Seznamy slovíček zatím nejsou v učivu.",16);return;}
        for(String group:VocabularyData.groups(pack))link(VocabularyData.label(pack,group),"ang",()->vocabGroup(group));
    }
    private void vocabGroup(String group){
        JSONObject pack=uPack("ang"),data=VocabularyData.group(pack,group);
        base("vocabulary:"+group);
        if(data==null){text("Tento seznam zatím není k dispozici.",16);return;}
        heading(VocabularyData.label(pack,group));
        java.util.Set<String> groups=java.util.Collections.singleton(group);
        if(!data.optBoolean("exact"))text("Připravená část slovní zásoby. Seznam nemusí být úplný.",16);
        button("Procvičovat",()->vocabStart(groups,0));
        button("Písemka",()->vocabStart(groups,1));
        for(String id:VocabularyData.members(pack,groups)){
            JSONObject e=VocabularyData.entry(pack,id);
            if(e!=null)text(e.optString("english")+" – "+e.optString("czech"),17);
        }
    }
    private void vocabChoose(java.util.Set<String> groups){
        if(groups.isEmpty()){vocabHome();return;}
        if(groups.size()==1){vocabGroup(groups.iterator().next());return;}
        String[] ids=groups.toArray(new String[0]),labels=new String[ids.length];
        for(int i=0;i<ids.length;i++)labels[i]=VocabularyData.label(uPack("ang"),ids[i]);
        new android.app.AlertDialog.Builder(this).setTitle("Vyber slovíčka")
            .setItems(labels,(d,i)->vocabGroup(ids[i])).setNeutralButton("Procvičit všechny",(d,i)->vocabStart(groups,0))
            .setNegativeButton("Zpět",null).show();
    }
    private void vocabStart(java.util.Set<String> groups,int mode){
        if(VocabularyData.pool(uPack("ang"),groups).isEmpty()){
            android.widget.Toast.makeText(this,"Pro tento výběr nejsou otázky.",0).show();return;
        }
        uStartPool("ang",VocabularyData.CHAPTER,mode,D_AUTO,null,new java.util.LinkedHashSet<>(groups));
    }
    private void goVocabFromWeek(android.app.Dialog dialog,WeekPosition origin,java.util.Set<String> groups){
        if(!dialog.isShowing())return;
        dialog.dismiss();enter("weekpdf");weekReturn=origin;
        if(groups.size()==1)vocabGroup(groups.iterator().next());
        else {vocabHome();if(!groups.isEmpty())vocabChoose(groups);}
    }''')
    edit('if(Diktaty.isChapter(id,cid)&&Diktaty.available(uPack(id))){diktatyHome();return;}',
         'if("ang".equals(id)&&VocabularyData.CHAPTER.equals(cid)&&VocabularyData.available(uPack(id))){vocabHome();return;}\n        if(Diktaty.isChapter(id,cid)&&Diktaty.available(uPack(id))){diktatyHome();return;}')
    edit('private void uStartPool(String id,String cid,int mode,int choice,java.util.Set<String> groups){\n        dictSelected=groups;',
    '''private void uStartPool(String id,String cid,int mode,int choice,java.util.Set<String> groups){
        uStartPool(id,cid,mode,choice,groups,null);
    }
    private void uStartPool(String id,String cid,int mode,int choice,java.util.Set<String> groups,java.util.Set<String> vocabulary){
        dictSelected=groups;vocabSelected=vocabulary;''')
    edit('java.util.ArrayList<JSONObject> a=groups!=null?Diktaty.pool(uPack(id),groups):(mode==2?uErrors(id):uQuestions(uPack(id),cid));',
         'java.util.ArrayList<JSONObject> a=vocabulary!=null?VocabularyData.pool(uPack(id),vocabulary):groups!=null?Diktaty.pool(uPack(id),groups):(mode==2?uErrors(id):uQuestions(uPack(id),cid));\n        if(vocabulary==null&&mode!=2&&cid==null&&VocabularyData.available(uPack(id)))a.removeAll(uQuestions(uPack(id),VocabularyData.CHAPTER));')
    edit('()->{if(dictSelected!=null)dictStart(dictSelected);else uStart(uSubject,quizChapter,uMode,quizDifficulty);}',
         '()->{if(vocabSelected!=null)vocabStart(vocabSelected,uMode);else if(dictSelected!=null)dictStart(dictSelected);else uStart(uSubject,quizChapter,uMode,quizDifficulty);}')
    edit('private void uChapter(String id,JSONObject c){',
         'private void uChapter(String id,JSONObject c){if(c!=null&&"ang".equals(id)&&VocabularyData.CHAPTER.equals(c.optString("id"))&&VocabularyData.available(uPack(id))){vocabHome();return;}')
    edit('String cid=ch.optString("id"),key=id+"/"+cid;',
         'String cid=ch.optString("id"),key=id+"/"+cid;\n            if("ang".equals(id)&&VocabularyData.CHAPTER.equals(cid)&&VocabularyData.available(uPack(id))){link("Slovíčka podle učebnice","ang",this::vocabHome);continue;}')
    edit('block(buttons,actionLabel("Procvičovat",false,()->uStart(id,cid,0)));',
         'block(buttons,actionLabel("Procvičovat",false,()->uStart(id,cid,0)));\n                if("ang".equals(id)&&VocabularyData.available(uPack(id))){java.util.Set<String> views=VocabularyData.chapterGroups(uPack(id),cid);if(!views.isEmpty())block(buttons,actionLabel("Slovíčka",false,()->vocabChoose(views)));}')
    edit('case "diktaty": diktatyHome(); return;',
         'case "diktaty": diktatyHome(); return;\n            case "vocabulary": if("ang".equals(id))vocabHome();else vocabGroup(id);return;')
    edit('if(route!=null&&route.startsWith("diktaty:"))caption="Diktáty";',
         'if(route!=null&&route.startsWith("diktaty:"))caption="Diktáty";\n        if(route!=null&&route.startsWith("vocabulary:"))caption="Slovíčka";')
    edit('boolean missingVocabulary="ang".equals(link.subject)&&grade().legacy()&&VocabularyScope.resolve(part,\n                java.util.Collections.emptySet(),java.util.Collections.emptyMap()).status==VocabularyScope.Status.UNAVAILABLE;',
    '''VocabularyScope.Result vocab=VocabularyData.resolve(pack,part);
        boolean vocabReference="ang".equals(link.subject)&&grade().legacy()&&vocab.status!=VocabularyScope.Status.NOT_VOCABULARY;
        if(vocabReference&&VocabularyData.available(pack)&&(vocab.status==VocabularyScope.Status.EXACT||vocab.status==VocabularyScope.Status.PARTIAL)){
            String title="Slovíčka "+android.text.TextUtils.join(", ",vocab.groups)+(vocab.status==VocabularyScope.Status.PARTIAL?" • neúplný seznam":"");
            out.add(new WeekDestination("vocab:"+vocab.groups,title,()->goVocabFromWeek(dialog,origin,vocab.groups)));
        }else if(vocabReference&&VocabularyData.available(pack)&&vocab.status==VocabularyScope.Status.CHOOSE){
            out.add(new WeekDestination("vocab:choose","Slovíčka – vybrat seznam",()->goVocabFromWeek(dialog,origin,java.util.Collections.emptySet())));
        }
        boolean missingVocabulary=vocabReference&&(VocabularyData.available(pack)||vocab.status==VocabularyScope.Status.UNAVAILABLE);''')
    edit('if(missingVocabulary&&("vocabulary".equals(chapter.optString("id"))||"town".equals(chapter.optString("id"))))continue;',
         'if(missingVocabulary&&("vocabulary".equals(chapter.optString("id"))||"town".equals(chapter.optString("id"))||VocabularyData.CHAPTER.equals(chapter.optString("id"))))continue;')
    # Typed answers use the same event, question ID and adaptive review paths.
    edit('if(dictSelected!=null)Diktaty.order(order,opts);else java.util.Collections.shuffle(order);for(final int ix:order)quizChoice(ix,opts.optString(ix));',
    '''if(VocabularyData.typed(q)){
            EditText input=new EditText(this);input.setSingleLine(true);input.setHint("Napiš anglicky");
            input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
            input.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(600)});
            panel.addView(input);button("Zkontrolovat",()->{String value=input.getText().toString();if(!value.trim().isEmpty())uAnswerValue(-1,value);});
        }else{if(dictSelected!=null)Diktaty.order(order,opts);else java.util.Collections.shuffle(order);for(final int ix:order)quizChoice(ix,opts.optString(ix));}''')
    edit('private void uAnswer(int ix){if(!sAwaiting)return;',
         'private void uAnswer(int ix){uAnswerValue(ix,null);}\n    private void uAnswerValue(int ix,String typed){if(!sAwaiting)return;')
    edit('boolean ok=ix==correct;String id=q.optString("id");sRecord(q,ix,ok);',
         'if(typed!=null)ix=VocabularyData.typedIndex(q,typed);boolean ok=ix==correct;String id=q.optString("id");sRecord(q,typed==null?ix:-1,ok);\n        if(typed!=null)try{sSession.getJSONObject(sSession.length()-1).put("typed",typed);}catch(Exception e){sSessionValid=false;}')
    edit('q.getJSONArray("options").optString(e.getInt("selected"))','e.optString("typed",q.getJSONArray("options").optString(e.getInt("selected")))')
    edit('uWrong.add(new String[]{q.optString("question"),opts.optString(ix),',
         'uWrong.add(new String[]{q.optString("question"),(typed==null?opts.optString(ix):typed),')
    return main
