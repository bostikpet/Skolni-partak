package cz.skolnipartak.prototyp;

import org.json.*;

// check-source.sh generates the parent from the verified pre-refactor source.
final class BaselineTest extends Legacy0882 {
  public static void main(String[] args) throws Exception {
    new BaselineTest().compare();
  }

  void compare() throws Exception {
    String raw =
        new String(
            java.nio.file.Files.readAllBytes(java.nio.file.Paths.get("book-test-fixture.json")),
            "UTF-8");
    JSONObject a = uValidate(raw), b = Lessons.uValidate(raw);
    assert a.toString().equals(b.toString());
    uActive = uQuestions(a, null);
    assert uActive.size() == 600;
    original =
        new JSONObject()
            .put("schema", 1)
            .put("questions", new JSONObject())
            .put("history", new JSONArray());
    sSession = new JSONArray();
    long t = 1700000000000L;
    for (JSONObject q : uActive) {
      assert sFingerprint(q).equals(Lessons.sFingerprint(q));
      sSession.put(
          new JSONObject()
              .put("id", q.getString("id"))
              .put("fingerprint", sFingerprint(q))
              .put("day", sDay(t))
              .put("at", t)
              .put("ok", sSession.length() % 2 == 0)
              .put("difficulty", q.getInt("difficulty"))
              .put("chapterId", "test"));
    }
    for (int n = 0; n < 3; n++) {
      String expected =
          Statistics.merge(new JSONObject(original.toString()), new JSONArray(sSession.toString()));
      String actual = sMerge("pri");
      assert expected.equals(actual);
      original = sParse(actual);
      assert Statistics.sParse(actual).toString().equals(original.toString());
      t += (n == 0 ? 1 : -2) * 86400000L;
      for (int i = 0; i < sSession.length(); i++)
        sSession.getJSONObject(i).put("day", sDay(t)).put("at", t);
    }
    for (int cap = 0; cap < 101; cap++)
      for (int target = 1; target <= 3; target++)
        for (int mode = 0; mode <= 4; mode++)
          assert java.util.Arrays.equals(
              dQuotas(cap, mode, target), Quiz.dQuotas(cap, mode, target));
    System.out.println(
        "PASS "
            + uActive.size()
            + " question fingerprints, 3 statistics snapshots, 1515 quota comparisons");
  }
}
