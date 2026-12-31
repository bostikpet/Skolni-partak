package cz.skolnipartak.prototyp;

import java.util.*;
import org.json.*;

/** View over the original question objects: no new IDs, copies or statistics. */
final class Diktaty {
    static final String CHAPTER="ces-diktaty";
    static final String[] LETTERS={"b","l","m","p","s","v","z"};
    static final String[] OTHER={"sz-predpony","sz-predlozky","memne-zajmeno","memne-slova"};
    static final int SESSION_SIZE=20;
    private static final Map<String,String> LEGACY=new HashMap<>();
    static {
        // Stable references to prior questions, scoped to their original chapter.
        // The text and answers are supplied only by the installed content.
        LEGACY.put("pravopis/cj6-lex-3c102c31487821d","b");
        LEGACY.put("pravopis/cj6-lex-3b9ec9c2097a34d","b");
        LEGACY.put("pravopis/cj6-lex-5f0b13edb6f696d","b");
        LEGACY.put("pravopis/cj6-lex-789a132b65b9ebd","b");
        LEGACY.put("pravopis/cj6-lex-d3396ecb5e6005d","b");
        LEGACY.put("pravopis/cj6-lex-9534d0de57005bd","b");
        LEGACY.put("pravopis/cj6-lex-48e695e02beb92d","b");
        LEGACY.put("pravopis/cj6-lex-c7a726b585ae58d","b");
        LEGACY.put("pravopis/cj6-lex-52e8276b069614d","b");
        LEGACY.put("pravopis/cj6-lex-703a54743993f9d","b");
        LEGACY.put("pravopis/cj6-lex-4241bb3e982cbad","b");
        LEGACY.put("pravopis/cj6-lex-cfc3fabe00cdd8d","l");
        LEGACY.put("pravopis/cj6-lex-dd042dbcd3a50cd","l");
        LEGACY.put("pravopis/cj6-lex-e074a95f249cf2d","l");
        LEGACY.put("pravopis/cj6-lex-09c265ada04390d","l");
        LEGACY.put("pravopis/cj6-lex-5cc56fda690942d","l");
        LEGACY.put("pravopis/cj6-lex-dd8ee4b406fd7fd","l");
        LEGACY.put("pravopis/cj6-lex-c05525fc49b93dd","l");
        LEGACY.put("pravopis/cj6-lex-cd3eaa43c7feeed","l");
        LEGACY.put("pravopis/cj6-lex-a3f705e31dbe14d","l");
        LEGACY.put("pravopis/cj6-lex-a0bb24ea132365d","l");
        LEGACY.put("pravopis/cj6-lex-cab63e645dc1c3d","l");
        LEGACY.put("pravopis/cj6-lex-41d7b0b633fbf9d","l");
        LEGACY.put("pravopis/cj6-lex-ca9015d52715a8d","m");
        LEGACY.put("pravopis/cj6-lex-2d1c5b8cf7d0c9d","m");
        LEGACY.put("pravopis/cj6-lex-dbc40c6ff9c686d","m");
        LEGACY.put("pravopis/cj6-lex-e97e5dc1013010d","m");
        LEGACY.put("pravopis/cj6-lex-6a883c05319f94d","m");
        LEGACY.put("pravopis/cj6-lex-274f32e2db310bd","m");
        LEGACY.put("pravopis/cj6-lex-9ddfbe4317fd46d","m");
        LEGACY.put("pravopis/cj6-lex-303d4135f504efd","m");
        LEGACY.put("pravopis/cj6-lex-801a9b95ca71d4d","m");
        LEGACY.put("pravopis/cj6-lex-1ec9931421dc37d","m");
        LEGACY.put("pravopis/cj6-lex-13821c70423735d","m");
        LEGACY.put("pravopis/cj6-lex-f76e7183b6f6d7d","p");
        LEGACY.put("pravopis/cj6-lex-9bb6822ca5c8ecd","p");
        LEGACY.put("pravopis/cj6-lex-1dff5b0b789783d","p");
        LEGACY.put("pravopis/cj6-lex-323cc96997ec39d","p");
        LEGACY.put("pravopis/cj6-lex-46e795bdefd4eed","p");
        LEGACY.put("pravopis/cj6-lex-f895e4fec65a5dd","p");
        LEGACY.put("pravopis/cj6-lex-07ae38b93d8054d","p");
        LEGACY.put("pravopis/cj6-lex-295c0ca2997ae4d","p");
        LEGACY.put("pravopis/cj6-lex-a60cac8f15e324d","p");
        LEGACY.put("pravopis/cj6-lex-3d7dd889cd863dd","p");
        LEGACY.put("pravopis/cj6-lex-9585812da24b6dd","s");
        LEGACY.put("pravopis/cj6-lex-6cf55a9db3e473d","s");
        LEGACY.put("pravopis/cj6-lex-fa61f33b21ca38d","s");
        LEGACY.put("pravopis/cj6-lex-fc2e8dc61a7eefd","s");
        LEGACY.put("pravopis/cj6-lex-1ef3936edf3537d","s");
        LEGACY.put("pravopis/cj6-lex-5529a53cf74d8bd","s");
        LEGACY.put("pravopis/cj6-lex-4ef336d3d649fad","s");
        LEGACY.put("pravopis/cj6-lex-3b50f7e0bef51ad","s");
        LEGACY.put("pravopis/cj6-lex-f56318b2024160d","s");
        LEGACY.put("pravopis/cj6-lex-f32720c2dd3347d","s");
        LEGACY.put("pravopis/cj6-lex-98de6ddeb1513fd","v");
        LEGACY.put("pravopis/cj6-lex-19c2094045911ed","v");
        LEGACY.put("pravopis/cj6-lex-89a39e39b3d003d","v");
        LEGACY.put("pravopis/cj6-lex-1fe966d94ef972d","v");
        LEGACY.put("pravopis/cj6-lex-0a39788b06579ad","v");
        LEGACY.put("pravopis/cj6-lex-6edb8f827eca3cd","v");
        LEGACY.put("pravopis/cj6-lex-0771f6274b1d11d","v");
        LEGACY.put("pravopis/cj6-lex-e28cf07e986d33d","v");
        LEGACY.put("pravopis/cj6-lex-054bffac641f1cd","v");
        LEGACY.put("pravopis/cj6-lex-cf47002753dc20d","v");
        LEGACY.put("pravopis/cj6-lex-02e35606c53b15d","v");
        LEGACY.put("pravopis/cj6-lex-145ffca20eeeced","v");
        LEGACY.put("pravopis/cj6-lex-f2b4e30885acd4d","v");
        LEGACY.put("pravopis/cj6-lex-cb03dd9031accdd","z");
        LEGACY.put("pravopis/cj6-lex-76fa97ede7c970d","z");
        LEGACY.put("pravopis/cj6-lex-cec63d65608c3cd","z");
        LEGACY.put("pravopis/cj6-lex-a2882062c4a722d","z");
        LEGACY.put("pravopis/cj6-lex-7868c10409cf01d","z");
        LEGACY.put("g06-ces-pravopis-predlozky/cj6-mix-3812151c2d187d","sz-predlozky");
        LEGACY.put("g06-ces-pravopis-predlozky/cj6-mix-26d543ffe62fef","sz-predlozky");
        LEGACY.put("zajmena/ces3-zajmena-ja","memne-zajmeno");
    }
    static boolean isChapter(String subject,String chapter) {
        return "ces".equals(subject)&&CHAPTER.equals(chapter);
    }
    static JSONObject chapter(JSONObject pack,String id) {
        JSONArray cs=pack==null?null:pack.optJSONArray("chapters");
        for(int i=0;cs!=null&&i<cs.length();i++){
            JSONObject c=cs.optJSONObject(i);
            if(c!=null&&id.equals(c.optString("id")))return c;
        }
        return null;
    }
    static boolean available(JSONObject pack) {
        return pack!=null&&pack.optInt("grade")==6&&"ces".equals(pack.optString("subject"))&&chapter(pack,CHAPTER)!=null;
    }
    static Set<String> groups(String... ids){return new LinkedHashSet<>(Arrays.asList(ids));}
    static String group(String cid,JSONObject q) {
        if(q==null)return "";
        if(!CHAPTER.equals(cid))return LEGACY.getOrDefault(cid+"/"+q.optString("id"),"");
        JSONArray keywords=q.optJSONArray("keywords");
        Set<String> known=groups(LETTERS);known.addAll(groups(OTHER));
        String found="";
        for(int j=0;keywords!=null&&j<keywords.length();j++){
            String k=keywords.optString(j);
            if(!k.startsWith("diktaty-"))continue;
            String value=k.substring(8);
            if(!known.contains(value))continue;
            if(!found.isEmpty()&&!found.equals(value))return "";
            found=value;
        }
        return found;
    }
    static ArrayList<JSONObject> pool(JSONObject pack,Set<String> selected) {
        ArrayList<JSONObject> out=new ArrayList<>();
        if(!available(pack)||selected.isEmpty())return out;
        HashSet<String> seen=new HashSet<>();
        JSONArray cs=pack.optJSONArray("chapters");
        for(int i=0;i<cs.length();i++){
            JSONObject c=cs.optJSONObject(i);
            if(c==null)continue;
            JSONArray qs=c.optJSONArray("questions");
            for(int j=0;qs!=null&&j<qs.length();j++){
                JSONObject q=qs.optJSONObject(j);
                if(q!=null&&selected.contains(group(c.optString("id"),q))
                        &&seen.add(q.optString("id")))out.add(q);
            }
        }
        return out;
    }
    private static final List<String> ORDER=Arrays.asList("i","í","y","ý","s","z","vz","se","ze","mě","mně");
    static void order(List<Integer> indices,JSONArray opts) {
        indices.sort(Comparator.comparingInt(i->{int n=ORDER.indexOf(opts.optString(i));return n<0?ORDER.size():n;}));
    }
    static String planArea(String normalized) {
        if(normalized.matches(".* (vyjm|vyjmenovan[aey]) slov[a-z]* .*"))return "letters";
        if(normalized.contains(" me mne ")||normalized.contains(" mne me "))return "memne";
        if((normalized.contains(" predpon")||normalized.contains(" predloz"))&&normalized.contains(" s z "))return "sz";
        return "";
    }
    static boolean nounTopic(String normalized) {
        return (normalized.contains(" podstatna jmena ")||normalized.contains(" podst jmena "))&&
            (normalized.contains(" konkretni ")||normalized.contains(" abstraktni "));
    }
}
