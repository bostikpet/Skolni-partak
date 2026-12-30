"""Run from repo root with a local package directory and android-json.jar.
Real ZIP imports and reader migration checks with an in-memory object store.
Android UI, persistence and bitmap decoding are tested separately.
"""
import ast, hashlib, subprocess, sys, tempfile
from pathlib import Path

packages, jar = map(Path, sys.argv[1:])
# Reject substitute fixtures and mislabeled releases.
expected = {
    'Ucivo-6-0890.zip': '223a4fb37836dee4cf4d6aeba059c3621b04c74fc904a893d50fee6d8055eeac',
    'Prirodopis-6-v9.zip': '6edd471b123919cfbf9357ad7c638d5d22c22f50ea7eff3d9f66d5dd45d8bdc8',
    'Zemepis-6-v1.zip': '6172a1725c046e14a6bb92f981e3a06ab2715b24d33d3136a721fd205e2860ab',
    'Prirodopis-6-v10.zip': 'c6fbd22184399521f39465be13260418a5184206737aed0ca19e91d82579b4a0',
    'Zemepis-6-v2.zip': '661e6b83a35607f552426e1412682cb0e4cb396c8e5a86360391a9afd4c8d85c',
}
for name, sha in expected.items():
    if hashlib.sha256((packages / name).read_bytes()).hexdigest() != sha:
        raise ValueError(name)
history=Path('.github/legacy')
if not history.is_dir():
    history=Path('.github/workflows')
navigation=(history/'skolni-v0871-navigace.yml').read_bytes()
if hashlib.sha256(navigation).hexdigest()!='9d2ed2b5814e7e16a31ea354fae341868fce2129ad601f940580201660a7578b':
    raise ValueError('Unexpected navigation source')
w=navigation.decode().splitlines()
# The two archives differ in publication steps. Only use the identical reader literal.
reader,=[line.strip() for line in (history/'skolni-v0861-ucebnice-mekkysi-r2.yml').read_bytes().splitlines()
         if line.strip().startswith(b'reader=')]
if hashlib.sha256(reader+b'\n').hexdigest()!='1a334a9c24c041f771f62ebcd676672ebb7ac881c776751a17a00b06e5028ac3':
    raise ValueError('Unexpected reader source')
r=ast.literal_eval(reader.decode()[7:])
restore=next(l for l in r.splitlines() if 'void restore()' in l).replace('android.view.View','View')
def part(start, end):
    return '\n'.join(w[start-1:end])+'\n'

s = '''package cz.skolnipartak.prototyp;
import org.json.*;import java.util.*;import java.io.*;import java.nio.file.*;
import static cz.skolnipartak.prototyp.JsonValues.*;
class Check {
 String bHash(byte[] raw)throws Exception{return HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(raw));}
 JSONObject bJson(byte[] raw)throws Exception{return new JSONObject(new String(raw,"UTF-8"));}
 void bookMediaCheck(JSONObject m,byte[] raw)throws Exception{bookRequire(bHash(raw).equals(m.getString("sha256")),"hash");}
''' + part(113,113)+part(116,121)+part(139,140)
s += part(147,158).replace('return refs;', 'checkSlots(p,media,blocks);return refs;')
s += Path('media/Media.inc').read_text().split('    private void fillSlot')[0]
# Use the actual method from the APK generator, not the frozen 0.8.7.1 check.
bridge = ast.parse(Path('ci/modular.py').read_text())
migration, = [n.value for n in ast.walk(bridge) if isinstance(n, ast.Constant)
              and str(n.value).strip().startswith('private void bookCheckAnchors(JSONObject')]
s += migration + part(127,130)+part(166,171)
s += ''' Map<String,byte[]> data=new HashMap<>();
 byte[] bBytes(JSONObject j)throws Exception{return j.toString().getBytes("UTF-8");}
 int bookBundledVersion(String k){return 0;}
 byte[] bookBundled(String k){return null;}
 byte[] bookReadObject(String h){return data.get(h);}
''' + '\n'.join(w[171:190]).replace('0.8.6.2','0.8.8.2')+'''
 int B_TOTAL=512*1024*1024,BOOK_OBJECT_MAX=2*1024*1024,B_MAX_ENTRIES=6000;
 JSONObject cat=new JSONObject();
 JSONObject bookCatalog(){return cat;}
 void bookCommit(JSONObject c)throws Exception{bookCatalogShape(c);cat=c;}
 void bookPutObject(String h,byte[] b)throws Exception{bookRequire(bHash(b).equals(h),"hash");data.put(h,b);}
 Set<String> chapters=new HashSet<>();
 Object bookChapter(String s,String c){return chapters.contains(s+"/"+c)?c:null;}
 byte[] bZipRead(java.util.zip.ZipFile z,String path,int limit)throws Exception{
  var e=z.getEntry(path);bookRequire(e.getSize()<=limit,path);return z.getInputStream(e).readAllBytes();
 }
 static class View {int pos; View(int p){pos=p;} int getHeight(){return 100;}int getTop(){return pos;}void scrollTo(int x,int y){pos=y;}}
 View scroll=new View(-1);
 class Reader {
 String logicalAnchor; List<String> ids=new ArrayList<>();List<View> anchors=new ArrayList<>();JSONObject data;
 Reader(JSONObject j)throws Exception{data=j;JSONArray a=j.getJSONArray("blocks");for(int i=0;i<a.length();i++){ids.add(a.getJSONObject(i).getString("id"));anchors.add(new View(i*100));}}
 '''+restore+'''
 void verify(String key,int expected)throws Exception{logicalAnchor=key+"|0.370";scroll.pos=-1;restore();bookRequire(scroll.pos==expected,key+" "+scroll.pos+" vs "+expected);}
 }
 void run(String dir)throws Exception{
  var z=new java.util.zip.ZipFile(dir+"/Ucivo-6-0890.zip");
  for(String subject:List.of("pri","zem")){
   JSONArray a=bJson(bZipRead(z,"ucivo/"+subject+".json",B_TOTAL)).getJSONArray("chapters");
   for(int i=0;i<a.length();i++)chapters.add(subject+"/"+a.getJSONObject(i).getString("id"));
  }
  for(String name:List.of("Prirodopis-6-v9","Zemepis-6-v1","Prirodopis-6-v10","Zemepis-6-v2")){
   File f=new File(dir,name+".zip");var prior=cat;bookInstall(f);
   String subject=name.startsWith("Zem")?"zem":"pri";
   int count=0,refs=0,moved=0;
   for(String k:(Iterable<String>)cat::keys){
    String hash=cat.getJSONObject(k).getString("hash");
    if(!k.startsWith(subject+"/")){bookRequire(hash.equals(prior.getJSONObject(k).getString("hash")),k);continue;}
    count++;if(!prior.has(k))continue;
    var old=bJson(data.get(prior.getJSONObject(k).getString("hash")));
    var next=bJson(data.get(hash));var reader=new Reader(next);var prev=new Reader(old);
    for(String id:prev.ids){int i=reader.ids.indexOf(id);int expected=i<0?reader.ids.indexOf(next.getJSONObject("anchorAliases").getString(id))*100:i*100+37;
     reader.verify(id,expected);refs++;if(i>=0&&i!=prev.ids.indexOf(id))moved++;}
    var aliases=old.optJSONObject("anchorAliases");
    if(aliases!=null)for(String id:(Iterable<String>)aliases::keys){int i=reader.ids.indexOf(id);reader.verify(id,i>=0?i*100+37:reader.ids.indexOf(next.getJSONObject("anchorAliases").getString(id))*100);refs++;}
   }
   bookRequire(count==(subject.equals("pri")?19:10),name);
   var snap=cat.toString();int size=data.size();bookInstall(f);bookRequire(snap.equals(cat.toString())&&size==data.size(),name);
   System.out.println("PASS "+name+" repeat, bookmarks "+refs+", moved "+moved);
  }
  for(String subject:List.of("pri","zem","ces","mat","ang","dej","fyz","inf")){
   var prior=new JSONObject("{chapterId:x,blocks:[{id:uvod},{id:cil},{id:sekce-01}],anchorAliases:{legacy:cil}}").put("subject",subject);
   var next=new JSONObject("{grade:6,chapterId:x,blocks:[{id:start},{id:other}]}").put("subject",subject);
   bookCheckAnchors(prior,next);
   var reader=new Reader(next);
   for(String id:List.of("uvod","cil","sekce-01","legacy"))reader.verify(id,0);
   for(String field:List.of("subject","grade","chapterId","blocks")){
    var bad=new JSONObject(next.toString());
    if(field.equals("blocks"))bad.put(field,new JSONArray());
    else if(field.equals("grade"))bad.put(field,7);
    else bad.put(field,"different");
    try{bookCheckAnchors(prior,bad);throw new AssertionError(field);}
    catch(IOException expected){}
   }
  }
  System.out.println("PASS missing IDs, old aliases, identity and empty-block guards for 8 subjects");
  var sample=new JSONObject("{blocks:[{id:uvod},{id:b},{id:new}],anchorAliases:{old:new,deleted:uvod}}");
  var test=new Reader(sample);test.verify("old",200);test.verify("deleted",0);test.verify("b",137);test.verify("missing",0);
  System.out.println("PASS rename, removal, move, unknown");
 }
 public static void main(String[] args)throws Exception{new Check().run(args[0]);}
}'''

student = Path('student/Student.java.inc').read_text()
cover = student[student.index('    private JSONObject chooseCover'):student.index('    private void preview(')]
s = s.replace('class Check {', 'class Check {' + cover)
s = s.replace('bookValidate(k,h,get);incoming.put', 'bookValidate(k,h,get);if(data.has("coverMediaId"))bookRequire(chooseCover(data)!=null,k);incoming.put')
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'Check.java'
    lessons=Path('app/data/Lessons.java').read_text()
    uid=lessons[lessons.index('  static String uId('):lessons.index('  static void uWords(')]
    path.write_text(s.replace('class Check {','class Check {' + uid))
    subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-cp',str(jar),'-d',tmp,
                    'app/data/JsonValues.java',str(path)],check=True)
    subprocess.run(['java','-cp',f'{tmp}:{jar}','cz.skolnipartak.prototyp.Check',str(packages)],check=True)
