package cz.skolnipartak.prototyp;

import java.util.*;
import java.util.regex.*;
import java.text.SimpleDateFormat;

/** Pure parsing and selection rules, shared by Android and host tests. */
final class School {
    static final String SITE="https://www.zsnecin.cz";
    static final String INDEX=SITE+"/rocnik-plany/6-rocnik/";
    static int startYear(Date date){
        Calendar c=cal(date);
        return c.get(Calendar.YEAR)-(c.get(Calendar.MONTH)<Calendar.SEPTEMBER?1:0);
    }
    static String schoolYear(Date date){
        int y=startYear(date);
        return y+"/"+(y+1);
    }
    static String weekId(Date monday){
        return "necin-6-"+startYear(monday)+"-"+fmt(monday,"yyyy-MM-dd");
    }
    static final TimeZone ZONE=TimeZone.getTimeZone("Europe/Prague");
    static final Pattern RANGE=Pattern.compile("(\\d{1,2})\\. *(\\d{1,2})\\. *[-–—] *(\\d{1,2})\\. *(\\d{1,2})\\. *(\\d{4})");
    static final Pattern CARD=Pattern.compile("(?is)<article\\b[^>]{0,800}\\brocnik-plany-6-rocnik(?=[\\s\"'])[^>]*>");
    static final Pattern LINK=Pattern.compile("(?i)\\bhref\\s*=\\s*[\"'](https://www\\.zsnecin\\.cz/wp-content/uploads/20[0-9]{2}/[01][0-9]/[a-z0-9._-]{1,120}\\.pdf)[\"']");
    static final Pattern SUBJECT=Pattern.compile("(?iu)(?<![\\p{L}\\d.])([1-9])\\. *(OSV|Ang|Mat|Zem|Děj|Pra|Fyz|Čes(?: (?:ml|sl|lit))?|Pří|Vo|Inf|Těl(?: *- *(?:D|Ch))?|Výt|Hud)(?!\\p{L})");
    static final String[] DAYS={"Pondělí","Úterý","Středa","Čtvrtek","Pátek"};
    static String flat(String s){return s.replaceAll("[\\s\\u00a0\\u200b]+"," ").trim();}
    static String fmt(Date d,String format){
        SimpleDateFormat f=new SimpleDateFormat(format,Locale.ROOT);
        f.setTimeZone(ZONE);return f.format(d);
    }
    static Calendar cal(Date d){Calendar c=new GregorianCalendar(ZONE,Locale.ROOT);c.setTime(d);return c;}
    static final class Week{
        final String id,label;
        final Date start;
        Week(Date monday,Date friday){
            start=monday;id=weekId(monday);
            label=fmt(monday,"d. M.")+" – "+fmt(friday,"d. M. yyyy");
        }
        String day(int offset){Calendar c=cal(start);c.add(Calendar.DATE,offset);return DAYS[offset]+" "+fmt(c.getTime(),"d.M.yyyy");}
    }
    static Week range(String text){
        Matcher m=RANGE.matcher(flat(text));
        if(!m.find())return null;
        int year=Integer.parseInt(m.group(5)),month=Integer.parseInt(m.group(2)),last=Integer.parseInt(m.group(4));
        Calendar c=new GregorianCalendar(ZONE,Locale.ROOT);c.clear();c.setLenient(false);
        c.set(year-(month>last?1:0),month-1,Integer.parseInt(m.group(1)),12,0);
        try{
            Date start=c.getTime();
            if(c.get(Calendar.DAY_OF_WEEK)!=Calendar.MONDAY)return null;
            if(year<2000||year>2099)return null;
            c.add(Calendar.DATE,4);
            if(c.get(Calendar.YEAR)!=year||c.get(Calendar.MONTH)+1!=last||c.get(Calendar.DAY_OF_MONTH)!=Integer.parseInt(m.group(3)))return null;
            return new Week(start,c.getTime());
        }catch(IllegalArgumentException ex){return null;}
    }
    static Map<String,String> links(String html){
        Map<String,String> out=new TreeMap<>(Collections.reverseOrder());
        Matcher article=CARD.matcher(html);
        while(article.find()&&out.size()<30){
            int end=html.indexOf("</article>",article.end());
            if(end<0||end-article.end()>12000)continue;
            String body=html.substring(article.end(),end);
            Matcher h=Pattern.compile("(?is)<h3>([^<]{1,160})</h3>").matcher(body);
            Matcher l=LINK.matcher(body);
            if(!h.find()||!l.find())continue;
            Week w=range(h.group(1).replace("&#8211;","–").replace("&ndash;","–").replace("&nbsp;"," "));
            if(w==null)continue;
            String url=l.group(1);
            if(l.find()||out.containsKey(w.id)&&!url.equals(out.get(w.id)))throw new IllegalArgumentException("Nejednoznačný plán");
            out.put(w.id,url);
        }
        return out;
    }
    static Week document(String text){return document(text,6);}
    static Week document(String text,int grade){
        String head=flat(text.substring(0,Math.min(text.length(),500)));
        Matcher m=Pattern.compile("(?iu)(?<!\\d)([1-9])\\. *(?:ročník|třída)\\b").matcher(head);
        if(!m.find()||Integer.parseInt(m.group(1))!=grade)return null;
        while(m.find())if(Integer.parseInt(m.group(1))!=grade)return null;
        return range(head);
    }
    static String hints(String raw){
        String flat=flat(raw);
        LinkedHashSet<String> notes=new LinkedHashSet<>();
        Matcher m=Pattern.compile("(?iu)(?:pomůcky|přinést|přineste|vybavení|bruslení|besídka|turnaj|ředitelské volno|prázdniny|domácí úkol|\\bDÚ\\b)").matcher(flat);
        while(m.find()&&notes.size()<16){
            int end=Math.min(flat.length(),m.end()+95);
            String part=flat.substring(m.start(),end).split("(?iu) [1-9]\\. *[A-ZČŘŠŽÚ]| (?:pondělí|úterý|středa|čtvrtek|pátek)")[0];
            if(!part.startsWith("pomůcky, další informace"))notes.add(part);
        }
        StringBuilder b=new StringBuilder();
        for(String n:notes)b.append("• ").append(n).append('\n');
        return b.toString().trim();
    }
    // Keep instructions outside lesson cells and retain the original text separately.
    static final Pattern DAY=Pattern.compile("(?iu)(?<!\\p{L})(PONDĚLÍ|ÚTERÝ|STŘEDA|ČTVRTEK|PÁTEK)(?!\\p{L}) *([0-9]{1,2})\\. *([0-9]{1,2})\\.");
    static String arrange(String raw){
        Week week=document(raw);
        if(week==null)return raw;
        String s=flat(raw);
        Matcher days=DAY.matcher(s);
        int[] start=new int[5],end=new int[5];
        int i=0;
        while(days.find()){
            if(i>=5||!DAYS[i].equalsIgnoreCase(days.group(1)))return raw;
            String date=Integer.parseInt(days.group(2))+"."+Integer.parseInt(days.group(3))+".";
            if(!week.day(i).contains(" "+date))return raw;
            start[i]=days.start();end[i]=days.end();i++;
        }
        if(i!=5)return raw;
        StringBuilder out=new StringBuilder(s.substring(0,start[0]).trim());
        for(i=0;i<5;i++){
            // Keep the source date format for repeat parsing.
            out.append("\n\n").append(s.substring(start[i],end[i])).append("\n");
            String body=s.substring(end[i],i==4?s.length():start[i+1]);
            Matcher lesson=SUBJECT.matcher(body);
            int pos=0;
            while(lesson.find()){
                String before=body.substring(pos,lesson.start()).trim();
                if(!before.isEmpty())out.append(before).append("\n");
                out.append(lesson.group()).append(" ");pos=lesson.end();
            }
            out.append(body.substring(pos).trim());
        }
        return out.length()<=200000?out.toString():raw;
    }
    static String assessments(String raw){
        String flat=flat(raw);
        java.util.regex.Pattern pattern=School.SUBJECT;
        java.util.regex.Matcher m=pattern.matcher(flat);
        Week week=range(flat);
        Matcher header=DAY.matcher(flat);
        boolean hasHeader=header.find(),explicit=hasHeader;
        int day=-1,start=0;String subject=null,priorDay="";StringBuilder result=new StringBuilder();
        while(m.find()){
            if(subject!=null)addAssessment(result,priorDay,subject,flat.substring(start,m.start()));
            if(explicit){
                while(hasHeader&&header.start()<m.start()){
                    day=-1;
                    String date=Integer.parseInt(header.group(2))+"."+Integer.parseInt(header.group(3))+".";
                    for(int i=0;i<5;i++)if(DAYS[i].equalsIgnoreCase(header.group(1))&&
                            (week==null||week.day(i).contains(" "+date)))day=i;
                    hasHeader=header.find();
                }
            }else if("1".equals(m.group(1)))day++;
            priorDay=day>=0&&day<5?(week==null?DAYS[day]+" (ověř datum)":week.day(day)):"Den ověř";
            subject=m.group(2);start=m.end();
        }
        if(subject!=null)addAssessment(result,priorDay,subject,flat.substring(start));
        return result.toString().trim();
    }
    static void addAssessment(StringBuilder out,String day,String subject,String body){
        String s=body.replaceAll("(?iu)(?<!\\p{L})(?:PONDĚLÍ|ÚTERÝ|STŘEDA|ČTVRTEK|PÁTEK)(?!\\p{L})(?:\\s*\\d{1,2}\\.\\s*\\d{1,2}\\.)?", " ").trim();
        if(s.isEmpty())return;
        if(java.util.regex.Pattern.compile("(?iu)(?<!\\p{L})(?:test\\p{L}*|písem\\p{L}*|desetiminutov\\p{L}*|prověrk\\p{L}*)(?!\\p{L})").matcher(s).find()){
            java.util.regex.Matcher footer=java.util.regex.Pattern.compile("\\s1\\.\\s+\\d{1,2}\\.\\d{1,2}\\.\\d{4}").matcher(s);if(footer.find())s=s.substring(0,footer.start()).trim();
            if(s.length()>400)s=s.substring(0,400)+"…";
            out.append(day).append(" • ").append(subject).append(" • ").append(s).append('\n');
        }
    }
}
