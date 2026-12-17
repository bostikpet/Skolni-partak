    private void openWeek(File dir){openWeek(dir,null);}
    private void openWeek(File dir,WeekPosition origin){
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
            int index=0;boolean firstDisplay=true;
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
                        java.util.List<WeekLinks> links=new java.util.ArrayList<>();
                        if(android.os.Build.VERSION.SDK_INT>=35)try{
                            links.addAll(WeekLinks.Scan.read(sheet,image));
                        }catch(RuntimeException ignored){ /* still show the document */ }
                        runOnUiThread(()->{
                            if(!dialog.isShowing()||isDestroyed()||index!=number)return;
                            page.removeAllViews();
                            ZoomPicture view=new ZoomPicture(image);
                            view.document=true;view.setContentDescription("Původní PDF");
                            if(origin!=null&&origin.index==number&&firstDisplay){
                                view.restorePdf=()->{
                                    view.factor=origin.zoom;
                                    view.tx=-origin.x*view.fit*view.factor;
                                    view.ty=-origin.y*view.fit*view.factor;
                                };
                            }
                            firstDisplay=false;
                            view.onLink=(x,y)->{
                                WeekLinks selected=null;
                                for(WeekLinks item:links)if(item.box.contains(x,y)){
                                    if(selected!=null)return;
                                    selected=item;
                                }
                                if(selected==null)return;
                                float ratio=view.fit*view.factor;
                                followWeek(dialog,new WeekPosition(dir,number,view.factor,-view.tx/ratio,-view.ty/ratio),selected);
                            };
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
        new Document().load(origin==null?0:origin.index);
    }
