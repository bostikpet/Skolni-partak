    // Variant F. All dimensions below are dp, type sizes are sp.
    private static final int PAPER=0xfffff7ed, INK=0xff162740, RUST=0xff993e16,
        LINE=0xffdfcebb, PEACH=0xffffe5ce, BLUE=0xffe6ecf1, SAND=0xfffaebd9;
    private static final int[] ORDER={0,1,2,3,5,4,6,7};
    private String expanded="";
    private static final String RECENT="reader.latest";
    private final java.util.concurrent.ExecutorService thumbnails=java.util.concurrent.Executors.newSingleThreadExecutor();
    @Override protected void onDestroy(){thumbnails.shutdownNow();super.onDestroy();}

    private android.graphics.drawable.GradientDrawable surface(int color,int border){
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setColor(color);bg.setCornerRadius(dp(13));
        if(border!=0)bg.setStroke(dp(1),border);
        return bg;
    }
    private TextView type(String label,int size,boolean heading,int color){
        TextView t=new TextView(this);
        t.setText(label);t.setTextColor(color);t.setTextSize(size);
        t.setTypeface(android.graphics.Typeface.create(heading?"serif":"sans-serif-medium",heading?1:0));
        t.setGravity(android.view.Gravity.CENTER_VERTICAL);
        return t;
    }
    private LinearLayout row(){
        LinearLayout l=new LinearLayout(this);
        l.setGravity(android.view.Gravity.CENTER_VERTICAL);
        return l;
    }
    private LinearLayout.LayoutParams fill(){return new LinearLayout.LayoutParams(0,-2,1);}
    private void block(LinearLayout parent,android.view.View v){
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
        lp.bottomMargin=dp(8);
        parent.addView(v,lp);
    }
    private void clickable(android.view.View v,Runnable r){
        v.setFocusable(true);
        v.setMinimumHeight(dp(48));
        v.setEnabled(!busy());
        v.setOnClickListener(w->{if(!busy() && w.isAttachedToWindow())r.run();});
        v.setForeground(new android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf(0x309c461c),null,surface(0xffffffff,0)));
    }
    private TextView actionLabel(String title,boolean primary,Runnable r){
        TextView t=type(title,16,false,primary?Color.WHITE:RUST);
        t.setPadding(dp(8),dp(8),dp(8),dp(8));t.setGravity(android.view.Gravity.CENTER);
        t.setBackground(surface(primary?RUST:PAPER,RUST));clickable(t,r);return t;
    }
    private void heading(String title){
        TextView t=type(title,22,true,INK);
        t.setPadding(0,dp(10),0,dp(9));panel.addView(t);
    }
    private void link(String label,String icon,Runnable r){
        LinearLayout l=row();l.setBackground(surface(0xfffffaf3,LINE));
        l.setPadding(dp(10),dp(9),dp(12),dp(9));
        if(icon!=null)l.addView(new Mark(icon,RUST),dp(32),dp(26));
        TextView t=type(label,16,false,INK);t.setPadding(dp(5),0,dp(6),0);
        l.addView(t,fill());l.addView(type("›",24,false,INK));
        clickable(l,r);block(panel,l);
    }

    // Original, density-independent line drawings. No font icon or network dependency.
    private final class Mark extends android.view.View {
        final String key; final int color;
        final android.graphics.Paint pen=new android.graphics.Paint(1);
        Mark(String k,int c){super(MainActivity.this);key=k;color=c;}
        void line(android.graphics.Canvas c,float... xy){
            for(int i=2;i<xy.length;i+=2)c.drawLine(xy[i-2],xy[i-1],xy[i],xy[i+1],pen);
        }
        @Override protected void onDraw(android.graphics.Canvas c){
            float s=Math.min(getWidth(),getHeight())/32f;
            c.translate((getWidth()-32*s)/2,(getHeight()-32*s)/2);c.scale(s,s);
            pen.setColor(color);pen.setStyle(android.graphics.Paint.Style.STROKE);
            pen.setStrokeCap(android.graphics.Paint.Cap.ROUND);pen.setStrokeWidth(1.7f);
            switch(key){
            case "banner":
                pen.setColor(0x40ffffff);pen.setStrokeWidth(.4f);c.drawCircle(15,14,13,pen);
                c.drawOval(9,1,21,27,pen);line(c,2,14,28,14);
                c.rotate(-8,16,16);
                for(int i=0;i<2;i++){
                    int y=16-9*i,x=2+3*i;
                    pen.setStyle(android.graphics.Paint.Style.FILL);
                    pen.setColor(i==0?0xffbc5b31:0xff405572);
                    c.drawRoundRect(x,y,x+24,y+9,2,2,pen);
                    pen.setColor(SAND);c.drawRoundRect(x+3,y+1.6f,x+24,y+7.4f,1,1,pen);
                }
                pen.setColor(0xffcb804b);c.drawRect(10,21,13,29,pen);break;
            case "mat":
                c.drawRoundRect(3,3,29,29,4,4,pen);line(c,7,10,13,10);line(c,10,7,10,13);
                line(c,19,10,25,10);line(c,7,19,13,25);line(c,13,19,7,25);
                line(c,19,20,25,20);line(c,19,24,25,24);break;
            case "ang":
                c.drawRoundRect(2,5,30,24,8,8,pen);line(c,12,24,7,29,7,24);
                for(int x=10;x<=22;x+=6)c.drawCircle(x,15,1,pen);break;
            case "dej":
                line(c,2,10,16,3,30,10,2,10);line(c,3,28,29,28);
                for(int x=7;x<30;x+=9)line(c,x,13,x,25);break;
            case "pri":
                android.graphics.Path p=new android.graphics.Path();
                p.moveTo(6,25);p.cubicTo(0,8,16,10,28,3);p.cubicTo(27,20,20,30,6,25);
                c.drawPath(p,pen);line(c,3,29,20,13);break;
            case "fyz":
                for(int i=0;i<3;i++){c.drawOval(2,10,30,22,pen);c.rotate(60,16,16);}
                c.drawCircle(16,16,1,pen);break;
            case "zem":
                c.drawCircle(16,16,13,pen);c.drawOval(10,3,22,29,pen);
                line(c,3,16,29,16);line(c,6,9,26,9);line(c,6,23,26,23);break;
            case "inf":
                c.drawRoundRect(5,5,27,23,1,1,pen);line(c,5,23,2,27,30,27,27,23);break;
            case "home":
                line(c,2,15,16,3,30,15);line(c,6,13,6,28,13,28,13,20,19,20,19,28,26,28,26,13);break;
            case "plan":
                c.drawRoundRect(3,6,29,28,3,3,pen);line(c,3,13,29,13);line(c,9,3,9,9);line(c,23,3,23,9);break;
            case "results":
                pen.setStrokeWidth(3);line(c,7,26,7,18);line(c,16,26,16,10);line(c,25,26,25,4);break;
            case "settings":
                c.drawCircle(16,16,4,pen);c.drawCircle(16,16,10,pen);pen.setStrokeWidth(4);
                for(int i=0;i<8;i++){line(c,16,5,16,3);c.rotate(45,16,16);}break;
            case "practice":
                for(int i=4;i<=13;i+=4)c.drawCircle(16,16,i,pen);line(c,16,16,29,3);break;
            default:
                line(c,16,8,10,5,2,5,2,25,10,25,16,28,22,25,30,25,30,5,22,5,16,8,16,28);
            }
        }
    }

    private LinearLayout studentHeader(String name,boolean root){
        LinearLayout bar=row();
        if(!root)bar.addView(backArrow());
        TextView title=type(name,23,true,INK);title.setPadding(dp(root?18:0),dp(9),0,dp(9));
        bar.addView(title,fill());
        if(root){
            Mark gear=new Mark("settings",INK);gear.setPadding(dp(12),dp(12),dp(12),dp(12));
            gear.setContentDescription("Nastavení");clickable(gear,this::settingsPage);
            bar.addView(gear,dp(52),dp(52));
        }
        return bar;
    }
    private void tab(LinearLayout tabs,String label,String icon,boolean selected,Runnable action){
        LinearLayout item=row();item.setOrientation(1);item.setGravity(17);
        item.setPadding(0,dp(6),0,dp(5));
        int color=selected?RUST:INK;
        item.addView(new Mark(icon,color),dp(24),dp(24));
        TextView caption=type(label,13,false,color);caption.setGravity(17);item.addView(caption);
        item.setSelected(selected);clickable(item,action);tabs.addView(item,fill());
    }
    private void footer(LinearLayout frame,String route){
        if(route==null)return;
        boolean plan=route.equals("plans")||route.startsWith("plan:");
        boolean result=route.equals("results")||route.startsWith("stats:")||route.startsWith("review:")||route.startsWith("answers:");
        if(!plan&&!result&&!route.equals("home")&&!route.equals("subjects")&&!route.startsWith("subject:")&&!route.equals("history"))return;
        LinearLayout tabs=row();tabs.setBackgroundColor(0xfffff1e0);
        tab(tabs,"Domů","home",!plan&&!result,this::home);
        tab(tabs,"Plán","plan",plan,this::planArchive);
        tab(tabs,"Výsledky","results",result,this::resultsPage);
        frame.addView(tabs);
    }
    // IDs are scoped by subject/chapter. Only referenced photos are eligible.
    private JSONObject chooseCover(JSONObject data)throws Exception{
        java.util.Map<String,JSONObject> photos=new java.util.HashMap<>();
        JSONArray media=data.getJSONArray("media");
        for(int i=0;i<media.length();i++){
            JSONObject m=media.getJSONObject(i);
            if("photo".equals(m.optString("kind")))photos.put(uId(m.get("id")),m);
        }
        String preferred=data.has("coverMediaId")?uId(data.get("coverMediaId")):null;
        JSONArray blocks=data.getJSONArray("blocks");
        for(int i=0;i<blocks.length();i++){
            JSONObject b=blocks.getJSONObject(i);
            if(!"image".equals(b.optString("type")))continue;
            String id=b.getString("mediaId");
            if(photos.containsKey(id)&&(preferred==null||preferred.equals(id)))return photos.get(id);
        }
        return null;
    }
    private void preview(LinearLayout parent,String subject,String cid,int width){
        FrameLayout slot=new FrameLayout(this);
        slot.setBackground(surface(SAND,0));slot.setClipToOutline(true);
        Mark fallback=new Mark(subject,RUST);
        fallback.setContentDescription("Symbol předmětu "+uTitle(subject));
        slot.addView(fallback,new FrameLayout.LayoutParams(dp(42),dp(42),17));
        parent.addView(slot,dp(width),dp(72));
        thumbnails.execute(()->{
            try(InputStream in=bookInput(subject,cid)){
                JSONObject m=chooseCover(bJson(bRead(in,1024*1024)));
                if(m==null)return;
                android.graphics.BitmapFactory.Options options=new android.graphics.BitmapFactory.Options();
                options.inSampleSize=1;
                int longest=Math.max(m.getInt("width"),m.getInt("height"));
                while(longest/options.inSampleSize>512)options.inSampleSize*=2;
                try(InputStream pic=bookPictureInput(subject,cid,m)){
                    android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeStream(pic,null,options);
                    if(bitmap==null)return;
                    slot.post(()->{
                        if(!slot.isAttachedToWindow())return;
                        ImageView image=new ImageView(this);
                        image.setScaleType(ImageView.ScaleType.CENTER_CROP);image.setImageBitmap(bitmap);
                        image.setContentDescription("Fotografie: "+m.optString("alt"));
                        slot.removeAllViews();slot.addView(image);
                    });
                }
            }catch(Exception ignored){/* Absent or unreadable media leave the subject symbol intact. */}
        });
    }
    private String preference(String key){
        try{return getPreferences(0).getString(key,"");}catch(ClassCastException bad){return "";}
    }
    private void resumeCard(String subject,JSONObject chapter){
        LinearLayout l=row();l.setBackground(surface(PAPER,LINE));l.setPadding(dp(9),dp(9),dp(12),dp(9));
        preview(l,subject,chapter.optString("id"),85);
        LinearLayout labels=row();labels.setOrientation(1);labels.setPadding(dp(12),0,0,0);
        labels.addView(type(chapter.optString("title"),19,true,INK));labels.addView(type(uTitle(subject),15,false,INK));
        l.addView(labels,fill());l.addView(type("→",22,false,INK));
        clickable(l,()->uChapter(subject,chapter));block(panel,l);
    }
    private void resumeReading(){
        String[] parts=preference(RECENT).split("/",-1);
        if(parts.length==2 && parts[0].matches("[a-z]{3}") && parts[1].matches("[a-z0-9_-]{1,100}")){
            JSONObject ch=bookChapter(parts[0],parts[1]);
            if(ch!=null){heading("Pokračovat ve čtení");resumeCard(parts[0],ch);return;}
        }
        boolean found=false;
        for(String[] sub:SUBJECTS){
            String cid=preference("book.last."+sub[0]);
            if(cid.isEmpty())continue;
            JSONObject ch=bookChapter(sub[0],cid);
            if(ch!=null){
                if(!found)heading("Pokračovat ve čtení");
                found=true;resumeCard(sub[0],ch);
            }
        }
    }
    void home(){
        base("home");
        LinearLayout card=row();card.setBackground(surface(INK,0));
        card.setPadding(dp(16),dp(14),dp(8),dp(14));
        LinearLayout info=row();info.setOrientation(1);
        info.addView(type("6. třída",31,true,Color.WHITE));
        info.addView(type("ZŠ Nečín",17,false,Color.WHITE));
        TextView go=type("Vybrat předmět →",15,false,INK);
        go.setPadding(dp(10),dp(7),dp(10),dp(7));go.setBackground(surface(PAPER,0));
        LinearLayout.LayoutParams gp=new LinearLayout.LayoutParams(-2,-2);gp.topMargin=dp(12);
        info.addView(go,gp);card.addView(info,fill());
        if(roomy())card.addView(new Mark("banner",INK),dp(104),dp(116));
        clickable(card,this::subjectsHome);block(panel,card);
        if(!status.isEmpty())text(status,16);
        if(busy())return;
        resumeReading();
        File[] plans=archiveRoot().listFiles(f->f.isDirectory()&&!f.getName().startsWith("pending-"));
        if(plans!=null){
            java.util.Arrays.sort(plans,(a,b)->b.getName().compareTo(a.getName()));
            for(File dir:plans)try{
                JSONObject plan=readPlan(dir);
                heading("Poslední uložený plán");
                link(plan.getString("name"),"plan",()->showPlan(dir));break;
            }catch(Exception ignored){}
        }
    }
    private boolean roomy(){
        android.content.res.Configuration cfg=getResources().getConfiguration();
        return cfg.screenWidthDp>=350 && cfg.fontScale<=1.15f;
    }
    private void settingsPage(){
        base("settings");text("Správa pro rodiče",16);
        heading("Učivo");
        link("Importovat učivo ze souboru","ces",()->uPick("pri"));
        link("Správa učebnic","ces",this::bookManager);
        link("Zálohy a přenos učiva","inf",this::bHome);
        heading("Týdenní plány");
        link("Importovat týdenní plán PDF","plan",this::pickPlan);
        link("Zadat týdenní plán ručně","plan",this::manualPlan);
        link("Archiv týdenních plánů","plan",this::planArchive);
        heading("Původní balíček učiva");
        link("Stáhnout / aktualizovat balíček",null,this::download);
        link("Importovat balíček ze souboru",null,this::pick);
        text("Internet je potřeba jen při stahování. Kvízy i výsledky zůstávají v telefonu.",14);
        text("Školní parťák • "+version(),14);
    }
    private void extras(){
        base("extras");heading("Zkušební kvíz – 5 otázek");
        text("Poslední výsledek: "+getPreferences(0).getString("score","zatím žádný"),16);
        link("Spustit původní kvíz","practice",()->start(ORIGINAL,0));
        heading("6. ročník – balíček učiva");
        if(pack==null)text("Balíček není nainstalovaný.",16);
        else{
            text(pack.title+" • verze "+pack.revision+" • "+pack.questions.length+" otázek",16);
            text("Poslední výsledek balíčku: "+getPreferences(0).getString("packScore","zatím žádný"),16);
            link("Spustit kvíz z balíčku","practice",()->start(pack.questions,pack.revision));
        }
    }
    private void resultsPage(){
        base("results");heading("Vyber předmět");
        for(int k:ORDER){
            String id=SUBJECTS[k][0];
            if(uPack(id)!=null)link(uTitle(id),id,()->sHome(id));
        }
        link("Původní dějepis a výsledky","dej",this::historyHome);
        link("Další procvičování","practice",this::extras);
    }
    void subjectsHome(){
        base("subjects");
        if(!uNotice.isEmpty()){text(uNotice,16);uNotice="";}
        int columns=roomy()?2:1;
        String[] names={"Čeština","Matematika","Angličtina","Dějepis","Přírodopis","Fyzika","Zeměpis","Informatika"};
        LinearLayout band=null;
        for(int i=0;i<ORDER.length;i++){
            if(i%columns==0){band=row();block(panel,band);}
            String[] sub=SUBJECTS[ORDER[i]];
            String id=sub[0];
            LinearLayout tile=row();
            tile.setOrientation(columns==2?1:0);tile.setGravity(17);
            tile.setBackground(surface(i%3==1?PEACH:i%3==2?BLUE:SAND,0));
            tile.setPadding(dp(6),dp(10),dp(6),dp(10));
            tile.addView(new Mark(id,i%3==2?INK:RUST),dp(42),dp(42));
            TextView t=type(names[i],17,false,INK);t.setGravity(17);if(columns==1)tile.addView(t,fill());else tile.addView(t);
            clickable(tile,()->subjectHome(id,sub[1],sub[2]));
            LinearLayout.LayoutParams lp=fill();lp.height=-1;if(i%columns==1)lp.leftMargin=dp(8);
            band.addView(tile,lp);
        }
        link("Další procvičování","practice",this::extras);
        text("8 předmětů • ZŠ Nečín",14);
    }
    private void chapters(String id,JSONArray chapters){
        bookContinue(id);
        heading("Kapitoly");
        for(int i=0;i<chapters.length();i++){
            JSONObject ch=chapters.optJSONObject(i);
            String cid=ch.optString("id"),key=id+"/"+cid;
            boolean open=expanded.equals(key);
            LinearLayout box=row();box.setOrientation(1);box.setBackground(surface(open?PEACH:PAPER,LINE));
            LinearLayout title=row();title.setPadding(dp(12),dp(5),dp(12),dp(5));
            title.addView(type(String.format(java.util.Locale.ROOT,"%02d   ",i+1),17,false,RUST));
            title.addView(type(ch.optString("title"),18,false,INK),fill());
            TextView indicator=type(open?"−":"+",22,false,INK);indicator.setPadding(dp(8),0,0,0);title.addView(indicator);
            clickable(title,()->{
                expanded=open?"":key;
                subjectHome(id,uTitle(id),"");
            });
            box.addView(title);
            if(open){
                LinearLayout actions=row();actions.setPadding(dp(9),0,dp(9),dp(3));
                preview(actions,id,cid,roomy()?96:56);
                LinearLayout buttons=row();buttons.setPadding(dp(9),0,0,0);buttons.setOrientation(1);
                block(buttons,actionLabel("Učivo",true,()->uChapter(id,ch)));
                block(buttons,actionLabel("Procvičovat",false,()->uStart(id,cid,0)));
                actions.addView(buttons,fill());box.addView(actions);
                ScrollView scroll=ordinary;
                box.post(()->{
                    if(box.isAttachedToWindow()&&box.getBottom()>scroll.getScrollY()+scroll.getHeight())
                        scroll.scrollTo(0,box.getTop());
                });
            }
            block(panel,box);
        }
        heading("Celý předmět");
        link("Chytré procvičování předmětu","practice",()->uStart(id,null,0,D_AUTO));
        link("Zkušební písemka • 10 otázek","ces",()->uStart(id,null,1));
        link("Statistiky znalostí a historie","results",()->sHome(id));
        link("Přehled znalostí","results",()->mHome(id));
    }
