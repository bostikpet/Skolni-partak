        android.widget.ProgressBar readingMeter;
        void sheet(String title,String[] names,int active,SheetChoice select){
            android.app.Dialog d=new android.app.Dialog(MainActivity.this);
            d.requestWindowFeature(1);
            LinearLayout content=new LinearLayout(MainActivity.this);
            content.setOrientation(1);content.setPadding(dp(16),dp(10),dp(16),dp(16));
            content.setBackground(surface(PAPER,LINE));
            LinearLayout top=new LinearLayout(MainActivity.this);
            top.addView(label(title,21,true),new LinearLayout.LayoutParams(0,-2,1));
            Button close=action("×",d::dismiss);close.setContentDescription("Zavřít");
            top.addView(close,new LinearLayout.LayoutParams(dp(48),dp(48)));
            content.addView(top);
            top.setOnTouchListener(new android.view.View.OnTouchListener(){
                float down;
                public boolean onTouch(android.view.View v,android.view.MotionEvent e){
                    if(e.getAction()==0)down=e.getRawY();
                    if(e.getAction()==1&&e.getRawY()-down>dp(55))d.dismiss();
                    return true;
                }
            });
            ScrollView list=new ScrollView(MainActivity.this);
            LinearLayout rows=new LinearLayout(MainActivity.this);rows.setOrientation(1);
            list.addView(rows);content.addView(list,new LinearLayout.LayoutParams(-1,-2,1));
            for(int j=0;j<names.length;j++){
                final int n=j;
                Button b=action(names[n],()->{d.dismiss();select.accept(n);});
                b.setGravity(19);
                if(title.equals("Obsah kapitoly")){
                    b.setCompoundDrawablePadding(dp(10));
                    b.setCompoundDrawablesWithIntrinsicBounds(badge(""+(n+1),RUST),null,null,null);
                }else if(title.equals("Velikost písma"))b.setTextSize(17+2*n);
                else b.setCompoundDrawablesWithIntrinsicBounds(badge(n==0?"◎":"✎",RUST),null,null,null);
                if(j==active)b.setBackground(surface(PEACH,RUST));
                block(rows,b);
            }
            if(title.equals("Obsah kapitoly"))content.addView(action("Obsah předmětu",()->{d.dismiss();exit();}));
            if(title.equals("Velikost písma"))content.addView(label("Náhled textu • "+chapter.optString("title"),font,false));
            d.setContentView(content);d.setCanceledOnTouchOutside(true);
            android.view.Window w=d.getWindow();
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0));
            w.setGravity(80);w.setLayout(-1,-2);
            d.show();
            if(active>=0)list.post(()->list.scrollTo(0,Math.max(0,rows.getChildAt(active).getTop()-list.getHeight()/3)));
        }
        void toc(){
            int current=0;
            for(int n=0;n<headingIndices.size();n++)
                if(anchors.get(headingIndices.get(n)).getTop()<=scroll.getScrollY()+dp(12))current=n;
            sheet("Obsah kapitoly",headings.toArray(new String[0]),headings.isEmpty()?-1:current,n->{
                int i=headingIndices.get(n);logicalAnchor=ids.get(i)+"|0.000";
                layingOut=true;restore();layingOut=false;refresh();save(true);
            });
        }
        void fontDialog(){
            sheet("Velikost písma",new String[]{"Menší","Střední","Větší"},(font-17)/2,n->{
                save(true);getPreferences(0).edit().putInt("book.font",17+2*n).commit();bookOpen(subject,chapter);
            });
        }
        void testDialog(){
            sheet("Procvičit učivo",new String[]{"Procvičování • 8 otázek","Zkušební písemka • 10 otázek"},-1,n->start(n));
        }
