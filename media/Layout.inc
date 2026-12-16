    private void readingOptions(){
        android.app.Dialog dialog=new android.app.Dialog(this);
        dialog.requestWindowFeature(1);
        LinearLayout box=row();box.setOrientation(1);box.setPadding(dp(16),dp(16),dp(16),dp(16));
        box.setBackground(surface(PAPER,LINE));
        block(box,type("Velikost písma",22,true,INK));
        TextView sample=type("Každá kapitola přináší něco nového.",17,false,INK);
        int current;
        try{current=getPreferences(0).getInt("book.font",17);}catch(ClassCastException e){current=17;}
        LinearLayout sizes=row();
        if(!roomy())sizes.setOrientation(1);
        String[] names={"Menší","Střední","Větší"};
        TextView[] buttons=new TextView[3];
        for(int i=0;i<3;i++){
            int size=17+2*i;
            TextView t=buttons[i]=type(names[i],15,false,INK);
            t.setGravity(17);t.setMinHeight(dp(52));t.setPadding(dp(3),dp(6),dp(3),dp(6));
            clickable(t,()->{
                for(TextView v:buttons){
                    v.setSelected(v==t);v.setBackground(surface(v==t?PEACH:PAPER,v==t?RUST:LINE));
                }
                sample.setTextSize(size);getPreferences(0).edit().putInt("book.font",size).apply();
            });
            if(roomy())sizes.addView(t,fill());else block(sizes,t);
            t.setSelected(current==size);t.setBackground(surface(current==size?PEACH:PAPER,current==size?RUST:LINE));
        }
        sample.setTextSize(current==19||current==21?current:17);
        block(box,sizes);block(box,sample);
        block(box,actionLabel("Hotovo",true,dialog::dismiss));
        ScrollView sc=new ScrollView(this);sc.addView(box);dialog.setContentView(sc);
        dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0));
        dialog.getWindow().setGravity(80);dialog.getWindow().setLayout(-1,-2);dialog.show();
    }

    private void reviewErrors(){
        if(uWrong.isEmpty())return;
        LinearLayout errors=row();errors.setOrientation(1);errors.setVisibility(8);
        block(panel,actionLabel("Projít chyby ("+uWrong.size()+")",true,()->errors.setVisibility(errors.getVisibility()==0?8:0)));
        for(String[] e:uWrong){
            LinearLayout card=row();card.setOrientation(1);card.setBackground(surface(SAND,LINE));
            card.setPadding(dp(12),dp(6),dp(12),dp(8));
            LinearLayout detail=row();detail.setOrientation(1);
            TextView question=type(e[0],17,true,INK);
            question.setMinHeight(dp(48));question.setGravity(19);
            if(uWrong.size()>1){
                detail.setVisibility(8);
                question.setText("▾  "+e[0]);
                clickable(question,()->{
                    boolean open=detail.getVisibility()!=0;
                    detail.setVisibility(open?0:8);question.setText((open?"▴  ":"▾  ")+e[0]);
                });
            }
            block(card,question);
            block(detail,type("✕ Tvoje odpověď: "+e[1],16,false,0xff88251a));
            block(detail,type("✓ Správně: "+e[2],16,false,0xff215c29));
            if(!e[3].isEmpty())block(detail,type("Proč?  "+e[3],16,false,INK));
            card.addView(detail);block(errors,card);
        }
        panel.addView(errors);
    }
