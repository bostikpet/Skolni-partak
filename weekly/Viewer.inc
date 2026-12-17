    private void openWeek(File dir){
        android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Material_Light_NoActionBar);
        LinearLayout root=row();root.setOrientation(1);root.setBackgroundColor(PAPER);
        TextView title=type("Týdenní plán",18,true,INK);
        LinearLayout bar=titleBar(title);
        bar.getChildAt(0).setOnClickListener(v->dialog.dismiss());
        root.addView(bar);
        android.widget.FrameLayout page=new android.widget.FrameLayout(this);
        root.addView(page,new LinearLayout.LayoutParams(-1,0,1));
        dialog.setContentView(root);
        dialog.show();
        class Document {
            int index=0;
            void load(int number){
                index=number;
                page.removeAllViews();
                page.addView(type("Načítám…",16,false,INK));
                thumbnails.execute(()->{
                    try(android.graphics.pdf.PdfRenderer pdf=new android.graphics.pdf.PdfRenderer(
                            android.os.ParcelFileDescriptor.open(new File(dir,"original.pdf"),android.os.ParcelFileDescriptor.MODE_READ_ONLY));
                        android.graphics.pdf.PdfRenderer.Page sheet=pdf.openPage(number)){
                        int count=pdf.getPageCount();
                        float scale=2400f/Math.max(sheet.getWidth(),sheet.getHeight());
                        android.graphics.Bitmap image=android.graphics.Bitmap.createBitmap(
                            Math.max(1,Math.round(sheet.getWidth()*scale)),Math.max(1,Math.round(sheet.getHeight()*scale)),android.graphics.Bitmap.Config.ARGB_8888);
                        image.eraseColor(Color.WHITE);
                        sheet.render(image,null,null,android.graphics.pdf.PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                        runOnUiThread(()->{
                            if(!dialog.isShowing()||isDestroyed()||index!=number)return;
                            page.removeAllViews();
                            ZoomPicture view=new ZoomPicture(image);
                            view.document=true;view.setContentDescription("Původní PDF");
                            page.addView(view,-1,-1);
                            if(count>1){
                                title.setText("Plán "+(number+1)+" / "+count);
                                while(bar.getChildCount()>2)bar.removeViewAt(2);
                                if(number>0)bar.addView(actionLabel("‹",false,()->load(number-1)));
                                if(number+1<count)bar.addView(actionLabel("›",false,()->load(number+1)));
                            }
                        });
                    }catch(Exception error){
                        String body;
                        try{
                            JSONObject plan=readPlan(dir);
                            body=plan.optString("originalText","");
                            if(body.trim().isEmpty())body=plan.getString("text");
                        }catch(Exception missing){body="Plán nelze načíst.";}
                        final String original=body;
                        runOnUiThread(()->{
                            if(!dialog.isShowing()||isDestroyed()||index!=number)return;
                            page.removeAllViews();
                            android.widget.ScrollView scroll=new android.widget.ScrollView(MainActivity.this);
                            TextView text=type(original,16,false,INK);
                            text.setPadding(dp(14),dp(8),dp(14),dp(16));
                            scroll.addView(text);page.addView(scroll);
                        });
                    }
                });
            }
        }
        new Document().load(0);
    }
