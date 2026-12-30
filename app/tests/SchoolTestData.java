package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.file.*;
import org.json.*;

final class SchoolTestData {
    interface Checked {void run()throws Exception;}
    static void reject(Checked x)throws Exception{
        try{x.run();throw new AssertionError("accepted invalid data");}
        catch(JSONException|IOException expected){}
    }
    static void check(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        File tmp=Files.createTempDirectory("school-data-").toFile();
        Grade six=Grade.registry("[]").get("necin.6");
        check(six==Grade.SIX&&Grade.parse(six.json())==six&&six.legacy());
        JSONObject catalog=new JSONObject("{schema:1,program:necin,grade:7,version:1,"
            +"subjects:[{id:chemie,title:Chemie,hours:2,aliases:[Ch]},{id:mat,title:Matematika,hours:4}]}");
        Grade seven=Grade.parse(catalog);
        check(seven.title("pri")==null&&seven.subjects.length==2&&seven.labels()[0][1].equals("chemie"));
        Grade next=Grade.registry(new JSONArray().put(six.json()).put(seven.json()).toString()).get("necin.7");
        next.checkUpdate(seven);
        reject(()->Grade.parse(new JSONObject(catalog.toString()).put("grade",0)));
        reject(()->Grade.parse(new JSONObject(catalog.toString()).put("version",2)).checkUpdate(six));
        reject(()->Grade.parse(new JSONObject(catalog.toString().replace("Chemie","Jiná"))).checkUpdate(seven));
        reject(()->Grade.parse(new JSONObject(catalog.toString().replace("\"mat\"","\"chemie\""))));
        JSONObject pack=new JSONObject("{schema:2,grade:7,subject:chemie,title:Chemie,version:1,source:fixture,"
           +"edition:A,pages:[{start:2,end:5,chapter:x}],chapters:[{id:x,title:Sloučeniny,keywords:[voda],"
           +"lesson:[Voda],questions:[{id:q,question:Voda,options:[H2O,O2],correct:0,keywords:[voda],"
           +"difficulty:1,explanation:Voda}]}]}");
        Lessons.uValidate(pack.toString(),7,seven.subjects);
        reject(()->Lessons.uValidate(pack.toString()));
        reject(()->Lessons.uValidate(pack.toString().replace("\"end\":5","\"end\":1"),7,seven.subjects));
        WeekLinks link=new WeekLinks("chemie"," uc str 3 ",null);
        check(TextbookPages.resolve(link,pack,seven).size()==1&&TextbookPages.resolve(link,pack,six).isEmpty());
        JSONObject math=pack.put("subject","mat");
        Lessons.uValidate(math.toString(),7,seven.subjects);
        Lessons.uValidate(math.put("grade",6).toString());
        reject(()->Lessons.uValidate(math.toString(),7,seven.subjects));
        JSONObject entries=new JSONObject().put("ucivo/mat.json",true);
        JSONObject absent=new JSONObject().put("chemie",true);
        Map<String,Object> prefs=new HashMap<>();
        reject(()->SchoolBackup.checkSubjects(seven,entries,null,true,prefs));
        SchoolBackup.checkSubjects(seven,entries,absent,true,prefs);
        reject(()->SchoolBackup.checkSubjects(seven,entries,absent,false,prefs));
        prefs.put("profile.name","Test");
        reject(()->SchoolBackup.checkSubjects(seven,entries,absent,true,prefs));
        prefs.clear();
        entries.put("ucivo/chemie.json",true);
        reject(()->SchoolBackup.checkSubjects(seven,entries,absent,true,prefs));
        SchoolBackup.checkSubjects(seven,entries,null,false,prefs);
        // Identical local IDs, different profile, position and result payloads.
        Map<String,String> before=new LinkedHashMap<>(),after=new LinkedHashMap<>();
        before.put(six.key,"{nickname:'Test',q:1,x:'uvod'}");
        before.put(seven.key,"{q:0,x:'cil'}");
        File snapshot=new File(tmp,"private.zip");
        SchoolBackup.write(snapshot,tmp,"test","app",seven.key,Arrays.asList(six,seven),
            (g,f)->Files.write(f.toPath(),before.get(g.key).getBytes("UTF-8")));
        try(ZipFile zip=new ZipFile(snapshot)){
            JSONObject m=new JSONObject(new String(zip.getInputStream(zip.getEntry("manifest.json")).readAllBytes(),"UTF-8"));
            SchoolBackup.Operation verify=(g,f)->check(before.get(g.key).equals(Files.readString(f.toPath())));
            SchoolBackup.Operation restore=(g,f)->after.put(g.key,Files.readString(f.toPath()));
            check(SchoolBackup.read(zip,tmp,m,"test","app",verify,restore).size()==2);
            check(after.equals(before)&&seven.key.equals(m.getString("active")));
            after.clear();
            reject(()->SchoolBackup.read(zip,tmp,m,"test","app",(g,f)->{
                if(g.number==7)throw new IOException("invalid last grade");
            },restore));
            m.getJSONArray("years").getJSONObject(1).put("sha256","bad");
            reject(()->SchoolBackup.read(zip,tmp,m,"test","app",verify,restore));
            check(after.isEmpty());
        }
        check(snapshot.delete()&&tmp.delete());
        System.out.println("PASS grade migration, isolation, aliases, pages, full snapshot, corrupt input, zero partial writes");
    }
}
