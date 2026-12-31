package cz.skolnipartak.prototyp;

import static cz.skolnipartak.prototyp.JsonValues.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import org.json.*;

final class Lessons {
  static final String[][] SUBJECTS = {
    {"ces", "Český jazyk", "5"},
    {"mat", "Matematika", "5"},
    {"ang", "Anglický jazyk", "3"},
    {"dej", "Dějepis", "2"},
    {"fyz", "Fyzika", "1"},
    {"pri", "Přírodopis", "2"},
    {"zem", "Zeměpis", "1"},
    {"inf", "Informatika", "1"}
  };
  static final String ATLAS_SUBJECT = "pri_atlas";

  static String uTitle(String id) {
    if (ATLAS_SUBJECT.equals(id)) return "Obrázkové poznávačky – Měkkýši";
    for (String[] s : SUBJECTS) if (s[0].equals(id)) return s[1];
    return null;
  }

  static String uId(Object x) throws JSONException {
    String s = checked(x, 100);
    if (!s.equals(x) || !s.matches("[a-z0-9][a-z0-9_-]{0,99}")) throw new JSONException("id");
    return s;
  }

  static boolean known(String[][] subjects,String id) {
    for (String[] row:subjects) if (row[0].equals(id)) return true;
    return false;
  }

  static void uWords(JSONObject o) throws JSONException {
    JSONArray a = o.getJSONArray("keywords");
    if (a.length() < 1 || a.length() > 100) throw new JSONException("keywords");
    for (int k = 0; k < a.length(); k++) checked(a.get(k), 120);
  }

  static JSONObject uValidate(String raw) throws JSONException {
    return uValidate(raw,6,SUBJECTS);
  }

  static JSONObject uValidate(String raw,int grade,String[][] subjects) throws JSONException {
    if (raw.length() > U_LIMIT) throw new JSONException("limit");
    if (raw.startsWith("\ufeff")) raw = raw.substring(1);
    JSONTokener tok = new JSONTokener(raw);
    Object root = tok.nextValue();
    if (!(root instanceof JSONObject) || tok.nextClean() != 0) throw new JSONException("root");
    JSONObject p = (JSONObject) root;
    if (p.has("media")) throw new JSONException("Obrazky vyzaduji novejsi verzi aplikace");
    if (integer(p, "schema") != 2
        || integer(p, "grade") != grade
        || integer(p, "version") < 1
        || !known(subjects,uId(p.get("subject")))) throw new JSONException("schema");
    checked(p.get("title"), 150);
    checked(p.get("source"), 2000);
    JSONArray cs = p.getJSONArray("chapters");
    if (cs.length() < 1 || cs.length() > 500) throw new JSONException("chapters");
    HashSet<String> ci = new HashSet<>(), qi = new HashSet<>();
    int total = 0;
    for (int k = 0; k < cs.length(); k++) {
      JSONObject c = cs.getJSONObject(k);
      if (!ci.add(uId(c.get("id")))) throw new JSONException("chapter id");
      checked(c.get("title"), 150);
      uWords(c);
      uConceptIds(c);
      if (c.has("lessonMedia"))
        throw new JSONException("Obrazkove ucivo vyzaduje novejsi verzi aplikace");
      JSONArray l = c.getJSONArray("lesson");
      if (l.length() < 1 || l.length() > 100) throw new JSONException("lesson");
      for (int j = 0; j < l.length(); j++) checked(l.get(j), 12000);
      JSONArray qs = c.getJSONArray("questions");
      if (qs.length() < 1 || (total += qs.length()) > 6000) throw new JSONException("count");
      for (int j = 0; j < qs.length(); j++) {
        JSONObject q = qs.getJSONObject(j);
        if (!qi.add(uId(q.get("id")))) throw new JSONException("question id");
        checked(q.get("question"), 1000);
        checked(q.get("explanation"), 3000);
        uWords(q);
        uTextOnlyQuestion(q);
        int d = integer(q, "difficulty");
        if (d < 1 || d > 3) throw new JSONException("difficulty");
        JSONArray opts = q.getJSONArray("options");
        if (opts.length() < 2 || opts.length() > 5 || integer(q, "correct") >= opts.length())
          throw new JSONException("options");
        HashSet<String> os = new HashSet<>();
        for (int z = 0; z < opts.length(); z++)
          if (!os.add(checked(opts.get(z), 600).toLowerCase(java.util.Locale.ROOT)))
            throw new JSONException("duplicate option");
      }
    }
    if (p.has("pages")) {
      checked(p.get("edition"), 120);
      JSONArray pages = p.getJSONArray("pages");
      int previous = 0;
      for (int i=0;i<pages.length();i++) {
        JSONObject row = pages.getJSONObject(i);
        int start=integer(row,"start"), end=integer(row,"end");
        if(start<=previous||start>end||end>999||!ci.contains(uId(row.get("chapter"))))
          throw new JSONException("Neplatná vazba strany");
        previous=end;
      }
    }
    VocabularyData.validate(p);
    return p;
  }

  static void uConceptIds(JSONObject item) throws JSONException {
    if (!item.has("conceptIds")) return;
    JSONArray a = item.getJSONArray("conceptIds");
    if (a.length() > 50) throw new JSONException("conceptIds");
    HashSet<String> seen = new HashSet<>();
    for (int i = 0; i < a.length(); i++)
      if (!seen.add(uId(a.get(i)))) throw new JSONException("duplicate concept id");
  }

  static void uTextOnlyQuestion(JSONObject q) throws JSONException {
    if ((q.has("questionType") && !"text".equals(q.get("questionType")))
        || q.has("promptMediaId")
        || q.has("optionMediaIds"))
      throw new JSONException("Obrazkove otazky vyzaduji novejsi verzi aplikace");
    uConceptIds(q);
  }

  static String sQuestionType(JSONObject q) {
    return q.optString("questionType", "text");
  }

  static String sFingerprint(JSONObject q) throws Exception {
    JSONArray a = new JSONArray();
    a.put(q.getString("question"));
    a.put(q.getJSONArray("options"));
    a.put(q.getInt("correct"));
    // Keep exactly the original fingerprint for legacy text questions. Media IDs must be
    // immutable/versioned.
    if (!"text".equals(sQuestionType(q)) || q.has("promptMediaId")) {
      a.put(sQuestionType(q));
      a.put(q.optString("promptMediaId", ""));
      if ("image_choice".equals(sQuestionType(q))) a.put(q.getJSONArray("optionMediaIds"));
    }
    return bHash(a.toString().getBytes(StandardCharsets.UTF_8));
  }

  static final int U_LIMIT = 16 * 1024 * 1024;

  static android.util.AtomicFile file(File root, String id) {
    return new android.util.AtomicFile(new File(root, "ucivo2-" + id + ".json"));
  }

  static JSONObject load(android.util.AtomicFile file, String id) throws Exception {
    JSONObject p = uValidate(new String(file.readFully(), StandardCharsets.UTF_8));
    if (!id.equals(p.optString("subject"))) throw new JSONException("subject");
    return p;
  }

  static void save(android.util.AtomicFile af, JSONObject p) throws IOException {
    FileOutputStream o = af.startWrite();
    try {
      o.write(p.toString().getBytes(StandardCharsets.UTF_8));
      af.finishWrite(o);
    } catch (IOException | RuntimeException e) {
      af.failWrite(o);
      throw e;
    }
  }
}
