package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** Single writer for validated school downloads. Caller holds the backup lock. */
final class Weekly {
    private static final int MAX_JSON=4*1024*1024;
    static String monday(Date now,int offset){
        Calendar c=School.cal(now);
        c.add(Calendar.DATE,offset*7-(c.get(Calendar.DAY_OF_WEEK)+5)%7);
        return School.SCOPE+School.fmt(c.getTime(),"yyyy-MM-dd");
    }
    static String hash(File f)throws Exception{
        java.security.MessageDigest md=java.security.MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){
            byte[] buf=new byte[16384];int n;
            while((n=in.read(buf))!=-1)md.update(buf,0,n);
        }
        StringBuilder s=new StringBuilder();
        for(byte b:md.digest())s.append(String.format(Locale.ROOT,"%02x",b&255));
        return s.toString();
    }
    static JSONObject read(File dir)throws Exception{
        File file=new File(dir,"plan.json");
        if(file.length()>MAX_JSON)throw new IOException();
        try(DataInputStream in=new DataInputStream(new FileInputStream(file))){
            int n=(int)file.length();
            if(n<1||n>MAX_JSON)throw new IOException();
            byte[] bytes=new byte[n];in.readFully(bytes);
            return new JSONObject(new String(bytes,StandardCharsets.UTF_8));
        }
    }
    static School.Week week(JSONObject plan){
        String original=plan.optString("originalText","");
        School.Week w=School.document(original);
        if(w==null&&original.trim().isEmpty()){
            String body=plan.optString("text","");
            w=School.document(body);
            if(w==null&&!body.contains("ročník"))w=School.range(body.substring(0,Math.min(500,body.length())));
        }
        if(w==null||plan.optInt("grade",6)!=6||!plan.optString("weekId",w.id).equals(w.id))return null;
        return w;
    }
    static File[] entries(File root)throws IOException{
        if(!root.exists())return new File[0];
        File[] files=root.listFiles(f->f.isDirectory()&&!f.getName().startsWith("pending-")&&new File(f,"plan.json").isFile());
        if(files==null)throw new IOException();
        Arrays.sort(files,(a,b)->b.getName().compareTo(a.getName()));
        return files;
    }
    static File current(File root,Date now)throws IOException{
        String key=monday(now,0);
        for(File dir:entries(root))try{
            School.Week w=week(read(dir));
            if(w!=null&&w.id.equals(key))return dir;
        }catch(Exception ignored){}
        return null;
    }
    static final class Result{
        final File dir;
        final boolean created;
        Result(File dir,boolean created){this.dir=dir;this.created=created;}
    }
    static Result store(File root,String expected,File pdf,String raw)throws Exception{
        School.Week w=School.document(raw);
        if(w==null||!w.id.equals(expected)||raw.length()>200000||pdf.length()<5||pdf.length()>10*1024*1024)
            throw new IOException("Neplatný týden nebo dokument");
        String digest=hash(pdf);
        for(File dir:entries(root)){
            File f=new File(dir,"original.pdf");
            if(f.isFile()&&f.length()==pdf.length()&&digest.equals(hash(f))){
                JSONObject saved=read(dir);
                if(saved.getBoolean("hasPdf")&&saved.has("text"))return new Result(dir,false);
            }
        }
        String body=School.arrange(raw),tests=School.assessments(raw);
        if(body.trim().isEmpty()||tests.length()>50000)throw new IOException();
        long time=System.currentTimeMillis();
        JSONObject meta=new JSONObject().put("name","6. třída • "+w.label).put("confirmedAt",time)
            .put("text",body).put("tests",tests).put("originalText",raw).put("hasPdf",true)
            .put("weekId",w.id).put("grade",6).put("schoolYear","2026/2027")
            .put("pdfSha256",digest).put("schoolDownload",true);
        byte[] bytes=meta.toString().getBytes(StandardCharsets.UTF_8);
        if(bytes.length>MAX_JSON)throw new IOException();
        String id=time+"-"+UUID.randomUUID();
        File stage=new File(root,"pending-"+id),dest=new File(root,id);
        if(!stage.mkdirs())throw new IOException();
        File copy=new File(stage,"original.pdf"),json=new File(stage,"plan.json");
        try{
            try(InputStream in=new FileInputStream(pdf);FileOutputStream out=new FileOutputStream(copy)){
                byte[] buf=new byte[16384];int n;
                while((n=in.read(buf))!=-1)out.write(buf,0,n);
                out.getFD().sync();
            }
            if(!digest.equals(hash(copy)))throw new IOException();
            try(FileOutputStream out=new FileOutputStream(json)){out.write(bytes);out.getFD().sync();}
            if(dest.exists()||!stage.renameTo(dest))throw new IOException();
            return new Result(dest,true);
        }finally{
            if(stage.exists()){copy.delete();json.delete();stage.delete();}
        }
    }
}
