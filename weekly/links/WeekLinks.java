package cz.skolnipartak.prototyp;

import android.graphics.*;
import android.graphics.pdf.PdfRenderer;
import android.graphics.pdf.content.PdfPageTextContent;
import android.graphics.pdf.models.PageMatchBounds;
import android.graphics.pdf.models.selection.*;
import java.util.*;
import org.json.*;

final class WeekLinks {
    final String subject, text, raw;
    final RectF box;
    WeekLinks(String id,String row,RectF rect){this(id,row,row,rect);}
    WeekLinks(String id,String row,String original,RectF rect){subject=id;text=row;raw=original;box=rect;}
    static String clean(String s){
        return " "+java.text.Normalizer.normalize(s.toLowerCase(Locale.ROOT),java.text.Normalizer.Form.NFD)
            .replaceAll("\\p{M}+","").replaceAll("[^a-z0-9]+"," ").trim()+" ";
    }
    static boolean lesson(String row){
        return row.trim().length()>2 && !row.matches(".*\\b(exkurze|prazdniny|svatek|besidka|sraz|navrat|vybaveni|volno|vylet|turnaj|vystoupeni|bobrik|kino|prazdninovy|halloween ve skole|vanocni hodina|christmas movie)\\b.*")
            && (!row.contains("bruslen")||row.contains("povrch")&&row.contains("krychle"));
    }
    // Android 15 supplies a single page-wide text block on these school PDFs.
    static final class Scan {
        static String word(PdfRenderer.Page page,int x,int y){
            SelectionBoundary b=new SelectionBoundary(new Point(x,y));
            PageSelection selected=page.selectContent(b,b);
            if(selected==null)return "";
            StringBuilder t=new StringBuilder();
            for(PdfPageTextContent c:selected.getSelectedTextContents())t.append(c.getText());
            return t.toString().trim();
        }
        static List<WeekLinks> read(PdfRenderer.Page page,Bitmap image){
            return read(page,image,null);
        }
        static List<WeekLinks> read(PdfRenderer.Page page,Bitmap image,String[][] catalog){
            List<WeekLinks> result=new ArrayList<>();
            int w=page.getWidth(),h=page.getHeight();
            if(w<400||w>900||h<600||h>1350)return result;
            String[][] labels={{"Mat","mat"},{"Fyz","fyz"},{"Pří","pri"},{"Pri","pri"},{"Čes","ces"},{"Děj","dej"},{"Zem","zem"},{"Inf","inf"},{"Ang","ang"}};
            for(String[] pair:catalog==null?labels:catalog){
                for(PageMatchBounds match:page.searchText(pair[0]))for(RectF r:match.getBounds()){
                    float x=r.centerX(),y=r.centerY();
                    if(x<w*.21f||x>w*.27f||y<h*.075f||y>h*.69f)continue;
                    if(!clean(word(page,Math.round(x),Math.round(y))).equals(clean(pair[0])))continue;
                    boolean duplicate=false;
                    for(WeekLinks other:result)if(other.box.contains(x*image.getWidth()/w,y*image.getHeight()/h))duplicate=true;
                    if(duplicate)continue;
                    if(result.size()>=48||Thread.currentThread().isInterrupted())return Collections.emptyList();
                    StringBuilder line=new StringBuilder();
                    String last="";
                    for(int i=Math.round(w*.29f);i<w*.975f;i+=5){
                        String part=word(page,i,Math.round(y));
                        if(!part.isEmpty()&&!part.equals(last))line.append(part).append(' ');
                        last=part;
                    }
                    String row=clean(line.toString());
                    if(!lesson(row))continue;
                    float sx=image.getWidth()/(float)w,sy=image.getHeight()/(float)h;
                    result.add(new WeekLinks(pair[1],row,line.toString(),new RectF(w*.201f*sx,(y-5.8f)*sy,w*.278f*sx,(y+5.8f)*sy)));
                }
            }
            Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);paint.setColor(0x44da732f);
            Canvas canvas=new Canvas(image);
            for(WeekLinks link:result)canvas.drawRoundRect(link.box,7,7,paint);
            return result;
        }
    }

    // Only verified edition-specific references may override topic matching.
    interface PageIndex { Set<String> chapters(String subject,String row); }
    List<JSONObject> find(JSONObject pack,PageIndex index){
        List<JSONObject> matches=new ArrayList<>();
        JSONArray chapters=pack==null?null:pack.optJSONArray("chapters");
        if(chapters==null||!lesson(text))return matches;
        if(index!=null){
            Set<String> ids=index.chapters(subject,text);
            for(int i=0;i<chapters.length();i++){
                JSONObject c=chapters.optJSONObject(i);
                if(c!=null&&ids.contains(c.optString("id")))matches.add(c);
            }
            if(!matches.isEmpty())return matches;
        }
        String row=text;
        if(subject.equals("ang"))row=row.replace(" can t stand "," ");
        for(String[] a:aliases)if(subject.equals(a[0]))row=row.replace(" "+a[1]+" "," "+a[2]+" ");
        if(subject.equals("mat")&&row.matches(".* (stred usecka|delka usecka|obsah obdelniku|kruznice) .*"))return matches;
        if(subject.equals("ces")&&row.contains(" zdvojene souhlasky "))return matches;
        Map<String,Integer> counts=new HashMap<>();
        for(int i=0;i<chapters.length();i++){
            JSONObject c=chapters.optJSONObject(i);
            if(c==null)continue;
            if(clean(c.optString("title")).equals(row))return Collections.singletonList(c);
            JSONArray keys=c.optJSONArray("keywords");
            for(int j=0;keys!=null&&j<keys.length();j++){
                String key=clean(keys.optString(j));counts.put(key,counts.containsKey(key)?counts.get(key)+1:1);
            }
        }
        for(int i=0;i<chapters.length();i++){
            JSONObject c=chapters.optJSONObject(i);
            if(c==null)continue;
            String title=clean(c.optString("title"));
            String[] words=title.trim().split(" ");
            Set<String> terms=new HashSet<>();
            JSONArray keys=c.optJSONArray("keywords");
            for(int j=0;keys!=null&&j<keys.length();j++)terms.add(clean(keys.optString(j)));
            for(int j=1;j<words.length;j++)if(words[j].length()>=3&&words[j-1].length()>=3)
                terms.add(" "+words[j-1]+" "+words[j]+" ");
            if(subject.equals("fyz"))terms.add(" "+words[0]+" ");
            if(subject.equals("pri")&&words.length==3&&words[1].equals("a")){
                terms.add(" "+words[0]+" ");terms.add(" "+words[2]+" ");
            }
            if(terms.contains(" lyrika "))terms.add(" literarni druhy ");
            for(String k:terms){
                if(k.length()<5||!row.contains(k))continue;
                if(k.matches(" (can|are|ing|did|now|was|than|obsah|delka|objem|kruznice|jednotky|prumer|clovek|prevody) ")
                    &&!(subject.equals("fyz")&&title.startsWith(k))&&!(k.equals(" clovek ")&&row.contains(" clovek zrucny ")))continue;
                if(k.equals(" doba kamenna ")&&(row.contains(" lovci ")||row.contains(" zemedelstvi ")))continue;
                if(counts.containsKey(k)&&counts.get(k)>1&&!title.startsWith(k)&&!k.equals(" stupnovani ")
                    &&!(k.equals(" present continuous ")&&title.contains(" prubehovy ")))continue;
                matches.add(c);break;
            }
        }
        return matches;
    }
    static final String[][] aliases={
        {"ang","comparatives","comparative"},{"ang","possessive adjectives and pronouns","zajmena"},
        {"ang","writing","psani"},{"ang","present simple x present continuous","rozdil mezi pritomnymi casy"},
        {"mat","jednotky obsahu","prevody jednotek"},{"mat","primky","primka"},{"mat","usecky","usecka"},{"mat","site","sit"},
        {"dej","prvni lide","vyvoj cloveka"},{"dej","bronzova a zelezna","bronzova a doba zelezna"},
        {"zem","vesmiru","vesmir"},{"zem","vesmirna","vesmir"},{"ces","lyrickymi","lyrika"},
        {"ces","slovotvorny rozbor","stavba slova"},{"inf","informacni systemy","informacni system"},
        {"inf","prenos informaci","prenos dat"},{"pri","mikroskopem","mikroskop"}
    };
}
