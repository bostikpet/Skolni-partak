"""Final-stage routing of independent assignments from the weekly PDF."""
def integrate(main):
    start=main.index('    private void followWeek(')
    stop=main.index('    private void goDictFromWeek(',start)
    main=main[:start]+'''    private static final class WeekDestination {
        final String key,label;
        final Runnable open;
        WeekDestination(String key,String label,Runnable open){this.key=key;this.label=label;this.open=open;}
    }
    private java.util.List<WeekDestination> weekDestinations(android.app.Dialog dialog,WeekPosition origin,WeekLinks original,String part){
        java.util.List<WeekDestination> out=new java.util.ArrayList<>();
        WeekLinks link=new WeekLinks(original.subject,WeekLinks.clean(part),part,original.box);
        JSONObject pack=uPack(link.subject);
        if("ces".equals(link.subject)&&grade().legacy()&&Diktaty.available(pack)){
            String area=Diktaty.planArea(link.text);
            if(!area.isEmpty()){
                out.add(new WeekDestination("dict:"+area,"Diktáty",()->goDictFromWeek(dialog,origin,area)));
                JSONObject noun=Diktaty.nounTopic(link.text)?Diktaty.chapter(pack,"podstatna"):null;
                if(noun!=null)out.add(new WeekDestination(noun.optString("id"),noun.optString("title"),()->goFromWeek(dialog,origin,link.subject,noun)));
                return out;
            }
        }
        // An explicitly requested textbook vocabulary list is not the generic
        // grammar/vocabulary chapter. Until the matching list is present,
        // report it as unresolved rather than pretending it is the requested set.
        boolean missingVocabulary="ang".equals(link.subject)&&grade().legacy()&&VocabularyScope.resolve(part,
                java.util.Collections.emptySet(),java.util.Collections.emptyMap()).status==VocabularyScope.Status.UNAVAILABLE;
        for(JSONObject chapter:TextbookPages.resolve(link,pack,grade())){
            // Preserve a separately recognized grammar topic even if PDF selection
            // removed the semicolon. Never substitute broad vocabulary for a list.
            if(missingVocabulary&&("vocabulary".equals(chapter.optString("id"))||"town".equals(chapter.optString("id"))))continue;
            out.add(new WeekDestination(chapter.optString("id"),chapter.optString("title"),
                    ()->goFromWeek(dialog,origin,link.subject,chapter)));
        }
        return out;
    }
    private void followWeek(android.app.Dialog dialog,WeekPosition origin,WeekLinks link){
        if(!dialog.isShowing()||busy())return;
        PlanTopics.Result<WeekDestination> result=PlanTopics.collect(link.raw,
                part->weekDestinations(dialog,origin,link,part),destination->destination.key);
        if(result.targets.isEmpty()){
            goFromWeek(dialog,origin,link.subject,null);return;
        }
        if(!result.unresolved.isEmpty()){
            android.widget.Toast.makeText(this,"Část zadání nemá přesný odkaz: "+android.text.TextUtils.join("; ",result.unresolved),
                    android.widget.Toast.LENGTH_LONG).show();
        }
        if(result.targets.size()==1){result.targets.get(0).open.run();return;}
        String[] titles=new String[result.targets.size()];
        for(int i=0;i<titles.length;i++)titles[i]=result.targets.get(i).label;
        new android.app.AlertDialog.Builder(this).setTitle("Vyber učivo")
                .setItems(titles,(d,i)->{if(dialog.isShowing()&&!busy())result.targets.get(i).open.run();})
                .setNegativeButton("Zpět",null).show();
    }
'''+main[stop:]
    return main
