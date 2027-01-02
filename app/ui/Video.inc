    // Native, offline video overlay: the reader stays in place underneath.
    private android.app.Dialog videoDialog;
    private static final Object VIDEO_LOCK=new Object();
    private VideoPack videos(){return new VideoPack(gradeDir(),grade().program,grade().number);}
    private void verifyVideo(File file,int durationMs)throws Exception{
        try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(file,"r")){
            VideoPack.require(f.length()>=12,"Neplatný MP4");
            f.readInt();VideoPack.require(f.readInt()==0x66747970,"Soubor není MP4");
        }
        android.media.MediaExtractor extractor=new android.media.MediaExtractor();
        try{
            extractor.setDataSource(file.getAbsolutePath());
            int video=0,audio=0;
            for(int i=0;i<extractor.getTrackCount();i++){
                android.media.MediaFormat f=extractor.getTrackFormat(i);
                String mime=f.getString(android.media.MediaFormat.KEY_MIME);
                if("video/avc".equals(mime)){
                    video++;
                    int w=f.getInteger(android.media.MediaFormat.KEY_WIDTH),h=f.getInteger(android.media.MediaFormat.KEY_HEIGHT);
                    VideoPack.require(w>0&&h>0&&w<=1920&&h<=1080,"Nepodporované rozlišení videa");
                    long actual=f.getLong(android.media.MediaFormat.KEY_DURATION)/1000;
                    VideoPack.require(Math.abs(actual-durationMs)<=1000&&actual>0,"Nesouhlasí délka videa");
                }else if("audio/mp4a-latm".equals(mime))audio++;
                else throw new IOException("Nepodporovaný formát zvuku či obrazu");
            }
            VideoPack.require(video==1&&audio==1,"Video musí obsahovat H.264 a AAC");
        }finally{extractor.release();}
    }
    private void importVideo(android.net.Uri uri){
        if(busy())return;
        loading=true;final Grade scope=grade();
        new Thread(()->{
            String result;File file=null;
            workerGrade.set(scope);
            try{
                file=bReadUri(uri);
                int changed;
                synchronized(VIDEO_LOCK){changed=videos().install(file,(s,c)->scope.title(s)!=null&&bookChapter(s,c)!=null,this::verifyVideo);}
                result=changed==0?"Videa už jsou nainstalována.":"Import videí dokončen. Nová nebo aktualizovaná videa: "+changed;
            }catch(Exception e){result="Video nelze importovat. "+e.getMessage();}
            finally{workerGrade.remove();if(file!=null)file.delete();}
            final String message=result;
            runOnUiThread(()->{
                loading=false;if(isFinishing()||isDestroyed())return;
                bookManager();text(message,16);
            });
        }).start();
    }
    // Small, disposable in-memory posters. MP4 files remain the only stored media.
    private final android.util.LruCache<String,android.graphics.Bitmap> videoPosters=new android.util.LruCache<>(24);
    private android.graphics.Bitmap videoPoster(File file,int durationMs){
        android.media.MediaMetadataRetriever retriever=new android.media.MediaMetadataRetriever();
        try{
            retriever.setDataSource(file.getAbsolutePath());
            long time=Math.min(3000,Math.max(0,durationMs/3))*1000L;
            android.graphics.Bitmap bitmap;
            if(android.os.Build.VERSION.SDK_INT>=27)
                bitmap=retriever.getScaledFrameAtTime(time,android.media.MediaMetadataRetriever.OPTION_CLOSEST,480,270);
            else{
                bitmap=retriever.getFrameAtTime(time,android.media.MediaMetadataRetriever.OPTION_CLOSEST_SYNC);
                if(bitmap!=null){
                    android.graphics.Bitmap scaled=android.graphics.Bitmap.createScaledBitmap(bitmap,480,270,true);
                    if(scaled!=bitmap)bitmap.recycle();
                    bitmap=scaled;
                }
            }
            return bitmap;
        }catch(Exception e){return null;}
        finally{try{retriever.release();}catch(Exception ignored){}}
    }
    private void videoLinks(LinearLayout target,String subject,String chapter){
        try{
            final VideoPack pack=videos();
            final java.util.List<JSONObject> rows=pack.list(subject,chapter);
            if(rows.isEmpty())return;
            int width=Math.max(120,Math.min(460,getResources().getConfiguration().screenWidthDp-48));
            int cardWidth=rows.size()==1?width:Math.min(256,Math.max(120,width-62));
            final LinearLayout band=new LinearLayout(this);
            band.setOrientation(0);band.setGravity(android.view.Gravity.TOP);
            final java.util.ArrayList<ImageView> images=new java.util.ArrayList<>();
            for(JSONObject row:rows){
                String title=row.getString("title");
                LinearLayout card=new LinearLayout(this);card.setOrientation(1);
                card.setBackground(surface(CARD,LINE));card.setClipToOutline(true);
                android.widget.FrameLayout thumb=new android.widget.FrameLayout(this);
                thumb.setBackgroundColor(INK);
                ImageView image=new ImageView(this);
                image.setScaleType(ImageView.ScaleType.FIT_CENTER);
                image.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                thumb.addView(image,new android.widget.FrameLayout.LayoutParams(-1,-1));
                images.add(image);
                TextView play=type("▶",28,true,Color.WHITE);
                play.setGravity(android.view.Gravity.CENTER);play.setBackground(surface(INK,0));
                play.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                thumb.addView(play,new android.widget.FrameLayout.LayoutParams(dp(54),dp(54),android.view.Gravity.CENTER));
                card.addView(thumb,new LinearLayout.LayoutParams(-1,dp(cardWidth*9/16)));
                TextView name=type(title,16,true,INK);
                name.setPadding(dp(10),dp(7),dp(10),dp(2));card.addView(name);
                int seconds=(row.getInt("durationMs")+999)/1000;
                TextView duration=type(String.format(java.util.Locale.ROOT,"%d:%02d",seconds/60,seconds%60),13,false,INK);
                duration.setPadding(dp(10),0,dp(10),dp(8));card.addView(duration);
                card.setContentDescription("Přehrát video: "+title);
                clickable(card,()->playVideo(pack,row));
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(rows.size()==1?-1:dp(cardWidth),-2);
                if(!images.isEmpty()&&images.size()<rows.size())lp.rightMargin=dp(8);
                band.addView(card,lp);
            }
            LinearLayout.LayoutParams inset=new LinearLayout.LayoutParams(-1,-2);inset.bottomMargin=dp(12);
            if(rows.size()==1)target.addView(band,inset);
            else{
                android.widget.HorizontalScrollView strip=new android.widget.HorizontalScrollView(this);
                strip.setHorizontalScrollBarEnabled(false);strip.setClipToPadding(false);
                strip.addView(band,new android.widget.FrameLayout.LayoutParams(-2,-2));
                target.addView(strip,inset);
            }
            // Decode away from the UI; the fixed-size card can be used before its poster arrives.
            band.post(()->new Thread(()->{
                for(int i=0;i<rows.size();i++){
                    if(!band.isAttachedToWindow())break;
                    final ImageView image=images.get(i);
                    try{
                        JSONObject row=rows.get(i);String hash=VideoPack.hash(row);
                        android.graphics.Bitmap bitmap=videoPosters.get(hash);
                        if(bitmap==null){
                            bitmap=videoPoster(pack.object(row),row.getInt("durationMs"));
                            if(bitmap!=null)videoPosters.put(hash,bitmap);
                        }
                        final android.graphics.Bitmap poster=bitmap;
                        if(poster!=null)runOnUiThread(()->{if(image.isAttachedToWindow())image.setImageBitmap(poster);});
                    }catch(Exception ignored){/* A playable text card remains. */}
                }
            },"video-posters").start());
        }catch(Exception ignored){/* Damaged optional catalogue cannot block ordinary reading. */}
    }
    private void closeVideo(){if(videoDialog!=null){videoDialog.dismiss();videoDialog=null;}}
    private void playVideo(VideoPack pack,JSONObject row){
        if(busy()||videoDialog!=null)return;
        try{
            pack.checkedFile(row);
            android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Material_Light_NoActionBar);
            LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(PAPER);
            root.addView(type(row.getString("title"),20,true,INK));
            android.widget.FrameLayout frame=new android.widget.FrameLayout(this);frame.setBackgroundColor(Color.BLACK);
            android.widget.VideoView player=new android.widget.VideoView(this);
            frame.addView(player,new android.widget.FrameLayout.LayoutParams(-1,-1,android.view.Gravity.CENTER));
            root.addView(frame,new LinearLayout.LayoutParams(-1,0,1));
            android.widget.MediaController controls=new android.widget.MediaController(this);
            controls.setAnchorView(frame);player.setMediaController(controls);
            block(root,actionLabel("Přehrát / pozastavit",true,()->{if(player.isPlaying())player.pause();else player.start();controls.show(2000);}));
            block(root,actionLabel("Zavřít video",false,dialog::dismiss));
            dialog.setContentView(root);
            dialog.setOnDismissListener(d->{controls.hide();player.stopPlayback();if(videoDialog==dialog)videoDialog=null;});
            player.setOnErrorListener((mp,what,extra)->{android.widget.Toast.makeText(this,"Video nelze přehrát",android.widget.Toast.LENGTH_LONG).show();dialog.dismiss();return true;});
            player.setOnPreparedListener(mp->{player.start();controls.show(2000);});
            player.setOnCompletionListener(mp->controls.show(2000));
            videoDialog=dialog;dialog.show();
            if(dialog.getWindow()!=null)dialog.getWindow().setLayout(-1,-1);
            player.setVideoPath(pack.object(row).getAbsolutePath());
        }catch(Exception e){closeVideo();android.widget.Toast.makeText(this,"Video nelze otevřít",android.widget.Toast.LENGTH_SHORT).show();}
    }
