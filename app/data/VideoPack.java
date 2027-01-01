package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.security.MessageDigest;
import org.json.*;
import static cz.skolnipartak.prototyp.JsonValues.*;

/** Local versioned video catalogue. No changes to the lesson or question stores. */
final class VideoPack {
    static final String FORMAT="skolni-partak-video", INDEX="videos/catalog.json";
    static final int FILE_MAX=32*1024*1024, META_MAX=1024*1024;
    static final long TOTAL_MAX=256L*1024*1024;
    static final int COUNT_MAX=300;
    interface Chapter { boolean exists(String subject,String chapter); }
    interface Probe { void verify(File file,int durationMs)throws Exception; }
    private final File root;
    private final String program;
    private final int grade;
    VideoPack(File gradeDir,String program,int grade){
        this.root=new File(gradeDir,"video-v1");
        this.program=program;this.grade=grade;
    }
    static void require(boolean valid,String message)throws IOException{
        if(!valid)throw new IOException(message);
    }
    static String id(JSONObject o,String field)throws Exception{
        String s=checked(o.get(field),100);
        require(s.matches("[a-z0-9][a-z0-9_-]{0,99}"),"Neplatné ID videa");
        return s;
    }
    static String hash(JSONObject o)throws Exception{
        String h=checked(o.get("sha256"),64);
        require(h.matches("[0-9a-f]{64}"),"Neplatný otisk videa");
        return h;
    }
    static int size(JSONObject o)throws Exception{
        int n=integer(o,"bytes");require(n>0&&n<=FILE_MAX,"Nepovolená velikost videa");return n;
    }
    static String key(JSONObject o)throws Exception{
        return id(o,"subject")+"/"+id(o,"chapterId")+"/"+id(o,"id");
    }
    static String entryPath(JSONObject o)throws Exception{return "videos/"+id(o,"id")+".mp4";}
    static String blobPath(JSONObject o)throws Exception{return "videos/objects/"+hash(o)+".mp4";}
    static boolean backupPath(String name){return INDEX.equals(name)||name.matches("videos/objects/[0-9a-f]{64}\\.mp4");}
    File object(JSONObject o)throws Exception{return new File(root,hash(o)+".mp4");}
    private File catalogue(){return new File(root,"catalog.json");}
    private void mkdir()throws IOException{require(root.isDirectory()||root.mkdirs(),"Nelze vytvořit úložiště videí");}
    private JSONObject empty()throws Exception{
        return new JSONObject().put("format",FORMAT).put("schema",1).put("program",program)
            .put("grade",grade).put("videos",new JSONArray());
    }
    private Map<String,JSONObject> parse(JSONObject m,Chapter chapters,boolean pack)throws Exception{
        require(FORMAT.equals(m.getString("format"))&&integer(m,"schema")==1&&program.equals(m.getString("program"))
            &&grade==integer(m,"grade"),"Balíček videí patří do jiného ročníku nebo má neznámý formát");
        JSONArray a=m.getJSONArray("videos");
        require(a.length()<=COUNT_MAX&&(!pack||a.length()>0),"Neplatný počet videí");
        Map<String,JSONObject> out=new LinkedHashMap<>();
        Map<String,Integer> hashes=new HashMap<>();
        Set<String> paths=new HashSet<>();
        long total=0;
        for(int i=0;i<a.length();i++){
            JSONObject row=a.getJSONObject(i);
            String k=key(row),h=hash(row);
            int bytes=size(row),v=integer(row,"version"),duration=integer(row,"durationMs");
            String title=checked(row.get("title"),200);
            require(v>0&&duration>0&&duration<=600000,"Neplatná verze nebo délka videa");
            require(entryPath(row).equals(row.getString("path")),"Nepovolená cesta videa");
            require(out.put(k,row)==null&&paths.add(entryPath(row)),"Duplicitní video");
            Integer prior=hashes.put(h,bytes);
            require(prior==null||prior==bytes,"Nesouhlasí velikost shodného objektu");
            if(prior==null)total+=bytes;
            require(total<=TOTAL_MAX,"Příliš velká kolekce videí");
            if(chapters!=null)require(chapters.exists(id(row,"subject"),id(row,"chapterId")),"Video nemá existující kapitolu: "+title);
        }
        return out;
    }
    private JSONObject manifest(Collection<JSONObject> videos)throws Exception{
        JSONObject m=empty();JSONArray a=m.getJSONArray("videos");
        for(JSONObject row:videos)a.put(row);
        require(m.toString().getBytes("UTF-8").length<=META_MAX,"Příliš velký katalog videí");
        parse(m,null,false);return m;
    }
    private static byte[] read(InputStream in,int max)throws Exception{
        try(InputStream source=in;ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buf=new byte[32768];int n,total=0;
            while((n=source.read(buf))!=-1){require((total+=n)<=max,"Příliš velká metadata videí");out.write(buf,0,n);}
            return out.toByteArray();
        }
    }
    private JSONObject local()throws Exception{
        if(!catalogue().isFile())return empty();
        JSONObject m=bJson(read(new FileInputStream(catalogue()),META_MAX));parse(m,null,false);return m;
    }
    private static String hex(byte[] bytes){
        StringBuilder s=new StringBuilder();for(byte b:bytes)s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();
    }
    static JSONObject digest(InputStream in,OutputStream out,int max)throws Exception{
        MessageDigest sha=MessageDigest.getInstance("SHA-256");CRC32 crc=new CRC32();
        byte[] buffer=new byte[32768];int n,total=0;
        while((n=in.read(buffer))!=-1){
            require((total+=n)<=max,"Příliš velké video");
            sha.update(buffer,0,n);crc.update(buffer,0,n);if(out!=null)out.write(buffer,0,n);
        }
        return new JSONObject().put("bytes",total).put("sha256",hex(sha.digest())).put("crc",crc.getValue());
    }
    private static void match(JSONObject row,JSONObject actual)throws Exception{
        require(size(row)==integer(actual,"bytes")&&hash(row).equals(hash(actual)),"Poškozené video");
    }
    static JSONObject zipDigest(ZipFile zip,ZipEntry e,OutputStream out)throws Exception{
        require(e!=null&&!e.isDirectory()&&e.getSize()>0&&e.getSize()<=FILE_MAX,"Neplatný soubor videa");
        JSONObject d;try(InputStream in=zip.getInputStream(e)){d=digest(in,out,FILE_MAX);}
        require(e.getSize()==d.getLong("bytes")&&e.getCrc()==d.getLong("crc"),"Poškozená položka ZIP");
        return d;
    }
    private void commit(JSONObject m)throws Exception{
        mkdir();File tmp=File.createTempFile("catalog-",".tmp",root);
        try{
            try(FileOutputStream file=new FileOutputStream(tmp)){file.write(m.toString().getBytes("UTF-8"));file.getFD().sync();}
            require(tmp.renameTo(catalogue()),"Katalog videí nelze uložit");
        }finally{tmp.delete();}
    }
    private void clean(Collection<JSONObject> keep)throws Exception{
        Set<String> names=new HashSet<>();for(JSONObject row:keep)names.add(object(row).getName());
        File[] files=root.listFiles();if(files==null)return;
        for(File f:files)if(f.getName().matches("[0-9a-f]{64}\\.mp4")&&!names.contains(f.getName()))f.delete();
    }
    /** Stage and validate all objects before single catalogue publication. */
    private void activate(ZipFile zip,Map<String,JSONObject> incoming,Map<String,JSONObject> next,boolean backup,Probe probe)throws Exception{
        JSONObject m=manifest(next.values());mkdir();
        Map<String,File> staged=new LinkedHashMap<>();List<File> created=new ArrayList<>();boolean committed=false;
        try{
            for(JSONObject row:incoming.values()){
                String h=hash(row);
                File f=File.createTempFile("video-",".tmp",root);
                try{
                    try(FileOutputStream out=new FileOutputStream(f)){
                        match(row,zipDigest(zip,zip.getEntry(backup?blobPath(row):entryPath(row)),out));
                        out.getFD().sync();
                    }
                    probe.verify(f,integer(row,"durationMs"));
                    if(!staged.containsKey(h)){staged.put(h,f);f=null;}
                }finally{if(f!=null)f.delete();}
            }
            for(Map.Entry<String,File> entry:staged.entrySet()){
                File destination=new File(root,entry.getKey()+".mp4");
                if(destination.exists()){
                    JSONObject d;try(InputStream in=new FileInputStream(destination)){d=digest(in,null,FILE_MAX);}
                    require(entry.getKey().equals(hash(d)),"Poškozené existující úložiště videí");
                }else{
                    require(entry.getValue().renameTo(destination),"Video nelze uložit");
                    created.add(destination);
                }
            }
            commit(m);committed=true;
        }finally{
            for(File f:staged.values())f.delete();
            if(!committed)for(File f:created)f.delete();
        }
        clean(next.values());
    }
    synchronized int install(File file,Chapter chapter,Probe probe)throws Exception{
        require(file.length()<=TOTAL_MAX+META_MAX,"Příliš velký balíček videí");
        try(ZipFile zip=new ZipFile(file)){
            Set<String> names=new HashSet<>();long total=0;
            Enumeration<? extends ZipEntry> list=zip.entries();
            while(list.hasMoreElements()){
                ZipEntry e=list.nextElement();String n=e.getName();
                require(!e.isDirectory()&&names.add(n)&&names.size()<=COUNT_MAX+1&&e.getSize()>0
                    &&e.getSize()<=("manifest.json".equals(n)?META_MAX:FILE_MAX),"Neplatná položka ZIP");
                require((total+=e.getSize())<=TOTAL_MAX+META_MAX,"Příliš velký rozbalený ZIP");
            }
            require(names.remove("manifest.json"),"Chybí manifest videí");
            JSONObject m=bJson(read(zip.getInputStream(zip.getEntry("manifest.json")),META_MAX));
            Map<String,JSONObject> incoming=parse(m,chapter,true);
            Map<String,JSONObject> next=parse(local(),null,false);
            int changed=0;
            for(Map.Entry<String,JSONObject> item:incoming.entrySet()){
                JSONObject row=item.getValue();require(names.remove(entryPath(row)),"Chybí soubor videa");
                JSONObject old=next.get(item.getKey());
                if(old!=null){
                    int a=integer(old,"version"),b=integer(row,"version");
                    require(b>=a,"Starší verze videa");
                    if(a==b){
                        require(hash(old).equals(hash(row))&&size(old)==size(row)
                            &&old.getString("title").equals(row.getString("title"))
                            &&integer(old,"durationMs")==integer(row,"durationMs"),"Konflikt verze videa");
                    }else changed++;
                }else changed++;
                next.put(item.getKey(),row);
            }
            require(names.isEmpty(),"Nepovolený soubor v balíčku videí");
            activate(zip,incoming,next,false,probe);
            return changed;
        }
    }
    List<JSONObject> list(String subject,String chapter)throws Exception{
        List<JSONObject> result=new ArrayList<>();
        for(JSONObject row:parse(local(),null,false).values()){
            if(subject.equals(row.getString("subject"))&&chapter.equals(row.getString("chapterId"))
                &&object(row).isFile()&&object(row).length()==size(row))result.add(row);
        }
        return result;
    }
    void checkedFile(JSONObject row)throws Exception{
        try(InputStream in=new FileInputStream(object(row))){match(row,digest(in,null,FILE_MAX));}
    }
    /** A full backup embeds the same catalogue and deduplicated objects. */
    void backup(ZipOutputStream zip,JSONObject entries,long[] total,long maximum,int maxEntries)throws Exception{
        JSONObject m=local();Map<String,JSONObject> rows=parse(m,null,false);
        if(rows.isEmpty())return;
        byte[] meta=m.toString().getBytes("UTF-8");
        Set<String> seen=new HashSet<>();
        for(JSONObject row:rows.values())if(seen.add(hash(row))){
            require(!entries.has(blobPath(row))&&entries.length()<maxEntries-1&&(total[0]+=size(row))<=maximum,"Záloha videí je příliš velká");
            zip.putNextEntry(new ZipEntry(blobPath(row)));
            try(InputStream in=new FileInputStream(object(row))){match(row,digest(in,zip,FILE_MAX));}
            zip.closeEntry();
            entries.put(blobPath(row),new JSONObject().put("bytes",size(row)).put("sha256",hash(row)));
        }
        require(entries.length()<maxEntries-1&&!entries.has(INDEX)&&(total[0]+=meta.length)<=maximum,"Záloha videí je příliš velká");
        zip.putNextEntry(new ZipEntry(INDEX));zip.write(meta);zip.closeEntry();
        entries.put(INDEX,new JSONObject().put("bytes",meta.length).put("sha256",bHash(meta)));
    }
    private Map<String,JSONObject> backupRows(ZipFile zip,JSONObject seen,boolean full)throws Exception{
        Set<String> paths=new HashSet<>();Iterator<String> it=seen.keys();while(it.hasNext()){String k=it.next();if(backupPath(k))paths.add(k);}
        if(paths.isEmpty())return new LinkedHashMap<>();
        require(full&&paths.remove(INDEX),"Videa patří pouze do úplné zálohy");
        JSONObject m=bJson(read(zip.getInputStream(zip.getEntry(INDEX)),META_MAX));
        Map<String,JSONObject> rows=parse(m,null,false);
        Set<String> expected=new HashSet<>();for(JSONObject row:rows.values()){
            String path=blobPath(row);expected.add(path);require(seen.has(path),"Chybí video v záloze");match(row,seen.getJSONObject(path));
        }
        require(expected.equals(paths),"Neúplná záloha videí");return rows;
    }
    void verifyBackup(ZipFile zip,JSONObject seen,boolean full)throws Exception{backupRows(zip,seen,full);}
    void restore(ZipFile zip,JSONObject seen,boolean full,Probe probe)throws Exception{
        if(!full)return;
        Map<String,JSONObject> rows=backupRows(zip,seen,true);
        activate(zip,rows,rows,true,probe);
    }
}
