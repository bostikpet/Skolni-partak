package cz.skolnipartak.prototyp;

import java.nio.file.*;
import java.util.*;
import org.json.*;

final class ContentAudit {
  static List<JSONObject> lookup(JSONObject pack, String text) throws Exception {
    return TextbookPages.resolve(
        new WeekLinks(pack.getString("subject"), WeekLinks.clean(text), null), pack);
  }

  public static void main(String[] args) throws Exception {
    Map<String, JSONObject> packs = new HashMap<>();
    int ranges = 0, pages = 0;
    for (String id : args) {
      JSONObject pack = Lessons.uValidate(Files.readString(Paths.get(id + ".json")));
      if (!pack.getString("subject").equals(id)) throw new IllegalArgumentException("subject");
      packs.put(id, pack);
      for (String[] book : TextbookPages.BOOKS) {
        if (!id.equals(book[0])) continue;
        if (id.equals("ces") && pack.optInt("version") < 3) continue;
        String label = book[1].equals("8071961124") ? "Sbírka str. " : "Uč. str. ";
        if (book[1].equals("8072382489")) label = "Čítanka str. ";
        int previous = 0;
        for (int i = 2; i < book.length; i++) {
          String[] parts = book[i].split(" ");
          String[] pair = parts[0].split("-");
          int start = Integer.parseInt(pair[0]), end = Integer.parseInt(pair[1]);
          if (start <= previous || start > end)
            throw new IllegalArgumentException("overlapping ranges");
          previous = end;
          for (int p = start; p <= end; p++) {
            List<JSONObject> found = lookup(pack, label + p);
            if (found.size() != 1 || !found.get(0).getString("id").equals(parts[1]))
              throw new IllegalArgumentException("unresolved " + book[1] + " " + parts[0]);
            pages++;
          }
          ranges++;
        }
      }
    }
    System.out.println("PASS schema, ranges=" + ranges + ", pages=" + pages);
    if (Files.exists(Paths.get("rows.tsv"))) {
      int[] counts = new int[4];
      for (String line : Files.readAllLines(Paths.get("rows.tsv"))) {
        String[] parts = line.split("\\t", 2);
        JSONObject pack = packs.get(parts[0]);
        if (pack == null) continue;
        String text = WeekLinks.clean(parts[1]);
        if (!WeekLinks.lesson(text)) {
          counts[3]++;
          continue;
        }
        List<JSONObject> found = lookup(pack, parts[1]);
        counts[Math.min(found.size(), 2)]++;
        if ("ces".equals(parts[0])
            && text.contains(" predpon")
            && found.stream().anyMatch(c -> "pravopis".equals(c.optString("id"))))
          throw new IllegalArgumentException("prefix regression");
      }
      System.out.println("Rows [fallback, single, multiple, inactive] " + Arrays.toString(counts));
    }
  }
}
