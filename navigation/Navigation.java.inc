    // History contains only reloadable destinations, never questions, views or imported objects.
    private final java.util.ArrayList<String> trail = new java.util.ArrayList<>();
    private final java.util.ArrayList<Integer> offsets = new java.util.ArrayList<>();
    private ScrollView ordinary;
    private boolean transientPage, recoveryBlocked, editingPlan, inQuiz, answered;
    private final java.util.Map<String,Boolean> historyChanges = new java.util.HashMap<>();

    private void rememberScroll() {
        if (ordinary != null && !transientPage && !trail.isEmpty())
            offsets.set(trail.size()-1, ordinary.getScrollY());
        ordinary = null;
    }
    private void trimTrail(int size) {
        while (trail.size() > size) {
            trail.remove(trail.size()-1);
            offsets.remove(offsets.size()-1);
        }
    }
    private void enter(String route) {
        rememberScroll();
        transientPage = route == null;
        if (route == null) return;
        editingPlan = false;
        int previous = trail.indexOf(route);
        if (previous >= 0) trimTrail(previous+1);
        else {
            if (route.startsWith("chapter:") && !trail.isEmpty()
                    && trail.get(trail.size()-1).startsWith("chapter:")) trimTrail(trail.size()-1);
            trail.add(route);
            offsets.add(0);
        }
    }
    private void renderTop() {
        if (trail.isEmpty()) { home(); return; }
        String[] p = trail.get(trail.size()-1).split(":", -1);
        String id = p.length>1 ? p[1] : "";
        switch (p[0]) {
            case "home": home(); return;
            case "subjects": subjectsHome(); return;
            case "subject": subjectHome(id,uTitle(id),""); return;
            case "chapter":
                JSONObject c = bookChapter(id,p[2]);
                if (c!=null) uChapter(id,c); else subjectHome(id,uTitle(id),"");
                return;
            case "level": dMenu(id,p[2].isEmpty()?null:p[2],Integer.parseInt(p[3])); return;
            case "stats": sHome(id); return;
            case "answers": sHistory(id); return;
            case "review": mHome(id); return;
            case "history": historyHome(); return;
            case "lesson": historyLesson(Integer.parseInt(id)); return;
            case "atlas": atlasHome(); return;
            case "picture": atlasLesson(Integer.parseInt(id)); return;
            case "plans": planArchive(); return;
            case "plan": showPlan(new File(archiveRoot(),id)); return;
            case "books": bookManager(); return;
            case "backup": bHome(); return;
            default: home();
        }
    }
    private boolean busy() { return loading || bRestoring || bookImporting; }
    private void beginQuiz() {
        inQuiz=true;
        answered=false;
        historyChanges.clear();
    }
    private void leaveQuiz() {
        inQuiz=false;
        answered=false;
        historyChanges.clear();
        sAwaiting=false;
        sSession=new JSONArray();
        uActive=null;
        histRun=null;
        active=null;
        renderTop();
    }
    private void navigateBack() {
        if (busy() || recoveryBlocked) {
            android.widget.Toast.makeText(this,"Nejdřív dokonči probíhající operaci.",android.widget.Toast.LENGTH_SHORT).show();
            return;
        }
        if (inQuiz) {
            if (!answered) { leaveQuiz(); return; }
            new android.app.AlertDialog.Builder(this).setTitle("Ukončit test?")
                .setMessage("Rozpracovaný test se neuloží.")
                .setNegativeButton("Pokračovat v testu",null)
                .setPositiveButton("Ukončit bez uložení",(dialog,which)->leaveQuiz()).show();
            return;
        }
        if (editingPlan) {
            new android.app.AlertDialog.Builder(this).setTitle("Zahodit úpravy plánu?")
                .setNegativeButton("Pokračovat v úpravách",null)
                .setPositiveButton("Zahodit",(dialog,which)->{
                    if (draftPdf!=null) draftPdf.delete();
                    draftPdf=null;
                    renderTop();
                }).show();
            return;
        }
        rememberScroll();
        if (!transientPage && trail.size()>1) trimTrail(trail.size()-1);
        renderTop();
    }
    @Override public void onBackPressed() {
        if (!transientPage && trail.size()<=1 && !busy()) super.onBackPressed();
        else navigateBack();
    }
    // Leave root Back to Android. Isolate API 33 types from older runtimes.
    private static class ModernBack {
        static Runnable register(MainActivity activity) {
            android.window.OnBackInvokedDispatcher d=activity.getOnBackInvokedDispatcher();
            android.window.OnBackInvokedCallback callback=activity::navigateBack;
            d.registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,callback);
            return ()->d.unregisterOnBackInvokedCallback(callback);
        }
    }
    private Runnable unregisterBack;
    private void updateBack(boolean intercept) {
        if (android.os.Build.VERSION.SDK_INT<33) return;
        if (intercept && unregisterBack==null) unregisterBack=ModernBack.register(this);
        if (!intercept && unregisterBack!=null) { unregisterBack.run(); unregisterBack=null; }
    }
    private TextView backArrow() {
        TextView arrow=new TextView(this);
        arrow.setText("←");
        arrow.setTextColor(Color.rgb(23,54,43));
        arrow.setContentDescription("Zpět");
        arrow.setTextSize(26);
        arrow.setGravity(android.view.Gravity.CENTER);
        arrow.setMinWidth(dp(52));
        arrow.setMinHeight(dp(48));
        arrow.setFocusable(true);
        arrow.setOnClickListener(v->navigateBack());
        return arrow;
    }
    private LinearLayout titleBar(TextView title) {
        LinearLayout row=new LinearLayout(this);
        row.setGravity(android.view.Gravity.CENTER_VERTICAL);
        row.addView(backArrow());
        row.addView(title,new LinearLayout.LayoutParams(0,-2,1));
        return row;
    }
    private void base() { base(null); }
    private void base(String route) {
        bookLeave();
        enter(route);
        boolean root="home".equals(route);
        updateBack(!root || busy());
        LinearLayout frame=new LinearLayout(this);
        frame.setOrientation(LinearLayout.VERTICAL);
        frame.setBackgroundColor(Color.rgb(242,249,245));
        if (!root) {
            TextView title=new TextView(this);
            title.setText("Školní parťák • "+version());
            title.setTextSize(18);
            title.setTextColor(Color.rgb(23,54,43));
            frame.addView(titleBar(title));
        }
        ScrollView scroll=new ScrollView(this);
        ordinary=scroll;
        panel=new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(20),dp(root?24:4),dp(20),dp(24));
        scroll.addView(panel);
        frame.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(frame);
        if (root) text("Školní parťák • "+version(),24);
        if (!transientPage) {
            int y=offsets.get(offsets.size()-1);
            if (y>0) scroll.post(()->scroll.scrollTo(0,y));
        }
    }
