    // Refresh only the visible row after sync, restore or the Prague week boundary.
    private static volatile long planGeneration;
    private LinearLayout weekRow;
    private String visibleWeek="";
    private long visibleGeneration=-1;
    private final Runnable tick=new Runnable(){
        public void run(){
            if(weekRow==null||!weekRow.isAttachedToWindow())return;
            refreshWeek();
            weekRow.postDelayed(this,30000);
        }
    };
    private void weeklyHome(){
        if(weekRow!=null)weekRow.removeCallbacks(tick);
        weekRow=row();
        block(panel,weekRow);
        visibleWeek="";
        weekRow.post(tick);
    }
    @Override protected void onResume(){
        super.onResume();
        if(weekRow!=null&&weekRow.isAttachedToWindow()){
            weekRow.removeCallbacks(tick);weekRow.post(tick);
        }
    }
    private void refreshWeek(){
        final LinearLayout target=weekRow;
        final java.util.Date now=new java.util.Date();
        final String key=Weekly.monday(now,0);
        final long generation=planGeneration;
        if(key.equals(visibleWeek)&&generation==visibleGeneration)return;
        visibleWeek=key;visibleGeneration=generation;
        target.removeAllViews();
        thumbnails.execute(()->{
            File selected=null;School.Week dates=null;
            try{
                synchronized(B_LOCK){
                    selected=Weekly.current(archiveRoot(),now);
                    if(selected!=null)dates=Weekly.week(Weekly.read(selected));
                }
            }catch(Exception ignored){}
            final File dir=selected;
            final School.Week week=dates;
            runOnUiThread(()->{
                if(isDestroyed()||target!=weekRow||!target.isAttachedToWindow()||!key.equals(visibleWeek))return;
                target.removeAllViews();
                target.setBackground(surface(0xfffffaf3,LINE));
                target.setPadding(dp(12),dp(10),dp(12),dp(10));
                target.addView(new Mark("plan",RUST),dp(28),dp(26));
                TextView name=type(week==null?"Plán zatím není k dispozici":"Týdenní plán\n"+week.label,16,false,INK);
                name.setPadding(dp(8),0,dp(6),0);target.addView(name,fill());
                if(week!=null){
                    TextView dot=type("●",18,false,0xff207343);dot.setContentDescription("Aktuální týden");
                    target.addView(dot);
                }
                clickable(target,()->{if(week==null)planArchive();else showPlan(dir);});
            });
        });
    }
