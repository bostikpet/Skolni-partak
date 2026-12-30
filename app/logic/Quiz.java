package cz.skolnipartak.prototyp;

import org.json.*;

final class Quiz {
  // Stable partition after smart selection. Keep the chosen questions and level quotas.
  static void missedFirst(java.util.List<JSONObject> selected, java.util.Set<String> missed) {
    if (missed.isEmpty()) return;
    java.util.Collections.sort(selected, (a, b) ->
        Boolean.compare(missed.contains(b.optString("id")), missed.contains(a.optString("id"))));
  }

  static java.util.ArrayList<JSONObject> uQuestions(JSONObject p, String cid) {
    java.util.ArrayList<JSONObject> out = new java.util.ArrayList<>();
    if (p == null) return out;
    JSONArray cs = p.optJSONArray("chapters");
    for (int k = 0; k < cs.length(); k++) {
      JSONObject c = cs.optJSONObject(k);
      if (cid == null || cid.equals(c.optString("id"))) {
        JSONArray qs = c.optJSONArray("questions");
        for (int j = 0; j < qs.length(); j++) out.add(qs.optJSONObject(j));
      }
    }
    return out;
  }

  static final int D_MIXED = 0, D_AUTO = 4;

  static String dLabel(int d) {
    return d == 1
        ? "Lehká"
        : d == 2 ? "Střední" : d == 3 ? "Těžká" : d == D_AUTO ? "Automatická" : "Smíšená";
  }

  static int dTarget(long[] n, long[] yes) {
    return dTarget(n,yes,new int[] {0,5,5,5});
  }

  static int dTarget(long[] n,long[] yes,java.util.List<JSONObject> pool) {
    int[] available=new int[4];
    for(JSONObject question:pool) available[question.optInt("difficulty")]++;
    return dTarget(n,yes,available);
  }

  // With a small chapter, require all available distinct questions rather than
  // a permanently impossible five. Correct evidence never counts duplicates.
  static int dTarget(long[] n,long[] yes,int[] available) {
    boolean[] enough=new boolean[4];
    for(int i=1;i<=3;i++) enough[i]=available[i]>0 && n[i]>=Math.min(5,available[i]);
    if (enough[2]) {
      if (yes[2] * 100 < n[2] * 60) return 1;
      if (yes[2] * 100 < n[2] * 80) return 2;
      return enough[3] && yes[3] * 100 < n[3] * 60 ? 2 : 3;
    }
    if (enough[3] && yes[3] * 100 >= n[3] * 80) return 3;
    return enough[1] && yes[1] * 100 >= n[1] * 80 ? 2 : 1;
  }

  static int[] dQuotas(int cap, int choice, int target) {
    int a, b;
    if (choice == D_MIXED) {
      a = 4;
      b = 4;
    } else if (target == 1) {
      a = 6;
      b = 3;
    } else if (target == 2) {
      a = 2;
      b = 6;
    } else {
      a = 1;
      b = 3;
    }
    // Largest remainder allocation, with deterministic tie breaking.
    int[] weight = {a, b, 10 - a - b}, out = new int[3], rest = new int[3];
    int sum = 0;
    for (int i = 0; i < 3; i++) {
      out[i] = cap * weight[i] / 10;
      rest[i] = cap * weight[i] % 10;
      sum += out[i];
    }
    while (sum < cap) {
      int k = 0;
      for (int i = 1; i < 3; i++) if (rest[i] > rest[k]) k = i;
      out[k]++;
      rest[k] = -1;
      sum++;
    }
    return out;
  }

  static java.util.ArrayList<JSONObject> dSelect(
      java.util.ArrayList<JSONObject> pool, int cap, int choice, int target) {
    java.util.ArrayList<JSONObject> out = new java.util.ArrayList<>();
    java.util.ArrayList<java.util.ArrayList<JSONObject>> bins = new java.util.ArrayList<>();
    for (int i = 0; i < 3; i++) bins.add(new java.util.ArrayList<JSONObject>());
    for (JSONObject q : pool) bins.get(q.optInt("difficulty") - 1).add(q);
    if (choice >= 1 && choice <= 3) {
      java.util.ArrayList<JSONObject> b = bins.get(choice - 1);
      out.addAll(b.subList(0, Math.min(cap, b.size())));
      return out;
    }
    int[] quotas = dQuotas(cap, choice, target);
    int[] taken = new int[3];
    for (int i = 0; i < 3; i++) {
      java.util.ArrayList<JSONObject> b = bins.get(i);
      taken[i] = Math.min(quotas[i], b.size());
      out.addAll(b.subList(0, taken[i]));
    }
    int preferred = choice == D_MIXED ? 2 : target;
    while (out.size() < cap) {
      int best = -1;
      for (int i = 0; i < 3; i++)
        if (taken[i] < bins.get(i).size()
            && (best < 0 || Math.abs(i + 1 - preferred) < Math.abs(best + 1 - preferred))) best = i;
      if (best < 0) break;
      out.add(bins.get(best).get(taken[best]++));
    }
    java.util.Collections.shuffle(out);
    return out;
  }
}
