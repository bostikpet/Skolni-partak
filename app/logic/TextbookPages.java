package cz.skolnipartak.prototyp;

import java.util.*;
import java.util.regex.*;
import org.json.*;

// Conservative crosswalk for the photographed editions in grade 6, ZŠ Nečín.
// A range denotes one topic, not a claim that the lesson covers every exercise.
final class TextbookPages {
  // subject, ISBN, inclusive pages, chapter ID, required normalized title fragment
  static final String[][] BOOKS = {
    {
      "ces",
      "8072353314",
      "7-15 jazyk cestina",
      "16-19 zvuk parove",
      "20-20 projev zvukova",
      "21-25 projev zvukova",
      "26-31 odvozovani odvozovani",
      "32-35 stavba stavba",
      "36-38 stridani stridani",
      "39-40 zdvojeni zdvojene",
      "41-41 skupiny be",
      "42-42 predpony predpony",
      "43-43 predlozky predlozky",
      "44-49 pravopis pravopis",
      "50-53 druhy slovni",
      "54-64 podstatna podstatna",
      "65-79 pridavna pridavna",
      "80-93 zajmena zajmena",
      "94-97 cislovky cislovky",
      "98-103 slovesa slovesa",
      "104-106 skladba skladba",
      "107-109 shoda shoda",
      "110-126 skladba skladba",
      "127-129 rec prima",
      "130-141 vypravovani vypravovani",
      "142-148 popis popis",
      "149-153 postup popis",
      "154-157 popis popis",
      "158-163 cteni cteni",
      "164-165 media encyklopedicka",
    },
    {
      "ces",
      "8072382489",
      "9-53 citba citanka",
      "54-126 citba citanka",
      "127-204 citba citanka",
      "205-217 literatura literarni",
    },
    {
      "fyz",
      "9788072355563",
      "7-10 latky latky",
      "12-20 delka delka",
      "21-24 obsah obsah",
      "25-31 objem objem",
      "32-37 hmotnost hmotnost",
      "38-44 hustota hustota",
      "45-54 teplota teplota",
      "55-61 cas cas"
    },
    {
      "pri",
      "9788072355761",
      "8-11 zivot zivota",
      "16-18 bunka bunka",
      "19-21 viry-bakterie bakterie",
      "22-23 prvoci prvoci",
      "24-25 zahavci zahavci",
      "26-28 plostenci plostenci",
      "29-29 hlistice hlistice",
      "30-34 mekkysi mekkysi",
      "35-35 krouzkovci krouzkovci",
      "36-45 clenovci clenovci",
      "46-69 hmyz hmyz",
      "73-73 rostliny rostlin",
      "78-84 rasy-mechy rasy",
      "87-91 kapradiny kapradiny",
      "92-101 nahosemenne nahosemenne",
      "102-109 houby houby",
      "110-111 lisejniky lisejniky"
    },
    {
      "dej",
      "8072353373",
      "8-10 prameny prameny",
      "11-18 cas casova",
      "23-26 paleolit lovci",
      "27-31 neolit zemedelci",
      "32-32 bronz bronzova",
      "33-34 zelezo zelezna",
      "35-38 kelti keltove",
      "47-55 mezopotamie mezopotamie",
      "59-70 egypt egypt",
      "72-78 recko_pocatky recka",
      "79-82 polis atheny",
      "86-89 alexandr alexandr",
      "90-98 recko_kultura kultura",
      "101-105 rim_republika republika",
      "106-116 rim_expanz expanze",
      "117-121 rim_cisar cisarstvi",
      "124-129 rim_cisar cisarstvi",
      "130-136 rim_kultura kultura",
      "137-140 indie indie",
      "141-143 cina cina"
    },
    {
      "zem",
      "9788076000285",
      "5-10 zem-vesmir vesmir",
      "11-16 zem-planety slunecni",
      "18-21 zem-mesic mesic",
      "23-26 zem-mapy globus",
      "34-39 zem-pohyby pohyby",
      "41-43 zem-cas cas",
      "49-60 zem-mapy mapy"
    },
    {
      "ang",
      "9780194255745",
      "8-9 pronouns-frequency cetnost",
      "10-11 can can",
      "16-17 present-continuous prubehovy",
      "24-25 pronouns-frequency zajmena",
      "36-39 adjectives stupnovani",
      "48-49 adjectives stupnovani",
      "52-53 past-simple minuly",
      "62-67 past-simple minuly",
      "74-75 present-contrast rozdil",
      "76-77 past-simple minuly"
    },
    {
      "mat",
      "8071960667",
      "27-29 zlomky zlomky",
      "30-33 desetinna desetinna",
      "34-35 operace operace",
      "49-49 jednotky-data jednotek",
      "53-55 jednotky-data jednotek",
      "60-65 telesa krychle"
    },
    {
      "mat",
      "8071961124",
      "31-31 zlomky zlomky",
      "32-33 desetinna desetinna",
      "34-37 operace operace",
      "52-53 jednotky-data jednotek",
      "56-57 jednotky-data jednotek",
      "60-63 telesa krychle",
      "69-75 desetinna desetinna",
      "76-81 operace operace",
      "85-91 jednotky-data jednotek",
      "92-98 operace operace",
      "105-114 delitelnost delitelnost",
      "115-117 nsn-nsd delitel",
      "123-133 uhly uhly",
      "134-141 soumernost soumernost",
      "142-152 trojuhelniky trojuhelniky",
      "158-165 telesa krychle",
      "166-170 jednotky-data jednotek"
    }
  };

  private static final Pattern PAGE =
      Pattern.compile("\\b(?:str|strana|strany|pg|page|pages) (\\d{1,3})(?: (\\d{1,3}))?(?= )");

  static List<JSONObject> resolve(WeekLinks link,JSONObject pack,Grade scope) {
    if(pack==null||scope.number!=pack.optInt("grade")||scope.title(link.subject)==null
        ||!link.subject.equals(pack.optString("subject"))||!WeekLinks.lesson(link.text))
      return Collections.emptyList();
    JSONArray pages=pack.optJSONArray("pages");
    if(scope.legacy()&&pages==null)return resolve(link,pack);
    Matcher ref=PAGE.matcher(link.text);
    if(!ref.find())return link.find(pack,null);
    if(pages==null||link.text.matches(".* (ps|workbook|wb|sesit|atlas|sbirka|citanka) .*"))
      return Collections.emptyList();
    int from=Integer.parseInt(ref.group(1)),to=ref.group(2)==null?from:Integer.parseInt(ref.group(2));
    String rest=link.text.substring(0,ref.start())+link.text.substring(ref.end());
    if(from>to||ref.find()||rest.matches(".*[0-9].*"))return Collections.emptyList();
    for(int i=0;i<pages.length();i++){
      JSONObject row=pages.optJSONObject(i);
      if(row==null||from<row.optInt("start")||to>row.optInt("end"))continue;
      JSONArray chapters=pack.optJSONArray("chapters");
      for(int j=0;chapters!=null&&j<chapters.length();j++){
        JSONObject chapter=chapters.optJSONObject(j);
        if(chapter!=null&&row.optString("chapter").equals(chapter.optString("id")))
          return Collections.singletonList(chapter);
      }
    }
    return Collections.emptyList();
  }

  static List<JSONObject> resolve(WeekLinks link, JSONObject pack) {
    String subject = link.subject, row = link.text;
    List<JSONObject> none = Collections.emptyList();
    if (pack == null
        || !subject.equals(pack.optString("subject"))
        || pack.optInt("grade") != 6
        || !WeekLinks.lesson(row)) return none;
    JSONArray chapters = pack.optJSONArray("chapters");
    if (chapters == null) return none;
    boolean czech = subject.equals("ces");
    boolean reader = row.contains(" citanka ") || row.contains(" citanky ");
    boolean textbook = row.contains(" uc ") || row.contains(" ucebnice ");
    if (czech && reader && (textbook || row.contains(" predpon"))) return none;
    if (czech && row.contains(" zdvojene souhlasky ")) {
      if (reader) return none;
      List<JSONObject> dedicated = new ArrayList<>();
      for (int i = 0; i < chapters.length(); i++) {
        JSONObject c = chapters.optJSONObject(i);
        if (c != null && WeekLinks.clean(c.optString("title")).startsWith(" zdvojene souhlasky "))
          dedicated.add(c);
      }
      return dedicated;
    }
    // A broad spelling chapter starts with i/y. Require a dedicated title.
    if (subject.equals("ces") && row.contains(" predpon")) {
      if (row.contains(" zdvojene ")) return none;
      boolean combined = row.contains(" predlozky ");
      List<JSONObject> exact = new ArrayList<>();
      for (int i = 0; i < chapters.length(); i++) {
        JSONObject c = chapters.optJSONObject(i);
        if (c == null) continue;
        String title = WeekLinks.clean(c.optString("title"));
        if (combined && title.startsWith(" predlozky ") && title.contains(" s ")
            && title.contains(" z ")) exact.add(c);
        if (title.startsWith(" predpony ")
            && title.contains(" s ")
            && title.contains(" z ")
            && title.contains(" vz ")
            && row.contains(" s ")
            && row.contains(" z ")
            && row.contains(" vz ")) exact.add(c);
      }
      return combined && exact.size() < 2 ? none : exact;
    }
    List<JSONObject> topics = link.find(pack, null);
    // A reading assignment can teach a genre independently of the anthology section.
    if (czech && reader && row.contains(" lyrika ") && !topics.isEmpty()) return topics;
    Matcher ref = PAGE.matcher(row);
    if (!ref.find() || (reader && !czech) || row.matches(".* (ps|workbook|wb|sesit|atlas) .*"))
      return topics;
    int first = Integer.parseInt(ref.group(1)),
        last = ref.group(2) == null ? first : Integer.parseInt(ref.group(2));
    String rest = row.substring(0, ref.start()) + row.substring(ref.end());
    if (first > last || ref.find() || rest.matches(".*\\d.*")) return topics;
    boolean collection = row.contains(" sbirka ") || row.contains(" sbirky ");
    if (czech && !reader && !textbook) return topics;
    if (subject.equals("mat") && collection == textbook) return topics;
    if (collection && !subject.equals("mat")) return topics;
    for (String[] book : BOOKS) {
      if (!book[0].equals(subject)) continue;
      if (czech && reader != book[1].equals("8072382489")) continue;
      if (subject.equals("mat") && collection != book[1].equals("8071961124")) continue;
      for (int j = 2; j < book.length; j++) {
        String[] parts = book[j].split(" ");
        String[] bounds = parts[0].split("-");
        if (first < Integer.parseInt(bounds[0]) || last > Integer.parseInt(bounds[1])) continue;
        for (int i = 0; i < chapters.length(); i++) {
          JSONObject c = chapters.optJSONObject(i);
          if (c == null
              || !parts[1].equals(c.optString("id"))
              || !WeekLinks.clean(c.optString("title")).contains(" " + parts[2] + " ")) continue;
          if (topics.contains(c)) return topics;
          if (!topics.isEmpty()) return none;
          if ((czech && reader && rest.trim().matches("citanka|citanky"))
              || rest.trim().matches("(?:book|uc|ucebnice|sbirka|sbirky)?"))
            return Collections.singletonList(c);
        }
      }
    }
    return topics;
  }
}
