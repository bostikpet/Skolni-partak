"""Apply the 0.8.7.7 layout changes after the weekly patch."""
from pathlib import Path

build = Path('build-v086.sh')
s = build.read_text()

def change(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError(old)
    s = s.replace(old, new)

change('96000 + GITHUB_RUN_NUMBER', '97000 + GITHUB_RUN_NUMBER')
assert s.count('0.8.7.6') == 2
s = s.replace('0.8.7.6', '0.8.7.7')
change('        text("8 předmětů • ZŠ Nečín",14);\n', '')
change('}button("Zpět na úvod",()->home());', '}')
change('if(uMode!=2)button("Zkusit znovu",()->uStart(uSubject,quizChapter,uMode,quizDifficulty));',
       'if(uMode!=2)block(panel,actionLabel("Zkusit znovu",uWrong.isEmpty(),()->uStart(uSubject,quizChapter,uMode,quizDifficulty)));')
for prefix, i, color in [('✕ Tvoje odpověď: ',1,'0xff88251a'),('✓ Správně: ',2,'0xff215c29')]:
    expr = f'type("{prefix}"+e[{i}],16,false,{color})'
    change(f'block(detail,{expr});', f'''TextView answer{i}={expr};
            answer{i}.setPadding(dp(8),dp(8),dp(8),dp(8));
            answer{i}.setBackground(surface({("0xffffe5df" if i==1 else "0xffe6f2df")},LINE));
            block(detail,answer{i});''')
start = s.index('            LinearLayout footer=new LinearLayout(MainActivity.this);footer.setPadding')
change(s[start:s.index('root.addView(footer',start)],'''            Button test=action("Procvičovat",this::testDialog);
            test.setBackground(surface(RUST,RUST));test.setTextColor(Color.WHITE);
            Button prev=action("‹ Předchozí",()->adjacent(-1));
            Button next=action("Další ›",()->adjacent(1));
            LinearLayout footer=new LinearLayout(MainActivity.this){
                boolean compact=false;
                @Override protected void onMeasure(int w,int h){
                    int width=MeasureSpec.getSize(w)-dp(28);
                    boolean narrow=width<dp(320)
                        ||prev.getPaint().measureText("‹ Předchozí")+dp(18)>width/3.25f
                        ||test.getPaint().measureText("Procvičovat")+dp(18)>width*1.25f/3.25f;
                    if(narrow!=compact){
                        compact=narrow;
                        prev.setText(compact?"←":"‹ Předchozí");
                        next.setText(compact?"→":"Další ›");
                        prev.setContentDescription(compact?"Předchozí kapitola":null);
                        next.setContentDescription(compact?"Další kapitola":null);
                        for(Button b:new Button[]{prev,next}){
                            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)b.getLayoutParams();
                            lp.width=compact?dp(48):0;
                            lp.weight=compact?0f:1f;
                        }
                    }
                    super.onMeasure(w,h);
                }
            };
            footer.setPadding(dp(6),dp(4),dp(6),dp(4));
            footer.addView(prev,new LinearLayout.LayoutParams(0,-1,1));
            LinearLayout.LayoutParams center=new LinearLayout.LayoutParams(0,-2,1.25f);
            center.setMargins(dp(8),0,dp(8),0);footer.addView(test,center);
            footer.addView(next,new LinearLayout.LayoutParams(0,-1,1));
            ''')
build.write_text(s)
