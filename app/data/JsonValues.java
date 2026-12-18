package cz.skolnipartak.prototyp;

import java.nio.charset.StandardCharsets;
import org.json.*;

final class JsonValues {
  static int integer(JSONObject o, String key) throws JSONException {
    Object v = o.get(key);
    if (!(v instanceof Integer) && !(v instanceof Long)) throw new JSONException("number");
    long n = ((Number) v).longValue();
    if (n < 0 || n > Integer.MAX_VALUE) throw new JSONException("range");
    return (int) n;
  }

  static String checked(Object v, int max) throws JSONException {
    if (!(v instanceof String)) throw new JSONException("text");
    String s = ((String) v).trim();
    if (s.isEmpty() || s.length() > max) throw new JSONException("text length");
    return s;
  }

  static String bHash(byte[] bytes) throws Exception {
    byte[] hash = java.security.MessageDigest.getInstance("SHA-256").digest(bytes);
    StringBuilder s = new StringBuilder();
    for (byte b : hash) s.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
    return s.toString();
  }

  static JSONObject bJson(byte[] bytes) throws JSONException {
    JSONTokener t = new JSONTokener(new String(bytes, StandardCharsets.UTF_8));
    Object x = t.nextValue();
    if (!(x instanceof JSONObject) || t.nextClean() != 0) throw new JSONException("Neplatný JSON");
    return (JSONObject) x;
  }
}
