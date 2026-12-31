package cz.skolnipartak.prototyp;
import java.util.*;
import org.json.*;

public final class DiktatyTest {
    static JSONObject q(String id,String tag,JSONArray opts)throws Exception {
        return new JSONObject().put("id",id).put("keywords",new JSONArray().put(tag))
            .put("options",opts).put("correct",0).put("difficulty",2);
    }
    static JSONObject chapter(String id,JSONObject... qs)throws Exception{
        JSONArray a=new JSONArray();for(JSONObject q:qs)a.put(q);
        return new JSONObject().put("id",id).put("questions",a);
    }
    static void yes(boolean condition){if(!condition)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        JSONArray opts=new JSONArray().put("ý").put("i").put("y").put("í");
        JSONObject old=q("cj6-lex-3c102c31487821d","pravopis",opts);
        JSONObject a=q("fixture-b","diktaty-b",opts), b=q("fixture-l","diktaty-l",opts);
        JSONObject other=q("fixture-memne","diktaty-memne-slova",new JSONArray().put("mně").put("mě"));
        JSONObject pack=new JSONObject().put("grade",6).put("subject","ces").put("chapters",
            new JSONArray().put(chapter("pravopis",old)).put(chapter(Diktaty.CHAPTER,a,b,other)));
        yes(Diktaty.available(pack));yes(!Diktaty.available(null));
        yes(Diktaty.pool(pack,Diktaty.groups("b")).equals(Arrays.asList(old,a)));
        yes(Diktaty.pool(pack,Diktaty.groups("l")).equals(Arrays.asList(b)));
        yes(Diktaty.pool(pack,Diktaty.groups("b","l")).size()==3);
        yes(Diktaty.pool(pack,Diktaty.groups("memne-slova")).equals(Arrays.asList(other)));
        yes(Diktaty.pool(pack,Diktaty.groups()).isEmpty());
        List<Integer> indices=new ArrayList<>(Arrays.asList(0,1,2,3));
        Diktaty.order(indices,opts);yes(indices.equals(Arrays.asList(1,3,2,0)));
        yes(a.optInt("correct")==0&&"ý".equals(opts.optString(0)));
        yes("letters".equals(Diktaty.planArea(WeekLinks.clean("Vyjm. slova – opakování; Podst. jména konkrétní/abstraktní"))));
        yes(Diktaty.nounTopic(WeekLinks.clean("Podstatná jména konkrétní/abstraktní")));yes(Diktaty.nounTopic(WeekLinks.clean("Podst. jména konkrétní/abstraktní")));
        yes(!Diktaty.nounTopic(WeekLinks.clean("Podstatná jména")));
        yes("sz".equals(Diktaty.planArea(WeekLinks.clean("Předpony s/z/vz"))));
        yes("memne".equals(Diktaty.planArea(WeekLinks.clean("mě/mně"))));
        yes(Diktaty.planArea(WeekLinks.clean("Diktát, str. 42 cv. 6")).isEmpty());
        System.out.println("PASS Diktaty: selection, original IDs, fixed options, safe plan routing");
    }
}
