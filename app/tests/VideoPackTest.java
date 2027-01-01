package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import org.json.*;
import static cz.skolnipartak.prototyp.JsonValues.*;

public final class VideoPackTest {
    static int checks;
    interface Test {void run()throws Exception;}
    static void pass(boolean b){if(!b)throw new AssertionError("case "+checks);checks++;}
    static void reject(Test t)throws Exception{
        try{t.run();}catch(Exception expected){checks++;return;}throw new AssertionError("accepted-invalid "+checks);
    }
    static final VideoPack.Chapter CHAPTER=(s,c)->"dej".equals(s)&&"prameny".equals(c);
    // Non-media fixture bytes deliberately isolated from the real Android codec probe.
    static final VideoPack.Probe PROBE=(file,ms)->{if(file.length()==0||ms!=1000)throw new IOException("fixture");};
    static JSONObject row(String id,int version,byte[] content)throws Exception{
        return new JSONObject().put("subject","dej").put("chapterId","prameny").put("id",id)
            .put("version",version).put("title",id).put("path","videos/"+id+".mp4")
            .put("bytes",content.length).put("sha256",bHash(content)).put("durationMs",1000);
    }
    static JSONObject manifest(JSONObject... rows)throws Exception{
        JSONArray a=new JSONArray();for(JSONObject row:rows)a.put(row);
        return new JSONObject().put("format",VideoPack.FORMAT).put("schema",1).put("program","necin").put("grade",6).put("videos",a);
    }
    static void add(ZipOutputStream zip,String n,byte[] bytes)throws Exception{
        zip.putNextEntry(new ZipEntry(n));zip.write(bytes);zip.closeEntry();
    }
    static File pack(File dir,JSONObject m,Map<String,byte[]> entries)throws Exception{
        File f=File.createTempFile("pack-",".zip",dir);
        try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(f))){
            add(z,"manifest.json",m.toString().getBytes("UTF-8"));
            for(Map.Entry<String,byte[]> e:entries.entrySet())add(z,e.getKey(),e.getValue());
        }
        return f;
    }
    static Map<String,byte[]> files(JSONObject row,byte[] content)throws Exception{
        return Collections.singletonMap(row.getString("path"),content);
    }
    static void delete(File f){File[] files=f.listFiles();if(files!=null)for(File child:files)delete(child);f.delete();}
    public static void main(String[] args)throws Exception{
        File dir=java.nio.file.Files.createTempDirectory("video-test").toFile();
        try{
            byte[] a={1,2,3},b={4,5,6};
            File store=new File(dir,"six");pass(store.mkdir());
            VideoPack pack=new VideoPack(store,"necin",6);
            JSONObject v1=row("pilot",1,a),v2=row("pilot",2,b);
            File first=pack(dir,manifest(v1),files(v1,a));
            pass(pack.install(first,CHAPTER,PROBE)==1);
            pass(pack.install(first,CHAPTER,PROBE)==0);
            pass(new VideoPack(store,"necin",6).list("dej","prameny").size()==1);
            reject(()->pack.install(pack(dir,manifest(row("pilot",1,b)),files(v1,b)),CHAPTER,PROBE));
            reject(()->pack.install(pack(dir,manifest(v2),files(v2,a)),CHAPTER,PROBE));
            JSONObject wrong=manifest(v2).put("grade",7);
            reject(()->pack.install(pack(dir,wrong,files(v2,b)),CHAPTER,PROBE));
            reject(()->pack.install(first,(s,c)->false,PROBE));
            Map<String,byte[]> malicious=new HashMap<>(files(v2,b));malicious.put("../bad",a);
            reject(()->pack.install(pack(dir,manifest(v2),malicious),CHAPTER,PROBE));
            reject(()->pack.install(pack(dir,manifest(v2,v2),files(v2,b)),CHAPTER,PROBE));
            reject(()->pack.install(pack(dir,manifest(v2),Collections.emptyMap()),CHAPTER,PROBE));
            reject(()->pack.install(pack(dir,manifest(v2),files(v2,b)),CHAPTER,(f,d)->{throw new IOException("codec");}));
            pass(pack.list("dej","prameny").get(0).getInt("version")==1);
            pass(pack.install(pack(dir,manifest(v2),files(v2,b)),CHAPTER,PROBE)==1);
            reject(()->pack.install(first,CHAPTER,PROBE));
            JSONObject second=row("second",1,b);
            pass(pack.install(pack(dir,manifest(second),files(second,b)),CHAPTER,PROBE)==1);
            pass(pack.list("dej","prameny").size()==2);
            pass(pack.list("dej","neolit").isEmpty());
            File archive=File.createTempFile("full-",".zip",dir);JSONObject index=new JSONObject();
            try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(archive))){pack.backup(z,index,new long[]{0},1024*1024,100);}
            pass(index.length()==2);
            File newStore=new File(dir,"restore");pass(newStore.mkdir());
            VideoPack restored=new VideoPack(newStore,"necin",6);
            try(ZipFile z=new ZipFile(archive)){
                restored.verifyBackup(z,index,true);
                reject(()->restored.verifyBackup(z,index,false));
                restored.restore(z,index,true,PROBE);
                pass(restored.list("dej","prameny").size()==2);
                reject(()->restored.restore(z,index,true,(f,d)->{throw new IOException("codec");}));
                pass(restored.list("dej","prameny").size()==2);
                restored.restore(z,new JSONObject(),true,PROBE);
                pass(restored.list("dej","prameny").isEmpty());
            }
            pass(pack.list("dej","prameny").size()==2);
            System.out.println("VideoPackTest: "+checks+" PASS");
        }finally{delete(dir);}
    }
}
