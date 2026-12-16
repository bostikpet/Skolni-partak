from pathlib import Path
build=Path('build-v086.sh')
s=build.read_text()
def change(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
def include(name):
    return Path(__file__).with_name(name+'.inc').read_text()
change('92000 + GITHUB_RUN_NUMBER','93000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.2')==2
s=s.replace('0.8.7.2','0.8.7.3')
change('root.setBackgroundColor(Color.rgb(242,249,245));','root.setBackgroundColor(PAPER);')
change('b.setTextSize(14);b.setOnClickListener(v->r.run());return b;', '''b.setTextSize(15);b.setTextColor(INK);b.setMinWidth(0);b.setMinimumWidth(0);
            b.setMinHeight(dp(48));b.setPadding(dp(6),dp(6),dp(6),dp(6));
            b.setBackground(surface(PAPER,LINE));b.setOnClickListener(v->r.run());return b;''')
a=s.index('            header.addView(titleBar(label(chapter.')
b=s.index('            progress=label',a)
change(s[a:b],'''            LinearLayout bar=titleBar(label(chapter.optString("title")+" • "+uTitle(subject),16,true));
            bar.addView(action("Obsah",this::toc));bar.addView(action("Písmo",this::fontDialog));
            header.addView(bar);readingMeter=meter(header,0);
''')
change('progress.setText("Postup čtení:', 'readingMeter.setProgress(percent);progress.setText("Postup čtení:')
change('rowButton(footer,"Předchozí kapitola",()->adjacent(-1));rowButton(footer,"Další kapitola",()->adjacent(1));','''rowButton(footer,"‹ Předchozí",()->adjacent(-1));
            Button test=action("Procvičovat",this::testDialog);test.setBackground(surface(RUST,RUST));test.setTextColor(Color.WHITE);
            footer.addView(test,new LinearLayout.LayoutParams(0,-1,1.25f));rowButton(footer,"Další ›",()->adjacent(1));''')
change('block.setBackgroundColor(Color.rgb(225,237,230));','block.setBackground(surface(SAND,LINE));')
change('emphasize(v,b);','if(heading)v.setTypeface(android.graphics.Typeface.SERIF,1);emphasize(v,b);')
change('block.addView(pic,new LinearLayout.LayoutParams(-1,-2));TextView cap=label(m.getString("alt")+" • klepnutím zvětšíš",','''pic.setOutlineProvider(new android.view.ViewOutlineProvider(){
                    public void getOutline(android.view.View v,android.graphics.Outline o){o.setRoundRect(0,0,v.getWidth(),v.getHeight(),dp(12));}
                });pic.setClipToOutline(true);
                block.addView(pic,new LinearLayout.LayoutParams(-1,-2));TextView cap=label(m.getString("alt"),''')
change('block.addView(cap);','''cap.setCompoundDrawablesWithIntrinsicBounds(null,null,badge("⊕",INK),null);
                clickable(cap,()->pic.performClick());block.addView(cap);''')
change(s[s.index('        void toc(){new'):s.index('        void start(int mode){bookLeave')],include('Sheet'))
change('    private void uQuestion()',include('Quiz')+'    private void uQuestion()')
change('beginQuiz();uSubject=id;', 'beginQuiz();quizChapter=cid;quizDifficulty=choice;uSubject=id;')
change('sAwaiting=true;JSONObject q=uActive.get(uIndex);base();','choices.clear();sAwaiting=true;JSONObject q=uActive.get(uIndex);base();')
change('text(q.optString("question"),22);','meter(panel,100*(uIndex+1)/uActive.size());text(q.optString("question"),22);')
change('for(final int ix:order)button(opts.optString(ix),()->uAnswer(ix));','for(final int ix:order)quizChoice(ix,opts.optString(ix));')
change('v.setOnClickListener(w->uAnswer(ix));','choices.put(ix,v);v.setOnClickListener(w->{if(w.isAttachedToWindow())uAnswer(ix);});')
change(next(l for l in s.splitlines() if 'atlasFeedback(q,correct);text' in l),'        reveal(q,ix,correct);')
change('base();text("Výsledek: "+score,24);','base();text("Výsledek: "+score,24);scoreDial();')
change('if(!uWrong.isEmpty()){text("Co si ještě zopakovat",20);for(String s:uWrong)text(s,17);}', '''reviewErrors();
        if(uMode!=2)button("Zkusit znovu",()->uStart(uSubject,quizChapter,uMode,quizDifficulty));
        JSONObject lesson=quizChapter==null?null:bookChapter(uSubject,quizChapter);
        if(lesson!=null)button("Zpět k učivu",()->uChapter(uSubject,lesson));''')
build.write_text(s)
