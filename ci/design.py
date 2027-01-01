"""Presentation-only layer for the atlas identity. Applied after all 0.9.5 logic."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
ASSET_IDS = ("school", "ces", "mat", "ang", "dej", "fyz", "pri", "zem", "inf", "vo")

def integrate(main):
    def edit(old, new):
        nonlocal main
        if main.count(old) != 1:
            raise ValueError(("atlas design anchor", old[:100], main.count(old)))
        main = main.replace(old, new)

    # Read-only views. The catalogue, routes, IDs, handlers and stored data are untouched.
    edit('    void home(){', '''    private ImageView designArt(String id,int height,boolean crop){
        android.graphics.Bitmap picture=widgets.art(id);
        if(picture==null)return null;
        ImageView image=new ImageView(this);
        image.setImageBitmap(picture);
        image.setScaleType(crop?ImageView.ScaleType.CENTER_CROP:ImageView.ScaleType.FIT_CENTER);
        image.setContentDescription(null);
        image.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        image.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(height)));
        return image;
    }
    private void designBanner(String id,int height){
        ImageView image=designArt(id,height,true);
        if(image==null)return;
        image.setBackground(surface(SAND,0));image.setClipToOutline(true);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(height));
        lp.bottomMargin=dp(10);panel.addView(image,lp);
    }
    private void designProfile(){
        LinearLayout profile=row();profile.setPadding(0,dp(3),0,dp(7));
        TextView name=type(nickname(),17,true,INK);
        profile.addView(name,fill());
        String label=grade().number+". ročník"+("necin".equals(grade().program)?"":" • "+grade().program);
        TextView year=type(label,17,true,RUST);year.setGravity(android.view.Gravity.END);
        profile.addView(year);block(panel,profile);
    }
    void home(){''')
    start=main.index('        LinearLayout card=row();card.setBackground(surface(INK,0));',main.index('    void home(){'))
    end=main.index('        if(!status.isEmpty())text(status,16);',start)
    main=main[:start]+'''        if("necin".equals(grade().program))designBanner("school",Math.min(190,Math.max(112,getResources().getConfiguration().screenWidthDp/2)));
        designProfile();
        block(panel,actionLabel("Vybrat předmět →",true,this::subjectsHome));
'''+main[end:]
    edit('if("subjects".equals(route))caption=grade().label();','if("subjects".equals(route))caption="Vybrat předmět";')
    start=main.index('        int columns=roomy()?2:1;',main.index('    void subjectsHome(){'))
    end=main.index('\n    }',start)
    main=main[:start]+'''        designProfile();
        android.content.res.Configuration cfg=getResources().getConfiguration();
        int columns=cfg.screenWidthDp>=360&&cfg.fontScale<=1.15f?3:cfg.screenWidthDp>=300&&cfg.fontScale<=1.35f?2:1;
        columns=Math.min(columns,Math.max(1,grade().order.length));
        int tileHeight=Math.min(142,Math.max(90,(cfg.screenWidthDp-44)/columns));
        LinearLayout band=null;
        for(int i=0;i<grade().order.length;i++){
            if(i%columns==0){band=row();band.setBaselineAligned(false);band.setGravity(android.view.Gravity.TOP);band.setMinimumHeight(dp(tileHeight+52));block(panel,band);}
            String[] sub=grade().subjects[grade().order[i]];
            String id=sub[0];
            LinearLayout tile=row();tile.setOrientation(1);tile.setGravity(android.view.Gravity.CENTER);
            tile.setBackground(surface(CARD,LINE));tile.setClipToOutline(true);
            ImageView image=designArt(id,tileHeight,true);
            if(image!=null)tile.addView(image);
            else tile.addView(new Mark(id,RUST),dp(56),dp(tileHeight));
            TextView t=type(sub[1],15,true,INK);t.setGravity(android.view.Gravity.CENTER);
            t.setPadding(dp(4),dp(6),dp(4),dp(8));t.setMinHeight(dp(52));tile.addView(t,new LinearLayout.LayoutParams(-1,-2));
            clickable(tile,()->subjectHome(id,sub[1],sub[2]));
            LinearLayout.LayoutParams lp=fill();if(i%columns!=0)lp.leftMargin=dp(6);
            band.addView(tile,lp);
            if(i==grade().order.length-1)for(int j=i%columns+1;j<columns;j++){
                android.view.View space=new android.view.View(this);
                LinearLayout.LayoutParams gap=fill();gap.height=1;gap.leftMargin=dp(6);band.addView(space,gap);
            }
        }'''+main[end:]
    edit('            chapters(id,p.optJSONArray("chapters"));','''            designBanner(id,116);
            block(panel,actionLabel("Procvičovat",true,()->uStart(id,null,0,D_AUTO)));
            link("Zkušební písemka • 10 otázek","ces",()->uStart(id,null,1));
            chapters(id,p.optJSONArray("chapters"));''')
    edit('        heading("Celý předmět");\n        link("Procvičovat","practice",()->uStart(id,null,0,D_AUTO));\n        link("Zkušební písemka • 10 otázek","ces",()->uStart(id,null,1));','')
    # Existing shared views plus reader. Leave right/wrong and mastery colours semantic.
    edit('        if(!root)bar.addView(backArrow());\n        TextView title=type(name,23,true,INK);','''        bar.setBackgroundColor(root?PAPER:RUST);
        if(!root){TextView arrow=backArrow();arrow.setTextColor(Color.WHITE);bar.addView(arrow);}
        TextView title=type(name,22,true,root?RUST:Color.WHITE);''')
    edit('tabs.setBackgroundColor(0xfffff1e0);','tabs.setBackgroundColor(PAPER);')
    edit('item.setSelected(selected);clickable(item,action);','if(selected)item.setBackground(surface(SAND,0));item.setSelected(selected);clickable(item,action);')
    edit('t.setTypeface(android.graphics.Typeface.SERIF,1);','t.setTypeface(android.graphics.Typeface.DEFAULT,1);')
    edit('if(heading)v.setTypeface(android.graphics.Typeface.SERIF,1);','if(heading)v.setTypeface(android.graphics.Typeface.DEFAULT,1);')
    edit('        t.setBackground(surface(primary?RUST:PAPER,RUST));','        t.setBackground(surface(primary?RUST:CARD,primary?RUST:LINE));')
    edit('status.setTextColor(ok?0xff276326:RUST);','status.setTextColor(ok?0xff276326:0xff9b2518);')
    edit('item.setPadding(dp(8),dp(6),dp(8),dp(6));if(AssessmentLink.parse(exam,grade())!=null)', 'item.setPadding(dp(12),dp(10),dp(12),dp(10));item.setBackground(surface(CARD,LINE));if(AssessmentLink.parse(exam,grade())!=null)')
    main=main.replace('surface(0xfffffaf3,LINE)','surface(CARD,LINE)').replace('0x309c461c','0x30345a48')
    return main

def stage(assets):
    target=assets/"design"
    target.mkdir(parents=True,exist_ok=True)
    for name in ASSET_IDS:
        shutil.copyfile(ROOT/"app/design"/(name+".webp"),target/(name+".webp"))
    target=Path("design-res/mipmap")
    target.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/"app/design/icon.png",target/"partak_icon.png")
