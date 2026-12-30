package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import org.json.JSONObject;

public final class WeeklyTest {
    static void check(boolean value){if(!value)throw new AssertionError();}
    static Date date(int y,int m,int d,int h,int min){
        Calendar c=new GregorianCalendar(School.ZONE,Locale.ROOT);
        c.clear();c.set(y,m-1,d,h,min);return c.getTime();
    }
    static File example(File parent,String value)throws Exception{
        File pdf=File.createTempFile("test",".pdf",parent);
        try(FileOutputStream out=new FileOutputStream(pdf)){out.write(("%PDF-"+value).getBytes("UTF-8"));}
        return pdf;
    }
    static void reject(File root,String week,File pdf,String raw)throws Exception{
        int count=Weekly.entries(root).length;
        try{Weekly.store(root,week,pdf,raw);throw new AssertionError();}
        catch(IOException expected){check(Weekly.entries(root).length==count);}
    }
    public static void main(String[] args)throws Exception{
        File parent=new File(args[0]),root=new File(parent,"weeklyPlans");
        Date now=date(2026,12,16,10,0);
        String key=Weekly.monday(now,0),next=Weekly.monday(now,1);
        check(key.equals("necin-6-2026-2026-12-14"));
        check(next.equals(Weekly.monday(date(2026,12,21,0,0),0)));
        check(key.equals(Weekly.monday(date(2026,12,20,23,59),0)));
        check(Weekly.monday(date(2027,1,1,10,0),0).endsWith("2026-12-28"));
        check(Weekly.monday(date(2027,3,28,12,0),1).endsWith("2027-03-29"));
        check(Weekly.current(root,now)==null);
        check(Weekly.mergeAssessmentDraft("A\nB","A\nC","A\nB").equals("A\nC"));
        check(Weekly.mergeAssessmentDraft("A\nB","A\nB\nC","A\nRuční").equals("A\nC\nRuční"));
        check(Weekly.mergeAssessmentDraft("A","A\nB","").equals("B"));
        String raw="6. ročník TÝDENNÍ PLÁN 14.12.–18.12.2026 Pondělí 14.12. 1. Mat test z geometrie";
        File pdf=example(parent,"current");
        reject(root,key,pdf,raw.replace("6. ročník","7. ročník"));
        reject(root,next,pdf,raw);
        reject(root,key,pdf,raw.replace("2026","2025"));
        Weekly.Result stored=Weekly.store(root,key,pdf,raw);
        check(stored.created&&Weekly.current(root,now).equals(stored.dir));
        JSONObject j=Weekly.read(stored.dir);
        check(j.getString("tests").contains("geometrie")&&j.getBoolean("schoolDownload"));
        check(Weekly.upcoming(root,now,6,"necin").isEmpty());
        check(Weekly.upcoming(root,date(2026,12,14,9,0),6,"necin").size()==1);
        check(Weekly.upcoming(root,date(2026,12,14,9,0),7,"necin").isEmpty());
        check(j.getString("originalText").equals(raw)&&j.getString("pdfSha256").equals(Weekly.hash(pdf)));
        check(Weekly.hash(new File(stored.dir,"original.pdf")).equals(Weekly.hash(pdf)));
        Weekly.Result again=Weekly.store(root,key,pdf,raw);
        check(!again.created&&again.dir.equals(stored.dir)&&Weekly.entries(root).length==1);
        String old="6. ročník TÝDENNÍ PLÁN 19.10.–23.10.2026";
        Weekly.store(root,School.document(old).id,example(parent,"old"),old);
        String upcoming="6. ročník 21.12.–25.12.2026";
        File future=Weekly.store(root,next,example(parent,"next"),upcoming).dir;
        check(Weekly.current(root,now).equals(stored.dir));
        check(Weekly.title(Weekly.week(j),key).startsWith("Aktuální týdenní plán"));
        check(Weekly.title(Weekly.week(Weekly.read(future)),key).startsWith("Nadcházející týdenní plán"));
        check(Weekly.monday(date(2028,9,4,0,1),0).equals("necin-6-2028-2028-09-04"));
        check(School.schoolYear(date(2028,1,1,0,0)).equals("2027/2028"));
        check(Weekly.current(root,date(2026,12,7,10,0)).equals(stored.dir));
        check(Weekly.duplicate(root,Weekly.read(stored.dir),pdf));
        check(!Weekly.duplicate(root,Weekly.read(stored.dir).put("tests","nový test"),pdf));
        check(Weekly.current(root,date(2026,12,21,0,0)).equals(future));
        check(Weekly.current(root,date(2027,1,1,0,0))==null);
        Thread.sleep(5);
        File corrected=Weekly.store(root,key,example(parent,"updated"),raw.replace("geometrie","aritmetiky")).dir;
        check(Weekly.current(root,now).equals(corrected)&&Weekly.entries(root).length==4);
        check(Weekly.read(stored.dir).getString("originalText").equals(raw));
        check(Weekly.week(new JSONObject().put("originalText",raw)).id.equals(key));
        check(Weekly.week(new JSONObject().put("text","Ruční plán bez data"))==null);
        System.out.println("PASS automatic archive, duplicate, historical import, updates, Prague week rollover, old metadata, missing plan and invalid grade");
    }
}
