package cz.skolnipartak.prototyp;

import java.util.*;
import org.json.*;

final class PageTest {
  static JSONObject pack(String subject, String... entries) throws Exception {
    JSONArray list = new JSONArray();
    for (int i = 0; i < entries.length; i += 2)
      list.put(new JSONObject().put("id", entries[i]).put("title", entries[i + 1]));
    return new JSONObject().put("grade", 6).put("subject", subject).put("chapters", list);
  }

  static void check(JSONObject pack, String text, String expected) throws Exception {
    WeekLinks link = new WeekLinks(pack.getString("subject"), WeekLinks.clean(text), null);
    List<JSONObject> result = TextbookPages.resolve(link, pack);
    assert result.size() == (expected == null ? 0 : 1)
            && (expected == null || expected.equals(result.get(0).getString("id")))
        : text;
  }

  public static void main(String[] args) throws Exception {
    JSONObject fyz = pack("fyz", "hmotnost", "Hmotnost", "hustota", "Hustota");
    check(fyz, "str. 32–37", "hmotnost");
    check(fyz, "str. 37–38", null);
    check(fyz, "str. 38", "hustota");
    check(fyz, "str. 37, 39", null);
    check(fyz, "Hustota str. 32", null);
    check(fyz, "Hmotnost str. 32", "hmotnost");
    check(fyz, "PS str. 32", null);
    check(fyz, "Exkurze str. 32", null);
    check(fyz.put("grade", 7), "Hmotnost", null);
    check(pack("fyz", "hmotnost", "Jiná látka"), "str. 32", null);
    check(pack("ang", "adjectives", "Stupňování přídavných jmen"), "book pg. 37", "adjectives");
    JSONObject mat = pack("mat", "zlomky", "Zlomky", "desetinna", "Desetinná čísla");
    check(mat, "str. 31", null);
    check(mat, "Uč. str. 31", "desetinna");
    check(mat, "Sbírka str. 31", "zlomky");
    JSONObject ces = pack("ces", "predpony", "Předpony s-, z-, vz-", "citba", "Čítanka Fraus");
    check(ces, "Uč. str. 42", "predpony");
    check(ces, "Čítanka str. 42", "citba");
    check(ces, "Čítanka str. 179", "citba");
    check(ces, "str. 42", null);
    check(ces, "Uč. str. 42–43", null);
    check(ces, "Čítanka učebnice str. 42", null);
    check(ces, "Zdvojené souhlásky na hranici předpony a kořene", null);
    check(pack("ces", "zdvojeni", "Zdvojené souhlásky"), "Zdvojené souhlásky na hranici předpony a kořene", "zdvojeni");
    String prefix = "Předpony s-/se, z-/ze-, vz-/vze- (str. 42–43)";
    check(pack("ces", "pravopis", "Pravopis – i/y, předpony"), prefix, null);
    check(pack("ces", "prefix", "Předpony s-, z-, vz-"), prefix, "prefix");
    System.out.println("PASS textbook pages, conflicting references, prefixes and grade");
  }
}
