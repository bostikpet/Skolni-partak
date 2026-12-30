package cz.skolnipartak.prototyp;

import java.io.*;
import java.util.*;
import org.json.*;

final class ModulesTest {
  public static void main(String[] args) throws Exception {
    String raw =
        new String(
            java.nio.file.Files.readAllBytes(java.nio.file.Paths.get("book-test-fixture.json")),
            "UTF-8");
    JSONObject book = Lessons.uValidate(raw);
    ArrayList<JSONObject> pool = Quiz.uQuestions(book, "mekkysi");
    assert pool.size() == 31;
    ArrayList<JSONObject> sample = new ArrayList<>(pool.subList(0, 4));
    Quiz.missedFirst(sample, new HashSet<>(Arrays.asList(
        pool.get(1).getString("id"), pool.get(3).getString("id"))));
    assert sample.equals(Arrays.asList(pool.get(1), pool.get(3), pool.get(0), pool.get(2)));
    assert Quiz.uQuestions(book, "missing").isEmpty();
    for (int count = 1; count <= 31; count++) {
      ArrayList<JSONObject> chosen = Quiz.dSelect(pool, count, Quiz.D_MIXED, 2);
      assert chosen.size() == count && new HashSet<>(chosen).size() == count;
    }
    for (JSONObject x : Quiz.dSelect(pool, 10, 1, 1)) assert x.getInt("difficulty") == 1;
    assert Quiz.dTarget(new long[] {0, 0, 5, 0}, new long[] {0, 0, 4, 0}) == 3;
    int[] sparse={0,3,8,8};
    assert Quiz.dTarget(new long[] {0,0,0,0},new long[] {0,0,0,0},sparse)==1;
    assert Quiz.dTarget(new long[] {0,2,0,0},new long[] {0,2,0,0},sparse)==1;
    assert Quiz.dTarget(new long[] {0,3,0,0},new long[] {0,3,0,0},sparse)==2;
    assert Quiz.dTarget(new long[] {0,3,5,0},new long[] {0,3,2,0},sparse)==1;
    assert Quiz.dTarget(new long[] {0,3,5,0},new long[] {0,3,5,0},sparse)==3;
    JSONObject q = pool.get(0);
    String id = q.getString("id"), fp = Lessons.sFingerprint(q);
    assert Statistics.sKey("pri").equals("u3.stats.pri");
    JSONObject stats =
        new JSONObject()
            .put("schema", 1)
            .put("questions", new JSONObject())
            .put("history", new JSONArray());
    JSONArray events = new JSONArray();
    for (int i = 0; i < 501; i++) {
      long at = 1700000000000L + i * 86400000L;
      events.put(
          new JSONObject()
              .put("id", id)
              .put("fingerprint", fp)
              .put("at", at)
              .put("day", Statistics.sDay(at))
              .put("ok", i > 0)
              .put("difficulty", 1)
              .put("chapterId", "mekkysi"));
    }
    stats = Statistics.sParse(Statistics.merge(stats, events));
    assert stats.getJSONArray("history").length() == 500;
    JSONObject map = stats.getJSONObject("questions");
    assert Statistics.mMatching(q, map).getJSONArray("daily").length() == 8;
    assert Arrays.equals(Statistics.sTotals(pool, map), new long[] {1, 500, 1});
    q.put("question", "Nové znění");
    assert Statistics.mMatching(q, map) == null;
    JSONObject chapters = book.getJSONArray("chapters").getJSONObject(0);
    book.getJSONArray("chapters").put(chapters);
    try {
      Lessons.uValidate(book.toString());
      throw new AssertionError("duplicate chapter");
    } catch (JSONException expected) {
      assert expected.getMessage().equals("chapter id");
    }
    ByteArrayOutputStream out = new ByteArrayOutputStream();
    PlanSource.copyLimit(new ByteArrayInputStream(new byte[5]), out, 5);
    assert out.size() == 5;
    try {
      PlanSource.copyLimit(new ByteArrayInputStream(new byte[6]), out, 5);
      throw new AssertionError("limit");
    } catch (IOException expected) {
    }
    WeekPosition pos = new WeekPosition(new File("test"), 3, 2f, 4f, 5f);
    assert pos.index == 3 && pos.zoom == 2f && pos.x == 4f && pos.y == 5f;
    System.out.println("PASS quiz, content, stats, plan limits and reader position");
  }
}
