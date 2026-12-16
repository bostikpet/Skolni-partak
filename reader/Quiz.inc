    private interface SheetChoice { void accept(int index); }
    private final java.util.Map<Integer,android.view.View> choices=new java.util.LinkedHashMap<>();
    private String quizChapter;
    private int quizDifficulty;
    private android.widget.ProgressBar meter(LinearLayout parent,int percent){
        android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        bar.setProgressTintList(android.content.res.ColorStateList.valueOf(RUST));
        bar.setProgress(percent);
        parent.addView(bar,new LinearLayout.LayoutParams(-1,dp(9)));
        return bar;
    }
    private void quizChoice(int index, String title){
        button(title,()->uAnswer(index));
        Button b=(Button)panel.getChildAt(panel.getChildCount()-1);
        b.setGravity(19);
        b.setCompoundDrawablePadding(dp(12));
        b.setCompoundDrawablesWithIntrinsicBounds(badge(String.valueOf((char)('A'+choices.size())),INK),null,null,null);
        choices.put(index,b);
    }
    private android.graphics.drawable.Drawable badge(String mark,int color){
        android.graphics.Bitmap bitmap=android.graphics.Bitmap.createBitmap(dp(30),dp(30),android.graphics.Bitmap.Config.ARGB_8888);
        android.graphics.Canvas c=new android.graphics.Canvas(bitmap);
        android.graphics.Paint p=new android.graphics.Paint(1);
        p.setColor(SAND);c.drawCircle(dp(15),dp(15),dp(15),p);
        p.setColor(color);p.setTextSize(dp(16));p.setTextAlign(android.graphics.Paint.Align.CENTER);
        c.drawText(mark,dp(15),dp(21),p);
        return new android.graphics.drawable.BitmapDrawable(getResources(),bitmap);
    }
    private void reveal(JSONObject q,int selected,int correct){
        boolean ok=selected==correct;
        panel.removeViewAt(panel.getChildCount()-1); // discard link, Back remains available
        for(java.util.Map.Entry<Integer,android.view.View> entry:choices.entrySet()){
            android.view.View v=entry.getValue();
            v.setOnClickListener(null);v.setClickable(false);
            int i=entry.getKey();
            if(i!=correct&&i!=selected)continue;
            boolean right=i==correct;
            int color=right?0xff276326:0xff9b2518;
            String mark=right?"✓":"✕";
            v.setBackground(surface(right?0xffe6f2de:0xffffe1da,color));
            if(v instanceof Button){
                Button b=(Button)v;
                b.setCompoundDrawablesWithIntrinsicBounds(b.getCompoundDrawables()[0],null,badge(mark,color),null);
            }else{
                TextView tag=new TextView(this);
                tag.setText(mark+" "+v.getContentDescription());tag.setTextColor(color);
                panel.addView(tag,panel.indexOfChild(v)+1);
            }
        }
        text(ok?"Správně!":"Správná odpověď: "+q.optJSONArray("options").optString(correct),19);
        TextView status=(TextView)panel.getChildAt(panel.getChildCount()-1);
        status.setTextColor(ok?0xff276326:RUST);status.setTypeface(null,1);
        if("image_choice".equals(sQuestionType(q)))atlasFeedback(q,correct);
        text(q.optString("explanation"),17);
        Button next=new Button(this);
        next.setText(uIndex+1==uActive.size()?"Zobrazit výsledek":"Další otázka →");
        next.setAllCaps(false);next.setTextColor(Color.WHITE);next.setBackground(surface(RUST,RUST));
        next.setOnClickListener(v->{if(v.isAttachedToWindow()&&!busy()){v.setEnabled(false);uAdvance();}});
        LinearLayout frame=(LinearLayout)ordinary.getParent();
        frame.addView(next,new LinearLayout.LayoutParams(-1,-2));
        ordinary.post(()->status.requestRectangleOnScreen(new android.graphics.Rect(0,0,status.getWidth(),status.getHeight()+dp(64)),true));
    }
    private void scoreDial(){
        final int pct=Math.round(100f*uScore/uActive.size());
        TextView dial=new TextView(this){
            protected void onDraw(android.graphics.Canvas c){
                android.graphics.Paint p=new android.graphics.Paint(1);
                p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeWidth(dp(9));
                float x=getWidth()/2f,y=getHeight()/2f,r=Math.min(x,y)-dp(8);
                p.setColor(LINE);c.drawCircle(x,y,r,p);p.setColor(RUST);
                c.drawArc(x-r,y-r,x+r,y+r,-90,pct*3.6f,false,p);
                super.onDraw(c);
            }
        };
        dial.setGravity(17);dial.setText(pct+" %");dial.setTextSize(25);dial.setTextColor(INK);
        panel.addView(dial,new LinearLayout.LayoutParams(-1,dp(128)));
    }
    private void reviewErrors(){
        if(uWrong.isEmpty())return;
        LinearLayout errors=new LinearLayout(this);errors.setOrientation(1);errors.setVisibility(8);
        button("Projít chyby ("+uWrong.size()+")",()->errors.setVisibility(errors.getVisibility()==0?8:0));
        for(String error:uWrong){
            TextView t=new TextView(this);t.setText(error);t.setTextSize(17);t.setTextColor(INK);
            t.setPadding(dp(10),dp(12),dp(10),dp(12));t.setBackground(surface(SAND,LINE));block(errors,t);
        }
        panel.addView(errors);
    }
