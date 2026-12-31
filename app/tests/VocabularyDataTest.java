package cz.skolnipartak.prototyp;
import java.util.*;
import org.json.*;

public class VocabularyDataTest {
    static JSONObject q(String id,String suffix,boolean typed)throws Exception{
        return new JSONObject().put("id",id+"-"+suffix).put("vocabId",id).put("vocabTyped",typed).put("vocabAnswers",new JSONArray().put("a test"));
    }
    public static void main(String[] args)throws Exception{
        JSONObject pack=new JSONObject().put("grade",6).put("subject","ang");
        JSONObject entries=new JSONObject().put("test-a",new JSONObject().put("english","a test").put("czech","zkouška"))
            .put("test-b",new JSONObject().put("english","a pen").put("czech","pero"));
        JSONObject groups=new JSONObject().put("3C",new JSONObject().put("title","3C").put("exact",false).put("members",new JSONArray().put("test-a")))
            .put("4A",new JSONObject().put("title","4A").put("exact",true).put("members",new JSONArray().put("test-a").put("test-b")));
        JSONObject cat=new JSONObject().put("schema",1).put("groups",groups).put("entries",entries)
            .put("pages",new JSONObject().put("40",new JSONArray().put("3C")))
            .put("chapterViews",new JSONObject().put("adjectives",new JSONArray().put("4A")));
        pack.put("schoolVocabulary",cat).put("chapters",new JSONArray().put(new JSONObject().put("id",VocabularyData.CHAPTER)
            .put("questions",new JSONArray().put(q("test-a","en",false)).put(q("test-a","cs",true)).put(q("test-b","en",false)))));
        VocabularyData.validate(pack);
        assert VocabularyData.available(pack);
        assert VocabularyData.resolve(pack,"TEST vocabulary 3C").status==VocabularyScope.Status.PARTIAL;
        assert VocabularyData.resolve(pack,"Vocabulary str. 40").status==VocabularyScope.Status.PARTIAL;
        assert VocabularyData.resolve(pack,"vocab 4A").status==VocabularyScope.Status.EXACT;
        assert VocabularyData.resolve(pack,"vocab 4B").status==VocabularyScope.Status.UNAVAILABLE;
        VocabularyScope.Result subset=VocabularyData.resolve(pack,"vocab 4A + 4B");
        assert subset.status==VocabularyScope.Status.PARTIAL&&subset.groups.equals(Collections.singleton("4A"));
        Set<String> selected=new LinkedHashSet<>(Arrays.asList("3C","4A"));
        assert VocabularyData.pool(pack,selected).size()==3;
        assert VocabularyData.pool(pack,Collections.singleton("3C")).size()==2;
        assert VocabularyData.chapterGroups(pack,"adjectives").equals(Collections.singleton("4A"));
        JSONObject typed=q("test-a","cs",true);
        assert VocabularyData.accepts(typed," A   test ");
        assert !VocabularyData.accepts(typed,"a tes");
        typed.put("options",new JSONArray().put("a test").put("other")).put("correct",0);
        typed.put("vocabAnswers",new JSONArray().put("another test"));
        assert VocabularyData.typedIndex(typed,"A\u00a0test\u200b")==0;
        assert VocabularyData.typedIndex(typed,"another test")==0;
        assert VocabularyData.typedIndex(typed,"a tset")==1;
        assert VocabularyData.typedIndex(typed,"other")==1;
        groups.getJSONObject("3C").getJSONArray("members").put("not-in-bank");
        try{VocabularyData.validate(pack);throw new AssertionError("dangling membership");}catch(JSONException expected){}
        System.out.println("PASS textbook vocabulary pool, shared IDs, partial page, spelling and validation");
    }
}
