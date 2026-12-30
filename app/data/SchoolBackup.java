package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import org.json.*;
import static cz.skolnipartak.prototyp.JsonValues.*;

/** A full snapshot wraps the existing verified per-grade archives. */
final class SchoolBackup {
    interface Operation {void run(Grade grade,File part)throws Exception;}
    static final long LIMIT=512L*1024*1024;
    private static long copy(InputStream in,OutputStream out,long left)throws IOException{
        long n=0;
        byte[] buf=new byte[32768];
        for(int count;(count=in.read(buf))!=-1;){
            if((n+=count)>left)throw new IOException("Příliš velká záloha");
            out.write(buf,0,count);
        }
        return n;
    }
    // A verified, explicit absence is distinct from a missing ZIP entry.
    static void checkSubjects(Grade g,JSONObject entries,JSONObject missing,boolean full,
                              Map<String,Object> values)throws Exception{
        if(missing!=null){
            if(!full)throw new IOException("Chybějící předměty v učivu");
            Iterator<String> names=missing.keys();
            while(names.hasNext()){
                String id=names.next();
                if(g.title(id)==null||!Boolean.TRUE.equals(missing.get(id))||entries.has("ucivo/"+id+".json"))
                    throw new IOException("Rozpor v seznamu předmětů");
            }
        }
        for(String[] row:g.subjects){
            String id=row[0];
            if(!entries.has("ucivo/"+id+".json")&&!(full&&((missing!=null&&missing.has(id))
                    ||Boolean.TRUE.equals(values.get("reset."+g.number+"."+id)))))
                throw new IOException("Chybí předmět: "+row[1]);
        }
        if(values.containsKey("profile.name")){
            Object name=values.get("profile.name");
            if(!g.legacy()||!(name instanceof String)||((String)name).length()>40)
                throw new IOException("Neplatný profil");
        }
    }
    static void write(File target,File cache,String format,String app,String active,
                      Collection<Grade> grades,Operation save)throws Exception{
        JSONArray parts=new JSONArray();
        long left=LIMIT;
        try(ZipOutputStream z=new ZipOutputStream(new BufferedOutputStream(new FileOutputStream(target)))){
            for(Grade g:grades){
                File part=File.createTempFile("year-",".zip",cache);
                try{
                    save.run(g,part);
                    parts.put(g.json().put("sha256",Weekly.hash(part)));
                    z.putNextEntry(new ZipEntry(g.key+".zip"));
                    try(InputStream in=new FileInputStream(part)){left-=copy(in,z,left);}
                    z.closeEntry();
                }finally{part.delete();}
            }
            JSONObject manifest=new JSONObject().put("format",format).put("app",app).put("mode","full")
                .put("schema",3).put("active",active).put("years",parts);
            z.putNextEntry(new ZipEntry("manifest.json"));
            z.write(manifest.toString().getBytes("UTF-8"));z.closeEntry();
        }
    }
    static Map<String,Grade> read(ZipFile zip,File cache,JSONObject m,String format,String app,
                                   Operation verify,Operation apply)throws Exception{
        JSONArray parts=m.getJSONArray("years");
        if(integer(m,"schema")!=3||!app.equals(m.getString("app"))||!format.equals(m.getString("format"))
                ||!"full".equals(m.getString("mode"))||parts.length()>32||zip.size()!=parts.length()+1)
            throw new IOException("Neplatná úplná záloha");
        Map<String,Grade> grades=new LinkedHashMap<>();
        Map<Grade,File> files=new LinkedHashMap<>();
        long left=LIMIT;
        try{
            for(int i=0;i<parts.length();i++){
                JSONObject row=parts.getJSONObject(i);
                Grade g=Grade.parse(row);
                ZipEntry entry=zip.getEntry(g.key+".zip");
                if(grades.put(g.key,g)!=null||entry==null)throw new IOException("Chybí nebo se opakuje ročník");
                File temp=File.createTempFile("year-",".zip",cache);files.put(g,temp);
                try(InputStream in=zip.getInputStream(entry);OutputStream out=new FileOutputStream(temp)){
                    left-=copy(in,out,left);
                }
                if(!Weekly.hash(temp).equals(row.getString("sha256")))throw new IOException("Poškozená záloha");
                verify.run(g,temp);
            }
            if(!grades.containsKey(Grade.SIX.key)||!grades.containsKey(m.getString("active")))
                throw new IOException("Neplatný výběr ročníku");
            if(apply!=null)for(Grade g:files.keySet())apply.run(g,files.get(g));
            return grades;
        }finally{for(File temp:files.values())temp.delete();}
    }
}
