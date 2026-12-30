package cz.skolnipartak.prototyp;

import static cz.skolnipartak.prototyp.JsonValues.*;
import static cz.skolnipartak.prototyp.Lessons.*;

import java.nio.charset.StandardCharsets;
import org.json.*;

final class Statistics {
  // Statistics schema 1; saved in the same preferences as existing results.
  static final int S_HISTORY_LIMIT = 500;
  // Mastery evidence is separate from the bounded subject history. No mastery score yet.
  static final int S_DAILY_LIMIT = 8;

  static String sKey(String id) {
    return "u3.stats." + id;
  }

  static JSONObject sParse(String raw) throws Exception {
    JSONObject o = bJson(raw.getBytes(StandardCharsets.UTF_8));
    if (o.getInt("schema") != 1) throw new JSONException("stats schema");
    JSONObject map = o.getJSONObject("questions");
    JSONArray history = o.getJSONArray("history");
    if (history.length() > S_HISTORY_LIMIT) throw new JSONException("stats history limit");
    java.util.Iterator<String> keys = map.keys();
    while (keys.hasNext()) {
      JSONObject r = map.getJSONObject(keys.next());
      r.getString("fingerprint");
      if (r.getLong("correct") < 0 || r.getLong("wrong") < 0)
        throw new JSONException("stats counts");
      if (r.has("review")) mDecode(r.getJSONObject("review"));
      if (r.has("daily")) {
        JSONArray a = r.getJSONArray("daily");
        long days = r.getLong("days"), yes = r.getLong("correctDays"), no = r.getLong("wrongDays");
        if (days < a.length()
            || a.length() < 1
            || a.length() > S_DAILY_LIMIT
            || yes < 0
            || no < 0
            || yes > days
            || no > days) throw new JSONException("stats days");
        String prev = "";
        for (int i = 0; i < a.length(); i++) {
          JSONObject d = a.getJSONObject(i);
          String day = d.getString("day");
          long c = d.getLong("correct"), w = d.getLong("wrong");
          if (!day.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")
              || day.compareTo(prev) <= 0
              || c < 0
              || w < 0
              || (c == 0 && w == 0)) throw new JSONException("stats day");
          prev = day;
        }
        if (!prev.equals(r.getString("lastDay"))) throw new JSONException("stats last day");
      }
    }
    return o;
  }

  static String sDay(long at) {
    java.text.SimpleDateFormat fmt =
        new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.ROOT);
    // Stable school-day boundary for ZS Necin, including daylight saving time.
    fmt.setTimeZone(java.util.TimeZone.getTimeZone("Europe/Prague"));
    return fmt.format(new java.util.Date(at));
  }

  static void sDaily(JSONObject r, JSONObject e) throws JSONException {
    String day = e.getString("day"), key = e.getBoolean("ok") ? "correct" : "wrong";
    JSONArray a = r.optJSONArray("daily");
    if (a == null) a = new JSONArray();
    String last = r.optString("lastDay", "");
    // If the device clock moves back, update a retained matching day only; never inflate lifetime
    // day counts.
    if (day.compareTo(last) < 0) {
      for (int i = 0; i < a.length(); i++) {
        JSONObject d = a.getJSONObject(i);
        if (!day.equals(d.getString("day"))) continue;
        if (d.getLong(key) == 0) r.put(key + "Days", r.optLong(key + "Days", 0) + 1L);
        d.put(key, d.getLong(key) + 1L);
        return;
      }
      return;
    }
    JSONObject d;
    if (a.length() == 0 || day.compareTo(last) > 0) {
      d = new JSONObject().put("day", day).put("correct", 0).put("wrong", 0);
      a.put(d);
      r.put("days", r.optLong("days", 0) + 1L).put("lastDay", day);
    } else d = a.getJSONObject(a.length() - 1);
    if (d.getLong(key) == 0) r.put(key + "Days", r.optLong(key + "Days", 0) + 1L);
    d.put(key, d.getLong(key) + 1L);
    r.put("correctDays", r.optLong("correctDays", 0)).put("wrongDays", r.optLong("wrongDays", 0));
    JSONArray recent = new JSONArray();
    for (int i = Math.max(0, a.length() - S_DAILY_LIMIT); i < a.length(); i++)
      recent.put(a.getJSONObject(i));
    r.put("daily", recent);
  }

  static int mDay(String day) throws Exception {
    java.text.SimpleDateFormat f =
        new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.ROOT);
    f.setLenient(false);
    f.setTimeZone(java.util.TimeZone.getTimeZone("UTC"));
    if (!day.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) throw new JSONException("review day");
    long n = f.parse(day).getTime() / 86400000L;
    if (n < 0 || n > 3000000L) throw new JSONException("review day range");
    return (int) n;
  }

  static int mToday() throws Exception {
    return mDay(sDay(System.currentTimeMillis()));
  }

  static SmartReview.State mDecode(JSONObject j) throws Exception {
    int stage = integer(j, "stage"), last = integer(j, "last"), due = integer(j, "due");
    boolean failed = j.getBoolean("failed");
    if (stage < 0
        || stage > 5
        || last < 0
        || last > 3000000
        || due > 3000030
        || due <= last
        || (failed && (stage != 0 || due != last + 1))
        || (!failed && stage == 0)) throw new JSONException("review state");
    return new SmartReview.State(stage, last, due, failed);
  }

  static JSONObject mEncode(SmartReview.State s) throws Exception {
    return new JSONObject()
        .put("stage", s.stage)
        .put("last", s.last)
        .put("due", s.due)
        .put("failed", s.failed);
  }

  static SmartReview.State mState(JSONObject r) throws Exception {
    if (r == null) return SmartReview.empty();
    if (r.has("review")) return mDecode(r.getJSONObject("review"));
    // Conservative migration: only actual retained daily evidence, never invent historical dates.
    SmartReview.State s = SmartReview.empty();
    JSONArray a = r.optJSONArray("daily");
    if (a != null)
      for (int i = 0; i < a.length(); i++) {
        JSONObject d = a.getJSONObject(i);
        s =
            SmartReview.answer(
                s, mDay(d.getString("day")), d.getLong("wrong") == 0 && d.getLong("correct") > 0);
      }
    return s;
  }

  static JSONObject mMatching(JSONObject q, JSONObject map) throws Exception {
    JSONObject r = map.optJSONObject(q.getString("id"));
    return r != null
            && sFingerprint(q).equals(r.optString("fingerprint"))
            && (r.optLong("correct") > 0 || r.optLong("wrong") > 0)
        ? r
        : null;
  }

  static long[] sTotals(java.util.ArrayList<JSONObject> qs, JSONObject map) throws Exception {
    return sTotals(qs, map, null);
  }

  static long[] sTotals(java.util.ArrayList<JSONObject> qs, JSONObject map, String type)
      throws Exception {
    long[] n = {0, 0, 0};
    for (JSONObject q : qs) {
      if (type != null && !type.equals(sQuestionType(q))) continue;
      JSONObject r = map.optJSONObject(q.optString("id"));
      if (r == null || !sFingerprint(q).equals(r.optString("fingerprint"))) continue;
      long yes = r.getLong("correct"), no = r.getLong("wrong");
      if (yes + no > 0) n[0]++;
      n[1] += yes;
      n[2] += no;
    }
    return n;
  }

  static String merge(JSONObject o, JSONArray sSession) throws Exception {
    JSONObject map = o.getJSONObject("questions");
    JSONArray history = o.getJSONArray("history");
    for (int i = 0; i < sSession.length(); i++) {
      JSONObject e = sSession.getJSONObject(i);
      String id = e.getString("id"), fp = e.getString("fingerprint");
      JSONObject r = map.optJSONObject(id);
      if (r == null || !fp.equals(r.optString("fingerprint")))
        r = new JSONObject().put("fingerprint", fp).put("correct", 0).put("wrong", 0);
      // A new question means no earlier recorded attempt for this exact fingerprint.
      boolean repeat = r.getLong("correct") > 0 || r.getLong("wrong") > 0;
      e.put("repeat", repeat);
      long now = e.getLong("at");
      if (!r.has("firstAt") && !repeat) r.put("firstAt", now);
      SmartReview.State review =
          SmartReview.answer(mState(r), mDay(e.getString("day")), e.getBoolean("ok"));
      r.put("review", mEncode(review));
      sDaily(r, e);
      String k = e.getBoolean("ok") ? "correct" : "wrong";
      r.put(k, r.getLong(k) + 1L)
          .put("at", Math.max(r.optLong("at", 0), now))
          .put("difficulty", e.getInt("difficulty"))
          .put("chapterId", e.getString("chapterId"))
          .put("questionType", e.optString("questionType", "text"));
      map.put(id, r);
      history.put(e);
    }
    JSONArray recent = new JSONArray();
    for (int i = Math.max(0, history.length() - S_HISTORY_LIMIT); i < history.length(); i++)
      recent.put(history.getJSONObject(i));
    o.put("history", recent);
    return o.toString();
  }
}
