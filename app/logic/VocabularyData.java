package cz.skolnipartak.prototyp;

import java.util.*;
import org.json.*;

/** One vocabulary question bank. Lesson/page routes refer to its stable entry IDs. */
final class VocabularyData {
    static final String CHAPTER="ang-slovicka-ucebnice";
    static JSONObject catalog(JSONObject pack){
        return pack==null||pack.optInt("grade")!=6||!"ang".equals(pack.optString("subject"))?null:pack.optJSONObject("schoolVocabulary");
    }
    static boolean available(JSONObject pack){
        JSONObject c=catalog(pack);
        return c!=null&&c.optInt("schema")==1&&c.optJSONObject("groups")!=null&&!groups(pack).isEmpty()
            &&!Quiz.uQuestions(pack,CHAPTER).isEmpty();
    }
    static Set<String> strings(JSONArray rows){
        Set<String> out=new LinkedHashSet<>();
        for(int i=0;rows!=null&&i<rows.length();i++)if(!rows.optString(i).isEmpty())out.add(rows.optString(i));
        return out;
    }
    static Set<String> groups(JSONObject pack){
        Set<String> out=new LinkedHashSet<>();
        JSONObject cat=catalog(pack),g=cat==null?null:cat.optJSONObject("groups");
        if(g==null)return out;
        for(String k:Arrays.asList("INTRO","INTROB","1A","1B","1C","1D","1R","2A","2B","2C","2D","2R","3A","3B","3C","3D","3R","4A","4B","4C","4D","4R","5A","5B","5C","5D","5R","6A","6B","6C","6D","6R")){
            JSONObject group=g.optJSONObject(k);
            if(group!=null&&!strings(group.optJSONArray("members")).isEmpty())out.add(k);
        }
        return out;
    }
    static JSONObject group(JSONObject pack,String id){
        JSONObject cat=catalog(pack),groups=cat==null?null:cat.optJSONObject("groups");
        return groups==null?null:groups.optJSONObject(id);
    }
    static String label(JSONObject pack,String id){
        JSONObject g=group(pack,id);
        return g==null?id:g.optString("title",id)+(g.optBoolean("exact")?"":" • neúplný seznam");
    }
    static Set<String> members(JSONObject pack,Set<String> groups){
        Set<String> out=new LinkedHashSet<>();
        for(String k:groups){
            JSONObject g=group(pack,k);
            if(g!=null)out.addAll(strings(g.optJSONArray("members")));
        }
        return out;
    }
    static Set<String> chapterGroups(JSONObject pack,String chapter){
        JSONObject c=catalog(pack),view=c==null?null:c.optJSONObject("chapterViews");
        Set<String> out=view==null?new LinkedHashSet<>():strings(view.optJSONArray(chapter));
        out.retainAll(groups(pack));return out;
    }
    static ArrayList<JSONObject> pool(JSONObject pack,Set<String> groups){
        Set<String> ids=members(pack,groups);
        ArrayList<JSONObject> out=Quiz.uQuestions(pack,CHAPTER);
        out.removeIf(q->!ids.contains(q.optString("vocabId")));
        return out;
    }
    static VocabularyScope.Result resolve(JSONObject pack,String text){
        Set<String> groups=groups(pack);
        Map<Integer,Set<String>> pages=new HashMap<>();
        JSONObject cat=catalog(pack),pg=cat==null?null:cat.optJSONObject("pages");
        if(pg!=null)for(Iterator<String> it=pg.keys();it.hasNext();){
            String key=it.next();
            try{pages.put(Integer.parseInt(key),strings(pg.optJSONArray(key)));}catch(NumberFormatException ignored){}
        }
        VocabularyScope.Result r=VocabularyScope.resolve(text,groups,pages,true);
        if(r.status==VocabularyScope.Status.EXACT)for(String id:r.groups){
            JSONObject group=group(pack,id);
            if(group==null||!group.optBoolean("exact"))return new VocabularyScope.Result(VocabularyScope.Status.PARTIAL,r.groups);
        }
        return r;
    }
    static JSONObject entry(JSONObject pack,String id){
        JSONObject c=catalog(pack),entries=c==null?null:c.optJSONObject("entries");
        return entries==null?null:entries.optJSONObject(id);
    }
    static void validate(JSONObject pack)throws JSONException{
        if(!pack.has("schoolVocabulary"))return;
        JSONObject c=catalog(pack);
        if(c==null||c.optInt("schema")!=1)throw new JSONException("vocabulary scope");
        JSONObject entries=c.getJSONObject("entries"),g=c.getJSONObject("groups"),pages=c.getJSONObject("pages"),views=c.getJSONObject("chapterViews");
        Set<String> all=groups(pack),bank=new HashSet<>();
        if(all.isEmpty()||all.size()!=g.length()||entries.length()>3000||entries.length()==0)throw new JSONException("vocabulary groups");
        for(JSONObject q:Quiz.uQuestions(pack,CHAPTER)){
            String id=q.getString("vocabId");
            if(!entries.has(id)||!q.optString("id").startsWith(id+"-"))throw new JSONException("vocabulary question id");
            bank.add(id);
            if(typed(q)&&strings(q.getJSONArray("vocabAnswers")).isEmpty())throw new JSONException("vocabulary answers");
        }
        for(Iterator<String> it=entries.keys();it.hasNext();){
            String id=it.next();Lessons.uId(id);JSONObject e=entries.getJSONObject(id);
            JsonValues.checked(e.get("english"),600);JsonValues.checked(e.get("czech"),600);
            if(!bank.contains(id))throw new JSONException("vocabulary entry without questions");
        }
        Set<String> referenced=new HashSet<>();
        for(String id:all){
            JSONObject group=g.getJSONObject(id);JsonValues.checked(group.get("title"),150);
            group.getBoolean("exact");
            Set<String> ids=strings(group.getJSONArray("members"));
            if(ids.size()!=group.getJSONArray("members").length()||!bank.containsAll(ids))throw new JSONException("vocabulary members");
            referenced.addAll(ids);
        }
        if(!referenced.equals(bank))throw new JSONException("vocabulary orphan");
        for(JSONObject index:Arrays.asList(pages,views))for(Iterator<String> it=index.keys();it.hasNext();){
            String key=it.next();Set<String> ids=strings(index.getJSONArray(key));
            if(ids.isEmpty()||!all.containsAll(ids))throw new JSONException("vocabulary index");
        }
    }
    static boolean typed(JSONObject q){return q!=null&&q.optBoolean("vocabTyped");}
    static boolean accepts(JSONObject q,String input){
        String value=normalize(input);
        if(value.isEmpty()||q==null)return false;
        // The canonical displayed answer must always be accepted, even
        // when an older content pack omitted it from its variant list.
        JSONArray options=q.optJSONArray("options");
        int correct=q.optInt("correct",-1);
        if(options!=null&&correct>=0&&correct<options.length()
            &&value.equals(normalize(options.optString(correct))))return true;
        for(String variant:strings(q.optJSONArray("vocabAnswers")))if(value.equals(normalize(variant)))return true;
        return false;
    }
    static int typedIndex(JSONObject q,String input){
        int correct=q.optInt("correct",-1);
        return accepts(q,input)?correct:(correct==0?1:0);
    }
    static String normalize(String s){
        if(s==null)return "";
        return java.text.Normalizer.normalize(s,java.text.Normalizer.Form.NFKC)
            .toLowerCase(Locale.ROOT).replace("’","'").replaceAll("\\p{Cf}+","")
            .replaceAll("[\\p{Z}\\s]+"," ").trim();
    }
}
