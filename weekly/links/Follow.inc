    private interface WeekTap {void tap(float x,float y);}
    private static class WeekPosition {
        final File dir;
        final int index;
        final float zoom,x,y;
        WeekPosition(File file,int page,float factor,float left,float top){
            dir=file;index=page;zoom=factor;x=left;y=top;
        }
    }
    private WeekPosition weekReturn;
    private void followWeek(android.app.Dialog dialog,WeekPosition origin,WeekLinks link){
        if(!dialog.isShowing()||busy())return;
        java.util.List<JSONObject> found=link.find(uPack(link.subject),null);
        if(found.size()==0){
            goFromWeek(dialog,origin,link.subject,null);
        }else if(found.size()==1){
            goFromWeek(dialog,origin,link.subject,found.get(0));
        }else{
            String[] titles=new String[found.size()];
            for(int i=0;i<titles.length;i++)titles[i]=found.get(i).optString("title");
            new android.app.AlertDialog.Builder(this).setTitle(uTitle(link.subject))
                .setItems(titles,(d,i)->goFromWeek(dialog,origin,link.subject,found.get(i))).show();
        }
    }
    private void goFromWeek(android.app.Dialog dialog,WeekPosition pos,String subject,JSONObject chapter){
        if(!dialog.isShowing())return;
        dialog.dismiss();
        enter("weekpdf");weekReturn=pos;
        if(chapter!=null)uChapter(subject,chapter);
        else{
            subjectHome(subject,uTitle(subject),"");
            android.widget.Toast.makeText(this,"Přesná kapitola nebyla nalezena.",android.widget.Toast.LENGTH_SHORT).show();
        }
    }
