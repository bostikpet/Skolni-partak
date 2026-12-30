    // Read-only presentation of the existing review states and history.
    private final int[] reviewColors={0xffb7bbc0,0xffe7b342,0xffcf5853,0xff319364};
    private final int[] reviewOrder={3,1,2,0};
    private final String[] reviewLabels={"Dosud neprocvičeno","Potřebuje procvičit","Zatím nejde","Zvládnuto"};
    private String reviewDescription(int[] counts){
        StringBuilder text=new StringBuilder();
        for(int i:reviewOrder){if(text.length()>0)text.append(", ");text.append(reviewLabels[i]).append(": ").append(counts[i]);}
        return text.toString();
    }
    private void reviewLegend(){
        LinearLayout legend=new LinearLayout(this);legend.setOrientation(1);
        for(int k=0;k<4;k+=2){
            LinearLayout band=row();
            for(int j=k;j<k+2;j++){
                int i=reviewOrder[j];
                LinearLayout item=row();item.setPadding(0,dp(3),dp(5),dp(3));
                android.view.View dot=new android.view.View(this);
                dot.setBackground(surface(reviewColors[i],0));item.addView(dot,dp(11),dp(11));
                TextView label=type(reviewLabels[i],13,false,INK);label.setPadding(dp(6),0,0,0);
                item.addView(label,fill());band.addView(item,fill());
            }
            legend.addView(band);
        }
        block(panel,legend);
    }
    private LinearLayout reviewBar(int[] n){
        LinearLayout bar=new LinearLayout(this);bar.setOrientation(0);
        bar.setBackground(surface(0xffded8d0,0));bar.setClipToOutline(true);
        bar.setContentDescription(reviewDescription(n));
        bar.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_YES);
        for(int i:reviewOrder)if(n[i]>0){
            android.view.View segment=new android.view.View(this);
            segment.setBackgroundColor(reviewColors[i]);
            segment.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            bar.addView(segment,new LinearLayout.LayoutParams(0,-1,n[i]));
        }
        bar.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(12)));
        return bar;
    }
    private void reviewCounts(LinearLayout into,int[] n){
        for(int i:reviewOrder){
            LinearLayout line=row();
            android.view.View dot=new android.view.View(this);
            dot.setBackground(surface(reviewColors[i],0));line.addView(dot,dp(11),dp(11));
            TextView label=type(reviewLabels[i]+": "+n[i],15,false,INK);
            label.setPadding(dp(7),dp(2),0,dp(2));line.addView(label,fill());into.addView(line);
        }
        into.addView(type("K opakování dnes: "+n[4],15,false,INK));
    }
    private LinearLayout reviewCard(String title,int[] counts,Runnable action){
        LinearLayout card=new LinearLayout(this);card.setOrientation(1);
        card.setBackground(surface(0xfffffaf3,LINE));card.setPadding(dp(12),dp(8),dp(12),dp(10));
        LinearLayout label=row();label.addView(type(title,17,false,INK),fill());
        label.addView(type("›",22,false,INK));card.addView(label);
        if(counts!=null){card.addView(reviewBar(counts));int total=counts[0]+counts[1]+counts[2]+counts[3];
            card.addView(type(total+" otázek • "+counts[3]+" zvládnuto",13,false,INK));}
        else card.addView(type("Učivo nebo výsledky nejsou dostupné",14,false,INK));
        clickable(card,action);
        return card;
    }
    private void resultsPage(){
        base("results");text(grade().label(),16);reviewLegend();
        for(int k:grade().order){
            String id=grade().subjects[k][0];int[] n=null;
            try{JSONObject p=uPack(id);if(p!=null)n=mTotals(uQuestions(p,null),sRead(id).getJSONObject("questions"),mToday());}
            catch(Exception unavailable){/* Show unavailable, never invent zero results. */}
            block(panel,reviewCard(uTitle(id),n,()->mHome(id)));
        }
        if(grade().legacy()&&!wasReset("dej"))link("Původní dějepis a výsledky","dej",this::historyHome);
    }
    private void mHome(String id){
        if(grade().title(id)==null){resultsPage();return;}
        base("review:"+id);heading(uTitle(id));reviewLegend();
        try{
            JSONObject p=uPack(id);
            if(p==null){text("Učivo tohoto předmětu zatím není připravené.",16);}
            else{
                JSONObject map=sRead(id).getJSONObject("questions");int today=mToday();
                int[] all=mTotals(uQuestions(p,null),map,today);
                heading("Celý předmět");
                LinearLayout totals=new LinearLayout(this);totals.setOrientation(1);
                totals.addView(reviewBar(all));reviewCounts(totals,all);block(panel,totals);
                heading("Kapitoly");
                JSONArray cs=p.getJSONArray("chapters");
                for(int k=0;k<cs.length();k++){
                    JSONObject c=cs.getJSONObject(k);
                    int[] n=mTotals(uQuestions(p,c.getString("id")),map,today);
                    LinearLayout box=new LinearLayout(this);box.setOrientation(1);
                    box.setBackground(surface(0xfffffaf3,LINE));box.setPadding(dp(12),dp(8),dp(12),dp(10));
                    LinearLayout label=row();label.addView(type(c.getString("title"),17,false,INK),fill());
                    TextView chevron=type("+",22,false,INK);label.addView(chevron);box.addView(label);
                    box.addView(reviewBar(n));
                    LinearLayout details=new LinearLayout(this);details.setOrientation(1);reviewCounts(details,n);
                    details.setVisibility(android.view.View.GONE);
                    clickable(label,()->{boolean show=details.getVisibility()!=android.view.View.VISIBLE;
                        details.setVisibility(show?android.view.View.VISIBLE:android.view.View.GONE);chevron.setText(show?"−":"+");
                        label.setSelected(show);});
                    box.addView(details);block(panel,box);
                }
            }
        }catch(Exception e){text("Přehled nelze načíst. Původní výsledky zůstaly zachovány.",16);}
        text("Poslední písemka: "+preference("u2.test."+id).replaceFirst("^$","zatím žádná"),15);
        text("Poslední procvičování: "+preference("u2.practice."+id).replaceFirst("^$","zatím žádné"),15);
        link("Podrobné statistiky a historie","results",()->sHome(id));
        text("Stavy odpovídají zapamatování jednotlivých otázek, nikoli školní známce nebo úplnému zvládnutí učiva.",13);
        button("Zpět na výsledky",this::navigateBack);
    }

    private void curriculumPage(String id){
        if(!id.isEmpty()&&grade().title(id)==null)id="";
        base(id.isEmpty()?"curriculum":"curriculum:"+id);
        text(grade().label(),16);
        if(id.isEmpty()){
            for(int k:grade().order){
                String subject=grade().subjects[k][0];JSONObject p=uPack(subject);
                String caption=uTitle(subject);
                if(p!=null)caption+=" • "+uQuestions(p,null).size()+" otázek • v"+p.optInt("version");
                else caption+=" • učivo není načteno";
                link(caption,subject,()->curriculumPage(subject));
            }
        }else{
            heading(uTitle(id));JSONObject p=uPack(id);
            if(p==null){text("Učivo tohoto předmětu zatím není připravené.",16);}
            else{
                String title=p.optString("title","").trim();
                if(!title.isEmpty()&&!title.equals(uTitle(id)))text(title,16);
                text("Verze: "+p.optInt("version"),16);
                text("Počet otázek: "+uQuestions(p,null).size(),16);
                JSONArray cs=p.optJSONArray("chapters");
                text("Počet kapitol: "+(cs==null?0:cs.length()),16);
                heading("Zdroje a poznámky");
                String source=p.optString("source","").trim();
                text(source.isEmpty()?"Zdroj a poznámky nejsou uvedeny.":source,16);
            }
        }
        button("Zpět",this::navigateBack);
    }
