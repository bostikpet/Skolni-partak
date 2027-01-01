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
    private void videoLinks(LinearLayout target,String subject,String chapter){
        try{
            final VideoPack pack=videos();
            final java.util.List<JSONObject> rows=pack.list(subject,chapter);
            if(rows.size()==1){
                JSONObject row=rows.get(0);
                block(target,actionLabel("▶ "+row.getString("title"),false,()->playVideo(pack,row)));
            }else if(rows.size()>1){
                String[] titles=new String[rows.size()];
                for(int i=0;i<rows.size();i++)titles[i]=rows.get(i).getString("title");
                block(target,actionLabel("▶ Výuková videa ("+titles.length+")",false,()->
                    new android.app.AlertDialog.Builder(this).setTitle("Výuková videa")
                    .setItems(titles,(d,i)->playVideo(pack,rows.get(i))).setNegativeButton("Zavřít",null).show()));
            }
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
            block(root,actionLabel("Přehrát / pozastavit",true,()->{if(player.isPlaying())player.pause();else player.start();controls.show(0);}));
            block(root,actionLabel("Zavřít video",false,dialog::dismiss));
            dialog.setContentView(root);
            dialog.setOnDismissListener(d->{controls.hide();player.stopPlayback();if(videoDialog==dialog)videoDialog=null;});
            player.setOnErrorListener((mp,what,extra)->{android.widget.Toast.makeText(this,"Video nelze přehrát",android.widget.Toast.LENGTH_LONG).show();dialog.dismiss();return true;});
            player.setOnPreparedListener(mp->controls.show(0));
            player.setOnCompletionListener(mp->controls.show(0));
            videoDialog=dialog;dialog.show();
            if(dialog.getWindow()!=null)dialog.getWindow().setLayout(-1,-1);
            player.setVideoPath(pack.object(row).getAbsolutePath());
        }catch(Exception e){closeVideo();android.widget.Toast.makeText(this,"Video nelze otevřít",android.widget.Toast.LENGTH_SHORT).show();}
    }
