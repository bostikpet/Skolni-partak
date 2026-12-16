    private static final int WEEK_JOB=675,NOTICE=676;
    private static final String CHANNEL="skolni_plany_6";
    private static android.content.SharedPreferences syncPrefs(android.content.Context c){
        // Device-only consent, kept outside user backups.
        return c.getSharedPreferences("necin6sync",0);
    }
    private static android.app.job.JobScheduler scheduler(android.content.Context c){
        return (android.app.job.JobScheduler)c.getSystemService(JOB_SCHEDULER_SERVICE);
    }
    private static boolean schedule(android.content.Context c,boolean wifi){
        android.app.job.JobInfo info=new android.app.job.JobInfo.Builder(WEEK_JOB,
            new android.content.ComponentName(c,WeeklyJob.class))
            .setRequiredNetworkType(wifi?android.app.job.JobInfo.NETWORK_TYPE_UNMETERED:android.app.job.JobInfo.NETWORK_TYPE_ANY)
            .setPersisted(true).setPeriodic(86400000L).build();
        return scheduler(c).schedule(info)==android.app.job.JobScheduler.RESULT_SUCCESS;
    }
    private static String hashPdf(File f)throws Exception{
        java.security.MessageDigest md=java.security.MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){
            byte[] buf=new byte[16384];int n;
            while((n=in.read(buf))!=-1)md.update(buf,0,n);
        }
        StringBuilder s=new StringBuilder();
        for(byte b:md.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
        return s.toString();
    }
    private static void fetchSchool(String url,OutputStream out,int limit)throws IOException{
        if(!School.INDEX.equals(url)&&!School.LINK.matcher("href=\""+url+"\"").matches())throw new IOException();
        HttpsURLConnection c=(HttpsURLConnection)new URL(url).openConnection();
        c.setInstanceFollowRedirects(false);c.setConnectTimeout(12000);c.setReadTimeout(15000);c.setUseCaches(false);
        try{
            if(c.getResponseCode()!=200||c.getContentLength()>limit)throw new IOException();
            try(InputStream in=c.getInputStream()){copyLimit(in,out,limit);}
        }finally{c.disconnect();}
    }
    private static java.util.Map<String,String> schoolIndex()throws IOException{
        ByteArrayOutputStream buf=new ByteArrayOutputStream();
        fetchSchool(School.INDEX,buf,1500000);
        java.util.Map<String,String> links=School.links(buf.toString("UTF-8"));
        if(links.isEmpty())throw new IOException();
        return links;
    }
    private static File inbox(android.content.Context c){return new File(c.getNoBackupFilesDir(),"school-pending");}
    private static final Object INBOX_LOCK=new Object();
    private static String fetchPlan(android.content.Context c,String id,String url,boolean background)throws Exception{
        File dir=inbox(c);
        if(!dir.isDirectory()&&!dir.mkdirs()&&!dir.isDirectory())throw new IOException();
        File tmp=File.createTempFile("download",".part",dir);
        try{
            try(FileOutputStream out=new FileOutputStream(tmp)){fetchSchool(url,out,MAX_PDF);out.getFD().sync();}
            try(InputStream in=new FileInputStream(tmp)){
                byte[] magic=new byte[5];if(in.read(magic)!=5||!"%PDF-".equals(new String(magic,StandardCharsets.US_ASCII)))throw new IOException();
            }
            School.Week week=School.document(readPdf(tmp));
            if(week==null||!id.equals(week.id))throw new IOException("Nesouhlasí třída nebo týden");
            String hash=hashPdf(tmp);
            synchronized(INBOX_LOCK){
                if(background&&(!syncPrefs(c).getBoolean("daily",false)||Thread.currentThread().isInterrupted()))return "";
                File dest=new File(dir,id+".pdf");
                boolean duplicate=false;
                synchronized(B_LOCK){
                    File[] all=new File(c.getFilesDir(),"weeklyPlans").listFiles();
                    if(all!=null)for(File folder:all){
                        if(folder.getName().startsWith("pending-"))continue;
                        File f=new File(folder,"original.pdf");
                        if(f.isFile()&&f.length()==tmp.length()&&hash.equals(hashPdf(f))){duplicate=true;break;}
                    }
                }
                if(duplicate){dest.delete();return "Tento plán už je v archivu.";}
                if(dest.exists()&&hash.equals(hashPdf(dest)))return "Plán už čeká na kontrolu.";
                if(!tmp.renameTo(dest))throw new IOException();
                if(background)notifyPlan(c);
                return "Plán je připravený ke kontrole.";
            }
        }finally{tmp.delete();}
    }
    private static void notifyPlan(android.content.Context c){
        if(!syncPrefs(c).getBoolean("notify",false))return;
        try{
            android.app.NotificationManager nm=c.getSystemService(android.app.NotificationManager.class);
            nm.createNotificationChannel(new android.app.NotificationChannel(CHANNEL,"Plány 6. třídy",3));
            android.app.PendingIntent open=android.app.PendingIntent.getActivity(c,NOTICE,
                new Intent(c,MainActivity.class),android.app.PendingIntent.FLAG_IMMUTABLE|android.app.PendingIntent.FLAG_UPDATE_CURRENT);
            nm.notify(NOTICE,new android.app.Notification.Builder(c,CHANNEL)
                .setSmallIcon(android.R.drawable.stat_sys_download_done).setContentTitle("Školní parťák")
                .setContentText("Týdenní plán čeká na kontrolu.").setContentIntent(open).setAutoCancel(true).build());
        }catch(RuntimeException ignored){}
    }
    public static final class WeeklyJob extends android.app.job.JobService{
        private volatile Thread worker;
        public boolean onStartJob(android.app.job.JobParameters params){
            if(android.os.Build.VERSION.SDK_INT<35||!syncPrefs(this).getBoolean("daily",false))return false;
            Thread t=new Thread(()->{
                boolean ok=true;
                try{
                    java.util.Map<String,String> links=schoolIndex();
                    for(String id:links.keySet()){
                        if(Thread.currentThread()!=worker)return;
                        if(nearNow(id))try{fetchPlan(this,id,links.get(id),true);}catch(Exception e){ok=false;}
                    }
                }catch(Exception e){ok=false;}
                final boolean success=ok;
                new android.os.Handler(getMainLooper()).post(()->{
                    if(worker!=null&&params==active){
                        syncPrefs(this).edit().putLong("last",System.currentTimeMillis()).putBoolean("ok",success).apply();
                        worker=null;active=null;jobFinished(params,false);
                    }
                });
            });
            active=params;worker=t;t.start();return true;
        }
        private android.app.job.JobParameters active;
        public boolean onStopJob(android.app.job.JobParameters params){
            Thread t=worker;worker=null;active=null;if(t!=null)t.interrupt();return true;
        }
    }
    private static boolean nearNow(String id){
        java.util.Calendar c=School.cal(new java.util.Date());
        c.add(java.util.Calendar.DATE,-((c.get(java.util.Calendar.DAY_OF_WEEK)+5)%7));
        for(int i=0;i<2;i++){
            if(id.equals(School.SCOPE+School.fmt(c.getTime(),"yyyy-MM-dd")))return true;
            c.add(java.util.Calendar.DATE,7);
        }
        return false;
    }
    private File draftPending;
    private String draftHash;
    private void pendingPlans(){
        File[] files=inbox(this).listFiles(f->f.getName().matches(School.SCOPE+"202[67]-[01][0-9]-[0-3][0-9]\\.pdf"));
        if(files==null||files.length==0)return;
        heading("Plány ke kontrole");
        java.util.Arrays.sort(files,(a,b)->b.getName().compareTo(a.getName()));
        for(File f:files){
            String day=f.getName().substring(School.SCOPE.length(),School.SCOPE.length()+10);
            link("6. třída • od "+day.substring(8)+". "+day.substring(5,7)+". "+day.substring(0,4),"plan",()->openPending(f));
        }
    }
    private void openPending(File f){
        loading=true;base();text("Načítám návrh…",18);
        new Thread(()->{
            File tmp=null;
            try{
                tmp=File.createTempFile("weekly-",".pdf",getCacheDir());
                try(InputStream in=new FileInputStream(f);OutputStream out=new FileOutputStream(tmp)){copyLimit(in,out,MAX_PDF);}
                String raw=readPdf(tmp),hash=hashPdf(tmp);
                School.Week w=School.document(raw);
                if(w==null||!f.getName().equals(w.id+".pdf"))throw new IOException();
                boolean older=false;
                File[] plans=archiveRoot().listFiles();
                if(plans!=null)for(File p:plans)try{
                    School.Week prev=School.document(readPlan(p).optString("originalText"));
                    if(prev!=null&&prev.id.equals(w.id))older=true;
                }catch(Exception ignored){}
                final String message=older?"Změna plánu pro stejný týden. Původní verze zůstane v archivu.":"Před uložením zkontroluj termíny a společné akce.";
                final File copy=tmp;
                runOnUiThread(()->{
                    if(isFinishing()||isDestroyed()){copy.delete();return;}
                    loading=false;draftPending=f;draftHash=hash;draftPdf=copy;draftRaw=raw;
                    draftName="6. třída • "+w.label;status=message;reviewPlan(raw,assessments(raw));
                });
            }catch(Exception e){
                if(tmp!=null)tmp.delete();
                runOnUiThread(()->{loading=false;status="Plán nelze otevřít. Zkontroluj web školy.";home();});
            }
        }).start();
    }
    private void syncPage(){
        base("school");heading("ZŠ Nečín • 6. třída");text("Školní rok 2026/2027",16);
        if(android.os.Build.VERSION.SDK_INT<35){
            text("Čtení PDF vyžaduje Android 15. Plán můžeš zadat ručně.",16);
            button("Zadat týdenní plán ručně",this::manualPlan);return;
        }
        pendingPlans();
        block(panel,actionLabel("Zkontrolovat web školy",true,()->online(null,null)));
        android.content.SharedPreferences prefs=syncPrefs(this);
        boolean daily=prefs.getBoolean("daily",false),wifi=prefs.getBoolean("wifi",false);
        boolean alerts=prefs.getBoolean("notify",false)&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")==0;
        text("Po zapnutí bude telefon přibližně jednou denně kontrolovat tento a příští týden na www.zsnecin.cz. Stažené návrhy čekají na potvrzení.",16);
        button(daily?"Vypnout denní kontrolu":"Zapnout denní kontrolu",()->{
            if(daily){prefs.edit().putBoolean("daily",false).apply();scheduler(this).cancel(WEEK_JOB);}
            else if(schedule(this,wifi))prefs.edit().putBoolean("daily",true).apply();
            else android.widget.Toast.makeText(this,"Kontrolu nelze naplánovat.",1).show();
            syncPage();
        });
        text("Síť pro automatickou kontrolu",15);
        button(wifi?"Pouze neměřená síť (obvykle Wi-Fi)":"Libovolná síť včetně mobilních dat",()->{
            if(!daily||schedule(this,!wifi))prefs.edit().putBoolean("wifi",!wifi).apply();
            syncPage();
        });
        button(alerts?"Vypnout upozornění":"Zapnout upozornění",()->{
            prefs.edit().putBoolean("notify",!alerts).apply();
            if(!alerts&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0)
                requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},NOTICE);
            else syncPage();
        });
        if(prefs.contains("last"))text("Poslední automatická kontrola • "+School.fmt(new java.util.Date(prefs.getLong("last",0)),"d. M. HH:mm")+
            (prefs.getBoolean("ok",false)?" • dokončena":" • chybu zkus napravit ruční kontrolou"),15);
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){
        super.onRequestPermissionsResult(request,permissions,results);
        if(request==NOTICE){
            syncPrefs(this).edit().putBoolean("notify",results.length>0&&results[0]==0).apply();
            syncPage();
        }
    }
    private void online(String id,String url){
        if(busy())return;
        loading=true;base();text("Kontroluji plány 6. třídy…",18);
        new Thread(()->{
            try{
                if(id==null){
                    java.util.Map<String,String> links=schoolIndex();
                    runOnUiThread(()->{
                        if(isFinishing()||isDestroyed())return;
                        loading=false;base();heading("Stáhnout ze školy");
                        for(String key:links.keySet()){
                            String d=key.substring(School.SCOPE.length());
                            link("Od "+d.substring(8)+". "+d.substring(5,7)+". "+d.substring(0,4),"plan",()->online(key,links.get(key)));
                        }
                    });
                }else{
                    String message=fetchPlan(this,id,url,false);
                    runOnUiThread(()->{
                        if(isFinishing()||isDestroyed())return;
                        loading=false;syncPage();android.widget.Toast.makeText(this,message,1).show();
                    });
                }
            }catch(Exception e){
                runOnUiThread(()->{
                    if(isFinishing()||isDestroyed())return;
                    loading=false;base();text("Plán se nepodařilo stáhnout nebo ověřit. Zkontroluj připojení, případně použij ruční import.",17);
                    button("Zpět na synchronizaci",this::syncPage);
                });
            }
        }).start();
    }
